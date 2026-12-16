<!-- source: DeepWiki mcp.deepwiki.com · repo AngeloD2022/jsxer · page 5 Build, Testing and CI · fetched 2026-11-16 -->

# Build, Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-release.yaml](.github/workflows/build-release.yaml)
- [.github/workflows/run-tests.yaml](.github/workflows/run-tests.yaml)
- [CMakeLists.txt](CMakeLists.txt)

</details>



## Purpose and Scope
This page provides a high-level overview of the build configuration, test execution framework, test asset compilation utilities, and Continuous Integration/Continuous Deployment (CI/CD) pipelines used in the `jsxer` codebase. 

As a parent page, it summarizes the architecture of the build and release infrastructure. For in-depth technical breakdowns, platform-specific steps, and implementation details, refer to the respective child pages:
- [CMake Build System](#5.1)
- [Test Suite and Fixtures](#5.2)
- [JS Test Runner Tool](#5.3)
- [CI/CD Workflows](#5.4)

---

## 5.1. CMake Build System
The project uses CMake (minimum version `3.26`) to manage compilation across multiple platforms (Windows, Linux, and macOS) [CMakeLists.txt:1-85](). External dependencies such as string formatting (`fmt`), logging (`plog`), and command-line parsing (`CLI11`) are automatically fetched and integrated using CMake's `FetchContent` module [CMakeLists.txt:8-36]().

CMake defines three primary build targets:
1. `jsxer-core`: A static library containing the core decompiler logic [CMakeLists.txt:104-136]().
2. `jsxer-dll`: A shared library exposing a C-compatible dynamic link interface [CMakeLists.txt:139-168]().
3. `jsxer-cli`: An executable command-line interface linking against `jsxer-core` and `CLI11` [CMakeLists.txt:171-202]().

Platform detection handles operating system flags and configures output library and binary extensions accordingly (`.exe`, `.dll`, `.so`, `.dylib`, `.a`) [CMakeLists.txt:59-83](). Binaries are placed into structured output directories based on the configuration type (debug or release) [CMakeLists.txt:86-97]().

Title: Build System Target Architecture
```mermaid
graph TD
  CMakeFile["CMakeLists.txt"] --> Fetch["FetchContent (fmt, plog, CLI11)"]
  CMakeFile --> Core["jsxer-core (libjsxer.a)"]
  CMakeFile --> DLL["jsxer-dll (lib-jsxer.so / .dll)"]
  CMakeFile --> CLI["jsxer-cli (jsxer / jsxer.exe)"]
  
  Core --> LibOut["LIB_OUT_DIR (/bin/release/static)"]
  DLL --> DllOut["DLL_OUT_DIR (/bin/release/dll)"]
  CLI --> BinOut["BIN_OUT_DIR (/bin/release)"]
```
Sources: [CMakeLists.txt:1-203]()

For details, see [CMake Build System](#5.1).

---

## 5.2. Test Suite and Fixtures
Test automation is integrated directly into the build configuration via CMake's `enable_testing()` directive [CMakeLists.txt:204](). The test suite compiles dedicated CTest executables under `tests/src/` that target specific syntactic constructs, such as array expressions, object expressions, member access, and loops [CMakeLists.txt:209-229]().

These test executables rely on helper utilities (such as `common.h` using `decompile_test`) to validate AST generation and output string formatting against known fixture inputs located in `tests/data/`.

For details, see [Test Suite and Fixtures](#5.2).

---

## 5.3. JS Test Runner Tool
To generate valid binary test fixtures from human-readable ExtendScript source files, the repository includes a Node.js utility located at `tools/test-runner.js`. This script wraps the third-party `jsxbin` compiler package, allowing developers and automated tools to compile `.jsx` scripts into `.jsxbin` bytecode binaries consumed by the C++ test suite.

For details, see [JS Test Runner Tool](#5.3).

---

## 5.4. CI/CD Workflows
Continuous integration and release automation are handled via GitHub Actions workflows. 

1. **Pull Request Test Matrix (`run-tests.yaml`)**: Triggered on pull requests targeting `master`, this workflow runs a multi-platform matrix (`macos-latest`, `macos-13`, and `windows-latest`) to install CMake, configure the project, build binaries in debug mode, and execute `ctest` [.github/workflows/run-tests.yaml:1-32]().
2. **Release Automation (`build-release.yaml`)**: Triggered when a git tag matching `v*` is pushed, this workflow builds release binaries across Windows, macOS arm64 (`macos-latest`), and macOS x86 (`macos-13`), zips the resulting artifacts, and publishes them to GitHub Releases [.github/workflows/build-release.yaml:1-111]().

Title: CI/CD Pipeline Architecture
```mermaid
graph TD
  subgraph "PRValidation"
    PR["run-tests.yaml"] --> Matrix["Matrix (macos-latest, macos-13, windows-latest)"]
    Matrix --> CMakeConfig["cmake ."]
    CMakeConfig --> BuildDebug["cmake --build . --config debug"]
    BuildDebug --> CTestRun["ctest"]
  end

  subgraph "ReleaseAutomation"
    Tag["build-release.yaml (push tag v*)"] --> Win["build-windows (windows-latest)"]
    Tag --> MacArm["build-macos-arm64 (macos-latest)"]
    Tag --> MacX86["build-macos-x86 (macos-13)"]
    Win --> ZipWin["zip-release (Windows)"]
    MacArm --> ZipMacArm["zip-release (macOS arm64)"]
    MacX86 --> ZipMacX86["zip-release (macOS x86)"]
    ZipWin --> GHRelease["action-gh-release"]
    ZipMacArm --> GHRelease
    ZipMacX86 --> GHRelease
  end
```
Sources: [.github/workflows/run-tests.yaml:1-32](), [.github/workflows/build-release.yaml:1-111]()

For details, see [CI/CD Workflows](#5.4).

---

