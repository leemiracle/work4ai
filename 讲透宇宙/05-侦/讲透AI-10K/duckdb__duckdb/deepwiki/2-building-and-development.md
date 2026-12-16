<!-- source: DeepWiki mcp.deepwiki.com · repo duckdb/duckdb · page 2 Building and Development · fetched 2026-11-19 -->

# Building and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/ccache-action/action.yml](.github/actions/ccache-action/action.yml)
- [.github/actions/cleanup_runner/action.yml](.github/actions/cleanup_runner/action.yml)
- [.github/workflows/ExtendedTests.yml](.github/workflows/ExtendedTests.yml)
- [.github/workflows/ExtraTests.yml](.github/workflows/ExtraTests.yml)
- [.github/workflows/Main.yml](.github/workflows/Main.yml)
- [.github/workflows/NightlyTests.yml](.github/workflows/NightlyTests.yml)
- [.github/workflows/OSX.yml](.github/workflows/OSX.yml)
- [.github/workflows/Regression.yml](.github/workflows/Regression.yml)
- [.github/workflows/Windows.yml](.github/workflows/Windows.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [extension/CMakeLists.txt](extension/CMakeLists.txt)
- [extension/README.md](extension/README.md)
- [extension/extension_build_tools.cmake](extension/extension_build_tools.cmake)
- [extension/loader/extension_describe.c.in](extension/loader/extension_describe.c.in)
- [extension/loader/static_extension_autoregister.cpp](extension/loader/static_extension_autoregister.cpp)
- [extension/loader/static_extension_loader.c.in](extension/loader/static_extension_loader.c.in)
- [scripts/amalgamation.py](scripts/amalgamation.py)
- [scripts/ci/job_stages.py](scripts/ci/job_stages.py)
- [scripts/ci/test_job_stages.py](scripts/ci/test_job_stages.py)
- [scripts/ci/test_sync_out_of_tree_extensions.py](scripts/ci/test_sync_out_of_tree_extensions.py)
- [scripts/generate_static_extension_loader.py](scripts/generate_static_extension_loader.py)
- [scripts/github_cache_usage.py](scripts/github_cache_usage.py)
- [scripts/merge_vcpkg_deps.py](scripts/merge_vcpkg_deps.py)
- [scripts/package_build.py](scripts/package_build.py)
- [scripts/sync_out_of_tree_extensions.py](scripts/sync_out_of_tree_extensions.py)
- [scripts/test_package_build_version.py](scripts/test_package_build_version.py)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/include/duckdb/common/arena_stl_allocator.hpp](src/include/duckdb/common/arena_stl_allocator.hpp)
- [src/include/duckdb/main/extension/linked_extension_registry.hpp](src/include/duckdb/main/extension/linked_extension_registry.hpp)
- [src/include/duckdb_static_extension.h](src/include/duckdb_static_extension.h)
- [src/main/extension/CMakeLists.txt](src/main/extension/CMakeLists.txt)
- [src/main/extension/linked_extension_registry.cpp](src/main/extension/linked_extension_registry.cpp)
- [test/static_link/static_link_smoke.c](test/static_link/static_link_smoke.c)
- [tools/shell/CMakeLists.txt](tools/shell/CMakeLists.txt)
- [tools/shell/include/shell_extension.hpp](tools/shell/include/shell_extension.hpp)
- [tools/shell/rc/duckdb.manifest](tools/shell/rc/duckdb.manifest)
- [tools/shell/shell_helpers.cpp](tools/shell/shell_helpers.cpp)
- [tools/shell/shell_windows.cpp](tools/shell/shell_windows.cpp)

</details>



This page gives a high-level overview of DuckDB’s build system, development workflow, and continuous integration. It introduces the relationship between the Makefile, CMake configuration, generated build artifacts, and CI workflows; detailed configuration and implementation guidance is covered by the child pages. The project configures its C++ build with CMake, requires C++17 or later, and provides Makefile targets and variables as a developer-facing interface. [CMakeLists.txt:1-7](), [CMakeLists.txt:60-75](), [Makefile:1-16]()

For details, see [Build System](#2.1), [CI/CD Pipeline](#2.2), and [Code Generation](#2.3).

Sources: [CMakeLists.txt:1-7](), [CMakeLists.txt:60-75](), [Makefile:1-16]()

---

## Build System Architecture

CMake initializes the project and defines the build configuration; the Makefile provides convenient targets and translates developer-facing options into CMake variables. The build includes core libraries and can incorporate extensions according to build configuration. For the detailed CMake setup, build options, and test infrastructure, see [Build System](#2.1). [CMakeLists.txt:1-9](), [Makefile:117-168](), [src/CMakeLists.txt:47-85]()

### Build Process Flow

**Diagram: Developer build entry points and core targets**

```mermaid
graph TB
    MK["Makefile"] -->|"build targets and variables"| CM["CMakeLists.txt"]
    CM -->|"adds core subsystems"| SRC["src/CMakeLists.txt"]
    SRC --> STATIC["duckdb_static"]
    SRC --> SHARED["duckdb"]
    MK -->|"extension build options"| EXT["extension/CMakeLists.txt"]
    GEN["scripts/amalgamation.py"] -->|"source and include discovery"| AMAL["amalgamation-related build workflows"]
```

The Makefile can select a generator, pass build options, and specify extension build inputs. CMake configures the project, while `src/CMakeLists.txt` assembles the core source components and defines the `duckdb_static` and `duckdb` library targets. The amalgamation helper discovers source and include files for workflows that use it; this page does not detail the generation pipeline. [Makefile:52-80](), [Makefile:117-168](), [src/CMakeLists.txt:47-101](), [scripts/amalgamation.py:9-16](), [scripts/amalgamation.py:37-75]()

Sources: [Makefile:52-80](), [Makefile:117-168](), [src/CMakeLists.txt:47-101](), [scripts/amalgamation.py:9-16](), [scripts/amalgamation.py:37-75]()

---

## Build Targets and Configurations

The Makefile exposes build and test targets, and maps options such as generator selection, warning policy, unity-build control, sanitizer settings, and extension selection into build configuration. CMake defaults to C++17 and selects Release when no build type is specified for a single-configuration generator. For the complete target and option reference, see [Build System](#2.1). [Makefile:1-16](), [Makefile:52-108](), [Makefile:117-168](), [CMakeLists.txt:60-75](), [CMakeLists.txt:104-110]()

| Makefile option | High-level role |
| :--- | :--- |
| `GEN` | Selects a build generator; the Makefile can detect Ninja. [Makefile:52-74]() |
| `DISABLE_UNITY` | Passes a CMake option to disable unity builds. [Makefile:91-93]() |
| `DISABLE_SANITIZER`, `THREADSAN` | Adjust sanitizer-related build settings. [Makefile:94-108]() |
| `DUCKDB_EXTENSIONS`, `BUILD_EXTENSIONS` | Specify extensions to build. [Makefile:117-143]() |
| `TREAT_WARNINGS_AS_ERRORS` | Enables the warnings-as-errors CMake setting. [Makefile:82-84]() |

The top-level Makefile declares targets including `release`, `debug`, `test`, `unittest`, and `benchmark`; their exact behavior and build-directory conventions are documented in the child page. [Makefile:1-1]() For details on CMake configuration, build wrappers, and testing, see [Build System](#2.1).

Sources: [Makefile:1-16](), [Makefile:52-108](), [Makefile:117-143](), [CMakeLists.txt:60-75](), [CMakeLists.txt:104-110]()

---

## Continuous Integration Architecture

GitHub Actions workflows coordinate CI and release-related work. `Main.yml` responds to pull requests, pushes, merge groups, and manual dispatch; its preparation job resolves the commit and provides configuration outputs for subsequent jobs. Platform-specific workflows include Windows and macOS builds, while `Regression.yml` defines a benchmark comparison workflow. For workflow stages, reduced CI selection, and release details, see [CI/CD Pipeline](#2.2). [.github/workflows/Main.yml:8-33](), [.github/workflows/Main.yml:53-90](), [.github/workflows/Windows.yml:1-18](), [.github/workflows/OSX.yml:1-20](), [.github/workflows/Regression.yml:1-31]()

### Workflow Highlights

- **Main coordination:** `Main.yml` prepares commit, runner, extension, and job-selection outputs for dependent work. [.github/workflows/Main.yml:53-90]()
- **Platform builds:** The Windows and macOS workflows define platform build jobs; the Windows workflow includes a build and test step, and the macOS workflow includes debug and release jobs. [.github/workflows/Windows.yml:30-60](), [.github/workflows/Windows.yml:81-101](), [.github/workflows/OSX.yml:27-56](), [.github/workflows/OSX.yml:96-126]()
- **Nightly and quality checks:** `NightlyTests.yml` includes Clang-Tidy and Linux memory-leak jobs, among other checks. [.github/workflows/NightlyTests.yml:39-78](), [.github/workflows/NightlyTests.yml:127-159]()
- **Regression benchmarks:** `Regression.yml` selects a base reference and defines benchmark jobs that compare against the current build. [.github/workflows/Regression.yml:87-110](), [.github/workflows/Regression.yml:139-170]()

**Diagram: CI workflow names and code entities**

```mermaid
graph LR
    PR["pull_request"] -->|"triggers"| MAIN[".github/workflows/Main.yml"]
    PUSH["push"] -->|"triggers"| MAIN
    MAIN -->|"prepares jobs and configuration"| PREPARE["prepare job"]
    MAIN -->|"platform workflow"| WIN[".github/workflows/Windows.yml"]
    MAIN -->|"platform workflow"| OSX[".github/workflows/OSX.yml"]
    NIGHT[".github/workflows/NightlyTests.yml"] -->|"quality and nightly checks"| TIDY["clang-tidy job"]
    NIGHT -->|"memory leak test"| LEAK["test_memory_leaks.py"]
    REG[".github/workflows/Regression.yml"] -->|"benchmark comparison"| BENCH["regression-bench job"]
```

The diagram summarizes named workflow entities and representative jobs; it is not a complete depiction of workflow dependencies or trigger conditions. The detailed pipeline and `job_stages.py` reduced-CI behavior are covered in [CI/CD Pipeline](#2.2). [.github/workflows/Main.yml:8-33](), [.github/workflows/Main.yml:53-90](), [.github/workflows/NightlyTests.yml:39-78](), [.github/workflows/NightlyTests.yml:127-159](), [.github/workflows/Regression.yml:139-170]()

Sources: [.github/workflows/Main.yml:8-33](), [.github/workflows/Main.yml:53-90](), [.github/workflows/Windows.yml:1-18](), [.github/workflows/Windows.yml:30-60](), [.github/workflows/OSX.yml:1-20](), [.github/workflows/OSX.yml:27-56](), [.github/workflows/Regression.yml:1-31](), [.github/workflows/Regression.yml:87-110](), [.github/workflows/Regression.yml:139-170](), [.github/workflows/NightlyTests.yml:39-78](), [.github/workflows/NightlyTests.yml:127-159]()

---

## Development Workflow and Tooling

Development tooling spans build helpers and generated or packaged outputs. For example, `scripts/amalgamation.py` gathers source and include paths, while `scripts/package_build.py` describes third-party source and include directories used by packaging workflows. These are examples of tooling around the build, not an exhaustive list of DuckDB’s code generation systems. [scripts/amalgamation.py:9-16](), [scripts/amalgamation.py:37-75](), [scripts/package_build.py:19-67]()

For details about generated settings, enums, extension registries, serialization code, function lists, and the PEG transformer trampoline generator, see [Code Generation](#2.3).

Sources: [scripts/amalgamation.py:9-16](), [scripts/amalgamation.py:37-75](), [scripts/package_build.py:19-67]()

---

For detailed guidance, see the child pages:

- [Build System](#2.1)
- [CI/CD Pipeline](#2.2)
- [Code Generation](#2.3)

Sources: [CMakeLists.txt:1-9](), [Makefile:1-16](), [.github/workflows/Main.yml:8-33](), [scripts/amalgamation.py:9-16]()

---

