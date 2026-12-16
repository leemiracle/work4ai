<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/anvill · page 8 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [ci/angha_1k_test_settings.json](ci/angha_1k_test_settings.json)
- [ci/challenge_bins_test_settings.json](ci/challenge_bins_test_settings.json)
- [scripts/build.sh](scripts/build.sh)
- [scripts/run-on-anghabench.sh](scripts/run-on-anghabench.sh)
- [scripts/test-amp-challenge-bins.sh](scripts/test-amp-challenge-bins.sh)
- [scripts/test-angha-1k.sh](scripts/test-angha-1k.sh)

</details>



This guide provides information for developers contributing to Anvill, covering the build system, testing infrastructure, and CI/CD pipeline. It serves as an entry point for understanding the development workflow and common tasks when working on the codebase.

For detailed information on specific topics, see:
- [Build System Details](#8.1) - In-depth CMake configuration and options
- [CI/CD Infrastructure](#8.2) - GitHub Actions workflows and packaging
- [Testing and Benchmarking](#8.3) - Test suite organization and benchmarking methodology

## Development Environment Setup

Anvill development requires a properly configured environment with specific toolchains and dependencies. The project uses CMake with VCPKG for dependency management and supports both local builds and containerized development.

### Prerequisites

The core development dependencies include:

| Dependency | Minimum Version | Purpose |
|------------|----------------|---------|
| CMake | 3.19+ | Build system |
| Clang/LLVM | 14 or 15 | C++ compiler and IR framework |
| Python | 3.8+ | Specification generation frontend |
| Git | Latest | Source control with submodules |
| Ninja | Latest | Build backend (recommended) |
| ccache | Latest | Compilation caching |

The [CMakeLists.txt:9-34]() file declares the minimum CMake version and locates required packages including XED, gflags, glog, Z3, doctest, and LLVM.

### Recommended Development Tools

For efficient development on Anvill:

- **ccache**: The build system integrates ccache support via [cmake/ccache.cmake]() to speed up recompilation
- **Docker**: Pre-configured development environments via [Dockerfile]() eliminate environment setup issues
- **Binary Ninja** or **IDA Pro**: Required for specification generation testing (Binary Ninja headless version 3.1.3479 used in CI)
- **Ghidra**: Required for integration tests with the irene3 specification generator

### Local Development Setup

The typical development setup follows this structure:

```
/path/to/home/
├── anvill/                    # Source repository
│   ├── remill/                # Remill submodule
│   └── libraries/
│       └── lifting-tools-ci/  # Testing infrastructure submodule
├── anvill-build/              # Build directory
├── remill-build/              # Separate Remill build
└── lifting-bits-downloads/    # Downloaded VCPKG packages
```

Sources: [scripts/build.sh:16-26]()

## Build System Architecture

Anvill uses a CMake-based build system with VCPKG for C++ dependency management. The build is organized into distinct phases with clear separation between Remill dependencies and Anvill-specific components.

```mermaid
graph TB
    subgraph "Dependency Layer"
        VCPKG["VCPKG Package Manager<br/>vcpkg_OS_llvm-VER_ARCH"]
        CXX_COMMON["cxx-common Releases<br/>Pre-built packages"]
        REMILL["Remill<br/>Git submodule"]
    end
    
    subgraph "Build Configuration"
        CMAKE_MAIN["CMakeLists.txt<br/>Root configuration"]
        CMAKE_OPTIONS["cmake/options.cmake<br/>ANVILL_ENABLE_*"]
        CMAKE_CCACHE["cmake/ccache.cmake<br/>Compilation caching"]
        CMAKE_SYSTEM["cmake/system.cmake<br/>Platform detection"]
        CMAKE_PACKAGING["cmake/packaging.cmake<br/>CPack configuration"]
    end
    
    subgraph "Build Targets"
        LIBRARIES["libraries/<br/>Third-party deps"]
        LIB_DIR["lib/<br/>Core C++ library"]
        BIN_DIR["bin/<br/>CLI tools"]
        TESTS_DIR["tests/<br/>Unit tests"]
    end
    
    subgraph "Output Artifacts"
        ANVILL_LIB["libanvill.a<br/>Static library"]
        ANVILL_TOOLS["anvill-decompile-spec<br/>Command-line tools"]
        TEST_EXEC["test executables<br/>doctest runners"]
        PACKAGES["Packages<br/>.deb .rpm .tar.gz"]
    end
    
    CXX_COMMON --> VCPKG
    VCPKG --> CMAKE_MAIN
    REMILL --> CMAKE_MAIN
    
    CMAKE_MAIN --> CMAKE_OPTIONS
    CMAKE_MAIN --> CMAKE_CCACHE
    CMAKE_MAIN --> CMAKE_SYSTEM
    CMAKE_OPTIONS --> CMAKE_PACKAGING
    
    CMAKE_MAIN --> LIBRARIES
    CMAKE_MAIN --> LIB_DIR
    CMAKE_MAIN --> BIN_DIR
    CMAKE_OPTIONS --> TESTS_DIR
    
    LIB_DIR --> ANVILL_LIB
    BIN_DIR --> ANVILL_TOOLS
    TESTS_DIR --> TEST_EXEC
    CMAKE_PACKAGING --> PACKAGES
```

Sources: [CMakeLists.txt:9-75](), [scripts/build.sh:16-26]()

### CMake Configuration Options

The build system exposes several configuration options controlled through CMake variables:

| Option | Default | Description |
|--------|---------|-------------|
| `ANVILL_ENABLE_INSTALL` | OFF | Enable installation targets and export configuration |
| `ANVILL_ENABLE_TESTS` | OFF | Build and register unit tests with CTest |
| `CMAKE_TOOLCHAIN_FILE` | (required) | Path to VCPKG toolchain file |
| `VCPKG_TARGET_TRIPLET` | (platform-specific) | VCPKG triplet: x64-linux-rel, x64-osx-rel |
| `remill_DIR` | (required) | Path to Remill CMake config |

The [cmake/options.cmake]() file defines these options and their default values. The [CMakeLists.txt:62-67]() section conditionally enables testing infrastructure based on `ANVILL_ENABLE_TESTS`.

### Build Scripts

Two primary build approaches are supported:

**1. Manual CMake Configuration**

```bash
# Configure Remill
cmake -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake \
  -DVCPKG_TARGET_TRIPLET=x64-linux-rel \
  /path/to/anvill/remill

# Build and install Remill
cmake --build . --target install

# Configure Anvill
cmake -G Ninja \
  -DANVILL_ENABLE_INSTALL=true \
  -DANVILL_ENABLE_TESTS=true \
  -Dremill_DIR=/path/to/remill/lib/cmake/remill \
  -DCMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake \
  -DVCPKG_TARGET_TRIPLET=x64-linux-rel \
  /path/to/anvill

# Build
cmake --build .
```

Sources: [.github/workflows/build.yml:228-291]()

**2. Automated Build Script**

The [scripts/build.sh]() script automates the entire process:

```bash
./scripts/build.sh \
  --prefix /usr/local \
  --llvm-version 15 \
  --build-dir ./anvill-build \
  --install
```

The script handles:
- OS detection and VCPKG package selection ([scripts/build.sh:141-167]())
- Downloading pre-built cxx-common packages ([scripts/build.sh:105-139]())
- Building Remill dependency ([scripts/build.sh:229-254]())
- Configuring and building Anvill ([scripts/build.sh:256-286]())
- Creating distribution packages ([scripts/build.sh:301-334]())

Sources: [scripts/build.sh:1-472]()

## Testing Infrastructure

Anvill employs a multi-tier testing strategy with unit tests for individual components and integration tests against benchmark datasets. The testing infrastructure validates both the Python specification generation layer and the C++ lifting backend.

```mermaid
graph TB
    subgraph "Unit Tests"
        DOCTEST["doctest Framework<br/>C++ unit tests"]
        TEST_DIR["tests/<br/>Test source files"]
        CTEST["CTest<br/>Test runner"]
    end
    
    subgraph "Integration Tests"
        ANGHA_1K["AnghaBench-1K<br/>1000 functions × 4 architectures"]
        AMP_BINS["AMP Challenge Binaries<br/>Real-world test programs"]
        GHIDRA_TESTS["Ghidra Spec Generation<br/>irene3 plugin tests"]
    end
    
    subgraph "Test Execution Scripts"
        ANGHA_SCRIPT["scripts/test-angha-1k.sh<br/>Roundtrip testing"]
        AMP_SCRIPT["scripts/test-amp-challenge-bins.sh<br/>Challenge binary testing"]
        LIFTING_CI["libraries/lifting-tools-ci/<br/>Test harness infrastructure"]
    end
    
    subgraph "Test Configuration"
        ANGHA_SETTINGS["ci/angha_1k_test_settings.json<br/>Known failures/timeouts"]
        AMP_SETTINGS["ci/challenge_bins_test_settings.json<br/>Go binary exclusions"]
    end
    
    subgraph "Results Validation"
        STATS_MODULE["stats.Stats()<br/>Python statistics module"]
        STATS_JSON["stats.json<br/>Per-phase results"]
    end
    
    TEST_DIR --> DOCTEST
    DOCTEST --> CTEST
    
    ANGHA_SCRIPT --> ANGHA_1K
    AMP_SCRIPT --> AMP_BINS
    ANGHA_SCRIPT --> LIFTING_CI
    AMP_SCRIPT --> LIFTING_CI
    
    ANGHA_SETTINGS --> ANGHA_SCRIPT
    AMP_SETTINGS --> AMP_SCRIPT
    
    ANGHA_SCRIPT --> STATS_MODULE
    AMP_SCRIPT --> STATS_MODULE
    STATS_MODULE --> STATS_JSON
```

Sources: [scripts/test-angha-1k.sh:1-151](), [scripts/test-amp-challenge-bins.sh:1-147](), [CMakeLists.txt:62-74]()

### Unit Tests

Unit tests are implemented using the doctest framework and integrated with CMake's CTest system:

1. **Building with Tests**: Enable via `-DANVILL_ENABLE_TESTS=true` during CMake configuration ([CMakeLists.txt:62-67]())
2. **Running Tests**: Execute `ctest -V` in the build directory or `cmake --build . --target test`
3. **Test Organization**: Test files are located in [tests/]() directory and automatically registered with CTest

The CI workflow runs unit tests on every build ([.github/workflows/build.yml:328-336]()) with `CTEST_OUTPUT_ON_FAILURE=1` to display detailed failure information.

### Integration Tests

Integration tests validate the end-to-end decompilation pipeline by processing real binaries:

**AnghaBench-1K Testing**

The [scripts/test-angha-1k.sh]() script tests against a curated dataset of 1000 functions per architecture:

```bash
./scripts/test-angha-1k.sh \
  --python-cmd "python3 -m anvill" \
  --decompile-cmd "anvill-decompile-spec"
```

The test workflow:
1. Fetches pre-compiled binaries from lifting-tools-ci dataset ([scripts/test-angha-1k.sh:109]())
2. Runs specification generation for each architecture (x86, amd64, armv7, arm64)
3. Decompiles specifications to LLVM IR
4. Validates results against [ci/angha_1k_test_settings.json]() known failures
5. Reports statistics via the Stats module ([scripts/test-angha-1k.sh:26-43]())

**AMP Challenge Binaries Testing**

The [scripts/test-amp-challenge-bins.sh]() script tests against more complex real-world binaries:

```bash
./scripts/test-amp-challenge-bins.sh \
  --ghidra-install-dir ~/ghidra_10.1.5_PUBLIC/ \
  --decompile-cmd "anvill-decompile-spec"
```

This test suite uses Ghidra-based specification generation via the irene3 plugin and validates lifting quality on challenge programs. Known issues (e.g., Go binaries) are excluded via [ci/challenge_bins_test_settings.json]().

Sources: [scripts/test-angha-1k.sh:104-151](), [scripts/test-amp-challenge-bins.sh:98-147](), [ci/angha_1k_test_settings.json:1-12](), [ci/challenge_bins_test_settings.json:1-21]()

### Running Tests Locally

To run the complete test suite locally:

```bash
# 1. Build with tests enabled
cmake -DANVILL_ENABLE_TESTS=true -G Ninja /path/to/anvill
cmake --build . --target test

# 2. Install anvill
sudo cmake --build . --target install

# 3. Install test dependencies
python3 -m pip install -r libraries/lifting-tools-ci/requirements.txt

# 4. Run integration tests
./scripts/test-angha-1k.sh
```

The test framework uses the Stats class from lifting-tools-ci to track successes, failures, and ignored tests. Results are written to JSON files for analysis ([scripts/test-angha-1k.sh:130-139]()).

Sources: [README.md:99-102](), [scripts/test-angha-1k.sh:85-151]()

## CI/CD Pipeline Overview

The Anvill CI/CD pipeline is implemented via GitHub Actions and provides automated building, testing, packaging, and release management across multiple platforms and LLVM versions.

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push/PR to any branch"]
        TAG["Tag push (vX.Y.Z)"]
    end
    
    subgraph "Workflow Jobs"
        CLEANUP["cleanup_stale_workflows<br/>Cancel old runs"]
        LINUX["build_linux<br/>Matrix: Ubuntu 20.04 × LLVM 14/15"]
        MACOS["build_macos<br/>Matrix: macOS 11 × LLVM 14/15"]
        DOCKER["Docker_Linux<br/>Build container images"]
        RELEASE["release_packages<br/>Create GitHub release"]
    end
    
    subgraph "Build Steps (per matrix cell)"
        SETUP_PATHS["Setup Build Paths<br/>build/, install/, downloads/"]
        CACHE["Restore Caches<br/>VCPKG + ccache"]
        CLONE_REPOS["Clone Repositories<br/>anvill + irene3"]
        DOWNLOAD_DEPS["Download cxx-common<br/>Pre-built VCPKG packages"]
        BUILD_REMILL["Build Remill<br/>CMake + Ninja"]
        BUILD_ANVILL["Build Anvill<br/>CMake + Ninja"]
        RUN_TESTS["Run Tests<br/>CTest + Integration"]
        CREATE_PACKAGES["Create Packages<br/>CPack: .deb .rpm .tar.gz"]
    end
    
    subgraph "Artifacts & Release"
        DEB["DEB Package"]
        RPM["RPM Package"]
        TGZ["TGZ Package"]
        DOCKER_IMAGES["Docker Images<br/>dist + binja"]
        GH_RELEASE["GitHub Release<br/>Draft with changelog"]
    end
    
    PUSH --> CLEANUP
    TAG --> CLEANUP
    
    CLEANUP --> LINUX
    CLEANUP --> MACOS
    CLEANUP --> DOCKER
    
    LINUX --> SETUP_PATHS
    SETUP_PATHS --> CACHE
    CACHE --> CLONE_REPOS
    CLONE_REPOS --> DOWNLOAD_DEPS
    DOWNLOAD_DEPS --> BUILD_REMILL
    BUILD_REMILL --> BUILD_ANVILL
    BUILD_ANVILL --> RUN_TESTS
    RUN_TESTS --> CREATE_PACKAGES
    
    CREATE_PACKAGES --> DEB
    CREATE_PACKAGES --> RPM
    CREATE_PACKAGES --> TGZ
    DOCKER --> DOCKER_IMAGES
    
    LINUX --> RELEASE
    MACOS --> RELEASE
    TAG --> RELEASE
    
    DEB --> GH_RELEASE
    RPM --> GH_RELEASE
    TGZ --> GH_RELEASE
    DOCKER_IMAGES --> GH_RELEASE
```

Sources: [.github/workflows/build.yml:1-754]()

### Build Matrix Configuration

The CI system builds Anvill across multiple configurations defined in the workflow matrix ([.github/workflows/build.yml:50-58]()):

**Linux Builds**
- **Container**: `vcpkg-builder-ubuntu:20.04`
- **LLVM Versions**: 14, 15
- **Binary Ninja**: headless 3.1.3479
- **cxx-common**: v0.2.16

**macOS Builds**
- **Runner**: macOS-11
- **LLVM Versions**: 14, 15
- **cxx-common**: v0.2.16

Each matrix cell executes independently, producing platform-specific packages.

### Build Acceleration

The CI pipeline employs several strategies to minimize build time:

1. **VCPKG Caching**: Pre-built dependencies are cached by key `gitmodules_${platform}_${llvm}_${cxxcommon}_${sha}` ([.github/workflows/build.yml:95-115]())
2. **ccache Integration**: Compilation cache persists across builds ([.github/workflows/build.yml:106-115]())
3. **Parallel Builds**: Build job count set to `$(nproc) + 1` on Linux, `$(sysctl -n hw.logicalcpu) + 1` on macOS ([.github/workflows/build.yml:215-219]())

### Testing in CI

The CI workflow runs comprehensive testing after each build:

1. **Unit Tests**: Via CTest with verbose output ([.github/workflows/build.yml:328-336]())
2. **Integration Tests**: AMP Challenge Binaries with Ghidra spec generation ([.github/workflows/build.yml:366-376]())
3. **Package Installation**: Validates .deb package via `dpkg -i` ([.github/workflows/build.yml:362-364]())

Test configurations are loaded from [ci/angha_1k_test_settings.json]() and [ci/challenge_bins_test_settings.json]() to handle known failures.

Sources: [.github/workflows/build.yml:328-403]()

### Packaging and Release

**Package Generation**

Packages are created using CPack with configuration from [packaging/main.cmake]():

```bash
cpack -D ANVILL_DATA_PATH="${DESTDIR}" \
      -R ${version} \
      --config "${SRC_DIR}/packaging/main.cmake"
```

This produces three package formats:
- **DEB**: Debian/Ubuntu packages
- **RPM**: Red Hat/Fedora packages  
- **TGZ**: Universal tarball archives

Version numbers are derived from git tags: `${tag:1}.${commit_sha:0-7}` ([.github/workflows/build.yml:342-351]())

**Docker Images**

The [Dockerfile]() defines a multi-stage build producing two image variants:

1. **dist** (default): Minimal runtime with `anvill-decompile-spec` entrypoint ([Dockerfile:105-120]())
2. **binja**: Includes Binary Ninja integration for specification generation ([Dockerfile:122-133]())

The Docker build process ([.github/workflows/build.yml:736-754]()):
```bash
docker build . \
  -t anvill-llvm${LLVM}-ubuntu${UBUNTU}-${ARCH}:latest \
  --target=dist \
  --build-arg LLVM_VERSION=${LLVM}
```

**Release Automation**

On tag pushes matching `refs/tags/*`, the `release_packages` job:
1. Downloads all build artifacts ([.github/workflows/build.yml:687-688]())
2. Generates changelog via [scripts/generate_changelog.sh]() ([.github/workflows/build.yml:681-685]())
3. Creates draft GitHub release ([.github/workflows/build.yml:690-702]())
4. Uploads platform-grouped packages ([.github/workflows/build.yml:704-734]())

Sources: [.github/workflows/build.yml:668-734](), [Dockerfile:1-137]()

## Contributing Workflow

### Code Organization

Understanding the codebase structure is essential for effective contributions:

```
anvill/
├── CMakeLists.txt              # Root build configuration
├── cmake/                      # Build system modules
│   ├── options.cmake           # User-configurable options
│   ├── ccache.cmake            # Compilation caching
│   ├── system.cmake            # Platform detection
│   └── packaging.cmake         # CPack configuration
├── lib/                        # C++ backend implementation
├── bin/                        # Command-line tools
├── tests/                      # Unit tests
├── python/anvill/              # Python frontend
│   ├── binja/                  # Binary Ninja integration
│   └── ida/                    # IDA Pro integration
├── scripts/                    # Build and test scripts
│   ├── build.sh                # Automated build script
│   ├── test-angha-1k.sh        # Integration testing
│   └── test-amp-challenge-bins.sh
├── ci/                         # CI configuration files
├── libraries/                  # Third-party dependencies
│   ├── lifting-tools-ci/       # Testing infrastructure
│   └── remill/                 # Instruction semantics (submodule)
└── .github/workflows/          # GitHub Actions workflows
```

Sources: [CMakeLists.txt:23-74](), [README.md:1-132]()

### Common Development Tasks

**Adding a New Test**

1. Create test file in `tests/` directory using doctest macros
2. Tests are automatically discovered if `ANVILL_ENABLE_TESTS` is enabled
3. Run `ctest -V` to execute new tests

**Modifying the Python Frontend**

1. Edit files in `python/anvill/`
2. No recompilation needed - Python changes are immediately active
3. Validate with integration tests: `./scripts/test-angha-1k.sh`

**Changing C++ Backend Code**

1. Modify files in `lib/` or `bin/`
2. Rebuild: `cmake --build build`
3. Run unit tests: `cd build && ctest -V`
4. Install: `cmake --build build --target install`
5. Run integration tests to verify lifting correctness

**Testing Against Custom Binaries**

Use the lifting-tools-ci framework directly:

```bash
python3 libraries/lifting-tools-ci/tool_run_scripts/anvill.py \
  --anvill-decompile "anvill-decompile-spec" \
  --input-dir /path/to/binaries \
  --output-dir /path/to/results \
  --run-name "custom-test" \
  --dump-stats
```

Sources: [scripts/test-angha-1k.sh:118-128]()

### Development Best Practices

1. **Use ccache**: Configure via `cmake -DCMAKE_C_COMPILER_LAUNCHER=ccache -DCMAKE_CXX_COMPILER_LAUNCHER=ccache`
2. **Enable verbose output**: Add `-DCMAKE_VERBOSE_MAKEFILE=True` to diagnose build issues
3. **Test across LLVM versions**: Verify compatibility with both LLVM 14 and 15
4. **Run integration tests**: Always validate with at least AnghaBench-1K before submitting PRs
5. **Check formatting**: Follow existing code style in the repository
6. **Update tests**: Add or modify test cases for new functionality

### Building Documentation

This wiki and other documentation should be updated when:
- Adding new command-line options
- Introducing new CMake configuration variables
- Changing the specification format
- Modifying the optimization pipeline
- Adding new calling convention support

Sources: [CMakeLists.txt:58-67](), [.github/workflows/build.yml:27-46]()

---

