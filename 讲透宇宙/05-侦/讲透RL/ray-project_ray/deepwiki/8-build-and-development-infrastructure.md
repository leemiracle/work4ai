<!-- source: DeepWiki mcp.deepwiki.com · repo ray-project/ray · page 8 Build and Development Infrastructure · fetched 2026-11-13 -->

# Build and Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [BUILD.bazel](BUILD.bazel)
- [WORKSPACE](WORKSPACE)
- [bazel/BUILD.bazel](bazel/BUILD.bazel)
- [bazel/ray.bzl](bazel/ray.bzl)
- [bazel/ray_deps_setup.bzl](bazel/ray_deps_setup.bzl)
- [bazel/rocksdb.BUILD](bazel/rocksdb.BUILD)
- [ci/lint/BUILD.bazel](ci/lint/BUILD.bazel)
- [ci/pipeline/BUILD.bazel](ci/pipeline/BUILD.bazel)
- [ci/pipeline/determine_tests_to_run.py](ci/pipeline/determine_tests_to_run.py)
- [ci/ray_ci/BUILD.bazel](ci/ray_ci/BUILD.bazel)
- [ci/ray_ci/bisect/BUILD.bazel](ci/ray_ci/bisect/BUILD.bazel)
- [ci/ray_ci/doc/BUILD.bazel](ci/ray_ci/doc/BUILD.bazel)
- [ci/ray_ci/pipeline/BUILD.bazel](ci/ray_ci/pipeline/BUILD.bazel)
- [ci/raydepsets/BUILD.bazel](ci/raydepsets/BUILD.bazel)
- [ci/raydepsets/cli.py](ci/raydepsets/cli.py)
- [ci/raydepsets/pre_hooks/remove-compiled-headers.sh](ci/raydepsets/pre_hooks/remove-compiled-headers.sh)
- [ci/raydepsets/tests/test_cli.py](ci/raydepsets/tests/test_cli.py)
- [ci/raydepsets/tests/test_data/pre-hook-error-test.sh](ci/raydepsets/tests/test_data/pre-hook-error-test.sh)
- [ci/raydepsets/tests/test_data/pre-hook-test.sh](ci/raydepsets/tests/test_data/pre-hook-test.sh)
- [ci/raydepsets/tests/test_data/test.depsets.yaml](ci/raydepsets/tests/test_data/test.depsets.yaml)
- [ci/raydepsets/tests/test_workspace.py](ci/raydepsets/tests/test_workspace.py)
- [ci/raydepsets/tests/utils.py](ci/raydepsets/tests/utils.py)
- [ci/raydepsets/workspace.py](ci/raydepsets/workspace.py)
- [cpp/include/ray/api/logging.h](cpp/include/ray/api/logging.h)
- [python/ray/tests/test_protobuf_compatibility.py](python/ray/tests/test_protobuf_compatibility.py)
- [release/BUILD.bazel](release/BUILD.bazel)
- [src/ray/common/metrics.h](src/ray/common/metrics.h)
- [src/ray/stats/tests/metric_exporter_grpc_test.cc](src/ray/stats/tests/metric_exporter_grpc_test.cc)
- [src/ray/util/process_utils.cc](src/ray/util/process_utils.cc)
- [src/ray/util/thread_utils.h](src/ray/util/thread_utils.h)
- [thirdparty/patches/build-bazel-apple-support-xcode.patch](thirdparty/patches/build-bazel-apple-support-xcode.patch)
- [thirdparty/patches/cython.patch](thirdparty/patches/cython.patch)
- [thirdparty/patches/org_lzma_lzma.BUILD.bazel](thirdparty/patches/org_lzma_lzma.BUILD.bazel)
- [thirdparty/patches/protobuf-bazel7.patch](thirdparty/patches/protobuf-bazel7.patch)
- [thirdparty/patches/rocksdb-tsan-no-pie.patch](thirdparty/patches/rocksdb-tsan-no-pie.patch)
- [thirdparty/patches/spdlog-rotation-file-format.patch](thirdparty/patches/spdlog-rotation-file-format.patch)

</details>



This page provides an overview of Ray's build system, continuous integration and continuous deployment (CI/CD) pipelines, testing infrastructure, and release processes that support Ray development. Ray relies on a robust combination of **Bazel**, **Buildkite**, containerized execution environments, and automated dependency management to ensure cross-platform reproducibility and high development velocity.

Since this is a parent page, high-level summaries are provided below. For deeper technical specifics, consult the designated child pages:
- For Python packaging, setup orchestration, and dependency locking, see [Package Management and Dependencies](#8.1).
- For CI/CD execution, test selection logic, and container builds, see [CI/CD Pipeline and Test Orchestration](#8.2).
- For benchmark suites, release workflows, and performance tracking, see [Release Testing and Benchmarks](#8.3).
- For shared fixtures, test harnesses, and Bazel conventions, see [Testing Utilities and Fixtures](#8.4).

---

## 1. Build System and Package Management

Ray's build architecture integrates **Bazel** for native C/C++ compilation (`_raylet`, GCS, Plasma store) configured via `[BUILD.bazel:1-206]()`, `[WORKSPACE:1-48]()`, and `[bazel/ray.bzl:1-50]()`. Dependency management is centralized through lock files and the `raydepsets` tool, which leverages `uv` for fast resolution across platforms and installation extras [ci/raydepsets/cli.py:30-90](). Workspace dependency orchestration is coordinated through `[bazel/ray_deps_setup.bzl:86-128]()`.

The diagram below bridges the high-level packaging subsystems to their underlying codebase entities:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PythonSetup["SetupOrchestration"]
        BazelBuild["NativeCompilation"]
        DepLocking["DependencyLocking"]
    end
    
    subgraph "CodeEntitySpace"
        RootBuild["BUILD.bazel"]
        WorkspaceFile["WORKSPACE"]
        DepCli["ci/raydepsets/cli.py"]
        DepsSetup["bazel/ray_deps_setup.bzl"]
        RayBzl["bazel/ray.bzl"]
    end
    
    PythonSetup --> RayBzl
    BazelBuild --> RootBuild
    BazelBuild --> WorkspaceFile
    BazelBuild --> DepsSetup
    DepLocking --> DepCli
```
Sources: [BUILD.bazel:1-206](), [WORKSPACE:1-48](), [ci/raydepsets/cli.py:30-90](), [bazel/ray_deps_setup.bzl:86-128](), [bazel/ray.bzl:1-50]()

For comprehensive details on wheel builds, third-party vendoring, and GPU provisioning, see [Package Management and Dependencies](#8.1).

---

## 2. CI/CD Pipelines and Test Orchestration

Ray uses **Buildkite** to orchestrate all continuous integration pipelines, utilizing intelligent test selection (`determine_tests_to_run.py`) to map git diffs to specific component tags (`core`, `serve`, `data`, `ml`, `rllib`) [ci/pipeline/determine_tests_to_run.py:60-91](). Containerized build environments and test execution parameters are governed by configuration files and `.bazelrc` settings [/.bazelrc:1-35]().

The following diagram maps the CI orchestration workflow to its concrete implementation files:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TestSelection["TestSelectionService"]
        ContainerBuilds["ContainerOrchestration"]
        TestRunner["TestExecutionEngine"]
    end
    
    subgraph "CodeEntitySpace"
        DetermineScript["ci/pipeline/determine_tests_to_run.py"]
        RayCiBuild["ci/ray_ci/BUILD.bazel"]
        BazelRc[".bazelrc"]
    end
    
    TestSelection --> DetermineScript
    ContainerBuilds --> RayCiBuild
    TestRunner --> BazelRc
```
Sources: [ci/pipeline/determine_tests_to_run.py:12-215](), [ci/ray_ci/BUILD.bazel:1-70](), [.bazelrc:1-35]()

For detailed documentation on pipeline definitions, container images, lint jobs, and flaky test management, see [CI/CD Pipeline and Test Orchestration](#8.2).

---

## 3. Release Testing and Benchmarks

Ray's release framework provides robust validation for production readiness across multiple cloud providers and hardware architectures. Benchmark definitions and execution rules are organized under `release/` [release/BUILD.bazel:1-100](). The framework coordinates Bring-Your-Own-Device (BYOD) image builds, retry logic, and performance metrics collection.

| Component / Subsystem | Configuration & Source Entities | Primary Target Tags |
|-----------------------|---------------------------------|---------------------|
| Serve Smoke & Load Tests | `[release/BUILD.bazel:66-100]()` | `team:serve` |
| ML & Train Benchmarks | `[release/BUILD.bazel:106-130]()` | `team:ml` |
| Data Processing Workloads | `[release/BUILD.bazel:132-172]()` | `team:data` |
| CI Release Automation | `[ci/ray_ci/BUILD.bazel:1-65]()` | `team:ci` |

Sources: [release/BUILD.bazel:1-172](), [ci/ray_ci/BUILD.bazel:1-65]()

For complete information on benchmark suites, glue logic (`AnyscaleJobRunner`), and performance tracking, see [Release Testing and Benchmarks](#8.3).

---

## 4. Testing Utilities and Fixtures

To reduce boilerplate and standardize testing patterns, Ray maintains shared test infrastructure. This includes package-level test targets defined in `[ci/raydepsets/BUILD.bazel:35-60]()`, custom test harnesses, and standard `BUILD.bazel` test target conventions [BUILD.bazel:47-58]().

Sources: [BUILD.bazel:47-58](), [ci/raydepsets/BUILD.bazel:35-60]()

For details on shared helpers, conftest fixtures, and cluster harnesses, see [Testing Utilities and Fixtures](#8.4).

---

