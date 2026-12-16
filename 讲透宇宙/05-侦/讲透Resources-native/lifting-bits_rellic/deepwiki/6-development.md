<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/rellic · page 6 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/diff_tests.yml](.github/workflows/diff_tests.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [scripts/build.sh](scripts/build.sh)
- [scripts/decompile.py](scripts/decompile.py)
- [scripts/roundtrip.py](scripts/roundtrip.py)

</details>



This page provides guidance for developers contributing to Rellic, including development workflow, code organization, build system overview, and integration with CI/CD infrastructure. For detailed information about specific subsystems, see [CI/CD Pipeline](#6.1), [Testing Framework](#6.2), and [AnghaBench Benchmarking](#6.3).

## Purpose and Scope

This document covers the development practices, tooling, and workflows used when contributing to Rellic. It explains the repository structure, development environment setup, build configuration, and how changes are validated through automated testing. For end-user installation and usage, see [Getting Started](#2). For building from source, see [Building from Source](#5.1).

## Repository Structure

The Rellic repository is organized to separate core libraries, user-facing tools, build configuration, and testing infrastructure:

```mermaid
graph TB
    subgraph "Source Code"
        LIB["lib/<br/>Core Libraries"]
        TOOLS["tools/<br/>Executables"]
        INCLUDE["include/rellic/<br/>Public Headers"]
        UNITTESTS["unittests/<br/>Unit Tests"]
    end
    
    subgraph "Build System"
        CMAKE["CMakeLists.txt<br/>Root Build Config"]
        CMAKE_DIR["cmake/<br/>Build Modules"]
        PRESETS["CMakePresets.json<br/>Build Presets"]
        PACKAGING["packaging/<br/>CPack Config"]
    end
    
    subgraph "Testing Infrastructure"
        TESTS["tests/<br/>Integration Tests"]
        SCRIPTS["scripts/<br/>Test Scripts"]
        CI_DIR[".github/workflows/<br/>CI Definitions"]
        EXTERNAL["external/<br/>Submodules"]
    end
    
    subgraph "Development Tools"
        BUILD_SH["scripts/build.sh"]
        ROUNDTRIP["scripts/roundtrip.py"]
        DECOMPILE["scripts/decompile.py"]
        ANGHA_SCRIPTS["scripts/test-angha-1k.sh"]
    end
    
    LIB --> CMAKE
    TOOLS --> CMAKE
    INCLUDE --> CMAKE
    UNITTESTS --> CMAKE
    
    CMAKE_DIR --> CMAKE
    PRESETS --> CMAKE
    PACKAGING --> CMAKE
    
    TESTS --> SCRIPTS
    SCRIPTS --> CI_DIR
    EXTERNAL --> CI_DIR
    
    BUILD_SH --> CMAKE
    ROUNDTRIP --> TESTS
    DECOMPILE --> TESTS
    ANGHA_SCRIPTS --> TESTS
    
    style CMAKE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CI_DIR fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Directory Overview:**

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `lib/` | Core decompilation libraries | `Decompiler.cpp`, `BC/`, `AST/` |
| `tools/` | Command-line executables | `rellic-decomp`, `rellic-xref`, `rellic-repl` |
| `include/rellic/` | Public API headers | Library interface definitions |
| `tests/` | Integration test cases | `.c`, `.bc`, `.ll` test files |
| `scripts/` | Build and test automation | `build.sh`, `roundtrip.py`, `decompile.py` |
| `.github/workflows/` | CI/CD pipeline definitions | `ci.yml`, `diff_tests.yml` |
| `cmake/` | CMake configuration modules | `options.cmake`, `settings.cmake` |
| `unittests/` | Unit test suites | C++ unit tests using doctest |

**Sources:** [CMakeLists.txt:1-147](), [scripts/build.sh:1-432](), [README.md:1-340]()

## Development Workflow

```mermaid
graph LR
    subgraph "Local Development"
        CLONE["git clone<br/>--recurse-submodules"]
        BRANCH["git checkout -b<br/>feature-branch"]
        EDIT["Edit Code"]
        BUILD_LOCAL["scripts/build.sh<br/>--llvm-version 16"]
        TEST_LOCAL["cmake --build<br/>--target test"]
    end
    
    subgraph "Pull Request Process"
        PUSH["git push origin<br/>feature-branch"]
        PR["Create Pull Request"]
        CI_BUILD["CI Builds<br/>Linux + macOS"]
        CI_TEST["CI Tests<br/>Unit + Integration"]
        DIFF_TEST["Differential Testing<br/>diff_tests.yml"]
        REVIEW["Code Review"]
        MERGE["Merge to master"]
    end
    
    subgraph "Automated Validation"
        UBUNTU_BUILD["Ubuntu 22.04<br/>LLVM 16"]
        MACOS_BUILD["macOS 12<br/>LLVM 16"]
        DOCKER_BUILD["Docker Images"]
        ROUNDTRIP_TEST["Roundtrip Tests"]
        ANGHA_TEST["AnghaBench 1K"]
    end
    
    CLONE --> BRANCH
    BRANCH --> EDIT
    EDIT --> BUILD_LOCAL
    BUILD_LOCAL --> TEST_LOCAL
    TEST_LOCAL --> PUSH
    
    PUSH --> PR
    PR --> CI_BUILD
    CI_BUILD --> UBUNTU_BUILD
    CI_BUILD --> MACOS_BUILD
    CI_BUILD --> DOCKER_BUILD
    
    UBUNTU_BUILD --> CI_TEST
    CI_TEST --> ROUNDTRIP_TEST
    CI_TEST --> ANGHA_TEST
    
    PR --> DIFF_TEST
    DIFF_TEST --> REVIEW
    CI_TEST --> REVIEW
    REVIEW --> MERGE
    
    style PR fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CI_BUILD fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Git Workflow

1. **Clone Repository:** Use `--recurse-submodules` to fetch the `external/lifting-tools-ci` submodule
2. **Create Feature Branch:** Branch from `master` for all changes
3. **Local Testing:** Run builds and tests locally before pushing
4. **Pull Request:** Submit PR against `master` branch
5. **Automated Checks:** CI runs builds, tests, and differential analysis
6. **Code Review:** Address reviewer feedback
7. **Merge:** Maintainer merges after approval and passing CI

**Sources:** [.github/workflows/ci.yml:1-262](), [.github/workflows/diff_tests.yml:1-113]()

## Development Environment Setup

### Prerequisites

| Dependency | Version | Purpose |
|------------|---------|---------|
| CMake | ≥3.21 | Build system |
| Ninja | Latest | Build tool |
| Python3 | ≥3.8 | Test scripts |
| LLVM | 16 | Core dependency |
| Clang | 16 | C/C++ compiler |
| Z3 | ≥4.8 | SMT solver |

### Local Build Configuration

The [scripts/build.sh]() script automates dependency management and build configuration:

```mermaid
graph TB
    INPUT["Command Line Args"]
    
    subgraph "Dependency Resolution"
        DETECT_OS["GetOSVersion<br/>Detect OS/Version"]
        DETECT_ARCH["GetArchVersion<br/>Detect Architecture"]
        DL_VCPKG["DownloadVcpkgLibraries<br/>Fetch pre-built deps"]
    end
    
    subgraph "Build Configuration"
        CMAKE_CONFIG["Configure<br/>cmake -G Ninja"]
        TOOLCHAIN["CMAKE_TOOLCHAIN_FILE<br/>vcpkg.cmake"]
        TRIPLET["VCPKG_TARGET_TRIPLET<br/>x64-linux-rel/x64-osx-rel"]
    end
    
    subgraph "Build Execution"
        NINJA_BUILD["Build<br/>cmake --build"]
        INSTALL["Install<br/>--target install"]
        PACKAGE["Package<br/>cpack DEB/RPM/TGZ"]
    end
    
    INPUT --> DETECT_OS
    INPUT --> DETECT_ARCH
    DETECT_OS --> DL_VCPKG
    DETECT_ARCH --> DL_VCPKG
    
    DL_VCPKG --> CMAKE_CONFIG
    CMAKE_CONFIG --> TOOLCHAIN
    CMAKE_CONFIG --> TRIPLET
    TOOLCHAIN --> NINJA_BUILD
    TRIPLET --> NINJA_BUILD
    
    NINJA_BUILD --> INSTALL
    INSTALL --> PACKAGE
    
    style CMAKE_CONFIG fill:#f9f9f9,stroke:#333,stroke-width:2px
    style NINJA_BUILD fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Build Script Options:**

```bash
./scripts/build.sh [OPTIONS]
  --llvm-version <ver>    LLVM version (default: 16)
  --prefix <path>         Installation prefix (default: /usr/local)
  --build-dir <path>      Build directory (default: ./rellic-build)
  --download-dir <path>   Dependency cache directory
  --debug                 Build with debug symbols
  --install               Install only, skip packaging
  --extra-cmake-args      Additional CMake arguments
```

**Sources:** [scripts/build.sh:15-432](), [README.md:201-242]()

### CMake Preset System

The [CMakePresets.json]() file defines six build configurations for different scenarios:

| Preset | Build Type | Architecture | Use Case |
|--------|-----------|--------------|----------|
| `debug` | Debug | Host | Development with symbols |
| `release` | RelWithDebInfo | Host | Production builds |
| `asan` | Debug + ASan | Host | Memory error detection |
| `debug-arm64` | Debug | ARM64 | Cross-compilation |
| `release-arm64` | RelWithDebInfo | ARM64 | Production ARM64 |
| `asan-arm64` | Debug + ASan | ARM64 | ARM64 testing |

**Usage:**

```bash
export CMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake
export INSTALL_DIR=/path/to/install
scripts/build-preset.sh debug
```

**Sources:** [.github/workflows/ci.yml:70-79](), [scripts/build.sh:1-432]()

## Build System Architecture

```mermaid
graph TB
    subgraph "Root Configuration"
        ROOT_CMAKE["CMakeLists.txt"]
        OPTIONS["cmake/options.cmake"]
        SETTINGS["cmake/settings.cmake"]
        PACKAGING["cmake/packaging.cmake"]
    end
    
    subgraph "Library Targets"
        LIB_CMAKE["lib/CMakeLists.txt"]
        BC_LIB["rellic_bc"]
        AST_LIB["rellic_ast"]
        DECOMP_LIB["rellic_decomp"]
    end
    
    subgraph "Tool Targets"
        TOOLS_CMAKE["tools/CMakeLists.txt"]
        RELLIC_DECOMP["rellic-decomp"]
        RELLIC_XREF["rellic-xref"]
        RELLIC_REPL["rellic-repl"]
        RELLIC_HEADERGEN["rellic-headergen"]
    end
    
    subgraph "Test Targets"
        UNITTEST_CMAKE["unittests/CMakeLists.txt"]
        UNIT_TESTS["Unit Tests<br/>doctest"]
        ROUNDTRIP["test_roundtrip_rebuild"]
        TRANSLATE["test_roundtrip_translate_only"]
        DECOMPILE["test_decompile"]
        HEADERGEN["test_headergen"]
    end
    
    subgraph "External Dependencies"
        LLVM_PKG["find_package(LLVM)"]
        CLANG_PKG["find_package(Clang)"]
        Z3_PKG["find_package(Z3)"]
        GFLAGS["find_package(gflags)"]
        GLOG["find_package(glog)"]
        DOCTEST["find_package(doctest)"]
    end
    
    ROOT_CMAKE --> OPTIONS
    ROOT_CMAKE --> SETTINGS
    ROOT_CMAKE --> PACKAGING
    ROOT_CMAKE --> LIB_CMAKE
    ROOT_CMAKE --> TOOLS_CMAKE
    ROOT_CMAKE --> UNITTEST_CMAKE
    
    LIB_CMAKE --> BC_LIB
    LIB_CMAKE --> AST_LIB
    LIB_CMAKE --> DECOMP_LIB
    
    TOOLS_CMAKE --> RELLIC_DECOMP
    TOOLS_CMAKE --> RELLIC_XREF
    TOOLS_CMAKE --> RELLIC_REPL
    TOOLS_CMAKE --> RELLIC_HEADERGEN
    
    UNITTEST_CMAKE --> UNIT_TESTS
    ROOT_CMAKE --> ROUNDTRIP
    ROOT_CMAKE --> TRANSLATE
    ROOT_CMAKE --> DECOMPILE
    ROOT_CMAKE --> HEADERGEN
    
    ROOT_CMAKE --> LLVM_PKG
    ROOT_CMAKE --> CLANG_PKG
    ROOT_CMAKE --> Z3_PKG
    ROOT_CMAKE --> GFLAGS
    ROOT_CMAKE --> GLOG
    ROOT_CMAKE --> DOCTEST
    
    LLVM_PKG --> BC_LIB
    CLANG_PKG --> AST_LIB
    Z3_PKG --> AST_LIB
    
    BC_LIB --> DECOMP_LIB
    AST_LIB --> DECOMP_LIB
    DECOMP_LIB --> RELLIC_DECOMP
    DECOMP_LIB --> RELLIC_XREF
    DECOMP_LIB --> RELLIC_REPL
    DECOMP_LIB --> RELLIC_HEADERGEN
    
    style ROOT_CMAKE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DECOMP_LIB fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Build Targets:**

- **Libraries:** Core decompilation functionality built as static libraries
- **Tools:** User-facing executables linked against core libraries
- **Tests:** CTest-managed test suites with Python test runners
- **Install:** CPack generates DEB, RPM, and TGZ packages

**Sources:** [CMakeLists.txt:1-147]()

## Code Quality Standards

The build system enforces strict compiler warnings and coding standards:

```mermaid
graph LR
    subgraph "Compiler Settings"
        CXX_SETTINGS["rellic_cxx_settings<br/>Interface Library"]
        STD["cxx_std_17"]
        WERROR["-Werror<br/>Warnings as Errors"]
        PEDANTIC["-pedantic<br/>ISO C++ Compliance"]
    end
    
    subgraph "Build Types"
        DEBUG["Debug<br/>-g -O0"]
        RELEASE["RelWithDebInfo<br/>-O2 -g"]
        ASAN["ASan<br/>Address Sanitizer"]
    end
    
    subgraph "Code Validation"
        COMPILE_CHECK["Compile-Time Checks"]
        UNIT_TEST["Unit Tests<br/>doctest"]
        INTEGRATION["Integration Tests<br/>roundtrip.py"]
        DIFFERENTIAL["Differential Tests<br/>diff_tests.yml"]
    end
    
    CXX_SETTINGS --> STD
    CXX_SETTINGS --> WERROR
    CXX_SETTINGS --> PEDANTIC
    
    CXX_SETTINGS --> DEBUG
    CXX_SETTINGS --> RELEASE
    CXX_SETTINGS --> ASAN
    
    DEBUG --> COMPILE_CHECK
    RELEASE --> COMPILE_CHECK
    ASAN --> COMPILE_CHECK
    
    COMPILE_CHECK --> UNIT_TEST
    UNIT_TEST --> INTEGRATION
    INTEGRATION --> DIFFERENTIAL
    
    style CXX_SETTINGS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style COMPILE_CHECK fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Compiler Flags:**

[CMakeLists.txt:28-43]() defines the `rellic_cxx_settings` interface library that enforces:

- **C++17 Standard:** Required language features
- **`-Werror`:** All warnings treated as errors
- **`-pedantic`:** Strict ISO C++ compliance
- **`-Wno-unreachable-code-return`:** Allow unreachable returns after noreturn functions

**Sources:** [CMakeLists.txt:28-43]()

## Testing Infrastructure Overview

Rellic employs a multi-layered testing strategy to ensure correctness and prevent regressions:

```mermaid
graph TB
    subgraph "Test Layers"
        UNIT["Unit Tests<br/>doctest framework<br/>unittests/"]
        ROUNDTRIP["Roundtrip Tests<br/>C→BC→C→compile<br/>scripts/roundtrip.py"]
        DECOMPILE["Decompilation Tests<br/>BC→C translation<br/>scripts/decompile.py"]
        HEADERGEN["Header Tests<br/>BC→.h generation<br/>scripts/test-headergen.py"]
        ANGHA["AnghaBench 1K<br/>4000 test cases<br/>scripts/test-angha-1k.sh"]
    end
    
    subgraph "Test Execution"
        CTEST["CTest<br/>Unit + Integration"]
        LOCAL["Local Development<br/>make test"]
        CI["GitHub Actions<br/>Automated CI"]
        CRON["Scheduled Jobs<br/>Benchmark Tracking"]
    end
    
    subgraph "Validation Methods"
        SYNTAX["Syntax Validation<br/>Clang compile check"]
        SEMANTIC["Semantic Validation<br/>Execution comparison"]
        COVERAGE["Output Coverage<br/>Success rate tracking"]
    end
    
    UNIT --> CTEST
    ROUNDTRIP --> CTEST
    DECOMPILE --> CTEST
    HEADERGEN --> CTEST
    ANGHA --> CI
    
    CTEST --> LOCAL
    CTEST --> CI
    ANGHA --> CRON
    
    ROUNDTRIP --> SYNTAX
    ROUNDTRIP --> SEMANTIC
    DECOMPILE --> SYNTAX
    ANGHA --> COVERAGE
    
    style ROUNDTRIP fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CI fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Test Suite Characteristics:**

| Test Type | Location | Validation Method | Execution Time |
|-----------|----------|-------------------|----------------|
| Unit Tests | `unittests/` | Code-level assertions | Seconds |
| Roundtrip | `tests/tools/decomp/` | Behavioral equivalence | Minutes |
| Decompilation | `tests/tools/decomp/` | Translation success | Minutes |
| Header Gen | `tests/tools/headergen/` | Type extraction | Seconds |
| AnghaBench | External | Large-scale coverage | Hours |

**Roundtrip Testing Process:**

[scripts/roundtrip.py:67-99]() implements a comprehensive validation pipeline:

1. **Compile Original:** `clang -o out1 source.c`
2. **Execute Original:** Capture stdout, stderr, return code
3. **Generate Bitcode:** `clang -emit-llvm -c source.c -o source.bc`
4. **Decompile:** `rellic-decomp --input source.bc --output decompiled.c`
5. **Recompile Output:** `clang -o out2 decompiled.c`
6. **Execute Decompiled:** Capture stdout, stderr, return code
7. **Compare Results:** Verify identical behavior

The test runs with multiple optimization levels: `-O0`, `-O1`, `-O2`, `-O3`, `-g3`.

**Sources:** [CMakeLists.txt:107-146](), [scripts/roundtrip.py:1-139](), [scripts/decompile.py:1-80]()

## Continuous Integration Pipeline

The CI/CD system validates all changes through multiple platforms and configurations. See [CI/CD Pipeline](#6.1) for detailed information.

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to master"]
        TAG["Tag Creation"]
        PR["Pull Request"]
        SCHEDULE["Scheduled/Cron"]
    end
    
    subgraph "Build Matrix"
        LINUX["Ubuntu 22.04<br/>LLVM 16<br/>gha-ubuntu-32"]
        MACOS["macOS 12<br/>LLVM 16"]
        DOCKER["Docker Images<br/>Multi-config"]
    end
    
    subgraph "Test Execution"
        UNIT_CI["Unit Tests<br/>CTest"]
        ROUND_CI["Roundtrip Tests<br/>Multiple -O levels"]
        DECOMP_CI["Decompilation Tests"]
        ANGHA_CI["AnghaBench 1K<br/>LLVM 14 only"]
    end
    
    subgraph "Artifact Production"
        DEB["*.deb packages"]
        RPM["*.rpm packages"]
        TGZ["*.tar.gz packages"]
        DOCKER_IMG["Docker images"]
    end
    
    subgraph "Release Process"
        CHANGELOG["Generate Changelog"]
        DRAFT["Draft Release"]
        UPLOAD["Upload Artifacts"]
        PUBLISH["Publish Release"]
    end
    
    PUSH --> LINUX
    PUSH --> MACOS
    PUSH --> DOCKER
    PR --> LINUX
    TAG --> LINUX
    TAG --> MACOS
    
    LINUX --> UNIT_CI
    LINUX --> ROUND_CI
    LINUX --> DECOMP_CI
    LINUX --> ANGHA_CI
    MACOS --> UNIT_CI
    MACOS --> ROUND_CI
    
    LINUX --> DEB
    LINUX --> RPM
    LINUX --> TGZ
    MACOS --> TGZ
    DOCKER --> DOCKER_IMG
    
    TAG --> CHANGELOG
    CHANGELOG --> DRAFT
    DEB --> UPLOAD
    RPM --> UPLOAD
    TGZ --> UPLOAD
    UPLOAD --> PUBLISH
    
    style LINUX fill:#f9f9f9,stroke:#333,stroke-width:2px
    style UNIT_CI fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**CI Workflow:** [.github/workflows/ci.yml]()

- **Build Job:** `build_linux` on `gha-ubuntu-32` runner using `ghcr.io/lifting-bits/cxx-common/vcpkg-builder-ubuntu-v2:22.04`
- **Test Job:** Runs CTest suite with `CTEST_OUTPUT_ON_FAILURE=1`
- **Package Job:** CPack generates DEB, RPM, TGZ formats
- **Integration Test:** AnghaBench 1K runs on LLVM 14 with Ubuntu 20.04
- **Release Job:** Triggered on tags, uploads artifacts to GitHub Releases

**Differential Testing:** [.github/workflows/diff_tests.yml]()

- Builds both base branch and PR branch
- Runs tests on both versions
- Compares outputs using `diff_outputs.mk`
- Posts comparison as PR comment

**Sources:** [.github/workflows/ci.yml:1-262](), [.github/workflows/diff_tests.yml:1-113]()

## Docker Development Environment

Docker images provide reproducible development and testing environments:

```mermaid
graph TB
    subgraph "Docker Build Process"
        DOCKERFILE["Dockerfile"]
        UBUNTU_ARG["--build-arg UBUNTU_VERSION"]
        LLVM_ARG["--build-arg LLVM_VERSION"]
        ARCH_ARG["--build-arg ARCH"]
    end
    
    subgraph "Base Images"
        VCPKG_BUILDER["ghcr.io/lifting-bits/<br/>cxx-common/vcpkg-builder"]
        UBUNTU_BASE["Ubuntu 22.04"]
    end
    
    subgraph "Build Stages"
        DEPS["Install Dependencies"]
        CLONE["Clone Rellic"]
        BUILD["Build with build.sh"]
        INSTALL["Install to /usr/local"]
    end
    
    subgraph "Docker Images"
        LINUX_IMAGE["docker.pkg.github.com/<br/>lifting-bits/rellic/<br/>rellic-llvm16-ubuntu22.04-amd64"]
        HUB_IMAGE["lifting-bits/rellic<br/>Docker Hub"]
        GHCR_IMAGE["ghcr.io/lifting-bits/rellic<br/>GitHub Container Registry"]
    end
    
    DOCKERFILE --> UBUNTU_ARG
    DOCKERFILE --> LLVM_ARG
    DOCKERFILE --> ARCH_ARG
    
    VCPKG_BUILDER --> DEPS
    UBUNTU_BASE --> DEPS
    UBUNTU_ARG --> DEPS
    LLVM_ARG --> DEPS
    ARCH_ARG --> DEPS
    
    DEPS --> CLONE
    CLONE --> BUILD
    BUILD --> INSTALL
    
    INSTALL --> LINUX_IMAGE
    INSTALL --> HUB_IMAGE
    INSTALL --> GHCR_IMAGE
    
    style DOCKERFILE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style INSTALL fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Building Docker Image:**

```bash
UBUNTU=22.04
LLVM=16
docker build . \
  -t rellic:llvm${LLVM}-ubuntu${UBUNTU} \
  -f Dockerfile \
  --build-arg UBUNTU_VERSION=${UBUNTU} \
  --build-arg LLVM_VERSION=${LLVM} \
  --build-arg ARCH=amd64
```

**Using Docker Image:**

```bash
docker run --rm -t -i \
  -v $(pwd):/test -w /test \
  -u $(id -u):$(id -g) \
  rellic:llvm16-ubuntu22.04 \
  --input ./test.bc --output /dev/stdout
```

**Sources:** [.github/workflows/ci.yml:245-262](), [README.md:270-296]()

## Dependency Management

Rellic uses vcpkg through the cxx-common project for dependency management:

```mermaid
graph TB
    subgraph "Dependency Sources"
        CXX_COMMON["cxx-common Releases<br/>github.com/lifting-bits/cxx-common"]
        VCPKG_REPO["vcpkg Repository"]
    end
    
    subgraph "Pre-built Packages"
        LINUX_PKG["vcpkg_ubuntu-22.04_llvm-16_amd64.tar.xz"]
        MACOS_PKG["vcpkg_macos-13_llvm-16_xcode-15.0_arm64.tar.xz"]
    end
    
    subgraph "Core Dependencies"
        LLVM_DEP["LLVM 16<br/>Core, IRReader, BitReader, BitWriter, Support"]
        CLANG_DEP["Clang 16<br/>AST, Sema, Tooling"]
        Z3_DEP["Z3 ≥4.8<br/>SMT Solver"]
        GFLAGS_DEP["gflags<br/>CLI Parsing"]
        GLOG_DEP["glog<br/>Logging"]
    end
    
    subgraph "Build Integration"
        TOOLCHAIN["CMAKE_TOOLCHAIN_FILE<br/>vcpkg.cmake"]
        TRIPLET["VCPKG_TARGET_TRIPLET<br/>x64-linux-rel/x64-osx-rel"]
        FIND_PKG["find_package() calls"]
    end
    
    CXX_COMMON --> LINUX_PKG
    CXX_COMMON --> MACOS_PKG
    VCPKG_REPO --> CXX_COMMON
    
    LINUX_PKG --> LLVM_DEP
    LINUX_PKG --> CLANG_DEP
    LINUX_PKG --> Z3_DEP
    LINUX_PKG --> GFLAGS_DEP
    LINUX_PKG --> GLOG_DEP
    
    MACOS_PKG --> LLVM_DEP
    MACOS_PKG --> CLANG_DEP
    MACOS_PKG --> Z3_DEP
    
    LLVM_DEP --> FIND_PKG
    CLANG_DEP --> FIND_PKG
    Z3_DEP --> FIND_PKG
    GFLAGS_DEP --> FIND_PKG
    GLOG_DEP --> FIND_PKG
    
    LINUX_PKG --> TOOLCHAIN
    MACOS_PKG --> TOOLCHAIN
    TOOLCHAIN --> TRIPLET
    TRIPLET --> FIND_PKG
    
    style CXX_COMMON fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TOOLCHAIN fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Dependency Download:**

[scripts/build.sh:79-113]() implements `DownloadVcpkgLibraries()`:

1. Detects OS version: `GetOSVersion()` identifies Ubuntu, Arch, Kali, Debian, or macOS
2. Detects architecture: `GetArchVersion()` determines `amd64` or `arm64`
3. Constructs library version string: `vcpkg_${OS_VERSION}_${LLVM_VERSION}_${ARCH_VERSION}`
4. Downloads from cxx-common releases: `https://github.com/lifting-bits/cxx-common/releases/download/${CXX_COMMON_VERSION}/${LIBRARY_VERSION}.tar.xz`
5. Extracts to download directory
6. Sets `CMAKE_TOOLCHAIN_FILE` to `vcpkg.cmake` within extracted package

**Supported Platforms:**

| Platform | OS Version | LLVM | Architecture |
|----------|-----------|------|--------------|
| Linux | Ubuntu 22.04 | 16 | amd64, arm64 |
| macOS | macOS 13 | 16 | arm64 (Apple Silicon) |

**Sources:** [scripts/build.sh:79-213](), [CMakeLists.txt:49-56]()

## Contributing Guidelines

When contributing to Rellic:

1. **Fork and Branch:** Create a feature branch from `master`
2. **Code Standards:** Follow existing code style, ensure `-Werror` compliance
3. **Test Coverage:** Add tests for new functionality in `tests/` or `unittests/`
4. **Build Verification:** Run `scripts/build.sh` locally before pushing
5. **Test Execution:** Run `cmake --build rellic-build --target test` to verify tests pass
6. **Documentation:** Update relevant wiki pages for user-visible changes
7. **Commit Messages:** Write clear, descriptive commit messages
8. **Pull Request:** Submit PR with description of changes and testing performed

The CI system will automatically:
- Build on Linux and macOS
- Run unit and integration tests
- Perform differential testing against base branch
- Post test comparison in PR comments

**Sources:** [.github/workflows/ci.yml:1-262](), [.github/workflows/diff_tests.yml:1-113](), [README.md:1-340]()

---

