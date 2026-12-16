<!-- source: DeepWiki mcp.deepwiki.com · repo assimp/assimp · page 7 Development and Testing · fetched 2026-11-12 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ccpp.yml
- .github/workflows/cd.yml
- .github/workflows/cifuzz.yml
- .github/workflows/sanitizer.yml
- code/PostProcessing/FindDegenerates.cpp
- scripts/scan_printf.sh
- test/unit/Common/utStandardShapes.cpp
- test/unit/Main.cpp
- test/unit/utFindDegenerates.cpp
- test/unit/utFindInvalidData.cpp
- test/unit/utGenNormals.cpp
- test/unit/utJoinVertices.cpp
- test/unit/utLimitBoneWeights.cpp
- test/unit/utNoBoostTest.cpp
- test/unit/utPretransformVertices.cpp
- test/unit/utRemoveComponent.cpp
- test/unit/utRemoveRedundantMaterials.cpp
- test/unit/utScenePreprocessor.cpp
- test/unit/utSharedPPData.cpp
- test/unit/utSplitLargeMeshes.cpp
- test/unit/utVertexTriangleAdjacency.cpp

</details>



This page documents the development infrastructure and testing framework used in the Assimp (Open Asset Import Library) project. It covers how the project uses continuous integration (CI) systems, regression testing, sanitization tools, and fuzzing to maintain code quality and ensure stable contributions.

## 1. Testing Infrastructure Overview

The Assimp testing infrastructure consists of several interconnected components that ensure code correctness, functionality, and security. Developers can validate their changes locally before submitting pull requests, which trigger automated CI workflows that run multiple test suites.

```mermaid
flowchart TD
    subgraph "Development Workflow"
        Dev["Developer"]
        LocalTest["Local Testing"]
        PR["Pull Request"]
        CodeReview["Code Review"]
        Merge["Merge to Master"]
    end

    subgraph "Testing Framework"
        RegTest["Regression Testing"]
        UnitTest["Unit Tests"]
        SanTest["Sanitizer Tests"]
        FuzzTest["Fuzzing Tests"]
    end

    subgraph "CI/CD Pipeline"
        GHActions["GitHub Actions"]
        Windows["Windows Builds"]
        Linux["Linux Builds"]
        MacOS["macOS Builds"]
        Deploy["Release Deployment"]
    end

    Dev -->|"Makes changes"| LocalTest
    LocalTest -->|"Validates changes"| PR
    PR --> GHActions
    GHActions --> Windows
    GHActions --> Linux
    GHActions --> MacOS
    GHActions --> RegTest
    GHActions --> UnitTest
    GHActions --> SanTest
    GHActions --> FuzzTest
    RegTest & UnitTest & SanTest & FuzzTest --> CodeReview
    CodeReview --> Merge
    Merge --> Deploy
```

This high-level workflow ties together local developer testing, external automated pipelines, and quality gates before code merges.

Sources:
- [.github/workflows/ccpp.yml:1-197]()
- [.github/workflows/sanitizer.yml:1-69]()
- [.github/workflows/cifuzz.yml:1-26]()

## 2. Continuous Integration System

Assimp leverages GitHub Actions to build, test, and release the library on multiple platforms and compiler toolchains. This ensures consistent quality and platform compatibility.

### 2.1 Main CI Pipeline

The main continuous integration (CI) pipeline triggers on any push or pull request on the `master` branch. It builds and runs tests using a matrix of environments:

- **Platforms:** Windows, Linux (Ubuntu), macOS
- **Compilers:** MSVC (cl.exe), Clang, GCC
- **Build System:** Ninja + CMake

Key steps in each CI run are:

1. **Checkout** the repository with submodules.
2. Setup compiler environment variables.
3. Configure the build with CMake (Release or Debug mode).
4. Build Assimp library, tools, and unit tests.
5. Run the unit test executable.
6. Upload build artifacts and optionally publish prereleases for Windows builds.

```mermaid
flowchart TD
    PR["Push/Pull Request"] --> CI["GitHub Actions CI Pipeline"]
    
    subgraph "Build/Test Matrix"
        CI --> Win["Windows + MSVC/Clang"]
        CI --> LinuxG["Ubuntu + GCC"]
        CI --> LinuxC["Ubuntu + Clang"]
        CI --> Mac["macOS + Clang"]
    end
    
    subgraph "Build and Test Steps"
        Win & LinuxG & LinuxC & Mac --> Configure["Configure with CMake"]
        Configure --> Build["Build using Ninja"]
        Build --> Test["Run Unit Tests (./unit)"]
        Test --> Upload["Upload Build Artifacts"]
    end
    
    Upload --> PassFail["Test Results & Artifacts"]
```

This matrix guarantees code stability across major supported platforms and compilers.

Sources:
- [.github/workflows/ccpp.yml:13-143]()

### 2.2 Releases

The CI system also supports special jobs triggered on GitHub release creations (tagged commits). These build Assimp binaries on multiple platforms and upload zipped binary artifacts to the GitHub release page for end users.

```mermaid
flowchart TD
    Tag["Git Tag Commit"] --> ReleaseJob["Release Build Job"]
    ReleaseJob --> CreateRelease["Create GitHub Release"]
    CreateRelease --> UploadArtifacts["Upload Platform Binaries"]
    UploadArtifacts --> PublishedRelease["Published Prebuilt Release"]
```

This automated release pipeline simplifies distribution of prebuilt Assimp binaries for users and downstream package managers.

Sources:
- [.github/workflows/ccpp.yml:124-196]()
- [.github/workflows/cd.yml:1-52]()

## 3. Sanitizer Tests

Assimp runs specialized sanitization workflows to catch hard-to-detect bugs in memory and undefined behavior:

- **Address Sanitizer (ASAN):** Detects memory corruption, leaks, use-after-free, buffer overflows.
- **Undefined Behavior Sanitizer (UBSAN):** Finds various undefined behavior issues like null pointer dereferences, signed overflow, and more.
- **Printf Sanitizer:** Uses a custom script to scan for unsafe or debug-only `printf()` usages.

```mermaid
flowchart LR
    PR["Pull Request"] --> Sanitizers["Sanitizer Test Suite"]
    
    subgraph "Sanitizer Types"
        Sanitizers --> ASAN["Address Sanitizer (ASAN)"]
        Sanitizers --> UBSAN["Undefined Behavior Sanitizer (UBSAN)"]
        Sanitizers --> Printf["Printf Usage Scan"]
    end
    
    ASAN -->|"Detects"| MemoryBugs["Memory Corruption/Leaks"]
    UBSAN -->|"Detects"| UndefinedBugs["Undefined Behavior"]
    Printf -->|"Detects"| FormatIssues["Unsafe Printf Usage"]
```

The `printf` scanning script (`scripts/scan_printf.sh`) flags raw debug prints to encourage use of proper logging macros instead.

Sources:
- [.github/workflows/sanitizer.yml:1-69]()
- [scripts/scan_printf.sh:1-13]()

## 4. Fuzzing Infrastructure

Assimp integrates fuzz testing with OSS-Fuzz and Google's CIFuzz continuous fuzzing platform. This exercises the importers and parsers with random data to detect crashes and security vulnerabilities.

The CIFuzz workflow on pull requests:

1. Builds available fuzzers for Assimp (e.g., format-specific fuzzing targets).
2. Runs fuzzers for a fixed time (e.g., 300 seconds).
3. Checks for crash reports.
4. Uploads crash artifacts for analysis if failures occur.

```mermaid
flowchart TD
    PR["Pull Request"] --> CIFuzz["CIFuzz Fuzzing Workflow"]
    CIFuzz --> BuildFuzzers["Build Fuzzing Targets"]
    BuildFuzzers --> RunFuzzers["Run Fuzzers (300s)"]
    RunFuzzers --> CheckCrashes["Check for Crashes"]
    CheckCrashes -->|"No Crashes"| Pass["Test Passed"]
    CheckCrashes -->|"Crashes Found"| Fail["Fail + Upload Crash Data"]
```

This infrastructure improves security by proactively finding issues in file format parsers.

Sources:
- [.github/workflows/cifuzz.yml:1-26]()

## 5. Regression Testing Framework

Assimp employs a detailed regression testing suite largely focused on verifying importer and exporter correctness and stability using a wide range of test models.

### 5.1 Regression Database Generation

A large corpus of test models is processed with various post-processing configurations. The output is saved into a regression database archive (`db.zip`). This acts as the golden reference for validating future changes.

- Script `gen_db.py` creates this database by importing models and saving scene dumps.
- Regression settings define the post-processing flags and model sets to test.
- Separate models with incompatible licenses use `test/models-nonbsd/`.

### 5.2 Running Regression Tests

On CI and locally, the `run.py` script verifies functionality by:

- Importing test models using the current code.
- Comparing results against the regression database.
- Reporting any regressions or unexpected differences.

It verifies multiple post-processing configurations including full, partial, and no post-processing.

### 5.3 Result Validation

The `result_checker.py` script determines success or failure by:

- Comparing failures against a `whitelist.csv` of known issues.
- Ignoring known harmless failures while flagging new regressions.
- Outputting detailed reports for maintainers.

### 5.4 Regression UI Tool

For convenience, an optional Python UI `ai_regression_ui.py` provides an interactive interface for:

- Running regression tests,
- Updating the regression database,
- Viewing logs,
- Configuring paths.

This facilitates developer interaction with the regression system.

```mermaid
flowchart TD
    UI["ai_regression_ui.py"] --> RunTests["Run Regression Tests"]
    UI --> UpdateDB["Update Regression Database"]
    UI --> ViewLogs["View Test Logs"]
    UI --> Configure["Configure Assimp Path"]
    
    RunTests --> run.py
    UpdateDB --> gen_db.py
    ViewLogs --> Logs["Test Output Logs"]
```

Sources:
- [test/regression/gen_db.py:1-226]()
- [test/regression/run.py:1-321]()
- [test/regression/settings.py:1-135]()
- [test/regression/result_checker.py:1-114]()
- [test/regression/whitelist.csv:1-33]()
- [test/regression/ai_regression_ui.py:1-294]()

## 6. Unit Testing

Assimp uses GoogleTest-based unit tests that cover a wide range of core and utility components. These include tests for:

- Fundamental math and container classes (`aiVector3D`, `aiMatrix4x4`, etc.)
- Importers and exporters
- Post-processing steps such as `JoinVerticesProcess`, `ImproveCacheLocality`, and `RemoveRedundantMaterials`.
- Scene preprocessing and utility functions.

Unit tests are implemented in the `test/unit/` directory and run automatically on CI.

```mermaid
flowchart LR
    UnitTests["Unit Tests"] --> CoreTests["Core Data Structures"]
    UnitTests --> ImportExportTests["Import/Export Functionality"]
    UnitTests --> PostProcTests["Post-Processing Modules"]
    UnitTests --> UtilsTests["Utility Components"]
    
    PostProcTests --> JoinVertices["JoinVerticesProcess"]
    PostProcTests --> ImproveCache["ImproveCacheLocality"]
    PostProcTests --> RemoveRedundantMaterials["RemoveRedundantMaterials"]
    PostProcTests --> ScenePreprocessor["ScenePreprocessor"]
```

Sources:
- [test/unit/Main.cpp:1-31]()
- [test/unit/utFindDegenerates.cpp:1-199]()
- [test/unit/utRemoveComponent.cpp:1-177]()
- [test/unit/utSharedPPData.cpp:1-124]()

## 7. Contribution Workflow for Testing

Developers modifying or adding importers/exporters or code affecting outputs are encouraged to:

- Run regression tests locally to confirm no unintended breakages.
- Add or update test models as needed in `test/models/`.
- Regenerate the regression database (`db.zip`) via `gen_db.py` on intentional output changes.
- Update the whitelist `whitelist.csv` if new known failures arise.
- Ensure all unit and regression tests pass.
- Follow continuous integration checks before submitting pull requests.

| Type of Change       | Required Action                               |
|---------------------|----------------------------------------------|
| Bug fix             | Update regression DB for fixed models only    |
| Format enhancement  | Update regression DB for affected formats     |
| New feature         | Add new test models + update the regression DB|
| Core architectural  | Run full regression suite + update DB         |

This workflow maintains high test coverage and stable outputs across versions.

Sources:
- [test/regression/README.txt:1-96]()

## 8. Special Testing Tools

### 8.1 Stream Loading Test

The `streamload.py` tool repeatedly loads each test model forwards and backwards to detect if importers correctly clean up all state after usage, helping catch leaks and use-after-free bugs.

```mermaid
flowchart TD
    Start["streamload.py"] --> LoadAll["Load All Test Models Forward"]
    LoadAll --> LoadReverse["Load All Test Models Backward"]
    LoadReverse --> Validate["Check for Memory Issues / Crashes"]
```

Sources:
- [test/other/streamload.py:1-69]()

### 8.2 Code Quality Checks

Code quality enforcement includes scanning the codebase for debugging printfs with `scripts/scan_printf.sh`, ensuring these are removed or replaced, plus checking header inclusion practices and namespace usage.

Sources:
- [scripts/scan_printf.sh:1-13]()

---

This overview highlights how Assimp integrates multiple testing and quality assurance tools and workflows into its development lifecycle, helping guarantee robust, secure, and well-maintained code.

For detailed information on GitHub Actions workflows, see [CI/CD Systems](#7.1).  
For specifics on unit tests and regression testing, see [Testing Framework](#7.2).  
For fuzzing, OSS-Fuzz integration, and security policies, see [Fuzzing and Security](#7.3).  

If you want to understand how builds enable these tests, see the [Build System](#2) page.

Sources:
- All sources cited above in relevant sections.

---

