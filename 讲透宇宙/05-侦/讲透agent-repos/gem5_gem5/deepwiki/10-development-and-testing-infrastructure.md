<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · page 10 Development and Testing Infrastructure · fetched 2026-11-19 -->

# Development and Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/workflows/ci-tests.yaml](.github/workflows/ci-tests.yaml)
- [.github/workflows/compiler-tests.yaml](.github/workflows/compiler-tests.yaml)
- [.github/workflows/daily-tests.yaml](.github/workflows/daily-tests.yaml)
- [.github/workflows/docker-build.yaml](.github/workflows/docker-build.yaml)
- [.github/workflows/scheduler.yaml](.github/workflows/scheduler.yaml)
- [.github/workflows/utils.yaml](.github/workflows/utils.yaml)
- [.github/workflows/weekly-repo-status.lock.yml](.github/workflows/weekly-repo-status.lock.yml)
- [.github/workflows/weekly-repo-status.md](.github/workflows/weekly-repo-status.md)
- [.github/workflows/weekly-tests.yaml](.github/workflows/weekly-tests.yaml)
- [RELEASE-NOTES.md](RELEASE-NOTES.md)
- [build_opts/NULL_ALL_RUBY](build_opts/NULL_ALL_RUBY)
- [ext/testlib/__init__.py](ext/testlib/__init__.py)
- [ext/testlib/configuration.py](ext/testlib/configuration.py)
- [ext/testlib/fixture.py](ext/testlib/fixture.py)
- [ext/testlib/handlers.py](ext/testlib/handlers.py)
- [ext/testlib/helper.py](ext/testlib/helper.py)
- [ext/testlib/loader.py](ext/testlib/loader.py)
- [ext/testlib/log.py](ext/testlib/log.py)
- [ext/testlib/main.py](ext/testlib/main.py)
- [ext/testlib/query.py](ext/testlib/query.py)
- [ext/testlib/result.py](ext/testlib/result.py)
- [ext/testlib/runner.py](ext/testlib/runner.py)
- [ext/testlib/suite.py](ext/testlib/suite.py)
- [ext/testlib/terminal.py](ext/testlib/terminal.py)
- [ext/testlib/wrappers.py](ext/testlib/wrappers.py)
- [src/Doxyfile](src/Doxyfile)
- [src/base/version.cc](src/base/version.cc)
- [tests/.gitignore](tests/.gitignore)
- [tests/gem5/fixture.py](tests/gem5/fixture.py)
- [tests/gem5/pyunit/test_run.py](tests/gem5/pyunit/test_run.py)
- [tests/gem5/suite.py](tests/gem5/suite.py)
- [tests/main.py](tests/main.py)

</details>





The gem5 development infrastructure ensures code quality and correctness through automated testing, continuous integration, and standardized build environments. The infrastructure consists of three main components: the `testlib` testing framework (detailed in [Testing Framework](#10.1)), GitHub Actions CI/CD pipelines (detailed in [CI/CD Workflows and Docker](#10.2)), and developer tools for style enforcement (detailed in [Code Style and Developer Tools](#10.3)).

## Overview

The development infrastructure executes thousands of tests across multiple ISAs (ARM, x86, RISC-V, etc.), CPU models (O3, Simple, Minor), memory systems (Classic, Ruby), and compiler versions (GCC 11-14, Clang 14-19). Tests are categorized by execution time into `quick` (CI pull requests), `long` (daily), and `very-long` (weekly) categories to balance coverage with feedback speed.

Sources: [.github/workflows/ci-tests.yaml:1-261](), [.github/workflows/daily-tests.yaml:1-187](), [.github/workflows/compiler-tests.yaml:1-45]()

## CI/CD Workflow Structure

The gem5 CI/CD system consists of four primary GitHub Actions workflows located in `.github/workflows/`. These workflows manage everything from style checking to exhaustive architectural testing.

**Workflow Hierarchy by Execution Frequency**

```mermaid
graph TB
    subgraph "ci-tests.yaml [PR Trigger]"
        PRTrigger["pull_request event"] --> PreCommit["pre-commit job"]
        PreCommit --> ClangFormatCheck["clang-format-check"]
        PreCommit --> UnittestsAllFastOpt["unittests-all-fast-opt"]
        PreCommit --> TestlibQuickMatrix["testlib-quick-matrix"]
        TestlibQuickMatrix --> ClangFastCompilation["clang-fast-compilation"]
        TestlibQuickMatrix --> MacOSCompilation["macos-compilation"]
        TestlibQuickMatrix --> TestlibQuickGem5Builds["testlib-quick-gem5-builds"]
        TestlibQuickGem5Builds --> TestlibQuickExecution["testlib-quick-execution"]
    end
    
    subgraph "daily-tests.yaml [Nightly]"
        Daily["workflow_dispatch"] --> GetDateDaily["get-date"]
        GetDateDaily --> MacOSCompilationDaily["macos-compilation"]
        GetDateDaily --> BuildAllGem5Daily["build-all-gem5"]
        GetDateDaily --> UnittestsDebugDaily["unittests-debug"]
        GetDateDaily --> GetTestlibLongDirsDaily["get-testlib-long-dirs"]
        BuildAllGem5Daily & GetTestlibLongDirsDaily & GetDateDaily --> TestlibLongTestsDaily["testlib-long-tests"]
        GetDateDaily --> GpuTestsDaily["gpu-tests"]
    end
    
    subgraph "weekly-tests.yaml [Weekly]"
        Weekly["workflow_dispatch"] --> GetDateWeekly["get-date"]
        GetDateWeekly --> GetTestlibVeryLongDirsWeekly["get-testlib-very-long-dirs"]
        GetDateWeekly & GetTestlibVeryLongDirsWeekly --> TestlibVeryLongTestsWeekly["testlib-very-long-tests"]
        GetDateWeekly --> GpuTestsWeekly["gpu-tests"]
    end
    
    subgraph "compiler-tests.yaml [Weekly]"
        Compiler["workflow_dispatch"] --> AllCompilers["all-compilers<br/>GCC 11-14, Clang 14-19"]
        Compiler --> LatestCompilersAllGem5Builds["latest-compilers-all-gem5-builds"]
        Compiler --> SanitizerCompilationTests["sanitizer-compilation-tests"]
    end

    subgraph "scheduler.yaml [Triggers other workflows]"
        Scheduler["schedule event"] --> DailyTrigger["gh workflow run daily-tests.yaml"]
        Scheduler --> WeeklyTrigger["gh workflow run weekly-tests.yaml"]
        Scheduler --> CompilerTrigger["gh workflow run compiler-tests.yaml"]
    end
```

For details, see [CI/CD Workflows and Docker](#10.2).

Sources: [.github/workflows/ci-tests.yaml:4-176](), [.github/workflows/daily-tests.yaml:4-187](), [.github/workflows/weekly-tests.yaml:4-119](), [.github/workflows/compiler-tests.yaml:4-67](), [.github/workflows/scheduler.yaml:1-81]()

## Testing Framework (testlib)

The `testlib` framework (defined in `ext/testlib/`) provides the infrastructure for test discovery, execution, and result reporting. Tests are defined in `.py` files using the `gem5_verify_config` function, which registers tests with metadata about ISA requirements, execution length, and validation.

**Test Metadata and Configuration Space**

| Entity | Code Reference | Purpose |
| :--- | :--- | :--- |
| **Runner** | `tests/main.py` | CLI entry point for running tests |
| **Library** | `ext/testlib/` | Core logic for test suites and fixtures |
| **Config** | `ext/testlib/configuration.py` | Global configuration and constants |
| **Fixture** | `tests/gem5/fixture.py` | Setup/teardown logic (e.g., `SConsFixture`) |

**Test Length Categories**
*   **Quick**: Runs on every Pull Request. Targeted to complete in < 10 minutes.
    Sources: [.github/workflows/ci-tests.yaml:108-110]()
*   **Long**: Runs daily. Covers more exhaustive benchmark subsets.
    Sources: [.github/workflows/daily-tests.yaml:130-131]()
*   **Very-Long**: Runs weekly. Includes full benchmark suites and complex FS boot tests.
    Sources: [.github/workflows/weekly-tests.yaml:52-53]()

For details, see [Testing Framework](#10.1).

Sources: [ext/testlib/configuration.py:41-79](), [tests/gem5/fixture.py:145-172](), [tests/main.py:1-20]()

## Containerization and Reproducibility

To ensure consistent results across different developer environments and CI runners, gem5 heavily utilizes Docker containers. These images are hosted in the GitHub Container Registry (`ghcr.io/gem5/`).

**Docker Image Ecosystem**

```mermaid
graph TD
    subgraph "Base OS"
        U24["ghcr.io/gem5/ubuntu-24.04_all-dependencies:latest"]
        U22["ghcr.io/gem5/ubuntu-22.04_all-dependencies:latest"]
        U24Min["ghcr.io/gem5/ubuntu-24.04_min-dependencies:latest"]
    end
    
    subgraph "Compilers"
        GCC14["ghcr.io/gem5/gcc-version-14:latest"]
        GCC13["ghcr.io/gem5/gcc-version-13:latest"]
        GCC12["ghcr.io/gem5/gcc-version-12:latest"]
        GCC11["ghcr.io/gem5/gcc-version-11:latest"]
        Clang19["ghcr.io/gem5/clang-version-19:latest"]
        Clang18["ghcr.io/gem5/clang-version-18:latest"]
        Clang17["ghcr.io/gem5/clang-version-17:latest"]
        Clang16["ghcr.io/gem5/clang-version-16:latest"]
        Clang15["ghcr.io/gem5/clang-version-15:latest"]
        Clang14["ghcr.io/gem5/clang-version-14:latest"]
    end
    
    subgraph "Specialized"
        GPU["ghcr.io/gem5/gcn-gpu:latest"]
    end

    U24 --> GCC14
    U24 --> GCC13
    U24 --> GCC12
    U24 --> GCC11
    U24 --> Clang19
    U24 --> Clang18
    U24 --> Clang17
    U24 --> Clang16
    U24 --> Clang15
    U24 --> Clang14
    U24 --> GPU
    U22 --> U24Min

    GCC14 & GCC13 & GCC12 & GCC11 & Clang19 & Clang18 & Clang17 & Clang16 & Clang15 & Clang14 & U22 & U24Min --> CompilerTests["Compiler Tests"]
    U24 --> DailyTests["Daily Tests"]
    U24 --> WeeklyTests["Weekly Tests"]
    U24 --> CITests["CI Tests"]
    GPU --> GpuTestsDaily["GPU Daily Tests"]
    GPU --> GpuTestsWeekly["GPU Weekly Tests"]
```

For details, see [CI/CD Workflows and Docker](#10.2).

Sources: [.github/workflows/docker-build.yaml:1-60](), [.github/workflows/daily-tests.yaml:177-180](), [.github/workflows/compiler-tests.yaml:12-21](), [.github/workflows/weekly-tests.yaml:93-96]()

## Code Style and Developer Utilities

gem5 maintains a strict code style enforced via automated tools. The primary tool is `util/style.py`, which integrates with `clang-format` and internal verifiers to check for common errors.

**Style Enforcement Flow**

```mermaid
graph LR
    Developer["Developer Commit"] --> PreCommitHook["util/git-pre-commit.py"]
    PreCommitHook --> StylePy["util/style.py"]
    StylePy --> ClangFormat["clang-format"]
    StylePy --> Verifiers["style/verifiers.py"]
    Verifiers --> Result{"Pass?"}
    Result -- Yes --> CI["CI Pipeline"]
    Result -- No --> Fix["util/style.py --fix"]
```

Key developer utilities include:
*   **Style Checker**: `util/style.py` checks for indentation, header guards, and more.
*   **Clang-Format**: Managed via `util/run-git-clang-format.py` in CI.
*   **Pre-commit Hooks**: Installed via `util/git-pre-commit.py` to prevent non-compliant commits.

For details, see [Code Style and Developer Tools](#10.3).

Sources: [util/style.py:50-72](), [util/style/verifiers.py:111-142](), [.github/workflows/ci-tests.yaml:29-58]()

---

