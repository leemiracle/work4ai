<!-- source: DeepWiki mcp.deepwiki.com · repo lballabio/QuantLib · page 6 CI/CD Infrastructure · fetched 2026-11-12 -->

# CI/CD Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cmake-latest-runners.yml](.github/workflows/cmake-latest-runners.yml)
- [.github/workflows/cmake.yml](.github/workflows/cmake.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/coveralls.yml](.github/workflows/coveralls.yml)
- [.github/workflows/devenv-images.yml](.github/workflows/devenv-images.yml)
- [.github/workflows/doxygen.yml](.github/workflows/doxygen.yml)
- [.github/workflows/filelists.yml](.github/workflows/filelists.yml)
- [.github/workflows/headers.yml](.github/workflows/headers.yml)
- [.github/workflows/linux-full-tests.yml](.github/workflows/linux-full-tests.yml)
- [.github/workflows/linux-nondefault.yml](.github/workflows/linux-nondefault.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/macos-nondefault.yml](.github/workflows/macos-nondefault.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/msvc-all-configs.yml](.github/workflows/msvc-all-configs.yml)
- [.github/workflows/msvc-analysis.yml](.github/workflows/msvc-analysis.yml)
- [.github/workflows/msvc-nondefault.yml](.github/workflows/msvc-nondefault.yml)
- [.github/workflows/msvc.yml](.github/workflows/msvc.yml)
- [.github/workflows/sanitizer.yml](.github/workflows/sanitizer.yml)
- [.github/workflows/test-times.yml](.github/workflows/test-times.yml)
- [CMakePresets.json](CMakePresets.json)
- [dockerfiles/ci.Dockerfile](dockerfiles/ci.Dockerfile)

</details>



## Purpose and Scope

This document describes the continuous integration and continuous deployment (CI/CD) infrastructure that validates QuantLib across multiple platforms, compilers, and configurations. The system uses GitHub Actions workflows to automate compilation, testing, and analysis on every code change.

For information about the build systems themselves (Autotools, CMake, Visual Studio), see [Build Systems](#4.1). For details about the test suite structure and execution, see [Testing Framework](#5).

## Overview

The CI/CD system consists of 19 GitHub Actions workflow files in [.github/workflows/]() that validate code quality through compilation, testing, and static analysis. The workflows are organized into three tiers:

- **Standard workflows**: Run on every push and pull request for fast feedback
- **Extended workflows**: Run weekly via cron schedule to test comprehensive compiler/configuration matrices
- **Analysis workflows**: Run weekly to perform static analysis, sanitizer checks, and coverage reporting

All Linux workflows use Docker containers from `ghcr.io/lballabio/quantlib-devenv` with pre-installed compilers and Boost libraries.

**Sources**: [.github/workflows/linux.yml](), [.github/workflows/linux-full-tests.yml](), [.github/workflows/cmake.yml]()

## Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["git push to any branch"]
        PR["Pull Request"]
        SCHEDULE["Cron Schedule<br/>(weekly, Sunday 00:00 UTC)"]
        MANUAL["workflow_dispatch<br/>(manual trigger)"]
    end
    
    subgraph "Standard Workflows"
        LINUX_STD["linux.yml<br/>8 configurations"]
        MACOS_STD["macos.yml<br/>macos-14, macos-15"]
        CMAKE_STD["cmake.yml<br/>Linux/macOS/Windows"]
        MSVC_STD["msvc.yml<br/>v142/v143 toolsets"]
        HEADERS["headers.yml<br/>single header compile"]
        FILELISTS["filelists.yml<br/>file list validation"]
        TESTIMES["test-times.yml<br/>test speed categorization"]
        DOXYGEN_STD["doxygen.yml<br/>doc generation check"]
    end
    
    subgraph "Extended Workflows"
        LINUX_FULL["linux-full-tests.yml<br/>37 configurations"]
        LINUX_NONDEFAULT["linux-nondefault.yml<br/>non-default flags"]
        MACOS_NONDEFAULT["macos-nondefault.yml<br/>non-default flags"]
        MSVC_NONDEFAULT["msvc-nondefault.yml<br/>Win32 + x64 platforms"]
        MSVC_ALLCONFIGS["msvc-all-configs.yml<br/>Debug + static runtime"]
        CMAKE_LATEST["cmake-latest-runners.yml<br/>C++17/20/23 standards"]
    end
    
    subgraph "Analysis Workflows"
        COVERALLS["coveralls.yml<br/>code coverage"]
        SANITIZER["sanitizer.yml<br/>address/thread/UB"]
        CODEQL["codeql-analysis.yml<br/>static analysis"]
        MSVC_ANALYSIS["msvc-analysis.yml<br/>MSVC static analysis"]
    end
    
    PUSH --> LINUX_STD
    PUSH --> MACOS_STD
    PUSH --> CMAKE_STD
    PUSH --> MSVC_STD
    PUSH --> HEADERS
    PUSH --> FILELISTS
    PUSH --> TESTIMES
    PUSH --> DOXYGEN_STD
    
    PR --> LINUX_STD
    PR --> MACOS_STD
    PR --> CMAKE_STD
    PR --> MSVC_STD
    PR --> HEADERS
    PR --> FILELISTS
    PR --> TESTIMES
    PR --> DOXYGEN_STD
    PR --> COVERALLS
    
    SCHEDULE --> LINUX_FULL
    SCHEDULE --> LINUX_NONDEFAULT
    SCHEDULE --> MACOS_NONDEFAULT
    SCHEDULE --> MSVC_NONDEFAULT
    SCHEDULE --> MSVC_ALLCONFIGS
    SCHEDULE --> CMAKE_LATEST
    SCHEDULE --> SANITIZER
    SCHEDULE --> CODEQL
    SCHEDULE --> MSVC_ANALYSIS
    
    MANUAL --> LINUX_FULL
    MANUAL --> LINUX_NONDEFAULT
    MANUAL --> MACOS_NONDEFAULT
    MANUAL --> MSVC_NONDEFAULT
    MANUAL --> MSVC_ALLCONFIGS
    MANUAL --> CMAKE_LATEST
    MANUAL --> SANITIZER
    MANUAL --> CODEQL
    MANUAL --> MSVC_ANALYSIS
    MANUAL --> COVERALLS
```

**Sources**: [.github/workflows/linux.yml:2-7](), [.github/workflows/linux-full-tests.yml:2-6](), [.github/workflows/sanitizer.yml:2-6]()

## Trigger Mechanisms

The workflows use four distinct trigger types defined in their `on` clauses:

| Trigger Type | Syntax | Workflows | Purpose |
|--------------|--------|-----------|---------|
| Push | `push: branches: ['**']` | 8 standard workflows | Fast feedback on every commit |
| Pull Request | `pull_request` | 8 standard workflows + coveralls | PR validation |
| Weekly Schedule | `schedule: cron: '0 0 * * 0'` | 9 extended workflows | Comprehensive testing |
| Manual Dispatch | `workflow_dispatch` | All extended workflows | On-demand execution |

The standard workflows execute in ~15-30 minutes, while extended workflows can take 2-3 hours due to exhaustive matrix coverage.

**Sources**: [.github/workflows/linux.yml:2-7](), [.github/workflows/linux-full-tests.yml:2-6](), [.github/workflows/coveralls.yml:2-8]()

## Platform and Compiler Matrix

```mermaid
graph LR
    subgraph "Linux Ubuntu"
        DOCKER_IMAGES["Docker Images<br/>ghcr.io/lballabio/quantlib-devenv"]
        
        GCC8["gcc 8.3<br/>cosmic<br/>Boost 1.72"]
        GCC9["gcc 9.3<br/>focal<br/>Boost 1.78"]
        GCC11["gcc 11.4<br/>jammy<br/>Boost 1.82"]
        GCC13["gcc 13.3<br/>noble<br/>Boost 1.89"]
        GCC15["gcc 15.x<br/>questing"]
        
        CLANG7["Clang 7<br/>cosmic<br/>Boost 1.72"]
        CLANG10["Clang 10<br/>focal<br/>Boost 1.78"]
        CLANG14["Clang 14<br/>jammy<br/>Boost 1.82"]
        CLANG18["Clang 18<br/>noble<br/>Boost 1.89"]
        CLANG21["Clang 21<br/>resolute"]
        
        DOCKER_IMAGES --> GCC8
        DOCKER_IMAGES --> GCC9
        DOCKER_IMAGES --> GCC11
        DOCKER_IMAGES --> GCC13
        DOCKER_IMAGES --> GCC15
        DOCKER_IMAGES --> CLANG7
        DOCKER_IMAGES --> CLANG10
        DOCKER_IMAGES --> CLANG14
        DOCKER_IMAGES --> CLANG18
        DOCKER_IMAGES --> CLANG21
    end
    
    subgraph "macOS"
        MACOS14["macos-14<br/>Apple Silicon"]
        MACOS15["macos-15<br/>Apple Silicon"]
        
        APPLECLANG["Apple Clang<br/>from Xcode"]
        
        MACOS14 --> APPLECLANG
        MACOS15 --> APPLECLANG
    end
    
    subgraph "Windows"
        WIN2022["windows-2022<br/>GitHub Runner"]
        
        MSVC_V142["MSVC v142<br/>VS 2019<br/>Boost 1.77"]
        MSVC_V143["MSVC v143<br/>VS 2022<br/>Boost 1.90"]
        
        WIN2022 --> MSVC_V142
        WIN2022 --> MSVC_V143
    end
```

The full test matrix spans:
- **GCC**: versions 8, 9, 10, 11, 12, 13, 14, 15 (8 versions)
- **Clang**: versions 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21 (15 versions)
- **MSVC**: v142 (VS 2019), v143 (VS 2022) (2 toolsets)
- **C++ Standards**: C++17, C++20, C++23, C++26 (4 standards)
- **Platforms**: x64 (all), Win32 (Windows only)

**Sources**: [.github/workflows/linux-full-tests.yml:13-127](), [.github/workflows/macos.yml:9-13](), [.github/workflows/msvc.yml:13-21]()

## Docker Infrastructure

Linux workflows use pre-built Docker images to ensure reproducible environments. The images are built via [.github/workflows/devenv-images.yml]() and hosted at GitHub Container Registry.

### Image Tags

Each Ubuntu release codename maps to a specific Docker tag:

| Tag | Ubuntu Version | GCC Version | Clang Version | Boost Version |
|-----|----------------|-------------|---------------|---------------|
| `cosmic` | 18.10 | 8.3 | 7 | 1.72 |
| `focal` | 20.04 LTS | 9.3 | 10 | 1.78 |
| `jammy` | 22.04 LTS | 11.4 | 14 | 1.82 |
| `noble` | 24.04 LTS | 13.3 | 18 | 1.89 |
| `questing` | 25.04 | 15.x | 20 | latest |
| `rolling` | Latest | Latest | Latest | latest |

**Sources**: [.github/workflows/linux.yml:151](), [.github/workflows/devenv-images.yml:9-42]()

### Dockerfile

The [dockerfiles/ci.Dockerfile]() builds images with:

```dockerfile
# Core build tools
build-essential wget libbz2-dev autoconf automake libtool ccache cmake clang git

# Boost compilation from source
./bootstrap.sh
./b2 --without-python --prefix=/usr -j 4 link=shared runtime-link=shared install
```

**Sources**: [dockerfiles/ci.Dockerfile:6-21]()

## Build System Integration

The CI workflows support all three QuantLib build systems:

### Autotools Workflow

Used by [.github/workflows/linux.yml]() and [.github/workflows/macos.yml]():

```bash
./autogen.sh
./configure --disable-static ${{ matrix.configureflags }} \
    CC="ccache ${{ matrix.cc }}" \
    CXX="ccache ${{ matrix.cxx }}" \
    CXXFLAGS="-O2 -g0 -Wall -Wno-unknown-pragmas -Werror ${{ matrix.cxxflags }}"
make -j 4
```

**Sources**: [.github/workflows/linux.yml:166-170]()

### CMake Workflow

Used by [.github/workflows/cmake.yml]():

```bash
cmake .. -GNinja \
    -DBOOST_ROOT=/usr \
    -DCMAKE_BUILD_TYPE=Release \
    -DQL_COMPILE_WARNING_AS_ERROR=ON \
    -DCMAKE_CXX_COMPILER_LAUNCHER=ccache
cmake --build . --verbose
```

**Sources**: [.github/workflows/cmake.yml:29-31]()

### Visual Studio Workflow

Used by [.github/workflows/msvc.yml]():

```cmd
msbuild ./QuantLib.sln /verbosity:normal \
    /property:Configuration=Release \
    /property:Platform=x64 \
    /property:PlatformToolset=${{ matrix.toolset }}
```

**Sources**: [.github/workflows/msvc.yml:45]()

## CMake Presets

The [CMakePresets.json]() file defines 30+ configuration presets for different platforms and build types:

```mermaid
graph TB
    subgraph "Base Presets (hidden)"
        WINDOWS_BASE["windows-base<br/>x64 architecture"]
        WINDOWS_MSVC["windows-msvc-base<br/>cl.exe compiler"]
        WINDOWS_CLANG["windows-clang-base<br/>clang-cl.exe"]
        LINUX_BASE["linux-base<br/>condition: hostSystemName==Linux"]
        LINUX_GCC["linux-gcc-base<br/>g++ compiler"]
        LINUX_CLANG["linux-clang-base<br/>clang++ compiler"]
        APPLE_BASE["apple-arm64-base<br/>arm64 architecture"]
        
        NINJA["ninja<br/>generator: Ninja"]
        MAKE["make<br/>generator: Unix Makefiles"]
        
        RELEASE["_release<br/>CMAKE_BUILD_TYPE=Release"]
        DEBUG["_debug<br/>CMAKE_BUILD_TYPE=Debug"]
        RELWITHDEBINFO["_relwithdebinfo<br/>CMAKE_BUILD_TYPE=RelWithDebInfo"]
    end
    
    subgraph "Concrete Presets"
        LINUX_GCC_DEBUG["linux-gcc-debug<br/>inherits: linux-gcc-base + make + _debug"]
        LINUX_GCC_RELEASE["linux-gcc-release"]
        LINUX_CLANG_NINJA_RELEASE["linux-clang-ninja-release<br/>inherits: ninja + linux-clang-release"]
        WINDOWS_MSVC_RELEASE["windows-msvc-release<br/>inherits: windows-msvc-base + ninja + _release"]
    end
    
    subgraph "CI-Specific Presets"
        LINUX_CI_NONSTANDARD["linux-ci-build-with-nonstandard-options<br/>QL_ENABLE_SESSIONS=ON<br/>QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN=ON<br/>QL_USE_INDEXED_COUPON=ON"]
        WINDOWS_CI_NONSTANDARD["windows-ci-build-with-nonstandard-options<br/>CMAKE_UNITY_BUILD=ON<br/>QL_HIGH_RESOLUTION_DATE=ON"]
        LINUX_CI_CLANG_TIDY["linux-ci-build-with-clang-tidy<br/>QL_USE_CLANG_TIDY=ON<br/>CMAKE_UNITY_BUILD=ON"]
    end
    
    LINUX_GCC --> LINUX_GCC_DEBUG
    LINUX_GCC --> LINUX_GCC_RELEASE
    LINUX_CLANG --> LINUX_CLANG_NINJA_RELEASE
    WINDOWS_MSVC --> WINDOWS_MSVC_RELEASE
    
    LINUX_GCC_RELEASE -.inherits.-> LINUX_CI_NONSTANDARD
    WINDOWS_MSVC_RELEASE -.inherits.-> WINDOWS_CI_NONSTANDARD
    LINUX_GCC -.inherits.-> LINUX_CI_CLANG_TIDY
```

The presets use inheritance to compose configurations:

**Sources**: [CMakePresets.json:1-360]()

### CI Presets

Two special presets are used in CI workflows:

#### linux-ci-build-with-nonstandard-options

Used by [.github/workflows/cmake.yml:59]():

```json
{
  "QL_ENABLE_SESSIONS": "ON",
  "QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN": "ON",
  "QL_HIGH_RESOLUTION_DATE": "ON",
  "QL_FASTER_LAZY_OBJECTS": "OFF",
  "QL_THROW_IN_CYCLES": "ON",
  "QL_NULL_AS_FUNCTIONS": "ON",
  "QL_USE_INDEXED_COUPON": "ON",
  "QL_USE_STD_SHARED_PTR": "ON",
  "QL_USE_STD_ANY": "OFF",
  "QL_USE_STD_OPTIONAL": "OFF"
}
```

**Sources**: [CMakePresets.json:289-308]()

#### windows-ci-build-with-nonstandard-options

Used by [.github/workflows/cmake.yml:183]():

```json
{
  "CMAKE_UNITY_BUILD": "ON",
  "CMAKE_CXX_COMPILER_LAUNCHER": "sccache"
}
```

**Sources**: [CMakePresets.json:311-329]()

## Configuration Testing Matrix

The standard workflows test 8 selected configurations, while extended workflows test all configurations comprehensively.

### Standard Matrix Configurations

Defined in [.github/workflows/linux.yml:13-150]():

| Configuration | Compiler | Tag | Purpose |
|--------------|----------|-----|---------|
| gcc 9.3 | gcc/g++ | focal | Older LTS baseline |
| gcc 11.4 | gcc/g++ | jammy | Current LTS |
| gcc 13.3 | gcc/g++ | noble | Latest stable + tests |
| gcc 15.x | gcc/g++ | questing | Bleeding edge + tests |
| Clang 10 | clang/clang++ | focal | Older Clang |
| Clang 14 | clang/clang++ | jammy | LTS Clang |
| Clang 18 | clang/clang++ | noble | Recent Clang + tests |
| Clang 21 | clang/clang++ | resolute | Latest Clang + tests |
| C++17 mode | gcc/g++ | rolling | `CXXFLAGS=-std=c++17` |
| C++20 mode | gcc/g++ | rolling | `CXXFLAGS=-std=c++20` |
| C++23 mode | gcc/g++ | rolling | `CXXFLAGS=-std=c++23` |
| C++26 mode | gcc/g++ | rolling | `CXXFLAGS=-std=c++26` |
| Unity build | gcc/g++ | rolling | `--enable-unity-build` |
| Intraday | gcc/g++ | rolling | `--enable-intraday` + tests |
| Throwing in cycles | gcc/g++ | rolling | `--enable-throwing-in-cycles` + tests |
| Indexed coupons | gcc/g++ | rolling | `--enable-indexed-coupons` + tests |
| Standard Library classes | gcc/g++ | rolling | `--enable-std-classes` + tests |
| Thread-safe observer | gcc/g++ | rolling | `--enable-thread-safe-observer-pattern` + tests |
| Sessions | gcc/g++ | rolling | `--enable-sessions` + tests |
| OpenMP | gcc/g++ | rolling | `--enable-openmp` + tests |
| Parallel test runner | gcc/g++ | rolling | `--enable-parallel-unit-test-runner` + tests |
| Null as functions | gcc/g++ | rolling | `--enable-null-as-functions` + tests |

Configurations marked with "+ tests" execute the full validation pipeline including `quantlib-test-suite` and example runs.

**Sources**: [.github/workflows/linux.yml:14-150]()

### Non-Default Configuration Testing

The [.github/workflows/linux-nondefault.yml]() workflow enables multiple non-default flags simultaneously:

```bash
./configure --disable-static \
    --enable-error-lines \
    --enable-error-functions \
    --enable-tracing \
    --enable-indexed-coupons \
    --enable-extra-safety-checks \
    --enable-sessions \
    --enable-thread-safe-observer-pattern \
    --enable-intraday \
    --disable-faster-lazy-objects \
    --enable-throwing-in-cycles \
    --enable-null-as-functions \
    ${{ matrix.configureflags }}
```

This configuration tests the interaction of multiple feature flags to catch conflicts.

**Sources**: [.github/workflows/linux-nondefault.yml:174]()

## Validation Pipeline

Each workflow executes a multi-stage validation pipeline:

```mermaid
graph TB
    CHECKOUT["actions/checkout@v6<br/>Clone repository"]
    
    CACHE["hendrikmuhs/ccache-action@v1.2<br/>Restore build cache<br/>key: workflow-compiler-ref"]
    
    COMPILER["Compiler version check<br/>gcc --version or clang --version"]
    
    BUILD["Build Stage<br/>./autogen.sh<br/>./configure<br/>make -j 4"]
    
    CONFIG_CHECK["Display configuration<br/>cat ql/config.hpp"]
    
    TESTS["Run unit tests<br/>./test-suite/quantlib-test-suite --log_level=message"]
    
    EXAMPLES["Run examples<br/>make check-examples"]
    
    GLOBAL_HEADER["Check global header<br/>compile test1.cpp and test2.cpp<br/>with #include <ql/quantlib.hpp>"]
    
    INSTALL["make install<br/>Test installed library"]
    
    CHECKOUT --> CACHE
    CACHE --> COMPILER
    COMPILER --> BUILD
    BUILD --> CONFIG_CHECK
    CONFIG_CHECK --> TESTS
    TESTS --> EXAMPLES
    EXAMPLES --> INSTALL
    INSTALL --> GLOBAL_HEADER
```

**Sources**: [.github/workflows/linux.yml:152-185]()

### Conditional Test Execution

Not all matrix configurations run tests. The `tests: true` flag in the matrix controls execution:

```yaml
- name: Run tests
  if: ${{ matrix.tests }}
  run: |
    ./test-suite/quantlib-test-suite --log_level=message
```

This allows fast-feedback configurations (compile-only) and thorough configurations (compile + test).

**Sources**: [.github/workflows/linux.yml:171-174]()

### Global Header Validation

All workflows that run tests also validate the global header [ql/quantlib.hpp]():

```bash
echo "#include <ql/quantlib.hpp>" > test1.cpp && echo "int main() { return 0; }" >> test1.cpp
echo "#include <ql/quantlib.hpp>" > test2.cpp
make install
${{ matrix.cxx }} -O2 -g0 -Wall -Wno-unknown-pragmas -Werror \
    `quantlib-config --cflags` test1.cpp test2.cpp `quantlib-config --libs`
```

This ensures:
1. The global header compiles without errors
2. The installed library links correctly
3. `quantlib-config` returns correct flags

**Sources**: [.github/workflows/linux.yml:179-185]()

## Caching Strategy

Build caching significantly reduces CI execution time using ccache (Linux/macOS) or sccache (Windows).

### Cache Key Hierarchy

```mermaid
graph TB
    PRIMARY["Primary Key<br/>workflow-compiler-${{github.ref}}"]
    
    FALLBACK1["Fallback 1<br/>workflow-compiler-refs/heads/master"]
    
    FALLBACK2["Fallback 2<br/>workflow-compiler-"]
    
    PRIMARY --> FALLBACK1
    FALLBACK1 --> FALLBACK2
```

The cache restoration follows this priority:
1. Exact match on current branch
2. Cache from master branch
3. Any cache for this workflow/compiler

**Sources**: [.github/workflows/linux.yml:154-161]()

### Cache Configuration

```yaml
- name: Cache
  uses: hendrikmuhs/ccache-action@v1.2
  with:
    key: linux-ci-build-${{ matrix.shortname }}-${{ github.ref }}
    restore-keys: |
      linux-ci-build-${{ matrix.shortname }}-${{ github.ref }}
      linux-ci-build-${{ matrix.shortname }}-refs/heads/master
      linux-ci-build-${{ matrix.shortname }}-
```

**Sources**: [.github/workflows/linux.yml:154-161]()

### Compiler Launcher Setup

The cache is used by wrapping the compiler:

```bash
# Autotools
./configure CC="ccache gcc" CXX="ccache g++"

# CMake
cmake -DCMAKE_CXX_COMPILER_LAUNCHER=ccache
```

**Sources**: [.github/workflows/linux.yml:168](), [.github/workflows/cmake.yml:29]()

## Static Analysis and Quality Gates

### Coverage Analysis

The [.github/workflows/coveralls.yml]() workflow measures code coverage:

```bash
# Compile with coverage instrumentation
./configure --disable-shared CXXFLAGS='-O1 -fprofile-arcs -ftest-coverage' LDFLAGS='-lgcov'

# Capture baseline
lcov --no-external --capture --initial --directory . --output-file ./tmp/lcov_base.info

# Run tests
./test-suite/quantlib-test-suite --log_level=message

# Capture runtime coverage
lcov --no-external --capture --directory . --output-file ./tmp/lcov_run.info

# Combine and filter
lcov --add-tracefile ./tmp/lcov_base.info --add-tracefile ./tmp/lcov_run.info --output-file ./tmp/lcov_total.info
lcov --remove ./tmp/lcov_total.info "$PWD/Examples/*" "$PWD/test-suite/*" --output-file ./coverage/lcov.info
```

Reports are uploaded to Coveralls via `coverallsapp/github-action@v2`.

**Sources**: [.github/workflows/coveralls.yml:18-42]()

### Sanitizer Checks

The [.github/workflows/sanitizer.yml]() workflow runs address, thread, and undefined behavior sanitizers:

#### Address and Undefined Behavior Sanitizer

```bash
./configure --disable-static \
    CXXFLAGS="-O2 -g0 -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer"
    
LSAN_OPTIONS=suppressions=.lsan.txt ./test-suite/quantlib-test-suite
```

**Sources**: [.github/workflows/sanitizer.yml:18]()

#### Thread Sanitizer

```bash
./configure --disable-static \
    --enable-sessions \
    --enable-thread-safe-observer-pattern \
    CXXFLAGS="-O2 -g0 -fsanitize=thread -fno-sanitize-recover=all"
```

**Sources**: [.github/workflows/sanitizer.yml:37]()

### CodeQL Analysis

The [.github/workflows/codeql-analysis.yml]() performs static security analysis:

```yaml
- name: Initialize CodeQL
  uses: github/codeql-action/init@v4
  with:
    languages: cpp

- name: Autobuild
  uses: github/codeql-action/autobuild@v4

- name: Perform CodeQL Analysis
  uses: github/codeql-action/analyze@v4
```

**Sources**: [.github/workflows/codeql-analysis.yml:23-52]()

### MSVC Static Analysis

The [.github/workflows/msvc-analysis.yml]() runs Microsoft's C++ Code Analysis:

```yaml
- name: Run MSVC Code Analysis
  uses: microsoft/msvc-code-analysis-action@v0.1.1
  env:
    CAExcludePath: C:\local\boost
  with:
    cmakeBuildDirectory: ${{ env.build }}
    buildConfiguration: Release
    ruleset: '${{ github.workspace }}/.msvc-analysis.ruleset'
```

Results are uploaded to GitHub Security tab as SARIF files.

**Sources**: [.github/workflows/msvc-analysis.yml:33-53]()

## Specialized Validation Workflows

### Single Header Compilation

The [.github/workflows/headers.yml]() workflow verifies every header can be compiled independently:

```bash
./tools/check_all_headers.sh
```

This catches missing includes and forward declarations.

**Sources**: [.github/workflows/headers.yml:25-29]()

### File List Consistency

The [.github/workflows/filelists.yml]() validates that CMakeLists.txt and Visual Studio projects contain the same source files as the Autotools build:

```bash
./tools/check_filelists.sh
```

**Sources**: [.github/workflows/filelists.yml:22-23]()

### Test Time Classification

The [.github/workflows/test-times.yml]() measures individual test execution times to categorize them as `--faster` or `--fast`:

```bash
./test-suite/quantlib-test-suite --logger=JUNIT,warning,faster.xml:HRF,message -- --faster
./test-suite/quantlib-test-suite --logger=JUNIT,warning,fast.xml:HRF,message -- --fast
./test-suite/quantlib-test-suite --logger=JUNIT,warning,all.xml:HRF,message

python ./tools/check_test_times.py
```

This ensures test speed categories remain accurate as tests evolve.

**Sources**: [.github/workflows/test-times.yml:30-46]()

### Documentation Generation

The [.github/workflows/doxygen.yml]() workflow verifies Doxygen can generate documentation without errors:

```bash
./configure --with-boost-include=$(brew --prefix)/include
make docs
```

It also validates that all headers have Doxygen comments:

```bash
./tools/check_all_header_docs.sh
```

**Sources**: [.github/workflows/doxygen.yml:17-32]()

## Windows-Specific Workflows

Windows workflows use MSBuild directly on Visual Studio solution files.

### Visual Studio Configuration

The [.github/workflows/msvc.yml]() workflow tests two toolsets:

| Toolset | Visual Studio Version | Boost Version |
|---------|----------------------|---------------|
| v142 | VS 2019 | 1.77 |
| v143 | VS 2022 | 1.90 |

Each toolset is tested in both unity build and single-file modes.

**Sources**: [.github/workflows/msvc.yml:13-21]()

### Local Properties Setup

Build configuration is controlled by copying preset property files:

```cmd
COPY .ci\VS${{ matrix.vsversion }}.props .\Build.props
COPY .ci\Unity.props .\Directory.Build.props  # if unity build
```

**Sources**: [.github/workflows/msvc.yml:36-42]()

### Platform Matrix

The [.github/workflows/msvc-nondefault.yml]() and [.github/workflows/msvc-all-configs.yml]() test multiple platforms:

- **x64**: 64-bit builds (standard)
- **Win32**: 32-bit builds (extended only)

And multiple runtime configurations:

- **Release**: Optimized build
- **Debug**: Debug symbols
- **Release (static runtime)**: `/MT` flag
- **Debug (static runtime)**: `/MTd` flag

**Sources**: [.github/workflows/msvc-all-configs.yml:13-14]()

## Summary

The QuantLib CI/CD infrastructure provides comprehensive validation through:

- **23 compiler versions** across 3 platforms
- **4 C++ standards** (C++17 through C++26)
- **30+ configuration combinations** via feature flags
- **Multiple build systems** (Autotools, CMake, MSBuild)
- **5 static analysis tools** (CodeQL, MSVC Analysis, sanitizers, coverage, header checks)
- **Parallel execution** via GitHub Actions matrix strategy
- **Intelligent caching** to minimize build times

This multi-layered approach ensures code quality and portability while maintaining fast feedback cycles for developers.

---

