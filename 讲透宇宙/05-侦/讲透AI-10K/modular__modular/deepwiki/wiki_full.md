# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/mojo_feature_request.yaml](.github/ISSUE_TEMPLATE/mojo_feature_request.yaml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [BUILD.bazel](BUILD.bazel)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Kernels/lib/max_license/BUILD.bazel](Kernels/lib/max_license/BUILD.bazel)
- [LICENSE](LICENSE)
- [Licenses/APACHE_LICENSE](Licenses/APACHE_LICENSE)
- [Licenses/BUILD.bazel](Licenses/BUILD.bazel)
- [Licenses/MAX_LICENSE](Licenses/MAX_LICENSE)
- [Licenses/README.md](Licenses/README.md)
- [Licenses/Third-Party-Notices](Licenses/Third-Party-Notices)
- [Mojo/AGENTS.md](Mojo/AGENTS.md)
- [Mojo/CLAUDE.md](Mojo/CLAUDE.md)
- [Mojo/docs/compiler/WorkingInOSRepo.md](Mojo/docs/compiler/WorkingInOSRepo.md)
- [Mojo/docs/compiler/manual/CompileTimeProfiling.md](Mojo/docs/compiler/manual/CompileTimeProfiling.md)
- [Mojo/stdlib/test/math/test_erfc_cases.mojo](Mojo/stdlib/test/math/test_erfc_cases.mojo)
- [README.md](README.md)
- [Support/include/Support/Profiling/PluginABI.h](Support/include/Support/Profiling/PluginABI.h)
- [Support/include/Support/Profiling/Ranges.h](Support/include/Support/Profiling/Ranges.h)
- [Support/include/Support/TypeID.h](Support/include/Support/TypeID.h)
- [Support/lib/ProfilerHostGlue.cpp](Support/lib/ProfilerHostGlue.cpp)
- [Support/lib/Profiling/Ranges.cpp](Support/lib/Profiling/Ranges.cpp)
- [Support/lib/Profiling/TimeProfiler.cpp](Support/lib/Profiling/TimeProfiler.cpp)
- [Support/lib/TypeID.cpp](Support/lib/TypeID.cpp)
- [bazel/api.bzl](bazel/api.bzl)
- [bazel/config.bzl](bazel/config.bzl)
- [bazel/docs/usage.md](bazel/docs/usage.md)
- [bazel/internal/cc-toolchain/args/modular/BUILD.bazel](bazel/internal/cc-toolchain/args/modular/BUILD.bazel)
- [bazel/internal/cc_transition.bzl](bazel/internal/cc_transition.bzl)
- [bazel/internal/modular_versioned_expand_template.bzl](bazel/internal/modular_versioned_expand_template.bzl)
- [bazel/internal/use_aiperf_transition.bzl](bazel/internal/use_aiperf_transition.bzl)
- [bazel/lint/.rumdl.toml](bazel/lint/.rumdl.toml)
- [bazel/public-patches/dynolog.BUILD](bazel/public-patches/dynolog.BUILD)
- [bazel/public-patches/libkineto.BUILD](bazel/public-patches/libkineto.BUILD)
- [bazel/public-patches/libkineto.bzl](bazel/public-patches/libkineto.bzl)
- [max/AGENTS.md](max/AGENTS.md)
- [max/examples/capi/README.md](max/examples/capi/README.md)
- [max/examples/capi/test_capi_v3.py](max/examples/capi/test_capi_v3.py)
- [max/kernels/AGENTS.md](max/kernels/AGENTS.md)
- [max/kernels/CLAUDE.md](max/kernels/CLAUDE.md)
- [max/kernels/benchmarks/gpu/linalg/bench_matmul.yaml](max/kernels/benchmarks/gpu/linalg/bench_matmul.yaml)
- [max/kernels/test/gpu/compile/test_compile_gcn.mojo](max/kernels/test/gpu/compile/test_compile_gcn.mojo)
- [max/python/docs/AGENTS.md](max/python/docs/AGENTS.md)
- [max/python/docs/BUILD.bazel](max/python/docs/BUILD.bazel)
- [max/python/docs/CLAUDE.md](max/python/docs/CLAUDE.md)
- [max/python/docs/README.md](max/python/docs/README.md)
- [max/python/docs/check_api_coverage.py](max/python/docs/check_api_coverage.py)
- [max/python/docs/conf.py.in](max/python/docs/conf.py.in)
- [max/python/docs/functional.rst](max/python/docs/functional.rst)
- [max/python/docs/nn.kv_cache.rst](max/python/docs/nn.kv_cache.rst)
- [max/python/docs/sphinx_ext/__init__.py](max/python/docs/sphinx_ext/__init__.py)
- [max/python/docs/sphinx_ext/docstring_sources.py](max/python/docs/sphinx_ext/docstring_sources.py)
- [max/python/docs/sphinx_ext/markdown_builder.py](max/python/docs/sphinx_ext/markdown_builder.py)
- [max/python/docs/sphinx_ext/nanobind_methods.py](max/python/docs/sphinx_ext/nanobind_methods.py)
- [max/python/docs/sphinx_ext/signatures.py](max/python/docs/sphinx_ext/signatures.py)
- [max/python/docs/sphinx_ext/source_files.py](max/python/docs/sphinx_ext/source_files.py)
- [max/python/docs/sphinx_ext/typing_xrefs.py](max/python/docs/sphinx_ext/typing_xrefs.py)
- [max/python/max/_core/__init__.pyi](max/python/max/_core/__init__.pyi)
- [max/python/max/_core/dlpack.pyi](max/python/max/_core/dlpack.pyi)
- [max/python/max/_core/metrics.pyi](max/python/max/_core/metrics.pyi)
- [max/python/max/pipelines/lib/eplb_rebalance.py](max/python/max/pipelines/lib/eplb_rebalance.py)
- [max/python/max/serve/media/generated_media.py](max/python/max/serve/media/generated_media.py)
- [max/tests/integration/graph/test_graph_copy.py](max/tests/integration/graph/test_graph_copy.py)
- [max/tests/integration/graph/test_graph_error_messages.py](max/tests/integration/graph/test_graph_error_messages.py)
- [max/tests/integration/tensor/distributed/rules/_fixtures.py](max/tests/integration/tensor/distributed/rules/_fixtures.py)
- [max/tests/tests/test_generated_dialects.py](max/tests/tests/test_generated_dialects.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This repository hosts open-source components of the Modular Platform, including the **Mojo language** and the **MAX Framework** for AI development and deployment [README.md:12-16](). The codebase spans language and compiler work, GPU programming and kernels, Python APIs, model pipelines, and inference serving [README.md:46-65]().

For details, see [Getting Started](#1.1) for setup and development commands, [Repository Navigation Guide](#1.2) for the top-level layout and subsystem relationships, and [Shared Infrastructure Libraries (Support, AsyncRT, Cache, Init)](#1.3) for the shared foundation. The repository’s contributor guide directs contributors to the guidance for the specific area they plan to change [CONTRIBUTING.md:46-60]().

Sources: [README.md:12-16](), [README.md:46-65](), [CONTRIBUTING.md:46-60]()

## Repository Structure

At a high level, Mojo and MAX are the repository’s two principal areas. Mojo includes its compiler and standard library; MAX includes GPU programming APIs and kernels, Python APIs, model pipelines, and serving [README.md:46-65](). The diagrams below connect these subsystem names to concrete repository paths for codebase navigation.

### System-to-Code Mapping

**Mojo and MAX: subsystem-to-path map**

```mermaid
graph TB
    Mojo["Mojo language"]
    MojoCompiler["Mojo compiler: Mojo/"]
    MojoStdlib["Mojo standard library: Mojo/stdlib"]
    MAX["MAX Framework"]
    MAXGPU["MAX GPU programming abstractions: max/mojo/max/gpu"]
    MAXKernels["MAX accelerator library: max/kernels"]
    MAXGraphCompiler["MAX graph compiler: GraphCompiler"]
    MAXRuntime["MAX runtime: MLRT"]
    MAXFramework["MAX AI framework: max/python/max"]
    Pipelines["MAX model pipelines: max/python/max/pipelines"]
    Serving["MAX inference server: max/python/max/serve"]

    Mojo --> MojoCompiler
    Mojo --> MojoStdlib
    MAX --> MAXGPU
    MAX --> MAXKernels
    MAX --> MAXGraphCompiler
    MAX --> MAXRuntime
    MAX --> MAXFramework
    MAXFramework --> Pipelines
    MAXFramework --> Serving
```

Sources: [README.md:46-65]()

**MAX Python API: package entities**

The generated `max._core` package declarations expose modules including `driver`, `engine`, `graph`, `metrics`, `mlrt`, and `profiler` [max/python/max/_core/__init__.pyi:24-64](). This mapping provides a second entry point from API concepts to code entities.

```mermaid
graph LR
    MAXPython["MAX Python APIs"]
    Core["max._core"]
    Driver["driver"]
    Engine["engine"]
    Graph["graph"]
    Metrics["metrics"]
    MLRT["mlrt"]
    Profiler["profiler"]

    MAXPython --> Core
    Core --> Driver
    Core --> Engine
    Core --> Graph
    Core --> Metrics
    Core --> MLRT
    Core --> Profiler
```

Sources: [max/python/max/_core/__init__.pyi:24-64]()

### Mojo Language and Standard Library

The repository includes the Mojo compiler and standard library, with Mojo examples and documentation also listed as available source areas [README.md:46-50](), [README.md:64-65](). For this page’s broader language and compiler topics, see [Mojo Language Core](#2) and its child pages.

Sources: [README.md:46-50](), [README.md:64-65]()

### MAX AI Platform

MAX’s source areas include GPU programming abstractions, accelerator kernels, a graph compiler and runtime, Python framework APIs, model pipelines, and an inference server [README.md:51-65](). The MAX SDK guidance describes the Graph, Driver, and Engine APIs alongside pipelines and serving, while its component overview identifies graph construction, model architectures, and request-serving infrastructure [max/AGENTS.md:8-15](), [max/AGENTS.md:53-80](). See [MAX AI Platform](#3) for the detailed subsystem pages.

Sources: [README.md:51-65](), [max/AGENTS.md:8-15](), [max/AGENTS.md:53-80]()

## Build and Development Environment

The repository uses the `./bazelw` wrapper for builds and tests; the root development guidance gives examples for building and testing all targets or specific Mojo and MAX targets [CLAUDE.md:16-37](). Pixi is used for environment management where a directory provides a `pixi.toml`, and its tasks can run tools such as Mojo [CLAUDE.md:39-66](). For setup instructions and first-run examples, see [Getting Started](#1.1).

Sources: [CLAUDE.md:16-66]()

### Dependency Management

The root `pyproject.toml` declares the `modular` project and Python version requirement, and configures formatting and linting tools [pyproject.toml:1-12](), [pyproject.toml:29-60](). The repository’s broader dependency and toolchain details belong in [Build System and Dependency Management](#4).

Sources: [pyproject.toml:1-12](), [pyproject.toml:29-60]()

**Development tools and build entry points**

```mermaid
graph LR
    Pixi["Pixi environment and tasks"]
    Bazelw["./bazelw"]
    Build["Bazel build or test targets"]
    MojoCLI["//Mojo:mojo"]
    MAXPipeline["//max/python/max/_entrypoints:pipelines"]
    Formatting["formatting and lint configuration"]
    Pyproject["pyproject.toml"]

    Pixi --> MojoCLI
    Bazelw --> Build
    Build --> MojoCLI
    Build --> MAXPipeline
    Pyproject --> Formatting
```

Sources: [CLAUDE.md:16-66](), [README.md:27-40](), [pyproject.toml:1-12](), [pyproject.toml:29-60]()

### Development Workflow

Use Bazel targets to build and test the area being changed; the repository guidance provides examples for root-level and MAX-specific targets [CLAUDE.md:16-37](), [max/AGENTS.md:18-50](). Formatting and lint behavior is configured in `pyproject.toml`, while the contributor guide recommends formatting changes and running relevant tests before submitting [pyproject.toml:8-60](), [CONTRIBUTING.md:110-151](). For area-specific workflows, see [Getting Started](#1.1).

Sources: [CLAUDE.md:16-37](), [max/AGENTS.md:18-50](), [pyproject.toml:8-60](), [CONTRIBUTING.md:110-151]()

## Navigating the Wiki

The wiki’s top-level pages cover Mojo, MAX, build and dependency management, development tools, and a glossary. This page links to its three child pages for initial setup, repository layout, and shared infrastructure.

- [Getting Started](#1.1) — Setup, Pixi environments, Bazel commands, and MAX server startup.
- [Repository Navigation Guide](#1.2) — Top-level directories and how the repository’s pieces relate.
- [Shared Infrastructure Libraries (Support, AsyncRT, Cache, Init)](#1.3) — Cross-cutting C++ foundation and related infrastructure.

The repository README identifies Mojo and MAX as the platform’s open-source components and lists the corresponding compiler, standard library, kernel, graph compiler, runtime, Python framework, pipeline, and serving paths [README.md:46-65](). The root development guidance describes Bazel and Pixi as development tools [CLAUDE.md:16-66]().

Sources: [README.md:46-65](), [CLAUDE.md:16-66]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.bazelversion](.bazelversion)
- [Mojo/examples/life/pixi.lock](Mojo/examples/life/pixi.lock)
- [Mojo/examples/operators/pixi.lock](Mojo/examples/operators/pixi.lock)
- [Mojo/examples/python-interop/pixi.lock](Mojo/examples/python-interop/pixi.lock)
- [Mojo/examples/testing/pixi.lock](Mojo/examples/testing/pixi.lock)
- [Mojo/pixi.lock](Mojo/pixi.lock)
- [bazel/internal/bazel-debug.sh](bazel/internal/bazel-debug.sh)
- [bazel/internal/common.bazelrc](bazel/internal/common.bazelrc)
- [bazel/internal/detect_local_resources.sh](bazel/internal/detect_local_resources.sh)
- [bazel/internal/pytest_runner.py](bazel/internal/pytest_runner.py)
- [bazel/mojo.MODULE.bazel](bazel/mojo.MODULE.bazel)
- [bazel/public-patches/grpc-loads.patch](bazel/public-patches/grpc-loads.patch)
- [bazel/public-patches/rules_pycross_exports.patch](bazel/public-patches/rules_pycross_exports.patch)
- [max/examples/capi/pixi.lock](max/examples/capi/pixi.lock)
- [max/examples/custom-models/pixi.lock](max/examples/custom-models/pixi.lock)
- [max/examples/custom-models/qwen2/__init__.py](max/examples/custom-models/qwen2/__init__.py)
- [max/examples/custom-models/qwen2/arch.py](max/examples/custom-models/qwen2/arch.py)
- [max/examples/custom-models/qwen2/model.py](max/examples/custom-models/qwen2/model.py)
- [max/examples/custom_ops/pixi.lock](max/examples/custom_ops/pixi.lock)
- [max/examples/gpu-block-and-warp/pixi.lock](max/examples/gpu-block-and-warp/pixi.lock)
- [max/examples/gpu-functions/pixi.lock](max/examples/gpu-functions/pixi.lock)
- [max/examples/gpu-intro/pixi.lock](max/examples/gpu-intro/pixi.lock)
- [max/examples/modules/pixi.lock](max/examples/modules/pixi.lock)
- [max/examples/music_generation/pixi.lock](max/examples/music_generation/pixi.lock)
- [max/examples/pytorch_custom_ops/addition.py](max/examples/pytorch_custom_ops/addition.py)
- [max/examples/pytorch_custom_ops/pixi.lock](max/examples/pytorch_custom_ops/pixi.lock)
- [max/tests/integration/accuracy/smoke_tests/bisect_smoke_test.py](max/tests/integration/accuracy/smoke_tests/bisect_smoke_test.py)
- [max/tests/integration/architectures/dspark_draft/BUILD.bazel](max/tests/integration/architectures/dspark_draft/BUILD.bazel)
- [tools/bazel](tools/bazel)

</details>



## Purpose and Scope
This page provides technical instructions and architectural details for setting up the Modular development environment, managing environment isolation via Pixi [max/examples/pytorch_custom_ops/pixi.lock:1-26](), building components using Bazel [bazel/mojo.MODULE.bazel:1-47](), initializing MAX server pipelines [README.md:37-40](), configuring local transformers utilities, and adhering to development standards specified across subsystem `CLAUDE.md` documents.

Sources: [max/examples/pytorch_custom_ops/pixi.lock:1-26](), [bazel/mojo.MODULE.bazel:1-47](), [README.md:37-40]()

---

## Environment Configuration and Pixi Isolation

The Modular repository utilizes **Pixi** for cross-platform package management and environment isolation. Pixi ensures deterministic dependency resolution across distinct subsystems—such as custom operators, C-API bindings, and GPU compute examples—by leveraging subsystem-specific lock files [max/examples/capi/pixi.lock:1-25](), [max/examples/custom_ops/pixi.lock:1-25]().

### Pixi Environment Management
Each subsystem contains a `pixi.toml` and a corresponding `pixi.lock` file that pins exact versions of the Mojo compiler, MAX core runtime, and underlying system libraries [max/examples/custom-models/pixi.lock:1-26](), [max/examples/modules/pixi.lock:1-25](). 

Key steps to establish the environment:
1. Install Pixi on the host machine.
2. Navigate to a specific target directory (e.g., `max/examples/custom_ops/`).
3. Execute `pixi install` to parse the lock file and populate the local `.pixi/` environment [max/examples/custom_ops/pixi.lock:1-25]().
4. Run `pixi shell` to activate the isolated execution context.

### Toolchain and Channel Configuration
Environments pull binary distributions from the Modular nightly channel (`https://conda.modular.com/max-nightly/`) alongside `conda-forge` and PyTorch channels [max/examples/pytorch_custom_ops/pixi.lock:22-26](). 

**System Architecture: Environment to Toolchain Resolution**
```mermaid
graph TD
    subgraph "Environment_Specification"
        PixiLock["max/examples/custom_ops/pixi.lock"] --> NightlyChannel["conda.modular.com/max-nightly"]
        PixiLock --> CondaForge["conda-forge"]
    end

    subgraph "Resolved_Packages"
        NightlyChannel --> MojoCompiler["mojo-compiler-1.3.0"]
        NightlyChannel --> MaxCore["max-core-26.8.0"]
        CondaForge --> PythonRuntime["python-3.13"]
    end

    subgraph "Execution_Context"
        MojoCompiler --> PixiShell["pixi shell"]
        MaxCore --> PixiShell
        PythonRuntime --> PixiShell
    end
```
Sources: [max/examples/pytorch_custom_ops/pixi.lock:20-26](), [max/examples/custom_ops/pixi.lock:87-90]()

---

## Build System (Bazel)

Bazel serves as the primary build orchestrator for compiling Mojo standard library components, MAX graph transformations, and integration test suites. Platform-specific parameters are handled via `.bazelrc` defaults and module extensions.

### Mojo Toolchain Integration
The Bazel workspace integrates the Mojo compiler and platform modules using `bazel/mojo.MODULE.bazel` [bazel/mojo.MODULE.bazel:1-15](). The extension calls `mojo.toolchain` to fetch prebuilt packages or build them from source according to `MOJO_PACKAGE_VERSION` [bazel/mojo.MODULE.bazel:9-14]().

Wheel rebuilding and platform abstractions are defined for distinct target architectures [bazel/mojo.MODULE.bazel:21-36]():
* `linux_aarch64` [bazel/mojo.MODULE.bazel:22]()
* `linux_x86_64` [bazel/mojo.MODULE.bazel:23]()
* `macos_arm64` [bazel/mojo.MODULE.bazel:24]()

### Dependency and Wheel Repositories
Custom repository rules such as `rebuild_wheel` unpack and reassemble platform wheels under `module_platlib_<platform>` [bazel/mojo.MODULE.bazel:19-36](). Auxiliary tooling like `mblack_wheel` is fetched via `http_file` rules for automated Mojo source formatting [bazel/mojo.MODULE.bazel:38-47]().

### Common Bazel Operations
* **Full Repository Build**: `./bazelw build //...` [README.md:30]()
* **Execute Mojo Scripts**: `./bazelw run //Mojo:mojo -- Mojo/examples/hello.mojo` [README.md:30]()
* **Run MAX Pipeline Entrypoints**: `./bazelw run //max/python/max/_entrypoints:pipelines -- generate --model Qwen/Qwen3.5-0.8B` [README.md:37-40]()

**System Architecture: Bazel Workspace and Toolchain Resolution**
```mermaid
graph LR
    subgraph "Module_Definition"
        MojoModule["bazel/mojo.MODULE.bazel"] --> MojoExt["mojo = use_extension(...)"]
    end

    subgraph "Repository_Rules"
        MojoExt --> MojoToolchains["mojo_toolchains"]
        MojoModule --> RebuildWheel["rebuild_wheel(module_platlib)"]
        MojoModule --> HttpFile["http_file(mblack_wheel)"]
    end

    subgraph "Compilation_Targets"
        MojoToolchains --> BazelBuild["bazel build //..."]
        RebuildWheel --> BazelBuild
        HttpFile --> BazelBuild
    end
```
Sources: [bazel/mojo.MODULE.bazel:1-47](), [README.md:30-40]()

---

## MAX Server Startup and Pipeline Orchestration

The MAX AI inference platform provides high-performance pipeline execution and serving infrastructure. 

### Server and Inference Session Lifecycle
The Python entrypoint `max/python/max/_entrypoints` orchestrates model loading, weight mapping, and request scheduling [README.md:37-40](). The runtime depends on optimized linear algebra and sparse tensor primitives provided by underlying conda packages such as `libopenblas` and `liblapack` [max/examples/capi/pixi.lock:30-39]().

To instantiate local model execution or start serving endpoints, users interact with `InferenceSession` abstractions defined in the MAX Python API.

Sources: [max/examples/capi/pixi.lock:30-39](), [README.md:37-40]()

---

## Containerization and Local Transformers Setup

For local experimentation with Hugging Face models and custom weights, the repository provides utility scripts under `utils/local_transformers_setup` alongside Docker configurations. These tooling scripts facilitate weight downloading, `safetensors` validation, and alignment with the `InferenceSession` expected schema before compiling graphs via the MAX Graph Compiler.

Sources: [max/examples/custom-models/qwen2/model.py]()

---

## First-Run Examples and Subsystem Validation

The repository includes isolated standalone examples that verify toolchain correctness and package dependencies across multiple domains:
* **Python Interoperability**: `Mojo/examples/python-interop/pixi.lock` [Mojo/examples/python-interop/pixi.lock:1-25]()
* **Cellular Automata (Life)**: `Mojo/examples/life/pixi.lock` [Mojo/examples/life/pixi.lock:1-25]()
* **Custom Operators**: `Mojo/examples/operators/pixi.lock` [Mojo/examples/operators/pixi.lock:1-25]()
* **Testing Infrastructure**: `Mojo/examples/testing/pixi.lock` [Mojo/examples/testing/pixi.lock:1-25]()

**Entity Mapping: Code Examples to Pixi Environments**
```mermaid
graph TD
    subgraph "Example_Subsystems"
        PythonInterop["python-interop"]
        LifeGame["life"]
        Operators["operators"]
        Testing["testing"]
    end

    subgraph "Lock_Entities"
        LockInterop["Mojo/examples/python-interop/pixi.lock"]
        LockLife["Mojo/examples/life/pixi.lock"]
        LockOps["Mojo/examples/operators/pixi.lock"]
        LockTest["Mojo/examples/testing/pixi.lock"]
    end

    PythonInterop --> LockInterop
    LifeGame --> LockLife
    Operators --> LockOps
    Testing --> LockTest
```
Sources: [Mojo/examples/python-interop/pixi.lock:1-25](), [Mojo/examples/life/pixi.lock:1-25](), [Mojo/examples/operators/pixi.lock:1-25](), [Mojo/examples/testing/pixi.lock:1-25]()

---

## Development Guidelines and CLAUDE.md Best Practices

Contributors must adhere to established repository standards:
* **Subsystem Organization**: Core features are organized into modular directories including `/Mojo`, `/GraphCompiler`, `/MLRT`, and `/max` [README.md:46-64]().
* **Formatting**: Mojo source files must be formatted using `mblack`, which is distributed via the `mblack_wheel` Bazel target [bazel/mojo.MODULE.bazel:38-47]().
* **Python Linting**: Python code style and linting rules are enforced via `pyproject.toml` configuration [pyproject.toml:29-147]().
* **Subsystem Guidelines (`CLAUDE.md`)**: Specific architectural constraints, prompt engineering standards, and developer workflows are documented in subsystem-level instruction files including `max/CLAUDE.md`, `max/kernels/CLAUDE.md`, `max/python/docs/CLAUDE.md`, and `Mojo/CLAUDE.md`.

Sources: [README.md:46-64](), [bazel/mojo.MODULE.bazel:38-47](), [pyproject.toml:29-147](), [max/CLAUDE.md](), [max/kernels/CLAUDE.md](), [max/python/docs/CLAUDE.md](), [Mojo/CLAUDE.md]()

---

# Page: Repository Navigation Guide

# Repository Navigation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/mojo_feature_request.yaml](.github/ISSUE_TEMPLATE/mojo_feature_request.yaml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Kernels/lib/max_license/BUILD.bazel](Kernels/lib/max_license/BUILD.bazel)
- [LICENSE](LICENSE)
- [Licenses/APACHE_LICENSE](Licenses/APACHE_LICENSE)
- [Licenses/BUILD.bazel](Licenses/BUILD.bazel)
- [Licenses/MAX_LICENSE](Licenses/MAX_LICENSE)
- [Licenses/README.md](Licenses/README.md)
- [Licenses/Third-Party-Notices](Licenses/Third-Party-Notices)
- [Mojo/docs/compiler/WorkingInOSRepo.md](Mojo/docs/compiler/WorkingInOSRepo.md)
- [Mojo/stdlib/test/math/test_erfc_cases.mojo](Mojo/stdlib/test/math/test_erfc_cases.mojo)
- [README.md](README.md)
- [SDK/BUILD.bazel](SDK/BUILD.bazel)
- [bazel/docs/usage.md](bazel/docs/usage.md)

</details>



The Modular repository is a unified codebase housing the Mojo programming language and the MAX AI inference platform. This page provides a technical map of the top-level directory layout and the relationship between core components, from low-level MLIR dialects and compilers to high-level Python pipelines and serving infrastructure.

## Repository Structure Overview

The repository is organized into several primary top-level directories, each serving a distinct role in the ecosystem.

| Directory | Primary Contents | Purpose |
| :--- | :--- | :--- |
| `Mojo/` | Standard library (`stdlib`), Python interop, and compiler/KGEN frontends | The core Mojo language ecosystem and its foundational libraries. |
| `max/` | Kernels (`kernels`), pipelines, serving infrastructure (`serve`), and Graph API | The MAX AI inference engine and platform layers. |
| `GraphCompiler/` | MLIR dialects (MO, MAP, MOGG), lowering passes, and device-graph synthesis | Compiles high-level computation graphs into optimized hardware-specific execution plans. |
| `MLRT/` | Runtime execution engine, device contexts, streams, and HAL plugin ABI | Manages model execution, device memory, and driver abstractions across CPU, CUDA, HIP, and Metal. |
| `Support/` | Cross-cutting C++ foundation, logging, configuration, and telemetry | Shared C++ utilities used across compiler, runtime, and infrastructure components. |
| `bazel/` | Build rules, toolchain configs, and API macros | Infrastructure for hermetic builds and cross-platform support. |
| `rust_kv/` | KV cache core pool, tier connectors, and FFI bindings | Rust workspace providing high-performance block management and tiering for MAX pipelines. |
| `docs/` | User-facing documentation and site configuration | High-level guides, sidebar definitions, and supported model tables. |
| `examples/` | GPU programming and custom model examples | Reference implementations for developers using Mojo and MAX. |

Sources: [README.md:32-65](), [CLAUDE.md:88-113]()

## Component Interconnectivity

The system is designed as a vertical stack where high-level Python pipelines orchestrate performance-critical kernels and graphs, which are compiled and executed via the MAX Engine, GraphCompiler, MLRT runtime, and Mojo runtime.

### Data Flow: From Pipeline to Hardware
1.  **Pipeline Layer**: High-level model architectures (e.g., Llama, DeepSeek) are defined in Python under `max/python/max/pipelines/`.
2.  **Graph Construction**: The `max.graph` and `max.nn` APIs allow building neural network computation graphs in Python, which are lowered via `GraphCompiler/`.
3.  **Kernel Execution**: Performance-critical operations are implemented as Mojo kernels in `max/kernels/` (e.g., `linalg`, `nn`, `kv_cache`).
4.  **Runtime Dispatch**: Execution is managed by `MLRT/` and device contexts interacting with hardware drivers.
5.  **Deployment**: Models are served via the `max serve` CLI or Docker containers utilizing OpenAI-compatible endpoints defined in `max/python/max/serve/`.

Sources: [README.md:48-66](), [CLAUDE.md:115-137]()

### Navigation Map: Natural Language to Code Entities

The following diagram maps high-level system concepts to their specific implementations, class names, and directory locations.

**System Concept to Code Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MojoStandardLibrary"]
        B["ModelArchitectures"]
        C["MAXGraphAPI"]
        D["GPUKernels"]
        E["RustKVComponents"]
        F["GraphCompiler"]
        G["RuntimeDriverLayer"]
    end

    subgraph "CodeEntitySpace"
        A1["Mojo/stdlib"]
        B1["max/python/max/pipelines"]
        C1["max/python/max/graph"]
        D1["max/kernels"]
        E1["rust_kv"]
        F1["GraphCompiler"]
        G1["MLRT"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
    F --> F1
    G --> G1
```
Sources: [README.md:48-66](), [CLAUDE.md:88-113]()

## Detailed Directory Breakdown

### 1. The Mojo Subsystem (`Mojo/`)
Contains the foundational components of the Mojo language and its standard library.
*   **`Mojo/stdlib/`**: The core standard library implementation [README.md:49-50]().
*   **`Mojo/docs/`**: Language proposals, manuals, and contributor guides.
*   **`Mojo/examples/`**: Standalone Mojo usage examples [README.md:64-65]().

Sources: [README.md:48-50](), [CLAUDE.md:90-95]()

### 2. The MAX Subsystem (`max/`)
The core of the Modular AI platform, bridging Python orchestration with high-performance kernels.
*   **`max/python/max/pipelines/`**: Orchestration logic and architecture definitions [README.md:60-61]().
*   **`max/kernels/`**: Performance compute kernels written in Mojo for GPU and CPU [README.md:53-54]().
*   **`max/python/max/serve/`**: The MAX inference server implementation for OpenAI-compatible endpoints [README.md:62-63]().
*   **`max/mojo/max/`**: Mojo bindings for MAX GPU programming APIs (`max.gpu`) [README.md:51-52]().

Sources: [README.md:51-63](), [CLAUDE.md:96-110]()

### 3. Graph Compiler (`GraphCompiler/`)
Houses MLIR dialect definitions (`MO`, `MAP`, `MOGG`), lowering passes, and device-graph synthesis infrastructure.

Sources: [README.md:55-55](), [CLAUDE.md:88-113]()

### 4. MAX Runtime (`MLRT/`)
Provides the low-level execution engine, device contexts, streams, events, and the HAL plugin ABI for executing compiled graphs across hardware backends.

Sources: [README.md:56-56](), [SDK/BUILD.bazel:16-27]()

### 5. Support Library (`Support/`)
Cross-cutting C++ foundation offering utilities, logging, configuration management, and telemetry support.

Sources: [README.md:32-65](), [CLAUDE.md:88-113]()

### 6. The Rust KV Workspace (`rust_kv/`)
Houses the high-performance memory management and caching infrastructure written in Rust.
*   **`rust_kv/kv-core/`**: Block pool, hashing, and prefix-hit geometry management.
*   **`rust_kv/kv-tier-connector/`**: Disk, host, and GPU tiering along with copy engines consumed by `max.pipelines.kv_cache`.

Sources: [README.md:32-65](), [CLAUDE.md:88-113]()

### 7. Documentation and Examples (`docs/`, `examples/`)
*   **`docs/`**: Source files for user-facing documentation and site configurations.
*   **`examples/`**: Standalone samples demonstrating Mojo and MAX capabilities.

Sources: [README.md:64-65](), [CLAUDE.md:111-112]()

## Task-Based Navigation

To find code for common development tasks, refer to the table below:

| Task | Key Files / Directories |
| :--- | :--- |
| **Adding a new LLM architecture** | `max/python/max/pipelines/` |
| **Defining a custom layer or operator** | `max/python/max/nn/` or `max/python/max/experimental/nn/` |
| **Modifying Mojo Stdlib** | `Mojo/stdlib/` |
| **Working with GPU kernels** | `max/kernels/` |
| **Updating Bazel build rules** | `bazel/` |
| **Rust KV / Tiering logic** | `rust_kv/` |
| **Graph lowering and MLIR passes** | `GraphCompiler/` |
| **Runtime device drivers** | `MLRT/` |

Sources: [README.md:48-66](), [CLAUDE.md:88-113]()

## System Architecture Diagram

The following diagram illustrates the relationship between the high-level Python orchestration components, kernel layer, compiler, runtime, and underlying Rust/Mojo execution infrastructure.

**Modular Platform Component Hierarchy**
```mermaid
graph TD
    subgraph "PythonOrchestration"
        P["max.pipelines"]
        S["max serve"]
        G["max.graph"]
    end

    subgraph "CompilationAndRuntime"
        GC["GraphCompiler"]
        RT["MLRT"]
    end

    subgraph "ExecutionAndState"
        K["max/kernels"]
        RK["rust_kv"]
    end

    subgraph "BuildAndTooling"
        B["bazel"]
        TC["Mojo Compiler"]
    end

    P --> G
    S --> P
    G --> GC
    GC --> RT
    RT --> K
    P --> RK
    B --> TC
    B --> P
    B --> K
```
Sources: [README.md:48-66](), [CLAUDE.md:88-113]()

---

# Page: Shared Infrastructure Libraries (Support, AsyncRT, Cache, Init)

# Shared Infrastructure Libraries (Support, AsyncRT, Cache, Init)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AsyncRT/BUILD.bazel](AsyncRT/BUILD.bazel)
- [AsyncRT/benchmarks/BUILD.bazel](AsyncRT/benchmarks/BUILD.bazel)
- [AsyncRT/benchmarks/README.md](AsyncRT/benchmarks/README.md)
- [AsyncRT/docs/README.md](AsyncRT/docs/README.md)
- [AsyncRT/include/AsyncRT/CompilerSupport/LLVMThreadPool.h](AsyncRT/include/AsyncRT/CompilerSupport/LLVMThreadPool.h)
- [AsyncRT/include/AsyncRT/ForwardDecls.h](AsyncRT/include/AsyncRT/ForwardDecls.h)
- [AsyncRT/include/AsyncRT/Runtime/Algorithms.h](AsyncRT/include/AsyncRT/Runtime/Algorithms.h)
- [AsyncRT/include/AsyncRT/Runtime/AsyncValue.h](AsyncRT/include/AsyncRT/Runtime/AsyncValue.h)
- [AsyncRT/include/AsyncRT/Runtime/Globals/Globals.h](AsyncRT/include/AsyncRT/Runtime/Globals/Globals.h)
- [AsyncRT/include/AsyncRT/Runtime/RuntimeCLOptions.h](AsyncRT/include/AsyncRT/Runtime/RuntimeCLOptions.h)
- [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h](AsyncRT/include/AsyncRT/Runtime/WorkQueue.h)
- [AsyncRT/lib/CompilerSupport/LLVMThreadPool.cpp](AsyncRT/lib/CompilerSupport/LLVMThreadPool.cpp)
- [AsyncRT/lib/Runtime/AsyncValue.cpp](AsyncRT/lib/Runtime/AsyncValue.cpp)
- [AsyncRT/lib/Runtime/DebuggingAllocators.cpp](AsyncRT/lib/Runtime/DebuggingAllocators.cpp)
- [AsyncRT/lib/Runtime/Globals/Globals.cpp](AsyncRT/lib/Runtime/Globals/Globals.cpp)
- [AsyncRT/lib/Runtime/SingleThreadWorkQueue.cpp](AsyncRT/lib/Runtime/SingleThreadWorkQueue.cpp)
- [AsyncRT/lib/Runtime/TCMallocAllocator.cpp](AsyncRT/lib/Runtime/TCMallocAllocator.cpp)
- [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp](AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp)
- [AsyncRT/lib/Support/ThreadAffinity.cpp](AsyncRT/lib/Support/ThreadAffinity.cpp)
- [AsyncRT/tools/crash-report-path-info/BUILD.bazel](AsyncRT/tools/crash-report-path-info/BUILD.bazel)
- [AsyncRT/tools/crash-report-path-info/crash-report-path-info.cpp](AsyncRT/tools/crash-report-path-info/crash-report-path-info.cpp)
- [AsyncRT/tools/crash-test-dummy/BUILD.bazel](AsyncRT/tools/crash-test-dummy/BUILD.bazel)
- [AsyncRT/tools/crash-test-dummy/crash-test-dummy.cpp](AsyncRT/tools/crash-test-dummy/crash-test-dummy.cpp)
- [AsyncRT/unittests/AllocatorTest.cpp](AsyncRT/unittests/AllocatorTest.cpp)
- [AsyncRT/unittests/AsyncValueTest.cpp](AsyncRT/unittests/AsyncValueTest.cpp)
- [AsyncRT/unittests/BUILD.bazel](AsyncRT/unittests/BUILD.bazel)
- [AsyncRT/unittests/LLVMThreadPoolTest.cpp](AsyncRT/unittests/LLVMThreadPoolTest.cpp)
- [AsyncRT/unittests/WorkQueueTest.cpp](AsyncRT/unittests/WorkQueueTest.cpp)
- [Cache/BUILD.bazel](Cache/BUILD.bazel)
- [Cache/docs/README.md](Cache/docs/README.md)
- [Cache/include/Cache/BlobCache.h](Cache/include/Cache/BlobCache.h)
- [Cache/include/Cache/CacheTelemetryContext.h](Cache/include/Cache/CacheTelemetryContext.h)
- [Cache/include/Cache/CachedTransform.h](Cache/include/Cache/CachedTransform.h)
- [Cache/lib/BlobCache.cpp](Cache/lib/BlobCache.cpp)
- [Cache/lib/CacheTelemetryContext.cpp](Cache/lib/CacheTelemetryContext.cpp)
- [Cache/lib/CachedTransform.cpp](Cache/lib/CachedTransform.cpp)
- [Cache/test/BUILD.bazel](Cache/test/BUILD.bazel)
- [Cache/tools/BUILD.bazel](Cache/tools/BUILD.bazel)
- [Cache/tools/cache-mgr/BUILD.bazel](Cache/tools/cache-mgr/BUILD.bazel)
- [Cache/tools/cache-mgr/cache-mgr.cpp](Cache/tools/cache-mgr/cache-mgr.cpp)
- [Cache/unittests/BUILD.bazel](Cache/unittests/BUILD.bazel)
- [Cache/unittests/BlobCacheTest.cpp](Cache/unittests/BlobCacheTest.cpp)
- [Cache/unittests/CachedTransformTest.cpp](Cache/unittests/CachedTransformTest.cpp)
- [Config/BUILD.bazel](Config/BUILD.bazel)
- [GraphCompiler/BUILD.bazel](GraphCompiler/BUILD.bazel)
- [GraphCompiler/include/GraphCompiler/Passes.h](GraphCompiler/include/GraphCompiler/Passes.h)
- [GraphCompiler/lib/FrameworkFrontend/FrameworkFrontend.cpp](GraphCompiler/lib/FrameworkFrontend/FrameworkFrontend.cpp)
- [GraphCompiler/lib/MOGGDialect/Transforms/FormGraphBlobs.cpp](GraphCompiler/lib/MOGGDialect/Transforms/FormGraphBlobs.cpp)
- [GraphCompiler/test/integration/gpu/E2E/device-graph-execute-gpu.mlir](GraphCompiler/test/integration/gpu/E2E/device-graph-execute-gpu.mlir)
- [GraphCompiler/test/integration/gpu/E2E/mt-device-placed-inputs.mlir](GraphCompiler/test/integration/gpu/E2E/mt-device-placed-inputs.mlir)
- [GraphCompiler/test/integration/gpu/E2E/mt-device-placed-results.mlir](GraphCompiler/test/integration/gpu/E2E/mt-device-placed-results.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/mogg-form-graph-blobs.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/mogg-form-graph-blobs.mlir)
- [Init/BUILD.bazel](Init/BUILD.bazel)
- [Init/include/Init/DevelopmentSignalHandler.h](Init/include/Init/DevelopmentSignalHandler.h)
- [Init/include/Init/Init.h](Init/include/Init/Init.h)
- [Init/integration-test/python/BUILD.bazel](Init/integration-test/python/BUILD.bazel)
- [Init/integration-test/python/InitBindings.cpp](Init/integration-test/python/InitBindings.cpp)
- [Init/integration-test/python/test_script.py](Init/integration-test/python/test_script.py)
- [Init/integration-test/python/test_script_gil.py](Init/integration-test/python/test_script_gil.py)
- [Init/integration-test/python/test_signal_handler_python.py](Init/integration-test/python/test_signal_handler_python.py)
- [Init/integration-test/python/test_signal_handler_python_gil.py](Init/integration-test/python/test_signal_handler_python_gil.py)
- [Init/lib/DevelopmentSignalHandler.cpp](Init/lib/DevelopmentSignalHandler.cpp)
- [Init/lib/Init.cpp](Init/lib/Init.cpp)
- [Init/unittests/BUILD.bazel](Init/unittests/BUILD.bazel)
- [MLRT/include/MLRT/GraphRT/MEF/MEFAttr.h](MLRT/include/MLRT/GraphRT/MEF/MEFAttr.h)
- [Mojo/BUILD.bazel](Mojo/BUILD.bazel)
- [Mojo/README.md](Mojo/README.md)
- [Mojo/docs/compiler/README.md](Mojo/docs/compiler/README.md)
- [Mojo/include/Mojo/KGENDialect/KGENAttrs.td](Mojo/include/Mojo/KGENDialect/KGENAttrs.td)
- [Mojo/include/Mojo/KGENDialect/KGENDialectBytecode.td](Mojo/include/Mojo/KGENDialect/KGENDialectBytecode.td)
- [Mojo/include/Mojo/KGENDialect/ParameterReplacer.h](Mojo/include/Mojo/KGENDialect/ParameterReplacer.h)
- [Mojo/include/Mojo/MojoParser/IRValues.h](Mojo/include/Mojo/MojoParser/IRValues.h)
- [Mojo/include/Mojo/POPDialect/POPEnums.h](Mojo/include/Mojo/POPDialect/POPEnums.h)
- [Mojo/include/Mojo/Support/Configuration.h](Mojo/include/Mojo/Support/Configuration.h)
- [Mojo/include/Mojo/Support/Debugging.h](Mojo/include/Mojo/Support/Debugging.h)
- [Mojo/lib/MojoLLDB/REPL/MojoREPL.h](Mojo/lib/MojoLLDB/REPL/MojoREPL.h)
- [Mojo/lib/Support/Configuration.cpp](Mojo/lib/Support/Configuration.cpp)
- [Mojo/stdlib/test/collections/BUILD.bazel](Mojo/stdlib/test/collections/BUILD.bazel)
- [Mojo/stdlib/test/testing/BUILD.bazel](Mojo/stdlib/test/testing/BUILD.bazel)
- [Mojo/test/kgen/kgen-dialect/kgen-attrs.mlir](Mojo/test/kgen/kgen-dialect/kgen-attrs.mlir)
- [Mojo/test/kgen/kgen-tool/kgen-march-aarch64.mlir](Mojo/test/kgen/kgen-tool/kgen-march-aarch64.mlir)
- [Mojo/test/mojo-debug/BUILD.bazel](Mojo/test/mojo-debug/BUILD.bazel)
- [Mojo/test/mojo-integration/BUILD.bazel](Mojo/test/mojo-integration/BUILD.bazel)
- [Mojo/test/mojo-integration/compile_offload/target_plugin.mojo](Mojo/test/mojo-integration/compile_offload/target_plugin.mojo)
- [Mojo/test/mojo-parser/exprs/target_param.mojo](Mojo/test/mojo-parser/exprs/target_param.mojo)
- [Mojo/test/mojo-tool/BUILD.bazel](Mojo/test/mojo-tool/BUILD.bazel)
- [Mojo/test/mojo-tool/build/mojo_build_sanitize.mojo](Mojo/test/mojo-tool/build/mojo_build_sanitize.mojo)
- [Mojo/test/mojo-tool/build/mojo_build_sanitize_thread.mojo](Mojo/test/mojo-tool/build/mojo_build_sanitize_thread.mojo)
- [Mojo/tools/mojo-lsp-server/BUILD.bazel](Mojo/tools/mojo-lsp-server/BUILD.bazel)
- [Mojo/tools/mojo/BUILD.bazel](Mojo/tools/mojo/BUILD.bazel)
- [Support/BUILD.bazel](Support/BUILD.bazel)
- [Support/docs/Logging.md](Support/docs/Logging.md)
- [Support/include/Support/BuildInfo.h](Support/include/Support/BuildInfo.h)
- [Support/include/Support/Compiler/BytecodeReaderWriter.h](Support/include/Support/Compiler/BytecodeReaderWriter.h)
- [Support/include/Support/Compiler/Threading.h](Support/include/Support/Compiler/Threading.h)
- [Support/include/Support/Configuration.h](Support/include/Support/Configuration.h)
- [Support/include/Support/CrashReporting/CrashReporting.h](Support/include/Support/CrashReporting/CrashReporting.h)
- [Support/include/Support/Error.h](Support/include/Support/Error.h)
- [Support/include/Support/ErrorOr.h](Support/include/Support/ErrorOr.h)
- [Support/include/Support/ForwardDecls.h](Support/include/Support/ForwardDecls.h)
- [Support/include/Support/LLVMCompilerForwardDecls.h](Support/include/Support/LLVMCompilerForwardDecls.h)
- [Support/include/Support/LLVMForwardDecls.h](Support/include/Support/LLVMForwardDecls.h)
- [Support/include/Support/Log.h](Support/include/Support/Log.h)
- [Support/include/Support/LogFFI.h](Support/include/Support/LogFFI.h)
- [Support/include/Support/MArchTarget/Host.h](Support/include/Support/MArchTarget/Host.h)
- [Support/include/Support/MArchTarget/MArchTarget.h](Support/include/Support/MArchTarget/MArchTarget.h)
- [Support/include/Support/MArchTarget/MArchTargetMinimal.h](Support/include/Support/MArchTarget/MArchTargetMinimal.h)
- [Support/include/Support/MDialect/MAttrs.h](Support/include/Support/MDialect/MAttrs.h)
- [Support/include/Support/MDialect/MAttrs.td](Support/include/Support/MDialect/MAttrs.td)
- [Support/include/Support/MDialect/MDialectBytecode.td](Support/include/Support/MDialect/MDialectBytecode.td)
- [Support/include/Support/ML/DType.h](Support/include/Support/ML/DType.h)
- [Support/include/Support/ML/FloatTypes.def](Support/include/Support/ML/FloatTypes.def)
- [Support/include/Support/ML/FloatTypes.h](Support/include/Support/ML/FloatTypes.h)
- [Support/include/Support/ML/TensorSpec.h](Support/include/Support/ML/TensorSpec.h)
- [Support/include/Support/MicroBenchmark.h](Support/include/Support/MicroBenchmark.h)
- [Support/include/Support/Profiling/TimeProfiler.h](Support/include/Support/Profiling/TimeProfiler.h)
- [Support/include/Support/RequestContext.h](Support/include/Support/RequestContext.h)
- [Support/include/Support/RequestLog.h](Support/include/Support/RequestLog.h)
- [Support/include/Support/SpanGuard.h](Support/include/Support/SpanGuard.h)
- [Support/include/Support/Telemetry/Common.h](Support/include/Support/Telemetry/Common.h)
- [Support/include/Support/Telemetry/Exporters/FileLogExporter.h](Support/include/Support/Telemetry/Exporters/FileLogExporter.h)
- [Support/include/Support/Telemetry/Exporters/FileMetricExporter.h](Support/include/Support/Telemetry/Exporters/FileMetricExporter.h)
- [Support/include/Support/Telemetry/Instruments.h](Support/include/Support/Telemetry/Instruments.h)
- [Support/include/Support/Telemetry/Logs.h](Support/include/Support/Telemetry/Logs.h)
- [Support/include/Support/Telemetry/Telemetry.h](Support/include/Support/Telemetry/Telemetry.h)
- [Support/include/Support/URI.h](Support/include/Support/URI.h)
- [Support/lib/BuildInfo.cpp](Support/lib/BuildInfo.cpp)
- [Support/lib/Compiler/BytecodeReaderWriter.cpp](Support/lib/Compiler/BytecodeReaderWriter.cpp)
- [Support/lib/Compiler/MLIRDType.cpp](Support/lib/Compiler/MLIRDType.cpp)
- [Support/lib/Configuration.cpp](Support/lib/Configuration.cpp)
- [Support/lib/CrashReporting/CrashReporting.cpp](Support/lib/CrashReporting/CrashReporting.cpp)
- [Support/lib/ErrorOr.cpp](Support/lib/ErrorOr.cpp)
- [Support/lib/FileSystemExtras.cpp](Support/lib/FileSystemExtras.cpp)
- [Support/lib/Log.cpp](Support/lib/Log.cpp)
- [Support/lib/LogFFI.cpp](Support/lib/LogFFI.cpp)
- [Support/lib/MArchTarget/Host.cpp](Support/lib/MArchTarget/Host.cpp)
- [Support/lib/MArchTarget/MArchTarget.cpp](Support/lib/MArchTarget/MArchTarget.cpp)
- [Support/lib/MArchTarget/MArchTargetMinimal.cpp](Support/lib/MArchTarget/MArchTargetMinimal.cpp)
- [Support/lib/MDialect/MAttrs.cpp](Support/lib/MDialect/MAttrs.cpp)
- [Support/lib/ML/DType.cpp](Support/lib/ML/DType.cpp)
- [Support/lib/Telemetry/FileLogExporter.cpp](Support/lib/Telemetry/FileLogExporter.cpp)
- [Support/lib/Telemetry/FileMetricExporter.cpp](Support/lib/Telemetry/FileMetricExporter.cpp)
- [Support/lib/Telemetry/TelemetryContext.cpp](Support/lib/Telemetry/TelemetryContext.cpp)
- [Support/test/BUILD.bazel](Support/test/BUILD.bazel)
- [Support/test/build-info/build-info.mlir](Support/test/build-info/build-info.mlir)
- [Support/test/m-ir/m-attrs.mlir](Support/test/m-ir/m-attrs.mlir)
- [Support/tools/build-info/build-info.cpp](Support/tools/build-info/build-info.cpp)
- [Support/unittests/BUILD.bazel](Support/unittests/BUILD.bazel)
- [Support/unittests/ConfigurationTest.cpp](Support/unittests/ConfigurationTest.cpp)
- [Support/unittests/DTypeTest.cpp](Support/unittests/DTypeTest.cpp)
- [Support/unittests/Log/LogChannelTest.cpp](Support/unittests/Log/LogChannelTest.cpp)
- [Support/unittests/Log/LogConfigFileTest.cpp](Support/unittests/Log/LogConfigFileTest.cpp)
- [Support/unittests/Log/LogJSONOutputTest.cpp](Support/unittests/Log/LogJSONOutputTest.cpp)
- [Support/unittests/Log/LogKeyValueTest.cpp](Support/unittests/Log/LogKeyValueTest.cpp)
- [Support/unittests/Log/LogTest.cpp](Support/unittests/Log/LogTest.cpp)
- [Support/unittests/Log/RequestLogTest.cpp](Support/unittests/Log/RequestLogTest.cpp)
- [Support/unittests/Log/SpanGuardTest.cpp](Support/unittests/Log/SpanGuardTest.cpp)
- [Support/unittests/MArchTarget/MarchTest.cpp](Support/unittests/MArchTarget/MarchTest.cpp)
- [Support/unittests/Nanobind/BUILD.bazel](Support/unittests/Nanobind/BUILD.bazel)
- [Support/unittests/RequestContextTest.cpp](Support/unittests/RequestContextTest.cpp)
- [Support/unittests/TelemetryTest.cpp](Support/unittests/TelemetryTest.cpp)
- [max/kernels/test/profiling/BUILD.bazel](max/kernels/test/profiling/BUILD.bazel)
- [max/python/max/_core/request_context.pyi](max/python/max/_core/request_context.pyi)
- [max/tests/integration/graph/test_execution_spans.py](max/tests/integration/graph/test_execution_spans.py)

</details>



This page provides a technical orientation to the cross-cutting C++ foundation libraries used throughout the Modular repository. These libraries provide the essential primitives for concurrency, configuration, persistence, and process lifecycle management that power both the Mojo compiler and the MAX AI platform.

## Ownership and Dependency Rules

To maintain a healthy architecture, the following dependency rules are enforced:
*   **Support**: The most foundational library. It **must not** depend on any other top-level directories (like `mojo/`, `max/`, or `AsyncRT/`). It provides core utilities like `Config`, `Error`, `DType`, and `Telemetry` [Support/BUILD.bazel:29-101]().
*   **AsyncRT**: The asynchronous runtime. It depends on `Support` but provides the execution engine for all other high-level components [AsyncRT/BUILD.bazel:51-148]().
*   **Cache**: A content-addressable storage system. It depends on `Support` and `AsyncRT`.
*   **Init**: The entry point for library and process initialization. It orchestrates the setup of `Context`, `Telemetry`, and `AsyncRT` [Init/lib/Init.cpp:41-92]().

Sources: [Support/BUILD.bazel:29-101](), [AsyncRT/BUILD.bazel:51-148](), [Init/lib/Init.cpp:41-92]()

---

## Support: Core Utilities and Configuration

The `Support` library contains process-wide utilities and the standard type system used by the compiler and runtime.

### Configuration System (`M::Config`)
The `Config` class handles key-value pairs used to tune compiler and runtime behavior. It supports:
*   **Layered Overrides**: Values can be set via global overrides in `libMSupportGlobals.so` so that writes from one shared library (e.g. the `max._core` Python extension that wraps `DebugConfig`) are visible to reads from another (e.g. `libmax.so` which contains `GraphCompiler/FrameworkFrontend`) [Support/lib/Configuration.cpp:49-60](). A `std::mutex` protects these global writes [Support/lib/Configuration.cpp:55-57]().
*   **Atomic Reads**: Configuration files are read under a lock to prevent issues during concurrent process access [Support/lib/Configuration.cpp:127-138]().
*   **Parsing Logic**: Supports INI-style sections. It caches parsed key-value maps using `std::call_once` to avoid repeated disk I/O [Support/lib/Configuration.cpp:82-160]().

### Telemetry and Data Types
*   **TelemetryContext**: Provides a unified interface for metrics and logging based on OpenTelemetry [Support/lib/Telemetry/TelemetryContext.cpp:52-67](). It generates stable `machineID` and `sessionID` using MAC address hashing and random bytes.
*   **DType**: A standardized 1-byte representation for tensor element types (`Support/include/Support/ML/DType.h`). It uses bit-masking to encode categories: Bit 7 for Integers (`mIsInteger`), Bit 6 for Floats (`mIsFloat`), and Bit 5 for Complex types (`mIsComplex`) [Support/include/Support/ML/DType.h:56-73](). Sub-byte integer types (`si1`, `ui1`, `si2`, `si4`, `si8`, etc.) and floating point layouts (`f16`, `bf16`, `f32`, `f64`) are compactly represented and manipulated via helper methods like `getWidthInBits()` and `getSizeInBytesChecked()` [Support/include/Support/ML/DType.h:56-143](), [Support/lib/ML/DType.cpp:38-121]().

### Diagram: Configuration and Type System Mapping
Title: Config and DType Natural-to-Code Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        ConfigSys["ConfigurationSystem"]
        TensorType["TensorDataType"]
    end

    subgraph CodeEntitySpace
        ConfigClass["M::Config"]
        OpenMethod["Config::open"]
        DTypeClass["M::DType"]
        GetSizeMethod["DType::getSizeInBytesChecked"]
    end

    ConfigSys --> ConfigClass
    ConfigClass --> OpenMethod
    TensorType --> DTypeClass
    DTypeClass --> GetSizeMethod
```
Sources: [Support/lib/Configuration.cpp:49-160](), [Support/include/Support/ML/DType.h:56-143](), [Support/lib/ML/DType.cpp:38-121]()

### Profiling and Logging
Modular uses a lightweight profiling and logging infrastructure.
*   **Logging**: The system supports multiple levels and JSON output, controlled by environment variables like `MODULAR_LOG_LEVEL` and `MODULAR_LOG_JSON` [Support/unittests/BUILD.bazel:166-170]().
*   **Profiling**: Levels are controlled via `-DMODULAR_ASYNCRT_MAX_PROFILING_LEVEL`. Levels are chunks of 3 bits per category (AsyncRT, Mem, Mojo, Compiler, etc.).

Sources: [Support/lib/Configuration.cpp:49-160](), [Support/lib/Telemetry/TelemetryContext.cpp:52-177](), [Support/include/Support/Telemetry/Telemetry.h:88-164](), [Support/unittests/BUILD.bazel:166-170](), [Support/include/Support/ML/DType.h:56-73](), [Support/lib/ML/DType.cpp:38-121]()

---

## AsyncRT: The Asynchronous Runtime

`AsyncRT` is a high-performance concurrency library built on `AsyncValue` (futures) and a work-stealing thread pool.

### Core Primitives
| Entity | Description | File Pointer |
| :--- | :--- | :--- |
| `AsyncValue<T>` | A thread-safe future that can be in a "not ready", "ready", or "error" state. | [AsyncRT/unittests/AsyncValueTest.cpp:27-41]() |
| `AsyncValueRef<T>` | A reference-counted handle to an `AsyncValue`. | [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:18-20]() |
| `CPUDevice` | Represents a group of worker threads and their associated `WorkQueue`. | [AsyncRT/unittests/CPUDeviceTest.cpp:55-67]() |
| `Chain` | A specialized `AsyncValue<void>` used to sequence side-effecting operations. | [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:21]() |

### WorkQueue and Parallelism
The runtime scales beyond 64 cores by mapping multiple workers to bits in a `uint64_t` bit-vector for thread suspension. This `SuspendedThreadsBitvec` uses a multicast scheme where each bit represents a `workerGroup` [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:116-157](). Worker threads have a default stack size of 8 MiB to prevent overflows during deep compiler nesting [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:85-99]().

### Runtime Globals
The `RuntimeGlobals` library provides process-wide state for the asynchronous runtime, including integration with `tcmalloc` for NUMA-aware memory allocation [AsyncRT/BUILD.bazel:105-133]().

Sources: [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:85-157](), [AsyncRT/BUILD.bazel:51-133](), [AsyncRT/unittests/AsyncValueTest.cpp:27-41](), [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:18-21](), [AsyncRT/unittests/CPUDeviceTest.cpp:55-67]()

---

## Cache: Content-Addressable Storage

The `Cache` library provides a `BlobCache` for persisting compiled artifacts (like MLIR modules or object files) across sessions.

### Implementation and Data Flow
The `BlobCache` uses a backend structure to manage content storage. It supports hierarchical caching where a primary backend can delegate to a secondary one (e.g., a local disk cache delegating to a remote network cache) (`Cache/lib/BlobCache.cpp`).

### Diagram: Cache Logic to Code Mapping
Title: Cache Logic to Code Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        Key["UniqueKeyHash"]
        Value["BlobObjectOrIR"]
        Persistence["PersistencePolicy"]
    end

    subgraph CodeEntitySpace
        BCB["BlobCacheBackend"]
        Insert["insertImpl"]
        Sync["insertSyncImpl"]
        Disk["checkOrCreateWriteableDirectory"]
    end

    Key --> BCB
    Value --> Insert
    Insert --> Sync
    Sync --> Disk
    Persistence --> BCB
```
Sources: [Cache/BUILD.bazel:1-30]()

---

## Init: Process and Context Initialization

`Init` is responsible for setting up the global `M::Context`, which acts as a service locator for `Config`, `Telemetry`, and `AsyncRT`.

### Initialization Sequence
1.  **Open Config**: Reads configuration and environment variables via `Config::open()` [Init/lib/Init.cpp:48-51]().
2.  **Telemetry Setup**: Initializes machine/session IDs via `Telemetry::createLocalIDs()` and starts the `TelemetryContext` [Init/lib/Init.cpp:62-69]().
3.  **Crash Reporting**: Depending on production flags and config, registers either a `DevelopmentSignalHandler` or initializes Crashpad via `initCrashpadForProgram` [Init/lib/Init.cpp:55-65]().
4.  **AsyncRT Setup**: Creates the `CPUDevice` (thread pool) via `AsyncRT::getOrCreateCPUDevice` and attaches it to the context [Init/lib/Init.cpp:71-81]().

### Diagram: System Lifecycle Initialization Flow
Title: System Lifecycle Initialization Flow
```mermaid
sequenceDiagram
    participant App as "ApplicationEntry"
    participant Init as "Init::createContext"
    participant Cfg as "M::Config"
    participant Tele as "TelemetryContext"
    participant ART as "AsyncRT::CPUDevice"

    App->>Init: "Call with programName"
    Init->>Cfg: "open()"
    Cfg-->>Init: "Return settings"
    Init->>Tele: "Construct(settings)"
    Init->>ART: "getOrCreateCPUDevice(opts)"
    ART-->>Init: "Return CPUDeviceRef"
    Init->>App: "Return ContextRef (Global Context)"
```
Sources: [Init/lib/Init.cpp:48-81]()

### Global Context Management
The library maintains a singleton-like `M::Context` accessed via `Init::getContext()`. It uses `getGlobalContextMutex()` to ensure thread-safe initialization and prevents re-initialization with conflicting `Init::Options` [Init/lib/Init.cpp:96-150]().

Sources: [Init/lib/Init.cpp:48-150]()

---

# Page: Mojo Language Core

# Mojo Language Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mojo/docs/site/nightly-changelog.md](Mojo/docs/site/nightly-changelog.md)
- [Mojo/stdlib/std/_gpu/primitives/id.mojo](Mojo/stdlib/std/_gpu/primitives/id.mojo)
- [Mojo/stdlib/std/_plugin/__init__.mojo](Mojo/stdlib/std/_plugin/__init__.mojo)
- [Mojo/stdlib/std/_plugin/_trait.mojo](Mojo/stdlib/std/_plugin/_trait.mojo)
- [Mojo/stdlib/std/_plugin/cuda/cuda_cast.mojo](Mojo/stdlib/std/_plugin/cuda/cuda_cast.mojo)
- [Mojo/stdlib/std/_plugin/cuda/cuda_gpu_id.mojo](Mojo/stdlib/std/_plugin/cuda/cuda_gpu_id.mojo)
- [Mojo/stdlib/std/_plugin/cuda/cuda_math.mojo](Mojo/stdlib/std/_plugin/cuda/cuda_math.mojo)
- [Mojo/stdlib/std/_plugin/cuda/cuda_plugin.mojo](Mojo/stdlib/std/_plugin/cuda/cuda_plugin.mojo)
- [Mojo/stdlib/std/_plugin/hip/hip_cast.mojo](Mojo/stdlib/std/_plugin/hip/hip_cast.mojo)
- [Mojo/stdlib/std/_plugin/hip/hip_gpu_id.mojo](Mojo/stdlib/std/_plugin/hip/hip_gpu_id.mojo)
- [Mojo/stdlib/std/_plugin/hip/hip_hostcall.mojo](Mojo/stdlib/std/_plugin/hip/hip_hostcall.mojo)
- [Mojo/stdlib/std/_plugin/hip/hip_math.mojo](Mojo/stdlib/std/_plugin/hip/hip_math.mojo)
- [Mojo/stdlib/std/_plugin/hip/hip_plugin.mojo](Mojo/stdlib/std/_plugin/hip/hip_plugin.mojo)
- [Mojo/stdlib/std/_plugin/metal/metal_plugin.mojo](Mojo/stdlib/std/_plugin/metal/metal_plugin.mojo)
- [Mojo/stdlib/std/builtin/int_literal.mojo](Mojo/stdlib/std/builtin/int_literal.mojo)
- [Mojo/stdlib/std/builtin/simd_length.mojo](Mojo/stdlib/std/builtin/simd_length.mojo)
- [Mojo/stdlib/std/math/math.mojo](Mojo/stdlib/std/math/math.mojo)
- [Mojo/stdlib/std/simd.mojo](Mojo/stdlib/std/simd.mojo)
- [Mojo/stdlib/test/_plugin/test_gpu_target_plugin.mojo](Mojo/stdlib/test/_plugin/test_gpu_target_plugin.mojo)
- [Mojo/stdlib/test/builtin/BUILD.bazel](Mojo/stdlib/test/builtin/BUILD.bazel)
- [Mojo/stdlib/test/builtin/test_int.mojo](Mojo/stdlib/test/builtin/test_int.mojo)
- [Mojo/stdlib/test/builtin/test_int_literal.mojo](Mojo/stdlib/test/builtin/test_int_literal.mojo)
- [Mojo/stdlib/test/builtin/test_pow_float_exponent_compile_fail.mojo](Mojo/stdlib/test/builtin/test_pow_float_exponent_compile_fail.mojo)
- [Mojo/stdlib/test/builtin/test_pow_large_negative_exponent_abort.mojo](Mojo/stdlib/test/builtin/test_pow_large_negative_exponent_abort.mojo)
- [Mojo/stdlib/test/builtin/test_pow_negative_exponent_abort.mojo](Mojo/stdlib/test/builtin/test_pow_negative_exponent_abort.mojo)
- [Mojo/stdlib/test/builtin/test_simd.mojo](Mojo/stdlib/test/builtin/test_simd.mojo)
- [Mojo/stdlib/test/builtin/test_simd_length.mojo](Mojo/stdlib/test/builtin/test_simd_length.mojo)
- [Mojo/stdlib/test/builtin/test_simd_list_literal_compile_fail.mojo](Mojo/stdlib/test/builtin/test_simd_list_literal_compile_fail.mojo)
- [Mojo/stdlib/test/math/test_math.mojo](Mojo/stdlib/test/math/test_math.mojo)
- [max/kernels/test/gpu/basics/test_comptime_math_cross_compile.mojo](max/kernels/test/gpu/basics/test_comptime_math_cross_compile.mojo)
- [max/kernels/test/gpu/basics/test_launch_dims.mojo](max/kernels/test/gpu/basics/test_launch_dims.mojo)
- [max/kernels/test/gpu/basics/test_metal_math.mojo](max/kernels/test/gpu/basics/test_metal_math.mojo)
- [max/kernels/test/gpu/basics/test_metal_memory.mojo](max/kernels/test/gpu/basics/test_metal_memory.mojo)

</details>



## Purpose and Scope

This document provides a high-level overview of Mojo's standard library foundations, type system, memory management primitives, language features, and compiler architecture. These components form the core infrastructure underlying high-performance execution and AI workloads in the Modular repository.

Mojo combines Python-compatible syntax with systems-level performance, zero-cost abstractions, and native SIMD vectorization [Mojo/stdlib/std/simd.mojo:13-31](). For deep technical details on specific subsystems, consult the corresponding child pages:
- [Collections and Data Structures](#2.1) — Detailed documentation of `Dict`, `List`, `Set`, `InlineArray`, `Span`, and the String system (SSO, COW, UTF-8 validation).
- [Algorithm Primitives](#2.2) — Reductions, elementwise transformations, parallelization, vectorization, stencil, tiling, and rowwise reduction building blocks.
- [Math Library](#2.3) — SIMD-accelerated mathematical functions, trigonometric operations, exponentials, logs, erf, polynomial approximations, and ULP distance handling [Mojo/stdlib/std/math/math.mojo:13-20]().
- [Runtime and Concurrency](#2.4) — Asynchronous task management (`asyncrt`), work queues, synchronization primitives, and telemetry.
- [GPU Programming in Mojo](#2.5) — `DeviceContext`, device graphs, MMA, warp/block/grid primitives (`block_idx`, `thread_idx`, `lane_id`), memory management, and target plugin traits [Mojo/stdlib/std/_plugin/_trait.mojo:95-122](), [Mojo/stdlib/std/_gpu/primitives/id.mojo:14-22]().
- [Python Interoperability](#2.6) — CPython bindings, `PythonObject`, extension module authoring, and cross-language interop.
- [Mojo Compiler (KGEN) Internals](#2.7) — Overview of parsing, semantic analysis, the MLIR dialect stack, elaboration, lowering, and diagnostic tooling.

Title: "Core Language Systems Mapping"
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_Math["Math Library Module"]
        NL_SIMD["SIMD Vector Container"]
        NL_Plugin["GPU Compilation Plugin"]
    end
    subgraph "Code_Entity_Space"
        NL_Math --- CE_MathModule["std.math"]
        NL_SIMD --- CE_SIMD["SIMD"]
        NL_Plugin --- CE_Plugin["StdPlugin"]
    end
    CE_MathModule --> CE_SIMD
```
Sources: [Mojo/stdlib/std/math/math.mojo:13-20](), [Mojo/stdlib/std/simd.mojo:13-31](), [Mojo/stdlib/std/_plugin/_trait.mojo:95-122](), [Mojo/stdlib/std/_gpu/primitives/id.mojo:14-22]()

---

## 2.1 Collections and Data Structures

Mojo's standard library provides high-performance collections designed for memory safety and zero-cost abstractions. Key structures include `List`, `Dict`, `Set`, `InlineArray`, and `Span`, alongside an optimized String implementation utilizing Short String Optimization (SSO), Copy-on-Write (COW), and UTF-8 validation [Mojo/docs/site/nightly-changelog.md:145-171]().

For detailed implementation and usage rules, see [Collections and Data Structures](#2.1).

Sources: [Mojo/docs/site/nightly-changelog.md:145-171]()

---

## 2.2 Algorithm Primitives

Algorithm primitives supply reusable, vectorized building blocks such as parallel reductions, elementwise operations, vectorization wrappers (`vectorize`), stencils, tiling strategies, and rowwise reduction generators [Mojo/stdlib/std/math/math.mojo:33-33](), [Mojo/stdlib/std/_plugin/_trait.mojo:44-70]().

For detailed implementation and usage rules, see [Algorithm Primitives](#2.2).

Sources: [Mojo/stdlib/std/math/math.mojo:33-33](), [Mojo/stdlib/std/_plugin/_trait.mojo:44-70]()

---

## 2.3 Math Library

The math library (`std.math`) delivers accelerated mathematical operations over scalars and `SIMD` vectors, including trigonometric functions, exponentials, logarithms, `erf`, polynomial evaluations, and precision management with ULP distance checks [Mojo/stdlib/std/math/math.mojo:13-55](), [Mojo/stdlib/std/simd.mojo:106-177]().

For detailed implementation and usage rules, see [Math Library](#2.3).

Sources: [Mojo/stdlib/std/math/math.mojo:13-55](), [Mojo/stdlib/std/simd.mojo:106-177]()

---

## 2.4 Runtime and Concurrency

The runtime and concurrency subsystem coordinates task execution via asynchronous runtimes (`asyncrt`), work stealing queues, synchronization primitives, and kernel tracing/logging infrastructures [Mojo/stdlib/std/_plugin/cuda/cuda_plugin.mojo:150-160]().

For detailed implementation and usage rules, see [Runtime and Concurrency](#2.4).

Sources: [Mojo/stdlib/std/_plugin/cuda/cuda_plugin.mojo:150-160]()

---

## 2.5 GPU Programming in Mojo

Mojo supports heterogeneous execution across NVIDIA CUDA, AMD HIP, and Apple Metal backends through target plugin traits (`StdPlugin`, `PluginHooks`) and low-level thread/block indexing primitives (`block_idx`, `thread_idx`, `lane_id`) [Mojo/stdlib/std/_plugin/_trait.mojo:91-122](), [Mojo/stdlib/std/_gpu/primitives/id.mojo:77-171](), [Mojo/stdlib/std/_plugin/cuda/cuda_plugin.mojo:140-198]()。

Title: "GPU Device Plugin Mapping"
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_Cuda["NVIDIA CUDA Plugin"]
        NL_Metal["Apple Metal Plugin"]
        NL_ThreadIdx["Thread Block Index"]
    end
    subgraph "Code_Entity_Space"
        NL_Cuda --- CE_CudaPlugin["CUDAPlugin"]
        NL_Metal --- CE_MetalPlugin["MetalPlugin"]
        NL_ThreadIdx --- CE_ThreadIdx["_ThreadIdx"]
    end
    CE_CudaPlugin --> CE_ThreadIdx
    CE_MetalPlugin --> CE_ThreadIdx
```

For detailed implementation and usage rules, see [GPU Programming in Mojo](#2.5).

Sources: [Mojo/stdlib/std/_plugin/_trait.mojo:91-122](), [Mojo/stdlib/std/_gpu/primitives/id.mojo:77-171](), [Mojo/stdlib/std/_plugin/cuda/cuda_plugin.mojo:140-198](), [Mojo/stdlib/std/_plugin/metal/metal_plugin.mojo:185-193]()

---

## 2.6 Python Interoperability

Python interop in Mojo bridges CPython runtime environments directly into Mojo code using `PythonObject` bindings, allowing seamless data exchange, extension module authoring, and library reuse [Mojo/stdlib/std/simd.mojo:77-83]().

For detailed implementation and usage rules, see [Python Interoperability](#2.6).

Sources: [Mojo/stdlib/std/simd.mojo:77-83]()

---

## 2.7 Mojo Compiler (KGEN) Internals

The Mojo compiler manages parsing, semantic validation, MLIR-based intermediate representations, compile-time elaboration, and hardware lowering [Mojo/docs/site/nightly-changelog.md:36-60](), [Mojo/stdlib/test/_plugin/test_gpu_target_plugin.mojo:42-78]().

For overarching compiler documentation, see [Mojo Compiler (KGEN) Internals](#2.7). Below are its key sub-components:

### 2.7.1 Parser & Semantic Analysis (Decl Resolution, Overloads, Types)
Handles AST construction, pattern matching, declaration resolution, function overloads, parameter inference, closure handling, and diagnostic reporting [Mojo/docs/site/nightly-changelog.md:36-60]().

Sources: [Mojo/docs/site/nightly-changelog.md:36-60]()

### 2.7.2 IR Dialects & Middle-End Passes (LIT, KGEN, POP, CO, HLCF)
Defines dialect operations, types, and attributes across layers like `KGEN`, folding/canonicalization routines, closure outlining, and lifetime verification passes [Mojo/stdlib/std/_plugin/_trait.mojo:95-122]().

Sources: [Mojo/stdlib/std/_plugin/_trait.mojo:95-122]()

### 2.7.3 Elaboration, Lowering & Tooling (AOT/JIT, LLVM, LSP, Debugger)
Manages parametric elaboration, target lowering (LLVM, NVPTX, AMDGPU, AIR), object emission, diagnostic CLIs, language server protocol (LSP) integrations, and LLDB debug info generation [Mojo/stdlib/test/_plugin/test_gpu_target_plugin.mojo:42-78]().

Sources: [Mojo/stdlib/test/_plugin/test_gpu_target_plugin.mojo:42-78]()

---

# Page: Collections and Data Structures

# Collections and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mojo/docs/site/reference/types.mdx](Mojo/docs/site/reference/types.mdx)
- [Mojo/stdlib/benchmarks/collections/bench_string.mojo](Mojo/stdlib/benchmarks/collections/bench_string.mojo)
- [Mojo/stdlib/std/builtin/_stubs.mojo](Mojo/stdlib/std/builtin/_stubs.mojo)
- [Mojo/stdlib/std/builtin/string_literal.mojo](Mojo/stdlib/std/builtin/string_literal.mojo)
- [Mojo/stdlib/std/collections/check_bounds.mojo](Mojo/stdlib/std/collections/check_bounds.mojo)
- [Mojo/stdlib/std/collections/deque.mojo](Mojo/stdlib/std/collections/deque.mojo)
- [Mojo/stdlib/std/collections/linked_list.mojo](Mojo/stdlib/std/collections/linked_list.mojo)
- [Mojo/stdlib/std/collections/list.mojo](Mojo/stdlib/std/collections/list.mojo)
- [Mojo/stdlib/std/collections/span.mojo](Mojo/stdlib/std/collections/span.mojo)
- [Mojo/stdlib/std/collections/string/_utf8.mojo](Mojo/stdlib/std/collections/string/_utf8.mojo)
- [Mojo/stdlib/std/collections/string/codepoint.mojo](Mojo/stdlib/std/collections/string/codepoint.mojo)
- [Mojo/stdlib/std/collections/string/string.mojo](Mojo/stdlib/std/collections/string/string.mojo)
- [Mojo/stdlib/std/collections/string/string_span.mojo](Mojo/stdlib/std/collections/string/string_span.mojo)
- [Mojo/stdlib/std/format/_utils.mojo](Mojo/stdlib/std/format/_utils.mojo)
- [Mojo/stdlib/std/iter/__init__.mojo](Mojo/stdlib/std/iter/__init__.mojo)
- [Mojo/stdlib/std/memory/alloc.mojo](Mojo/stdlib/std/memory/alloc.mojo)
- [Mojo/stdlib/std/python/numpy.mojo](Mojo/stdlib/std/python/numpy.mojo)
- [Mojo/stdlib/std/testing/prop/runner.mojo](Mojo/stdlib/std/testing/prop/runner.mojo)
- [Mojo/stdlib/std/utils/_nicheable.mojo](Mojo/stdlib/std/utils/_nicheable.mojo)
- [Mojo/stdlib/test/builtin/test_bool.mojo](Mojo/stdlib/test/builtin/test_bool.mojo)
- [Mojo/stdlib/test/builtin/test_range.mojo](Mojo/stdlib/test/builtin/test_range.mojo)
- [Mojo/stdlib/test/collections/string/compile_fail/ord_empty_literal.mojo](Mojo/stdlib/test/collections/string/compile_fail/ord_empty_literal.mojo)
- [Mojo/stdlib/test/collections/string/compile_fail/ord_multi_codepoint_literal.mojo](Mojo/stdlib/test/collections/string/compile_fail/ord_multi_codepoint_literal.mojo)
- [Mojo/stdlib/test/collections/string/test_string.mojo](Mojo/stdlib/test/collections/string/test_string.mojo)
- [Mojo/stdlib/test/collections/string/test_string_span.mojo](Mojo/stdlib/test/collections/string/test_string_span.mojo)
- [Mojo/stdlib/test/collections/test_binary_heap.mojo](Mojo/stdlib/test/collections/test_binary_heap.mojo)
- [Mojo/stdlib/test/collections/test_check_bounds_assert_error.mojo](Mojo/stdlib/test/collections/test_check_bounds_assert_error.mojo)
- [Mojo/stdlib/test/collections/test_check_bounds_direct_call.mojo](Mojo/stdlib/test/collections/test_check_bounds_direct_call.mojo)
- [Mojo/stdlib/test/collections/test_codepoint.mojo](Mojo/stdlib/test/collections/test_codepoint.mojo)
- [Mojo/stdlib/test/collections/test_deque.mojo](Mojo/stdlib/test/collections/test_deque.mojo)
- [Mojo/stdlib/test/collections/test_list.mojo](Mojo/stdlib/test/collections/test_list.mojo)
- [Mojo/stdlib/test/collections/test_span.mojo](Mojo/stdlib/test/collections/test_span.mojo)
- [Mojo/stdlib/test/iter/test_filter.mojo](Mojo/stdlib/test/iter/test_filter.mojo)
- [Mojo/stdlib/test/iter/test_map.mojo](Mojo/stdlib/test/iter/test_map.mojo)
- [Mojo/stdlib/test/memory/test_alloc.mojo](Mojo/stdlib/test/memory/test_alloc.mojo)
- [Mojo/stdlib/test/memory/test_fail/alloc_zst_fail_tests.mojo](Mojo/stdlib/test/memory/test_fail/alloc_zst_fail_tests.mojo)
- [Mojo/stdlib/test/testing/prop/test_runner.mojo](Mojo/stdlib/test/testing/prop/test_runner.mojo)
- [Mojo/stdlib/test/utils/test_nicheable.mojo](Mojo/stdlib/test/utils/test_nicheable.mojo)

</details>



## Purpose and Scope

This page documents Mojo's standard library collection types and data structures, including `Dict`, `List`, `Set`, `InlineArray`, `Span`, and the string system (`String`, `StringSpan`, `StaticString`). It covers memory management strategies (Small String Optimization, Copy-on-Write, interior origins), ownership models, iterator patterns, and the implementation of associative lookups.

For algorithmic operations on collections (reductions, sorting, searching), see page 2.2. For runtime concurrency primitives (locks, atomics), see page 2.4.

Sources: [Mojo/docs/site/reference/types.mdx:1-122]()

## Core Collection Types

Mojo provides several fundamental collection types optimized for different use cases, leveraging the language's ownership model and SIMD capabilities.

**Collection Type Overview:**

```mermaid
graph TD
    Collections["MojoCollections"]

    Sequential["SequentialCollections"]
    Associative["AssociativeCollections"]
    Views["NonOwningViews"]

    Collections --> Sequential
    Collections --> Associative
    Collections --> Views

    List["List[T]<br/>Dynamic array"]
    InlineArray["Array[T, size]<br/>Fixed-size array"]
    Dict["Dict[K, V]<br/>Hash table"]
    Set["Set[T]<br/>Hash set"]
    Span["Span[T, origin]<br/>Borrowed view"]

    Sequential --> List
    Sequential --> InlineArray

    Associative --> Dict
    Associative --> Set

    Views --> Span
```
Sources: [Mojo/docs/site/reference/types.mdx:98-121]()

### List

`List[T]` is a dynamically-allocated and resizable list providing O(1) amortized append and O(1) indexed access [Mojo/stdlib/std/collections/list.mojo:171-175](). It is the primary container for sequential data in the Mojo standard library.

**Key characteristics:**
- **Type Safety**: All elements must be of the same type `T`, determined at compile time [Mojo/stdlib/std/collections/list.mojo:173-175](). For heterogeneous collections, `Variant` can be used [Mojo/stdlib/std/collections/list.mojo:206-209]().
- **Value Semantics**: By default, assignment creates a deep copy of all elements [Mojo/stdlib/std/collections/list.mojo:211-213]().
- **Storage:** Contiguous heap memory managed via `std.memory.alloc` [Mojo/stdlib/std/collections/list.mojo:30-36]().
- **Growth:** Dynamically resizes; capacity can be pre-allocated to avoid frequent reallocations [Mojo/stdlib/std/collections/list.mojo:183-185]().
- **Memory Safety:** Mojo uses interior origins to protect against memory unsafety. `List` returns element references bound to an interior origin. If the list is mutated (e.g., via `append()` or `pop()`), the lifetime checker invalidates existing references to prevent dangling pointers.
- **Iterators**: `_ListIter` provides non-owning iteration, while `_ListIterOwned` provides owning iteration, consuming elements [Mojo/stdlib/std/collections/list.mojo:52-151]().

Sources: [Mojo/stdlib/std/collections/list.mojo:1-1727](), [Mojo/docs/site/reference/types.mdx:98-115]()

### Dict and Set

`Dict[K, V]` is a hash table using a Swiss Table implementation with SIMD group probing. It provides O(1) average-case insertion, lookup, and deletion.
- **Key requirements:** Keys must implement `Hashable` and `Equatable` traits.
- **Set:** `Set[T]` is an unordered collection of unique values built on top of the underlying hashing infrastructure of `Dict`.

Sources: [Mojo/docs/site/reference/types.mdx:107-110]()

### InlineArray

`Array[T, length]` provides a fixed-size array where the storage is allocated inline (typically on the stack). This is used when the number of elements is known at compile time and heap allocation overhead must be avoided.

**Key characteristics:**
- **Fixed Size**: The `length` is a compile-time parameter.
- **Memory Layout**: Provides efficient contiguous memory layout and bounds checking.

Sources: [Mojo/docs/site/reference/types.mdx:111]()

### Span

`Span[T, origin]` is a non-owning view of contiguous data [Mojo/stdlib/std/collections/span.mojo:185-186](). It provides safe, bounds-checked access to a sequence of elements without taking ownership of the underlying memory. `Span` is parameterized by mutability (`mut`) and `origin` to track the lifetime of the viewed memory [Mojo/stdlib/std/collections/span.mojo:188-192]().

**Key characteristics:**
- **Non-owning:** Does not manage the lifetime of the data it points to [Mojo/stdlib/std/collections/span.mojo:185-186]().
- **Mutable/Immutable:** `MutSpan` and `ImmSpan` aliases provide mutable and read-only views [Mojo/stdlib/std/collections/span.mojo:51-77]().
- **Iterators**: `_SpanIter` provides iteration capabilities over span elements [Mojo/stdlib/std/collections/span.mojo:81-162]().

Sources: [Mojo/stdlib/std/collections/span.mojo:1-1472]()

## String System

Mojo provides a tiered string system with different ownership and lifetime semantics to handle UTF-8 encoded text efficiently.

```mermaid
graph TD
    StringTypes["StringTypes"]

    Owning["OwningTypes"]
    NonOwning["NonOwningViews"]
    CompileTime["CompileTimeConstants"]

    String["String<br/>Mutable, heap-allocated<br/>SSO, COW, UTF-8"]

    StringSpan["StringSpan<br/>Immutable, non-owning view<br/>Zero-copy, UTF-8 aware"]

    StaticString["StaticString<br/>Immutable constant view<br/>Statically allocated"]

    StringLiteral["StringLiteral<br/>Compile-time value"]

    StringTypes --> Owning
    StringTypes --> NonOwning
    StringTypes --> CompileTime

    Owning --> String
    NonOwning --> StringSpan
    NonOwning --> StaticString
    CompileTime --> StringLiteral
```
Sources: [Mojo/docs/site/reference/types.mdx:60-77](), [Mojo/stdlib/std/collections/string/string.mojo:62-76](), [Mojo/stdlib/std/collections/string/string_span.mojo:82-124]()

### String

`String` is Mojo's primary text representation, designed for efficient handling of UTF-8 encoded text [Mojo/stdlib/std/collections/string/string.mojo:77-82]().
- **UTF-8 Encoding**: Stores UTF-8 encoded text, meaning byte length may differ from codepoint count [Mojo/stdlib/std/collections/string/string.mojo:134-142]().
- **Mutability**: `String` instances are always mutable, allowing in-place modifications [Mojo/stdlib/std/collections/string/string.mojo:144-150]().
- **Value Semantics with COW**: Assignment creates a copy, but this is optimized with copy-on-write (COW) to defer actual copying until one of the strings is modified [Mojo/stdlib/std/collections/string/string.mojo:159-169]().
- **Small String Optimization (SSO)**: For short strings, `String` avoids heap allocations by storing data directly within the object structure.
- **Iterators**: Provides iterators for bytes, codepoints, and grapheme clusters [Mojo/stdlib/std/collections/string/string.mojo:17-26]().

Sources: [Mojo/stdlib/std/collections/string/string.mojo:1-2933](), [Mojo/docs/site/reference/types.mdx:69-71]()

### StringSpan and StaticString

`StringSpan` is an immutable, non-owning view into encoded string data [Mojo/stdlib/std/collections/string/string_span.mojo:110-124](). It is lightweight and designed for zero-copy string operations, maintaining memory safety and UTF-8 awareness [Mojo/stdlib/std/collections/string/string_span.mojo:125-145]().
- **StaticString**: An alias for `StringSpan[ImmStaticOrigin]`, representing an immutable, statically allocated string span guaranteed never to be deallocated [Mojo/stdlib/std/collections/string/string_span.mojo:82-94]().
- **ABI Compatibility**: Compatible with `llvm::StringRef` for C++ interoperability [Mojo/stdlib/std/collections/string/string_span.mojo:142]().

Sources: [Mojo/stdlib/std/collections/string/string_span.mojo:1-3006]()

## Memory Management and Implementation Patterns

Mojo's collections are built on top of low-level memory primitives while providing high-level safety through the compiler's lifetime checker.

### System Mapping: Logic to Code Entities

The following diagram bridges high-level collection and string operations to specific code entities in the standard library.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        StringCreation["StringCreation"]
        StringManipulation["StringConcatenation"]
        StringView["StringViewCreation"]
        MemoryAlloc["MemoryAllocation"]
        MemoryDealloc["MemoryDeallocation"]
    end

    subgraph "CodeEntitySpace"
        StringInit["String.__init__<br/>Mojo/stdlib/std/collections/string/string.mojo"]
        StringAdd["String.__add__<br/>Mojo/stdlib/std/collections/string/string.mojo"]
        StringSpanInit["StringSpan.__init__<br/>Mojo/stdlib/std/collections/string/string_span.mojo"]
        AllocFn["alloc<br/>Mojo/stdlib/std/memory/alloc.mojo"]
        DeallocFn["dealloc<br/>Mojo/stdlib/std/memory/alloc.mojo"]
        LayoutStruct["Layout<br/>Mojo/stdlib/std/memory/alloc.mojo"]
    end

    StringCreation --> StringInit
    StringManipulation --> StringAdd
    StringView --> StringSpanInit
    MemoryAlloc --> AllocFn
    MemoryAlloc --> LayoutStruct
    MemoryDealloc --> DeallocFn
```
Sources: [Mojo/stdlib/std/collections/string/string.mojo:1-2933](), [Mojo/stdlib/std/collections/string/string_span.mojo:1-3006](), [Mojo/stdlib/std/memory/alloc.mojo:1-1097]()

### Iterator Patterns

Mojo defines iteration through core traits (`Iterable`, `IterableOwned`, `Iterator`) located in `std.iter` [Mojo/stdlib/std/iter/__init__.mojo:13-30]().
- **Iterable**: Types that produce an iterator by borrowing (`ref self`) [Mojo/stdlib/std/iter/__init__.mojo:23-25]().
- **IterableOwned**: Types that produce an iterator by taking ownership (`var self`), consuming the collection [Mojo/stdlib/std/iter/__init__.mojo:26-28]().
- **Iterator**: Types yielding sequential elements via `__next__`, supporting bounds hints for pre-allocation [Mojo/stdlib/std/iter/__init__.mojo:29-178]().

Sources: [Mojo/stdlib/std/iter/__init__.mojo:1-1129]()

### Memory Allocation and Alignment

Memory management relies on explicit owning handles rather than raw unsafe pointers:
- **`Layout`**: Expresses size and alignment of an allocation, holding element counts at runtime [Mojo/stdlib/std/memory/alloc.mojo:13-20]().
- **`Allocation` / `ThinAllocation`**: Owning allocation handles that enforce release paths at compile time, eliminating leaks, double-frees, and use-after-frees [Mojo/stdlib/std/memory/alloc.mojo:22-44]().

Sources: [Mojo/stdlib/std/memory/alloc.mojo:1-1097]()

---

# Page: Algorithm Primitives

# Algorithm Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GraphCompiler/lib/MAPDialect/Transforms/ReductionFuser.cpp](GraphCompiler/lib/MAPDialect/Transforms/ReductionFuser.cpp)
- [GraphCompiler/lib/MODialect/Transforms/TmpDecomposeComposites.cpp](GraphCompiler/lib/MODialect/Transforms/TmpDecomposeComposites.cpp)
- [GraphCompiler/test/mo-opt/MAPDialect/Transforms/ReductionFusion/rowwise-consumers.mlir](GraphCompiler/test/mo-opt/MAPDialect/Transforms/ReductionFusion/rowwise-consumers.mlir)
- [GraphCompiler/test/mo-opt/MAPDialect/Transforms/ReductionFusion/softmax-fusion.mlir](GraphCompiler/test/mo-opt/MAPDialect/Transforms/ReductionFusion/softmax-fusion.mlir)
- [GraphCompiler/test/mo-opt/MODialect/Transforms/tmp-decompose-composites.mlir](GraphCompiler/test/mo-opt/MODialect/Transforms/tmp-decompose-composites.mlir)
- [GraphCompiler/test/mo-opt/MODialect/softmax-errors.mlir](GraphCompiler/test/mo-opt/MODialect/softmax-errors.mlir)
- [GraphCompiler/test/mo-opt/MODialect/softmax.mlir](GraphCompiler/test/mo-opt/MODialect/softmax.mlir)
- [max/kernels/benchmarks/gpu/nn/bench_argmax.mojo](max/kernels/benchmarks/gpu/nn/bench_argmax.mojo)
- [max/kernels/benchmarks/nn/bench_attention_cpu.mojo](max/kernels/benchmarks/nn/bench_attention_cpu.mojo)
- [max/kernels/src/algorithm/__init__.mojo](max/kernels/src/algorithm/__init__.mojo)
- [max/kernels/src/algorithm/cpu/rowwise.mojo](max/kernels/src/algorithm/cpu/rowwise.mojo)
- [max/kernels/src/algorithm/gpu/rowwise.mojo](max/kernels/src/algorithm/gpu/rowwise.mojo)
- [max/kernels/src/algorithm/reduce_op.mojo](max/kernels/src/algorithm/reduce_op.mojo)
- [max/kernels/src/algorithm/rowwise.mojo](max/kernels/src/algorithm/rowwise.mojo)
- [max/kernels/src/algorithm/rowwise_types.mojo](max/kernels/src/algorithm/rowwise_types.mojo)
- [max/kernels/src/graph_compiler/builtin_kernels/monoids.mojo](max/kernels/src/graph_compiler/builtin_kernels/monoids.mojo)
- [max/kernels/src/graph_compiler/builtin_kernels/rowwise_reductions.mojo](max/kernels/src/graph_compiler/builtin_kernels/rowwise_reductions.mojo)
- [max/kernels/src/nn/reshape.mojo](max/kernels/src/nn/reshape.mojo)
- [max/kernels/test/algorithm/BUILD.bazel](max/kernels/test/algorithm/BUILD.bazel)
- [max/kernels/test/algorithm/test_arg_reduce_nan.mojo](max/kernels/test/algorithm/test_arg_reduce_nan.mojo)
- [max/kernels/test/algorithm/test_reduce_empty_axis.mojo](max/kernels/test/algorithm/test_reduce_empty_axis.mojo)
- [max/kernels/test/common/rowwise_reduce_test_utils/public_reduce.mojo](max/kernels/test/common/rowwise_reduce_test_utils/public_reduce.mojo)
- [max/kernels/test/gpu/algorithm/test_reduce_empty_axis.mojo](max/kernels/test/gpu/algorithm/test_reduce_empty_axis.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_reductions.mojo](max/kernels/test/gpu/fuzz/fuzz_reductions.mojo)
- [max/kernels/test/nn/test_flash_attention.mojo](max/kernels/test/nn/test_flash_attention.mojo)
- [max/tests/integration/graph/_rowwise_reduction_specs.py](max/tests/integration/graph/_rowwise_reduction_specs.py)
- [max/tests/integration/graph/test_rowwise_reductions.py](max/tests/integration/graph/test_rowwise_reductions.py)

</details>



## Purpose and Scope

This document covers the high-performance algorithmic building blocks provided by the repository. These primitives enable efficient data-parallel operations, vectorization, stencils, tiling, row-wise reduction kernels, and multi-threaded execution across CPU and GPU architectures. The library provides foundational components used extensively throughout the Mojo ecosystem and the MAX AI Platform.

Sources: [max/kernels/benchmarks/gpu/bench_stencil.mojo:16]()

## Algorithm Library Organization

The Mojo algorithm library is structured around core operational categories designed to optimize different computational patterns. The `std.algorithm.functional` module serves as the primary entry point, re-exporting backend-specific implementations for operations like elementwise mapping, vectorization, and stencils [max/kernels/benchmarks/gpu/bench_stencil.mojo:16]().

Title: Algorithm Functional Dispatch Flow
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_ALGO["Functional API"]
        NL_ELEM["Elementwise Map"]
        NL_PAR["Parallelization"]
        NL_STEN["Stencil Operation"]
    end

    subgraph "CodeEntitySpace"
        ALGO["std.algorithm.functional"]
        ELEM["elementwise [max/kernels/benchmarks/gpu/bench_elementwise.mojo:137]"]
        PAR["sync_parallelize [max/algorithm/backend/cpu/parallelize.mojo:63]"]
        STEN["stencil_gpu [max/kernels/benchmarks/gpu/bench_stencil.mojo:182]"]
    end

    NL_ALGO --> ALGO
    NL_ELEM --> ELEM
    NL_PAR --> PAR
    NL_STEN --> STEN
```
Sources: [max/kernels/benchmarks/gpu/bench_stencil.mojo:16](), [max/kernels/benchmarks/gpu/bench_elementwise.mojo:24](), [max/kernels/benchmarks/gpu/bench_elementwise.mojo:137]()

## Row-wise Reduction Scaffolder

The `algorithm.rowwise` module provides a unified scaffolder for high-performance reductions across CPU and GPU targets [max/kernels/src/algorithm/rowwise.mojo:13-21](). It allows developers to author a single `body[params: ContextParams](row_coords, mut ctx)` callable that is dispatched to backend-specific reduction tiers without leaking hardware primitives [max/kernels/src/algorithm/gpu/rowwise.mojo:13-36](), [max/kernels/src/algorithm/cpu/rowwise.mojo:13-20]().

### Dispatch Tiers and Context

The system uses `ContextParams` and `Context` defined in `algorithm.rowwise_types` to manage dispatching [max/kernels/src/algorithm/rowwise_types.mojo:13-28](). On GPU, the scaffolder inspects the shape and axis to select an appropriate `ReduceTier` [max/kernels/src/algorithm/gpu/rowwise.mojo:31-32]().

| Tier | Description | Target |
| :--- | :--- | :--- |
| `Block` | Default cooperative tier (block-per-row or block-per-output) [max/kernels/src/algorithm/rowwise_types.mojo:98-100](). | CPU/GPU |
| `Warp` | One warp covers the whole row [max/kernels/src/algorithm/rowwise_types.mojo:102-103](). | GPU |
| `Serial` | One thread per row, walks the whole reduce axis (scalar fallback) [max/kernels/src/algorithm/rowwise_types.mojo:105-108](). | GPU |
| `Splitk` | Multiple blocks/workers cooperate on one row when `num_rows < sm_count` or worker pools are under-saturated [max/kernels/src/algorithm/rowwise_types.mojo:110-112](), [max/kernels/src/algorithm/cpu/rowwise.mojo:69-75](). | CPU/GPU |

Sources: [max/kernels/src/algorithm/rowwise_types.mojo:87-145](), [max/kernels/src/algorithm/cpu/rowwise.mojo:68-84]()

### GPU and CPU Reduction Mechanics

*   **GPU Split-K:** Engaged when `num_rows < sm_count` and row byte volume exceeds `_SPLITK_MIN_ROW_BYTES = 224 * 1024` on B200 to recover occupancy [max/kernels/src/algorithm/gpu/rowwise.mojo:113-138](). Uses `_SPLITK_BLOCK_SIZE = 128` to fit more blocks per SM under scattered global loads [max/kernels/src/algorithm/gpu/rowwise.mojo:141-145]().
*   **CPU Split-K / Axis-Split:** Gated by worker pool saturation (`num_outputs * 4 < num_workers`) and axis size exceeding `_CPU_SPLITK_MIN_AXIS = 262144` [max/kernels/src/algorithm/cpu/rowwise.mojo:69-78](). Workers split the long row and join via atomic or reduction operations.
*   **Iteration and Joins:** `rowwise.reduce` executes tier-aware iteration over the reduction axis, folding into monoid states (`ReduceOp`), followed by `rowwise.pjoin` for cross-thread/cross-worker combination [max/kernels/src/algorithm/gpu/rowwise.mojo:19-24](), [max/kernels/src/algorithm/cpu/rowwise.mojo:26-31]().

Title: Rowwise Reduction Entity Map
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_LAUNCH["Launch Kernel"]
        NL_MONOID["Reduction Monoid"]
        NL_TIER["Dispatch Tier"]
    end

    subgraph "CodeEntitySpace"
        R_LAUNCH["launch [max/kernels/src/algorithm/gpu/rowwise.mojo]"]
        R_OP["ReduceOp [max/kernels/src/algorithm/reduce_op.mojo:114]"]
        R_TIER["ReduceTier [max/kernels/src/algorithm/rowwise_types.mojo:87]"]
        R_BODY["RowBody [max/kernels/src/algorithm/rowwise_types.mojo]"]
    end

    NL_LAUNCH --> R_LAUNCH
    NL_MONOID --> R_OP
    NL_TIER --> R_TIER
    R_LAUNCH --> R_BODY
```
Sources: [max/kernels/src/algorithm/gpu/rowwise.mojo:13-145](), [max/kernels/src/algorithm/rowwise_types.mojo:87-145](), [max/kernels/src/algorithm/cpu/rowwise.mojo:13-80]()

## Reduction Monoids and Reducer Trait

Algorithmic reductions are structured around the `ReduceOp` and `Reducer` traits defined in `algorithm.reduce_op` [max/kernels/src/algorithm/reduce_op.mojo:13-21]().

*   **`Reducer`**: Parallel scalar reducer trait providing hardware-optimized `sum`, `max`, `min` over closed dtypes, and a `generic` fallback combining any `ReduceOp` via `join` [max/kernels/src/algorithm/reduce_op.mojo:32-106]().
*   **`ReduceOp`**: Trait for associative reduction monoids requiring `__init__` (identity), `accumulate[w]` (SIMD-tile fold), and `join` (sequential combine) [max/kernels/src/algorithm/reduce_op.mojo:114-124]().

Sources: [max/kernels/src/algorithm/reduce_op.mojo:13-124](), [max/kernels/src/graph_compiler/builtin_kernels/monoids.mojo:40-75]()

## Block Reductions and SIMD Primitives

At the block level, reduction primitives aggregate values across threads using warp shuffles and shared memory buffers.

*   **Warp-Level Shuffles**: Utilizes warp primitives with `shuffle_down` to perform intra-warp aggregation before committing partial sums.
*   **Subword and Wide Accumulators**: Supports specialized SIMD widths and subword monoid states (e.g., `ArgMax`, `ArgMin`) with NaN-skipping and stable tie-breaking rules [max/kernels/test/algorithm/test_arg_reduce_nan.mojo:21-30](). Wide accumulators on CPU are governed by `_CPU_ILP_ACCUMULATORS = 4` to recover instruction-level parallelism on long rows [max/kernels/src/algorithm/cpu/rowwise.mojo:97-101]().

Sources: [max/kernels/test/algorithm/test_arg_reduce_nan.mojo:21-30](), [max/kernels/src/algorithm/cpu/rowwise.mojo:97-101]()

## Stencil and Elementwise Operations

The library provides high-level functional abstractions for elementwise mapping and multi-dimensional stencils across CPU and GPU targets [max/kernels/benchmarks/gpu/bench_stencil.mojo:16](), [max/kernels/benchmarks/gpu/bench_elementwise.mojo:24]().

*   **`elementwise`**: Maps a scalar or vector kernel function across an N-dimensional coordinate space with explicit SIMD packing width and alignment constraints [max/kernels/benchmarks/gpu/bench_elementwise.mojo:125-141]().
*   **`stencil` / `stencil_gpu`**: Computes neighbourhood-based window operations by specifying dynamic bounding, load, init, compute, and finalize lambdas [max/kernels/benchmarks/gpu/bench_stencil.mojo:182-198]().
*   **Graph Compiler Fusion**: The graph compiler features fusion mechanisms such as `ReductionFuser.cpp` to fuse producer and consumer elementwise operations around `map.iter.rowwise` into a single combined kernel execution [GraphCompiler/lib/MAPDialect/Transforms/ReductionFuser.cpp:15-68]().

Sources: [max/kernels/benchmarks/gpu/bench_stencil.mojo:16-198](), [max/kernels/benchmarks/gpu/bench_elementwise.mojo:24-141](), [GraphCompiler/lib/MAPDialect/Transforms/ReductionFuser.cpp:15-68]()

## Memory and Tiling Primitives

The library provides primitives to optimize cache locality, memory alignment, and loop unswitching.

*   **`tile_alignment`**: Computes required alignment in elements (`1` on CPU, `ws` SIMD width on GPU) to ensure vector transactions like `LDG.128` execute safely [max/kernels/src/algorithm/rowwise_types.mojo:39-80]().
*   **`unswitch`**: Hoists runtime branches out of loops to optimize inner loops in tiled kernels [max/kernels/src/algorithm/backend/unswitch.mojo]().
*   **Tile Tensors and Packing**: Structures memory into blocks (`TileTensor`, `tile[MR, NR]`) to maximize register reuse and enable specialized hardware instructions [max/kernels/src/linalg/matmul/cpu/impl.mojo:69-110]().

Title: Memory Access and Tiling Logic
```mermaid
graph TD
    subgraph "Alignment Logic"
        TA["tile_alignment [max/kernels/src/algorithm/rowwise_types.mojo:40]"]
        TA --> |"CPU"| A1["1"]
        TA --> |"GPU"| AWS["ws (SIMD Width)"]
    end

    subgraph "Loop Control"
        UN["unswitch [max/kernels/src/algorithm/backend/unswitch.mojo]"]
        TILE["InnerMatmulKernel [max/kernels/src/linalg/matmul/cpu/impl.mojo:69]"]
    end

    AWS --> LOAD["SIMD Load/Store"]
    UN --> FAST["Fast-path Loop"]
    TILE --> BLOCK["Blocked Execution"]
```
Sources: [max/kernels/src/algorithm/rowwise_types.mojo:39-80](), [max/kernels/src/linalg/matmul/cpu/impl.mojo:69-110]()

---

# Page: Math Library

# Math Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mojo/docs/site/nightly-changelog.md](Mojo/docs/site/nightly-changelog.md)
- [Mojo/stdlib/std/_gpu/primitives/id.mojo](Mojo/stdlib/std/_gpu/primitives/id.mojo)
- [Mojo/stdlib/std/_plugin/__init__.mojo](Mojo/stdlib/std/_plugin/__init__.mojo)
- [Mojo/stdlib/std/_plugin/_trait.mojo](Mojo/stdlib/std/_plugin/_trait.mojo)
- [Mojo/stdlib/std/_plugin/cuda/cuda_cast.mojo](Mojo/stdlib/std/_plugin/cuda/cuda_cast.mojo)
- [Mojo/stdlib/std/_plugin/cuda/cuda_gpu_id.mojo](Mojo/stdlib/std/_plugin/cuda/cuda_gpu_id.mojo)
- [Mojo/stdlib/std/_plugin/cuda/cuda_math.mojo](Mojo/stdlib/std/_plugin/cuda/cuda_math.mojo)
- [Mojo/stdlib/std/_plugin/cuda/cuda_plugin.mojo](Mojo/stdlib/std/_plugin/cuda/cuda_plugin.mojo)
- [Mojo/stdlib/std/_plugin/hip/hip_cast.mojo](Mojo/stdlib/std/_plugin/hip/hip_cast.mojo)
- [Mojo/stdlib/std/_plugin/hip/hip_gpu_id.mojo](Mojo/stdlib/std/_plugin/hip/hip_gpu_id.mojo)
- [Mojo/stdlib/std/_plugin/hip/hip_hostcall.mojo](Mojo/stdlib/std/_plugin/hip/hip_hostcall.mojo)
- [Mojo/stdlib/std/_plugin/hip/hip_math.mojo](Mojo/stdlib/std/_plugin/hip/hip_math.mojo)
- [Mojo/stdlib/std/_plugin/hip/hip_plugin.mojo](Mojo/stdlib/std/_plugin/hip/hip_plugin.mojo)
- [Mojo/stdlib/std/_plugin/metal/metal_plugin.mojo](Mojo/stdlib/std/_plugin/metal/metal_plugin.mojo)
- [Mojo/stdlib/std/builtin/int_literal.mojo](Mojo/stdlib/std/builtin/int_literal.mojo)
- [Mojo/stdlib/std/builtin/simd_length.mojo](Mojo/stdlib/std/builtin/simd_length.mojo)
- [Mojo/stdlib/std/math/math.mojo](Mojo/stdlib/std/math/math.mojo)
- [Mojo/stdlib/std/simd.mojo](Mojo/stdlib/std/simd.mojo)
- [Mojo/stdlib/test/_plugin/test_gpu_target_plugin.mojo](Mojo/stdlib/test/_plugin/test_gpu_target_plugin.mojo)
- [Mojo/stdlib/test/builtin/BUILD.bazel](Mojo/stdlib/test/builtin/BUILD.bazel)
- [Mojo/stdlib/test/builtin/test_int.mojo](Mojo/stdlib/test/builtin/test_int.mojo)
- [Mojo/stdlib/test/builtin/test_int_literal.mojo](Mojo/stdlib/test/builtin/test_int_literal.mojo)
- [Mojo/stdlib/test/builtin/test_pow_float_exponent_compile_fail.mojo](Mojo/stdlib/test/builtin/test_pow_float_exponent_compile_fail.mojo)
- [Mojo/stdlib/test/builtin/test_pow_large_negative_exponent_abort.mojo](Mojo/stdlib/test/builtin/test_pow_large_negative_exponent_abort.mojo)
- [Mojo/stdlib/test/builtin/test_pow_negative_exponent_abort.mojo](Mojo/stdlib/test/builtin/test_pow_negative_exponent_abort.mojo)
- [Mojo/stdlib/test/builtin/test_simd.mojo](Mojo/stdlib/test/builtin/test_simd.mojo)
- [Mojo/stdlib/test/builtin/test_simd_length.mojo](Mojo/stdlib/test/builtin/test_simd_length.mojo)
- [Mojo/stdlib/test/builtin/test_simd_list_literal_compile_fail.mojo](Mojo/stdlib/test/builtin/test_simd_list_literal_compile_fail.mojo)
- [Mojo/stdlib/test/math/test_math.mojo](Mojo/stdlib/test/math/test_math.mojo)
- [max/kernels/test/gpu/basics/test_comptime_math_cross_compile.mojo](max/kernels/test/gpu/basics/test_comptime_math_cross_compile.mojo)
- [max/kernels/test/gpu/basics/test_launch_dims.mojo](max/kernels/test/gpu/basics/test_launch_dims.mojo)
- [max/kernels/test/gpu/basics/test_metal_math.mojo](max/kernels/test/gpu/basics/test_metal_math.mojo)
- [max/kernels/test/gpu/basics/test_metal_memory.mojo](max/kernels/test/gpu/basics/test_metal_memory.mojo)

</details>



## Purpose and Scope

Mojo’s `std.math` module provides numerical utilities, including rounding, roots, trigonometric and exponential operations, logarithms, special functions, and floating-point helpers. Its implementation imports SIMD and numerical utilities, a polynomial evaluator, and target information; selected floating-point operations can be lowered through compile-time plugin hooks. The supplied excerpts show parts of this architecture, not every function implementation. [Mojo/stdlib/std/math/math.mojo:13-53]()

This page describes the visible function organization, SIMD math dispatch, backend hooks, and precision-related evidence in the supplied tests. Where an implementation is not shown, the page identifies the API or test evidence without inferring its algorithm or accuracy guarantees.

Sources: [Mojo/stdlib/std/math/math.mojo:13-53]()

## Function Categories

The math test imports enumerate a broad set of APIs. The table groups those names by purpose; inclusion in the test imports is evidence that the tests use or reference an API, not a description of its implementation. [Mojo/stdlib/test/math/test_math.mojo:14-65]()

| Category | Functions | Notes |
|---|---|---|
| Trigonometric | `sin`, `cos`, `asin`, `acos` | The test checks `sin` and `cos` at runtime and compile time, including comparisons between compile-time and runtime results. [Mojo/stdlib/test/math/test_math.mojo:90-127]() |
| Hyperbolic | `sinh`, `cosh`, `tanh`, `atanh` | `tanh` is included among the unary math operations recognized by the plugin interface. [Mojo/stdlib/test/math/test_math.mojo:14-50](), [Mojo/stdlib/std/math/math.mojo:181-205]() |
| Exponential | `exp`, `exp2`, `expm1` | `exp` and `exp2` are unary plugin-hook operation names; `expm1` appears in the test imports. [Mojo/stdlib/std/math/math.mojo:181-205](), [Mojo/stdlib/test/math/test_math.mojo:14-50]() |
| Logarithmic | `log`, `log1p`, `log2` | `log` and `log2` are unary plugin-hook operation names. [Mojo/stdlib/std/math/math.mojo:181-205](), [Mojo/stdlib/test/math/test_math.mojo:14-50]() |
| Special functions | `erf`, `erfc` | Both are included in the math test imports. The supplied excerpts do not show their implementations. [Mojo/stdlib/test/math/test_math.mojo:14-50]() |
| Power and roots | `pow`, `sqrt`, `rsqrt`, `cbrt` | `pow` is the binary plugin-hook operation; `sqrt` and `rsqrt` are unary operations. [Mojo/stdlib/std/math/math.mojo:181-210]() |
| Rounding | `ceil`, `floor`, `trunc`, `ceildiv` | The visible generic wrappers forward to methods on their arguments; `ceildiv` also has an `IntLiteral` overload. [Mojo/stdlib/std/math/math.mojo:55-135](), [Mojo/stdlib/std/math/math.mojo:138-156]() |
| Floating-point helpers | `frexp`, `copysign`, `ulp`, `nextafter` | These names occur in the math test imports. The supplied excerpts do not show all their implementations. [Mojo/stdlib/test/math/test_math.mojo:14-65](), [Mojo/stdlib/test/math/test_math.mojo:77-85]() |
| Arithmetic and comparison utilities | `fma`, `factorial`, `gcd`, `lcm`, `clamp`, `isclose` | These APIs occur in the imports; the shown tests exercise `isclose` with tolerance parameters and SIMD values. [Mojo/stdlib/test/math/test_math.mojo:14-50](), [Mojo/stdlib/test/math/test_math.mojo:184-224]() |
| Alignment and integer utilities | `align_up`, `align_down`, `comb`, `perm`, `ceildiv` | These APIs occur in the math test imports. [Mojo/stdlib/test/math/test_math.mojo:14-50]() |
| Constants | `pi`, `log2e` | `math.mojo` imports `pi` and `log2e` into the module. [Mojo/stdlib/std/math/math.mojo:39-53]() |

Sources: [Mojo/stdlib/test/math/test_math.mojo:14-85](), [Mojo/stdlib/std/math/math.mojo:39-53](), [Mojo/stdlib/std/math/math.mojo:55-210]()

## Mathematical Function Organization

### Core Architecture

`std.math.math` imports target information, SIMD helpers, numerical utilities, and `polynomial_evaluate`. The visible `floor`, `ceil`, `ceildiv`, and `trunc` functions are generic wrappers constrained by traits and delegate to methods on their input values. The visible `sqrt` overload takes and returns `SIMD[dtype, width]`; the SIMD module defines `Scalar` as a one-lane `SIMD`. [Mojo/stdlib/std/math/math.mojo:22-53](), [Mojo/stdlib/std/math/math.mojo:55-156](), [Mojo/stdlib/std/math/math.mojo:213-237](), [Mojo/stdlib/std/simd.mojo:103-112]()

**Diagram: Math function groups, tests, and dispatch entities**

```mermaid
graph TB
    subgraph "Math function groups"
        TRIG["sin, cos, asin, acos"]
        HYPER["sinh, cosh, tanh, atanh"]
        EXP["exp, exp2, expm1"]
        LOG["log, log1p, log2"]
        SPECIAL["erf, erfc"]
        ROOT["sqrt, rsqrt, cbrt, pow"]
    end

    subgraph "Code entities"
        TEST["test_math.mojo"]
        OPS["_UnaryMathOp"]
        BINARY["_BinaryMathOp"]
        HOOK["PluginHooks.unary_math_fn"]
        POLY["polynomial_evaluate"]
    end

    TRIG --> TEST
    HYPER --> TEST
    EXP --> TEST
    LOG --> TEST
    SPECIAL --> TEST
    ROOT --> TEST
    EXP --> OPS
    LOG --> OPS
    TRIG --> OPS
    ROOT --> OPS
    BINARY --> HOOK
    OPS --> HOOK
    POLY --> MATH["std.math.math"]
```

Sources: [Mojo/stdlib/test/math/test_math.mojo:14-50](), [Mojo/stdlib/std/math/math.mojo:45-53](), [Mojo/stdlib/std/math/math.mojo:181-210](), [Mojo/stdlib/std/_plugin/_trait.mojo:128-164]()

**Diagram: Natural-language operations mapped to named code entities**

```mermaid
graph LR
    TRIG["Trigonometric operations"] --> SIN["sin"]
    TRIG --> COS["cos"]
    EXP["Exponential operations"] --> EXPNAME["exp"]
    EXP --> EXP2["exp2"]
    LOG["Logarithmic operations"] --> LOGNAME["log"]
    LOG --> LOG2["log2"]

    SIN --> SINOP["_UnaryMathOp.sin"]
    COS --> COSOP["_UnaryMathOp.cos"]
    EXPNAME --> EXPOP["_UnaryMathOp.exp"]
    EXP2 --> EXP2OP["_UnaryMathOp.exp2"]
    LOGNAME --> LOGOP["_UnaryMathOp.log"]
    LOG2 --> LOG2OP["_UnaryMathOp.log2"]

    SINOP --> HOOK["PluginHooks.unary_math_fn"]
    COSOP --> HOOK
    EXPOP --> HOOK
    EXP2OP --> HOOK
    LOGOP --> HOOK
    LOG2OP --> HOOK

    HOOK --> CUDA["CUDAPluginHooks.unary_math_fn"]
    HOOK --> METAL["_air_unary_math_fn"]
    HOOK --> HIP["_amdgcn_unary_math_fn"]
```

Sources: [Mojo/stdlib/std/math/math.mojo:192-205](), [Mojo/stdlib/std/_plugin/_trait.mojo:128-155](), [Mojo/stdlib/std/_plugin/cuda/cuda_plugin.mojo:181-185](), [Mojo/stdlib/std/_plugin/metal/metal_plugin.mojo:113-164](), [Mojo/stdlib/std/_plugin/hip/hip_plugin.mojo:38-46]()

### Generic Wrappers and Integer Square Root

The generic `floor`, `ceil`, `ceildiv`, and `trunc` functions are marked always-inline and call the corresponding protocol method on their arguments. `ceildiv` has a separate `IntLiteral` overload because integer literals promote to runtime types before overload resolution. [Mojo/stdlib/std/math/math.mojo:55-74](), [Mojo/stdlib/std/math/math.mojo:77-95](), [Mojo/stdlib/std/math/math.mojo:99-135](), [Mojo/stdlib/std/math/math.mojo:138-156]()

The visible integer square-root helper, `_sqrt_int`, returns zero for negative inputs. For nonnegative inputs it constructs a candidate root one bit at a time, maintaining `r` and `r2`. The visible `sqrt` SIMD overload returns boolean input unchanged and, for integral dtypes, invokes the integer helper lane by lane. The remainder of the floating-point implementation is outside the supplied excerpt. [Mojo/stdlib/std/math/math.mojo:164-178](), [Mojo/stdlib/std/math/math.mojo:213-238]()

Sources: [Mojo/stdlib/std/math/math.mojo:55-156](), [Mojo/stdlib/std/math/math.mojo:164-178](), [Mojo/stdlib/std/math/math.mojo:213-238]()

## Implementation Techniques

### Hardware Acceleration and Intrinsics

The math module defines unary and binary plugin-hook function signatures over `SIMD[dtype, width]`. `_UnaryMathOp` names `exp`, `exp2`, `log`, `log2`, `sqrt`, `rsqrt`, `recip`, `sin`, `cos`, and `tanh`; `_BinaryMathOp` names `pow`. [Mojo/stdlib/std/math/math.mojo:181-210]()

`PluginHooks.unary_math_fn` is parameterized by operation, dtype, and width. Its documented contract is to let a backend override selected floating-point operations before the standard library converts the caller’s dtype. A `None` hook retains the standard-library lowering, and compile-time evaluation does not invoke the hook. `binary_math_fn` supplies the corresponding extension point for floating-point `pow`. [Mojo/stdlib/std/_plugin/_trait.mojo:95-111](), [Mojo/stdlib/std/_plugin/_trait.mojo:128-170]()

- **Metal:** `_air_unary_math_fn` selects AIR implementations for `exp2` on `float16` and `float32`, and for `sqrt`, `rsqrt`, `sin`, and `cos`. It leaves `exp`, `log`, `log2`, `recip`, and `tanh` to the standard library. `_air_unary_math` emits an `llvm.air.*` intrinsic; for `bfloat16`, it converts through `float32` and casts the result back. The binary `pow` path uses `_air_binary_math` and applies the same `bfloat16` round trip. [Mojo/stdlib/std/_plugin/metal/metal_plugin.mojo:113-182]()
- **CUDA:** `CUDAPluginHooks.unary_math_fn` delegates to `_nvptx_unary_math_fn`, passing the operation, dtype, and compilation target. The implementation of `_nvptx_unary_math_fn` is not included in the supplied excerpt. [Mojo/stdlib/std/_plugin/cuda/cuda_plugin.mojo:40-47](), [Mojo/stdlib/std/_plugin/cuda/cuda_plugin.mojo:181-185]()
- **HIP:** The HIP plugin imports `_amdgcn_unary_math_fn` from `hip_math`; the supplied excerpt does not show the hook binding or the helper implementation. [Mojo/stdlib/std/_plugin/hip/hip_plugin.mojo:38-46]()
- **Optional hooks:** The plugin interface documents optional hooks as `OptionalReg` fields and explains that unimplemented hooks add no cost through the hook dispatch mechanism. [Mojo/stdlib/std/_plugin/_trait.mojo:95-111]()

**Diagram: Runtime math dispatch from API to backend**

```mermaid
flowchart LR
    CALL["std.math SIMD function"]
    OP["_UnaryMathOp or _BinaryMathOp"]
    CURRENT["CurrentPlugin"]
    HOOK["PluginHooks.unary_math_fn or binary_math_fn"]
    STD["Standard-library lowering"]
    CUDA["CUDAPluginHooks.unary_math_fn"]
    NVPTX["_nvptx_unary_math_fn"]
    METAL["_air_unary_math_fn"]
    AIR["llvm.air intrinsic"]
    HIP["_amdgcn_unary_math_fn"]

    CALL --> OP
    OP --> CURRENT
    CURRENT --> HOOK
    HOOK -->|"hook absent"| STD
    HOOK --> CUDA
    CUDA --> NVPTX
    HOOK --> METAL
    METAL --> AIR
    HOOK --> HIP
```

Sources: [Mojo/stdlib/std/math/math.mojo:181-210](), [Mojo/stdlib/std/_plugin/_trait.mojo:95-111](), [Mojo/stdlib/std/_plugin/_trait.mojo:128-170](), [Mojo/stdlib/std/_plugin/cuda/cuda_plugin.mojo:181-185](), [Mojo/stdlib/std/_plugin/metal/metal_plugin.mojo:113-182](), [Mojo/stdlib/std/_plugin/hip/hip_plugin.mojo:38-46]()

### Polynomial Evaluation

`std.math.math` imports `polynomial_evaluate` from `std.math.polynomial`. The supplied excerpt establishes this dependency but does not show the evaluator’s algorithm or which math functions call it. [Mojo/stdlib/std/math/math.mojo:45-54]()

Sources: [Mojo/stdlib/std/math/math.mojo:45-54]()

### Subnormal Inputs and Numerical Checks

The supplied `test_math.mojo` excerpt imports internal helpers including `_is_subnormal_bits`, `_frexp_bits`, `_scale_down_bits`, and `_scale_up_subnormal`. The excerpt does not include their implementations or tests that establish subnormal behavior, so no subnormal-handling algorithm or accuracy guarantee can be inferred here. [Mojo/stdlib/test/math/test_math.mojo:56-65]()

Sources: [Mojo/stdlib/test/math/test_math.mojo:56-65]()

## SIMD and Vectorization

`SIMD` is the standard library’s vector abstraction, parameterized by dtype and width. `Scalar` is defined as a one-lane `SIMD`. The visible `sqrt` overload accepts a SIMD vector and returns the same dtype and width; its shown branches return boolean values unchanged or compute integral lanes with `_sqrt_int`. [Mojo/stdlib/std/simd.mojo:103-112](), [Mojo/stdlib/std/math/math.mojo:213-238]()

The SIMD module describes architecture-agnostic vector abstractions, hardware vector operations, and support for different widths and element types. The supplied excerpts do not establish a general rule for how every math function vectorizes. [Mojo/stdlib/std/simd.mojo:13-40]()

**Diagram: SIMD `sqrt` call shape**

```mermaid
graph LR
    SCALAR["Scalar[dtype]"]
    VECTOR["SIMD[dtype,width]"]
    SQRT["sqrt(x: SIMD[dtype,width])"]
    BOOL["Boolean dtype: return x"]
    INT["Integral dtype: per-lane _sqrt_int"]
    FLOAT["Floating-point path beyond supplied excerpt"]
    RESULT["SIMD[dtype,width] result"]

    SCALAR --> SQRT
    VECTOR --> SQRT
    SQRT --> BOOL
    SQRT --> INT
    SQRT --> FLOAT
    BOOL --> RESULT
    INT --> RESULT
    FLOAT --> RESULT
```

Sources: [Mojo/stdlib/std/simd.mojo:103-112](), [Mojo/stdlib/std/math/math.mojo:213-238]()

## Precision and Accuracy

The math tests use `assert_almost_equal` for trigonometric examples and compare compile-time results with runtime results. These assertions document test expectations for those cases; they do not establish an accuracy bound for every operation, dtype, input, or target. [Mojo/stdlib/test/math/test_math.mojo:90-127]()

| Type or case | Evidence in the supplied sources |
|---|---|
| Compile-time and runtime trigonometry | The tests compare `sin` and `cos` results for selected angles, and compare compile-time values with runtime calls. [Mojo/stdlib/test/math/test_math.mojo:90-127]() |
| `Float32` | The tests check `sin(Float32(1.0))` and `cos(Float32(1.0))` with approximate assertions. [Mojo/stdlib/test/math/test_math.mojo:90-111]() |
| `BFloat16` | The tests include a `BFloat16` `cos` assertion. Metal’s AIR unary and binary helpers convert `bfloat16` values through `float32` before casting results back. [Mojo/stdlib/test/math/test_math.mojo:109-113](), [Mojo/stdlib/std/_plugin/metal/metal_plugin.mojo:150-182]() |
| Dtype and width dispatch | Plugin hook lookups are parameterized by operation, dtype, and SIMD width; tests check selected hook availability for CUDA, HIP, and Metal targets. [Mojo/stdlib/std/_plugin/_trait.mojo:128-169](), [Mojo/stdlib/test/_plugin/test_gpu_target_plugin.mojo:132-167]() |
| ULP | `ulp` is imported by the math test module. The supplied excerpt does not show an ULP-distance implementation or a test establishing a particular distance bound. [Mojo/stdlib/test/math/test_math.mojo:14-65]() |

Sources: [Mojo/stdlib/test/math/test_math.mojo:14-65](), [Mojo/stdlib/test/math/test_math.mojo:90-127](), [Mojo/stdlib/std/_plugin/metal/metal_plugin.mojo:150-182](), [Mojo/stdlib/test/_plugin/test_gpu_target_plugin.mojo:132-167]()

## Code Entity Mapping

The code entities below connect the visible math API and SIMD representation to target-specific plugin hooks. `std.math.math` defines operation enums and the visible SIMD `sqrt` overload; `PluginHooks` exposes optional math hooks; backend plugin files provide dispatch or lowering points. [Mojo/stdlib/std/math/math.mojo:181-238](), [Mojo/stdlib/std/_plugin/_trait.mojo:95-170](), [Mojo/stdlib/std/_plugin/metal/metal_plugin.mojo:113-192](), [Mojo/stdlib/std/_plugin/cuda/cuda_plugin.mojo:140-185]()

**Diagram: Math library code entities**

```mermaid
classDiagram
    class SIMD_Module {
        <<module>>
        +Scalar
        +SIMD
    }
    class Math_Module {
        <<module>>
        +floor
        +ceil
        +ceildiv
        +trunc
        +sqrt
        +_sqrt_int
        +_UnaryMathOp
        +_BinaryMathOp
        +polynomial_evaluate import
    }
    class PluginHooks {
        <<trait>>
        +unary_math_fn
        +binary_math_fn
    }
    class MetalPluginHooks {
        <<struct>>
        +_air_unary_math_fn
        +_air_binary_math_fn
        +_air_unary_math
        +_air_binary_math
    }
    class CUDAPluginHooks {
        <<struct>>
        +unary_math_fn
        +_nvptx_unary_math_fn dispatch
    }
    class HIPPlugin {
        <<module>>
        +_amdgcn_unary_math_fn import
    }

    Math_Module ..> SIMD_Module : "uses SIMD values"
    Math_Module ..> PluginHooks : "defines hook operation keys"
    MetalPluginHooks ..|> PluginHooks : "provides target hooks"
    CUDAPluginHooks ..|> PluginHooks : "provides target hooks"
    HIPPlugin ..> PluginHooks : "imports math helper"
    MetalPluginHooks ..> Math_Module : "maps math ops to AIR"
    CUDAPluginHooks ..> Math_Module : "dispatches unary math"
```

Sources: [Mojo/stdlib/std/simd.mojo:103-112](), [Mojo/stdlib/std/math/math.mojo:45-54](), [Mojo/stdlib/std/math/math.mojo:181-238](), [Mojo/stdlib/std/_plugin/_trait.mojo:95-170](), [Mojo/stdlib/std/_plugin/metal/metal_plugin.mojo:113-192](), [Mojo/stdlib/std/_plugin/cuda/cuda_plugin.mojo:140-185](), [Mojo/stdlib/std/_plugin/hip/hip_plugin.mojo:38-46]()

---

# Page: Runtime and Concurrency

# Runtime and Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AsyncRT/benchmarks/BUILD.bazel](AsyncRT/benchmarks/BUILD.bazel)
- [AsyncRT/benchmarks/README.md](AsyncRT/benchmarks/README.md)
- [AsyncRT/include/AsyncRT/CompilerSupport/LLVMThreadPool.h](AsyncRT/include/AsyncRT/CompilerSupport/LLVMThreadPool.h)
- [AsyncRT/include/AsyncRT/ForwardDecls.h](AsyncRT/include/AsyncRT/ForwardDecls.h)
- [AsyncRT/include/AsyncRT/Runtime/Algorithms.h](AsyncRT/include/AsyncRT/Runtime/Algorithms.h)
- [AsyncRT/include/AsyncRT/Runtime/AsyncValue.h](AsyncRT/include/AsyncRT/Runtime/AsyncValue.h)
- [AsyncRT/include/AsyncRT/Runtime/Globals/Globals.h](AsyncRT/include/AsyncRT/Runtime/Globals/Globals.h)
- [AsyncRT/include/AsyncRT/Runtime/RuntimeCLOptions.h](AsyncRT/include/AsyncRT/Runtime/RuntimeCLOptions.h)
- [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h](AsyncRT/include/AsyncRT/Runtime/WorkQueue.h)
- [AsyncRT/lib/CompilerSupport/LLVMThreadPool.cpp](AsyncRT/lib/CompilerSupport/LLVMThreadPool.cpp)
- [AsyncRT/lib/Runtime/Globals/Globals.cpp](AsyncRT/lib/Runtime/Globals/Globals.cpp)
- [AsyncRT/lib/Runtime/SingleThreadWorkQueue.cpp](AsyncRT/lib/Runtime/SingleThreadWorkQueue.cpp)
- [AsyncRT/lib/Runtime/TCMallocAllocator.cpp](AsyncRT/lib/Runtime/TCMallocAllocator.cpp)
- [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp](AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp)
- [AsyncRT/tools/crash-report-path-info/BUILD.bazel](AsyncRT/tools/crash-report-path-info/BUILD.bazel)
- [AsyncRT/tools/crash-test-dummy/BUILD.bazel](AsyncRT/tools/crash-test-dummy/BUILD.bazel)
- [AsyncRT/tools/crash-test-dummy/crash-test-dummy.cpp](AsyncRT/tools/crash-test-dummy/crash-test-dummy.cpp)
- [AsyncRT/unittests/AllocatorTest.cpp](AsyncRT/unittests/AllocatorTest.cpp)
- [AsyncRT/unittests/AsyncValueTest.cpp](AsyncRT/unittests/AsyncValueTest.cpp)
- [AsyncRT/unittests/BUILD.bazel](AsyncRT/unittests/BUILD.bazel)
- [AsyncRT/unittests/LLVMThreadPoolTest.cpp](AsyncRT/unittests/LLVMThreadPoolTest.cpp)
- [AsyncRT/unittests/WorkQueueTest.cpp](AsyncRT/unittests/WorkQueueTest.cpp)
- [Cache/test/BUILD.bazel](Cache/test/BUILD.bazel)
- [Config/BUILD.bazel](Config/BUILD.bazel)
- [Init/include/Init/DevelopmentSignalHandler.h](Init/include/Init/DevelopmentSignalHandler.h)
- [Init/integration-test/python/BUILD.bazel](Init/integration-test/python/BUILD.bazel)
- [Init/integration-test/python/InitBindings.cpp](Init/integration-test/python/InitBindings.cpp)
- [Init/integration-test/python/test_script.py](Init/integration-test/python/test_script.py)
- [Init/integration-test/python/test_script_gil.py](Init/integration-test/python/test_script_gil.py)
- [Init/integration-test/python/test_signal_handler_python.py](Init/integration-test/python/test_signal_handler_python.py)
- [Init/integration-test/python/test_signal_handler_python_gil.py](Init/integration-test/python/test_signal_handler_python_gil.py)
- [Init/lib/DevelopmentSignalHandler.cpp](Init/lib/DevelopmentSignalHandler.cpp)
- [Init/unittests/BUILD.bazel](Init/unittests/BUILD.bazel)
- [MLRT/include/MLRT/GraphRT/MEF/MEFAttr.h](MLRT/include/MLRT/GraphRT/MEF/MEFAttr.h)
- [Mojo/include/Mojo/MojoParser/IRValues.h](Mojo/include/Mojo/MojoParser/IRValues.h)
- [Mojo/include/Mojo/Support/Configuration.h](Mojo/include/Mojo/Support/Configuration.h)
- [Mojo/lib/MojoLLDB/REPL/MojoREPL.h](Mojo/lib/MojoLLDB/REPL/MojoREPL.h)
- [Mojo/lib/Support/Configuration.cpp](Mojo/lib/Support/Configuration.cpp)
- [Mojo/stdlib/test/collections/BUILD.bazel](Mojo/stdlib/test/collections/BUILD.bazel)
- [Mojo/stdlib/test/testing/BUILD.bazel](Mojo/stdlib/test/testing/BUILD.bazel)
- [Mojo/test/mojo-debug/BUILD.bazel](Mojo/test/mojo-debug/BUILD.bazel)
- [Mojo/test/mojo-integration/BUILD.bazel](Mojo/test/mojo-integration/BUILD.bazel)
- [Mojo/test/mojo-tool/BUILD.bazel](Mojo/test/mojo-tool/BUILD.bazel)
- [Mojo/test/mojo-tool/build/mojo_build_sanitize.mojo](Mojo/test/mojo-tool/build/mojo_build_sanitize.mojo)
- [Mojo/test/mojo-tool/build/mojo_build_sanitize_thread.mojo](Mojo/test/mojo-tool/build/mojo_build_sanitize_thread.mojo)
- [Support/include/Support/BuildInfo.h](Support/include/Support/BuildInfo.h)
- [Support/include/Support/MicroBenchmark.h](Support/include/Support/MicroBenchmark.h)
- [Support/lib/BuildInfo.cpp](Support/lib/BuildInfo.cpp)
- [Support/test/BUILD.bazel](Support/test/BUILD.bazel)
- [Support/test/build-info/build-info.mlir](Support/test/build-info/build-info.mlir)
- [Support/tools/build-info/build-info.cpp](Support/tools/build-info/build-info.cpp)
- [Support/unittests/Nanobind/BUILD.bazel](Support/unittests/Nanobind/BUILD.bazel)
- [max/kernels/test/profiling/BUILD.bazel](max/kernels/test/profiling/BUILD.bazel)

</details>



## Purpose and Scope

This page describes the `AsyncRT` runtime’s work-queue interface, thread-pool implementation, synchronization-related structures, runtime globals, and the `Support/Log` logging interface. The available source excerpts establish the public queue contract, selected thread-pool design details, build targets, and logging behavior. [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:117-161]() [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:58-69]() [Support/include/Support/Log.h:14-46]()

Sources: [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:117-161]() [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:58-69]() [Support/include/Support/Log.h:14-46]()

---

## Async Runtime and Task Management

### Overview

`M::AsyncRT::WorkQueue` is the common interface for queue implementations: clients add work items and await values, while an implementation determines how work is executed. `WorkItem` carries a `TaskFunction`, which is an `llvm::unique_function<void()>`. [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:66-67]() [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:80-110]() [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:117-161]()

The supplied `ThreadPoolWorkQueue.cpp` excerpt documents worker, main, and foreign threads. Worker threads run a dedicated `runItems` loop; in `mainWillDonate` mode, the queue-creating main thread may process work while awaiting values. Foreign threads can add tasks and await, but do not donate themselves to task processing. [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:58-69]()

The runtime build target groups its implementation under `//AsyncRT:Runtime`, while `//AsyncRT:RuntimeGlobals` is a separate shared library containing runtime-global definitions. [AsyncRT/unittests/BUILD.bazel:13-28]() [AsyncRT/unittests/BUILD.bazel:30-49]()

Sources: [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:66-67]() [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:80-110]() [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:117-161]() [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:58-69]() [AsyncRT/unittests/BUILD.bazel:13-49]()

### Core Concepts

| Entity | Role |
|---|---|
| `WorkQueue` | Abstract interface for adding tasks, adding local tasks, and awaiting values. `addTask` is thread-safe and does not run the task immediately; the interface does not promise fairness. [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:117-151]() |
| `WorkItem` | Move-only queue item that stores a `TaskFunction`; it can be constructed from a void-returning callable. [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:80-110]() |
| `TaskFunction` | Alias for `llvm::unique_function<void()>`, the callable type stored by a work item. [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:62-67]() |
| `kDefaultTaskId` | `-1`, used for tasks that should go to the global queue rather than a task-specific thread-local ring buffer. [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:36-39]() |
| `ThreadPoolWorkQueue` implementation | The supplied implementation excerpt defines worker terminology and queue-state machinery, including `WorkQueueState`, `WorkType`, and `SharedThreadState`. [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:58-69]() [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:111-157]() |
| `AsyncValue` / `AsyncValueRef` | Included by the thread-pool implementation, and used by the `WorkQueue` interface’s await contract. [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:18-20]() [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:153-162]() |

Sources: [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:36-39]() [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:62-67]() [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:80-110]() [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:117-162]() [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:18-20]() [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:58-69]() [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:111-157]()

### Design and Implementation Details

- The thread-pool implementation defines `kTaskListSlotsPerThread` as 1024 and `kMaxWorkers` as 1024. [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:76-80]()
- The default worker stack size is 8 MiB. `getWorkerStackSizeBytes()` checks the `runtime.worker_stack_size_mb` configuration value and uses it when it parses as a positive integer; otherwise, it returns the default. [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:82-99]()
- The implementation names three work types—`kLocal`, `kAffinity`, and `kGlobal`—and queue states such as `kReady` and `kShutdown`. [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:111-113]()
- `SuspendedThreadsBitvec` is a `uint64_t`; each bit represents a worker group, and a set bit indicates that at least one thread in that group is suspended. When the worker count exceeds the bit-vector width, the implementation derives a multicast factor to represent multiple workers with a bit. [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:115-141]() [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:143-157]()
- `WorkQueue::addTask` accepts an optional `taskId`. Nonnegative IDs identify thread-local ring buffers, while `kDefaultTaskId` selects the common task list shared by workers. [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:131-141]()
- `addLocalTask` queues work for execution on the current thread where possible, but does not execute it immediately. [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:143-151]()
- `await` returns when the requested values are ready or contain errors. Depending on the implementation and caller thread, waiting may sleep, process work, or do both. [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:153-162]()

Sources: [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:76-99]() [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:111-157]() [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:131-162]()

---

## Work Queue and Thread Pool Implementation

`ThreadPoolWorkQueue.cpp` describes a multi-threaded queue implementation and distinguishes worker, main, and foreign threads. Workers execute the queue’s `runItems` loop; a donating main thread may participate while waiting, while a foreign thread never donates itself. [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:14-16]() [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:58-69]()

- **Task list capacity:** The implementation sets `kTaskListSlotsPerThread` to 1024. [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:76-78]()
- **Task routing:** `addTask` sends a task to the queue selected by its task ID: the default ID denotes the common worker-shared list, while a nonnegative ID denotes a thread-local ring buffer. [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:131-141]()
- **Work types:** The implementation names local, affinity, and global work types as `kLocal`, `kAffinity`, and `kGlobal`. [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:111-113]()
- **Worker suspension:** `SharedThreadState` uses a lock-free atomic `SuspendedThreadsBitvec`. On systems with more workers than bits, a bit may represent multiple workers; wake-up signaling may post to all members of an ambiguous group, or post to a known worker directly. [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:115-145]()

### AsyncRT Runtime Architecture Diagram

```mermaid
graph TB
  subgraph "PublicInterface"
    WorkQueue["WorkQueue"]
    WorkItem["WorkItem"]
    TaskFunction["TaskFunction"]
    AsyncValues["AsyncValues"]
  end

  subgraph "ThreadPoolImplementation"
    ThreadPool["ThreadPoolWorkQueue"]
    SharedState["SharedThreadState"]
    SuspendedBits["SuspendedThreadsBitvec"]
    QueueState["WorkQueueState"]
    WorkType["WorkType"]
  end

  WorkQueue -->|"accepts"| WorkItem
  WorkItem -->|"stores"| TaskFunction
  WorkQueue -->|"awaits"| AsyncValues
  ThreadPool -->|"implements"| WorkQueue
  ThreadPool -->|"coordinates_with"| SharedState
  SharedState -->|"tracks_suspension_using"| SuspendedBits
  ThreadPool -->|"tracks_shutdown_using"| QueueState
  ThreadPool -->|"classifies_work_with"| WorkType
```

Sources: [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:62-67]() [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:80-110]() [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:117-162]() [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:111-157]()

---

## Synchronization Primitives

The thread-pool implementation includes `ConcurrentMPMCQueue`, `LockFreeRingBuffer`, `Semaphore`, and `SpinWaiter`, alongside atomic and thread-affinity utilities. [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:18-45]()

The suspended-worker tracking structure is an atomic `uint64_t` bit vector, with a compile-time assertion that the atomic type is always lock-free. [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:115-145]()

`Globals::getCurrentCPUDeviceInTLS()` returns a thread-local `CompactCPUDevicePtr`. The definition uses a function-local `thread_local` variable, providing per-thread storage for the current CPU-device pointer. [AsyncRT/lib/Runtime/Globals/Globals.cpp:41-45]()

Sources: [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:18-45]() [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:115-145]() [AsyncRT/lib/Runtime/Globals/Globals.cpp:41-45]()

---

## Tracing and Logging Infrastructure

### Logging System (`Support/Log`)

The logging API defines `MLOG` and severity-specific wrappers: `MLOG_DEBUG`, `MLOG_INFO`, `MLOG_WARN`, `MLOG_ERROR`, and `MLOG_FATAL`. The `MLOG_FATAL` macro logs, flushes the default logger, and aborts. [Support/include/Support/Log.h:76-87]()

`MLOG_KV` emits structured key-value records and checks the configured log level before invoking `logKV`. [Support/include/Support/Log.h:33-37]() [Support/include/Support/Log.h:89-94]()

`LogArg` stores typed values for booleans, signed and unsigned integers, floating-point values, strings, and pointers. [Support/include/Support/Log.h:113-146]() [Support/include/Support/Log.h:150-185]()

### Performance Tracing and Telemetry

`WorkQueue.h` defines `InternalProfilerEntry` and `AllWorkItemsProfilerEntry` as profiling-entry aliases in the `Trace::kAsyncRT` category. [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:69-76]()

When Tracy support is enabled at the configured profiling level, `ThreadPoolWorkQueue.cpp` includes profiling ranges and Tracy definitions. [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:29-36]() [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:85-92]()

A process-wide atomic counter in `RuntimeGlobals` supplies IDs through `getUniqueTaskIdForWorkItem()`. The counter is incremented with relaxed memory ordering, and the function is exported from the shared runtime-globals library. [AsyncRT/lib/Runtime/Globals/Globals.cpp:92-100]()

Sources: [Support/include/Support/Log.h:76-94]() [Support/include/Support/Log.h:113-185]() [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:69-76]() [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:85-92]() [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:29-36]() [AsyncRT/lib/Runtime/Globals/Globals.cpp:92-100]()

---

## Initialization and Global Context

`RuntimeGlobals` is built as a shared library, and its implementation defines runtime-global symbols including the current CPU device’s thread-local pointer, the CPU-device table singleton accessor, and the unique work-item ID counter. [AsyncRT/lib/Runtime/Globals/Globals.cpp:41-52]() [AsyncRT/lib/Runtime/Globals/Globals.cpp:92-100]() [AsyncRT/unittests/BUILD.bazel:13-28]()

`TCMallocGlobals::tc_new` and `tc_delete` wrap allocator functions. On Apple platforms, allocation uses `tc_memalign` and freeing uses `tc_free`; elsewhere, allocation uses TCMalloc’s internal functions, including the NUMA-partition variant where requested. [AsyncRT/lib/Runtime/Globals/Globals.cpp:54-83]()

The runtime-globals implementation also exports `getRuntimeGlobalsBinaryID()`, which returns `M::getBinaryID()` for the shared library. [AsyncRT/lib/Runtime/Globals/Globals.cpp:85-90]()

Sources: [AsyncRT/lib/Runtime/Globals/Globals.cpp:41-90]() [AsyncRT/lib/Runtime/Globals/Globals.cpp:92-100]() [AsyncRT/unittests/BUILD.bazel:13-28]()

---

## Code Entity Mapping Diagrams

### Concurrency Primitives and Async Runtime Entities

```mermaid
graph TD
  subgraph "ConcurrencyConcepts"
    Scheduler["Task scheduling"]
    Awaiting["Awaiting values"]
    Suspension["Worker suspension"]
  end

  subgraph "AsyncRTCodeEntities"
    WorkQueue["M::AsyncRT::WorkQueue"]
    WorkItem["M::AsyncRT::WorkItem"]
    ThreadPool["ThreadPoolWorkQueue"]
    SharedState["SharedThreadState"]
    SuspendedBits["SuspendedThreadsBitvec"]
  end

  Scheduler -->|"uses_interface"| WorkQueue
  WorkQueue -->|"accepts"| WorkItem
  WorkQueue -->|"implemented_by"| ThreadPool
  Awaiting -->|"expressed_by"| WorkQueue
  ThreadPool -->|"coordinates_with"| SharedState
  Suspension -->|"represented_by"| SuspendedBits
  SharedState -->|"contains_tracking_for"| SuspendedBits
```

Sources: [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:80-110]() [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:117-162]() [AsyncRT/lib/Runtime/ThreadPoolWorkQueue.cpp:111-145]()

### Tracing and Telemetry Subsystem

```mermaid
graph TD
  subgraph "ObservabilityConcepts"
    SeverityLogging["Severity-based logging"]
    StructuredRecords["Structured key-value records"]
    RuntimeTracing["AsyncRT work-item tracing"]
    TaskCorrelation["Work-item correlation"]
  end

  subgraph "CodeEntities"
    MLOG["MLOG and MLOG_KV"]
    LogArg["M::Log::LogArg"]
    ProfilerAliases["InternalProfilerEntry and AllWorkItemsProfilerEntry"]
    TaskID["getUniqueTaskIdForWorkItem"]
    TaskCounter["globalUniqueTaskIdCounter"]
  end

  SeverityLogging -->|"emitted_through"| MLOG
  StructuredRecords -->|"represented_by"| LogArg
  RuntimeTracing -->|"typed_as"| ProfilerAliases
  TaskCorrelation -->|"assigned_by"| TaskID
  TaskID -->|"increments"| TaskCounter
```

Sources: [Support/include/Support/Log.h:76-94]() [Support/include/Support/Log.h:113-146]() [AsyncRT/include/AsyncRT/Runtime/WorkQueue.h:69-76]() [AsyncRT/lib/Runtime/Globals/Globals.cpp:92-100]()

---

# Page: GPU Programming in Mojo

# GPU Programming in Mojo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MLRT/include/MLRT/Driver/DeviceContext/HALDeviceContext.h](MLRT/include/MLRT/Driver/DeviceContext/HALDeviceContext.h)
- [MLRT/lib/Driver/DeviceContext/HAL/HALDeviceContext.cpp](MLRT/lib/Driver/DeviceContext/HAL/HALDeviceContext.cpp)
- [MLRT/lib/Driver/DeviceContext/HAL/hal_device_context_exports.mojo](MLRT/lib/Driver/DeviceContext/HAL/hal_device_context_exports.mojo)
- [Mojo/stdlib/benchmarks/algorithm/bench_elementwise.mojo](Mojo/stdlib/benchmarks/algorithm/bench_elementwise.mojo)
- [Mojo/stdlib/std/_gpu/__init__.mojo](Mojo/stdlib/std/_gpu/__init__.mojo)
- [Mojo/stdlib/std/_gpu/host/info.mojo](Mojo/stdlib/std/_gpu/host/info.mojo)
- [Mojo/stdlib/std/_gpu/primitives/__init__.mojo](Mojo/stdlib/std/_gpu/primitives/__init__.mojo)
- [Mojo/stdlib/std/builtin/_coroutine.mojo](Mojo/stdlib/std/builtin/_coroutine.mojo)
- [Mojo/stdlib/std/runtime/_asyncrt.mojo](Mojo/stdlib/std/runtime/_asyncrt.mojo)
- [Mojo/stdlib/std/sys/__init__.mojo](Mojo/stdlib/std/sys/__init__.mojo)
- [Mojo/stdlib/std/sys/info.mojo](Mojo/stdlib/std/sys/info.mojo)
- [max/kernels/src/comm/device_collective.mojo](max/kernels/src/comm/device_collective.mojo)
- [max/kernels/src/comm/device_query.mojo](max/kernels/src/comm/device_query.mojo)
- [max/kernels/src/graph_compiler/builtin_kernels/elementwise.mojo](max/kernels/src/graph_compiler/builtin_kernels/elementwise.mojo)
- [max/kernels/src/graph_compiler/builtin_primitives/primitives.mojo](max/kernels/src/graph_compiler/builtin_primitives/primitives.mojo)
- [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo](max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo)
- [max/kernels/src/internal_utils/_cache_busting.mojo](max/kernels/src/internal_utils/_cache_busting.mojo)
- [max/kernels/src/linalg/mxfp4_dequant.mojo](max/kernels/src/linalg/mxfp4_dequant.mojo)
- [max/kernels/src/linalg/mxfp6_dequant.mojo](max/kernels/src/linalg/mxfp6_dequant.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/mha_prefill_v2.mojo](max/kernels/src/nn/attention/gpu/amd_structured/mha_prefill_v2.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/mla_prefill_v2.mojo](max/kernels/src/nn/attention/gpu/amd_structured/mla_prefill_v2.mojo)
- [max/kernels/test/buffer/test_managed_tensor_slice.mojo](max/kernels/test/buffer/test_managed_tensor_slice.mojo)
- [max/kernels/test/buffer/test_naive_matmul.mojo](max/kernels/test/buffer/test_naive_matmul.mojo)
- [max/kernels/test/buffer/test_strsv.mojo](max/kernels/test/buffer/test_strsv.mojo)
- [max/kernels/test/gpu/comm/test_blocking_driver_calls.mojo](max/kernels/test/gpu/comm/test_blocking_driver_calls.mojo)
- [max/kernels/test/gpu/comm/test_kernel_load_gate.mojo](max/kernels/test/gpu/comm/test_kernel_load_gate.mojo)
- [max/kernels/test/gpu/comm/test_kernel_load_gate_nested.mojo](max/kernels/test/gpu/comm/test_kernel_load_gate_nested.mojo)
- [max/kernels/test/gpu/compile/BUILD.bazel](max/kernels/test/gpu/compile/BUILD.bazel)
- [max/kernels/test/gpu/compile/test_amd_gfx1250_sync.mojo](max/kernels/test/gpu/compile/test_amd_gfx1250_sync.mojo)
- [max/kernels/test/gpu/compile/test_amd_gfx1250_tdm.mojo](max/kernels/test/gpu/compile/test_amd_gfx1250_tdm.mojo)
- [max/kernels/test/gpu/compile/test_amd_gfx1250_tdm_pack.mojo](max/kernels/test/gpu/compile/test_amd_gfx1250_tdm_pack.mojo)
- [max/kernels/test/gpu/compile/test_amd_gfx1250_wmma.mojo](max/kernels/test/gpu/compile/test_amd_gfx1250_wmma.mojo)
- [max/kernels/test/gpu/compile/test_fp8_cast_nvptx.mojo](max/kernels/test/gpu/compile/test_fp8_cast_nvptx.mojo)
- [max/kernels/test/gpu/compile/test_simd.mojo](max/kernels/test/gpu/compile/test_simd.mojo)
- [max/kernels/test/gpu/device_context/test_device_graph_builder.mojo](max/kernels/test/gpu/device_context/test_device_graph_builder.mojo)
- [max/kernels/test/gpu/device_context/test_dump_sass.mojo](max/kernels/test/gpu/device_context/test_dump_sass.mojo)
- [max/kernels/test/gpu/nn/test_topk_warp.mojo](max/kernels/test/gpu/nn/test_topk_warp.mojo)
- [max/kernels/test/gpu/nn/test_topk_warp_isa_amd.mojo](max/kernels/test/gpu/nn/test_topk_warp_isa_amd.mojo)
- [max/mojo/max/_driver/max_license/BUILD.bazel](max/mojo/max/_driver/max_license/BUILD.bazel)
- [max/mojo/max/_driver/max_license/device_context_dispatch/backend_names.mojo](max/mojo/max/_driver/max_license/device_context_dispatch/backend_names.mojo)
- [max/mojo/max/_driver/max_license/device_context_dispatch/graph_names.mojo](max/mojo/max/_driver/max_license/device_context_dispatch/graph_names.mojo)
- [max/mojo/max/_driver/max_license/device_context_hal/_amdgpu_hip_hal.mojo](max/mojo/max/_driver/max_license/device_context_hal/_amdgpu_hip_hal.mojo)
- [max/mojo/max/_driver/max_license/device_context_hal/_dcc_overlay.mojo](max/mojo/max/_driver/max_license/device_context_hal/_dcc_overlay.mojo)
- [max/mojo/max/_driver/max_license/device_context_hal/_nvidia_cuda_hal.mojo](max/mojo/max/_driver/max_license/device_context_hal/_nvidia_cuda_hal.mojo)
- [max/mojo/max/_driver/max_license/device_context_hal/device_context_hal.mojo](max/mojo/max/_driver/max_license/device_context_hal/device_context_hal.mojo)
- [max/mojo/max/_driver/max_license/device_context_hal/device_graph_hal.mojo](max/mojo/max/_driver/max_license/device_context_hal/device_graph_hal.mojo)
- [max/mojo/max/_plugin/_trait.mojo](max/mojo/max/_plugin/_trait.mojo)
- [max/mojo/max/algorithm/functional.mojo](max/mojo/max/algorithm/functional.mojo)
- [max/mojo/max/gpu/__init__.mojo](max/mojo/max/gpu/__init__.mojo)
- [max/mojo/max/gpu/_utils.mojo](max/mojo/max/gpu/_utils.mojo)
- [max/mojo/max/gpu/compute/__init__.mojo](max/mojo/max/gpu/compute/__init__.mojo)
- [max/mojo/max/gpu/compute/arch/mma_amd.mojo](max/mojo/max/gpu/compute/arch/mma_amd.mojo)
- [max/mojo/max/gpu/compute/arch/mma_amd_rdna.mojo](max/mojo/max/gpu/compute/arch/mma_amd_rdna.mojo)
- [max/mojo/max/gpu/compute/arch/mma_apple.mojo](max/mojo/max/gpu/compute/arch/mma_apple.mojo)
- [max/mojo/max/gpu/compute/arch/mma_nvidia.mojo](max/mojo/max/gpu/compute/arch/mma_nvidia.mojo)
- [max/mojo/max/gpu/compute/mma.mojo](max/mojo/max/gpu/compute/mma.mojo)
- [max/mojo/max/gpu/globals.mojo](max/mojo/max/gpu/globals.mojo)
- [max/mojo/max/gpu/host/__init__.mojo](max/mojo/max/gpu/host/__init__.mojo)
- [max/mojo/max/gpu/host/_legacy/__init__.mojo](max/mojo/max/gpu/host/_legacy/__init__.mojo)
- [max/mojo/max/gpu/host/_legacy/_amdgpu_hip.mojo](max/mojo/max/gpu/host/_legacy/_amdgpu_hip.mojo)
- [max/mojo/max/gpu/host/_legacy/_device_context_extras.mojo](max/mojo/max/gpu/host/_legacy/_device_context_extras.mojo)
- [max/mojo/max/gpu/host/_legacy/_device_context_metal.mojo](max/mojo/max/gpu/host/_legacy/_device_context_metal.mojo)
- [max/mojo/max/gpu/host/_legacy/_metal.mojo](max/mojo/max/gpu/host/_legacy/_metal.mojo)
- [max/mojo/max/gpu/host/_legacy/_nvidia_cuda.mojo](max/mojo/max/gpu/host/_legacy/_nvidia_cuda.mojo)
- [max/mojo/max/gpu/host/_legacy/device_context.mojo](max/mojo/max/gpu/host/_legacy/device_context.mojo)
- [max/mojo/max/gpu/host/_legacy/device_graph.mojo](max/mojo/max/gpu/host/_legacy/device_graph.mojo)
- [max/mojo/max/gpu/host/_overlay.mojo](max/mojo/max/gpu/host/_overlay.mojo)
- [max/mojo/max/gpu/host/compile.mojo](max/mojo/max/gpu/host/compile.mojo)
- [max/mojo/max/gpu/host/device_context.mojo](max/mojo/max/gpu/host/device_context.mojo)
- [max/mojo/max/gpu/host/device_graph.mojo](max/mojo/max/gpu/host/device_graph.mojo)
- [max/mojo/max/gpu/host/info.mojo](max/mojo/max/gpu/host/info.mojo)
- [max/mojo/max/gpu/host/nvidia/tma.mojo](max/mojo/max/gpu/host/nvidia/tma.mojo)
- [max/mojo/max/gpu/intrinsics.mojo](max/mojo/max/gpu/intrinsics.mojo)
- [max/mojo/max/gpu/memory/memory.mojo](max/mojo/max/gpu/memory/memory.mojo)
- [max/mojo/max/gpu/primitives/__init__.mojo](max/mojo/max/gpu/primitives/__init__.mojo)
- [max/mojo/max/gpu/primitives/grid_controls.mojo](max/mojo/max/gpu/primitives/grid_controls.mojo)
- [max/mojo/max/gpu/primitives/id.mojo](max/mojo/max/gpu/primitives/id.mojo)
- [max/mojo/max/gpu/primitives/warp.mojo](max/mojo/max/gpu/primitives/warp.mojo)
- [max/mojo/max/gpu/sync/__init__.mojo](max/mojo/max/gpu/sync/__init__.mojo)
- [max/mojo/max/gpu/sync/sync.mojo](max/mojo/max/gpu/sync/sync.mojo)
- [max/mojo/max/gpu/tdm.mojo](max/mojo/max/gpu/tdm.mojo)
- [max/mojo/max/runtime/tracing.mojo](max/mojo/max/runtime/tracing.mojo)
- [max/mojo/test/asyncrt/asyncrt_test_utils.mojo](max/mojo/test/asyncrt/asyncrt_test_utils.mojo)
- [max/mojo/test/gpu/codegen/BUILD.bazel](max/mojo/test/gpu/codegen/BUILD.bazel)
- [max/mojo/test/gpu/codegen/test_vote_match_codegen.mojo](max/mojo/test/gpu/codegen/test_vote_match_codegen.mojo)
- [max/mojo/test/gpu/host/test_device_type_encoder_target.mojo](max/mojo/test/gpu/host/test_device_type_encoder_target.mojo)
- [max/mojo/test/gpu/primitives/test_vote.mojo](max/mojo/test/gpu/primitives/test_vote.mojo)
- [max/mojo/test/gpu/target/BUILD.bazel](max/mojo/test/gpu/target/BUILD.bazel)
- [max/mojo/test/gpu/target/test_gpu_info_api.mojo](max/mojo/test/gpu/target/test_gpu_info_api.mojo)
- [max/mojo/test/gpu/target/test_target_accelerator_detection.mojo](max/mojo/test/gpu/target/test_target_accelerator_detection.mojo)
- [max/tests/integration/graph/test_device_graph_synthesis.py](max/tests/integration/graph/test_device_graph_synthesis.py)

</details>



## Purpose and Scope
This page details Mojo's GPU programming model, infrastructure libraries, and runtime APIs. It covers device management via `DeviceContext` and the hardware abstraction layer (HAL) FFI bindings [max/mojo/max/gpu/host/device_context.mojo:13-30](), [max/mojo/max/_driver/max_license/device_context_hal/device_context_hal.mojo:14-23](), device graphs [max/mojo/max/gpu/host/device_graph.mojo:13-22](), memory allocation and buffer management (`DeviceBuffer`), kernel launch semantics, target architecture specializations for NVIDIA (CUDA/PTX), AMD (HIP/ROCm), and Apple (Metal) backends, plus the pluggable target system via `MaxPlugin` and `MaxPluginHooks` [max/mojo/max/_plugin/_trait.mojo:62-83]().

---

## Device Context, HAL, and Resource Management

The `DeviceContext` struct and its underlying Hardware Abstraction Layer (HAL) C-ABI bindings form the primary Mojo interface for interacting with accelerator hardware [max/mojo/max/gpu/host/device_context.mojo:13-30](), [max/mojo/max/_driver/max_license/device_context_hal/device_context_hal.mojo:14-23](). It manages streams, execution contexts, memory allocations, and asynchronous copies across CUDA, HIP, Metal, and virtual/mock drivers.

### Key Classes and Functions
*   `DeviceContext`: Represents an active execution stream and device context on a GPU or accelerator [max/mojo/max/gpu/host/device_context.mojo:21-24]().
*   `DeviceBuffer`: Owning abstraction for contiguous device memory allocations [max/mojo/max/gpu/host/device_context.mojo:25-27]().
*   `HostBuffer`: Represents host-resident memory storage used for staging transfers [max/mojo/max/gpu/host/device_context.mojo:28-30]().
*   `DeviceStream` / `DeviceEvent`: Handles asynchronous command dispatch and inter-stream synchronization [max/mojo/max/gpu/host/device_context.mojo:42-44]().

### Resource Flow and Lifecycle
The following diagram maps the logical lifecycle of GPU resources managed by `DeviceContext` and the HAL C-ABI layer to their corresponding codebase symbols.

**GPU Resource Lifecycle and Code Entities**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CreateDeviceContext"] --> B["AllocateDeviceBuffer"]
        B --> C["CopyToDevice"]
        C --> D["CompileAndLoadKernel"]
        D --> E["EnqueueFunctionLaunch"]
        E --> F["CopyBackToHost"]
        F --> G["SynchronizeStream"]
    end

    subgraph "CodeEntitySpace"
        M1["DeviceContext.create() / MojoHAL_DeviceContext_create()"] --> M2["ctx.enqueue_create_buffer()"]
        M2 --> M3["ctx.enqueue_copy_to_device()"]
        M3 --> M4["CompilationTarget / ctx.compile_function()"]
        M4 --> M5["DeviceFunction._call_with_pack_checked()"]
        M5 --> M6["ctx.enqueue_copy_from_device()"]
        M6 --> M7["ctx.synchronize()"]
    end

    A -.-> M1
    B -.-> M2
    C -.-> M3
    D -.-> M4
    E -.-> M5
    F -.-> M6
    G -.-> M7
```
Sources: [max/mojo/max/gpu/host/device_context.mojo:21-37](), [MLRT/lib/Driver/DeviceContext/HAL/HALDeviceContext.cpp:51-83](), [MLRT/lib/Driver/DeviceContext/HAL/hal_device_context_exports.mojo:171-182]()

---

## Target Plugin Traits and Backend Abstractions

Mojo uses a pluggable target architecture system defined by target selector traits and hooks to abstract vendor-specific intrinsics, math overrides, and device capabilities without hardcoding backend logic into the core standard library [max/mojo/max/_plugin/_trait.mojo:62-83]().

### Core Plugin Components
*   `MaxPlugin`: Trait naming the `MaxPluginHooks` a backend uses for each target [max/mojo/max/_plugin/_trait.mojo:62-68]().
*   `MaxPluginHooks`: Defines compile-time hooks for target-specific MAX behavior such as `warp_size`, `barrier_fn`, `syncwarp_fn`, and elementwise dispatch [max/mojo/max/_plugin/_trait.mojo:74-118]().
*   Backend Plugins: Concrete implementations providing NVIDIA PTX/CUDA, AMD ROCm/HIP, and Apple Metal lowering rules.

### Backend Plugin Dispatch Data Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CompileStandardMathOp"] --> B["QueryCompilationTarget"]
        B --> C["SelectVendorPluginHooks"]
        C --> D["LowerToVendorIntrinsic"]
    end

    subgraph "CodeEntitySpace"
        M1["std.math.*"] --> M2["CompilationTarget.current()"]
        M2 --> M3["MaxPlugin.HookFor[target]"]
        M3 --> M4["MaxPluginHooks.shuffle_idx_fn / llvm_intrinsic"]
    end

    A -.-> M1
    B -.-> M2
    C -.-> M3
    D -.-> M4
```
Sources: [max/mojo/max/_plugin/_trait.mojo:62-83](), [Mojo/stdlib/std/sys/info.mojo:29-77]()

---

## Device Graphs and Execution Capture

To minimize host CPU launch overhead in repeated execution workloads (such as autoregressive transformer decoding), Mojo supports recording GPU operations into reusable graphs [max/mojo/max/gpu/host/device_graph.mojo:13-22]().

### Core Graph Components
*   `DeviceGraph`: Owning handle to a captured backend execution graph that can be replayed with minimal dispatch latency [max/mojo/max/gpu/host/device_graph.mojo:25-34]().
*   `DeviceGraphBuilder`: Passed into scoped capture closures to record nodes like kernel launches, copies, and memsets [max/kernels/test/gpu/device_context/test_device_graph_builder.mojo:33-40](), [max/mojo/max/gpu/host/device_graph.mojo:25-34]().
*   `DeviceGraphCache`: Caches compiled device graphs to accelerate repeated dispatch setup [max/kernels/test/gpu/device_context/test_device_graph_builder.mojo:33-40]().

### Graph Capture Data Flow
```mermaid
graph TD
    subgraph "HostThread"
        A["DeviceGraph.create(ctx, build_fn)"] --> B["DeviceGraphBuilder()"]
        B --> C["builder.add_function(...)"]
        C --> D["GraphCaptureRecording"]
    end

    subgraph "DriverAndDevice"
        D --> E["CompiledDeviceGraph"]
        E --> F["graph.replay()"]
        F --> G["LowLatencyExecution"]
    end
```
Sources: [max/mojo/max/gpu/host/device_graph.mojo:13-34](), [max/kernels/test/gpu/device_context/test_device_graph_builder.mojo:131-164]()

---

## GPU Kernel Programming Model and Primitives

Mojo kernels are standard functions dispatched to execute over a Grid-Block-Thread execution hierarchy.

### Execution Primitives and Indexing
*   **Grid and Block Dimensions**: Kernels accept grid and block dimensions specified during queue or context execution via configuration structs like `GridBlockExecutionConfig` [max/mojo/max/_driver/max_license/device_context_hal/device_context_hal.mojo:90-98]().
*   **Thread Indexing**: Built-in primitives such as `global_idx` and `lane_id` provide thread coordinates within the grid, block, and warp [max/kernels/test/gpu/device_context/test_device_graph_builder.mojo:15-16](), [max/mojo/max/_plugin/_trait.mojo:20-20]().
*   **ManagedTensorSlice**: High-level tensor abstraction passed into graph-compiler kernels, encapsulating raw pointers, strides, and metadata [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:13-26]().
*   **IOSpec**: Encodes whether a tensor argument to a graph compiler kernel is an input, output, or mutable input [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:115-131]().

### Code Entity Association: Primitives & Intrinsics
The following diagram links hardware-level execution concepts to their concrete Mojo representation.

**GPU Hardware to Mojo Code Association**
```mermaid
graph LR
    subgraph "HardwarePrimitive"
        H1["ExecutionStream"]
        H2["ThreadBlockGrid"]
        H3["WarpLane"]
        H4["SharedMemoryBuffer"]
        H5["TargetPluginHook"]
    end

    subgraph "MojoCodeEntity"
        M1["DeviceContext"]
        M2["GridBlockExecutionConfig"]
        M3["global_idx / lane_id"]
        M4["ManagedTensorSlice"]
        M5["MaxPluginHooks"]
    end

    H1 <--> M1
    H2 <--> M2
    H3 <--> M3
    H4 <--> M4
    H5 <--> M5
```
Sources: [max/mojo/max/gpu/host/device_context.mojo:13-30](), [max/mojo/max/_driver/max_license/device_context_hal/device_context_hal.mojo:90-98](), [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:13-26](), [max/mojo/max/_plugin/_trait.mojo:62-83]()

---

## Architecture Backend Support & Intrinsics

Mojo's compilation pipeline inspects target architecture flags at compile time via `CompilationTarget` to specialize code paths across different accelerator vendors [Mojo/stdlib/std/sys/info.mojo:57-62]().

| Feature | NVIDIA (CUDA) | AMD (HIP/ROCm) | Apple (Metal) |
| :--- | :--- | :--- | :--- |
| **Target Query** | `CompilationTarget` checks via plugin registration | `CompilationTarget` checks via plugin registration | `CompilationTarget` checks via plugin registration |
| **Warp Size** | 32 threads (`WARP_SIZE`) [max/mojo/max/_plugin/_trait.mojo:31-31]() | 64 threads (CDNA) / 32 (RDNA) | 32 threads (simdgroup) |
| **Hardware MMA** | Tensor Cores (Ampere, Hopper SM90, Blackwell SM100) | WMMA / MFMA (CDNA2/3/4) | Metal Matrix-Multiply |
| **Async Copy** | TMA (Hopper+) via `tma.mojo` | Direct DMA / LDS Copies | Metal Async Compute |

Sources: [Mojo/stdlib/std/sys/info.mojo:57-62](), [max/mojo/max/_plugin/_trait.mojo:31-31](), [max/mojo/max/gpu/host/nvidia/tma.mojo:1-1]()

---

# Page: Python Interoperability

# Python Interoperability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mojo/AGENTS.md](Mojo/AGENTS.md)
- [Mojo/CLAUDE.md](Mojo/CLAUDE.md)
- [Mojo/docs/compiler/manual/CompileTimeProfiling.md](Mojo/docs/compiler/manual/CompileTimeProfiling.md)
- [Mojo/docs/site/nightly-changelog.md](Mojo/docs/site/nightly-changelog.md)
- [Mojo/stdlib/std/_gpu/primitives/id.mojo](Mojo/stdlib/std/_gpu/primitives/id.mojo)
- [Mojo/stdlib/std/_plugin/__init__.mojo](Mojo/stdlib/std/_plugin/__init__.mojo)
- [Mojo/stdlib/std/_plugin/_trait.mojo](Mojo/stdlib/std/_plugin/_trait.mojo)
- [Mojo/stdlib/std/_plugin/cuda/cuda_cast.mojo](Mojo/stdlib/std/_plugin/cuda/cuda_cast.mojo)
- [Mojo/stdlib/std/_plugin/cuda/cuda_gpu_id.mojo](Mojo/stdlib/std/_plugin/cuda/cuda_gpu_id.mojo)
- [Mojo/stdlib/std/_plugin/cuda/cuda_math.mojo](Mojo/stdlib/std/_plugin/cuda/cuda_math.mojo)
- [Mojo/stdlib/std/_plugin/cuda/cuda_plugin.mojo](Mojo/stdlib/std/_plugin/cuda/cuda_plugin.mojo)
- [Mojo/stdlib/std/_plugin/hip/hip_cast.mojo](Mojo/stdlib/std/_plugin/hip/hip_cast.mojo)
- [Mojo/stdlib/std/_plugin/hip/hip_gpu_id.mojo](Mojo/stdlib/std/_plugin/hip/hip_gpu_id.mojo)
- [Mojo/stdlib/std/_plugin/hip/hip_hostcall.mojo](Mojo/stdlib/std/_plugin/hip/hip_hostcall.mojo)
- [Mojo/stdlib/std/_plugin/hip/hip_math.mojo](Mojo/stdlib/std/_plugin/hip/hip_math.mojo)
- [Mojo/stdlib/std/_plugin/hip/hip_plugin.mojo](Mojo/stdlib/std/_plugin/hip/hip_plugin.mojo)
- [Mojo/stdlib/std/_plugin/metal/metal_plugin.mojo](Mojo/stdlib/std/_plugin/metal/metal_plugin.mojo)
- [Mojo/stdlib/std/builtin/int_literal.mojo](Mojo/stdlib/std/builtin/int_literal.mojo)
- [Mojo/stdlib/std/builtin/simd_length.mojo](Mojo/stdlib/std/builtin/simd_length.mojo)
- [Mojo/stdlib/std/math/math.mojo](Mojo/stdlib/std/math/math.mojo)
- [Mojo/stdlib/std/simd.mojo](Mojo/stdlib/std/simd.mojo)
- [Mojo/stdlib/test/_plugin/test_gpu_target_plugin.mojo](Mojo/stdlib/test/_plugin/test_gpu_target_plugin.mojo)
- [Mojo/stdlib/test/builtin/BUILD.bazel](Mojo/stdlib/test/builtin/BUILD.bazel)
- [Mojo/stdlib/test/builtin/test_int.mojo](Mojo/stdlib/test/builtin/test_int.mojo)
- [Mojo/stdlib/test/builtin/test_int_literal.mojo](Mojo/stdlib/test/builtin/test_int_literal.mojo)
- [Mojo/stdlib/test/builtin/test_pow_float_exponent_compile_fail.mojo](Mojo/stdlib/test/builtin/test_pow_float_exponent_compile_fail.mojo)
- [Mojo/stdlib/test/builtin/test_pow_large_negative_exponent_abort.mojo](Mojo/stdlib/test/builtin/test_pow_large_negative_exponent_abort.mojo)
- [Mojo/stdlib/test/builtin/test_pow_negative_exponent_abort.mojo](Mojo/stdlib/test/builtin/test_pow_negative_exponent_abort.mojo)
- [Mojo/stdlib/test/builtin/test_simd.mojo](Mojo/stdlib/test/builtin/test_simd.mojo)
- [Mojo/stdlib/test/builtin/test_simd_length.mojo](Mojo/stdlib/test/builtin/test_simd_length.mojo)
- [Mojo/stdlib/test/builtin/test_simd_list_literal_compile_fail.mojo](Mojo/stdlib/test/builtin/test_simd_list_literal_compile_fail.mojo)
- [Mojo/stdlib/test/math/test_math.mojo](Mojo/stdlib/test/math/test_math.mojo)
- [bazel/lint/.rumdl.toml](bazel/lint/.rumdl.toml)
- [max/AGENTS.md](max/AGENTS.md)
- [max/examples/capi/README.md](max/examples/capi/README.md)
- [max/examples/capi/test_capi_v3.py](max/examples/capi/test_capi_v3.py)
- [max/kernels/AGENTS.md](max/kernels/AGENTS.md)
- [max/kernels/CLAUDE.md](max/kernels/CLAUDE.md)
- [max/kernels/benchmarks/gpu/linalg/bench_matmul.yaml](max/kernels/benchmarks/gpu/linalg/bench_matmul.yaml)
- [max/kernels/test/gpu/basics/test_comptime_math_cross_compile.mojo](max/kernels/test/gpu/basics/test_comptime_math_cross_compile.mojo)
- [max/kernels/test/gpu/basics/test_launch_dims.mojo](max/kernels/test/gpu/basics/test_launch_dims.mojo)
- [max/kernels/test/gpu/basics/test_metal_math.mojo](max/kernels/test/gpu/basics/test_metal_math.mojo)
- [max/kernels/test/gpu/basics/test_metal_memory.mojo](max/kernels/test/gpu/basics/test_metal_memory.mojo)
- [max/kernels/test/gpu/compile/test_compile_gcn.mojo](max/kernels/test/gpu/compile/test_compile_gcn.mojo)
- [max/python/docs/AGENTS.md](max/python/docs/AGENTS.md)
- [max/python/docs/BUILD.bazel](max/python/docs/BUILD.bazel)
- [max/python/docs/CLAUDE.md](max/python/docs/CLAUDE.md)
- [max/python/docs/README.md](max/python/docs/README.md)
- [max/python/docs/check_api_coverage.py](max/python/docs/check_api_coverage.py)
- [max/python/docs/conf.py.in](max/python/docs/conf.py.in)
- [max/python/docs/functional.rst](max/python/docs/functional.rst)
- [max/python/docs/nn.kv_cache.rst](max/python/docs/nn.kv_cache.rst)
- [max/python/docs/sphinx_ext/__init__.py](max/python/docs/sphinx_ext/__init__.py)
- [max/python/docs/sphinx_ext/docstring_sources.py](max/python/docs/sphinx_ext/docstring_sources.py)
- [max/python/docs/sphinx_ext/markdown_builder.py](max/python/docs/sphinx_ext/markdown_builder.py)
- [max/python/docs/sphinx_ext/nanobind_methods.py](max/python/docs/sphinx_ext/nanobind_methods.py)
- [max/python/docs/sphinx_ext/signatures.py](max/python/docs/sphinx_ext/signatures.py)
- [max/python/docs/sphinx_ext/source_files.py](max/python/docs/sphinx_ext/source_files.py)
- [max/python/docs/sphinx_ext/typing_xrefs.py](max/python/docs/sphinx_ext/typing_xrefs.py)
- [max/python/max/_core/__init__.pyi](max/python/max/_core/__init__.pyi)
- [max/python/max/_core/dlpack.pyi](max/python/max/_core/dlpack.pyi)
- [max/python/max/_core/metrics.pyi](max/python/max/_core/metrics.pyi)
- [max/python/max/pipelines/lib/eplb_rebalance.py](max/python/max/pipelines/lib/eplb_rebalance.py)
- [max/python/max/serve/media/generated_media.py](max/python/max/serve/media/generated_media.py)
- [max/tests/integration/graph/test_graph_copy.py](max/tests/integration/graph/test_graph_copy.py)
- [max/tests/integration/graph/test_graph_error_messages.py](max/tests/integration/graph/test_graph_error_messages.py)
- [max/tests/integration/tensor/distributed/rules/_fixtures.py](max/tests/integration/tensor/distributed/rules/_fixtures.py)
- [max/tests/tests/test_generated_dialects.py](max/tests/tests/test_generated_dialects.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

Section 2.6 describes the Python-interoperability evidence available in the codebase: Mojo’s conversion traits on `String`, `StringSpan`, and `SIMD`, tests that exercise Python-related helpers, and the generated Python API declarations in `max._core`. The codebase defines Python integration surfaces primarily through `PythonObject`, FFI bindings, and conversion traits in standard library modules. [Mojo/stdlib/std/collections/string/string.mojo:53-54]()[Mojo/stdlib/std/collections/string/string.mojo:61-76]()[Mojo/stdlib/std/collections/string/string_span.mojo:52-52]()[Mojo/stdlib/std/simd.mojo:77-82]()[max/python/max/_core/__init__.pyi:13-22]()

Sources: `Mojo/stdlib/std/collections/string/string.mojo`, `Mojo/stdlib/std/collections/string/string_span.mojo`, `Mojo/stdlib/std/simd.mojo`, `max/python/max/_core/__init__.pyi`

## Core Interop Components

The source files establish several foundational interop surfaces:

| Surface | What the codebase establishes |
|---|---|
| Mojo-to-Python conversion traits | `String` conforms to `ConvertibleFromPython` and `ConvertibleToPython`; `StringSpan` conforms to `ConvertibleToPython`. [Mojo/stdlib/std/collections/string/string.mojo:61-76]()[Mojo/stdlib/std/collections/string/string_span.mojo:97-111]() |
| SIMD Python interop | `std.simd` imports `ConvertibleToPython`, `ConvertibleFromPython`, `Python`, and `PythonObject` to enable scalar and vector interoperability with Python. [Mojo/stdlib/std/simd.mojo:77-82]() |
| Python-related test utilities | Test modules import `Python` and verification helpers such as `check_convertible_to_python` and `check_python_object`. [Mojo/stdlib/test/collections/string/test_string.mojo:23-36]() |
| MAX Python API declarations | The generated `max._core` stub re-exports modules including `graph`, `driver`, `engine`, and `mlrt`, declaring Python-facing IR wrapper types such as `Value`, `Operation`, and `Block`. [max/python/max/_core/__init__.pyi:20-64]()[max/python/max/_core/__init__.pyi:88-142]()[max/python/max/_core/__init__.pyi:156-192]() |

Sources: `Mojo/stdlib/std/collections/string/string.mojo`, `Mojo/stdlib/std/collections/string/string_span.mojo`, `Mojo/stdlib/std/simd.mojo`, `Mojo/stdlib/test/collections/string/test_string.mojo`, `max/python/max/_core/__init__.pyi`

### Data Flow Overview

The following diagram maps natural language interoperability concepts to code entities within the standard library and MAX core bindings.

Title: "Python Interoperability Conversion and Test Entities"

```mermaid
flowchart LR
    MojoString["String"] -->|"conforms to"| ConvertibleFromPython["ConvertibleFromPython"]
    MojoString -->|"conforms to"| ConvertibleToPython["ConvertibleToPython"]
    StringSpan["StringSpan"] -->|"conforms to"| ConvertibleToPython
    SIMD["SIMD"] -->|"imports"| PythonObject["PythonObject"]
    TestModule["test_string.mojo"] -->|"imports"| Python["Python"]
    TestModule -->|"imports"| CheckConv["check_convertible_to_python"]
    TestModule -->|"imports"| CheckObj["check_python_object"]
```

Sources: `Mojo/stdlib/std/collections/string/string.mojo:53-54`, `Mojo/stdlib/std/collections/string/string.mojo:61-76`, `Mojo/stdlib/std/collections/string/string_span.mojo:52-52`, `Mojo/stdlib/std/collections/string/string_span.mojo:97-111`, `Mojo/stdlib/std/simd.mojo:77-82`, `Mojo/stdlib/test/collections/string/test_string.mojo:23-36`

## PythonObject and CPython Bindings

Mojo components import `PythonObject` from `std.python` to interface directly with CPython runtime objects [Mojo/stdlib/std/collections/string/string.mojo:53-54]()[Mojo/stdlib/std/simd.mojo:81-81](). The `std.python` module supplies essential conversion traits like `ConvertibleFromPython` and `ConvertibleToPython` [Mojo/stdlib/std/collections/string/string.mojo:53-54]()[Mojo/stdlib/std/simd.mojo:77-82]().

### Conversion Surface Summary

| Mojo Type | Declared Python Conversion Conformance | Source Reference |
|---|---|---|
| `String` | `ConvertibleFromPython`, `ConvertibleToPython` | [Mojo/stdlib/std/collections/string/string.mojo:61-76]() |
| `StringSpan` | `ConvertibleToPython` | [Mojo/stdlib/std/collections/string/string_span.mojo:97-111]() |

Title: "Python and Mojo Type Mapping Architecture"

```mermaid
flowchart LR
    NaturalPythonToMojo["Python-to-Mojo Conversion"] -->|"implemented by"| StringType["String"]
    StringType -->|"declares"| ConvFromPy["ConvertibleFromPython"]
    NaturalMojoToPython["Mojo-to-Python Conversion"] -->|"implemented by"| StringType
    NaturalMojoToPython -->|"implemented by"| SpanType["StringSpan"]
    StringType -->|"declares"| ConvToPy["ConvertibleToPython"]
    SpanType -->|"declares"| ConvToPy
    PyObj["PythonObject"] -.->|"imported in"| SimdModule["simd.mojo"]
    PyMod["Python"] -.->|"imported in"| TestString["test_string.mojo"]
```

Sources: `Mojo/stdlib/std/collections/string/string.mojo:53-54`, `Mojo/stdlib/std/collections/string/string.mojo:61-76`, `Mojo/stdlib/std/collections/string/string_span.mojo:52-53`, `Mojo/stdlib/std/collections/string/string_span.mojo:97-111`, `Mojo/stdlib/std/simd.mojo:77-82`, `Mojo/stdlib/test/collections/string/test_string.mojo:23-23`

## Authoring Python Extension Modules

The generated `max._core` stub exposes re-exported modules (`graph`, `driver`, `engine`, `mlrt`) and declarations for Python-facing IR wrapper types [max/python/max/_core/__init__.pyi:13-22](). These classes provide seamless integration between Python callers and internal MLIR / MAX abstractions.

Title: "MAX Python API Wrapper Architecture"

```mermaid
flowchart TD
    PythonCore["max._core"] -->|"re-exports"| GraphModule["graph"]
    PythonCore -->|"re-exports"| DriverModule["driver"]
    PythonCore -->|"re-exports"| EngineModule["engine"]
    PythonCore -->|"re-exports"| MlirModule["mlir"]
    PythonCore -->|"declares class"| ValueClass["Value"]
    PythonCore -->|"declares class"| OperationClass["Operation"]
    PythonCore -->|"declares class"| BlockClass["Block"]
    ValueClass -->|"wraps via"| FromCmlirValue["_from_cmlir"]
    OperationClass -->|"wraps via"| FromCmlirOp["_from_cmlir"]
    BlockClass -->|"wraps via"| FromCmlirBlock["_from_cmlir"]
```

Sources: `max/python/max/_core/__init__.pyi:13-22`, `max/python/max/_core/__init__.pyi:24-64`, `max/python/max/_core/__init__.pyi:88-142`, `max/python/max/_core/__init__.pyi:156-192`

### Python-Facing IR Wrappers

- **`Value`**: Declares `_from_cmlir`, `type`, `owner`, and `num_uses` [max/python/max/_core/__init__.pyi:100-114]().
- **`Block`**: Declares `_from_cmlir`, iteration protocols, indexing, arguments, and parent operation access [max/python/max/_core/__init__.pyi:124-142]().
- **`Operation`**: Declares `_from_cmlir`, context access, operands, results, regions, verification, and cloning methods [max/python/max/_core/__init__.pyi:156-192]().

Sources: `max/python/max/_core/__init__.pyi`

## FFI and Type Aliases

The generated `max._core` stub exposes `_CAPIPtr` properties across core IR wrapper classes including `Attribute`, `Type`, `Value`, `Block`, and `Operation` [max/python/max/_core/__init__.pyi:67-96](). These handles allow safe interoperation with underlying C API structures while maintaining memory safety boundaries in Mojo.

Sources: `max/python/max/_core/__init__.pyi`, `Mojo/stdlib/std/collections/string/string.mojo`, `Mojo/stdlib/std/collections/string/string_span.mojo`, `Mojo/stdlib/std/simd.mojo`

---

# Page: Mojo Compiler (KGEN) Internals

# Mojo Compiler (KGEN) Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mojo/include/Mojo/HLCFDialect/HLCFDialect.td](Mojo/include/Mojo/HLCFDialect/HLCFDialect.td)
- [Mojo/include/Mojo/HLCFDialect/HLCFOps.td](Mojo/include/Mojo/HLCFDialect/HLCFOps.td)
- [Mojo/include/Mojo/KGENDialect/KGENTypes.h](Mojo/include/Mojo/KGENDialect/KGENTypes.h)
- [Mojo/include/Mojo/MojoParser/ASTDecl.h](Mojo/include/Mojo/MojoParser/ASTDecl.h)
- [Mojo/include/Mojo/MojoParser/DeclResolver.h](Mojo/include/Mojo/MojoParser/DeclResolver.h)
- [Mojo/include/Mojo/MojoParser/ModuleLoader.h](Mojo/include/Mojo/MojoParser/ModuleLoader.h)
- [Mojo/include/Mojo/MojoParser/SharedState.h](Mojo/include/Mojo/MojoParser/SharedState.h)
- [Mojo/include/Mojo/ToolCommon/ElaborationStats.h](Mojo/include/Mojo/ToolCommon/ElaborationStats.h)
- [Mojo/lib/Compiler/Pipeline/Pipeline.cpp](Mojo/lib/Compiler/Pipeline/Pipeline.cpp)
- [Mojo/lib/Elaborator/ElaborationStats.cpp](Mojo/lib/Elaborator/ElaborationStats.cpp)
- [Mojo/lib/Elaborator/Elaborator.cpp](Mojo/lib/Elaborator/Elaborator.cpp)
- [Mojo/lib/Elaborator/Elaborator.h](Mojo/lib/Elaborator/Elaborator.h)
- [Mojo/lib/Elaborator/ElaboratorHelper.cpp](Mojo/lib/Elaborator/ElaboratorHelper.cpp)
- [Mojo/lib/Elaborator/ElaboratorHelper.h](Mojo/lib/Elaborator/ElaboratorHelper.h)
- [Mojo/lib/Elaborator/IREvaluator.cpp](Mojo/lib/Elaborator/IREvaluator.cpp)
- [Mojo/lib/Elaborator/IREvaluatorContext.cpp](Mojo/lib/Elaborator/IREvaluatorContext.cpp)
- [Mojo/lib/Elaborator/IREvaluatorContext.h](Mojo/lib/Elaborator/IREvaluatorContext.h)
- [Mojo/lib/Elaborator/ParametricElaborator.cpp](Mojo/lib/Elaborator/ParametricElaborator.cpp)
- [Mojo/lib/Elaborator/ParametricIREvaluator.cpp](Mojo/lib/Elaborator/ParametricIREvaluator.cpp)
- [Mojo/lib/HLCFDialect/HLCFOps.cpp](Mojo/lib/HLCFDialect/HLCFOps.cpp)
- [Mojo/lib/HLCFDialect/HLCFOpsCanonicalizers.cpp](Mojo/lib/HLCFDialect/HLCFOpsCanonicalizers.cpp)
- [Mojo/lib/LowerLIT/CheckLifetimes.cpp](Mojo/lib/LowerLIT/CheckLifetimes.cpp)
- [Mojo/lib/LowerLIT/LowerSemanticCF.cpp](Mojo/lib/LowerLIT/LowerSemanticCF.cpp)
- [Mojo/lib/MojoParser/ASTDecl.cpp](Mojo/lib/MojoParser/ASTDecl.cpp)
- [Mojo/lib/MojoParser/ClosureEmitter.cpp](Mojo/lib/MojoParser/ClosureEmitter.cpp)
- [Mojo/lib/MojoParser/ClosureEmitter.h](Mojo/lib/MojoParser/ClosureEmitter.h)
- [Mojo/lib/MojoParser/DeclResolution.cpp](Mojo/lib/MojoParser/DeclResolution.cpp)
- [Mojo/lib/MojoParser/DeclResolver.cpp](Mojo/lib/MojoParser/DeclResolver.cpp)
- [Mojo/lib/MojoParser/EntryPoint.cpp](Mojo/lib/MojoParser/EntryPoint.cpp)
- [Mojo/lib/MojoParser/ExprConversions.cpp](Mojo/lib/MojoParser/ExprConversions.cpp)
- [Mojo/lib/MojoParser/ExprNodes.cpp](Mojo/lib/MojoParser/ExprNodes.cpp)
- [Mojo/lib/MojoParser/IREmitter.cpp](Mojo/lib/MojoParser/IREmitter.cpp)
- [Mojo/lib/MojoParser/IREmitter.h](Mojo/lib/MojoParser/IREmitter.h)
- [Mojo/lib/MojoParser/ModuleLoader.cpp](Mojo/lib/MojoParser/ModuleLoader.cpp)
- [Mojo/lib/MojoParser/ModuleStore.h](Mojo/lib/MojoParser/ModuleStore.h)
- [Mojo/lib/MojoParser/MojoUtils.cpp](Mojo/lib/MojoParser/MojoUtils.cpp)
- [Mojo/lib/MojoParser/MojoUtils.h](Mojo/lib/MojoParser/MojoUtils.h)
- [Mojo/lib/MojoParser/SharedState.cpp](Mojo/lib/MojoParser/SharedState.cpp)
- [Mojo/lib/MojoParser/Signatures.cpp](Mojo/lib/MojoParser/Signatures.cpp)
- [Mojo/lib/MojoParser/StructEmitter.cpp](Mojo/lib/MojoParser/StructEmitter.cpp)
- [Mojo/lib/MojoParser/StructEmitter.h](Mojo/lib/MojoParser/StructEmitter.h)
- [Mojo/lib/MojoParser/Traits.cpp](Mojo/lib/MojoParser/Traits.cpp)
- [Mojo/test/kgen/hlcf-ir/hlcf-canonicalize.mlir](Mojo/test/kgen/hlcf-ir/hlcf-canonicalize.mlir)
- [Mojo/test/kgen/hlcf-ir/hlcf-errors.mlir](Mojo/test/kgen/hlcf-ir/hlcf-errors.mlir)
- [Mojo/test/kgen/hlcf-ir/hlcf-ops.mlir](Mojo/test/kgen/hlcf-ir/hlcf-ops.mlir)
- [Mojo/test/kgen/kgen-dialect/verify-parameters.mlir](Mojo/test/kgen/kgen-dialect/verify-parameters.mlir)
- [Mojo/test/kgen/kgen-elaborate/elaborate-deferred.mlir](Mojo/test/kgen/kgen-elaborate/elaborate-deferred.mlir)
- [Mojo/test/kgen/kgen-elaborate/elaborate-extension.mlir](Mojo/test/kgen/kgen-elaborate/elaborate-extension.mlir)
- [Mojo/test/kgen/kgen-elaborate/elaborate-stats.mlir](Mojo/test/kgen/kgen-elaborate/elaborate-stats.mlir)
- [Mojo/test/kgen/kgen-elaborate/elaborate.mlir](Mojo/test/kgen/kgen-elaborate/elaborate.mlir)
- [Mojo/test/kgen/kgen-elaborate/issue1144.mlir](Mojo/test/kgen/kgen-elaborate/issue1144.mlir)
- [Mojo/test/kgen/lower-lit/lower-semantic-cf-errors.mlir](Mojo/test/kgen/lower-lit/lower-semantic-cf-errors.mlir)
- [Mojo/test/kgen/lower-lit/lower-semantic-cf.mlir](Mojo/test/kgen/lower-lit/lower-semantic-cf.mlir)
- [Mojo/test/kgen/transforms/mem-2-reg.mlir](Mojo/test/kgen/transforms/mem-2-reg.mlir)
- [Mojo/test/kgen/transforms/parametric-inline.mlir](Mojo/test/kgen/transforms/parametric-inline.mlir)
- [Mojo/test/mojo-integration/closure_imm_arg_to_var_param_field.mojo](Mojo/test/mojo-integration/closure_imm_arg_to_var_param_field.mojo)
- [Mojo/test/mojo-integration/name-mangling/elaborate.mlir](Mojo/test/mojo-integration/name-mangling/elaborate.mlir)
- [Mojo/test/mojo-integration/unified_closure_fn_to_extension.mojo](Mojo/test/mojo-integration/unified_closure_fn_to_extension.mojo)
- [Mojo/test/mojo-integration/unified_closure_param_trait.mojo](Mojo/test/mojo-integration/unified_closure_param_trait.mojo)
- [Mojo/test/mojo-parser/closures/unified_closures_parametric_trait.mojo](Mojo/test/mojo-parser/closures/unified_closures_parametric_trait.mojo)
- [Mojo/test/mojo-parser/decls/fn_def_decls_errors.mojo](Mojo/test/mojo-parser/decls/fn_def_decls_errors.mojo)
- [Mojo/test/mojo-parser/decls/mutually_recursive_special_members.mojo](Mojo/test/mojo-parser/decls/mutually_recursive_special_members.mojo)
- [Mojo/test/mojo-parser/decls/struct_conditional_trait_conformance_errors.mojo](Mojo/test/mojo-parser/decls/struct_conditional_trait_conformance_errors.mojo)
- [Mojo/test/mojo-parser/exprs/ternary_type_refinement.mojo](Mojo/test/mojo-parser/exprs/ternary_type_refinement.mojo)
- [Mojo/test/mojo-parser/import/import_fn_scope_no_leak.mojo](Mojo/test/mojo-parser/import/import_fn_scope_no_leak.mojo)
- [Mojo/test/mojo-parser/ownership/ownership_cf.mojo](Mojo/test/mojo-parser/ownership/ownership_cf.mojo)
- [Mojo/test/mojo-parser/statements/comptime_if.mojo](Mojo/test/mojo-parser/statements/comptime_if.mojo)
- [Mojo/test/mojo-tool/build/elaboration_stats.mojo](Mojo/test/mojo-tool/build/elaboration_stats.mojo)
- [Mojo/test/mojo-tool/build/functions_in_module_escaped_name.mojo](Mojo/test/mojo-tool/build/functions_in_module_escaped_name.mojo)

</details>



This page provides a high-level technical overview of the Mojo compiler implementation, referred to within the codebase as **KGEN**. The compiler is built on top of the LLVM/MLIR framework and manages the entire lifecycle of Mojo code, from source parsing to machine code generation. 

As a parent page, this section outlines the core compiler architecture and data flow, linking to detailed child pages for front-end analysis, middle-end dialects, and back-end lowering.

Sources: [Mojo/lib/MojoParser/ExprNodes.cpp:1-30](), [Mojo/lib/MojoParser/DeclResolver.cpp:60-105]()

---

## Compiler Architecture Overview

The KGEN compiler pipeline is organized into distinct phases that transform Mojo source code into executable artifacts, bridging compile-time metaprogramming with high-performance imperative lowering.

### 1. Front-End: Parser & Semantic Analysis
The front-end converts Mojo source files into an Abstract Syntax Tree (AST) and subsequently into initial MLIR representations via `IREmitter` [Mojo/lib/MojoParser/IREmitter.h:121-150](). This phase encompasses lexical analysis, declaration resolution through `DeclResolver` [Mojo/lib/MojoParser/DeclResolver.cpp:96-107](), and name binding or type checking managed across `ASTDecl` scopes [Mojo/include/Mojo/MojoParser/ASTDecl.h:55-85]().
*   **Key Components**: `ParserBase`, `DeclResolver`, and `IREmitter`.
*   For detailed information on AST building, overloads, declaration binding, and diagnostics, see [Parser & Semantic Analysis (Decl Resolution, Overloads, Types)](#2.7.1).

Sources: [Mojo/lib/MojoParser/DeclResolver.cpp:96-107](), [Mojo/lib/MojoParser/IREmitter.h:121-150](), [Mojo/include/Mojo/MojoParser/ASTDecl.h:55-85]()

### 2. The MLIR Dialect Stack & Middle-End
Mojo utilizes a tiered stack of MLIR dialects to represent code at varying levels of abstraction:
*   **LIT**: Language Independent Type dialect, representing high-level Mojo constructs before lowering.
*   **KGEN**: The core dialect (`KGENDialect`) representing Mojo's fundamental execution model, generators, and argument conventions (`owned`, `mut`, `ref`).
*   **POP / HLCF**: Portable Operations and High-Level Control Flow dialects managing structured control flow and closures.
*   For detailed breakdowns of operation definitions, folding, canonicalization, and optimization passes, see [IR Dialects & Middle-End Passes (LIT, KGEN, POP, CO, HLCF)](#2.7.2).

Sources: [Mojo/lib/MojoParser/ExprNodes.cpp:38-52](), [Mojo/lib/MojoParser/DeclResolver.cpp:30-45]()

### 3. Elaboration and Specialization
The **Elaborator** handles compile-time metaprogramming by specializing parametric templates into concrete code structures.
*   **Parameter Evaluation**: Uses `IREvaluator` and `ParametricElaborator` to evaluate compile-time expressions asynchronously within an `ExpansionGraph` [Mojo/lib/Elaborator/Elaborator.cpp:68-110]().
*   For details on AOT/JIT pipelines, LLVM lowering, debugging metadata, and developer CLIs, see [Elaboration, Lowering & Tooling (AOT/JIT, LLVM, LSP, Debugger)](#2.7.3).

Sources: [Mojo/lib/Elaborator/Elaborator.cpp:68-110]()

### 4. Back-End: Lowering to LLVM
Once code is specialized and optimized at the MLIR level, `KGENCompiler` lowers it through target adapters into LLVM IR and machine code.
*   **Stubs and Codegen**: Root compilation at parametric instantiations generates assembly stubs and coordinates target lowering [Mojo/lib/Elaborator/Elaborator.cpp:68-110]().
*   **Targets**: Manages code generation for CPU, `NVPTX` (NVIDIA), and `AMDGPU` (AMD) targets.

Sources: [Mojo/lib/Elaborator/Elaborator.cpp:68-110]()

---

## System Data Flow

Diagram: Compiler Pipeline and Code Entities
```mermaid
graph TD
    MojoSource["MojoSourceCode"] --> ParserBase["ParserBase"]
    ParserBase --> DeclResolver["DeclResolver"]
    DeclResolver --> IREmitter["IREmitter"]
    IREmitter --> LITDialect["LITDialect"]
    LITDialect --> ParametricElaborator["ParametricElaborator"]
    ParametricElaborator --> HLCFDialect["HLCFDialect"]
```
Sources: [Mojo/lib/MojoParser/DeclResolver.cpp:96-107](), [Mojo/lib/MojoParser/IREmitter.h:121-150](), [Mojo/lib/Elaborator/Elaborator.cpp:68-110]()

---

## Key Compiler Entities

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `ExprNode` | Base class for all expression nodes in the AST. | [Mojo/lib/MojoParser/ExprNodes.cpp:14-35]() |
| `DeclResolver` | Manages declaration parsing, scopes, and name binding. | [Mojo/lib/MojoParser/DeclResolver.cpp:96-128]() |
| `IREmitter` | Main helper for expression and statement IR emission. | [Mojo/lib/MojoParser/IREmitter.h:121-150]() |
| `ASTDecl` | AST representation for declarations and nested lexical scopes. | [Mojo/include/Mojo/MojoParser/ASTDecl.h:55-85]() |
| `Elaborator` | Specializes parametric generators and constructs expansion graphs. | [Mojo/lib/Elaborator/Elaborator.cpp:68-110]() |

Sources: [Mojo/lib/MojoParser/ExprNodes.cpp:14-35](), [Mojo/lib/MojoParser/DeclResolver.cpp:96-128](), [Mojo/lib/MojoParser/IREmitter.h:121-150](), [Mojo/include/Mojo/MojoParser/ASTDecl.h:55-85](), [Mojo/lib/Elaborator/Elaborator.cpp:68-110]()

---

## Developer Tooling

Diagram: Developer Tooling and Front-End Components
```mermaid
graph LR
    CLI["MojoCLI"] --> ParserBase["ParserBase"]
    ParserBase --> DeclResolver["DeclResolver"]
    DeclResolver --> SharedState["SharedState"]
    SharedState --> BytecodeResolutionReferenceWalker["BytecodeResolutionReferenceWalker"]
```
Sources: [Mojo/lib/MojoParser/SharedState.cpp:85-125]()

---

## Child Pages

For deep technical details, explore the child pages:
- [Parser & Semantic Analysis (Decl Resolution, Overloads, Types)](#2.7.1) — Detailed front-end pipeline, AST building, pattern matching, declaration resolution, and overload resolution.
- [IR Dialects & Middle-End Passes (LIT, KGEN, POP, CO, HLCF)](#2.7.2) — Operation definitions, folding, canonicalization, closure outlining, and optimization passes.
- [Elaboration, Lowering & Tooling (AOT/JIT, LLVM, LSP, Debugger)](#2.7.3) — Parametric elaboration, LLVM lowering pipelines, debug info lowering, object emission, and developer tools.

Sources: [Mojo/lib/MojoParser/DeclResolver.cpp:96-128](), [Mojo/lib/MojoParser/SharedState.cpp:85-125]()

---

# Page: Parser & Semantic Analysis (Decl Resolution, Overloads, Types)

# Parser & Semantic Analysis (Decl Resolution, Overloads, Types)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mojo/include/Mojo/LITDialect/LITAttrs.h](Mojo/include/Mojo/LITDialect/LITAttrs.h)
- [Mojo/include/Mojo/MojoParser/ASTDecl.h](Mojo/include/Mojo/MojoParser/ASTDecl.h)
- [Mojo/include/Mojo/MojoParser/ASTType.h](Mojo/include/Mojo/MojoParser/ASTType.h)
- [Mojo/include/Mojo/MojoParser/DeclResolver.h](Mojo/include/Mojo/MojoParser/DeclResolver.h)
- [Mojo/include/Mojo/MojoParser/ExprNode.h](Mojo/include/Mojo/MojoParser/ExprNode.h)
- [Mojo/include/Mojo/MojoParser/ModuleLoader.h](Mojo/include/Mojo/MojoParser/ModuleLoader.h)
- [Mojo/include/Mojo/MojoParser/SharedState.h](Mojo/include/Mojo/MojoParser/SharedState.h)
- [Mojo/lib/LITDialect/LITAttrs.cpp](Mojo/lib/LITDialect/LITAttrs.cpp)
- [Mojo/lib/MojoParser/ASTDecl.cpp](Mojo/lib/MojoParser/ASTDecl.cpp)
- [Mojo/lib/MojoParser/ASTPrinter.cpp](Mojo/lib/MojoParser/ASTPrinter.cpp)
- [Mojo/lib/MojoParser/ASTType.cpp](Mojo/lib/MojoParser/ASTType.cpp)
- [Mojo/lib/MojoParser/ClosureEmitter.cpp](Mojo/lib/MojoParser/ClosureEmitter.cpp)
- [Mojo/lib/MojoParser/ClosureEmitter.h](Mojo/lib/MojoParser/ClosureEmitter.h)
- [Mojo/lib/MojoParser/DLValues.cpp](Mojo/lib/MojoParser/DLValues.cpp)
- [Mojo/lib/MojoParser/DLValues.h](Mojo/lib/MojoParser/DLValues.h)
- [Mojo/lib/MojoParser/DeclResolution.cpp](Mojo/lib/MojoParser/DeclResolution.cpp)
- [Mojo/lib/MojoParser/DeclResolver.cpp](Mojo/lib/MojoParser/DeclResolver.cpp)
- [Mojo/lib/MojoParser/EntryPoint.cpp](Mojo/lib/MojoParser/EntryPoint.cpp)
- [Mojo/lib/MojoParser/ExprConversions.cpp](Mojo/lib/MojoParser/ExprConversions.cpp)
- [Mojo/lib/MojoParser/ExprNodePrinters.cpp](Mojo/lib/MojoParser/ExprNodePrinters.cpp)
- [Mojo/lib/MojoParser/ExprNodes.cpp](Mojo/lib/MojoParser/ExprNodes.cpp)
- [Mojo/lib/MojoParser/ExprNodes.h](Mojo/lib/MojoParser/ExprNodes.h)
- [Mojo/lib/MojoParser/ExprPatterns.cpp](Mojo/lib/MojoParser/ExprPatterns.cpp)
- [Mojo/lib/MojoParser/ExprPatterns.h](Mojo/lib/MojoParser/ExprPatterns.h)
- [Mojo/lib/MojoParser/IREmitter.cpp](Mojo/lib/MojoParser/IREmitter.cpp)
- [Mojo/lib/MojoParser/IREmitter.h](Mojo/lib/MojoParser/IREmitter.h)
- [Mojo/lib/MojoParser/IRValues.cpp](Mojo/lib/MojoParser/IRValues.cpp)
- [Mojo/lib/MojoParser/ModuleLoader.cpp](Mojo/lib/MojoParser/ModuleLoader.cpp)
- [Mojo/lib/MojoParser/ModuleStore.h](Mojo/lib/MojoParser/ModuleStore.h)
- [Mojo/lib/MojoParser/MojoUtils.cpp](Mojo/lib/MojoParser/MojoUtils.cpp)
- [Mojo/lib/MojoParser/MojoUtils.h](Mojo/lib/MojoParser/MojoUtils.h)
- [Mojo/lib/MojoParser/OverloadFitness.cpp](Mojo/lib/MojoParser/OverloadFitness.cpp)
- [Mojo/lib/MojoParser/OverloadSet.cpp](Mojo/lib/MojoParser/OverloadSet.cpp)
- [Mojo/lib/MojoParser/OverloadSet.h](Mojo/lib/MojoParser/OverloadSet.h)
- [Mojo/lib/MojoParser/ParamBindings.cpp](Mojo/lib/MojoParser/ParamBindings.cpp)
- [Mojo/lib/MojoParser/ParamBindings.h](Mojo/lib/MojoParser/ParamBindings.h)
- [Mojo/lib/MojoParser/ParamInf.cpp](Mojo/lib/MojoParser/ParamInf.cpp)
- [Mojo/lib/MojoParser/ParamMatcher.cpp](Mojo/lib/MojoParser/ParamMatcher.cpp)
- [Mojo/lib/MojoParser/ParamMatcher.h](Mojo/lib/MojoParser/ParamMatcher.h)
- [Mojo/lib/MojoParser/ParserStmts.cpp](Mojo/lib/MojoParser/ParserStmts.cpp)
- [Mojo/lib/MojoParser/SharedState.cpp](Mojo/lib/MojoParser/SharedState.cpp)
- [Mojo/lib/MojoParser/Signatures.cpp](Mojo/lib/MojoParser/Signatures.cpp)
- [Mojo/lib/MojoParser/StructEmitter.cpp](Mojo/lib/MojoParser/StructEmitter.cpp)
- [Mojo/lib/MojoParser/StructEmitter.h](Mojo/lib/MojoParser/StructEmitter.h)
- [Mojo/lib/MojoParser/Traits.cpp](Mojo/lib/MojoParser/Traits.cpp)
- [Mojo/proposals/enums.md](Mojo/proposals/enums.md)
- [Mojo/proposals/pattern-matching.md](Mojo/proposals/pattern-matching.md)
- [Mojo/stdlib/std/memory/address_space.mojo](Mojo/stdlib/std/memory/address_space.mojo)
- [Mojo/stdlib/std/testing/suite.mojo](Mojo/stdlib/std/testing/suite.mojo)
- [Mojo/test/mojo-integration/pattern_matching.mojo](Mojo/test/mojo-integration/pattern_matching.mojo)
- [Mojo/test/mojo-integration/unified_closure_fn_to_extension.mojo](Mojo/test/mojo-integration/unified_closure_fn_to_extension.mojo)
- [Mojo/test/mojo-integration/unified_closure_param_trait.mojo](Mojo/test/mojo-integration/unified_closure_param_trait.mojo)
- [Mojo/test/mojo-parser/closures/unified_closures_parametric_trait.mojo](Mojo/test/mojo-parser/closures/unified_closures_parametric_trait.mojo)
- [Mojo/test/mojo-parser/decls/fn_def_decls_errors.mojo](Mojo/test/mojo-parser/decls/fn_def_decls_errors.mojo)
- [Mojo/test/mojo-parser/decls/mutually_recursive_special_members.mojo](Mojo/test/mojo-parser/decls/mutually_recursive_special_members.mojo)
- [Mojo/test/mojo-parser/decls/struct_conditional_trait_conformance_errors.mojo](Mojo/test/mojo-parser/decls/struct_conditional_trait_conformance_errors.mojo)
- [Mojo/test/mojo-parser/exprs/expressions_errors.mojo](Mojo/test/mojo-parser/exprs/expressions_errors.mojo)
- [Mojo/test/mojo-parser/exprs/getitem_setitem_emission.mojo](Mojo/test/mojo-parser/exprs/getitem_setitem_emission.mojo)
- [Mojo/test/mojo-parser/exprs/getitem_setitem_emission_errors.mojo](Mojo/test/mojo-parser/exprs/getitem_setitem_emission_errors.mojo)
- [Mojo/test/mojo-parser/exprs/list_exprs.mojo](Mojo/test/mojo-parser/exprs/list_exprs.mojo)
- [Mojo/test/mojo-parser/exprs/transfer_into_borrowed_arg_fixit.mojo](Mojo/test/mojo-parser/exprs/transfer_into_borrowed_arg_fixit.mojo)
- [Mojo/test/mojo-parser/implicit_conversion_dependent_param_type.mojo](Mojo/test/mojo-parser/implicit_conversion_dependent_param_type.mojo)
- [Mojo/test/mojo-parser/import/import_fn_scope_no_leak.mojo](Mojo/test/mojo-parser/import/import_fn_scope_no_leak.mojo)
- [Mojo/test/mojo-parser/statements/match.mojo](Mojo/test/mojo-parser/statements/match.mojo)
- [Mojo/test/mojo-parser/statements/match_diags.mojo](Mojo/test/mojo-parser/statements/match_diags.mojo)
- [Mojo/test/test-packages/std/builtin/stubs.mojo](Mojo/test/test-packages/std/builtin/stubs.mojo)

</details>



This page documents the Mojo front-end pipeline, which transforms source code into a semantically verified Abstract Syntax Tree (AST) and subsequently into the **LIT (Lightning)** MLIR dialect. The pipeline encompasses declaration resolution, type checking, overload resolution, parameter inference, closure emission, pattern matching, and diagnostic reporting.

---

## 1. Pipeline Overview & AST Building

The Mojo front-end follows a multi-phase compilation model to support circular references, forward references, and lazy name binding. The process is orchestrated by `DeclResolver` [Mojo/lib/MojoParser/DeclResolution.cpp:63-78]() and `IREmitter` [Mojo/lib/MojoParser/IREmitter.cpp:138-147]().

1.  **Parsing & AST Building**: `ParserBase` consumes tokens from the `Lexer` and constructs `ExprNode` objects for expressions and `ASTDecl` objects for declarations [Mojo/lib/MojoParser/ParserStmts.cpp:68-98]().
2.  **Declaration Resolution**: `DeclResolver` binds names to scopes and resolves signatures lazily [Mojo/lib/MojoParser/DeclResolution.cpp:63-124]().
3.  **Semantic Analysis**: `IREmitter` performs type checking, implicit conversions, overload ranking, and parameter binding [Mojo/lib/MojoParser/IREmitter.cpp:138-147]().
4.  **IR Emission**: The final front-end step lowers the AST into LIT dialect operations such as `LIT::FnOp`, `LIT::CallOp`, and control flow operators [Mojo/lib/MojoParser/ClosureEmitter.cpp:108-161]().

### Data Flow: Source to LIT IR

The following diagram bridges natural language source concepts to specific code entities and output MLIR targets within the compiler codebase.

**Diagram: Front-end Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Source["Mojo Source Code"]
        DocStr["Docstrings"]
        Decor["@decorators"]
        MatchStmt["match statement"]
    end

    subgraph "Code Entity Space"
        ParserBase["ParserBase"]
        ASTNode["ExprNode / ASTDecl"]
        DeclResolver["DeclResolver"]
        IREmitter["IREmitter"]
        SharedState["SharedState"]
        ClosureEmitter["ClosureEmitter"]
        PatternMatchBuilder["PatternMatchBuilder"]
    end

    subgraph "MLIR Target Space"
        FnOp["LIT::FnOp"]
        CallOp["LIT::CallOp"]
        StructDeclOp["LIT::StructDeclOp"]
        DocStringAttr["LIT::DocStringAttr"]
        HLCFMatchOp["HLCF::MatchOp"]
    end

    Source --> ParserBase
    ParserBase --> ASTNode
    ASTNode --> DeclResolver
    DeclResolver --> SharedState
    SharedState --> IREmitter
    IREmitter --> FnOp
    IREmitter --> CallOp
    ASTNode -- "Closure Analysis" --> ClosureEmitter
    DocStr --> DocStringAttr
    MatchStmt --> PatternMatchBuilder
    PatternMatchBuilder --> HLCFMatchOp
```
Sources: [Mojo/lib/MojoParser/DeclResolution.cpp:14-40](), [Mojo/lib/MojoParser/ClosureEmitter.cpp:18-29](), [Mojo/lib/MojoParser/ExprPatterns.cpp:44-52]()

---

## 2. Declaration Resolution

Declarations in Mojo (modules, structs, functions, aliases) are represented by subclasses of `ASTDecl` [Mojo/include/Mojo/MojoParser/ASTDecl.h:63-83]() and resolved lazily via `DeclResolver` [Mojo/lib/MojoParser/DeclResolution.cpp:63-78]().

### Resolution Phases and Kinds
A declaration transitions through explicit resolution states managed by virtual methods on `ASTDecl` [Mojo/include/Mojo/MojoParser/ASTDecl.h:85-97]():
*   **Signature Resolution**: `ASTDecl::resolveSignature` parses and validates parameter lists and return types before name binding [Mojo/include/Mojo/MojoParser/ASTDecl.h:86-90]().
*   **Body Resolution**: `ASTDecl::resolveBody` lowers statements and inner declarations into MLIR blocks and operations [Mojo/include/Mojo/MojoParser/ASTDecl.h:92-96]().

### Decorator Support
Decorators are categorized into signature or body decorators [Mojo/lib/MojoParser/DeclResolution.cpp:110-123]():
*   **Signature Decorators**: Applied during signature resolution before binding [Mojo/lib/MojoParser/DeclResolution.cpp:110-123]().
*   **Body Decorators**: Deferred until body resolution completes via `SharedState` [Mojo/lib/MojoParser/DeclResolution.cpp:110-123]().
*   The `ParserBase::parseDecorators` function parses decorator expressions, enforces indentation rules, and diagnoses syntax errors [Mojo/lib/MojoParser/ParserStmts.cpp:146-186]().

Sources: [Mojo/lib/MojoParser/DeclResolution.cpp:63-140](), [Mojo/include/Mojo/MojoParser/ASTDecl.h:63-96](), [Mojo/lib/MojoParser/ParserStmts.cpp:146-186]()

---

## 3. Type System, Signatures, and Refinement

Mojo's type system is encapsulated by `ASTType` and primitive MLIR types, heavily utilizing `RefType` (`!lit.ref`) to manage memory locations, lifetimes, and mutability.

### Reference Types and Origin Analysis
`RefType` tracks the underlying element type along with an `origin` attribute used for lifetime checking and borrow semantics [Mojo/lib/MojoParser/IREmitter.cpp:66-78](). 
*   `IREmitter::extractOriginOf` inspects expressions to extract origin specifiers and address spaces [Mojo/lib/MojoParser/Signatures.cpp:107-117]().
*   `maybeApplyTypeRefinement` performs store-time type refinement on finalized `VarDeclOp` operations, updating placeholder reference shapes once the store emission reveals the final storage type [Mojo/lib/MojoParser/IREmitter.cpp:63-64]().

Sources: [Mojo/lib/MojoParser/IREmitter.cpp:63-131](), [Mojo/lib/MojoParser/Signatures.cpp:107-117]()

---

## 4. Closure and Method Promotion

Nested functions capturing local variables from enclosing scopes are processed through a dedicated closure pipeline implemented in `ClosureEmitter` [Mojo/lib/MojoParser/ClosureEmitter.cpp:73-76]().

### Closure Emission
*   **Storage Structs**: `emitInitializerCall` instantiates the captured state storage struct, creating a `VarDeclOp` and invoking its constructor [Mojo/lib/MojoParser/ClosureEmitter.cpp:88-107]().
*   **Forwarding Calls**: `emitForwardingCall` generates synthetic forwarding shims to route arguments with proper conventions (`ByRefResult`, `OwnedMem`, variadic packs `*args`, `**kwargs`) [Mojo/lib/MojoParser/ClosureEmitter.cpp:109-161]().

**Diagram: Closure Transformation Flow**
```mermaid
flowchart TD
    Nested["Nested Function (Capturing)"] --> Analysis["ClosureEmitter::collectClosureExternalRefs"]
    Analysis --> Struct["Create Storage Struct (emitInitializerCall)"]
    Struct --> Lift["liftClosureIntoMethod"]
    Lift --> Wrap["createClosureTrait"]
    Wrap --> Emit["emitClosure"]
    Emit --> Result["LIT IR (Struct + Method)"]
```
Sources: [Mojo/lib/MojoParser/ClosureEmitter.cpp:73-161]()

---

## 5. Pattern Matching and Diagnostics

Pattern matching (`match`/`case`) is lowered through `PatternMatchBuilder` into access paths and check lists [Mojo/lib/MojoParser/ExprPatterns.cpp:48-52]().

### Pattern Matching Architecture
*   `PatternPath`: Represents an access path into the match subject (e.g., tuple element `$[index]`, struct field `$.fieldName`) [Mojo/lib/MojoParser/ExprPatterns.cpp:86-116]().
*   `PatternCommand`: Represents individual match actions, such as equality checks (`Equal`), enum tag checks (`EnumTag`), list length checks (`ListLength`), or binding declarations (`Bind`) [Mojo/lib/MojoParser/ExprPatterns.cpp:124-196]().
*   **Diagnostics**: The compiler reports exhaustiveness warnings, unreachable arms, and ownership/copy violations for non-copyable types (`SomeLinearType`) when bindings require implicit copies across guarded or alternative paths [Mojo/test/mojo-parser/statements/match_diags.mojo:30-36]().

**Diagram: Pattern Matching Pipeline**
```mermaid
graph TD
    SourceCode["Mojo Source: match statement"] --> ParserBase["ParserBase::parseStmt"]
    ParserBase --> MatchStmtNode["MatchStmtNode (AST)"]
    MatchStmtNode --> PatternMatchBuilder["PatternMatchBuilder::buildCheckList"]
    PatternMatchBuilder --> PatternCommands["List of PatternCommand"]
    PatternCommands --> IREmitter["IREmitter (lowers commands)"]
    IREmitter --> HLCFMatchOp["HLCF::MatchOp / HLCF::IfOp"]
    HLCFMatchOp --> LITOps["LIT::CallOp, LIT::VarDeclOp"]

    subgraph PatternCommand Details
        PatternCommands -- "PatternPath" --> PatternPathDetails["PatternPath"]
        PatternCommands -- "PatternDeclKind" --> PatternDeclKindDetails["PatternDeclKind"]
    end
```
Sources: [Mojo/lib/MojoParser/ExprPatterns.cpp:48-206](), [Mojo/test/mojo-parser/statements/match.mojo:39-99](), [Mojo/test/mojo-parser/statements/match_diags.mojo:30-58]()

---

# Page: IR Dialects & Middle-End Passes (LIT, KGEN, POP, CO, HLCF)

# IR Dialects & Middle-End Passes (LIT, KGEN, POP, CO, HLCF)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mojo/include/Mojo/HLCFDialect/HLCFDialect.td](Mojo/include/Mojo/HLCFDialect/HLCFDialect.td)
- [Mojo/include/Mojo/HLCFDialect/HLCFOps.td](Mojo/include/Mojo/HLCFDialect/HLCFOps.td)
- [Mojo/include/Mojo/KGENDialect/CompilerCaches.h](Mojo/include/Mojo/KGENDialect/CompilerCaches.h)
- [Mojo/include/Mojo/KGENDialect/KGENAttrs.h](Mojo/include/Mojo/KGENDialect/KGENAttrs.h)
- [Mojo/include/Mojo/KGENDialect/KGENParameters.h](Mojo/include/Mojo/KGENDialect/KGENParameters.h)
- [Mojo/include/Mojo/KGENDialect/KGENTypes.h](Mojo/include/Mojo/KGENDialect/KGENTypes.h)
- [Mojo/include/Mojo/KGENDialect/ParameterEvaluator.h](Mojo/include/Mojo/KGENDialect/ParameterEvaluator.h)
- [Mojo/include/Mojo/ToolCommon/ElaborationStats.h](Mojo/include/Mojo/ToolCommon/ElaborationStats.h)
- [Mojo/lib/Compiler/Pipeline/Pipeline.cpp](Mojo/lib/Compiler/Pipeline/Pipeline.cpp)
- [Mojo/lib/Elaborator/ElaborationStats.cpp](Mojo/lib/Elaborator/ElaborationStats.cpp)
- [Mojo/lib/Elaborator/Elaborator.cpp](Mojo/lib/Elaborator/Elaborator.cpp)
- [Mojo/lib/Elaborator/Elaborator.h](Mojo/lib/Elaborator/Elaborator.h)
- [Mojo/lib/Elaborator/ElaboratorHelper.cpp](Mojo/lib/Elaborator/ElaboratorHelper.cpp)
- [Mojo/lib/Elaborator/ElaboratorHelper.h](Mojo/lib/Elaborator/ElaboratorHelper.h)
- [Mojo/lib/Elaborator/IREvaluator.cpp](Mojo/lib/Elaborator/IREvaluator.cpp)
- [Mojo/lib/Elaborator/IREvaluatorContext.cpp](Mojo/lib/Elaborator/IREvaluatorContext.cpp)
- [Mojo/lib/Elaborator/IREvaluatorContext.h](Mojo/lib/Elaborator/IREvaluatorContext.h)
- [Mojo/lib/Elaborator/ParametricElaborator.cpp](Mojo/lib/Elaborator/ParametricElaborator.cpp)
- [Mojo/lib/Elaborator/ParametricIREvaluator.cpp](Mojo/lib/Elaborator/ParametricIREvaluator.cpp)
- [Mojo/lib/HLCFDialect/HLCFOps.cpp](Mojo/lib/HLCFDialect/HLCFOps.cpp)
- [Mojo/lib/HLCFDialect/HLCFOpsCanonicalizers.cpp](Mojo/lib/HLCFDialect/HLCFOpsCanonicalizers.cpp)
- [Mojo/lib/KGENDialect/KGENAttrs.cpp](Mojo/lib/KGENDialect/KGENAttrs.cpp)
- [Mojo/lib/KGENDialect/KGENParameters.cpp](Mojo/lib/KGENDialect/KGENParameters.cpp)
- [Mojo/lib/KGENDialect/ParameterEvaluator.cpp](Mojo/lib/KGENDialect/ParameterEvaluator.cpp)
- [Mojo/lib/LITDialect/OriginTrackable.cpp](Mojo/lib/LITDialect/OriginTrackable.cpp)
- [Mojo/lib/LowerLIT/CheckLifetimes.cpp](Mojo/lib/LowerLIT/CheckLifetimes.cpp)
- [Mojo/lib/LowerLIT/LowerSemanticCF.cpp](Mojo/lib/LowerLIT/LowerSemanticCF.cpp)
- [Mojo/lib/MojoParser/InferenceState.cpp](Mojo/lib/MojoParser/InferenceState.cpp)
- [Mojo/lib/MojoParser/InferenceState.h](Mojo/lib/MojoParser/InferenceState.h)
- [Mojo/lib/MojoParser/ParamInf.h](Mojo/lib/MojoParser/ParamInf.h)
- [Mojo/lib/MojoParser/SpecializeInf.cpp](Mojo/lib/MojoParser/SpecializeInf.cpp)
- [Mojo/lib/MojoParser/Traits.h](Mojo/lib/MojoParser/Traits.h)
- [Mojo/lib/Transforms/LowerClosures.cpp](Mojo/lib/Transforms/LowerClosures.cpp)
- [Mojo/lib/Transforms/RemoveUnusedParams.cpp](Mojo/lib/Transforms/RemoveUnusedParams.cpp)
- [Mojo/test/kgen/hlcf-ir/hlcf-canonicalize.mlir](Mojo/test/kgen/hlcf-ir/hlcf-canonicalize.mlir)
- [Mojo/test/kgen/hlcf-ir/hlcf-errors.mlir](Mojo/test/kgen/hlcf-ir/hlcf-errors.mlir)
- [Mojo/test/kgen/hlcf-ir/hlcf-ops.mlir](Mojo/test/kgen/hlcf-ir/hlcf-ops.mlir)
- [Mojo/test/kgen/kgen-dialect/kgen-param-exprs.mlir](Mojo/test/kgen/kgen-dialect/kgen-param-exprs.mlir)
- [Mojo/test/kgen/kgen-dialect/kgen-verify-errors.mlir](Mojo/test/kgen/kgen-dialect/kgen-verify-errors.mlir)
- [Mojo/test/kgen/kgen-dialect/verify-parameters.mlir](Mojo/test/kgen/kgen-dialect/verify-parameters.mlir)
- [Mojo/test/kgen/kgen-elaborate/elaborate-deferred.mlir](Mojo/test/kgen/kgen-elaborate/elaborate-deferred.mlir)
- [Mojo/test/kgen/kgen-elaborate/elaborate-extension.mlir](Mojo/test/kgen/kgen-elaborate/elaborate-extension.mlir)
- [Mojo/test/kgen/kgen-elaborate/elaborate-stats.mlir](Mojo/test/kgen/kgen-elaborate/elaborate-stats.mlir)
- [Mojo/test/kgen/kgen-elaborate/elaborate.mlir](Mojo/test/kgen/kgen-elaborate/elaborate.mlir)
- [Mojo/test/kgen/kgen-elaborate/issue1144.mlir](Mojo/test/kgen/kgen-elaborate/issue1144.mlir)
- [Mojo/test/kgen/lower-lit/lower-semantic-cf-errors.mlir](Mojo/test/kgen/lower-lit/lower-semantic-cf-errors.mlir)
- [Mojo/test/kgen/lower-lit/lower-semantic-cf.mlir](Mojo/test/kgen/lower-lit/lower-semantic-cf.mlir)
- [Mojo/test/kgen/pop-to-llvm/constants.mlir](Mojo/test/kgen/pop-to-llvm/constants.mlir)
- [Mojo/test/kgen/transforms/mem-2-reg.mlir](Mojo/test/kgen/transforms/mem-2-reg.mlir)
- [Mojo/test/kgen/transforms/parametric-inline.mlir](Mojo/test/kgen/transforms/parametric-inline.mlir)
- [Mojo/test/kgen/transforms/reorder-param-decls.mlir](Mojo/test/kgen/transforms/reorder-param-decls.mlir)
- [Mojo/test/mojo-integration/closure_imm_arg_to_var_param_field.mojo](Mojo/test/mojo-integration/closure_imm_arg_to_var_param_field.mojo)
- [Mojo/test/mojo-integration/name-mangling/elaborate.mlir](Mojo/test/mojo-integration/name-mangling/elaborate.mlir)
- [Mojo/test/mojo-integration/variadic_pack_concat.mojo](Mojo/test/mojo-integration/variadic_pack_concat.mojo)
- [Mojo/test/mojo-parser/decls/fn_def_decls.mojo](Mojo/test/mojo-parser/decls/fn_def_decls.mojo)
- [Mojo/test/mojo-parser/decls/pack_errors.mojo](Mojo/test/mojo-parser/decls/pack_errors.mojo)
- [Mojo/test/mojo-parser/decls/pack_forward_local.mojo](Mojo/test/mojo-parser/decls/pack_forward_local.mojo)
- [Mojo/test/mojo-parser/decls/where_integer_equality.mojo](Mojo/test/mojo-parser/decls/where_integer_equality.mojo)
- [Mojo/test/mojo-parser/exprs/generator_type.mojo](Mojo/test/mojo-parser/exprs/generator_type.mojo)
- [Mojo/test/mojo-parser/exprs/ternary_type_refinement.mojo](Mojo/test/mojo-parser/exprs/ternary_type_refinement.mojo)
- [Mojo/test/mojo-parser/marking_defaulted_trait_methods.mojo](Mojo/test/mojo-parser/marking_defaulted_trait_methods.mojo)
- [Mojo/test/mojo-parser/ownership/ownership_cf.mojo](Mojo/test/mojo-parser/ownership/ownership_cf.mojo)
- [Mojo/test/mojo-parser/param_uses_shared_type_dag.mojo](Mojo/test/mojo-parser/param_uses_shared_type_dag.mojo)
- [Mojo/test/mojo-parser/resolved_full_signature.mojo](Mojo/test/mojo-parser/resolved_full_signature.mojo)
- [Mojo/test/mojo-parser/statements/comptime_if.mojo](Mojo/test/mojo-parser/statements/comptime_if.mojo)
- [Mojo/test/mojo-tool/build/elaboration_stats.mojo](Mojo/test/mojo-tool/build/elaboration_stats.mojo)
- [Mojo/test/mojo-tool/build/functions_in_module_escaped_name.mojo](Mojo/test/mojo-tool/build/functions_in_module_escaped_name.mojo)
- [Mojo/unittests/kgen-dialect/CompilerCachesTest.cpp](Mojo/unittests/kgen-dialect/CompilerCachesTest.cpp)

</details>



## Purpose and Scope

This page details the Mojo compiler’s MLIR dialects and middle-end infrastructure: KGEN type/attribute definitions and parameter evaluation, HLCF structured control flow and canonicalization, LIT semantic control flow lowering, value lifetime checking and destructor insertion, and middle-end optimization passes (including SROA, Mem2Reg, canonicalization, and CSE) invoked during elaboration [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:14-30](), [Mojo/lib/LowerLIT/CheckLifetimes.cpp:14-17](), [Mojo/lib/Elaborator/Elaborator.cpp:88-100]().

Sources: [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:14-30](), [Mojo/lib/LowerLIT/CheckLifetimes.cpp:14-17](), [Mojo/lib/Elaborator/Elaborator.cpp:88-100]()

---

## Dialect Hierarchy and Roles

The Mojo compiler dialect stack manages source-level abstractions down to structured intermediate representations before lowering to LLVM IR. The primary middle-end dialects include LIT (source semantics and statements), KGEN (parametric types, attributes, and generators), HLCF (high-level control flow), POP (primitive operations and builtin casts), and CO (closures/coroutines).

| Dialect | Role & Implementation Summary | Key Code References |
|---|---|---|
| **LIT** | Captures source-level operations, statements, loops, and try/except/finally blocks prior to semantic control-flow lowering. | [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:48-83]() |
| **KGEN** | Manages parametric types (`SIMDType`, `StructType`, `PointerType`), attributes, parameter expressions, and generator instantiation. | [Mojo/lib/KGENDialect/KGENAttrs.cpp:72-99](), [Mojo/lib/KGENDialect/ParameterEvaluator.cpp:39-105]() |
| **HLCF** | High-level control flow (`hlcf.for`, `hlcf.if`, `hlcf.loop`) with canonicalization patterns, range checks, and structured loop/branch representations. | [Mojo/include/Mojo/HLCFDialect/HLCFOps.td:36-50](), [Mojo/lib/HLCFDialect/HLCFOpsCanonicalizers.cpp:31-61]() |
| **POP** | Handles primitive operator casts between builtin types and KGEN types (`pop.cast_from_builtin`, `pop.cast_to_builtin`). | [Mojo/test/kgen/kgen-elaborate/elaborate.mlir:136-159]() |
| **CO** | Manages closure outlining and coroutine/capture structures (referenced in middle-end lowering passes). | [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:23-30]() |

Sources: [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:23-30](), [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:48-83](), [Mojo/include/Mojo/HLCFDialect/HLCFOps.td:36-50](), [Mojo/lib/KGENDialect/KGENAttrs.cpp:72-99](), [Mojo/test/kgen/kgen-elaborate/elaborate.mlir:136-159]()

### Data Flow and Lowering Pipeline

The following diagram maps high-level compiler concepts to specific code entities in the dialect and middle-end layers.

**Compiler Concepts Mapped to Dialect Entities**
```mermaid
graph LR
    SourceSemantics["Source Semantics"] --> LitFunction["LIT::FnOp"]
    LitFunction --> LoweringPass["LowerSemanticCF"]
    LoweringPass --> StructuredCF["HLCF::IfOp / HLCF::ForOp"]
    StructuredCF --> Canonicalizers["HLCFOpsCanonicalizers"]
    ParametricTypes["KGEN Parametric Types"] --> TypeReg["KGENDialect::registerTypes"]
    ParametricAttrs["KGEN Attributes"] --> AttrReg["KGENDialect::registerAttributes"]
    LifetimeChecks["Lifetime / Destructors"] --> CheckLifetimes["CheckLifetimes.cpp"]
    Optimizations["Mid-End Optimization Passes"] --> PassMgr["PassManager (SROA, Mem2Reg, CSE)"]
```
Sources: [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:48-83](), [Mojo/lib/HLCFDialect/HLCFOpsCanonicalizers.cpp:31-61](), [Mojo/lib/KGENDialect/KGENAttrs.cpp:72-99](), [Mojo/lib/LowerLIT/CheckLifetimes.cpp:14-17](), [Mojo/lib/Elaborator/Elaborator.cpp:88-100]()

Sources: [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:48-83](), [Mojo/lib/HLCFDialect/HLCFOpsCanonicalizers.cpp:31-61](), [Mojo/lib/KGENDialect/KGENAttrs.cpp:72-99](), [Mojo/lib/LowerLIT/CheckLifetimes.cpp:14-17](), [Mojo/lib/Elaborator/Elaborator.cpp:88-100]()

---

## KGEN Dialect & Parametric Meta-Programming

KGEN provides the core meta-programming infrastructure for Mojo. It defines parameter expressions, type generators, and compile-time evaluation mechanisms.

### Attribute and Type Registration

`KGENDialect::registerAttributes` registers compound parameter attributes—such as `ParamOperatorAttr`, `QuoteAttr`, and `ParamListAttr`—which enable deduplicated printing and parametric transformations [Mojo/lib/KGENDialect/KGENAttrs.cpp:76-99]().

```cpp
void KGENDialect::registerAttributes() {
  addAttributes<
#define GET_ATTRDEF_LIST
#include "Mojo/KGENDialect/KGENAttrs.cpp.inc"
      >();
  registerNonTrivialParamAttrs<
      ParamOperatorAttr, ParamIdenticalAttr, BindParamsAttr,
      CastFromBuiltinAttr, CastToBuiltinAttr, TypeConformsToTraitAttr,
      UpcastAttr, DowncastAttr, ExtensionAttr, QuoteAttr, GeneratorAttr,
      FuncPtrBitcastAttr, GetWitnessAttr, ParamListReduceAttr,
      ParamListTabulateAttr, ParamListSizeAttr, ParamListGetAttr,
      ParamListConcatAttr, GetTypeNameAttr, GetBaseTypeNameAttr, ...>();
}
```
*Cited from [Mojo/lib/KGENDialect/KGENAttrs.cpp:76-99]()*

### Deferred Types and Parameter Evaluation

During elaboration, parameter expressions are evaluated via `ParameterEvaluationContext`. Deferred types (`!kgen.deferred_type`) are dynamically concretized by evaluating component attributes and re-parsing the resulting MLIR type string [Mojo/lib/KGENDialect/ParameterEvaluator.cpp:39-105]().

Sources: [Mojo/lib/KGENDialect/KGENAttrs.cpp:76-99](), [Mojo/lib/KGENDialect/ParameterEvaluator.cpp:39-105]()

---

## Middle-End Optimization Passes & Verification

### HLCF Dialect & Canonicalization

HLCF operations implement control flow with structured regions. `HLCFParentOp` declares control-flow and interpreter interfaces, while `HLCFTerminatorOp` defines terminators like `hlcf.yield`, `hlcf.break`, and `hlcf.continue` [Mojo/include/Mojo/HLCFDialect/HLCFOps.td:36-50]().

Canonicalization helpers (such as `replaceOpWithRegion`) inline single-block regions, wire `YieldOp` results to parent operations, or prune dead code following unconditional terminators [Mojo/lib/HLCFDialect/HLCFOpsCanonicalizers.cpp:31-61]().

```cpp
static void replaceOpWithRegion(PatternRewriter &rewriter, Operation *op,
                                Region &region, ValueRange blockArgs = {}) {
  Block *block = &region.front();
  Operation *terminator = block->getTerminator();
  rewriter.inlineBlockBefore(block, op, blockArgs);
  if (isa<YieldOp>(terminator)) {
    rewriter.replaceOp(op, terminator->getOperands());
    rewriter.eraseOp(terminator);
  } else {
    eraseOpsAfter(rewriter, op);
    rewriter.eraseOp(op);
  }
}
```
*Cited from [Mojo/lib/HLCFDialect/HLCFOpsCanonicalizers.cpp:42-59]()*

Sources: [Mojo/include/Mojo/HLCFDialect/HLCFOps.td:36-50](), [Mojo/lib/HLCFDialect/HLCFOpsCanonicalizers.cpp:31-61]()

### Semantic Control-Flow Lowering (`LowerSemanticCF`)

The `LowerSemanticCF` pass performs a depth-first traversal of the function region tree to convert source-level semantic control flow (such as `lit.break`) into structured HLCF terminators while diagnosing unreachable code and managing loop contexts [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:48-83]().

Sources: [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:48-83]()

### Lifetime Checking & Destructor Insertion

The lifetime check pass (`CheckLifetimes.cpp`) verifies value lifetime invariants—ensuring variables are defined before use—and automatically inserts destructors for implicitly destroyed values, utilizing data structures like `RaiseSetEntry` and `MatchSetEntry` to track control-flow exits across exceptions and matches [Mojo/lib/LowerLIT/CheckLifetimes.cpp:14-17](), [Mojo/lib/LowerLIT/CheckLifetimes.cpp:57-96]().

Sources: [Mojo/lib/LowerLIT/CheckLifetimes.cpp:14-17](), [Mojo/lib/LowerLIT/CheckLifetimes.cpp:57-96]()

### Optimization Pipeline During Elaboration

When compiling or elaborating functions (even under `-O0` modes), the compiler applies an initial sequence of middle-end optimization passes to clean up intermediate IR: canonicalization, SROA (Scalar Replacement of Aggregates), Mem2Reg, and Common Subexpression Elimination (CSE) [Mojo/lib/Elaborator/Elaborator.cpp:88-100]().

```cpp
    if (optimize) {
      clone = func.clone();
      func = *clone;
      mlir::PassManager mgr(clone->getContext());
      mgr.enableVerifier(false);
      mgr.addPass(createCanonicalizer());
      mgr.addPass(createSROA());
      mgr.addPass(createMem2Reg());
      mgr.addPass(createCanonicalizer());
      mgr.addPass(mlir::createCSEPass());
      (void)mgr.run(*clone);
    }
```
*Cited from [Mojo/lib/Elaborator/Elaborator.cpp:88-100]()*

Sources: [Mojo/lib/Elaborator/Elaborator.cpp:88-100]()

---

# Page: Elaboration, Lowering & Tooling (AOT/JIT, LLVM, LSP, Debugger)

# Elaboration, Lowering & Tooling (AOT/JIT, LLVM, LSP, Debugger)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mojo/include/Mojo/HLCFDialect/HLCFDialect.td](Mojo/include/Mojo/HLCFDialect/HLCFDialect.td)
- [Mojo/include/Mojo/HLCFDialect/HLCFOps.td](Mojo/include/Mojo/HLCFDialect/HLCFOps.td)
- [Mojo/include/Mojo/KGENDialect/KGENTypes.h](Mojo/include/Mojo/KGENDialect/KGENTypes.h)
- [Mojo/include/Mojo/ToolCommon/ElaborationStats.h](Mojo/include/Mojo/ToolCommon/ElaborationStats.h)
- [Mojo/lib/Compiler/ObjectCompiler/Target/max_license/Metal/LLVM/Transforms/MetalVerifier.cpp](Mojo/lib/Compiler/ObjectCompiler/Target/max_license/Metal/LLVM/Transforms/MetalVerifier.cpp)
- [Mojo/lib/Compiler/Pipeline/Pipeline.cpp](Mojo/lib/Compiler/Pipeline/Pipeline.cpp)
- [Mojo/lib/Elaborator/ElaborationStats.cpp](Mojo/lib/Elaborator/ElaborationStats.cpp)
- [Mojo/lib/Elaborator/Elaborator.cpp](Mojo/lib/Elaborator/Elaborator.cpp)
- [Mojo/lib/Elaborator/Elaborator.h](Mojo/lib/Elaborator/Elaborator.h)
- [Mojo/lib/Elaborator/ElaboratorHelper.cpp](Mojo/lib/Elaborator/ElaboratorHelper.cpp)
- [Mojo/lib/Elaborator/ElaboratorHelper.h](Mojo/lib/Elaborator/ElaboratorHelper.h)
- [Mojo/lib/Elaborator/IREvaluator.cpp](Mojo/lib/Elaborator/IREvaluator.cpp)
- [Mojo/lib/Elaborator/IREvaluatorContext.cpp](Mojo/lib/Elaborator/IREvaluatorContext.cpp)
- [Mojo/lib/Elaborator/IREvaluatorContext.h](Mojo/lib/Elaborator/IREvaluatorContext.h)
- [Mojo/lib/Elaborator/ParametricElaborator.cpp](Mojo/lib/Elaborator/ParametricElaborator.cpp)
- [Mojo/lib/Elaborator/ParametricIREvaluator.cpp](Mojo/lib/Elaborator/ParametricIREvaluator.cpp)
- [Mojo/lib/HLCFDialect/HLCFOps.cpp](Mojo/lib/HLCFDialect/HLCFOps.cpp)
- [Mojo/lib/HLCFDialect/HLCFOpsCanonicalizers.cpp](Mojo/lib/HLCFDialect/HLCFOpsCanonicalizers.cpp)
- [Mojo/lib/LowerLIT/CheckLifetimes.cpp](Mojo/lib/LowerLIT/CheckLifetimes.cpp)
- [Mojo/lib/LowerLIT/LowerSemanticCF.cpp](Mojo/lib/LowerLIT/LowerSemanticCF.cpp)
- [Mojo/test/kgen/hlcf-ir/hlcf-canonicalize.mlir](Mojo/test/kgen/hlcf-ir/hlcf-canonicalize.mlir)
- [Mojo/test/kgen/hlcf-ir/hlcf-errors.mlir](Mojo/test/kgen/hlcf-ir/hlcf-errors.mlir)
- [Mojo/test/kgen/hlcf-ir/hlcf-ops.mlir](Mojo/test/kgen/hlcf-ir/hlcf-ops.mlir)
- [Mojo/test/kgen/kgen-dialect/verify-parameters.mlir](Mojo/test/kgen/kgen-dialect/verify-parameters.mlir)
- [Mojo/test/kgen/kgen-elaborate/elaborate-deferred.mlir](Mojo/test/kgen/kgen-elaborate/elaborate-deferred.mlir)
- [Mojo/test/kgen/kgen-elaborate/elaborate-extension.mlir](Mojo/test/kgen/kgen-elaborate/elaborate-extension.mlir)
- [Mojo/test/kgen/kgen-elaborate/elaborate-stats.mlir](Mojo/test/kgen/kgen-elaborate/elaborate-stats.mlir)
- [Mojo/test/kgen/kgen-elaborate/elaborate.mlir](Mojo/test/kgen/kgen-elaborate/elaborate.mlir)
- [Mojo/test/kgen/kgen-elaborate/issue1144.mlir](Mojo/test/kgen/kgen-elaborate/issue1144.mlir)
- [Mojo/test/kgen/kgen-tool/kgen-llvm-opt/max_license/metal_verifier.ll](Mojo/test/kgen/kgen-tool/kgen-llvm-opt/max_license/metal_verifier.ll)
- [Mojo/test/kgen/lower-lit/lower-semantic-cf-errors.mlir](Mojo/test/kgen/lower-lit/lower-semantic-cf-errors.mlir)
- [Mojo/test/kgen/lower-lit/lower-semantic-cf.mlir](Mojo/test/kgen/lower-lit/lower-semantic-cf.mlir)
- [Mojo/test/kgen/transforms/mem-2-reg.mlir](Mojo/test/kgen/transforms/mem-2-reg.mlir)
- [Mojo/test/kgen/transforms/parametric-inline.mlir](Mojo/test/kgen/transforms/parametric-inline.mlir)
- [Mojo/test/mojo-integration/closure_imm_arg_to_var_param_field.mojo](Mojo/test/mojo-integration/closure_imm_arg_to_var_param_field.mojo)
- [Mojo/test/mojo-integration/max_license/metal_inline_debug.mojo](Mojo/test/mojo-integration/max_license/metal_inline_debug.mojo)
- [Mojo/test/mojo-integration/name-mangling/elaborate.mlir](Mojo/test/mojo-integration/name-mangling/elaborate.mlir)
- [Mojo/test/mojo-parser/exprs/ternary_type_refinement.mojo](Mojo/test/mojo-parser/exprs/ternary_type_refinement.mojo)
- [Mojo/test/mojo-parser/ownership/ownership_cf.mojo](Mojo/test/mojo-parser/ownership/ownership_cf.mojo)
- [Mojo/test/mojo-parser/statements/comptime_if.mojo](Mojo/test/mojo-parser/statements/comptime_if.mojo)
- [Mojo/test/mojo-tool/build/elaboration_stats.mojo](Mojo/test/mojo-tool/build/elaboration_stats.mojo)
- [Mojo/test/mojo-tool/build/functions_in_module_escaped_name.mojo](Mojo/test/mojo-tool/build/functions_in_module_escaped_name.mojo)
- [Support/include/Support/DebugInfoDialect/DebugInfoToLLVM/DebugInfoToLLVM.td](Support/include/Support/DebugInfoDialect/DebugInfoToLLVM/DebugInfoToLLVM.td)
- [Support/include/Support/DebugInfoDialect/IR/DebugInfoAttrs.td](Support/include/Support/DebugInfoDialect/IR/DebugInfoAttrs.td)
- [Support/include/Support/DebugInfoDialect/IR/DebugInfoDialectBytecode.td](Support/include/Support/DebugInfoDialect/IR/DebugInfoDialectBytecode.td)
- [Support/include/Support/DebugInfoDialect/IR/DebugInfoOps.td](Support/include/Support/DebugInfoDialect/IR/DebugInfoOps.td)
- [Support/include/Support/DebugInfoDialect/IR/DebugInfoTypes.td](Support/include/Support/DebugInfoDialect/IR/DebugInfoTypes.td)
- [Support/include/Support/DebugInfoDialect/Transforms/Conversion.h](Support/include/Support/DebugInfoDialect/Transforms/Conversion.h)
- [Support/lib/DebugInfoDialect/DebugInfoToLLVM/DebugInfoToLLVM.cpp](Support/lib/DebugInfoDialect/DebugInfoToLLVM/DebugInfoToLLVM.cpp)
- [Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/AMDGPUAdapter.cpp](Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/AMDGPUAdapter.cpp)
- [Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/AMDGPUAdapter.h](Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/AMDGPUAdapter.h)
- [Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/MetalAdapter.cpp](Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/MetalAdapter.cpp)
- [Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/MetalAdapter.h](Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/MetalAdapter.h)
- [Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/NVPTXAdapter.cpp](Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/NVPTXAdapter.cpp)
- [Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/NVPTXAdapter.h](Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/NVPTXAdapter.h)
- [Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/TargetAdapter.cpp](Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/TargetAdapter.cpp)
- [Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/TargetAdapter.h](Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/TargetAdapter.h)
- [Support/lib/DebugInfoDialect/IR/DebugInfoDialect.cpp](Support/lib/DebugInfoDialect/IR/DebugInfoDialect.cpp)
- [Support/lib/DebugInfoDialect/Transforms/Conversion.cpp](Support/lib/DebugInfoDialect/Transforms/Conversion.cpp)
- [Support/test/debuginfo/DebugInfoToLLVM/NVPTX/op-conversion.mlir](Support/test/debuginfo/DebugInfoToLLVM/NVPTX/op-conversion.mlir)
- [Support/test/debuginfo/DebugInfoToLLVM/expr-attr-conversion.mlir](Support/test/debuginfo/DebugInfoToLLVM/expr-attr-conversion.mlir)
- [Support/test/debuginfo/DebugInfoToLLVM/op-conversion.mlir](Support/test/debuginfo/DebugInfoToLLVM/op-conversion.mlir)
- [Support/test/debuginfo/DebugInfoToLLVM/type-conversion.mlir](Support/test/debuginfo/DebugInfoToLLVM/type-conversion.mlir)
- [Support/test/debuginfo/IR/debuginfo-attrs.mlir](Support/test/debuginfo/IR/debuginfo-attrs.mlir)
- [Support/test/debuginfo/IR/debuginfo-types.mlir](Support/test/debuginfo/IR/debuginfo-types.mlir)

</details>



## Purpose and Scope

This page describes the implementation visible in the provided source excerpts for Mojo’s parametric elaboration, semantic control-flow lowering, lifetime checking, and debug-information conversion to LLVM. It also identifies which parts of the broader AOT/JIT and developer-tooling scope—object emission, CLI behavior, LSP, LLDB, and REPL/Jupyter—cannot be detailed from those excerpts.

Sources: [Mojo/lib/Elaborator/Elaborator.h:89-100](), [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:14-20](), [Mojo/lib/LowerLIT/CheckLifetimes.cpp:14-16](), [Support/lib/DebugInfoDialect/DebugInfoToLLVM/DebugInfoToLLVM.cpp:58-64]()

---

## 1. Parametric Elaboration (Generator Specialization)

Elaboration specializes parameterized generators into concrete function implementations. `Elaborator` constructs an expansion tree while walking IR, specializes operations, and produces fully concretized IR with appropriately multi-versioned functions. [Mojo/lib/Elaborator/Elaborator.h:89-100]() The separate `ParametricExpansionGraph` manages the corresponding parametric expansion work and its completion protocol. [Mojo/lib/Elaborator/ParametricElaborator.cpp:63-65]()

### Implementation and Data Flow

`ConcreteFunction::CompiledRegion::compileIfNecessary` caches bytecode for a region. It checks whether compilation has already completed, then uses the bytecode cache’s `modify` operation to ensure only one thread compiles the region at a time. [Mojo/lib/Elaborator/Elaborator.cpp:68-83]() When optimization is requested, it clones the function and runs canonicalization, SROA, `mem2reg`, canonicalization again, and CSE before compiling the body region to `FunctionIRBytecode`. [Mojo/lib/Elaborator/Elaborator.cpp:84-109]()

The regular `ExpansionGraph` tracks generator instantiations and elaboration work. Its node map associates generator-instantiation keys with `ParamNode`s, while `elaboratedNodes` holds concrete implementations. [Mojo/lib/Elaborator/Elaborator.h:55-71]() It tracks outstanding tasks and resources; destruction signals completion if no resources remain, or marks outstanding nodes as errors and waits for the quiescence chain. [Mojo/lib/Elaborator/Elaborator.cpp:174-192]()

The parametric graph has a parallel completion mechanism: `PParamNode::andThenAsync` registers a task, invokes its waiter when the parameter channel is ready, and then marks the task complete. `ParametricExpansionGraph` tracks outstanding resources and awaits its quiescence chain when necessary. [Mojo/lib/Elaborator/ParametricElaborator.cpp:103-138]()

`Elaborator` also exposes lookup and concretization entry points: `lookupInstantiatedOp`, `lookupImplNode`, `getConcreteFunction`, and `concretizeCallee`. These provide access to existing concrete operations and resolve callees through the elaboration readiness/error protocol. [Mojo/lib/Elaborator/Elaborator.h:111-138]()

Sources: [Mojo/lib/Elaborator/Elaborator.cpp:68-109](), [Mojo/lib/Elaborator/Elaborator.cpp:174-192](), [Mojo/lib/Elaborator/Elaborator.h:41-82](), [Mojo/lib/Elaborator/Elaborator.h:89-138](), [Mojo/lib/Elaborator/ParametricElaborator.cpp:63-138]()

### Elaboration Entity Mapping

This diagram maps the compiler concepts to implementation names used in the code. The parameter-expression evaluator internals are not shown in the supplied excerpts; the diagram therefore focuses on the available elaborator and graph entities.

**Elaboration: concept-to-code mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Spec["Generator specialization"]
        Cache["Compiled-region bytecode cache"]
        Parallel["Asynchronous expansion work"]
        Resolve["Concrete callee lookup"]
    end

    subgraph "Code Entity Space"
        E["Elaborator"]
        C["ConcreteFunction::CompiledRegion::compileIfNecessary"]
        G["ExpansionGraph"]
        PG["ParametricExpansionGraph"]
        L["Elaborator::getConcreteFunction"]
        LC["Elaborator::concretizeCallee"]
        B["FunctionIRBytecode::compile"]
    end

    Spec --> E
    Cache --> C
    C --> B
    Parallel --> G
    Parallel --> PG
    Resolve --> L
    Resolve --> LC
```

Sources: [Mojo/lib/Elaborator/Elaborator.cpp:68-109](), [Mojo/lib/Elaborator/Elaborator.cpp:174-192](), [Mojo/lib/Elaborator/Elaborator.h:89-100](), [Mojo/lib/Elaborator/Elaborator.h:111-138](), [Mojo/lib/Elaborator/ParametricElaborator.cpp:121-138]()

---

## 2. Lowering to LLVM, NVPTX, AMDGPU & Object Emission

The supplied implementation shows selected stages and target-specific debug-information conversion, not a complete lowering pipeline or object-emission driver. In particular, the excerpts do not establish the full sequence of dialect conversions or how the `mojo` and `kgen` CLIs invoke emission. The concrete lowering details below are limited to semantic control flow, lifetime/debug-variable handling, and conversion of the DebugInfo dialect to LLVM metadata. [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:14-20](), [Mojo/lib/LowerLIT/CheckLifetimes.cpp:14-16](), [Support/lib/DebugInfoDialect/DebugInfoToLLVM/DebugInfoToLLVM.cpp:58-64]()

### Semantic Control Flow and Lifetime Checking

`LowerSemanticCF` lowers semantic control-flow constructs into structured HLCF control flow. Its documented work includes rewriting `lit.break`—which is not a terminator—into `hlcf.break`, removing unreachable code after it, and diagnosing interesting unreachable statements. [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:14-20]() The lowering tracks the current loop and try contexts, and declares handling for loop, compile-time-for, if, and match operations. [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:48-118]()

`CheckLifetimes` checks value-lifetime invariants, including that values are defined before use, and inserts destructors for implicitly destroyed values. [Mojo/lib/LowerLIT/CheckLifetimes.cpp:14-16]() It also constructs debug-variable metadata for source variables and function arguments. For variable declarations it skips synthesized declarations, requires source location and local-scope information, and records an unresolved source type in a `DILocalVariableAttr`. [Mojo/lib/LowerLIT/CheckLifetimes.cpp:98-132]() For block arguments, it derives the argument name from parameter metadata, creates an IR-value debug expression, and adds a dereference expression when the argument convention carries an address. [Mojo/lib/LowerLIT/CheckLifetimes.cpp:135-173]()

The HLCF dialect defines structured control-flow operations. For example, `HLCF_ForOp` has lower bound, upper bound, step, loop-carried arguments, results, and a body region; its operation definition documents the loop-bound comparison and induction-variable update semantics. [Mojo/include/Mojo/HLCFDialect/HLCFOps.td:70-109](), [Mojo/include/Mojo/HLCFDialect/HLCFOps.td:141-152]()

Sources: [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:14-20](), [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:48-118](), [Mojo/lib/LowerLIT/CheckLifetimes.cpp:14-16](), [Mojo/lib/LowerLIT/CheckLifetimes.cpp:98-173](), [Mojo/include/Mojo/HLCFDialect/HLCFOps.td:70-109](), [Mojo/include/Mojo/HLCFDialect/HLCFOps.td:141-152]()

### Debug Information Conversion and Target Adaptation

`MetadataConverter` converts DebugInfo dialect attributes and types into LLVM debug metadata equivalents. It holds a `DebugInfoTypeConverter` and target attribute, and memoizes converted attributes and types in dense maps. [Support/lib/DebugInfoDialect/DebugInfoToLLVM/DebugInfoToLLVM.cpp:58-112]() The shown attribute conversions include compile units, files, lexical blocks, local variables, and subprograms; for example, local-variable conversion carries scope, name, file, line, alignment, converted type, and flags into an LLVM `DILocalVariableAttr`. [Support/lib/DebugInfoDialect/DebugInfoToLLVM/DebugInfoToLLVM.cpp:118-163]()

`getTargetAdapter` selects an NVPTX adapter when the target triple is NVPTX, an AMDGPU adapter for AMDGCN, a Metal adapter for Metal, and a fallback adapter otherwise. [Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/TargetAdapter.cpp:49-58]() The fallback adapter installs fallback conversion patterns, sinks debug kills, and conditionally converts debug values to declarations according to `tradeoffPerfForVariableDI`. [Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/TargetAdapter.cpp:60-65]() The fallback line-table pattern replaces `LineTableLocOp` with a side-effecting LLVM inline assembly `nop` carrying the converted location, then erases the original operation. [Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/TargetAdapter.cpp:72-97]()

The provided test demonstrates debug-value conversion behavior under two modes: with `tradeoff-perf`, a value may be represented by an LLVM debug declaration backed by an alloca and store; in the default mode, the test expects an LLVM debug value intrinsic. [Support/test/debuginfo/DebugInfoToLLVM/op-conversion.mlir:1-2](), [Support/test/debuginfo/DebugInfoToLLVM/op-conversion.mlir:87-119]()

Sources: [Support/lib/DebugInfoDialect/DebugInfoToLLVM/DebugInfoToLLVM.cpp:58-112](), [Support/lib/DebugInfoDialect/DebugInfoToLLVM/DebugInfoToLLVM.cpp:118-163](), [Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/TargetAdapter.cpp:49-65](), [Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/TargetAdapter.cpp:72-97](), [Support/test/debuginfo/DebugInfoToLLVM/op-conversion.mlir:1-2](), [Support/test/debuginfo/DebugInfoToLLVM/op-conversion.mlir:87-119]()

### Lowering and Debug-Info Data Flow

This diagram connects the visible control-flow and lifetime stages to the LLVM debug-information conversion and target-adapter selection. It does not assert an ordering for unshown compiler passes or object emission.

**Visible lowering and debug-information components**

```mermaid
graph LR
    A["LIT semantic control flow"] --> B["LowerSemanticCF"]
    B --> C["HLCF structured control flow"]
    C --> D["CheckLifetimes"]
    D --> E["DILocalVariableAttr and DebugInfo operations"]
    E --> F["MetadataConverter"]
    F --> G["LLVM debug metadata"]
    F --> H["getTargetAdapter"]
    H --> I["getNVPTXAdapter"]
    H --> J["getAMDGPUAdapter"]
    H --> K["getMetalAdapter"]
    H --> L["getFallbackAdapter"]
```

Sources: [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:14-20](), [Mojo/lib/LowerLIT/CheckLifetimes.cpp:98-173](), [Support/lib/DebugInfoDialect/DebugInfoToLLVM/DebugInfoToLLVM.cpp:58-112](), [Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/TargetAdapter.cpp:49-65]()

### Object Emission and CLI Boundaries

The provided excerpts establish bytecode compilation for elaboration-time evaluation and LLVM debug-metadata conversion, but do not include the object compiler, object-emission implementation, or `mojo`/`kgen` CLI driver sources. Consequently, this page does not specify the AOT/JIT command behavior, output artifact formats, or the full lowering route to NVPTX and AMDGPU. The target adapter dispatch shown here concerns debug-information conversion, not the complete backend code-generation pipeline. [Mojo/lib/Elaborator/Elaborator.cpp:68-109](), [Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/TargetAdapter.cpp:49-65]()

Sources: [Mojo/lib/Elaborator/Elaborator.cpp:68-109](), [Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/TargetAdapter.cpp:49-65]()

---

## 3. Developer Tooling (LSP, LLDB, REPL/Jupyter)

The supplied file contents do not include the LSP server, LLDB integration, REPL, or Jupyter implementation files. Their behavior and code entities therefore cannot be documented reliably from this source set. The available debugger-related implementation is the compiler’s debug-information path: `CheckLifetimes` creates local-variable debug attributes, and `MetadataConverter` maps DebugInfo attributes and types to LLVM equivalents. [Mojo/lib/LowerLIT/CheckLifetimes.cpp:98-173](), [Support/lib/DebugInfoDialect/DebugInfoToLLVM/DebugInfoToLLVM.cpp:58-112]()

### Debug-Information Tooling Boundary

The code shown supports generation and conversion of debug metadata; it does not show how an IDE or debugger consumes that metadata. `CheckLifetimes` creates source-level variable information for eligible declarations and named arguments, while the LLVM conversion layer provides corresponding LLVM metadata attributes. [Mojo/lib/LowerLIT/CheckLifetimes.cpp:98-173](), [Support/lib/DebugInfoDialect/DebugInfoToLLVM/DebugInfoToLLVM.cpp:118-163]()

Sources: [Mojo/lib/LowerLIT/CheckLifetimes.cpp:98-173](), [Support/lib/DebugInfoDialect/DebugInfoToLLVM/DebugInfoToLLVM.cpp:118-163]()

### Tooling Concept-to-Code Mapping

This diagram maps the available debugger-related concepts to concrete symbols. LSP, LLDB plugin, and interactive-shell entities are omitted because their implementation files are not among the provided contents.

**Debug-information concept mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        SourceVar["Source variable debug description"]
        ArgVar["Function argument debug description"]
        LLVMInfo["LLVM debug metadata"]
        TargetDI["Target-specific debug-info adaptation"]
    end

    subgraph "Code Entity Space"
        Decl["createDebugVariableForVarDecl"]
        Arg["insertDebugVariableForArg"]
        DILV["DILocalVariableAttr"]
        MC["MetadataConverter"]
        TA["getTargetAdapter"]
        NV["getNVPTXAdapter"]
        AMD["getAMDGPUAdapter"]
        METAL["getMetalAdapter"]
        FB["getFallbackAdapter"]
    end

    SourceVar --> Decl
    SourceVar --> DILV
    ArgVar --> Arg
    ArgVar --> DILV
    DILV --> MC
    LLVMInfo --> MC
    TargetDI --> TA
    TA --> NV
    TA --> AMD
    TA --> METAL
    TA --> FB
```

Sources: [Mojo/lib/LowerLIT/CheckLifetimes.cpp:98-173](), [Support/lib/DebugInfoDialect/DebugInfoToLLVM/DebugInfoToLLVM.cpp:58-112](), [Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/TargetAdapter.cpp:49-65]()

---

## 4. Key Implementation Details

| Entity | Role | Source |
| :--- | :--- | :--- |
| `Elaborator` | Builds an expansion tree while specializing operations and producing concretized, multi-versioned functions. | [Mojo/lib/Elaborator/Elaborator.h:89-100]() |
| `ConcreteFunction::CompiledRegion::compileIfNecessary` | Compiles and caches `FunctionIRBytecode`; optionally runs canonicalization, SROA, `mem2reg`, and CSE on a clone first. | [Mojo/lib/Elaborator/Elaborator.cpp:68-109]() |
| `ExpansionGraph` | Tracks generator-instantiation nodes, elaborated nodes, outstanding work, and quiescence. | [Mojo/lib/Elaborator/Elaborator.h:41-82]() |
| `ParametricExpansionGraph` | Tracks outstanding parametric-elaboration resources and waits for completion when work remains. | [Mojo/lib/Elaborator/ParametricElaborator.cpp:121-138]() |
| `Elaborator::getConcreteFunction` | Looks up a callee and returns a concrete function through elaboration. | [Mojo/lib/Elaborator/Elaborator.h:128-132]() |
| `Elaborator::concretizeCallee` | Resolves a `ParamNode` to a concrete function using readiness/error handling. | [Mojo/lib/Elaborator/Elaborator.h:134-138]() |
| `LowerSemanticCF` | Lowers semantic constructs such as `lit.break` into structured HLCF control flow and tracks nested control-flow context. | [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:14-20](), [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:48-118]() |
| `CheckLifetimes` debug-variable helpers | Create `DILocalVariableAttr` metadata for source variable declarations and eligible arguments. | [Mojo/lib/LowerLIT/CheckLifetimes.cpp:98-173]() |
| `MetadataConverter` | Converts DebugInfo attributes and types to LLVM metadata, with conversion caches. | [Support/lib/DebugInfoDialect/DebugInfoToLLVM/DebugInfoToLLVM.cpp:58-112]() |
| `getTargetAdapter` | Selects the NVPTX, AMDGPU, Metal, or fallback debug-information adapter from target information. | [Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/TargetAdapter.cpp:49-65]() |
| `ConvertLineTableLocOp` | Lowers a line-table location operation to a location-bearing LLVM inline-assembly `nop`. | [Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/TargetAdapter.cpp:72-97]() |

Sources: [Mojo/lib/Elaborator/Elaborator.cpp:68-109](), [Mojo/lib/Elaborator/Elaborator.h:41-82](), [Mojo/lib/Elaborator/Elaborator.h:89-138](), [Mojo/lib/Elaborator/ParametricElaborator.cpp:121-138](), [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:14-20](), [Mojo/lib/LowerLIT/LowerSemanticCF.cpp:48-118](), [Mojo/lib/LowerLIT/CheckLifetimes.cpp:98-173](), [Support/lib/DebugInfoDialect/DebugInfoToLLVM/DebugInfoToLLVM.cpp:58-112](), [Support/lib/DebugInfoDialect/DebugInfoToLLVM/Target/TargetAdapter.cpp:49-97]()

---

# Page: MAX AI Platform

# MAX AI Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [max/python/docs/pipelines.lib.arch_lookup.rst](max/python/docs/pipelines.lib.arch_lookup.rst)
- [max/python/docs/pipelines.lib.generate.rst](max/python/docs/pipelines.lib.generate.rst)
- [max/python/docs/pipelines.lib.rst](max/python/docs/pipelines.lib.rst)
- [max/python/docs/pipelines.rst](max/python/docs/pipelines.rst)
- [max/python/max/pipelines/__init__.py](max/python/max/pipelines/__init__.py)
- [max/python/max/pipelines/architectures/dspark_draft/arch.py](max/python/max/pipelines/architectures/dspark_draft/arch.py)
- [max/python/max/pipelines/architectures/dspark_draft/model.py](max/python/max/pipelines/architectures/dspark_draft/model.py)
- [max/python/max/pipelines/architectures/gemma3/model_config.py](max/python/max/pipelines/architectures/gemma3/model_config.py)
- [max/python/max/pipelines/architectures/gemma3_modulev3/model_config.py](max/python/max/pipelines/architectures/gemma3_modulev3/model_config.py)
- [max/python/max/pipelines/architectures/gemma3multimodal/model_config.py](max/python/max/pipelines/architectures/gemma3multimodal/model_config.py)
- [max/python/max/pipelines/architectures/gemma3multimodal_modulev3/model_config.py](max/python/max/pipelines/architectures/gemma3multimodal_modulev3/model_config.py)
- [max/python/max/pipelines/architectures/gemma4/recipes/gemma4_12b_dspark.yaml](max/python/max/pipelines/architectures/gemma4/recipes/gemma4_12b_dspark.yaml)
- [max/python/max/pipelines/architectures/gemma4/recipes/gemma4_31b_dspark.yaml](max/python/max/pipelines/architectures/gemma4/recipes/gemma4_31b_dspark.yaml)
- [max/python/max/pipelines/architectures/gemma4/recipes/gemma4_31b_dspark_nvfp4.yaml](max/python/max/pipelines/architectures/gemma4/recipes/gemma4_31b_dspark_nvfp4.yaml)
- [max/python/max/pipelines/architectures/gpt_oss/model_config.py](max/python/max/pipelines/architectures/gpt_oss/model_config.py)
- [max/python/max/pipelines/architectures/gpt_oss_modulev3/model_config.py](max/python/max/pipelines/architectures/gpt_oss_modulev3/model_config.py)
- [max/python/max/pipelines/architectures/idefics3_modulev3/model_config.py](max/python/max/pipelines/architectures/idefics3_modulev3/model_config.py)
- [max/python/max/pipelines/architectures/llama3/model_config.py](max/python/max/pipelines/architectures/llama3/model_config.py)
- [max/python/max/pipelines/architectures/llama3_modulev3/model_config.py](max/python/max/pipelines/architectures/llama3_modulev3/model_config.py)
- [max/python/max/pipelines/architectures/mistral/model_config.py](max/python/max/pipelines/architectures/mistral/model_config.py)
- [max/python/max/pipelines/architectures/olmo2/model_config.py](max/python/max/pipelines/architectures/olmo2/model_config.py)
- [max/python/max/pipelines/architectures/olmo2_modulev3/model_config.py](max/python/max/pipelines/architectures/olmo2_modulev3/model_config.py)
- [max/python/max/pipelines/architectures/olmo3/model_config.py](max/python/max/pipelines/architectures/olmo3/model_config.py)
- [max/python/max/pipelines/architectures/qwen3/model_config.py](max/python/max/pipelines/architectures/qwen3/model_config.py)
- [max/python/max/pipelines/architectures/speculators_common/__init__.py](max/python/max/pipelines/architectures/speculators_common/__init__.py)
- [max/python/max/pipelines/architectures/speculators_common/draft_config.py](max/python/max/pipelines/architectures/speculators_common/draft_config.py)
- [max/python/max/pipelines/architectures/speculators_common/weight_adapters.py](max/python/max/pipelines/architectures/speculators_common/weight_adapters.py)
- [max/python/max/pipelines/lib/__init__.py](max/python/max/pipelines/lib/__init__.py)
- [max/python/max/pipelines/lib/interfaces/__init__.py](max/python/max/pipelines/lib/interfaces/__init__.py)
- [max/python/max/pipelines/lib/interfaces/arch_config.py](max/python/max/pipelines/lib/interfaces/arch_config.py)
- [max/python/max/pipelines/lib/interfaces/pipeline_model.py](max/python/max/pipelines/lib/interfaces/pipeline_model.py)
- [max/tests/integration/architectures/dspark_draft/test_weight_audit.py](max/tests/integration/architectures/dspark_draft/test_weight_audit.py)

</details>



## Purpose and Scope

The MAX AI Platform is a high-performance AI inference framework designed to bridge the gap between model research and production deployment. It provides a unified stack encompassing GPU-accelerated kernels, sophisticated model execution pipelines, memory management, distributed communication, and a robust serving infrastructure. MAX is built on top of the Mojo programming language and C++ MLRT runtime, leveraging systems programming capabilities to achieve peak hardware utilization across diverse modalities, including text, image, audio, and video generation.

As a parent overview page, this document summarizes the major sub-systems of the MAX AI Platform. For deep technical details, refer to the child pages:
- Pipeline creation, manifests, and execution variants: see [Pipeline Framework and Orchestration](#3.1)
- Paged KV cache, block managers, and Jenga offload: see [KV Cache Management](#3.1.1)
- EAGLE/MTP draft models and sampling kernels: see [Speculative Decoding and Sampling](#3.1.2)
- Rust-based KV components and bindings: see [Rust KV Components (rust_kv)](#3.1.3)
- MOGG Kernel API, builtin registrations, and quantization strategies: see [GPU Kernel API and Quantization](#3.2)
- `LayoutTensor` and `TileTensor` memory abstractions: see [Tensor Layout System](#3.3)
- Flash Attention, MHA, and MLA implementations: see [Attention Kernels (MHA and MLA)](#3.4)
- OpenAI-compatible serving, schedulers, and metrics: see [Serving Infrastructure](#3.5)
- Accuracy verification and cross-framework comparison: see [Pipeline Testing and Verification](#3.6)
- Python-level graph construction and weight loading: see [MAX Graph API](#3.7)
- Model families, weight adapters, and configs: see [Model Architectures](#3.8)
- Llama3, DeepSeek, Qwen, and MoE layers: see [LLM and MoE Architectures](#3.8.1)
- Vision-language and diffusion models: see [Multimodal and Diffusion Architectures](#3.8.2)
- Multi-GPU communication, collectives, and EP over NVSHMEM: see [Distributed Computing and Communication](#3.9)
- High-performance matrix multiplication and linear algebra kernels: see [GEMM and Linear Algebra Kernels](#3.10)
- Normalization, softmax, RoPE, and non-attention operator kernels: see [Neural Network Operator Kernels](#3.11)
- C++ graph compiler, MLIR dialects, and lowering passes: see [Graph Compiler (MLIR Dialects and Lowering)](#3.12)
- MLRT runtime, `DeviceContext`, drivers, and HAL plugin ABI: see [MLRT Runtime and Device Driver Layer](#3.13)

Sources: [max/python/max/pipelines/lib/interfaces/pipeline_model.py:1-61](), [max/python/max/pipelines/lib/__init__.py:1-40]()

---

## Architecture Overview

The MAX AI Platform is structured into layers that transition from high-level model definitions to low-level hardware-specific execution. It utilizes graph-based representations executed via the optimized inference engine or a flexible interpreter for development and eager execution.

### Diagram: Pipeline to Graph Entity Mapping

This diagram bridges natural language concepts of pipeline orchestration to code entities defined in the repository (e.g., `TextGenerationPipeline`, `PIPELINE_REGISTRY`, `MAXModelConfig`, and `InferenceSession`).

```mermaid
graph TD
    subgraph "OrchestrationLayer [max/python/max/pipelines/lib/]"
        Pipeline["TextGenerationPipeline"]
        Registry["PIPELINE_REGISTRY"]
        ModelConfig["MAXModelConfig"]
        PipelineArgs["PipelineArgs"]
        ModelManifest["ModelManifest"]
    end
    
    subgraph "ModelDefinitionLayer [max/python/max/pipelines/]"
        PipelineModel["PipelineModel"]
        NNModule["Module"]
        WeightLoader["auto_cast_weights_from_env"]
    end
    
    subgraph "GraphExecutionLayer [max/python/max/engine/]"
        InferenceSession["InferenceSession"]
        CompiledCallable["CompiledCallable"]
        PipelineModelWithKVCache["PipelineModelWithKVCache"]
    end

    Registry -->|"retrieve"| Pipeline
    PipelineArgs -->|"configures"| ModelConfig
    Pipeline -->|"instantiates"| ModelConfig
    Pipeline -->|"builds"| PipelineModel
    PipelineModel -->|"inherits"| NNModule
    ModelManifest -->|"validates"| ModelConfig
    NNModule -->|"compiles"| InferenceSession
    InferenceSession -->|"produces"| CompiledCallable
    PipelineModelWithKVCache -->|"manages"| PipelineModel
```
Sources: [max/python/max/pipelines/lib/registry.py:27-149](), [max/python/max/pipelines/lib/__init__.py:14-90](), [max/python/max/pipelines/lib/interfaces/pipeline_model.py:33-80]()

### Core Subsystems

* **Pipeline System**: Orchestrates the full inference lifecycle, managing tokenization, KV cache layouts, and token sampling [max/python/max/pipelines/lib/__init__.py:14-23](). For details, see [Pipeline Framework and Orchestration](#3.1).
* **Neural Network Modules**: Provides reusable layers that construct MAX computation graphs, integrated with weight loading, casting (`_cast_to_parameter_dtypes`), and pipeline configuration bindings [max/python/max/pipelines/lib/interfaces/pipeline_model.py:93-134](). For details, see [Model Architectures](#3.8).
* **Graph Interpreter and Execution**: Executes MO operations using registered handlers backed by the underlying graph compiler and execution runtime. For details, see [Graph Compiler (MLIR Dialects and Lowering)](#3.12).
* **Inference Engine**: Manages compiled model lifecycles through `InferenceSession`, handling kernel dispatch and weight binding [max/python/max/pipelines/lib/interfaces/pipeline_model.py:33-35](). For details, see [MLRT Runtime and Device Driver Layer](#3.13).

Sources: [max/python/max/pipelines/lib/interfaces/pipeline_model.py:1-134](), [max/python/max/pipelines/lib/__init__.py:14-110]()

---

## Pipeline and Model Lifecycle

MAX uses a registry-based architecture (`PIPELINE_REGISTRY`) to map model architectures to optimized implementations supporting text, multimodal, audio, and diffusion workflows.

### Diagram: Engine Execution and Speculative Decoding Flow

This diagram maps model execution pipelines, speculator configurations, and draft checking routines to specific code files and classes.

```mermaid
graph LR
    subgraph "PipelineOrchestration [max/python/max/pipelines/lib/]"
        TextGenPipeline["TextGenerationPipeline"]
        MemoryEst["MemoryEstimator"]
        PipelineConfig["PipelineConfig"]
    end
    
    subgraph "SpeculativeDecoding [max/python/max/pipelines/architectures/speculators_common/]"
        DraftConfig["DSparkSpeculatorsDraftConfig"]
        WeightAdapter["validate_draft_checkpoint_weights"]
        KVParams["construct_draft_kv_params"]
    end
    
    subgraph "ModelExecution [max/python/max/pipelines/lib/interfaces/]"
        ModelWithCache["PipelineModelWithKVCache"]
        AlwaysSignal["AlwaysSignalBuffersMixin"]
        BatchProc["BatchProcessor"]
    end

    TextGenPipeline -->|"uses"| PipelineConfig
    PipelineConfig -->|"estimates"| MemoryEst
    PipelineConfig -->|"configures"| DraftConfig
    DraftConfig -->|"validates"| WeightAdapter
    DraftConfig -->|"constructs"| KVParams
    TextGenPipeline -->|"instantiates"| ModelWithCache
    ModelWithCache -->|"mixes in"| AlwaysSignal
    ModelWithCache -->|"processes"| BatchProc
```
Sources: [max/python/max/pipelines/lib/interfaces/pipeline_model.py:38-44](), [max/python/max/pipelines/architectures/speculators_common/draft_config.py:56-90](), [max/python/max/pipelines/architectures/speculators_common/weight_adapters.py:30-46]()

* **Eager Execution and Precompilation**: Supports structured execution with memory planning via `MemoryEstimator` and graph capture switches. For details, see [Pipeline Framework and Orchestration](#3.1).
* **Speculative Decoding**: Implements unified draft models (such as DSpark/EAGLE), validation of checkpoint weights (`validate_draft_checkpoint_weights`), and specialized KV parameter construction (`construct_draft_kv_params`) [max/python/max/pipelines/architectures/speculators_common/draft_config.py:56-86](), [max/python/max/pipelines/architectures/speculators_common/weight_adapters.py:30-47](). For details, see [Speculative Decoding and Sampling](#3.1.2).
* **Configuration & Weight Loading**: Utilizes Pydantic-based configuration (`PipelineConfig`, `MAXModelConfig`) and automated weight adapters with automatic type casting (`_cast_to_parameter_dtypes`) [max/python/max/pipelines/lib/interfaces/pipeline_model.py:93-134](). For details, see [Model Architectures](#3.8).

Sources: [max/python/max/pipelines/architectures/speculators_common/draft_config.py:1-86](), [max/python/max/pipelines/architectures/speculators_common/weight_adapters.py:1-47]()

---

## Serving, Modality, and Hardware Acceleration

* **Serving Infrastructure**: Delivers OpenAI-compatible REST APIs, supporting structured outputs, tool-calling, and reasoning parsers [max/python/max/pipelines/lib/__init__.py:202-204](). For details, see [Serving Infrastructure](#3.5).
* **Multimodal and Audio Support**: Supports vision-language models, image generation, video sampling, and audio generation pipelines using tokenizers such as `AudioGenerationTokenizer` and `PixelGenerationTokenizer` [max/python/max/pipelines/lib/__init__.py:43-95](). For details, see [Multimodal and Diffusion Architectures](#3.8.2).
* **Hardware Acceleration and Distributed Execution**: Optimized for NVIDIA Hopper (SM90) and Blackwell (SM100) GPUs, AMD CDNA4, and Apple Silicon, with distributed AllReduce, AllGather, and Expert Parallelism over NVSHMEM. For details, see [Distributed Computing and Communication](#3.9).

Sources: [max/python/max/pipelines/lib/__init__.py:43-95](), [max/python/max/pipelines/lib/interfaces/pipeline_model.py:161-179]()

---

# Page: Pipeline Framework and Orchestration

# Pipeline Framework and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazel/public-patches/xgrammar.patch](bazel/public-patches/xgrammar.patch)
- [max/docs/site/nightly-changelog.md](max/docs/site/nightly-changelog.md)
- [max/python/max/_artifact/BUILD.bazel](max/python/max/_artifact/BUILD.bazel)
- [max/python/max/_artifact/codec.py](max/python/max/_artifact/codec.py)
- [max/python/max/_artifact/engine_config.py](max/python/max/_artifact/engine_config.py)
- [max/python/max/_artifact/export.py](max/python/max/_artifact/export.py)
- [max/python/max/_artifact/kv_cache.py](max/python/max/_artifact/kv_cache.py)
- [max/python/max/_artifact/model_artifact.py](max/python/max/_artifact/model_artifact.py)
- [max/python/max/_artifact/sampling_defaults.py](max/python/max/_artifact/sampling_defaults.py)
- [max/python/max/_artifact/value_types.py](max/python/max/_artifact/value_types.py)
- [max/python/max/_core/xgrammar.pyi](max/python/max/_core/xgrammar.pyi)
- [max/python/max/_entrypoints/cli/generate.py](max/python/max/_entrypoints/cli/generate.py)
- [max/python/max/_kv_cache_ops/BUILD.bazel](max/python/max/_kv_cache_ops/BUILD.bazel)
- [max/python/max/_kv_cache_ops/__init__.py](max/python/max/_kv_cache_ops/__init__.py)
- [max/python/max/_kv_cache_ops/kv_cache_ops.mojo](max/python/max/_kv_cache_ops/kv_cache_ops.mojo)
- [max/python/max/_xgrammar/__init__.py](max/python/max/_xgrammar/__init__.py)
- [max/python/max/_xgrammar/builtin_structural_tag.py](max/python/max/_xgrammar/builtin_structural_tag.py)
- [max/python/max/_xgrammar/structural_tag.py](max/python/max/_xgrammar/structural_tag.py)
- [max/python/max/benchmark/benchmark_shared/__init__.py](max/python/max/benchmark/benchmark_shared/__init__.py)
- [max/python/max/dtype/__init__.py](max/python/max/dtype/__init__.py)
- [max/python/max/functional/_signatures.py](max/python/max/functional/_signatures.py)
- [max/python/max/nn/kv_cache/utils.py](max/python/max/nn/kv_cache/utils.py)
- [max/python/max/pipelines/architectures/gemma4/tokenizer.py](max/python/max/pipelines/architectures/gemma4/tokenizer.py)
- [max/python/max/pipelines/architectures/idefics3/tokenizer.py](max/python/max/pipelines/architectures/idefics3/tokenizer.py)
- [max/python/max/pipelines/architectures/kimik2_5/tokenizer.py](max/python/max/pipelines/architectures/kimik2_5/tokenizer.py)
- [max/python/max/pipelines/architectures/kimik2_5/tool_parser.py](max/python/max/pipelines/architectures/kimik2_5/tool_parser.py)
- [max/python/max/pipelines/architectures/lfm2/weight_adapters.py](max/python/max/pipelines/architectures/lfm2/weight_adapters.py)
- [max/python/max/pipelines/architectures/qwen2_5vl/tokenizer.py](max/python/max/pipelines/architectures/qwen2_5vl/tokenizer.py)
- [max/python/max/pipelines/architectures/qwen3vl_moe/tokenizer.py](max/python/max/pipelines/architectures/qwen3vl_moe/tokenizer.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager_interface.py](max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager_interface.py)
- [max/python/max/pipelines/lib/arch_lookup.py](max/python/max/pipelines/lib/arch_lookup.py)
- [max/python/max/pipelines/lib/auto_model.py](max/python/max/pipelines/lib/auto_model.py)
- [max/python/max/pipelines/lib/auto_pipeline.py](max/python/max/pipelines/lib/auto_pipeline.py)
- [max/python/max/pipelines/lib/auto_processor.py](max/python/max/pipelines/lib/auto_processor.py)
- [max/python/max/pipelines/lib/config/__init__.py](max/python/max/pipelines/lib/config/__init__.py)
- [max/python/max/pipelines/lib/config/config.py](max/python/max/pipelines/lib/config/config.py)
- [max/python/max/pipelines/lib/config/model_config.py](max/python/max/pipelines/lib/config/model_config.py)
- [max/python/max/pipelines/lib/config/profiling_config.py](max/python/max/pipelines/lib/config/profiling_config.py)
- [max/python/max/pipelines/lib/decoder_scratch.py](max/python/max/pipelines/lib/decoder_scratch.py)
- [max/python/max/pipelines/lib/embeddings_pipeline.py](max/python/max/pipelines/lib/embeddings_pipeline.py)
- [max/python/max/pipelines/lib/generate.py](max/python/max/pipelines/lib/generate.py)
- [max/python/max/pipelines/lib/generate_images.py](max/python/max/pipelines/lib/generate_images.py)
- [max/python/max/pipelines/lib/graph_capture.py](max/python/max/pipelines/lib/graph_capture.py)
- [max/python/max/pipelines/lib/input_binding.py](max/python/max/pipelines/lib/input_binding.py)
- [max/python/max/pipelines/lib/model_manifest.py](max/python/max/pipelines/lib/model_manifest.py)
- [max/python/max/pipelines/lib/module_registration.py](max/python/max/pipelines/lib/module_registration.py)
- [max/python/max/pipelines/lib/pipeline_args.py](max/python/max/pipelines/lib/pipeline_args.py)
- [max/python/max/pipelines/lib/pipeline_runtime_config.py](max/python/max/pipelines/lib/pipeline_runtime_config.py)
- [max/python/max/pipelines/lib/pipeline_variants/overlap_text_generation.py](max/python/max/pipelines/lib/pipeline_variants/overlap_text_generation.py)
- [max/python/max/pipelines/lib/pipeline_variants/structured_output_backend.py](max/python/max/pipelines/lib/pipeline_variants/structured_output_backend.py)
- [max/python/max/pipelines/lib/pipeline_variants/text_generation.py](max/python/max/pipelines/lib/pipeline_variants/text_generation.py)
- [max/python/max/pipelines/lib/pipeline_variants/utils.py](max/python/max/pipelines/lib/pipeline_variants/utils.py)
- [max/python/max/pipelines/lib/registration_graph_api.py](max/python/max/pipelines/lib/registration_graph_api.py)
- [max/python/max/pipelines/lib/registration_runtime.py](max/python/max/pipelines/lib/registration_runtime.py)
- [max/python/max/pipelines/lib/registry.py](max/python/max/pipelines/lib/registry.py)
- [max/python/max/pipelines/lib/role_contracts.py](max/python/max/pipelines/lib/role_contracts.py)
- [max/python/max/pipelines/lib/tokenizer.py](max/python/max/pipelines/lib/tokenizer.py)
- [max/python/max/pipelines/lora/config.py](max/python/max/pipelines/lora/config.py)
- [max/python/max/serve/BUILD.bazel](max/python/max/serve/BUILD.bazel)
- [max/python/max/serve/_body_size_limit.py](max/python/max/serve/_body_size_limit.py)
- [max/python/max/serve/api_server.py](max/python/max/serve/api_server.py)
- [max/python/max/serve/config.py](max/python/max/serve/config.py)
- [max/python/max/serve/parser/BUILD.bazel](max/python/max/serve/parser/BUILD.bazel)
- [max/python/max/serve/pipelines/incremental_detokenizer.py](max/python/max/serve/pipelines/incremental_detokenizer.py)
- [max/python/max/serve/scheduler/base.py](max/python/max/serve/scheduler/base.py)
- [max/python/max/serve/scheduler/batch_constructor/text_batch_constructor.py](max/python/max/serve/scheduler/batch_constructor/text_batch_constructor.py)
- [max/python/max/serve/scheduler/batch_constructor/token_budget.py](max/python/max/serve/scheduler/batch_constructor/token_budget.py)
- [max/python/max/serve/scheduler/config.py](max/python/max/serve/scheduler/config.py)
- [max/python/max/serve/scheduler/decode_scheduler.py](max/python/max/serve/scheduler/decode_scheduler.py)
- [max/python/max/serve/scheduler/di_dispatchers.py](max/python/max/serve/scheduler/di_dispatchers.py)
- [max/python/max/serve/scheduler/prefill_scheduler.py](max/python/max/serve/scheduler/prefill_scheduler.py)
- [max/tests/integration/accuracy/llm_fuzz/configs/minimax-m3-known-failures.txt](max/tests/integration/accuracy/llm_fuzz/configs/minimax-m3-known-failures.txt)
- [max/tests/integration/accuracy/llm_fuzz/scenarios/validation/basic_reasoning_and_tool_usage.py](max/tests/integration/accuracy/llm_fuzz/scenarios/validation/basic_reasoning_and_tool_usage.py)
- [max/tests/integration/architectures/gemma4/test_tokenizer.py](max/tests/integration/architectures/gemma4/test_tokenizer.py)
- [max/tests/integration/architectures/kimik2_5/BUILD.bazel](max/tests/integration/architectures/kimik2_5/BUILD.bazel)
- [max/tests/integration/architectures/kimik2_5/test_tokenizer.py](max/tests/integration/architectures/kimik2_5/test_tokenizer.py)
- [max/tests/integration/architectures/kimik2_5/test_tool_parser.py](max/tests/integration/architectures/kimik2_5/test_tool_parser.py)
- [max/tests/integration/architectures/laguna_modulev3/laguna_parity.py](max/tests/integration/architectures/laguna_modulev3/laguna_parity.py)
- [max/tests/integration/architectures/lfm2/test_lfm2_weight_adapters.py](max/tests/integration/architectures/lfm2/test_lfm2_weight_adapters.py)
- [max/tests/integration/cli/test_pipelines_cli.py](max/tests/integration/cli/test_pipelines_cli.py)
- [max/tests/integration/cli/test_pipelines_cli_export.py](max/tests/integration/cli/test_pipelines_cli_export.py)
- [max/tests/integration/nn/kv_cache/test_graph_capture_preface_copies.py](max/tests/integration/nn/kv_cache/test_graph_capture_preface_copies.py)
- [max/tests/integration/pipelines/BUILD.bazel](max/tests/integration/pipelines/BUILD.bazel)
- [max/tests/integration/pipelines/_auto_model_vision_gpu.py](max/tests/integration/pipelines/_auto_model_vision_gpu.py)
- [max/tests/integration/pipelines/test_attention_dispatch_resolver_gpu.py](max/tests/integration/pipelines/test_attention_dispatch_resolver_gpu.py)
- [max/tests/integration/pipelines/test_auto_model.py](max/tests/integration/pipelines/test_auto_model.py)
- [max/tests/integration/pipelines/test_auto_model_graph_capture_gpu.py](max/tests/integration/pipelines/test_auto_model_graph_capture_gpu.py)
- [max/tests/integration/pipelines/test_auto_model_images.py](max/tests/integration/pipelines/test_auto_model_images.py)
- [max/tests/integration/pipelines/test_auto_model_images_gpu.py](max/tests/integration/pipelines/test_auto_model_images_gpu.py)
- [max/tests/integration/pipelines/test_auto_model_vision_gemma3_gpu.py](max/tests/integration/pipelines/test_auto_model_vision_gemma3_gpu.py)
- [max/tests/integration/pipelines/test_auto_model_vision_gemma3_modulev3_gpu.py](max/tests/integration/pipelines/test_auto_model_vision_gemma3_modulev3_gpu.py)
- [max/tests/integration/pipelines/test_auto_model_vision_internvl_gpu.py](max/tests/integration/pipelines/test_auto_model_vision_internvl_gpu.py)
- [max/tests/integration/pipelines/test_auto_pipeline.py](max/tests/integration/pipelines/test_auto_pipeline.py)
- [max/tests/integration/pipelines/test_auto_processor.py](max/tests/integration/pipelines/test_auto_processor.py)
- [max/tests/integration/pipelines/test_device_graph_capture.py](max/tests/integration/pipelines/test_device_graph_capture.py)
- [max/tests/integration/pipelines/test_device_graph_capture_release.py](max/tests/integration/pipelines/test_device_graph_capture_release.py)
- [max/tests/integration/pipelines/test_mla_probe_strategy_gpu.py](max/tests/integration/pipelines/test_mla_probe_strategy_gpu.py)
- [max/tests/integration/pipelines/test_model_config_encoding_resolution.py](max/tests/integration/pipelines/test_model_config_encoding_resolution.py)
- [max/tests/integration/pipelines/test_model_config_subfolder.py](max/tests/integration/pipelines/test_model_config_subfolder.py)
- [max/tests/integration/pipelines/test_model_manifest.py](max/tests/integration/pipelines/test_model_manifest.py)
- [max/tests/integration/pipelines/test_pipeline_config_model_override.py](max/tests/integration/pipelines/test_pipeline_config_model_override.py)
- [max/tests/integration/pipelines/test_pipeline_config_resolve.py](max/tests/integration/pipelines/test_pipeline_config_resolve.py)
- [max/tests/integration/pipelines/text_generation_pipeline/test_generate_cpu.py](max/tests/integration/pipelines/text_generation_pipeline/test_generate_cpu.py)
- [max/tests/integration/pipelines/text_generation_pipeline/test_overlap_text_generation_pipeline.py](max/tests/integration/pipelines/text_generation_pipeline/test_overlap_text_generation_pipeline.py)
- [max/tests/integration/pipelines/text_generation_pipeline/test_overlap_text_generation_pipeline_gpu.py](max/tests/integration/pipelines/text_generation_pipeline/test_overlap_text_generation_pipeline_gpu.py)
- [max/tests/integration/pipelines/tokenization/BUILD.bazel](max/tests/integration/pipelines/tokenization/BUILD.bazel)
- [max/tests/integration/pipelines/tokenization/test_incremental_detokenizer.py](max/tests/integration/pipelines/tokenization/test_incremental_detokenizer.py)
- [max/tests/integration/pipelines/tokenization/test_tiktoken_structured_output_compatibility.py](max/tests/integration/pipelines/tokenization/test_tiktoken_structured_output_compatibility.py)
- [max/tests/integration/pipelines/tokenization/test_xgrammar_shim.py](max/tests/integration/pipelines/tokenization/test_xgrammar_shim.py)
- [max/tests/integration/test_common/mocks/__init__.py](max/tests/integration/test_common/mocks/__init__.py)
- [max/tests/integration/test_common/mocks/pipeline_config.py](max/tests/integration/test_common/mocks/pipeline_config.py)
- [max/tests/integration/test_common/mocks/tokenizer.py](max/tests/integration/test_common/mocks/tokenizer.py)
- [max/tests/integration/unorganized/test_config_pure.py](max/tests/integration/unorganized/test_config_pure.py)
- [max/tests/integration/unorganized/test_registry.py](max/tests/integration/unorganized/test_registry.py)
- [max/tests/tests/pipelines/lib/BUILD.bazel](max/tests/tests/pipelines/lib/BUILD.bazel)
- [max/tests/tests/pipelines/lib/test_artifact.py](max/tests/tests/pipelines/lib/test_artifact.py)
- [max/tests/tests/pipelines/lib/test_cli_config_file_precedence.py](max/tests/tests/pipelines/lib/test_cli_config_file_precedence.py)
- [max/tests/tests/pipelines/lib/test_export.py](max/tests/tests/pipelines/lib/test_export.py)
- [max/tests/tests/pipelines/lib/test_generate.py](max/tests/tests/pipelines/lib/test_generate.py)
- [max/tests/tests/pipelines/lib/test_generate_images.py](max/tests/tests/pipelines/lib/test_generate_images.py)
- [max/tests/tests/pipelines/lib/test_input_binding.py](max/tests/tests/pipelines/lib/test_input_binding.py)
- [max/tests/tests/pipelines/lib/test_max_config_basic.py](max/tests/tests/pipelines/lib/test_max_config_basic.py)
- [max/tests/tests/pipelines/lib/test_module_registration.py](max/tests/tests/pipelines/lib/test_module_registration.py)
- [max/tests/tests/pipelines/lib/test_pipeline_args.py](max/tests/tests/pipelines/lib/test_pipeline_args.py)
- [max/tests/tests/pipelines/lib/test_pipeline_variants_utils.py](max/tests/tests/pipelines/lib/test_pipeline_variants_utils.py)
- [max/tests/tests/pipelines/lib/test_registration_graph_api.py](max/tests/tests/pipelines/lib/test_registration_graph_api.py)
- [max/tests/tests/pipelines/lib/test_request_state.py](max/tests/tests/pipelines/lib/test_request_state.py)
- [max/tests/tests/pipelines/lib/test_structured_output_backend.py](max/tests/tests/pipelines/lib/test_structured_output_backend.py)
- [max/tests/tests/serve/parser/test_tool_call_validation.py](max/tests/tests/serve/parser/test_tool_call_validation.py)
- [max/tests/tests/serve/scheduler/common.py](max/tests/tests/serve/scheduler/common.py)
- [max/tests/tests/serve/scheduler/test_decode_scheduler_cancel_race.py](max/tests/tests/serve/scheduler/test_decode_scheduler_cancel_race.py)
- [max/tests/tests/serve/scheduler/test_decode_ttl.py](max/tests/tests/serve/scheduler/test_decode_ttl.py)
- [max/tests/tests/serve/scheduler/test_di.py](max/tests/tests/serve/scheduler/test_di.py)
- [max/tests/tests/serve/scheduler/test_paged_scheduler.py](max/tests/tests/serve/scheduler/test_paged_scheduler.py)
- [max/tests/tests/serve/scheduler/test_scheduler_config.py](max/tests/tests/serve/scheduler/test_scheduler_config.py)
- [max/tests/tests/serve/scheduler/test_text_batch_constructor.py](max/tests/tests/serve/scheduler/test_text_batch_constructor.py)
- [max/tests/tests/serve/scheduler/test_token_budget.py](max/tests/tests/serve/scheduler/test_token_budget.py)
- [max/tests/tests/serve/test_body_size_limit.py](max/tests/tests/serve/test_body_size_limit.py)
- [max/tests/tests/serve/test_config.py](max/tests/tests/serve/test_config.py)
- [max/tests/tests/serve/test_di_prefill_context_serialization.py](max/tests/tests/serve/test_di_prefill_context_serialization.py)

</details>



## Purpose and Scope

The Pipeline Framework and Orchestration system provides a unified abstraction layer for creating, configuring, and managing AI inference pipelines within the MAX platform. It defines a registry-based architecture where each supported model is represented by a `SupportedArchitecture` instance `[max/python/max/pipelines/lib/registry.py:58-63]()` that encapsulates model-specific configuration `[max/python/max/pipelines/lib/config/config.py:23-25]()` and coordinates model instantiation across different execution tasks (text generation, embeddings, diffusion/pixel generation, and audio) `[max/python/max/pipelines/lib/registry.py:111-158]`.

This framework handles model configuration via `PipelineConfig` and `ModelManifest` `[max/python/max/pipelines/lib/config/config.py:23-41]`, manages session lifecycles, and orchestrates advanced features such as paged KV cache management, speculative decoding (EAGLE, MTP) `[max/python/max/pipelines/lib/registry.py:128-138]()`, overlap scheduling `[max/python/max/pipelines/lib/pipeline_variants/overlap_text_generation.py:13-28]()`, memory planning, and structured grammar enforcement `[max/python/max/pipelines/lib/pipeline_variants/utils.py:26-40]()`.

For deep technical details on specific subsystems, refer to the child pages:
- **KV Cache Management**: See [KV Cache Management](#3.1.1) and [Rust KV Components (rust_kv)](#3.1.3).
- **Speculative Decoding and Sampling**: See [Speculative Decoding and Sampling](#3.1.2).

Sources: [max/python/max/pipelines/lib/config/config.py:23-41](), [max/python/max/pipelines/lib/registry.py:58-158](), [max/python/max/pipelines/lib/pipeline_variants/overlap_text_generation.py:13-28]()

---

## Core Abstractions

### Pipeline Registry and Architecture Mapping

The `PIPELINE_REGISTRY` serves as the central authority for model support `[max/python/max/pipelines/registry.py:27-27]()`. It maps model architecture names to `SupportedArchitecture` descriptors `[max/python/max/pipelines/lib/arch_lookup.py:58-63]()`. These descriptors bind the model implementation class `PipelineModel`, the corresponding `PipelineTokenizer` `[max/python/max/pipelines/lib/registry.py:96-101]()`, architecture config types, and the assigned `PipelineTask` `[max/python/max/pipelines/modeling/types/task.py:1-50]()`.

Title: "Pipeline Registry to Code Entities Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    direction TB
    NL_Registry["Global Model Registry"]
    NL_Arch["Supported Model Architecture"]
    NL_Tokenizer["Model Tokenizer & Processor"]
    NL_Task["Inference Task Type"]
    end

    subgraph "CodeEntitySpace"
    direction TB
    Code_Registry["PIPELINE_REGISTRY in max/python/max/pipelines/registry.py"]
    Code_Arch["SupportedArchitecture in max/python/max/pipelines/lib/arch_lookup.py"]
    Code_Tokenizer["PipelineTokenizer in max/python/max/pipelines/modeling/types/"]
    Code_Task["PipelineTask in max/python/max/pipelines/modeling/types/task.py"]
    end

    NL_Registry --> Code_Registry
    NL_Arch --> Code_Arch
    NL_Tokenizer --> Code_Tokenizer
    NL_Task --> Code_Task

    Code_Registry -->|"registers"| Code_Arch
    Code_Arch -->|"has pipeline_cls"| Code_Task
    Code_Arch -->|"has tokenizer"| Code_Tokenizer
```
Sources: [max/python/max/pipelines/lib/registry.py:58-75](), [max/python/max/pipelines/lib/arch_lookup.py:58-68](), [max/python/max/pipelines/modeling/types/task.py:1-50]()

### PipelineConfig and ModelManifest

`PipelineConfig` is the root configuration container for pipeline execution `[max/python/max/pipelines/lib/config/config.py:23-25]()`. It subclasses Pydantic's `ConfigFileModel` to support hierarchical loading from YAML files or CLI arguments `[max/python/max/pipelines/lib/config/config.py:23-25]()`. `ModelManifest` manages multi-component model layouts (such as target models paired with speculative draft models or multimodal vision towers) `[max/python/max/pipelines/lib/model_manifest.py:1-50]()`.

| Configuration Domain | Pydantic Class | Key Parameters & Responsibilities |
| :--- | :--- | :--- |
| **Model Specification** | `MAXModelConfig` | `model_path`, `weight_path`, `subfolder`, `quantization_encoding`, device placement `[max/python/max/pipelines/lib/config/model_config.py:153-186]()`. |
| **KV Cache Settings** | `KVCacheConfig` | `page_size`, `device_memory_utilization`, `enable_prefix_caching`, tiered offload connectors `[max/python/max/pipelines/kv_cache/config.py:28-35]()`. |
| **Sampling Parameters** | `SamplingConfig` | `temperature`, `top_p`, `top_k`, penalties, `enable_structured_output` `[max/python/max/pipelines/lib/config/config.py:51-56]()`. |
| **Runtime Orchestration** | `PipelineRuntimeConfig` | `max_batch_size`, `enable_overlap_scheduler`, chunked prefill settings `[max/python/max/pipelines/lib/pipeline_runtime_config.py:48-64]()`. |
| **Speculative Decoding** | `SpeculativeConfig` | `speculative_method` (EAGLE, MTP), draft model specification `[max/python/max/pipelines/speculative/config.py:1-60]()`. |

Sources: [max/python/max/pipelines/lib/config/config.py:23-67](), [max/python/max/pipelines/lib/config/model_config.py:153-186](), [max/python/max/pipelines/lib/pipeline_runtime_config.py:48-64]()

---

## Execution Pipelines and Variants

The framework instantiates specific pipeline subclasses depending on the requested `PipelineTask` and runtime flags evaluated by `get_pipeline_for_task()` `[max/python/max/pipelines/lib/registry.py:111-158]()`.

### Standard Text Generation Pipeline

The `TextGenerationPipeline` handles standard autoregressive causal language modeling `[max/python/max/pipelines/lib/registry.py:79-79]()`. It coordinates batch preparation, executes compiled graphs through the inference session, and updates request generation contexts (`TextContext`) with sampled tokens `[max/python/max/pipelines/lib/pipeline_variants/utils.py:126-174]()`.

Sources: [max/python/max/pipelines/lib/registry.py:111-158](), [max/python/max/pipelines/lib/pipeline_variants/utils.py:126-174]()

### Overlap Scheduling and OverlapTextGenerationPipeline

The `OverlapTextGenerationPipeline` overlaps GPU kernel execution of batch `N` with host-side Python preparation (tokenization, input tensor construction, and output post-processing) for batch `N+1` `[max/python/max/pipelines/lib/pipeline_variants/overlap_text_generation.py:13-28]()`. When shared requests exist between consecutive batches, it utilizes token scattering mechanisms to place generated tokens into placeholder `FUTURE_TOKEN` slots directly on the GPU `[max/python/max/pipelines/lib/pipeline_variants/overlap_text_generation.py:29-58]()`.

Title: "Overlap Scheduling Timeline and Code Execution Flow"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    direction TB
    NL_Overlap["Asynchronous Host-GPU Overlap Execution"]
    NL_Future["Future Token Realization & Scattering"]
    end

    subgraph "CodeEntitySpace"
    direction TB
    Code_Pipeline["OverlapTextGenerationPipeline in max/python/max/pipelines/lib/pipeline_variants/overlap_text_generation.py"]
    Code_Forward["Model forward execution via _run_forward()"]
    Code_Realize["RealizeFutureTokenProcessor / scatter_nd"]
    end

    NL_Overlap --> Code_Pipeline
    NL_Future --> Code_Realize

    Code_Pipeline -->|"launches asynchronously"| Code_Forward
    Code_Forward -->|"overlaps with host prep of next batch via"| Code_Realize
```
Sources: [max/python/max/pipelines/lib/pipeline_variants/overlap_text_generation.py:13-58](), [max/python/max/pipelines/lib/pipeline_variants/overlap_text_generation.py:130-192]()

---

## Tokenization, Tool Parsing, and Structured Output

The pipeline framework integrates tokenization, grammar enforcement, and tool parsing via dedicated helper utilities:
- **`PipelineTokenizer`**: Wraps Hugging Face `AutoTokenizer` and `AutoProcessor` to convert raw text and multimodal inputs into token buffers and tensors `[max/python/max/pipelines/lib/registry.py:38-38]()`.
- **Structured Output & Grammar Enforcement**: `StructuredOutputHelper` integrates grammars (via backends like `xgrammar`) to mask logits and enforce valid JSON or regex constraints during decoding `[max/python/max/pipelines/lib/pipeline_variants/utils.py:36-40]()`.
- **Tool Parsing**: Tool parsers extract tool calls from generated token sequences based on architecture-specific markup delimiters `[max/python/max/pipelines/lib/pipeline_variants/utils.py:40-43]()`.

Sources: [max/python/max/pipelines/lib/registry.py:38-38](), [max/python/max/pipelines/lib/pipeline_variants/utils.py:36-44]()

---

## KV Cache Management

KV cache allocation, block management, prefix caching, and cross-node memory movement are managed by the paged KV cache subsystem.

For detailed documentation on block managers, the Jenga block manager, cache parameters, KV connectors, tiered offload, and the NIXL transfer engine, see [KV Cache Management](#3.1.1) and [Rust KV Components (rust_kv)](#3.1.3).

Sources: [max/python/max/pipelines/kv_cache/config.py:1-50]()

---

## Speculative Decoding and Sampling

Speculative decoding pipelines accelerate token generation by pairing a target model with a smaller draft model (such as EAGLE or MTP heads) and verifying proposed tokens in parallel.

For details on rejection sampling, sampling processors, logits processors, top-k/top-p kernels, and structured output interaction, see [Speculative Decoding and Sampling](#3.1.2).

Sources: [max/python/max/pipelines/speculative/config.py:1-60]()

---

## Memory Estimation and Graph Capture

Before executing graphs, the framework performs pre-flight memory calculations to size weights, activations, and KV cache buffers relative to device capacity `[max/python/max/pipelines/lib/registry.py:55-55]()`. When `enable_overlap_scheduler` is active, graph capture runners handle dynamic graph capture and warmup across bucketed batch sizes `[max/python/max/pipelines/lib/pipeline_variants/overlap_text_generation.py:203-207]()`.

Sources: [max/python/max/pipelines/lib/registry.py:55-55](), [max/python/max/pipelines/lib/pipeline_variants/overlap_text_generation.py:203-207]()

---

# Page: KV Cache Management

# KV Cache Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazel/public-patches/efa_libfabric_prebuilt.BUILD](bazel/public-patches/efa_libfabric_prebuilt.BUILD)
- [bazel/public-patches/nixl_upstream.BUILD](bazel/public-patches/nixl_upstream.BUILD)
- [bazel/public-patches/tomlplusplus-visibility.patch](bazel/public-patches/tomlplusplus-visibility.patch)
- [bazel/public-patches/ucx_prebuilt.BUILD](bazel/public-patches/ucx_prebuilt.BUILD)
- [max/docs/site/serve/metrics.mdx](max/docs/site/serve/metrics.mdx)
- [max/kernels/src/kv_cache/mixed_step_split.mojo](max/kernels/src/kv_cache/mixed_step_split.mojo)
- [max/kernels/src/kv_cache/types.mojo](max/kernels/src/kv_cache/types.mojo)
- [max/kernels/src/layout/tensor_core_async.mojo](max/kernels/src/layout/tensor_core_async.mojo)
- [max/kernels/src/layout/tma_async.mojo](max/kernels/src/layout/tma_async.mojo)
- [max/kernels/src/linalg/arch/sm100/mma.mojo](max/kernels/src/linalg/arch/sm100/mma.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled/grouped_block_scaled_matmul.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled/grouped_block_scaled_matmul.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/nvfp4_kv_dequant.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/nvfp4_kv_dequant.mojo)
- [max/kernels/src/nn/attention/mha_operand.mojo](max/kernels/src/nn/attention/mha_operand.mojo)
- [max/kernels/test/gpu/kv_cache/test_kv_rowmajor_fold_spike.mojo](max/kernels/test/gpu/kv_cache/test_kv_rowmajor_fold_spike.mojo)
- [max/kernels/test/gpu/kv_cache/test_pv_mnmajor_mma_spike.mojo](max/kernels/test/gpu/kv_cache/test_pv_mnmajor_mma_spike.mojo)
- [max/kernels/test/gpu/kv_cache/test_qk_kmajor_consumer_spike.mojo](max/kernels/test/gpu/kv_cache/test_qk_kmajor_consumer_spike.mojo)
- [max/kernels/test/gpu/kv_cache/test_qk_kmajor_mma_spike.mojo](max/kernels/test/gpu/kv_cache/test_qk_kmajor_mma_spike.mojo)
- [max/kernels/test/gpu/memory/test_tma_gather4.mojo](max/kernels/test/gpu/memory/test_tma_gather4.mojo)
- [max/kernels/test/gpu/nn/test_fused_qk_rms_norm_rope.mojo](max/kernels/test/gpu/nn/test_fused_qk_rms_norm_rope.mojo)
- [max/kernels/test/kv_cache/test_paged_kv_cache_types.mojo](max/kernels/test/kv_cache/test_paged_kv_cache_types.mojo)
- [max/python/docs/pipelines.kv_cache.rst](max/python/docs/pipelines.kv_cache.rst)
- [max/python/max/BUILD.bazel](max/python/max/BUILD.bazel)
- [max/python/max/_core/nixl.pyi](max/python/max/_core/nixl.pyi)
- [max/python/max/nn/_graph_ops/__init__.py](max/python/max/nn/_graph_ops/__init__.py)
- [max/python/max/nn/kv_cache/__init__.py](max/python/max/nn/kv_cache/__init__.py)
- [max/python/max/nn/kv_cache/cache_params.py](max/python/max/nn/kv_cache/cache_params.py)
- [max/python/max/nn/kv_cache/input_types.py](max/python/max/nn/kv_cache/input_types.py)
- [max/python/max/nn/kv_cache/metrics.py](max/python/max/nn/kv_cache/metrics.py)
- [max/python/max/pipelines/architectures/deepseekV3/BUILD.bazel](max/python/max/pipelines/architectures/deepseekV3/BUILD.bazel)
- [max/python/max/pipelines/architectures/deepseekV3/spec_adapters.py](max/python/max/pipelines/architectures/deepseekV3/spec_adapters.py)
- [max/python/max/pipelines/architectures/deepseekV3_2/BUILD.bazel](max/python/max/pipelines/architectures/deepseekV3_2/BUILD.bazel)
- [max/python/max/pipelines/architectures/unified_mtp_glm5_2/spec_adapters.py](max/python/max/pipelines/architectures/unified_mtp_glm5_2/spec_adapters.py)
- [max/python/max/pipelines/kv_cache/__init__.py](max/python/max/pipelines/kv_cache/__init__.py)
- [max/python/max/pipelines/kv_cache/config.py](max/python/max/pipelines/kv_cache/config.py)
- [max/python/max/pipelines/kv_cache/connectors/__init__.py](max/python/max/pipelines/kv_cache/connectors/__init__.py)
- [max/python/max/pipelines/kv_cache/connectors/dkv/connector.py](max/python/max/pipelines/kv_cache/connectors/dkv/connector.py)
- [max/python/max/pipelines/kv_cache/connectors/null_connector.py](max/python/max/pipelines/kv_cache/connectors/null_connector.py)
- [max/python/max/pipelines/kv_cache/connectors/tier_connector.py](max/python/max/pipelines/kv_cache/connectors/tier_connector.py)
- [max/python/max/pipelines/kv_cache/kv_connector.py](max/python/max/pipelines/kv_cache/kv_connector.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/__init__.py](max/python/max/pipelines/kv_cache/paged_kv_cache/__init__.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/_mixed_step_split.py](max/python/max/pipelines/kv_cache/paged_kv_cache/_mixed_step_split.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/block_manager.py](max/python/max/pipelines/kv_cache/paged_kv_cache/block_manager.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager.py](max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_block_manager.py](max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_block_manager.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_cache_manager.py](max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_cache_manager.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/kv_group_coordinator.py](max/python/max/pipelines/kv_cache/paged_kv_cache/kv_group_coordinator.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/recurrent_coordinator.py](max/python/max/pipelines/kv_cache/paged_kv_cache/recurrent_coordinator.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/scratch_coordinator.py](max/python/max/pipelines/kv_cache/paged_kv_cache/scratch_coordinator.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/transfer_engine.py](max/python/max/pipelines/kv_cache/paged_kv_cache/transfer_engine.py)
- [max/python/max/pipelines/kv_cache/registry.py](max/python/max/pipelines/kv_cache/registry.py)
- [max/python/max/pipelines/speculative/BUILD.bazel](max/python/max/pipelines/speculative/BUILD.bazel)
- [max/python/max/pipelines/speculative/__init__.py](max/python/max/pipelines/speculative/__init__.py)
- [max/python/max/pipelines/speculative/adaptive_width.py](max/python/max/pipelines/speculative/adaptive_width.py)
- [max/python/max/pipelines/speculative/block_driver.py](max/python/max/pipelines/speculative/block_driver.py)
- [max/python/max/pipelines/speculative/config.py](max/python/max/pipelines/speculative/config.py)
- [max/python/max/pipelines/speculative/depth_schedule.py](max/python/max/pipelines/speculative/depth_schedule.py)
- [max/python/max/pipelines/speculative/driver.py](max/python/max/pipelines/speculative/driver.py)
- [max/python/max/pipelines/speculative/mla.py](max/python/max/pipelines/speculative/mla.py)
- [max/python/max/pipelines/speculative/spec_input_types.py](max/python/max/pipelines/speculative/spec_input_types.py)
- [max/python/max/pipelines/speculative/spec_target.py](max/python/max/pipelines/speculative/spec_target.py)
- [max/python/max/pipelines/speculative/spec_width_policy.py](max/python/max/pipelines/speculative/spec_width_policy.py)
- [max/python/max/pipelines/speculative/unified_graph_ops.py](max/python/max/pipelines/speculative/unified_graph_ops.py)
- [max/python/max/serve/pipelines/BUILD.bazel](max/python/max/serve/pipelines/BUILD.bazel)
- [max/python/max/serve/scheduler/BUILD.bazel](max/python/max/serve/scheduler/BUILD.bazel)
- [max/python/max/serve/scheduler/dp_padding.py](max/python/max/serve/scheduler/dp_padding.py)
- [max/python/max/serve/scheduler/text_generation_scheduler.py](max/python/max/serve/scheduler/text_generation_scheduler.py)
- [max/python/max/serve/scheduler/utils.py](max/python/max/serve/scheduler/utils.py)
- [max/python/max/serve/telemetry/common.py](max/python/max/serve/telemetry/common.py)
- [max/python/max/serve/telemetry/metrics.py](max/python/max/serve/telemetry/metrics.py)
- [max/tests/integration/architectures/deepseekV3_2/test_mla_sparse_nvfp4_graph_gpu.py](max/tests/integration/architectures/deepseekV3_2/test_mla_sparse_nvfp4_graph_gpu.py)
- [max/tests/integration/architectures/deepseekV41_modulev3/parallelism/test_dp_wiring.py](max/tests/integration/architectures/deepseekV41_modulev3/parallelism/test_dp_wiring.py)
- [max/tests/integration/architectures/deepseekV41_modulev3/testdata/abi_contract.json](max/tests/integration/architectures/deepseekV41_modulev3/testdata/abi_contract.json)
- [max/tests/integration/architectures/dflash_mimo_v2/mimo_dflash_harness.py](max/tests/integration/architectures/dflash_mimo_v2/mimo_dflash_harness.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/_paged_cache_test_utils.py](max/tests/integration/architectures/kimi_k3_modulev3/_paged_cache_test_utils.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_mla_attention_latent_ragged.py](max/tests/integration/architectures/kimi_k3_modulev3/test_mla_attention_latent_ragged.py)
- [max/tests/integration/architectures/qwen3vl/tests/test_text_attention.py](max/tests/integration/architectures/qwen3vl/tests/test_text_attention.py)
- [max/tests/integration/kv_cache/BUILD.bazel](max/tests/integration/kv_cache/BUILD.bazel)
- [max/tests/integration/kv_cache/attention/BUILD.bazel](max/tests/integration/kv_cache/attention/BUILD.bazel)
- [max/tests/integration/kv_cache/attention/test_ragged_attention_gpu.py](max/tests/integration/kv_cache/attention/test_ragged_attention_gpu.py)
- [max/tests/integration/kv_cache/jenga/test_jenga_block_manager.py](max/tests/integration/kv_cache/jenga/test_jenga_block_manager.py)
- [max/tests/integration/kv_cache/jenga/test_jenga_cache_manager.py](max/tests/integration/kv_cache/jenga/test_jenga_cache_manager.py)
- [max/tests/integration/kv_cache/jenga/test_jenga_connector.py](max/tests/integration/kv_cache/jenga/test_jenga_connector.py)
- [max/tests/integration/kv_cache/jenga/test_jenga_manager_connector.py](max/tests/integration/kv_cache/jenga/test_jenga_manager_connector.py)
- [max/tests/integration/kv_cache/jenga/test_kv_group_coordinator.py](max/tests/integration/kv_cache/jenga/test_kv_group_coordinator.py)
- [max/tests/integration/kv_cache/jenga/test_recurrent_state_geometry.py](max/tests/integration/kv_cache/jenga/test_recurrent_state_geometry.py)
- [max/tests/integration/kv_cache/jenga/test_recurrent_state_rendering.py](max/tests/integration/kv_cache/jenga/test_recurrent_state_rendering.py)
- [max/tests/integration/kv_cache/jenga/test_scratch_leaf.py](max/tests/integration/kv_cache/jenga/test_scratch_leaf.py)
- [max/tests/integration/kv_cache/jenga/test_state_checkpoints.py](max/tests/integration/kv_cache/jenga/test_state_checkpoints.py)
- [max/tests/integration/kv_cache/msa_mixed_split_cases.py](max/tests/integration/kv_cache/msa_mixed_split_cases.py)
- [max/tests/integration/kv_cache/test_dual_qk_fp8_kv_store_gpu.py](max/tests/integration/kv_cache/test_dual_qk_fp8_kv_store_gpu.py)
- [max/tests/integration/kv_cache/test_fused_qk_rms_norm_rope_fusion_gpu.py](max/tests/integration/kv_cache/test_fused_qk_rms_norm_rope_fusion_gpu.py)
- [max/tests/integration/kv_cache/test_kv_cache_distributed_gpu.py](max/tests/integration/kv_cache/test_kv_cache_distributed_gpu.py)
- [max/tests/integration/kv_cache/test_kv_cache_manager_distributed_gpu.py](max/tests/integration/kv_cache/test_kv_cache_manager_distributed_gpu.py)
- [max/tests/integration/kv_cache/test_msa_fp8_kv_store_gpu.py](max/tests/integration/kv_cache/test_msa_fp8_kv_store_gpu.py)
- [max/tests/integration/kv_cache/test_msa_mixed_split_gpu.py](max/tests/integration/kv_cache/test_msa_mixed_split_gpu.py)
- [max/tests/integration/kv_cache/test_msa_mixed_split_nvfp4_gpu.py](max/tests/integration/kv_cache/test_msa_mixed_split_nvfp4_gpu.py)
- [max/tests/integration/kv_cache/test_msa_mixed_split_postsubmit_gpu.py](max/tests/integration/kv_cache/test_msa_mixed_split_postsubmit_gpu.py)
- [max/tests/integration/kv_cache/test_multi_kv_cache_params.py](max/tests/integration/kv_cache/test_multi_kv_cache_params.py)
- [max/tests/integration/kv_cache/test_prefix_caching.py](max/tests/integration/kv_cache/test_prefix_caching.py)
- [max/tests/integration/kv_cache/test_tier_connector_plan.py](max/tests/integration/kv_cache/test_tier_connector_plan.py)
- [max/tests/integration/kv_cache/transfer_engine/BUILD.bazel](max/tests/integration/kv_cache/transfer_engine/BUILD.bazel)
- [max/tests/integration/kv_cache/transfer_engine/_transfer_engine_helpers.py](max/tests/integration/kv_cache/transfer_engine/_transfer_engine_helpers.py)
- [max/tests/integration/kv_cache/transfer_engine/conftest.py](max/tests/integration/kv_cache/transfer_engine/conftest.py)
- [max/tests/integration/kv_cache/transfer_engine/test_basic_gpu.py](max/tests/integration/kv_cache/transfer_engine/test_basic_gpu.py)
- [max/tests/integration/kv_cache/transfer_engine/test_notification_latency.py](max/tests/integration/kv_cache/transfer_engine/test_notification_latency.py)
- [max/tests/integration/kv_cache/transfer_engine/test_read_transfer.py](max/tests/integration/kv_cache/transfer_engine/test_read_transfer.py)
- [max/tests/integration/kv_cache/transfer_engine/test_send_recv.py](max/tests/integration/kv_cache/transfer_engine/test_send_recv.py)
- [max/tests/integration/kv_cache/transfer_engine/test_send_recv_concurrent_gpu.py](max/tests/integration/kv_cache/transfer_engine/test_send_recv_concurrent_gpu.py)
- [max/tests/integration/kv_cache/transfer_engine/test_send_recv_dp2_tp2_gpu.py](max/tests/integration/kv_cache/transfer_engine/test_send_recv_dp2_tp2_gpu.py)
- [max/tests/integration/kv_cache/transfer_engine/test_send_recv_heterogeneous_mla_gpu.py](max/tests/integration/kv_cache/transfer_engine/test_send_recv_heterogeneous_mla_gpu.py)
- [max/tests/integration/kv_cache/transfer_engine/test_send_recv_multi_process_gpu.py](max/tests/integration/kv_cache/transfer_engine/test_send_recv_multi_process_gpu.py)
- [max/tests/integration/kv_cache/transfer_engine/test_send_recv_multi_tensor_multi_process_gpu.py](max/tests/integration/kv_cache/transfer_engine/test_send_recv_multi_tensor_multi_process_gpu.py)
- [max/tests/integration/kv_cache/transfer_engine/test_send_recv_multi_tensor_threaded_gpu.py](max/tests/integration/kv_cache/transfer_engine/test_send_recv_multi_tensor_threaded_gpu.py)
- [max/tests/integration/kv_cache/transfer_engine/test_spawn_plugin_preload_gpu.py](max/tests/integration/kv_cache/transfer_engine/test_spawn_plugin_preload_gpu.py)
- [max/tests/integration/kv_cache/transfer_engine/test_transfer_engine_cross_node.py](max/tests/integration/kv_cache/transfer_engine/test_transfer_engine_cross_node.py)
- [max/tests/integration/kv_cache/transfer_engine/test_transfer_engine_dram.py](max/tests/integration/kv_cache/transfer_engine/test_transfer_engine_dram.py)
- [max/tests/integration/nn/kv_cache/test_cache_params.py](max/tests/integration/nn/kv_cache/test_cache_params.py)
- [max/tests/integration/nn/kv_cache/test_kv_cache_gpu.py](max/tests/integration/nn/kv_cache/test_kv_cache_gpu.py)
- [max/tests/integration/nn/kv_cache/test_kv_cache_manager.py](max/tests/integration/nn/kv_cache/test_kv_cache_manager.py)
- [max/tests/integration/nn/kv_cache/test_mixed_step_split_record.py](max/tests/integration/nn/kv_cache/test_mixed_step_split_record.py)
- [max/tests/integration/nn/kv_cache/test_prefix_cache_hit_counts.py](max/tests/integration/nn/kv_cache/test_prefix_cache_hit_counts.py)
- [max/tests/integration/pipelines/text_generation_pipeline/test_dp_padding.py](max/tests/integration/pipelines/text_generation_pipeline/test_dp_padding.py)
- [max/tests/integration/test_common/simple_kv_cache.py](max/tests/integration/test_common/simple_kv_cache.py)
- [max/tests/integration/unorganized/test_speculative_config.py](max/tests/integration/unorganized/test_speculative_config.py)
- [max/tests/tests/kv_cache/test_capacity.py](max/tests/tests/kv_cache/test_capacity.py)
- [max/tests/tests/kv_cache/test_kv_leaves.py](max/tests/tests/kv_cache/test_kv_leaves.py)
- [max/tests/tests/kv_cache/test_kv_manager_capacity.py](max/tests/tests/kv_cache/test_kv_manager_capacity.py)
- [max/tests/tests/kv_cache/test_registry.py](max/tests/tests/kv_cache/test_registry.py)
- [max/tests/tests/kv_cache/test_transfer_engine_multi_group.py](max/tests/tests/kv_cache/test_transfer_engine_multi_group.py)
- [max/tests/tests/nixl/BUILD.bazel](max/tests/tests/nixl/BUILD.bazel)
- [max/tests/tests/nixl/conftest.py](max/tests/tests/nixl/conftest.py)
- [max/tests/tests/nixl/test_nixl_gpu.py](max/tests/tests/nixl/test_nixl_gpu.py)
- [max/tests/tests/pipelines/lib/test_adaptive_verify_width.py](max/tests/tests/pipelines/lib/test_adaptive_verify_width.py)
- [max/tests/tests/pipelines/lib/test_arch_config.py](max/tests/tests/pipelines/lib/test_arch_config.py)
- [max/tests/tests/pipelines/lib/test_depth_schedule.py](max/tests/tests/pipelines/lib/test_depth_schedule.py)
- [max/tests/tests/pipelines/lib/test_verify_width.py](max/tests/tests/pipelines/lib/test_verify_width.py)
- [max/tests/tests/pipelines/test_block_driver.py](max/tests/tests/pipelines/test_block_driver.py)
- [max/tests/tests/pipelines/test_overlap_bitmask.py](max/tests/tests/pipelines/test_overlap_bitmask.py)
- [max/tests/tests/serve/scheduler/BUILD.bazel](max/tests/tests/serve/scheduler/BUILD.bazel)
- [max/tests/tests/serve/scheduler/conftest.py](max/tests/tests/serve/scheduler/conftest.py)
- [max/tests/tests/serve/scheduler/test_kv_connector_take_metrics.py](max/tests/tests/serve/scheduler/test_kv_connector_take_metrics.py)
- [max/tests/tests/serve/scheduler/test_scheduler.py](max/tests/tests/serve/scheduler/test_scheduler.py)
- [max/tests/tests/serve/scheduler/test_scheduler_metrics.py](max/tests/tests/serve/scheduler/test_scheduler_metrics.py)
- [max/tests/tests/serve/test_metrics.py](max/tests/tests/serve/test_metrics.py)
- [max/tests/tests/serve/test_metrics_exported_names.py](max/tests/tests/serve/test_metrics_exported_names.py)

</details>



This page details the implementation of KV (Key-Value) cache management within the MAX AI inference platform, focusing on the paged KV cache system. It covers core subsystems including block and cache managers, the Jenga block manager, prefix caching, cache parameters, KV connectors and tiered offload, the NIXL transfer engine for cross-node KV movement, and memory planners.

Sources:
- [max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager.py:14-16]()
- [max/python/max/pipelines/kv_cache/paged_kv_cache/block_manager.py:14-16]()

## Paged KV Cache

The MAX AI platform utilizes a paged KV cache, dividing the cache into fixed-size blocks to decouple logical token sequences from physical storage. A lookup table (LUT) maps logical block indices to physical block IDs. Hardware-level acceleration is supported via asynchronous TMA (Tensor Memory Accelerator) operations and specialized cache structures implemented in Mojo [max/kernels/src/kv_cache/types.mojo:13-23]().

Sources:
- [max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager.py:14-16]()
- [max/python/max/pipelines/kv_cache/paged_kv_cache/block_manager.py:14-16]()
- [max/kernels/src/kv_cache/types.mojo:13-23]()

## Block and Cache Managers

The KV cache system relies on two primary managers defined in Python: `BlockManager` and `PagedKVCacheManager`.

### BlockManager

The `BlockManager` [max/python/max/pipelines/kv_cache/paged_kv_cache/block_manager.py:54-70]() manages low-level allocation and deallocation of KV cache blocks across replicas (`device_block_pools`), handles request pinning to specific replicas (`req_to_replica`), and implements cross-replica device prefix copying when enabled.

### PagedKVCacheManager

The `PagedKVCacheManager` [max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager.py:111-175]() orchestrates request-level KV cache operations, interacting with the `BlockManager` to prepare runtime inputs (`lut_table_by_device`, `cache_lengths_by_device`).

Title: Code Entity Workflow for PagedKVCacheManager
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Request TextContext Initialization"] --> B["Claim Request to Replica"]
        B --> C["Allocate Block Slots"]
        C --> D["Retrieve Runtime Inputs"]
        D --> E["Execute Inference Step & Commit"]
        E --> F["Release Request & Blocks"]
    end
    subgraph "CodeEntitySpace"
        A --> T1["TextContext()"]
        B --> T2["PagedKVCacheManager.claim(ctx)"]
        C --> T3["PagedKVCacheManager.alloc(ctx)"]
        D --> T4["PagedKVCacheManager.runtime_inputs()"]
        E --> T5["PagedKVCacheManager.step(ctx)"]
        F --> T6["PagedKVCacheManager.release(ctx)"]
    end
    T3 --> T7["BlockManager.allocate_slots(ctx)"]
```
**Figure 1: Code Entity Workflow for PagedKVCacheManager**

Sources:
- [max/python/max/pipelines/kv_cache/paged_kv_cache/block_manager.py:54-70]()
- [max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager.py:111-175]()

## Jenga Block Manager

The `JengaKVCacheManager` [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_cache_manager.py:83-89]() implements a two-level huge-little block hierarchy inspired by the Jenga design [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_block_manager.py:13-21](), enabling fungible memory sharing across full attention, sliding window, recurrent states, and scratch spaces. Group identity and layout are governed by `KVCacheGroupId` [max/python/max/pipelines/kv_cache/cache_params.py:105-122]().

Sources:
- [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_cache_manager.py:83-89]()
- [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_block_manager.py:13-21]()
- [max/python/max/pipelines/kv_cache/cache_params.py:105-122]()

## Prefix Caching

Prefix caching identifies and reuses common blocks across requests. The `longest_joint_prefix_hit` [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_block_manager.py:34-34]() function evaluates joint prefix hits across leaves, while `compute_block_hashes` [max/python/max/pipelines/kv_cache/paged_kv_cache/_common.py]() generates block identities using configured hashing algorithms (`KVHashAlgo`) [max/python/max/pipelines/kv_cache/cache_params.py:89-90]().

Sources:
- [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_block_manager.py:34-34]()
- [max/python/max/pipelines/kv_cache/cache_params.py:89-90]()

## KV Cache Parameters and Configuration

Parameters are structured via `KVCacheParamInterface` and configuration models. Caching behavior, hash algorithms, and memory tiers are parameterized to support diverse hardware and quantization formats.

Sources:
- [max/python/max/pipelines/kv_cache/cache_params.py:105-122]()

## KV Connectors and Tiered Offload

Connectors offload KV cache blocks to host memory, disk, or remote services using `KVConnector` interfaces.

### DKV Connector
`DKVConnector` [max/python/max/pipelines/kv_cache/connectors/dkv/connector.py:16-21]() acts as a thin shim over the `_DkvClient` [max/python/max/pipelines/kv_cache/connectors/dkv/connector.py:113-119]() FFI surface, delegating block transfers, NIXL agents, and control-plane RPCs to Rust.

Title: DKVConnector and _DkvClient Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["External KV Store Connection"] --> B["Prepare Load Request"]
        B --> C["Load Prepared Blocks"]
        C --> D["Offload KV Blocks"]
        D --> E["Touch Blocks & Telemetry"]
    end
    subgraph "CodeEntitySpace"
        A --> T1["DKVConnector"]
        B --> T2["_DkvClient.prepare_load()"]
        C --> T3["_DkvClient.load_prepared()"]
        D --> T4["_DkvClient.offload()"]
        E --> T5["_DkvClient.touch()"]
    end
    T2 --> F["NIXL_Agent"]
    T3 --> F
    T4 --> F
```
**Figure 2: DKVConnector and _DkvClient Architecture**

Sources:
- [max/python/max/pipelines/kv_cache/connectors/dkv/connector.py:16-119]()

## Transfer Engine (NIXL) and Cross-Node KV Movement

The NIXL transfer engine manages high-performance cross-node and cross-device block transfers using backend selections and environment configuration parameters.

Sources:
- [max/python/max/pipelines/kv_cache/paged_kv_cache/transfer_engine.py:78-101]()

## Memory Planners

Memory planners estimate memory budgets and derive valid sequence lengths using methods such as `JengaKVCacheManager.max_seq_len_fitting_in_cache` and geometry planning utilities (`plan_jenga_geometry`) [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_block_pool.py:76-78]().

Sources:
- [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_cache_manager.py:83-89]()
- [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_block_pool.py:76-78]()

---

# Page: Speculative Decoding and Sampling

# Speculative Decoding and Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mojo/test/mojo-integration/comptime_tuples_e2e.mojo](Mojo/test/mojo-integration/comptime_tuples_e2e.mojo)
- [max/CONTRIBUTING.md](max/CONTRIBUTING.md)
- [max/docs/README.md](max/docs/README.md)
- [max/docs/accuracy-debugging.md](max/docs/accuracy-debugging.md)
- [max/docs/contributing/README.md](max/docs/contributing/README.md)
- [max/docs/contributing/contribution-areas.md](max/docs/contributing/contribution-areas.md)
- [max/docs/contributing/contribution-process.md](max/docs/contributing/contribution-process.md)
- [max/docs/contributing/issue-pr-etiquette.md](max/docs/contributing/issue-pr-etiquette.md)
- [max/docs/design-docs/README.md](max/docs/design-docs/README.md)
- [max/docs/design-docs/amd-printf-lessons-learned.md](max/docs/design-docs/amd-printf-lessons-learned.md)
- [max/docs/design-docs/elementwise-ops.md](max/docs/design-docs/elementwise-ops.md)
- [max/docs/design-docs/genai-paged-attention.md](max/docs/design-docs/genai-paged-attention.md)
- [max/docs/design-docs/matmul-on-blackwell-part-1.md](max/docs/design-docs/matmul-on-blackwell-part-1.md)
- [max/docs/design-docs/matmul-on-blackwell-part-2.md](max/docs/design-docs/matmul-on-blackwell-part-2.md)
- [max/docs/design-docs/matmul-on-blackwell-part-3.md](max/docs/design-docs/matmul-on-blackwell-part-3.md)
- [max/docs/design-docs/matmul-to-flash-attention.md](max/docs/design-docs/matmul-to-flash-attention.md)
- [max/docs/design-docs/uwgmma-flash-decoding.md](max/docs/design-docs/uwgmma-flash-decoding.md)
- [max/docs/development.md](max/docs/development.md)
- [max/docs/kernel-benchmarking.md](max/docs/kernel-benchmarking.md)
- [max/docs/kernel-profiling.md](max/docs/kernel-profiling.md)
- [max/docs/max-benchmarking.md](max/docs/max-benchmarking.md)
- [max/kernels/benchmarks/gpu/nn/bench_acceptance_residual.mojo](max/kernels/benchmarks/gpu/nn/bench_acceptance_residual.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_acceptance_residual.yaml](max/kernels/benchmarks/gpu/nn/bench_acceptance_residual.yaml)
- [max/kernels/benchmarks/gpu/nn/bench_topk.mojo](max/kernels/benchmarks/gpu/nn/bench_topk.mojo)
- [max/kernels/src/nn/attention/gpu/mha_cross.mojo](max/kernels/src/nn/attention/gpu/mha_cross.mojo)
- [max/kernels/src/nn/attention/gpu/sparse_indexer_common.mojo](max/kernels/src/nn/attention/gpu/sparse_indexer_common.mojo)
- [max/kernels/src/nn/sampling/__init__.mojo](max/kernels/src/nn/sampling/__init__.mojo)
- [max/kernels/src/nn/sampling/sampling.mojo](max/kernels/src/nn/sampling/sampling.mojo)
- [max/kernels/src/nn/sampling/topk_fi.mojo](max/kernels/src/nn/sampling/topk_fi.mojo)
- [max/kernels/src/nn/sampling/topk_fi_cluster.mojo](max/kernels/src/nn/sampling/topk_fi_cluster.mojo)
- [max/kernels/src/nn/topk.mojo](max/kernels/src/nn/topk.mojo)
- [max/kernels/src/nn/toppminp_gpu.mojo](max/kernels/src/nn/toppminp_gpu.mojo)
- [max/kernels/test/gpu/kv_cache/test_sliced_add.mojo](max/kernels/test/gpu/kv_cache/test_sliced_add.mojo)
- [max/kernels/test/gpu/linalg/matmul_blackwell_iterative/1_naive_sm100.mojo](max/kernels/test/gpu/linalg/matmul_blackwell_iterative/1_naive_sm100.mojo)
- [max/kernels/test/gpu/nn/test_fused_token_sampling_greedy.mojo](max/kernels/test/gpu/nn/test_fused_token_sampling_greedy.mojo)
- [max/kernels/test/gpu/nn/test_gumbel_argmax_from_probs.mojo](max/kernels/test/gpu/nn/test_gumbel_argmax_from_probs.mojo)
- [max/kernels/test/gpu/nn/test_sparse_indexer_common.mojo](max/kernels/test/gpu/nn/test_sparse_indexer_common.mojo)
- [max/kernels/test/gpu/nn/test_topk_gpu.mojo](max/kernels/test/gpu/nn/test_topk_gpu.mojo)
- [max/kernels/test/gpu/nn/test_topk_topp_masked_probs.mojo](max/kernels/test/gpu/nn/test_topk_topp_masked_probs.mojo)
- [max/kernels/test/gpu/nn/test_topk_topp_sampling_with_dist.mojo](max/kernels/test/gpu/nn/test_topk_topp_sampling_with_dist.mojo)
- [max/kernels/test/gpu/nn/test_toppminp_gpu.mojo](max/kernels/test/gpu/nn/test_toppminp_gpu.mojo)
- [max/mojo/max/gpu/primitives/block.mojo](max/mojo/max/gpu/primitives/block.mojo)
- [max/mojo/max/gpu/primitives/cluster.mojo](max/mojo/max/gpu/primitives/cluster.mojo)
- [max/python/max/nn/_graph_ops/sampling.py](max/python/max/nn/_graph_ops/sampling.py)
- [max/python/max/nn/legacy/sampling/rejection_sampler.py](max/python/max/nn/legacy/sampling/rejection_sampler.py)
- [max/python/max/pipelines/sampling/__init__.py](max/python/max/pipelines/sampling/__init__.py)
- [max/python/max/pipelines/sampling/sampling.py](max/python/max/pipelines/sampling/sampling.py)
- [max/python/max/pipelines/sampling/sampling_config.py](max/python/max/pipelines/sampling/sampling_config.py)
- [max/python/max/pipelines/sampling/sampling_logits_processor.py](max/python/max/pipelines/sampling/sampling_logits_processor.py)
- [max/python/max/pipelines/weights/hf_utils.py](max/python/max/pipelines/weights/hf_utils.py)
- [max/tests/integration/architectures/mistral3/BUILD.bazel](max/tests/integration/architectures/mistral3/BUILD.bazel)
- [max/tests/integration/pipelines/text_generation_pipeline/BUILD.bazel](max/tests/integration/pipelines/text_generation_pipeline/BUILD.bazel)
- [max/tests/integration/pipelines/text_generation_pipeline/test_overlap_scatter_future_token_processor_gpu.py](max/tests/integration/pipelines/text_generation_pipeline/test_overlap_scatter_future_token_processor_gpu.py)
- [max/tests/integration/tools/README.md](max/tests/integration/tools/README.md)
- [max/tests/integration/tools/download_models_for_testing.py](max/tests/integration/tools/download_models_for_testing.py)
- [max/tests/integration/unorganized/sampling/test_stochastic_acceptance_distribution.py](max/tests/integration/unorganized/sampling/test_stochastic_acceptance_distribution.py)
- [max/tests/integration/unorganized/sampling/test_token_sampler.py](max/tests/integration/unorganized/sampling/test_token_sampler.py)
- [max/tests/integration/unorganized/test_huggingface_utilities.py](max/tests/integration/unorganized/test_huggingface_utilities.py)
- [max/tests/tests/graph/BUILD.bazel](max/tests/tests/graph/BUILD.bazel)
- [max/tests/tests/graph/test_uninit_check_e2e.py](max/tests/tests/graph/test_uninit_check_e2e.py)
- [max/tests/tests/graph/uninit_check/env_var_plumbing.py](max/tests/tests/graph/uninit_check/env_var_plumbing.py)
- [max/tests/tests/graph/uninit_check/read_uninit_op/__init__.mojo](max/tests/tests/graph/uninit_check/read_uninit_op/__init__.mojo)
- [max/tests/tests/graph/uninit_check/well_behaved_model.py](max/tests/tests/graph/uninit_check/well_behaved_model.py)
- [max/tests/tests/nn/BUILD.bazel](max/tests/tests/nn/BUILD.bazel)
- [max/tests/tests/nn/test_sampling_gpu.py](max/tests/tests/nn/test_sampling_gpu.py)

</details>



This page details the implementation of speculative decoding and token sampling within the MAX AI platform. It covers unified draft models (such as EAGLE, MTP, DFlash, and DSpark), sequential and block execution drivers, rejection sampling mechanics, sampling logits processors, pseudorandom number generator (RNG) seed management, and GPU-optimized top-k/top-p/min-p sampling kernels including their interaction with structured output bitmasks.

## Unified Draft Models: EAGLE, MTP, and Block Drafts

The MAX platform supports speculative decoding via unified graph architectures that co-locate draft proposal models and target verification models. These models avoid host-device roundtrips during verification by executing the proposer and target within a single compiled graph workflow.

### Architectural Variants

- `SequentialDriver` orchestrates token generation for sequential methods like EAGLE and Multi-Token Prediction (MTP). It manages phases such as merge, verify, mask, accept, shift, propose, and pack [max/python/max/pipelines/speculative/driver.py:13-19]().
- `BlockDriver` manages block speculative decoding methods like DFlash and DSpark. Unlike sequential models that loop step-by-step, block draft methods spend their token budget in a single parallel forward pass over the anchor token followed by mask tokens [max/python/max/pipelines/speculative/block_driver.py:13-19]().
- `SpeculativeConfig` controls selection via parameters like `speculative_method` (e.g., `"eagle"`, `"mtp"`, `"dflash"`, `"dspark"`) and `num_speculative_tokens` [max/python/max/pipelines/speculative/config.py:119-146]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["Speculative Generation Request"] --> B["Unified Spec-Decode Pipeline"];
    end

    subgraph Code Entity Space
        B --> C["SpeculativeConfig max/python/max/pipelines/speculative/config.py:84-115"];
        C --> D["SequentialDriver max/python/max/pipelines/speculative/driver.py:104-104"];
        C --> E["BlockDriver max/python/max/pipelines/speculative/block_driver.py:91-91"];
        D --> F["SequentialProposer max/python/max/pipelines/speculative/driver.py:105-105"];
        E --> G["BlockProposer max/python/max/pipelines/speculative/block_driver.py:92-92"];
        D --> H["Verification Target max/python/max/pipelines/speculative/spec_target.py"];
    end
```
**Diagram: Mapping Speculative Systems to Code Entities**
Sources: [max/python/max/pipelines/speculative/config.py:84-115](), [max/python/max/pipelines/speculative/driver.py:104-106](), [max/python/max/pipelines/speculative/block_driver.py:91-93]()

Sources: [max/python/max/pipelines/speculative/config.py:84-146](), [max/python/max/pipelines/speculative/driver.py:13-32](), [max/python/max/pipelines/speculative/block_driver.py:13-27]()

## Rejection Sampling and Acceptance Mechanics

Rejection sampling determines whether drafted token sequences are accepted by the target model. The pipeline implements several acceptance samplers depending on the decoding policy.

### Acceptance Samplers

- `greedy_acceptance_sampler` evaluates whether a draft token matches the target model's greedy argmax prediction [max/tests/tests/nn/test_sampling_gpu.py:156-157]().
- `stochastic_acceptance_sampler` performs probabilistic acceptance using likelihood ratios derived from target and draft probability distributions.
- `synthetic_acceptance_sampler` estimates acceptance rates without full target forward evaluations [max/python/max/pipelines/sampling/sampling.py:44-51]().

### Seed Management

RNG streams for rejection sampling and multinomial recovery draws require distinct domain tagging to prevent correlation and token repetition across batch elements and steps [max/python/max/nn/sampling/rejection_sampler.py:39-75]().

- `_seed_offset` computes sequence seeds using a golden gamma multiplier (`_SEED_GOLDEN_GAMMA = 0x9E3779B97F4A7C15`) [max/python/max/nn/sampling/rejection_sampler.py:42-42]().
- `_draft_step_seed` assigns per-step draft proposal seeds.
- Domain tags such as `_SEED_DOMAIN_RECOVERY`, `_SEED_DOMAIN_VERDICT`, `_SEED_DOMAIN_BONUS`, and `_SEED_DOMAIN_COIN` isolate independent RNG streams within graph execution [max/python/max/nn/sampling/rejection_sampler.py:46-68]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["RNG Seed & Step Index"] --> B["Domain-Isolated Stream Generation"];
    end

    subgraph Code Entity Space
        B --> C["_seed_offset max/python/max/nn/sampling/rejection_sampler.py:77-96"];
        C --> D["_draft_step_seed max/python/max/nn/sampling/rejection_sampler.py:99-104"];
        C --> E["_recovery_row_offset max/python/max/nn/sampling/rejection_sampler.py:106-114"];
        C --> F["_set_domain_seed max/python/max/nn/sampling/rejection_sampler.py:116-124"];
        F --> G["_SEED_DOMAIN_VERDICT max/python/max/nn/sampling/rejection_sampler.py:54-54"];
        F --> H["_SEED_DOMAIN_COIN max/python/max/nn/sampling/rejection_sampler.py:67-67"];
    end
```
**Diagram: RNG Seed Management Code Mapping**
Sources: [max/python/max/nn/sampling/rejection_sampler.py:39-124]()

Sources: [max/python/max/pipelines/sampling/sampling.py:44-51](), [max/python/max/nn/sampling/rejection_sampler.py:39-124](), [max/tests/tests/nn/test_sampling_gpu.py:156-190]()

## Sampling Logits Processors and Structured Output Interaction

Logits processors apply penalties, truncation, and constraints to model output logits prior to sampling execution.

### Processor Pipeline & Configuration

- `SamplingConfig` defines vocabulary types, structured output flags, and penalties [max/python/max/pipelines/sampling/sampling_config.py:144-166]().
- `TopKSampler` applies frequency penalties, repetition penalties, min-tokens masks, and structured output bitmasks before invoking top-k, top-p, or min-p samplers [max/python/max/pipelines/sampling/sampling.py:174-189]().
- `MinPSampler` filters logits based on a relative minimum probability threshold [max/tests/tests/nn/test_sampling_gpu.py:113-154]().
- Packed int32 bitmasks (1 bit per token, 32 tokens per word) are applied directly via `apply_packed_bitmask` in a single fused GPU pass to enforce constrained output grammars without CPU overhead [max/python/max/pipelines/sampling/sampling.py:126-138]().

Sources: [max/python/max/pipelines/sampling/sampling.py:126-189](), [max/python/max/pipelines/sampling/sampling_config.py:144-166](), [max/tests/tests/nn/test_sampling_gpu.py:84-154]()

## Top-K, Top-P, and Min-P Sampling Kernels

GPU-accelerated sampling relies on specialized Mojo kernels for reduction and search.

### Kernel Implementations

- `topk_fi.mojo` implements a float-integer packed top-K kernel that tracks values and indices within single registers [max/kernels/src/nn/sampling/topk_fi.mojo:13-13](). It includes `_block_minmax` [max/kernels/src/nn/sampling/topk_fi.mojo:110-147]() and `_block_reduce_pivot_bounds` [max/kernels/src/nn/sampling/topk_fi.mojo:150-188]() for fused block-level reductions.
- `topk_fi_cluster.mojo` provides cluster-launched variants that spread row reductions across thread-block clusters via distributed shared memory (`cluster_allreduce`, `cluster_allgather`) [max/kernels/src/nn/sampling/topk_fi_cluster.mojo:13-33]().
- `topk_wrapper` in `topoppminp_gpu.mojo` handles top-p and min-p thresholding calculations alongside stage-1 top-k reductions [max/kernels/src/nn/toppminp_gpu.mojo:45-89]().

Sources: [max/kernels/src/nn/sampling/topk_fi.mojo:13-188](), [max/kernels/src/nn/sampling/topk_fi_cluster.mojo:13-43](), [max/kernels/src/nn/toppminp_gpu.mojo:45-89](), [max/kernels/src/nn/topk.mojo:1-167]()

---

# Page: Rust KV Components (rust_kv)

# Rust KV Components (rust_kv)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [MODULE.bazel](MODULE.bazel)
- [Mojo/include/Mojo/ToolCommon/PassManagerConfigOptions.h](Mojo/include/Mojo/ToolCommon/PassManagerConfigOptions.h)
- [Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/LLVMIRDowngradePass.h](Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/LLVMIRDowngradePass.h)
- [Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/PointerRewriter.h](Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/PointerRewriter.h)
- [Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/SetFunctionAttributes.h](Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/SetFunctionAttributes.h)
- [Mojo/lib/Compiler/ObjectCompiler/MCLinker.cpp](Mojo/lib/Compiler/ObjectCompiler/MCLinker.cpp)
- [Mojo/lib/Compiler/ObjectCompiler/ObjectCompiler.cpp](Mojo/lib/Compiler/ObjectCompiler/ObjectCompiler.cpp)
- [Mojo/lib/ToolCommon/PassManagerConfigOptions.cpp](Mojo/lib/ToolCommon/PassManagerConfigOptions.cpp)
- [Mojo/tools/kgen-llvm-opt/kgen-llvm-opt.cpp](Mojo/tools/kgen-llvm-opt/kgen-llvm-opt.cpp)
- [bazel/common.MODULE.bazel](bazel/common.MODULE.bazel)
- [bazel/internal/BUILD.bazel](bazel/internal/BUILD.bazel)
- [bazel/public-patches/jemalloc-no-debug.patch](bazel/public-patches/jemalloc-no-debug.patch)
- [bazel/public-patches/jemalloc-no-private-namespace.patch](bazel/public-patches/jemalloc-no-private-namespace.patch)
- [bazel/public-patches/llvm-hexagon-qfp-pair-refill.patch](bazel/public-patches/llvm-hexagon-qfp-pair-refill.patch)
- [bazel/public-patches/llvm.MODULE.bazel](bazel/public-patches/llvm.MODULE.bazel)
- [max/docs/site/serve/metrics.mdx](max/docs/site/serve/metrics.mdx)
- [max/python/max/nn/kv_cache/metrics.py](max/python/max/nn/kv_cache/metrics.py)
- [max/python/max/pipelines/kv_cache/connectors/dkv/connector.py](max/python/max/pipelines/kv_cache/connectors/dkv/connector.py)
- [max/python/max/pipelines/kv_cache/connectors/null_connector.py](max/python/max/pipelines/kv_cache/connectors/null_connector.py)
- [max/python/max/pipelines/kv_cache/kv_connector.py](max/python/max/pipelines/kv_cache/kv_connector.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/block_manager.py](max/python/max/pipelines/kv_cache/paged_kv_cache/block_manager.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager.py](max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_block_manager.py](max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_block_manager.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_cache_manager.py](max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_cache_manager.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/kv_group_coordinator.py](max/python/max/pipelines/kv_cache/paged_kv_cache/kv_group_coordinator.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/recurrent_coordinator.py](max/python/max/pipelines/kv_cache/paged_kv_cache/recurrent_coordinator.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/scratch_coordinator.py](max/python/max/pipelines/kv_cache/paged_kv_cache/scratch_coordinator.py)
- [max/python/max/pipelines/kv_cache/registry.py](max/python/max/pipelines/kv_cache/registry.py)
- [max/python/max/serve/pipelines/BUILD.bazel](max/python/max/serve/pipelines/BUILD.bazel)
- [max/python/max/serve/scheduler/BUILD.bazel](max/python/max/serve/scheduler/BUILD.bazel)
- [max/python/max/serve/scheduler/dp_padding.py](max/python/max/serve/scheduler/dp_padding.py)
- [max/python/max/serve/scheduler/text_generation_scheduler.py](max/python/max/serve/scheduler/text_generation_scheduler.py)
- [max/python/max/serve/scheduler/utils.py](max/python/max/serve/scheduler/utils.py)
- [max/python/max/serve/telemetry/common.py](max/python/max/serve/telemetry/common.py)
- [max/python/max/serve/telemetry/metrics.py](max/python/max/serve/telemetry/metrics.py)
- [max/tests/integration/architectures/qwen3vl/tests/test_text_attention.py](max/tests/integration/architectures/qwen3vl/tests/test_text_attention.py)
- [max/tests/integration/kv_cache/jenga/test_jenga_block_manager.py](max/tests/integration/kv_cache/jenga/test_jenga_block_manager.py)
- [max/tests/integration/kv_cache/jenga/test_jenga_cache_manager.py](max/tests/integration/kv_cache/jenga/test_jenga_cache_manager.py)
- [max/tests/integration/kv_cache/jenga/test_jenga_connector.py](max/tests/integration/kv_cache/jenga/test_jenga_connector.py)
- [max/tests/integration/kv_cache/jenga/test_kv_group_coordinator.py](max/tests/integration/kv_cache/jenga/test_kv_group_coordinator.py)
- [max/tests/integration/kv_cache/jenga/test_scratch_leaf.py](max/tests/integration/kv_cache/jenga/test_scratch_leaf.py)
- [max/tests/integration/kv_cache/jenga/test_state_checkpoints.py](max/tests/integration/kv_cache/jenga/test_state_checkpoints.py)
- [max/tests/integration/kv_cache/test_kv_cache_distributed_gpu.py](max/tests/integration/kv_cache/test_kv_cache_distributed_gpu.py)
- [max/tests/integration/kv_cache/test_kv_cache_manager_distributed_gpu.py](max/tests/integration/kv_cache/test_kv_cache_manager_distributed_gpu.py)
- [max/tests/integration/kv_cache/test_prefix_caching.py](max/tests/integration/kv_cache/test_prefix_caching.py)
- [max/tests/integration/nn/kv_cache/test_kv_cache_gpu.py](max/tests/integration/nn/kv_cache/test_kv_cache_gpu.py)
- [max/tests/integration/nn/kv_cache/test_kv_cache_manager.py](max/tests/integration/nn/kv_cache/test_kv_cache_manager.py)
- [max/tests/integration/nn/kv_cache/test_prefix_cache_hit_counts.py](max/tests/integration/nn/kv_cache/test_prefix_cache_hit_counts.py)
- [max/tests/integration/pipelines/text_generation_pipeline/test_dp_padding.py](max/tests/integration/pipelines/text_generation_pipeline/test_dp_padding.py)
- [max/tests/tests/kv_cache/test_kv_manager_capacity.py](max/tests/tests/kv_cache/test_kv_manager_capacity.py)
- [max/tests/tests/kv_cache/test_registry.py](max/tests/tests/kv_cache/test_registry.py)
- [max/tests/tests/serve/scheduler/test_kv_connector_take_metrics.py](max/tests/tests/serve/scheduler/test_kv_connector_take_metrics.py)
- [max/tests/tests/serve/scheduler/test_scheduler.py](max/tests/tests/serve/scheduler/test_scheduler.py)
- [max/tests/tests/serve/scheduler/test_scheduler_metrics.py](max/tests/tests/serve/scheduler/test_scheduler_metrics.py)
- [max/tests/tests/serve/test_metrics.py](max/tests/tests/serve/test_metrics.py)
- [max/tests/tests/serve/test_metrics_exported_names.py](max/tests/tests/serve/test_metrics_exported_names.py)
- [rust_kv/Cargo.lock](rust_kv/Cargo.lock)
- [rust_kv/kv-tier-connector/BUILD.bazel](rust_kv/kv-tier-connector/BUILD.bazel)
- [rust_kv/kv-tier-connector/Cargo.toml](rust_kv/kv-tier-connector/Cargo.toml)
- [rust_kv/kv-tier-connector/src/connector.rs](rust_kv/kv-tier-connector/src/connector.rs)
- [rust_kv/kv-tier-connector/src/disk_tier.rs](rust_kv/kv-tier-connector/src/disk_tier.rs)

</details>



## Purpose and Scope

`rust_kv` is the Rust workspace used by MAX’s native tiered KV connector. Its connector coordinates a host block pool, a disk tier, and background transfer lanes; Python configures and invokes it through the `kv_tier_connector` extension. The scheduler receives transfer handles and waits for completion before allowing a request to read transferred KV data. [rust_kv/kv-tier-connector/src/connector.rs:13-24](), [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:14-38]()

This page covers the Rust connector behavior visible in the supplied source, its Python-facing configuration and shim, and the Cargo-to-Bazel dependency setup. The provided source does not include the implementations of `kv-core` hashing or block-pool internals, the PyO3 module definition, or `max-profiler`’s FFI implementation; those details are therefore not inferred here. [rust_kv/kv-tier-connector/src/connector.rs:31-40](), [MODULE.bazel:10-24]()

**System-to-code map: Python tiering and native connector**

```mermaid
flowchart LR
    Config["KVConnectorConfig"]
    Shim["tier_connector.py"]
    Import["import kv_tier_connector"]
    Native["TierConnector"]
    Pool["JengaBlockPool"]
    Disk["DiskTier"]
    Lanes["TransferLane"]
    Result["TransferResult"]
    Config --> Shim
    Shim --> Import
    Import --> Native
    Native --> Pool
    Native --> Disk
    Native --> Lanes
    Native --> Result
```

Sources: [max/python/max/pipelines/kv_cache/config.py:128-159](), [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:146-167](), [rust_kv/kv-tier-connector/src/connector.rs:31-55]()

---

## Cargo Workspace Layout and Bazel Integration

The repository’s Bazel module resolves Rust dependencies for `rust_kv` from the workspace’s own `Cargo.toml` and `Cargo.lock` using `rules_rs`’s `crate.from_cargo` extension. The configured platform triples are Apple Silicon macOS, Linux AArch64, and Linux x86-64. [MODULE.bazel:10-24]()

The module registers a PyO3 toolchain alongside the Mojo and C++ toolchains. This establishes PyO3 as part of the repository’s toolchain setup, but the supplied material does not show the Rust crate targets or the exact Bazel rules that build the extension. [MODULE.bazel:44-49]()

| Build concern | Repository evidence |
|---|---|
| Rust dependency resolution | `crate.from_cargo` uses `//rust_kv:Cargo.toml` and `//rust_kv:Cargo.lock`. [MODULE.bazel:10-17]() |
| Platform dependency resolution | `platform_triples` lists `aarch64-apple-darwin`, `aarch64-unknown-linux-gnu`, and `x86_64-unknown-linux-gnu`. [MODULE.bazel:18-23]() |
| PyO3 toolchain | `//bazel/internal:pyo3_toolchain` is registered with the other toolchains. [MODULE.bazel:44-49]() |
| Bazel invocation | `tools/bazel` rejects direct invocation unless Bazel is run through the repository wrapper. [tools/bazel:5-8]() |

**Build-system relationship: Cargo manifest to Bazel repository**

```mermaid
flowchart LR
    CargoToml["rust_kv/Cargo.toml"]
    CargoLock["rust_kv/Cargo.lock"]
    CrateExtension["rules_rs crate.from_cargo"]
    CratesRepo["@crates"]
    PyO3["//bazel/internal:pyo3_toolchain"]
    Bazel["Bazel targets"]
    CargoToml --> CrateExtension
    CargoLock --> CrateExtension
    CrateExtension --> CratesRepo
    PyO3 --> Bazel
    CratesRepo --> Bazel
```

Sources: [MODULE.bazel:10-24](), [MODULE.bazel:44-49](), [tools/bazel:5-8]()

---

## `kv-core`: Block Pool, Hashing, and Prefix-Hit Geometry

The supplied Rust connector imports `JengaBlockPool` and `PoolOptions` from `kv_core::pool::block_pool`; it uses the pool to look up hashes, allocate host blocks, and free blocks. The provided excerpt does not include the `kv-core` implementation, so its hashing algorithms, pool geometry, and prefix-hit rules cannot be documented precisely from this source set. [rust_kv/kv-tier-connector/src/connector.rs:31-32]()

### Block Pool and Hashing

The connector’s Rust-side identity types include `BlockHash` and `LeafHash`. A `LeafHash` combines a leaf index with a block hash, allowing residency and transfer work to be tracked per cache leaf. The connector asks the host pool for a matching hash and checks `DiskTier` when the host pool has no match. [rust_kv/kv-tier-connector/src/connector.rs:38-40](), [rust_kv/kv-tier-connector/src/connector.rs:80-87](), [rust_kv/kv-tier-connector/src/connector.rs:148-161]()

For an onload, `plan_load` validates that the hash lists and destination block lists match the number of leaves, and that each leaf has enough destination blocks. It then verifies that each requested hash is still present in either the host pool or disk tier; a hash missing from both produces a transfer failure. [rust_kv/kv-tier-connector/src/connector.rs:118-132](), [rust_kv/kv-tier-connector/src/connector.rs:133-163]()

### Prefix-Hit Geometry

The Python tier connector describes a division of responsibility: the native connector reports which blocks it holds and loads the blocks it is given, while Python applies prefix-hit rules using `max._kv_core`. The native connector does not determine attention shape, window widths, or null-block semantics. [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:23-29]()

The connector’s transfer result represents device blocks per leaf as nested vectors. This accommodates different transfer depths across leaves—for example, when a leaf is already host-resident or cannot obtain a free host block. [rust_kv/kv-tier-connector/src/connector.rs:42-54]()

Sources: [rust_kv/kv-tier-connector/src/connector.rs:31-40](), [rust_kv/kv-tier-connector/src/connector.rs:42-54](), [rust_kv/kv-tier-connector/src/connector.rs:80-87](), [rust_kv/kv-tier-connector/src/connector.rs:118-163](), [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:23-29]()

---

## `kv-tier-connector`: Disk/Host/GPU Tiering and Copy Engine

`kv-tier-connector` is the native implementation behind the `rust_tiered` connector type and the retired `tiered` alias. Its host block pool, disk tier, and copy engine run on native OS threads. Python’s shim states that the extension releases the GIL on the hot path. [rust_kv/kv-tier-connector/src/connector.rs:13-24](), [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:14-21]()

### Host Staging Allocation Strategies

`KVConnectorConfig` carries the connector type and connector settings. Its `host_staging_alloc` field defaults to `registered`. The documented `registered` strategy maps ordinary host memory and registers it with the GPU; the `driver` strategy allocates staging memory from the GPU driver in chunks. The configuration documentation notes that driver allocation also requires `HSA_USERPTR_FOR_PAGED_MEM=0` on AMD. [max/python/max/pipelines/kv_cache/config.py:128-140](), [max/python/max/pipelines/kv_cache/config.py:172-186]()

The Python shim owns the host staging region and passes its chunk addresses, device buffer pointers, and compute queues to the native connector. [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:45-47]()

### Copy Engine and Transfer Backends

`load` and `offload` perform host-pool bookkeeping on the scheduler thread, then delegate copies and disk I/O to background lanes. A load returns a `Counter` that the scheduler polls; the request remains cordoned until the transfer completes, preventing a forward pass from reading KV that has not arrived. [rust_kv/kv-tier-connector/src/connector.rs:17-24]()

A `TransferResult` includes the per-leaf device blocks that the manager pins, a completion counter, and an `already_held` count for blocks that were already in the host tier. The scheduler-side caller can distinguish already-resident blocks from blocks dropped because the pool had no room. [rust_kv/kv-tier-connector/src/connector.rs:42-55]()

The Python shim documents a copy-lane design with separate H2D and D2H auxiliary streams per device. Each lane synchronizes its copy before proceeding to the next block; the H2D lane count is configurable through `num_h2d_onload_lanes`, defaulting to one. [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:39-43]()

**Transfer path: planning, asynchronous work, and completion**

```mermaid
sequenceDiagram
    participant Scheduler as "Scheduler thread"
    participant Connector as "kv_tier_connector"
    participant Pool as "JengaBlockPool"
    participant Disk as "DiskTier"
    participant Lane as "TransferLane"
    participant Device as "Device KV blocks"

    Scheduler->>Connector: "load or offload"
    Connector->>Pool: "lookup / allocate / pin bookkeeping"
    Connector->>Disk: "check disk residency when needed"
    Connector->>Lane: "submit copy or disk work"
    Connector-->>Scheduler: "TransferResult and Counter"
    Scheduler->>Scheduler: "poll Counter; cordon request"
    Lane->>Device: "copy KV blocks"
    Lane-->>Scheduler: "completion event"
    Scheduler->>Pool: "reclaim completed host blocks"
    Scheduler->>Scheduler: "allow request to proceed"
```

Sources: [rust_kv/kv-tier-connector/src/connector.rs:17-24](), [rust_kv/kv-tier-connector/src/connector.rs:31-55](), [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:30-43]()

---

## PyO3 Bindings and Python Consumers

The Python `tier_connector.py` module is a shim over the native `kv_tier_connector` extension. It lazily imports the extension through `_native_connector_class`; if the module is absent, it raises a `ValueError` indicating that the build does not ship the required extension. [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:146-167]()

The native connector’s `load` and `offload` operations run through PyO3 with the GIL released, according to both the Python shim’s module documentation and the Rust connector’s documentation. The provided files do not show the PyO3 class or method definitions themselves. [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:14-21](), [rust_kv/kv-tier-connector/src/connector.rs:17-20]()

### Connector Configuration

`KVConnectorConfig` is a frozen Pydantic configuration model with `extra="allow"`. Its `type` defaults to `KVConnectorType.null`; the model also defines host offload capacity and staging allocation settings. The `type` validator handles the removed `"mojo_tiered"` value specially before Pydantic’s enum validation. [max/python/max/pipelines/kv_cache/config.py:128-159](), [max/python/max/pipelines/kv_cache/config.py:161-186]()

### Native Extension Loading

The shim imports `kv_tier_connector` dynamically and only when its native connector class is requested. This allows importing the Python shim without immediately loading the optional extension. [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:146-167]()

Sources: [max/python/max/pipelines/kv_cache/config.py:128-186](), [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:14-21](), [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:146-167](), [rust_kv/kv-tier-connector/src/connector.rs:17-20]()

---

## `max-profiler` FFI Shim

The supplied file list identifies `rust_kv/max-profiler/BUILD.bazel`, but its contents and the Rust profiler implementation are not included. The available source therefore does not establish the FFI surface, profiling functions, or how profiler events are connected to Python. [rust_kv/kv-tier-connector/src/connector.rs:1-12]()

Sources: [rust_kv/kv-tier-connector/src/connector.rs:1-12]()

---

# Page: GPU Kernel API and Quantization

# GPU Kernel API and Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [max/kernels/benchmarks/gpu/nn/bench_mla_decode_sparse_rows_amd.mojo](max/kernels/benchmarks/gpu/nn/bench_mla_decode_sparse_rows_amd.mojo)
- [max/kernels/src/graph_compiler/builtin_kernels/attention.mojo](max/kernels/src/graph_compiler/builtin_kernels/attention.mojo)
- [max/kernels/src/graph_compiler/builtin_kernels/conv.mojo](max/kernels/src/graph_compiler/builtin_kernels/conv.mojo)
- [max/kernels/src/graph_compiler/builtin_kernels/gather_scatter.mojo](max/kernels/src/graph_compiler/builtin_kernels/gather_scatter.mojo)
- [max/kernels/src/graph_compiler/builtin_kernels/kernels.mojo](max/kernels/src/graph_compiler/builtin_kernels/kernels.mojo)
- [max/kernels/src/graph_compiler/builtin_kernels/kv_cache.mojo](max/kernels/src/graph_compiler/builtin_kernels/kv_cache.mojo)
- [max/kernels/src/graph_compiler/builtin_kernels/linalg.mojo](max/kernels/src/graph_compiler/builtin_kernels/linalg.mojo)
- [max/kernels/src/graph_compiler/builtin_kernels/quantization.mojo](max/kernels/src/graph_compiler/builtin_kernels/quantization.mojo)
- [max/kernels/src/graph_compiler/builtin_kernels/reductions.mojo](max/kernels/src/graph_compiler/builtin_kernels/reductions.mojo)
- [max/kernels/src/graph_compiler/builtin_kernels/rowwise_normalization.mojo](max/kernels/src/graph_compiler/builtin_kernels/rowwise_normalization.mojo)
- [max/kernels/src/layout/tensor_core.mojo](max/kernels/src/layout/tensor_core.mojo)
- [max/kernels/src/linalg/block_scaled_quantization.mojo](max/kernels/src/linalg/block_scaled_quantization.mojo)
- [max/kernels/src/linalg/fp8_quantization.mojo](max/kernels/src/linalg/fp8_quantization.mojo)
- [max/kernels/src/linalg/matmul/gpu/_multistage_gemm_gpu.mojo](max/kernels/src/linalg/matmul/gpu/_multistage_gemm_gpu.mojo)
- [max/kernels/src/nn/_ragged_utils.mojo](max/kernels/src/nn/_ragged_utils.mojo)
- [max/kernels/src/nn/attention/gpu/mla_graph.mojo](max/kernels/src/nn/attention/gpu/mla_graph.mojo)
- [max/kernels/src/nn/fused_qk_rope.mojo](max/kernels/src/nn/fused_qk_rope.mojo)
- [max/kernels/src/nn/gather_scatter.mojo](max/kernels/src/nn/gather_scatter.mojo)
- [max/kernels/src/nn/index_tensor.mojo](max/kernels/src/nn/index_tensor.mojo)
- [max/kernels/src/nn/kv_cache.mojo](max/kernels/src/nn/kv_cache.mojo)
- [max/kernels/src/nn/kv_cache_gather.mojo](max/kernels/src/nn/kv_cache_gather.mojo)
- [max/kernels/src/nn/kv_cache_ragged.mojo](max/kernels/src/nn/kv_cache_ragged.mojo)
- [max/kernels/src/nn/normalization.mojo](max/kernels/src/nn/normalization.mojo)
- [max/kernels/src/nn/rope.mojo](max/kernels/src/nn/rope.mojo)
- [max/kernels/src/nn/rope_split_store.mojo](max/kernels/src/nn/rope_split_store.mojo)
- [max/kernels/src/nn/slice.mojo](max/kernels/src/nn/slice.mojo)
- [max/kernels/src/nn/split.mojo](max/kernels/src/nn/split.mojo)
- [max/kernels/src/quantization/per_channel_grouped_4bit.mojo](max/kernels/src/quantization/per_channel_grouped_4bit.mojo)
- [max/kernels/src/quantization/qmatmul.mojo](max/kernels/src/quantization/qmatmul.mojo)
- [max/kernels/src/quantization/qmatmul_gpu.mojo](max/kernels/src/quantization/qmatmul_gpu.mojo)
- [max/kernels/src/quantization/qmatmul_k.mojo](max/kernels/src/quantization/qmatmul_k.mojo)
- [max/kernels/test/buffer/BUILD.bazel](max/kernels/test/buffer/BUILD.bazel)
- [max/kernels/test/buffer/test_foreach_fusion_tile_gpu.mojo](max/kernels/test/buffer/test_foreach_fusion_tile_gpu.mojo)
- [max/kernels/test/buffer/test_partial_load_store.mojo](max/kernels/test/buffer/test_partial_load_store.mojo)
- [max/kernels/test/buffer/test_tile_codegen_elementwise_fusion.mojo](max/kernels/test/buffer/test_tile_codegen_elementwise_fusion.mojo)
- [max/kernels/test/gpu/layout/BUILD.bazel](max/kernels/test/gpu/layout/BUILD.bazel)
- [max/kernels/test/gpu/linalg/matmul_blackwell_iterative/BUILD.bazel](max/kernels/test/gpu/linalg/matmul_blackwell_iterative/BUILD.bazel)
- [max/kernels/test/gpu/linalg/test_multistage_gemm_epilogue_owners.mojo](max/kernels/test/gpu/linalg/test_multistage_gemm_epilogue_owners.mojo)
- [max/kernels/test/gpu/linalg/test_multistage_gemm_kernel.mojo](max/kernels/test/gpu/linalg/test_multistage_gemm_kernel.mojo)
- [max/kernels/test/gpu/linalg/test_multistage_gemm_split_k.mojo](max/kernels/test/gpu/linalg/test_multistage_gemm_split_k.mojo)
- [max/kernels/test/gpu/linalg/test_multistage_mma_tile_iter.mojo](max/kernels/test/gpu/linalg/test_multistage_mma_tile_iter.mojo)
- [max/kernels/test/gpu/nn/test_mla_decode_sparse_kv_fp8_gather.mojo](max/kernels/test/gpu/nn/test_mla_decode_sparse_kv_fp8_gather.mojo)
- [max/kernels/test/gpu/nn/test_mla_prefill_sparse_kv_fp8_gather.mojo](max/kernels/test/gpu/nn/test_mla_prefill_sparse_kv_fp8_gather.mojo)
- [max/kernels/test/gpu/quantization/BUILD.bazel](max/kernels/test/gpu/quantization/BUILD.bazel)
- [max/kernels/test/gpu/quantization/test_grouped_nvfp4_quantization.mojo](max/kernels/test/gpu/quantization/test_grouped_nvfp4_quantization.mojo)
- [max/kernels/test/gpu/quantization/test_multistage_gemm_q.mojo](max/kernels/test/gpu/quantization/test_multistage_gemm_q.mojo)
- [max/kernels/test/gpu/quantization/test_scaled_fp8_quantization.mojo](max/kernels/test/gpu/quantization/test_scaled_fp8_quantization.mojo)
- [max/kernels/test/gpu/quantization/test_scaled_fp8_quantization_pdl.mojo](max/kernels/test/gpu/quantization/test_scaled_fp8_quantization_pdl.mojo)
- [max/kernels/test/internal_utils/test_measure.mojo](max/kernels/test/internal_utils/test_measure.mojo)
- [max/kernels/test/linalg/test_matrix.mojo](max/kernels/test/linalg/test_matrix.mojo)
- [max/kernels/test/quantization/test_per_channel_grouped_4bit.mojo](max/kernels/test/quantization/test_per_channel_grouped_4bit.mojo)
- [max/kernels/test/quantization/test_qmatmul_k.mojo](max/kernels/test/quantization/test_qmatmul_k.mojo)
- [max/tests/integration/nn/test_grouped_matmul_row_invariance_gpu.py](max/tests/integration/nn/test_grouped_matmul_row_invariance_gpu.py)
- [max/tests/tests/kv_cache/test_fp4_matmul.py](max/tests/tests/kv_cache/test_fp4_matmul.py)

</details>



## Purpose and Scope

This document details the MAX framework's GPU kernel registration system, MOGG (Modular Optimized Graph Gearing) API, KV cache implementations, and quantization strategies (FP8, FP4/MXFP, GGUF) used to accelerate model execution across NVIDIA Hopper, Blackwell, and AMD CDNA architectures.

Sources: [max/kernels/src/graph_compiler/builtin_kernels/kernels.mojo:1-196](), [max/kernels/src/graph_compiler/builtin_kernels/linalg.mojo:1-185]()

---

## MOGG Kernel API Registration System

The MOGG Kernel API enables defining performant custom GPU kernels in Mojo and registering them into the MAX graph compilation pipeline. Operators are exposed via string-based registration decorators that bridge MAX graph execution to native Mojo kernel structs.

### Kernel Registration and Execution

Registration binds Mojo implementations to graph op identifiers using `@extensibility.register` [max/kernels/src/graph_compiler/builtin_kernels/linalg.mojo:136-136](). Composite operations like `MatmulFusedPartialRMSNorm` [max/kernels/src/graph_compiler/builtin_kernels/linalg.mojo:137-142]() and `MLAKPoolExpandTopK` [max/kernels/src/graph_compiler/builtin_kernels/attention.mojo:172-175]() package multiple functional steps into a single GPU invocation.

Diagram: MOGG Kernel Registration and Invocation Architecture (Natural Language to Code Entities)
```mermaid
graph TB
  subgraph "GraphCompilerLayer"
    MO["mo.composite.matmul_fused_partial_rms_norm\n(max/kernels/src/graph_compiler/builtin_kernels/linalg.mojo)"]
    KPOOL_OP["attention.mla.kpool.expand_topk\n(max/kernels/src/graph_compiler/builtin_kernels/attention.mojo)"]
  end

  subgraph "MOGGRegistry"
    REG["extensibility.register\n(max/kernels/src/graph_compiler/builtin_kernels/linalg.mojo)"]
    EXEC["MatmulFusedPartialRMSNorm.execute\n(max/kernels/src/graph_compiler/builtin_kernels/linalg.mojo)"]
    KPOOL_EXEC["MLAKPoolExpandTopK.execute\n(max/kernels/src/graph_compiler/builtin_kernels/attention.mojo)"]
  end

  subgraph "KernelDispatch"
    GEMV["gemv_and_partial_norm\n(max/kernels/src/nn/gemv_partial_norm.mojo)"]
    CTX["DeviceContext\n(max/kernels/src/graph_compiler/builtin_kernels/linalg.mojo)"]
  end

  MO --> REG
  KPOOL_OP --> REG
  REG --> EXEC
  REG --> KPOOL_EXEC
  EXEC --> GEMV
  EXEC --> CTX
  KPOOL_EXEC --> CTX
```
Sources: [max/kernels/src/graph_compiler/builtin_kernels/linalg.mojo:136-185](), [max/kernels/src/graph_compiler/builtin_kernels/attention.mojo:172-190]()

**Key Entities:**
- `@extensibility.register`: Decorator binding a Mojo struct to an MLIR/Graph compiler operation string [max/kernels/src/graph_compiler/builtin_kernels/linalg.mojo:136-136]().
- `MatmulFusedPartialRMSNorm`: Struct implementing fused GEMV and partial RMS normalization [max/kernels/src/graph_compiler/builtin_kernels/linalg.mojo:137-142]().
- `MLAKPoolExpandTopK`: Struct mapping pool IDs back to token positions for Multi-head Latent Attention (MLA) [max/kernels/src/graph_compiler/builtin_kernels/attention.mojo:172-190]().
- `DeviceContext`: Manages stream submission and GPU target state during kernel execution [max/kernels/src/graph_compiler/builtin_kernels/linalg.mojo:155-184]().

Sources: [max/kernels/src/graph_compiler/builtin_kernels/linalg.mojo:136-185](), [max/kernels/src/graph_compiler/builtin_kernels/attention.mojo:172-190]()

---

## Quantization Strategies

MAX implements quantization schemes across NVIDIA Hopper, Blackwell, and AMD CDNA architectures, supporting static/dynamic FP8, NVFP4, MXFP4, MXFP8, and GGUF formats (`Q4_K`, `Q6_K`, `qint4`).

### FP8, FP4, and Block-Scaled Quantization

- **Static FP8 Quantization**: Implemented via `quantize_static_scaled_fp8`, casting input floats and applying an inverse scale factor [max/kernels/src/linalg/fp8_quantization.mojo:101-111]().
- **Dynamic Block-Scaled Quantization**: `quantize_dynamic_block_scaled` and `quantize_dynamic_scaled_fp4fp8` convert `bf16` inputs to NVFP4, MXFP4, or MXFP8 with per-block scale factors [max/kernels/src/graph_compiler/builtin_kernels/quantization.mojo:61-68]().
- **Fused Quantization Kernels**: Operations like `RMSNormFusedQuantizeDynamicScaledFP8` combine normalization and dynamic FP8 scaling into a single pass [max/kernels/src/graph_compiler/builtin_kernels/quantization.mojo:135-153]().

Diagram: Quantization and Fused Operation Data Flow
```mermaid
graph LR
  subgraph "InputSpace"
    IN["input: Tensor\n(max/kernels/src/graph_compiler/builtin_kernels/quantization.mojo)"]
  end

  subgraph "QuantizationKernels"
    RMS["RMSNormFusedQuantizeDynamicScaledFP8.execute\n(max/kernels/src/graph_compiler/builtin_kernels/quantization.mojo)"]
    FP4["quantize_dynamic_block_scaled\n(max/kernels/src/graph_compiler/builtin_kernels/quantization.mojo)"]
    FP8["quantize_static_scaled_fp8\n(max/kernels/src/linalg/fp8_quantization.mojo)"]
  end

  subgraph "OutputSpace"
    OUT["output: TileTensor\n(max/kernels/src/graph_compiler/builtin_kernels/quantization.mojo)"]
  end

  IN --> RMS
  RMS --> FP4
  RMS --> FP8
  FP4 --> OUT
  FP8 --> OUT
```
Sources: [max/kernels/src/graph_compiler/builtin_kernels/quantization.mojo:61-68,135-153](), [max/kernels/src/linalg/fp8_quantization.mojo:101-111]()

Sources: [max/kernels/src/graph_compiler/builtin_kernels/quantization.mojo:61-68,135-153](), [max/kernels/src/linalg/fp8_quantization.mojo:101-111]()

---

## KV Cache Kernels and Fused QKV/RoPE

MAX features optimized kernels for paged and ragged KV cache management, reducing memory overhead during sequence generation.

- **Paged and Ragged Storage**: Kernels such as `generic_fused_qkv_matmul_kv_cache_paged_ragged` project queries, keys, and values, storing keys and values directly into paged KV cache structures [max/kernels/src/nn/kv_cache_ragged.mojo:107-122]().
- **Padded Paged Storage**: `generic_fused_qkv_matmul_kv_cache_bshd_paged` handles padded batch dimensions with valid sequence length tracking [max/kernels/src/nn/kv_cache.mojo:95-105]().
- **RoPE Splitting and Storing**: `rope_split_store_paged_ragged` and related variants apply Rotary Position Embeddings and persist the transformed tensors in a single fused pass [max/kernels/src/graph_compiler/builtin_kernels/kernels.mojo:76-79]().
- **GGUF Quantized Matmul**: Unfused and fused GGUF quantization kernels (`unfused_qkv_matmul_ragged_paged_gguf_quantized`, `matmul_Q4_K`, `matmul_Q6_K`) support quantized weight models [max/kernels/src/graph_compiler/builtin_kernels/quantization.mojo:85-85,107-112]().

Diagram: KV Cache Fused Execution and Storage Data Flow (Natural Language to Code Entities)
```mermaid
graph TB
  subgraph "InvocationEntry"
    FUSED_RAGGED["generic_fused_qkv_matmul_kv_cache_paged_ragged\n(max/kernels/src/nn/kv_cache_ragged.mojo)"]
    FUSED_BSHD["generic_fused_qkv_matmul_kv_cache_bshd_paged\n(max/kernels/src/nn/kv_cache.mojo)"]
  end

  subgraph "ExecutionDispatch"
    IMPL_RAGGED["_fused_qkv_matmul_kv_cache_ragged\n(max/kernels/src/graph_compiler/builtin_kernels/kernels.mojo)"]
    IMPL_BSHD["_fused_qkv_matmul_kv_cache\n(max/kernels/src/nn/kv_cache.mojo)"]
  end

  subgraph "HardwareContext"
    CTX["DeviceContext\n(max/kernels/src/nn/kv_cache_ragged.mojo)"]
  end

  FUSED_RAGGED --> IMPL_RAGGED
  FUSED_BSHD --> IMPL_BSHD
  IMPL_RAGGED --> CTX
  IMPL_BSHD --> CTX
```
Sources: [max/kernels/src/nn/kv_cache_ragged.mojo:107-175](), [max/kernels/src/nn/kv_cache.mojo:95-160]()

Sources: [max/kernels/src/graph_compiler/builtin_kernels/kernels.mojo:72-79](), [max/kernels/src/graph_compiler/builtin_kernels/quantization.mojo:85-85,107-112](), [max/kernels/src/nn/kv_cache.mojo:95-160](), [max/kernels/src/nn/kv_cache_ragged.mojo:107-175]()

---

## GPU-Specific Optimizations and Reductions

Performance-critical operations make extensive use of warp-level primitives, Welford online algorithms, and block-level reductions.

- **Block Reductions**: `block_reduce` and `block_reduce_dual_sum` leverage `warp.sum` and shared memory allocations to perform efficient reductions across thread blocks [max/kernels/src/nn/normalization.mojo:83-117,121-166]().
- **Welford Statistics**: `welford_update` and `welford_combine` provide numerically stable single-pass mean and variance calculations [max/kernels/src/nn/normalization.mojo:169-203]().
- **ArgMax/ArgMin**: Reductions like `ArgMax` use access-enabled views (`UnsafeFusedView`) to load and store data across GPU lanes [max/kernels/src/graph_compiler/builtin_kernels/reductions.mojo:90-136]().
- **Gather/Scatter Operations**: Indexed routing operators (`gather_reduce`, `normalize_neg_index`) support sparse embedding lookups and multi-hot activation bags on both CPU and GPU targets [max/kernels/src/graph_compiler/builtin_kernels/gather_scatter.mojo:105-115,151-191](), [max/kernels/src/nn/gather_scatter.mojo:87-115]()

Sources: [max/kernels/src/graph_compiler/builtin_kernels/gather_scatter.mojo:105-115,151-191](), [max/kernels/src/graph_compiler/builtin_kernels/reductions.mojo:90-136](), [max/kernels/src/nn/gather_scatter.mojo:87-115](), [max/kernels/src/nn/normalization.mojo:83-203]()

---

# Page: Tensor Layout System

# Tensor System Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mojo/docs/stdlib/internal/gpua/tmem_engine.md](Mojo/docs/stdlib/internal/gpua/tmem_engine.md)
- [max/docs/site/code/tile-tensor/layouts/pixi.lock](max/docs/site/code/tile-tensor/layouts/pixi.lock)
- [max/docs/site/code/tile-tensor/tensors/pixi.lock](max/docs/site/code/tile-tensor/tensors/pixi.lock)
- [max/kernels/src/layout/__init__.mojo](max/kernels/src/layout/__init__.mojo)
- [max/kernels/src/layout/_fillers.mojo](max/kernels/src/layout/_fillers.mojo)
- [max/kernels/src/layout/_utils.mojo](max/kernels/src/layout/_utils.mojo)
- [max/kernels/src/layout/coord.mojo](max/kernels/src/layout/coord.mojo)
- [max/kernels/src/layout/math.mojo](max/kernels/src/layout/math.mojo)
- [max/kernels/src/layout/numpy.mojo](max/kernels/src/layout/numpy.mojo)
- [max/kernels/src/layout/tensor_engine.mojo](max/kernels/src/layout/tensor_engine.mojo)
- [max/kernels/src/layout/tile_io.mojo](max/kernels/src/layout/tile_io.mojo)
- [max/kernels/src/layout/tile_tensor.mojo](max/kernels/src/layout/tile_tensor.mojo)
- [max/kernels/src/layout/tmem_engine.mojo](max/kernels/src/layout/tmem_engine.mojo)
- [max/kernels/src/layout/two_level_layout.mojo](max/kernels/src/layout/two_level_layout.mojo)
- [max/kernels/test/gpu/layout/test_device_pointer_tile_storage_kernel.mojo](max/kernels/test/gpu/layout/test_device_pointer_tile_storage_kernel.mojo)
- [max/kernels/test/gpu/layout/test_local_to_shared_numeric_conversion.mojo](max/kernels/test/gpu/layout/test_local_to_shared_numeric_conversion.mojo)
- [max/kernels/test/gpu/layout/test_quantized_scale_stream.mojo](max/kernels/test/gpu/layout/test_quantized_scale_stream.mojo)
- [max/kernels/test/gpu/layout/test_tile_io.mojo](max/kernels/test/gpu/layout/test_tile_io.mojo)
- [max/kernels/test/gpu/layout/test_tile_io_copy.mojo](max/kernels/test/gpu/layout/test_tile_io_copy.mojo)
- [max/kernels/test/gpu/layout/test_tile_layout_device_launch.mojo](max/kernels/test/gpu/layout/test_tile_layout_device_launch.mojo)
- [max/kernels/test/gpu/layout/test_tma_async_tile_tensor.mojo](max/kernels/test/gpu/layout/test_tma_async_tile_tensor.mojo)
- [max/kernels/test/gpu/layout/test_tma_packed_fp4_3d_async_copy.mojo](max/kernels/test/gpu/layout/test_tma_packed_fp4_3d_async_copy.mojo)
- [max/kernels/test/gpu/layout/test_tma_packed_fp4_async_copy.mojo](max/kernels/test/gpu/layout/test_tma_packed_fp4_async_copy.mojo)
- [max/kernels/test/gpu/layout/test_tmem_engine.mojo](max/kernels/test/gpu/layout/test_tmem_engine.mojo)
- [max/kernels/test/gpu/layout/test_vectorize.mojo](max/kernels/test/gpu/layout/test_vectorize.mojo)
- [max/kernels/test/layout/BUILD.bazel](max/kernels/test/layout/BUILD.bazel)
- [max/kernels/test/layout/test_new_layout.mojo](max/kernels/test/layout/test_new_layout.mojo)
- [max/kernels/test/layout/test_tensor_engine.mojo](max/kernels/test/layout/test_tensor_engine.mojo)
- [max/kernels/test/layout/test_tile_tensor.mojo](max/kernels/test/layout/test_tile_tensor.mojo)
- [max/kernels/test/layout/test_tile_tensor_numpy.mojo](max/kernels/test/layout/test_tile_tensor_numpy.mojo)
- [max/kernels/test/layout/test_tmem_engine.mojo](max/kernels/test/layout/test_tmem_engine.mojo)
- [max/mojo/test/asyncrt/test_nested_device_pointer_kernel.mojo](max/mojo/test/asyncrt/test_nested_device_pointer_kernel.mojo)

</details>



## Purpose and Scope

The Tensor Layout System provides high-performance abstractions for managing multi-dimensional data with explicit control over memory organization and access patterns [max/kernels/src/layout/tile_tensor.mojo:13-14](). This system enables efficient mapping between logical tensor coordinates and physical memory locations, supporting both compile-time and runtime-determined layouts [max/kernels/src/layout/tile_tensor.mojo:13-17](). It is a foundational component of the MAX inference engine's GPU kernel implementations across backends.

This page covers the layout system's core abstractions (`TileTensor`, `TensorEngine`, `TensorLayout`) [max/kernels/src/layout/tile_tensor.mojo:38-45](), structural representations (`IntTuple`, `Coord`) [max/kernels/src/layout/coord.mojo:15-35](), runtime configuration and indexing, memory access optimizations (swizzling, `ThreadScope`, `TileCopier`) [max/kernels/src/layout/tile_io.mojo:29-184](), and hardware integration (Tensor Cores and asynchronous data movement via TMA) [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/matmul_kernels.mojo:44-48]().

Sources: [max/kernels/src/layout/tile_tensor.mojo:13-45](), [max/kernels/src/layout/coord.mojo:15-35](), [max/kernels/src/layout/tile_io.mojo:29-184](), [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/matmul_kernels.mojo:44-48]()

---

## Core Abstractions: TileTensor, LayoutTensor, and TensorLayout

### Layout System Architecture

The layout system separates logical coordinate spaces from physical storage using trait-based dispatch [max/kernels/src/layout/tile_tensor.mojo:38-45](). The modern `TileTensor` struct delegates memory operations to a `TensorEngine` [max/kernels/src/layout/tile_tensor.mojo:38-45]() and interprets coordinates via types implementing layout traits [max/kernels/src/layout/tile_tensor.mojo:46-55]().

Title: "Layout System Type Hierarchy and Code Entities"
```mermaid
graph TB
    subgraph "Structural_Primitives"
        IntTuple["IntTuple (max/kernels/src/layout/coord.mojo)"]
        Coord["Coord (max/kernels/src/layout/coord.mojo)"]
    end
    
    subgraph "Layout_Traits_And_Structs"
        TensorLayout["TensorLayout (max/kernels/src/layout/tile_tensor.mojo)"]
        Layout["Layout (max/kernels/src/layout/tile_tensor.mojo)"]
        RowMajorLayout["RowMajorLayout (max/kernels/src/layout/tile_tensor.mojo)"]
    end
    
    subgraph "Tensor_Abstractions"
        TileTensor["TileTensor (max/kernels/src/layout/tile_tensor.mojo)"]
        TensorEngine["TensorEngine (max/kernels/src/layout/tensor_engine.mojo)"]
        DefaultEngine["DefaultEngine (max/kernels/src/layout/tensor_engine.mojo)"]
    end
    
    IntTuple --> Layout
    Coord --> Layout
    Layout -- "implements" --> TensorLayout
    TensorLayout --> TileTensor
    TileTensor -- "uses" --> TensorEngine
    TensorEngine -- "implemented by" --> DefaultEngine
    
    style IntTuple fill:none
    style Coord fill:none
    style TensorLayout fill:none
    style Layout fill:none
    style TileTensor fill:none
    style TensorEngine fill:none
    style DefaultEngine fill:none
```
Sources: [max/kernels/src/layout/tile_tensor.mojo:38-55](), [max/kernels/src/layout/coord.mojo:15-35]()

### TensorLayout Trait and Concrete Layouts

The layout framework defines mapping logic for multidimensional logical coordinates to linear memory indices [max/kernels/src/layout/tile_tensor.mojo:46-55](). Implementations support mixed compile-time and runtime dimensions, allowing LLVM to constant-fold static strides and shapes while handling dynamic runtime extents [max/kernels/src/layout/coord.mojo:37-44]().

| Trait Property / Method | Description | Source Reference |
|-------------------------|-------------|------------------|
| `comptime rank: Int` | Number of dimensions in the layout. | [max/kernels/src/layout/tile_tensor.mojo:13-17]() |
| `comptime flat_rank: Int` | Number of dimensions after flattening nested coordinates. | [max/kernels/src/linalg/grouped_matmul.mojo:143-147]() |
| `shape[i: Int](self)` | Returns the `i`-th shape dimension. | [max/kernels/src/linalg/grouped_matmul.mojo:150-151]() |
| `stride[i: Int](self)` | Returns the `i`-th stride dimension. | [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/matmul_kernels.mojo:188-193]() |

Sources: [max/kernels/src/layout/tile_tensor.mojo:13-17](), [max/kernels/src/linalg/grouped_matmul.mojo:143-151]()

---

## Structural Foundations: IntTuple, Coord, and Runtime Layouts

### IntTuple and Coord Systems

The layout engine uses `IntTuple` and `Coord` to represent hierarchical shapes, strides, and indices:
- `IntTuple`: Hierarchical nested tuple supporting operations like flattening and prefix products [max/kernels/src/layout/coord.mojo:15-35]().
- `Coord`: Typed coordinate system leveraging `ComptimeInt` and `DynamicCoord` for mixed static/dynamic indexing [max/kernels/src/layout/coord.mojo:15-35]().
- `UNKNOWN_VALUE`: Sentinel extent (`-1`) for dimensions whose size is determined at runtime, used in TMA descriptors [max/kernels/src/layout/coord.mojo:37-44]().

Sources: [max/kernels/src/layout/coord.mojo:15-44]()

---

## Memory Access Optimization: Swizzling and Thread Scopes

### Swizzling and Bank Conflict Reduction

Shared memory bank conflicts on GPUs are mitigated using the `Swizzle` struct, which applies bitwise XOR transformations to memory indices [max/kernels/src/layout/swizzle.mojo](). Swizzling can be passed directly to tensor distribution methods like `TileTensor.distribute` to remap thread offsets and prevent access collisions [max/kernels/test/layout/test_tile_tensor.mojo:116-156]().

Sources: [max/kernels/src/layout/tile_tensor.mojo:36](), [max/kernels/test/layout/test_tile_tensor.mojo:116-156]()

### Thread Scopes and Tile Copiers

The `tile_io` module defines `ThreadScope` (`BLOCK` vs `WARP`) to control thread participation and synchronization grain during tensor operations and data movement [max/kernels/src/layout/tile_io.mojo:29-78]().

Title: "Data Movement and Thread Scope Architecture"
```mermaid
graph LR
    subgraph "Execution_Scopes"
        BlockScope["ThreadScope.BLOCK (max/kernels/src/layout/tile_io.mojo)"]
        WarpScope["ThreadScope.WARP (max/kernels/src/layout/tile_io.mojo)"]
    end
    
    subgraph "Copy_Abstractions"
        TileCopier["TileCopier Trait (max/kernels/src/layout/tile_io.mojo)"]
        WorkerIdx["_get_worker_idx (max/kernels/src/layout/tile_io.mojo)"]
    end
    
    BlockScope --> WorkerIdx
    WarpScope --> WorkerIdx
    TileCopier --> BlockScope
    TileCopier --> WarpScope
    
    style BlockScope fill:none
    style WarpScope fill:none
    style TileCopier fill:none
    style WorkerIdx fill:none
```
Sources: [max/kernels/src/layout/tile_io.mojo:29-182]()

---

## Hardware Integration: Tensor Cores and TMA Async Operations

### Tensor Core Integration and WGMMA

GPU architecture integrations implement warp-level and warp-group matrix multiply-accumulate operations, utilizing structures like `MmaOpSM100_SS` and hardware-specific tensor memory (`TMEM`) resources [max/kernels/src/linalg/grouped_matmul_sm100.mojo:60-74](). These combine swizzled shared memory tiles with layout strides for matrix fragments and accumulator management (`AccumTile`, `AccumBarrier`) [max/kernels/src/linalg/matmul/gpu/sm100_structured/structured_kernels/epilogue_components.mojo:99-138]().

Sources: [max/kernels/src/linalg/grouped_matmul_sm100.mojo:60-74](), [max/kernels/src/linalg/matmul/gpu/sm100_structured/structured_kernels/epilogue_components.mojo:99-138]()

### Asynchronous Data Movement and TMA

Asynchronous bulk memory transfers between global and shared memory are handled via TMA (`TMATensorTile`) descriptors [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/matmul_kernels.mojo:84-90]() and pipeline state machines (`PipelineState`, `SharedMemBarrier`) [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/matmul_kernels.mojo:84-88](). Descriptors are set up using specialized layout transformations supporting multi-dimensional async copies and swizzling modes to maximize memory throughput on NVIDIA Blackwell and Hopper architectures [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/matmul.mojo:79-100]().

Sources: [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/matmul_kernels.mojo:84-90](), [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/matmul.mojo:79-100]()

---

## Structured Kernel Tile Types

Structured tile types (such as `SMemTileArray2D`, `GMEMLayout1D`, and specialized layout wrappers used in `structured_kernels`) are defined to match hardware-specific layout requirements for block-scaled quantization, scale factors, and TMA descriptors [max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/grouped_1d1d_matmul_kernel.mojo:91-95](). These types ensure layout alignment for high-performance tensor cores and custom operators.

Sources: [max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/grouped_1d1d_matmul_kernel.mojo:91-95]()

---

# Page: Attention Kernels (MHA and MLA)

# Attention Kernels (MHA and MLA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [max/kernels/benchmarks/BUILD.bazel](max/kernels/benchmarks/BUILD.bazel)
- [max/kernels/benchmarks/gpu/linalg/bench_grouped_matmul_amd.mojo](max/kernels/benchmarks/gpu/linalg/bench_grouped_matmul_amd.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_fp8_index_prefill.mojo](max/kernels/benchmarks/gpu/nn/bench_fp8_index_prefill.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_fp8_index_prefill.yaml](max/kernels/benchmarks/gpu/nn/bench_fp8_index_prefill.yaml)
- [max/kernels/benchmarks/gpu/nn/bench_latent_sparse_attention_v4.mojo](max/kernels/benchmarks/gpu/nn/bench_latent_sparse_attention_v4.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_mla.mojo](max/kernels/benchmarks/gpu/nn/bench_mla.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_mla_decode_sparse_bf16_amd.mojo](max/kernels/benchmarks/gpu/nn/bench_mla_decode_sparse_bf16_amd.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_topk_mt.mojo](max/kernels/benchmarks/gpu/nn/bench_topk_mt.mojo)
- [max/kernels/benchmarks/gpu/nn/trace_topk_bitonic.mojo](max/kernels/benchmarks/gpu/nn/trace_topk_bitonic.mojo)
- [max/kernels/benchmarks/gpu/nn/xcheck_topk_bitonic.mojo](max/kernels/benchmarks/gpu/nn/xcheck_topk_bitonic.mojo)
- [max/kernels/src/linalg/matmul/gpu/amd/__init__.mojo](max/kernels/src/linalg/matmul/gpu/amd/__init__.mojo)
- [max/kernels/src/nn/attention/compress_windows.mojo](max/kernels/src/nn/attention/compress_windows.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/attention.mojo](max/kernels/src/nn/attention/gpu/amd_structured/attention.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/buffers.mojo](max/kernels/src/nn/attention/gpu/amd_structured/buffers.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/config.mojo](max/kernels/src/nn/attention/gpu/amd_structured/config.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/kv_buffer.mojo](max/kernels/src/nn/attention/gpu/amd_structured/kv_buffer.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/mha_decode.mojo](max/kernels/src/nn/attention/gpu/amd_structured/mha_decode.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/mha_decode_streaming.mojo](max/kernels/src/nn/attention/gpu/amd_structured/mha_decode_streaming.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/mha_prefill.mojo](max/kernels/src/nn/attention/gpu/amd_structured/mha_prefill.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/mla_decode.mojo](max/kernels/src/nn/attention/gpu/amd_structured/mla_decode.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/mla_prefill.mojo](max/kernels/src/nn/attention/gpu/amd_structured/mla_prefill.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/softmax.mojo](max/kernels/src/nn/attention/gpu/amd_structured/softmax.mojo)
- [max/kernels/src/nn/attention/gpu/mha.mojo](max/kernels/src/nn/attention/gpu/mha.mojo)
- [max/kernels/src/nn/attention/gpu/mha_decode_partition_heuristic.mojo](max/kernels/src/nn/attention/gpu/mha_decode_partition_heuristic.mojo)
- [max/kernels/src/nn/attention/gpu/mla.mojo](max/kernels/src/nn/attention/gpu/mla.mojo)
- [max/kernels/src/nn/attention/gpu/mla_index_fp8.mojo](max/kernels/src/nn/attention/gpu/mla_index_fp8.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/attention.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/attention.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/attention_utils.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/attention_utils.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/correction_warp.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/correction_warp.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/dispatch.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/dispatch.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/fa4_splitk_combine.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/fa4_splitk_combine.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/kernel.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/kernel.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/load_warp.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/load_warp.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mha_depth512/barriers.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mha_depth512/barriers.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mha_depth512/config.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mha_depth512/config.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mha_depth512/correction_warp.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mha_depth512/correction_warp.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mha_depth512/dispatch.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mha_depth512/dispatch.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mha_depth512/kernel.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mha_depth512/kernel.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mha_depth512/load_warp.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mha_depth512/load_warp.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mha_depth512/mma_warp.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mha_depth512/mma_warp.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mha_depth512/smem.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mha_depth512/smem.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mha_depth512/softmax_warp.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mha_depth512/softmax_warp.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_dispatch.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_dispatch.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_kv_bf16.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_kv_bf16.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_kv_fp8.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_kv_fp8.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_qkv_fp8.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_qkv_fp8.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_qkv_fp8_layout_g.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_qkv_fp8_layout_g.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_qkv_fp8_per_token_scale_rope_aware.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_qkv_fp8_per_token_scale_rope_aware.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_sparse_qkv_fp8.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_sparse_qkv_fp8.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_utils.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_utils.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_nvfp4_kv_to_fp8.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_nvfp4_kv_to_fp8.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_prefill.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_prefill.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_prefill_blockscale.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_prefill_blockscale.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_prefill_generic.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_prefill_generic.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_prefill_per_token_scale.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_prefill_per_token_scale.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_prefill_sparse.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_prefill_sparse.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_prefill_sparse_qkv_fp8.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_prefill_sparse_qkv_fp8.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_prefill_utils.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_prefill_utils.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/mma_warp.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/mma_warp.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/smem.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/smem.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/softmax_warp.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/softmax_warp.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm90/attention.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm90/attention.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm90/mha.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm90/mha.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/topk_cluster.mojo](max/kernels/src/nn/attention/gpu/nvidia/topk_cluster.mojo)
- [max/kernels/src/nn/attention/gpu/sparse_index_fp8_sm100.mojo](max/kernels/src/nn/attention/gpu/sparse_index_fp8_sm100.mojo)
- [max/kernels/src/nn/attention/gpu/sparse_index_fp8_sm100_prefill.mojo](max/kernels/src/nn/attention/gpu/sparse_index_fp8_sm100_prefill.mojo)
- [max/kernels/src/nn/attention/indexer_score.mojo](max/kernels/src/nn/attention/indexer_score.mojo)
- [max/kernels/src/nn/attention/latent_sparse_attention.mojo](max/kernels/src/nn/attention/latent_sparse_attention.mojo)
- [max/kernels/src/nn/attention/mha_mask.mojo](max/kernels/src/nn/attention/mha_mask.mojo)
- [max/kernels/src/nn/attention/mha_utils.mojo](max/kernels/src/nn/attention/mha_utils.mojo)
- [max/kernels/src/nn/index_fp8.mojo](max/kernels/src/nn/index_fp8.mojo)
- [max/kernels/src/nn/topk_bitonic.mojo](max/kernels/src/nn/topk_bitonic.mojo)
- [max/kernels/src/structured_kernels/amd_tile_io.mojo](max/kernels/src/structured_kernels/amd_tile_io.mojo)
- [max/kernels/test/gpu/basics/test_semaphore.mojo](max/kernels/test/gpu/basics/test_semaphore.mojo)
- [max/kernels/test/gpu/fuzz/corpus/mla_prefill/mla_prefill_pass_batch_size1_mu_target_x10990_num_keys67_spike_mode1.json](max/kernels/test/gpu/fuzz/corpus/mla_prefill/mla_prefill_pass_batch_size1_mu_target_x10990_num_keys67_spike_mode1.json)
- [max/kernels/test/gpu/kv_cache/BUILD.bazel](max/kernels/test/gpu/kv_cache/BUILD.bazel)
- [max/kernels/test/gpu/kv_cache/test_mha_paged_decode_d64_gqa8_32k.mojo](max/kernels/test/gpu/kv_cache/test_mha_paged_decode_d64_gqa8_32k.mojo)
- [max/kernels/test/gpu/kv_cache/test_mha_rel_logits_ragged_paged.mojo](max/kernels/test/gpu/kv_cache/test_mha_rel_logits_ragged_paged.mojo)
- [max/kernels/test/gpu/kv_cache/test_paged_kv_null_block_sentinel.mojo](max/kernels/test/gpu/kv_cache/test_paged_kv_null_block_sentinel.mojo)
- [max/kernels/test/gpu/kv_cache/test_paged_kv_tma_coords.mojo](max/kernels/test/gpu/kv_cache/test_paged_kv_tma_coords.mojo)
- [max/kernels/test/gpu/kv_cache/test_paged_lut_load_boundary.mojo](max/kernels/test/gpu/kv_cache/test_paged_lut_load_boundary.mojo)
- [max/kernels/test/gpu/layout/test_grouped_tensormap_update.mojo](max/kernels/test/gpu/layout/test_grouped_tensormap_update.mojo)
- [max/kernels/test/gpu/layout/test_tensormap_replace_insts.mojo](max/kernels/test/gpu/layout/test_tensormap_replace_insts.mojo)
- [max/kernels/test/gpu/layout/test_tile_tensor_basics.mojo](max/kernels/test/gpu/layout/test_tile_tensor_basics.mojo)
- [max/kernels/test/gpu/linalg/BUILD.bazel](max/kernels/test/gpu/linalg/BUILD.bazel)
- [max/kernels/test/gpu/linalg/test_mxfp4_grouped_matmul_amd_kernels.mojo](max/kernels/test/gpu/linalg/test_mxfp4_grouped_matmul_amd_kernels.mojo)
- [max/kernels/test/gpu/linalg/test_mxfp4_moe_matmul_amd_routed.mojo](max/kernels/test/gpu/linalg/test_mxfp4_moe_matmul_amd_routed.mojo)
- [max/kernels/test/gpu/linalg/test_mxfp4_preshuffle_layouts.mojo](max/kernels/test/gpu/linalg/test_mxfp4_preshuffle_layouts.mojo)
- [max/kernels/test/gpu/nn/BUILD.bazel](max/kernels/test/gpu/nn/BUILD.bazel)
- [max/kernels/test/gpu/nn/attention/test_fa4_splitk_combine_pdl.mojo](max/kernels/test/gpu/nn/attention/test_fa4_splitk_combine_pdl.mojo)
- [max/kernels/test/gpu/nn/attention/test_mha_sm100_1q_splitk_lse.mojo](max/kernels/test/gpu/nn/attention/test_mha_sm100_1q_splitk_lse.mojo)
- [max/kernels/test/gpu/nn/attention/test_mha_sm100_nonws_partial_v_pages.mojo](max/kernels/test/gpu/nn/attention/test_mha_sm100_nonws_partial_v_pages.mojo)
- [max/kernels/test/gpu/nn/attention/test_mha_sm100_ws_layout_e_v_alignment.mojo](max/kernels/test/gpu/nn/attention/test_mha_sm100_ws_layout_e_v_alignment.mojo)
- [max/kernels/test/gpu/nn/test_attention_fp8_tail_stress_amd.mojo](max/kernels/test/gpu/nn/test_attention_fp8_tail_stress_amd.mojo)
- [max/kernels/test/gpu/nn/test_flash_attention_amd.mojo](max/kernels/test/gpu/nn/test_flash_attention_amd.mojo)
- [max/kernels/test/gpu/nn/test_index_fp8.mojo](max/kernels/test/gpu/nn/test_index_fp8.mojo)
- [max/kernels/test/gpu/nn/test_mha_causal_mask_amd.mojo](max/kernels/test/gpu/nn/test_mha_causal_mask_amd.mojo)
- [max/kernels/test/gpu/nn/test_mha_sink_weights.mojo](max/kernels/test/gpu/nn/test_mha_sink_weights.mojo)
- [max/kernels/test/gpu/nn/test_mla_decode_fold.mojo](max/kernels/test/gpu/nn/test_mla_decode_fold.mojo)
- [max/kernels/test/gpu/nn/test_mla_decode_partition_policy_amd.mojo](max/kernels/test/gpu/nn/test_mla_decode_partition_policy_amd.mojo)
- [max/kernels/test/gpu/nn/test_mla_decode_sparse_bf16_key_amd.mojo](max/kernels/test/gpu/nn/test_mla_decode_sparse_bf16_key_amd.mojo)
- [max/kernels/test/gpu/nn/test_mla_decode_sparse_kv_bf16.mojo](max/kernels/test/gpu/nn/test_mla_decode_sparse_kv_bf16.mojo)
- [max/kernels/test/gpu/nn/test_mla_decode_sparse_kv_fp8.mojo](max/kernels/test/gpu/nn/test_mla_decode_sparse_kv_fp8.mojo)
- [max/kernels/test/gpu/nn/test_mla_decode_sparse_qkv_fp8.mojo](max/kernels/test/gpu/nn/test_mla_decode_sparse_qkv_fp8.mojo)
- [max/kernels/test/gpu/nn/test_mla_decode_sparse_rows_bf16_amd.mojo](max/kernels/test/gpu/nn/test_mla_decode_sparse_rows_bf16_amd.mojo)
- [max/kernels/test/gpu/nn/test_mla_index_fp8.mojo](max/kernels/test/gpu/nn/test_mla_index_fp8.mojo)
- [max/kernels/test/gpu/nn/test_mla_prefill_sparse.mojo](max/kernels/test/gpu/nn/test_mla_prefill_sparse.mojo)
- [max/kernels/test/gpu/nn/test_mla_prefill_sparse_qkv_fp8.mojo](max/kernels/test/gpu/nn/test_mla_prefill_sparse_qkv_fp8.mojo)
- [max/kernels/test/gpu/nn/test_topk_bitonic.mojo](max/kernels/test/gpu/nn/test_topk_bitonic.mojo)
- [max/kernels/test/layout/test_vectorized_matmul.mojo](max/kernels/test/layout/test_vectorized_matmul.mojo)
- [max/kernels/test/nn/test_conv_epilogue.mojo](max/kernels/test/nn/test_conv_epilogue.mojo)
- [max/kernels/test/nn/test_conv_fused_epilogue_cpu.mojo](max/kernels/test/nn/test_conv_fused_epilogue_cpu.mojo)
- [max/kernels/test/nn/test_conv_transposed.mojo](max/kernels/test/nn/test_conv_transposed.mojo)

</details>



## Purpose and Scope

This document covers the attention kernel implementations in the MAX framework, focusing on Multi-Head Attention (MHA) and Multi-Head Latent Attention (MLA). These kernels provide Flash Attention algorithms with architecture-specific dispatching optimizations targeting NVIDIA Hopper (SM90), Blackwell (SM100), AMD GPUs (such as CDNA4/gfx950 and RDNA), and Apple Silicon. They include support for various masking strategies, integration with paged KV caches, fused RoPE + RMSNorm operations, multi-token prediction (MTP) query folding, and sparse MLA indexing for both prefill and decode phases in LLM inference workflows.

For related subsystems, refer to [3.3 Tensor Layout System]() for tensor abstractions, [3.5 Serving Infrastructure]() for runtime integration, and [3.2 GPU Kernel API and Quantization]() for KV cache quantization details.

Sources: [max/kernels/src/nn/attention/gpu/mha.mojo:13-20](), [max/kernels/src/nn/attention/gpu/mla.mojo:14-20]()

---

## Overview of Attention Mechanisms

### Flash Attention Algorithms

The MAX codebase implements optimized Flash Attention algorithms designed for asynchronous memory copies and hardware tensor cores:

| Algorithm | Code Identifier | Description |
|---|---|---|
| **Naive / Reference** | `naive_kernel` | Two-BMM reference path used for verification and small workloads [max/kernels/src/nn/attention/gpu/mha.mojo:15-18]() |
| **FlashAttention 2 (FA2)** | `FLASH_ATTENTION_2` | Improved shared memory tiling and work partitioning for NVIDIA/AMD [max/kernels/src/nn/attention/gpu/mha.mojo:15-18]() |
| **FlashAttention 3 / 4 (FA3/FA4)** | `mha_sm100_dispatch` / `FA4Config` | Leverages asynchronous TMA and Tensor Core MMA, enabling streaming and warpgroup-level reductions on NVIDIA Blackwell (SM100) [max/kernels/src/nn/attention/gpu/mha.mojo:141-144](), [max/kernels/src/nn/attention/gpu/nvidia/sm100/attention.mojo:48-53]() |

Sources: [max/kernels/src/nn/attention/gpu/mha.mojo:13-20](), [max/kernels/src/nn/attention/gpu/nvidia/sm100/attention.mojo:48-53]()

### MHA vs MLA

**Multi-Head Attention (MHA)** processes standard dense Queries ($Q$), Keys ($K$), and Values ($V$).

**Multi-Head Latent Attention (MLA)** compresses KV caches via a latent head to reduce memory bandwidth. In the MAX implementation:
- $Q$ often has a larger depth including RoPE components.
- $K/V$ are compressed into a latent vector or sparse representation (e.g., via `MLAKPoolExpandTopK` or FP8/NVFP4 representations) [max/kernels/src/graph_compiler/builtin_kernels/attention.mojo:142-167]().
- Output depth is optimized via specialized register and shared memory allocations.

MLA decoding kernels support **Split-K reduction** and bucketed partition heuristics (`_bucket_num_partitions`) to parallelize across large context lengths [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_dispatch.mojo:107-113]().

### Diagram: Natural Language Space to Code Entity Space (Attention Mechanisms)
"MHA_MLA_Code_Mapping"
```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        MHA["Multi-Head Attention MHA"]
        MLA["Multi-Head Latent Attention MLA"]
        FlashFA3["FlashAttention 3 and 4"]
    end

    subgraph CodeSpace["Code Entity Space"]
        FlashAttnFn["flash_attention (mha.mojo)"]
        Sm100Disp["mha_sm100_dispatch (dispatch.mojo)"]
        FlareMlaDec["flare_mla_decoding (mla.mojo)"]
        KPoolExpand["MLAKPoolExpandTopK (attention.mojo)"]
    end

    MHA --> FlashAttnFn
    MHA --> Sm100Disp
    MLA --> FlareMlaDec
    MLA --> KPoolExpand
    FlashFA3 --> Sm100Disp
```
Sources: [max/kernels/src/nn/attention/gpu/mha.mojo:179-195](), [max/kernels/src/graph_compiler/builtin_kernels/attention.mojo:142-145](), [max/kernels/src/nn/attention/gpu/mla.mojo:14-20]()

---

## Flash Attention Entry Points and Dispatch Logic

### Host-Side Dispatch Layer

The host-side dispatch layer dynamically selects the appropriate attention kernel based on data type, head dimension, masking strategies, and target architecture:
- `flash_attention` handles dense mask tensors and delegates to architecture-specific backends [max/kernels/src/nn/attention/gpu/mha.mojo:179-204]().
- `mha_sm90_dispatch` targets NVIDIA Hopper (SM90) [max/kernels/src/nn/attention/gpu/mha.mojo:136]().
- `mha_sm100_dispatch` targets NVIDIA Blackwell (SM100) 2Q/multi-query layouts [max/kernels/src/nn/attention/gpu/mha.mojo:141-144]().

### Ragged and Paged KV Integration

For continuous batching scenarios with variable sequence lengths, ragged entry points interact directly with paged KV cache collections:
- `flash_attention_ragged` manages variable-length query sequences [max/kernels/src/graph_compiler/builtin_kernels/attention.mojo:70]().
- `generic_fused_qkv_matmul_kv_cache_paged_ragged` performs fused QKV projections while writing $K$ and $V$ in-place into paged cache structures [max/kernels/src/nn/kv_cache_ragged.mojo:107-123]().

Sources: [max/kernels/src/nn/attention/gpu/mha.mojo:179-204](), [max/kernels/src/graph_compiler/builtin_kernels/attention.mojo:70](), [max/kernels/src/nn/kv_cache_ragged.mojo:107-123]()

---

## Sparse MLA and Latent Cache Processing

Sparse MLA optimizes attention computation by selecting only relevant token pools or sparse rows using top-k routing and index expansion:
- `MLAKPoolExpandTopK` turns selected pool IDs back into the precise token positions they cover (`[pool_topk * kpool + tail]`), avoiding out-of-bounds lookups [max/kernels/src/graph_compiler/builtin_kernels/attention.mojo:142-167]().
- `flare_mla_decoding` and `flare_mla_prefill` handle GPU execution branches for MLA, supporting FP8 and BF16 latent caches, multi-token prediction (MTP) query folding up to `MLA_DECODE_MAX_SEQ_LEN = 8`, and per-token scaling [max/kernels/src/nn/attention/gpu/mla.mojo:14-20](), [max/kernels/src/nn/attention/gpu/mla.mojo:163]().
- `_mla_nvfp4_cache` and `_mla_native_fp8_cache` handle packed NVFP4 (`uint8`) and FP8 E4M3/E5M2 quantized latent memory formats on Blackwell hardware [max/kernels/src/nn/attention/gpu/mla_graph.mojo:122-128](), [max/kernels/src/nn/attention/gpu/mla_graph.mojo:192-198]().

Sources: [max/kernels/src/graph_compiler/builtin_kernels/attention.mojo:142-167](), [max/kernels/src/nn/attention/gpu/mla.mojo:14-20](), [max/kernels/src/nn/attention/gpu/mla_graph.mojo:122-198]()

---

## Architecture-Specific Dispatch and Low-Level Primitives

### NVIDIA Blackwell (SM100) and Hopper (SM90)
Blackwell kernels utilize Tensor Memory (`TMEM`), UMMA instructions, and asynchronous TMA operations:
- `mla_decode_sm100_dispatch` configures dispatch arguments (`MLADispatchScalarArgs`) and partition bucket tables for decode workloads [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_dispatch.mojo:77-105](), [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_dispatch.mojo:138-141]().
- `break_into_powers_of_two` decomposes block sizes for optimized pipelined shared memory loads [max/kernels/src/nn/attention/gpu/nvidia/sm100/attention_utils.mojo:138-170]().
- `_fma_f32x2` uses packed PTX inline assembly (`fma.rn.ftz.f32x2`) for high-throughput arithmetic in softmax and reduction operations [max/kernels/src/nn/softmax.mojo:201-207]().

### AMD and Apple Backends
- AMD CDNA architectures (such as gfx950 / MI355X) use structured tile abstractions (`AttentionRDNA`) and specialized block-scaled GEMM integrations [max/kernels/src/nn/attention/gpu/mha.mojo:93-95](), [max/kernels/src/nn/kv_cache_ragged.mojo:60-63]().
- Apple Silicon (Metal) paths utilize device-specific naive and fused decoders (`naive_fa_decode_apple`) [max/kernels/src/nn/attention/gpu/mha.mojo:96-100]().

### Diagram: Execution Pipeline to Hardware Dispatch
"Attention_Execution_Pipeline"
```mermaid
graph TD
    subgraph HighLevel["High-Level Graph API"]
        GraphOp["attention.mla.kpool.expand_topk"]
        RaggedQKV["generic_fused_qkv_matmul_kv_cache_paged_ragged"]
    end

    subgraph HostDispatch["Host Dispatch Layer"]
        FlashDispatch["flash_attention (mha.mojo)"]
        MlaDecDispatch["mla_decode_sm100_dispatch (mla_decode_dispatch.mojo)"]
    end

    subgraph KernelImplementation["Hardware Kernel Implementation"]
        Sm100Kernel["MLA_SM100_Decode_QKV_FP8 (mla_decode_qkv_fp8.mojo)"]
        TmaSync["break_into_powers_of_two (attention_utils.mojo)"]
    end

    GraphOp --> MlaDecDispatch
    RaggedQKV --> FlashDispatch
    FlashDispatch --> Sm100Kernel
    MlaDecDispatch --> Sm100Kernel
    Sm100Kernel --> TmaSync
```
Sources: [max/kernels/src/graph_compiler/builtin_kernels/attention.mojo:142-145](), [max/kernels/src/nn/kv_cache_ragged.mojo:107-113](), [max/kernels/src/nn/attention/gpu/mha.mojo:179-185](), [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_dispatch.mojo:138-141](), [max/kernels/src/nn/attention/gpu/nvidia/sm100/attention_utils.mojo:138-170]()

---

## Function and Class Highlights

| Entity | Role | Reference |
|---|---|---|
| `flash_attention` | Host-level dispatcher for dense MHA Flash Attention variants | [max/kernels/src/nn/attention/gpu/mha.mojo:179-204]() |
| `MLAKPoolExpandTopK` | Graph op mapping indexer pool IDs to token positions for sparse MLA | [max/kernels/src/graph_compiler/builtin_kernels/attention.mojo:142-167]() |
| `generic_fused_qkv_matmul_kv_cache_paged_ragged` | Ragged continuous-batching fused QKV projection and paged KV store | [max/kernels/src/nn/kv_cache_ragged.mojo:107-123]() |
| `flare_mla_decoding` | GPU entrypoint for Multi-Head Latent Attention decoding | [max/kernels/src/nn/attention/gpu/mla.mojo:14-20]() |
| `mla_decode_sm100_dispatch` | Blackwell SM100 specific dispatch layer for MLA decode workloads | [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_dispatch.mojo:138-141]() |
| `break_into_powers_of_two` | Power-of-two chunk decomposition helper for TMA pipelining | [max/kernels/src/nn/attention/gpu/nvidia/sm100/attention_utils.mojo:138-170]() |

Sources: [max/kernels/src/nn/attention/gpu/mha.mojo:179-204](), [max/kernels/src/graph_compiler/builtin_kernels/attention.mojo:142-167](), [max/kernels/src/nn/kv_cache_ragged.mojo:107-123](), [max/kernels/src/nn/attention/gpu/mla.mojo:14-20](), [max/kernels/src/nn/attention/gpu/nvidia/sm100/mla_decode_dispatch.mojo:138-141](), [max/kernels/src/nn/attention/gpu/nvidia/sm100/attention_utils.mojo:138-170]()

---

# Page: Serving Infrastructure

# Serving Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazel/internal/precompile_mefs_plugin.py](bazel/internal/precompile_mefs_plugin.py)
- [bazel/internal/pytest_record.bzl](bazel/internal/pytest_record.bzl)
- [bazel/internal/test_precompile_mefs_plugin.py](bazel/internal/test_precompile_mefs_plugin.py)
- [bazel/public-patches/xgrammar.patch](bazel/public-patches/xgrammar.patch)
- [max/python/max/_core/xgrammar.pyi](max/python/max/_core/xgrammar.pyi)
- [max/python/max/_xgrammar/__init__.py](max/python/max/_xgrammar/__init__.py)
- [max/python/max/_xgrammar/builtin_structural_tag.py](max/python/max/_xgrammar/builtin_structural_tag.py)
- [max/python/max/_xgrammar/structural_tag.py](max/python/max/_xgrammar/structural_tag.py)
- [max/python/max/pipelines/lib/embeddings_pipeline.py](max/python/max/pipelines/lib/embeddings_pipeline.py)
- [max/python/max/pipelines/lib/pipeline_variants/overlap_text_generation.py](max/python/max/pipelines/lib/pipeline_variants/overlap_text_generation.py)
- [max/python/max/pipelines/lib/pipeline_variants/structured_output_backend.py](max/python/max/pipelines/lib/pipeline_variants/structured_output_backend.py)
- [max/python/max/pipelines/lib/pipeline_variants/text_generation.py](max/python/max/pipelines/lib/pipeline_variants/text_generation.py)
- [max/python/max/pipelines/lib/pipeline_variants/utils.py](max/python/max/pipelines/lib/pipeline_variants/utils.py)
- [max/python/max/pipelines/modeling/types/pipeline_variants/text_generation.py](max/python/max/pipelines/modeling/types/pipeline_variants/text_generation.py)
- [max/python/max/serve/BUILD.bazel](max/python/max/serve/BUILD.bazel)
- [max/python/max/serve/_body_size_limit.py](max/python/max/serve/_body_size_limit.py)
- [max/python/max/serve/api_server.py](max/python/max/serve/api_server.py)
- [max/python/max/serve/config.py](max/python/max/serve/config.py)
- [max/python/max/serve/parser/BUILD.bazel](max/python/max/serve/parser/BUILD.bazel)
- [max/python/max/serve/pipelines/general_handler.py](max/python/max/serve/pipelines/general_handler.py)
- [max/python/max/serve/pipelines/incremental_detokenizer.py](max/python/max/serve/pipelines/incremental_detokenizer.py)
- [max/python/max/serve/pipelines/llm.py](max/python/max/serve/pipelines/llm.py)
- [max/python/max/serve/pipelines/model_worker.py](max/python/max/serve/pipelines/model_worker.py)
- [max/python/max/serve/request.py](max/python/max/serve/request.py)
- [max/python/max/serve/router/BUILD.bazel](max/python/max/serve/router/BUILD.bazel)
- [max/python/max/serve/router/_image_resolution.py](max/python/max/serve/router/_image_resolution.py)
- [max/python/max/serve/router/openai_routes.py](max/python/max/serve/router/openai_routes.py)
- [max/python/max/serve/scheduler/__init__.py](max/python/max/serve/scheduler/__init__.py)
- [max/python/max/serve/schemas/_chat_template.py](max/python/max/serve/schemas/_chat_template.py)
- [max/python/max/serve/schemas/openai.py](max/python/max/serve/schemas/openai.py)
- [max/python/max/serve/telemetry/BUILD.bazel](max/python/max/serve/telemetry/BUILD.bazel)
- [max/python/max/serve/telemetry/_kernel_capture.py](max/python/max/serve/telemetry/_kernel_capture.py)
- [max/python/max/serve/telemetry/_trace_context.py](max/python/max/serve/telemetry/_trace_context.py)
- [max/python/max/serve/telemetry/gc_utils.py](max/python/max/serve/telemetry/gc_utils.py)
- [max/python/max/serve/telemetry/process_controller.py](max/python/max/serve/telemetry/process_controller.py)
- [max/python/max/serve/worker_interface/__init__.py](max/python/max/serve/worker_interface/__init__.py)
- [max/python/max/serve/worker_interface/zmq_interface.py](max/python/max/serve/worker_interface/zmq_interface.py)
- [max/tests/integration/accuracy/llm_fuzz/configs/minimax-m3-known-failures.txt](max/tests/integration/accuracy/llm_fuzz/configs/minimax-m3-known-failures.txt)
- [max/tests/integration/accuracy/llm_fuzz/scenarios/validation/basic_reasoning_and_tool_usage.py](max/tests/integration/accuracy/llm_fuzz/scenarios/validation/basic_reasoning_and_tool_usage.py)
- [max/tests/integration/architectures/idefics3_network_tests/BUILD.bazel](max/tests/integration/architectures/idefics3_network_tests/BUILD.bazel)
- [max/tests/integration/architectures/idefics3_network_tests/test_tokenizer.py](max/tests/integration/architectures/idefics3_network_tests/test_tokenizer.py)
- [max/tests/integration/architectures/internvl_network_tests/BUILD.bazel](max/tests/integration/architectures/internvl_network_tests/BUILD.bazel)
- [max/tests/integration/architectures/internvl_network_tests/test_tokenizer_network.py](max/tests/integration/architectures/internvl_network_tests/test_tokenizer_network.py)
- [max/tests/integration/cli/BUILD.bazel](max/tests/integration/cli/BUILD.bazel)
- [max/tests/integration/cli/test_pipelines_cli_quantize_error_report_gpu.py](max/tests/integration/cli/test_pipelines_cli_quantize_error_report_gpu.py)
- [max/tests/integration/nn/quant_mx/BUILD.bazel](max/tests/integration/nn/quant_mx/BUILD.bazel)
- [max/tests/integration/nn/quant_mx/test_nvfp4_quant_error_b200_gpu.py](max/tests/integration/nn/quant_mx/test_nvfp4_quant_error_b200_gpu.py)
- [max/tests/integration/pipelines/text_generation_pipeline/test_overlap_text_generation_pipeline.py](max/tests/integration/pipelines/text_generation_pipeline/test_overlap_text_generation_pipeline.py)
- [max/tests/integration/pipelines/text_generation_pipeline/test_overlap_text_generation_pipeline_gpu.py](max/tests/integration/pipelines/text_generation_pipeline/test_overlap_text_generation_pipeline_gpu.py)
- [max/tests/integration/pipelines/tokenization/BUILD.bazel](max/tests/integration/pipelines/tokenization/BUILD.bazel)
- [max/tests/integration/pipelines/tokenization/test_incremental_detokenizer.py](max/tests/integration/pipelines/tokenization/test_incremental_detokenizer.py)
- [max/tests/integration/pipelines/tokenization/test_tiktoken_structured_output_compatibility.py](max/tests/integration/pipelines/tokenization/test_tiktoken_structured_output_compatibility.py)
- [max/tests/integration/pipelines/tokenization/test_vision_tokenizer_token_ids.py](max/tests/integration/pipelines/tokenization/test_vision_tokenizer_token_ids.py)
- [max/tests/integration/pipelines/tokenization/test_xgrammar_shim.py](max/tests/integration/pipelines/tokenization/test_xgrammar_shim.py)
- [max/tests/integration/serve/BUILD.bazel](max/tests/integration/serve/BUILD.bazel)
- [max/tests/integration/serve/test_embeddings_cpu.py](max/tests/integration/serve/test_embeddings_cpu.py)
- [max/tests/integration/serve/test_max_serve_e2e.py](max/tests/integration/serve/test_max_serve_e2e.py)
- [max/tests/integration/serve/test_metrics_e2e_cpu.py](max/tests/integration/serve/test_metrics_e2e_cpu.py)
- [max/tests/integration/serve/test_models_api_cpu.py](max/tests/integration/serve/test_models_api_cpu.py)
- [max/tests/integration/serve/test_tinyllama_serving_cpu.py](max/tests/integration/serve/test_tinyllama_serving_cpu.py)
- [max/tests/integration/test_common/graph_utils.py](max/tests/integration/test_common/graph_utils.py)
- [max/tests/integration/test_common/lora_utils.py](max/tests/integration/test_common/lora_utils.py)
- [max/tests/integration/test_common/mocks/__init__.py](max/tests/integration/test_common/mocks/__init__.py)
- [max/tests/tests/pipelines/lib/test_pipeline_variants_utils.py](max/tests/tests/pipelines/lib/test_pipeline_variants_utils.py)
- [max/tests/tests/pipelines/lib/test_structured_output_backend.py](max/tests/tests/pipelines/lib/test_structured_output_backend.py)
- [max/tests/tests/serve/BUILD.bazel](max/tests/tests/serve/BUILD.bazel)
- [max/tests/tests/serve/parser/test_tool_call_validation.py](max/tests/tests/serve/parser/test_tool_call_validation.py)
- [max/tests/tests/serve/scheduler/test_kernel_capture.py](max/tests/tests/serve/scheduler/test_kernel_capture.py)
- [max/tests/tests/serve/test_body_size_limit.py](max/tests/tests/serve/test_body_size_limit.py)
- [max/tests/tests/serve/test_completions_stream_errors.py](max/tests/tests/serve/test_completions_stream_errors.py)
- [max/tests/tests/serve/test_config.py](max/tests/tests/serve/test_config.py)
- [max/tests/tests/serve/test_file_uri.py](max/tests/tests/serve/test_file_uri.py)
- [max/tests/tests/serve/test_image_resolution.py](max/tests/tests/serve/test_image_resolution.py)
- [max/tests/tests/serve/test_image_resolution_perf.py](max/tests/tests/serve/test_image_resolution_perf.py)
- [max/tests/tests/serve/test_kernel_capture_imports.py](max/tests/tests/serve/test_kernel_capture_imports.py)
- [max/tests/tests/serve/test_kernel_capture_replay.py](max/tests/tests/serve/test_kernel_capture_replay.py)
- [max/tests/tests/serve/test_kernel_trace_header.py](max/tests/tests/serve/test_kernel_trace_header.py)
- [max/tests/tests/serve/test_kernel_trace_limits.py](max/tests/tests/serve/test_kernel_trace_limits.py)
- [max/tests/tests/serve/test_llm.py](max/tests/tests/serve/test_llm.py)
- [max/tests/tests/serve/test_logging.py](max/tests/tests/serve/test_logging.py)
- [max/tests/tests/serve/test_openai_request.py](max/tests/tests/serve/test_openai_request.py)
- [max/tests/tests/serve/test_openai_routes.py](max/tests/tests/serve/test_openai_routes.py)
- [max/tests/tests/serve/test_otel_config.py](max/tests/tests/serve/test_otel_config.py)
- [max/tests/tests/serve/test_request.py](max/tests/tests/serve/test_request.py)
- [max/tests/tests/serve/test_request_trace.py](max/tests/tests/serve/test_request_trace.py)
- [max/tests/tests/serve/test_responses_media_fetch.py](max/tests/tests/serve/test_responses_media_fetch.py)
- [max/tests/tests/serve/test_span_parenting.py](max/tests/tests/serve/test_span_parenting.py)
- [max/tests/tests/serve/test_telemetry_worker.py](max/tests/tests/serve/test_telemetry_worker.py)
- [max/tests/tests/serve/test_zmq_interface.py](max/tests/tests/serve/test_zmq_interface.py)

</details>



## Purpose and Scope

The MAX serving infrastructure provides a high-performance, production-ready system for deploying AI models. It features an OpenAI-compatible REST API, advanced request scheduling with prefill/decode separation, overlap execution, and multi-accelerator support. The system handles continuous batching, paged KV caching, structured output grammars, and tool parsing to maximize inference throughput and minimize latency.

Sources: [max/python/max/serve/api_server.py:63-63](), [max/python/max/serve/router/openai_routes.py:14-15]()

## Architecture Overview

The serving stack is divided into the API frontend (`fastapi_app`), routing modules (`openai_create_chat_completion`), scheduling and batch construction layers, and model execution pipelines (`TokenGeneratorPipeline`, `OverlapTextGenerationPipeline`).

Title: MAX Serving Code Entity Architecture
```mermaid
graph TB
    subgraph "API Layer (max.serve)"
        A["fastapi_app()"] --> B["openai_create_chat_completion()"]
        B --> C["openai_parse_chat_completion_request()"]
    end
    
    subgraph "Scheduling & Worker (max.serve.scheduler)"
        D["ZmqModelWorkerProxy"] --> E["DecodeScheduler"]
        E --> F["TextBatchConstructor"]
        F --> G["PagedKVCacheManagerInterface"]
    end
    
    subgraph "Execution Layer (max.pipelines)"
        E --> H["TokenGeneratorPipeline"]
        H --> I["OverlapTextGenerationPipeline"]
        I --> J["InferenceSession"]
    end
```
Sources: [max/python/max/serve/api_server.py:63-63](), [max/python/max/router/openai_routes.py:100-121](), [max/python/max/serve/pipelines/llm.py:14-16](), [max/python/max/pipelines/lib/pipeline_variants/overlap_text_generation.py:13-16]()

## API Endpoints and OpenAI Compatibility

MAX Serving implements standard industry protocols to ensure drop-in compatibility with the OpenAI API specification while exposing extensions for reasoning and token inspection.

### OpenAI-Compatible API Routes
The routing layer maps HTTP requests to execution workflows in `max.serve.router.openai_routes`:
*   **Chat Completions**: `/v1/chat/completions` handled via `openai_create_chat_completion()` [max/python/max/serve/router/openai_routes.py:117-118]().
*   **Completions**: `/v1/completions` handled via `openai_create_completion()` [max/python/max/serve/router/openai_routes.py:118-119]().
*   **Request Parsing**: `openai_parse_chat_completion_request()` extracts messages, media references, and parameters [max/python/max/serve/router/openai_routes.py:119-120]().

### Request and Response Schemas
Requests and responses use Pydantic models defined in `max.serve.schemas.openai` which subclass OpenAI's official types to include MAX-specific metadata:
*   `ChatCompletionResponseMessage` and `ChatCompletionStreamResponseDelta`: Extended with `reasoning` and `reasoning_content` fields for chain-of-thought models [max/python/max/serve/schemas/openai.py:125-149]().
*   `TokenIdsMixin`: Conditionally serializes `token_ids` and `prompt_token_ids` when requested by the client [max/python/max/serve/schemas/openai.py:151-172]().

Sources: [max/python/max/serve/router/openai_routes.py:117-120](), [max/python/max/serve/schemas/openai.py:125-172]()

## Structured Output and Tool Parsing

MAX integrates grammar constraints and tool definitions directly into the generation loop via xgrammar shims and custom parsers.

Title: Structured Output Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        A["JSON Schema Input"] --> B["Tool Definition Array"]
    end
    
    subgraph "Code Entity Space"
        A --> C["_create_response_format()"]
        B --> D["_convert_chat_completion_tools_to_token_generator_tools()"]
        C --> E["GrammarCompiler"]
        D --> F["StructuralTagToolParser"]
        E --> G["GrammarMatcher"]
        F --> H["LlamaToolParser"]
    end
```

*   **Grammar Compilation**: `GrammarCompiler` and `GrammarMatcher` from the `max._xgrammar` binding compile JSON schemas and enforce bitmasks on token generation [max/tests/integration/pipelines/tokenization/test_xgrammar_shim.py:66-78]().
*   **Tool Parsing**: `StructuralTagToolParser`, `LlamaToolParser`, `Qwen3_5ToolParser`, and `KimiToolParser` normalize tool definitions and parse function call sections [max/python/max/serve/router/openai_routes.py:61-67](), [max/tests/tests/serve/test_openai_routes.py:41-43]().
*   **Helper Utilities**: `StructuredOutputHelper` manages region delimiters and rejection diagnostics during generation steps [max/python/max/pipelines/lib/pipeline_variants/utils.py:186-189]().

Sources: [max/python/max/serve/router/openai_routes.py:61-67](), [max/python/max/pipelines/lib/pipeline_variants/utils.py:186-189](), [max/tests/integration/pipelines/tokenization/test_xgrammar_shim.py:66-78](), [max/tests/tests/serve/test_openai_routes.py:41-43]()

## Streaming and Detokenization

Streaming responses are managed through Server-Sent Events (SSE) and buffered text transformation.
*   **Chunk Generation**: `TokenGeneratorOutput` represents token chunks containing `decoded_tokens`, `token_log_probabilities`, and committed `token_ids` [max/python/max/serve/pipelines/llm.py:64-107]().
*   **Output Merging**: `_merge_outputs()` combines consecutive chunk structures while preserving state across the streaming lifespan [max/python/max/serve/pipelines/llm.py:108-168]().
*   **Stream Initiation**: `_start_stream()` evaluates initial generator yields (such as grammar validation failures) before returning HTTP 200 headers [max/python/max/serve/router/openai_routes.py:191-203]().

Sources: [max/python/max/serve/router/openai_routes.py:191-203](), [max/python/max/serve/pipelines/llm.py:64-168]()

## Scheduler Design and Overlap Execution

The scheduling layer coordinates continuous batching, prefill/decode disaggregation, and overlapping host logic with GPU kernel execution.
*   **Overlap Pipeline**: `OverlapTextGenerationPipeline` overlaps CPU input processing (`I3`) and output handling (`O3`) with GPU kernel execution (`K3`) for single-step requests [max/python/max/pipelines/lib/pipeline_variants/overlap_text_generation.py:15-28]().
*   **Future Token Realization**: `RealizeFutureTokenProcessor` scatters generated tokens into placeholder future token slots when consecutive batches share requests [max/python/max/pipelines/lib/pipeline_variants/overlap_text_generation.py:29-54]().
*   **Response Building**: `build_response()` updates token buffers and evaluates termination thresholds based on `max_seq_len` [max/python/max/pipelines/lib/pipeline_variants/utils.py:84-122]().

Sources: [max/python/max/pipelines/lib/pipeline_variants/overlap_text_generation.py:15-58](), [max/python/max/pipelines/lib/pipeline_variants/utils.py:84-122]()

## Telemetry and Metrics

The serving stack integrates OpenTelemetry tracing and performance metrics.
*   **Trace Context**: `request_trace_ctx` and `set_phase_parent()` propagate tracing spans across request handlers and model workers [max/python/max/serve/router/openai_routes.py:160-161]().
*   **Metrics Collection**: `METRICS` records conversation turns, token throughput, and request latencies [max/python/max/serve/router/openai_routes.py:162-162]().
*   **Stopwatch**: `StopWatch` measures fine-grained phase execution times for telemetry logging [max/python/max/serve/router/openai_routes.py:163-163]().

Sources: [max/python/max/serve/router/openai_routes.py:160-163]()

---

# Page: Pipeline Testing and Verification

# Pipeline Testing and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GraphCompiler/utils/warm_cache_pipeline_models.sh](GraphCompiler/utils/warm_cache_pipeline_models.sh)
- [bazel/internal/find_tests_missing_on_ci.py](bazel/internal/find_tests_missing_on_ci.py)
- [bazel/pip/pycross/download.py](bazel/pip/pycross/download.py)
- [bazel/pip/pydeps/BUILD.bazel](bazel/pip/pydeps/BUILD.bazel)
- [bazel/pip/pydeps/pydeps_test.py](bazel/pip/pydeps/pydeps_test.py)
- [bazel/pip/pydeps/test_pydeps_xml.py](bazel/pip/pydeps/test_pydeps_xml.py)
- [bazel/pip/requirements/BUILD.bazel](bazel/pip/requirements/BUILD.bazel)
- [max/kernels/src/nn/indexer_k_store.mojo](max/kernels/src/nn/indexer_k_store.mojo)
- [max/kernels/src/nn/paged_store_utils.mojo](max/kernels/src/nn/paged_store_utils.mojo)
- [max/python/max/pipelines/architectures/gemma4/recipes/gemma4_31b_rust_tiered_kvconnector.yaml](max/python/max/pipelines/architectures/gemma4/recipes/gemma4_31b_rust_tiered_kvconnector.yaml)
- [max/python/max/pipelines/architectures/kimik2_5/recipes/nvfp4_kimi_k2_6_dpep_8x_b200.yaml](max/python/max/pipelines/architectures/kimik2_5/recipes/nvfp4_kimi_k2_6_dpep_8x_b200.yaml)
- [max/python/max/pipelines/architectures/nemotron_h_modulev3/recipes/lightning_nvfp4.yaml](max/python/max/pipelines/architectures/nemotron_h_modulev3/recipes/lightning_nvfp4.yaml)
- [max/python/max/pipelines/architectures/nemotron_h_modulev3/recipes/lightning_nvfp4_dspark.yaml](max/python/max/pipelines/architectures/nemotron_h_modulev3/recipes/lightning_nvfp4_dspark.yaml)
- [max/python/max/pipelines/architectures/qwen3_5/layers/text_rotary.py](max/python/max/pipelines/architectures/qwen3_5/layers/text_rotary.py)
- [max/python/max/pipelines/architectures/qwen3_5/recipes/qwen38_27b_rust_tiered_kvconnector.yaml](max/python/max/pipelines/architectures/qwen3_5/recipes/qwen38_27b_rust_tiered_kvconnector.yaml)
- [max/tests/integration/accuracy/BUILD.bazel](max/tests/integration/accuracy/BUILD.bazel)
- [max/tests/integration/accuracy/dataset_eval_configs/google/gemma-4-26B-A4B-it.sh](max/tests/integration/accuracy/dataset_eval_configs/google/gemma-4-26B-A4B-it.sh)
- [max/tests/integration/accuracy/dataset_eval_configs/google/gemma-4-31B-it.sh](max/tests/integration/accuracy/dataset_eval_configs/google/gemma-4-31B-it.sh)
- [max/tests/integration/accuracy/dataset_eval_configs/nvidia/DeepSeek-V4.1-Flash-NVFP4.sh](max/tests/integration/accuracy/dataset_eval_configs/nvidia/DeepSeek-V4.1-Flash-NVFP4.sh)
- [max/tests/integration/accuracy/dataset_eval_matrix.py](max/tests/integration/accuracy/dataset_eval_matrix.py)
- [max/tests/integration/accuracy/llm_fuzz/README.md](max/tests/integration/accuracy/llm_fuzz/README.md)
- [max/tests/integration/accuracy/llm_fuzz/client.py](max/tests/integration/accuracy/llm_fuzz/client.py)
- [max/tests/integration/accuracy/llm_fuzz/configs/README.md](max/tests/integration/accuracy/llm_fuzz/configs/README.md)
- [max/tests/integration/accuracy/llm_fuzz/configs/amd/MiniMax-M3-MXFP4-ep-tp.sh](max/tests/integration/accuracy/llm_fuzz/configs/amd/MiniMax-M3-MXFP4-ep-tp.sh)
- [max/tests/integration/accuracy/llm_fuzz/configs/amd/MiniMax-M3-MXFP8-ep-tp.sh](max/tests/integration/accuracy/llm_fuzz/configs/amd/MiniMax-M3-MXFP8-ep-tp.sh)
- [max/tests/integration/accuracy/llm_fuzz/configs/google/gemma-4-31B-it.sh](max/tests/integration/accuracy/llm_fuzz/configs/google/gemma-4-31B-it.sh)
- [max/tests/integration/accuracy/llm_fuzz/configs/meta-models/muse-glimmer-known-failures.sh](max/tests/integration/accuracy/llm_fuzz/configs/meta-models/muse-glimmer-known-failures.sh)
- [max/tests/integration/accuracy/llm_fuzz/configs/minimax-m3-known-failures.sh](max/tests/integration/accuracy/llm_fuzz/configs/minimax-m3-known-failures.sh)
- [max/tests/integration/accuracy/llm_fuzz/configs/minimax/MiniMax-M3-MXFP8-ep-dp.sh](max/tests/integration/accuracy/llm_fuzz/configs/minimax/MiniMax-M3-MXFP8-ep-dp.sh)
- [max/tests/integration/accuracy/llm_fuzz/configs/minimax/MiniMax-M3-MXFP8-ep-tp.sh](max/tests/integration/accuracy/llm_fuzz/configs/minimax/MiniMax-M3-MXFP8-ep-tp.sh)
- [max/tests/integration/accuracy/llm_fuzz/configs/nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4__dspark-tp2.sh](max/tests/integration/accuracy/llm_fuzz/configs/nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4__dspark-tp2.sh)
- [max/tests/integration/accuracy/llm_fuzz/configs/poolside/Laguna-S-2.1-NVFP4-known-failures.txt](max/tests/integration/accuracy/llm_fuzz/configs/poolside/Laguna-S-2.1-NVFP4-known-failures.txt)
- [max/tests/integration/accuracy/llm_fuzz/configs/poolside/Laguna-S-2.1-NVFP4.sh](max/tests/integration/accuracy/llm_fuzz/configs/poolside/Laguna-S-2.1-NVFP4.sh)
- [max/tests/integration/accuracy/llm_fuzz/configs/reflection/Beam-1.0-501B-A23B-NVFP4-known-failures.txt](max/tests/integration/accuracy/llm_fuzz/configs/reflection/Beam-1.0-501B-A23B-NVFP4-known-failures.txt)
- [max/tests/integration/accuracy/llm_fuzz/configs/reflection/Beam-1.0-501B-A23B-NVFP4.sh](max/tests/integration/accuracy/llm_fuzz/configs/reflection/Beam-1.0-501B-A23B-NVFP4.sh)
- [max/tests/integration/accuracy/llm_fuzz/configs/tencent/hy4-known-failures.sh](max/tests/integration/accuracy/llm_fuzz/configs/tencent/hy4-known-failures.sh)
- [max/tests/integration/accuracy/llm_fuzz/configs/zai-org/GLM-5.3-Flash-FP8-ep-tp.sh](max/tests/integration/accuracy/llm_fuzz/configs/zai-org/GLM-5.3-Flash-FP8-ep-tp.sh)
- [max/tests/integration/accuracy/llm_fuzz/configs/zai-org/glm53-flash-known-failures.sh](max/tests/integration/accuracy/llm_fuzz/configs/zai-org/glm53-flash-known-failures.sh)
- [max/tests/integration/accuracy/llm_fuzz/fuzz.py](max/tests/integration/accuracy/llm_fuzz/fuzz.py)
- [max/tests/integration/accuracy/llm_fuzz/model_config.py](max/tests/integration/accuracy/llm_fuzz/model_config.py)
- [max/tests/integration/accuracy/llm_fuzz/scenarios/_image_fixtures.py](max/tests/integration/accuracy/llm_fuzz/scenarios/_image_fixtures.py)
- [max/tests/integration/accuracy/llm_fuzz/scenarios/_image_stress_common.py](max/tests/integration/accuracy/llm_fuzz/scenarios/_image_stress_common.py)
- [max/tests/integration/accuracy/llm_fuzz/scenarios/_needle.py](max/tests/integration/accuracy/llm_fuzz/scenarios/_needle.py)
- [max/tests/integration/accuracy/llm_fuzz/scenarios/_video_fixtures.py](max/tests/integration/accuracy/llm_fuzz/scenarios/_video_fixtures.py)
- [max/tests/integration/accuracy/llm_fuzz/scenarios/heterogeneous_batch_tool_call_invariance.py](max/tests/integration/accuracy/llm_fuzz/scenarios/heterogeneous_batch_tool_call_invariance.py)
- [max/tests/integration/accuracy/llm_fuzz/scenarios/image_kv_saturation.py](max/tests/integration/accuracy/llm_fuzz/scenarios/image_kv_saturation.py)
- [max/tests/integration/accuracy/llm_fuzz/scenarios/image_stress.py](max/tests/integration/accuracy/llm_fuzz/scenarios/image_stress.py)
- [max/tests/integration/accuracy/llm_fuzz/scenarios/needle_prefix_cache.py](max/tests/integration/accuracy/llm_fuzz/scenarios/needle_prefix_cache.py)
- [max/tests/integration/accuracy/llm_fuzz/scenarios/openai_spec_compliance.py](max/tests/integration/accuracy/llm_fuzz/scenarios/openai_spec_compliance.py)
- [max/tests/integration/accuracy/llm_fuzz/scenarios/validation/production_resilience.py](max/tests/integration/accuracy/llm_fuzz/scenarios/validation/production_resilience.py)
- [max/tests/integration/accuracy/llm_fuzz/scenarios/validation/tc_advanced.py](max/tests/integration/accuracy/llm_fuzz/scenarios/validation/tc_advanced.py)
- [max/tests/integration/accuracy/llm_fuzz/scenarios/validation/tc_basics.py](max/tests/integration/accuracy/llm_fuzz/scenarios/validation/tc_basics.py)
- [max/tests/integration/accuracy/llm_fuzz/scenarios/validation/tc_schema_enforcement.py](max/tests/integration/accuracy/llm_fuzz/scenarios/validation/tc_schema_enforcement.py)
- [max/tests/integration/accuracy/llm_fuzz/scenarios/validation/tc_streaming_protocol.py](max/tests/integration/accuracy/llm_fuzz/scenarios/validation/tc_streaming_protocol.py)
- [max/tests/integration/accuracy/llm_fuzz/scenarios/video_stress.py](max/tests/integration/accuracy/llm_fuzz/scenarios/video_stress.py)
- [max/tests/integration/accuracy/llm_fuzz/test_client_streaming.py](max/tests/integration/accuracy/llm_fuzz/test_client_streaming.py)
- [max/tests/integration/accuracy/llm_fuzz/test_needle.py](max/tests/integration/accuracy/llm_fuzz/test_needle.py)
- [max/tests/integration/accuracy/llm_fuzz_matrix.py](max/tests/integration/accuracy/llm_fuzz_matrix.py)
- [max/tests/integration/accuracy/logit_verification/BUILD.bazel](max/tests/integration/accuracy/logit_verification/BUILD.bazel)
- [max/tests/integration/accuracy/logit_verification/logit_verification_config.py](max/tests/integration/accuracy/logit_verification/logit_verification_config.py)
- [max/tests/integration/accuracy/logit_verification/logit_verification_config.yaml](max/tests/integration/accuracy/logit_verification/logit_verification_config.yaml)
- [max/tests/integration/accuracy/logit_verification/make_goldens_bazel_accessible.py](max/tests/integration/accuracy/logit_verification/make_goldens_bazel_accessible.py)
- [max/tests/integration/accuracy/logit_verification/test_logit_verification_config.py](max/tests/integration/accuracy/logit_verification/test_logit_verification_config.py)
- [max/tests/integration/accuracy/pipelines_llm_fuzz.py](max/tests/integration/accuracy/pipelines_llm_fuzz.py)
- [max/tests/integration/accuracy/pipelines_llm_fuzz_main.py](max/tests/integration/accuracy/pipelines_llm_fuzz_main.py)
- [max/tests/integration/accuracy/pipelines_lm_eval.py](max/tests/integration/accuracy/pipelines_lm_eval.py)
- [max/tests/integration/accuracy/smoke_tests/BUILD.bazel](max/tests/integration/accuracy/smoke_tests/BUILD.bazel)
- [max/tests/integration/accuracy/smoke_tests/README.md](max/tests/integration/accuracy/smoke_tests/README.md)
- [max/tests/integration/accuracy/smoke_tests/conftest.py](max/tests/integration/accuracy/smoke_tests/conftest.py)
- [max/tests/integration/accuracy/smoke_tests/endpoint_smoke_test.py](max/tests/integration/accuracy/smoke_tests/endpoint_smoke_test.py)
- [max/tests/integration/accuracy/smoke_tests/eval_runner.py](max/tests/integration/accuracy/smoke_tests/eval_runner.py)
- [max/tests/integration/accuracy/smoke_tests/inference_server_harness.py](max/tests/integration/accuracy/smoke_tests/inference_server_harness.py)
- [max/tests/integration/accuracy/smoke_tests/prefetch_hf_repos.py](max/tests/integration/accuracy/smoke_tests/prefetch_hf_repos.py)
- [max/tests/integration/accuracy/smoke_tests/smoke_test.py](max/tests/integration/accuracy/smoke_tests/smoke_test.py)
- [max/tests/integration/accuracy/smoke_tests/smoke_test_github_matrix.py](max/tests/integration/accuracy/smoke_tests/smoke_test_github_matrix.py)
- [max/tests/integration/accuracy/smoke_tests/test_bisect_smoke_test.py](max/tests/integration/accuracy/smoke_tests/test_bisect_smoke_test.py)
- [max/tests/integration/accuracy/smoke_tests/test_eval_metrics.py](max/tests/integration/accuracy/smoke_tests/test_eval_metrics.py)
- [max/tests/integration/accuracy/smoke_tests/test_prefetch_hf_repos.py](max/tests/integration/accuracy/smoke_tests/test_prefetch_hf_repos.py)
- [max/tests/integration/accuracy/smoke_tests/test_smoke_test.py](max/tests/integration/accuracy/smoke_tests/test_smoke_test.py)
- [max/tests/integration/accuracy/smoke_tests/test_smoke_test_github_matrix.py](max/tests/integration/accuracy/smoke_tests/test_smoke_test_github_matrix.py)
- [max/tests/integration/accuracy/test_llm_fuzz_matrix.py](max/tests/integration/accuracy/test_llm_fuzz_matrix.py)
- [max/tests/integration/accuracy/test_verify_pipelines.py](max/tests/integration/accuracy/test_verify_pipelines.py)
- [max/tests/integration/accuracy/test_verify_pipelines_results.py](max/tests/integration/accuracy/test_verify_pipelines_results.py)
- [max/tests/integration/accuracy/verify_pipelines.py](max/tests/integration/accuracy/verify_pipelines.py)
- [max/tests/integration/test_common/BUILD.bazel](max/tests/integration/test_common/BUILD.bazel)
- [max/tests/integration/test_common/evaluate.py](max/tests/integration/test_common/evaluate.py)
- [max/tests/integration/test_common/mef_precompile.py](max/tests/integration/test_common/mef_precompile.py)
- [max/tests/integration/test_common/storage.py](max/tests/integration/test_common/storage.py)
- [max/tests/integration/test_common/test_data.py](max/tests/integration/test_common/test_data.py)
- [max/tests/integration/test_common/torch_utils.py](max/tests/integration/test_common/torch_utils.py)
- [max/tests/integration/test_common/vllm_utils.py](max/tests/integration/test_common/vllm_utils.py)
- [max/tests/integration/tools/BUILD.bazel](max/tests/integration/tools/BUILD.bazel)
- [max/tests/integration/tools/create_pipelines.py](max/tests/integration/tools/create_pipelines.py)
- [max/tests/integration/tools/precompile_all_pipelines.py](max/tests/integration/tools/precompile_all_pipelines.py)
- [max/tests/integration/tools/precompile_pipeline.bzl](max/tests/integration/tools/precompile_pipeline.bzl)
- [max/tests/integration/tools/run_models.py](max/tests/integration/tools/run_models.py)
- [max/tests/integration/tools/test_precompile_all_pipelines_cpu.py](max/tests/integration/tools/test_precompile_all_pipelines_cpu.py)
- [max/tests/integration/unorganized/BUILD.bazel](max/tests/integration/unorganized/BUILD.bazel)
- [max/tests/integration/unorganized/compare_fusion_errors.py](max/tests/integration/unorganized/compare_fusion_errors.py)
- [max/tests/integration/unorganized/fusion_error_scenarios.py](max/tests/integration/unorganized/fusion_error_scenarios.py)
- [max/tests/integration/unorganized/test_fusion_error_messages.py](max/tests/integration/unorganized/test_fusion_error_messages.py)

</details>



## Purpose and Scope

This document describes the accuracy verification framework for MAX pipelines, including cross-framework comparison infrastructure (`Torch`/`vLLM`/`SGLang` vs `MAX`), numerical metric computation (KL divergence, cosine distance, absolute/relative tolerance, SSIM, LPIPS), logit verification configurations, CI smoke tests, model evaluations, LLM fuzzing matrices, and precompilation tooling. The system validates MAX implementations by comparing model outputs against reference frameworks and golden datasets.

Key components covered:
- **`PipelineOracle` abstraction**: Framework-agnostic interface for instantiating pipelines across `MAX`, `PyTorch`, and `vLLM` [max/tests/integration/tools/create_pipelines.py:165-203]().
- **`verify_pipelines.py`**: Orchestration script for automated accuracy testing and metric reporting [max/tests/integration/accuracy/BUILD.bazel:96-151]().
- **`generate_llm_logits.py`**: Tool for generating golden reference outputs from various frameworks [max/tests/integration/tools/BUILD.bazel:153-171]().
- **Smoke Tests**: High-level CI verification (`smoke_test.py`, `smoke_test_github_matrix.py`) for model serving across different hardware targets (`B200`, `MI355`) [max/tests/integration/accuracy/smoke_tests/smoke_test.py:16-64](), [max/tests/integration/accuracy/smoke_tests/smoke_test_github_matrix.py:24-33]().
- **LLM Fuzzing & Model Evaluations**: Ad-hoc and automated evaluation suites covering reasoning, logic, and long-context generation via `llm_fuzz_matrix.py` and evaluation tools [max/tests/integration/accuracy/llm_fuzz_matrix.py:13-35]().

Sources: [max/tests/integration/accuracy/BUILD.bazel:96-151](), [max/tests/integration/tools/create_pipelines.py:165-203](), [max/tests/integration/accuracy/smoke_tests/smoke_test.py:16-64](), [max/tests/integration/accuracy/llm_fuzz_matrix.py:13-35]()

---

## PipelineOracle Abstraction and Cross-Framework Comparison

The `PipelineOracle` abstract base class provides a unified interface for instantiating and running models across different backends (`MAX`, `PyTorch`, and `vLLM`). Each model architecture supported in integration tests implements an oracle subclass [max/tests/integration/tools/create_pipelines.py:165-203]().

### Bridging Natural Language to Code Entities: Oracle Execution

Diagram: Oracle Execution Architecture
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_MAX[""MAX Inference Pipeline""]
        NL_TORCH[""PyTorch Reference Model""]
        NL_VLLM[""vLLM Serving Engine""]
    end

    subgraph "CodeEntitySpace"
        ABC["create_pipelines.py: PipelineOracle"]
        CREATE_MAX["create_pipelines.py: create_max_pipeline()"]
        CREATE_TORCH["create_pipelines.py: create_torch_pipeline()"]
        CREATE_VLLM["create_pipelines.py: create_vllm_pipeline()"]
    end

    NL_MAX --> ABC
    NL_TORCH --> ABC
    NL_VLLM --> ABC
    
    ABC --> CREATE_MAX
    ABC --> CREATE_TORCH
    ABC --> CREATE_VLLM
```
Sources: [max/tests/integration/tools/create_pipelines.py:165-219]()

### Key Oracle Methods

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `create_max_pipeline` | `MaxPipelineAndTokenizer` | Instantiates a `MAX` pipeline for the given encoding and device specifications [max/tests/integration/tools/create_pipelines.py:194-201](). |
| `create_torch_pipeline` | `TorchModelAndDataProcessor` | Instantiates a PyTorch model via `transformers` for golden generation [max/tests/integration/tools/create_pipelines.py:204-211](). |
| `create_vllm_pipeline` | `VLLMPipeline` | Configures a `vLLM` pipeline with lazy initialization to avoid CUDA context conflicts [max/tests/integration/tools/create_pipelines.py:213-219](). |

Sources: [max/tests/integration/tools/create_pipelines.py:90-219]()

---

## Verification Framework and Configuration

The accuracy framework uses `logit_verification_config.yaml` to define tolerance levels, device compatibility, weight encodings, and pre-generated golden datasets for verifying model correctness [max/tests/integration/accuracy/logit_verification/logit_verification_config.yaml:14-61]().

### Logit Verification Configuration Structure

Pipelines are categorized into **Robust** and **Brittle** models:
- **Robust Pipelines**: Tested with strict absolute and relative tolerance bounds alongside cosine distance and KL divergence thresholds (e.g., `meta-llama/Llama-3.1-8B-Instruct-float32`) [max/tests/integration/accuracy/logit_verification/logit_verification_config.yaml:84-97]().
- **Brittle Pipelines**: Evaluated primarily using aggregate distribution metrics like KL divergence and cosine distance due to inherent numerical sensitivity in quantized or specialized architectures (e.g., GGUF q4_k variants) [max/tests/integration/accuracy/logit_verification/logit_verification_config.yaml:140-158]().
- **Agent Anchors**: Reusable hardware queue descriptors (e.g., `b200_1x`, `b200_8x`, `mi355_1x`, `mi355_4x`) matching ephemeral test runner pools [max/tests/integration/accuracy/logit_verification/logit_verification_config.yaml:21-50]().

Sources: [max/tests/integration/accuracy/logit_verification/logit_verification_config.yaml:21-158]()

### Numerical Metrics

The verification suite computes metrics via `verify.py` and distance modules [max/tests/integration/accuracy/BUILD.bazel:76-94]():
- **Cosine Distance (`cos_dist_threshold`)**: Measures angular dissimilarity between MAX logits and PyTorch/vLLM reference goldens [max/tests/integration/accuracy/logit_verification/logit_verification_config.yaml:59-60]().
- **KL Divergence (`kl_div_threshold`)**: Evaluates the statistical divergence of output probability distributions across token positions [max/tests/integration/accuracy/logit_verification/logit_verification_config.yaml:59-60]().
- **Absolute & Relative Tolerances (`absolute_tolerance`, `relative_tolerance`)**: Bounded elementwise checks for floating-point precision comparisons [max/tests/integration/accuracy/logit_verification/logit_verification_config.yaml:59-60]().
- **SSIM / LPIPS**: Used for multimodal and diffusion generation verification thresholds [max/tests/integration/accuracy/logit_verification/logit_verification_config.yaml:59-60]().

Sources: [max/tests/integration/accuracy/logit_verification/logit_verification_config.yaml:51-112](), [max/tests/integration/accuracy/BUILD.bazel:76-94]()

---

## Golden Generation and Verification Orchestration

The `generate_llm_logits.py` script and `verify_pipelines.py` driver coordinate multi-framework execution and JSON golden artifact serialization [max/tests/integration/tools/BUILD.bazel:153-171](), [max/tests/integration/accuracy/BUILD.bazel:96-151]().

Diagram: Golden Generation Pipeline
```mermaid
graph LR
    subgraph "generate_llm_logits.py"
        CLI["CLIEntrypoint"]
        RUN["generate_llm_logits()"]
    end
    
    subgraph "Backends"
        MAX["MAXPipelineExecution"]
        TORCH["TorchReferenceModel"]
        VLLM["vLLMEngine"]
    end
    
    subgraph "Serialization"
        ENCODE["NumpyEncoderSerialization"]
        JSON["GoldenJSONTarball"]
    end
    
    CLI --> RUN
    RUN --> MAX
    RUN --> TORCH
    RUN --> VLLM
    MAX --> ENCODE
    TORCH --> ENCODE
    VLLM --> ENCODE
    ENCODE --> JSON
```
Sources: [max/tests/integration/tools/BUILD.bazel:153-171](), [max/tests/integration/accuracy/BUILD.bazel:96-151]()

---

## Smoke Testing Infrastructure

CI smoke tests (`smoke_test.py` and `smoke_test_github_matrix.py`) spin up inference servers (`max serve`, `vllm`, `sglang`) and run evaluation smoke tasks (`eval_runner.py`) against the `/v1/chat/completions` API [max/tests/integration/accuracy/smoke_tests/smoke_test.py:15-64]().

### Bridging Natural Language to Code Entities: Smoke Tests

Diagram: Smoke Test Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_MATRIX[""CI Hardware & Model Matrix""]
        NL_SERVER[""Inference Server Lifecycle""]
    end

    subgraph "CodeEntitySpace"
        MATRIX_PY["smoke_test_github_matrix.py: MODELS"]
        RECIPES_PY["smoke_test.py: MODEL_RECIPES"]
        SERVER_HARNESS["inference_server_harness.py: start_server()"]
    end

    NL_MATRIX --> MATRIX_PY
    MATRIX_PY --> RECIPES_PY
    NL_SERVER --> SERVER_HARNESS
```
Sources: [max/tests/integration/accuracy/smoke_tests/smoke_test.py:85-127](), [max/tests/integration/accuracy/smoke_tests/smoke_test_github_matrix.py:24-135]()

- **`MODEL_RECIPES`**: Maps HuggingFace repository variants (`__modulev3`, `__eagle`, `__dflash`, `__mtp`) to portable architectural YAML configuration files [max/tests/integration/accuracy/smoke_tests/smoke_test.py:85-127]().
- **`RUNNERS`**: Defines accelerator allocation targets (`modrunner-b200-efa`, `modrunner-mi355`, and multi-GPU configurations) [max/tests/integration/accuracy/smoke_tests/smoke_test_github_matrix.py:24-33]().

Sources: [max/tests/integration/accuracy/smoke_tests/smoke_test.py:85-127](), [max/tests/integration/accuracy/smoke_tests/smoke_test_github_matrix.py:24-33]()

---

## LLM Fuzzing and Model Evaluations

The LLM fuzzing framework (`llm_fuzz_matrix.py`) defines targeted stress-test and validation pipelines for complex distributed topologies, tensor parallelism, and expert parallelism configurations [max/tests/integration/accuracy/llm_fuzz_matrix.py:13-35]().

- **`PIPELINES` Matrix**: Configures high-concurrency model entries such as `nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4__dspark-tp2`, `meta-models/Muse-Spark-Open-816B-A42B-NVFP4`, and `MiniMaxAI/MiniMax-M3-MXFP8` across multi-GPU B200 and MI355X nodes [max/tests/integration/accuracy/llm_fuzz_matrix.py:36-160]().
- **Precompilation Tooling**: `modular_precompile_pipeline` macros and helper libraries (`mef_precompile.py`, `context_utils.py`) provide batch compilation support to pre-build graph execution artifacts (`.mef` and device-graph packages) prior to serving or CI execution [max/tests/integration/tools/BUILD.bazel:3](), [max/tests/integration/test_common/BUILD.bazel:199-243]().

Sources: [max/tests/integration/accuracy/llm_fuzz_matrix.py:13-160](), [max/tests/integration/test_common/BUILD.bazel:199-243]()

---

# Page: MAX Graph API

# MAX Graph API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GraphCompiler/lib/MODialect/Patterns/ShapeOpSinking.cpp](GraphCompiler/lib/MODialect/Patterns/ShapeOpSinking.cpp)
- [GraphCompiler/test/integration/cpu/E2E/inline-broadcast-constant-scalars.mlir](GraphCompiler/test/integration/cpu/E2E/inline-broadcast-constant-scalars.mlir)
- [GraphCompiler/test/integration/cpu/MODialect/softmax.mlir](GraphCompiler/test/integration/cpu/MODialect/softmax.mlir)
- [GraphCompiler/test/mo-opt/MAPDialect/Transforms/PrologueFusion/prologue_fusion.mlir](GraphCompiler/test/mo-opt/MAPDialect/Transforms/PrologueFusion/prologue_fusion.mlir)
- [GraphCompiler/test/mo-opt/MODialect/Transforms/SymbolicOptimization/sink-reshape-like-ops.mlir](GraphCompiler/test/mo-opt/MODialect/Transforms/SymbolicOptimization/sink-reshape-like-ops.mlir)
- [GraphCompiler/test/mo-opt/MODialect/Transforms/flatten-elementwise.mlir](GraphCompiler/test/mo-opt/MODialect/Transforms/flatten-elementwise.mlir)
- [Mojo/stdlib/std/memory/_poison.mojo](Mojo/stdlib/std/memory/_poison.mojo)
- [Mojo/stdlib/test/memory/uninit_check/BUILD.bazel](Mojo/stdlib/test/memory/uninit_check/BUILD.bazel)
- [Mojo/stdlib/test/memory/uninit_check/test_uninit_check_report_mode.mojo](Mojo/stdlib/test/memory/uninit_check/test_uninit_check_report_mode.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_attention_unfused.mojo](max/kernels/benchmarks/gpu/nn/bench_attention_unfused.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_softmax.mojo](max/kernels/benchmarks/gpu/nn/bench_softmax.mojo)
- [max/kernels/src/nn/softmax.mojo](max/kernels/src/nn/softmax.mojo)
- [max/kernels/src/nn/toppminp.mojo](max/kernels/src/nn/toppminp.mojo)
- [max/kernels/test/gpu/nn/test_softmax.mojo](max/kernels/test/gpu/nn/test_softmax.mojo)
- [max/kernels/test/graph_compiler/BUILD.bazel](max/kernels/test/graph_compiler/BUILD.bazel)
- [max/kernels/test/graph_compiler/test_index_reshape.mojo](max/kernels/test/graph_compiler/test_index_reshape.mojo)
- [max/kernels/test/graph_compiler/test_slice_view_alignment.mojo](max/kernels/test/graph_compiler/test_slice_view_alignment.mojo)
- [max/python/docs/engine.rst](max/python/docs/engine.rst)
- [max/python/max/_core/dtype.pyi](max/python/max/_core/dtype.pyi)
- [max/python/max/_core/engine.pyi](max/python/max/_core/engine.pyi)
- [max/python/max/_core/graph.pyi](max/python/max/_core/graph.pyi)
- [max/python/max/_core/profiler.pyi](max/python/max/_core/profiler.pyi)
- [max/python/max/_core/safetensors.pyi](max/python/max/_core/safetensors.pyi)
- [max/python/max/_interpreter_ops/reduce_axis_gc.py](max/python/max/_interpreter_ops/reduce_axis_gc.py)
- [max/python/max/dtype/dtype.py](max/python/max/dtype/dtype.py)
- [max/python/max/dtype/dtype_extension.py](max/python/max/dtype/dtype_extension.py)
- [max/python/max/engine/__init__.py](max/python/max/engine/__init__.py)
- [max/python/max/engine/_precompiled_mefs.py](max/python/max/engine/_precompiled_mefs.py)
- [max/python/max/engine/api.py](max/python/max/engine/api.py)
- [max/python/max/graph/dtype_promotion.py](max/python/max/graph/dtype_promotion.py)
- [max/python/max/graph/graph.py](max/python/max/graph/graph.py)
- [max/python/max/graph/ops/concat.py](max/python/max/graph/ops/concat.py)
- [max/python/max/graph/ops/conditional.py](max/python/max/graph/ops/conditional.py)
- [max/python/max/graph/ops/constant.py](max/python/max/graph/ops/constant.py)
- [max/python/max/graph/ops/conv.py](max/python/max/graph/ops/conv.py)
- [max/python/max/graph/ops/conv_transpose.py](max/python/max/graph/ops/conv_transpose.py)
- [max/python/max/graph/ops/elementwise.py](max/python/max/graph/ops/elementwise.py)
- [max/python/max/graph/ops/group_norm.py](max/python/max/graph/ops/group_norm.py)
- [max/python/max/graph/ops/layer_norm.py](max/python/max/graph/ops/layer_norm.py)
- [max/python/max/graph/ops/matmul.py](max/python/max/graph/ops/matmul.py)
- [max/python/max/graph/ops/reduction.py](max/python/max/graph/ops/reduction.py)
- [max/python/max/graph/ops/rms_norm.py](max/python/max/graph/ops/rms_norm.py)
- [max/python/max/graph/ops/sequence.py](max/python/max/graph/ops/sequence.py)
- [max/python/max/graph/ops/while_loop.py](max/python/max/graph/ops/while_loop.py)
- [max/tests/integration/graph/BUILD.bazel](max/tests/integration/graph/BUILD.bazel)
- [max/tests/integration/graph/conftest.py](max/tests/integration/graph/conftest.py)
- [max/tests/integration/graph/fusion_utils.py](max/tests/integration/graph/fusion_utils.py)
- [max/tests/integration/graph/multi_gpu/BUILD.bazel](max/tests/integration/graph/multi_gpu/BUILD.bazel)
- [max/tests/integration/graph/multi_gpu/test_engine_device_graph.py](max/tests/integration/graph/multi_gpu/test_engine_device_graph.py)
- [max/tests/integration/graph/test_canonical_fused_graph.py](max/tests/integration/graph/test_canonical_fused_graph.py)
- [max/tests/integration/graph/test_debug_config.py](max/tests/integration/graph/test_debug_config.py)
- [max/tests/integration/graph/test_debug_config_integration.py](max/tests/integration/graph/test_debug_config_integration.py)
- [max/tests/integration/graph/test_elementwise_fusion.py](max/tests/integration/graph/test_elementwise_fusion.py)
- [max/tests/integration/graph/test_engine_device_graph.py](max/tests/integration/graph/test_engine_device_graph.py)
- [max/tests/integration/graph/test_epilogue_fusion.py](max/tests/integration/graph/test_epilogue_fusion.py)
- [max/tests/integration/graph/test_fusion_utils.py](max/tests/integration/graph/test_fusion_utils.py)
- [max/tests/integration/graph/test_mutable_load_fusion.py](max/tests/integration/graph/test_mutable_load_fusion.py)
- [max/tests/integration/graph/test_prologue_fusion.py](max/tests/integration/graph/test_prologue_fusion.py)
- [max/tests/integration/graph/test_reshape_epilogue_fusion.py](max/tests/integration/graph/test_reshape_epilogue_fusion.py)
- [max/tests/integration/graph/test_reshape_prologue_fusion.py](max/tests/integration/graph/test_reshape_prologue_fusion.py)
- [max/tests/integration/graph/test_view_fusion.py](max/tests/integration/graph/test_view_fusion.py)
- [max/tests/integration/graph/test_view_fusion_gpu.py](max/tests/integration/graph/test_view_fusion_gpu.py)
- [max/tests/integration/unorganized/test_dtype.py](max/tests/integration/unorganized/test_dtype.py)
- [max/tests/tests/engine/BUILD.bazel](max/tests/tests/engine/BUILD.bazel)
- [max/tests/tests/engine/test_precompiled_mefs.py](max/tests/tests/engine/test_precompiled_mefs.py)
- [max/tests/tests/graph/conftest.py](max/tests/tests/graph/conftest.py)
- [max/tests/tests/graph/ops/test_constant.py](max/tests/tests/graph/ops/test_constant.py)
- [max/tests/tests/graph/ops/test_random.py](max/tests/tests/graph/ops/test_random.py)
- [max/tests/tests/graph/test_graph.py](max/tests/tests/graph/test_graph.py)
- [max/tests/tests/graph/utils/test_load_safetensors.py](max/tests/tests/graph/utils/test_load_safetensors.py)
- [max/tests/tests/profiler/BUILD.bazel](max/tests/tests/profiler/BUILD.bazel)
- [max/tests/tests/profiler/test_enum_tracing.py](max/tests/tests/profiler/test_enum_tracing.py)
- [max/tests/tests/profiler/test_profiling.py](max/tests/tests/profiler/test_profiling.py)

</details>



## Purpose and scope

This page describes the Python MAX Graph API as evidenced by the available code: graph construction and its MLIR-facing bindings, the visible `Value` and type interfaces, graph-to-engine execution, and the integration-test structure. The supplied excerpts do not include the implementations of `value.py`, `type.py`, `dim.py`, individual operation modules, or weight-loading internals, so those details are not inferred here [max/python/max/graph/graph.py:32-77]().

Sources: [max/python/max/graph/graph.py:32-77]()

## Graph Construction Core

The graph module imports core Python bindings for MLIR `Block`, `OpBuilder`, `Operation`, `Type`, `Value`, and `graph`, along with the `builtin`, `kgen`, and `mo` dialect bindings. Its public graph-facing imports include `Type`, `TensorType`, `BufferType`, and `SymbolicDim` from the type module, and `Value`, `TensorValue`, and `BufferValue` from the value module. The graph module also imports `Weight` [max/python/max/graph/graph.py:32-77]().

The shown code defines `GraphOutputs` as a value or tensor-value-like leaf, or a nested sequence or mapping of those leaves. Its documented contract allows sequences and mappings as output trees; mapping keys name outputs, while leaves represent outputs in order [max/python/max/graph/graph.py:65-76]().

### Key Classes and Entities

| Entity | Role visible in the supplied code |
|---|---|
| `Graph` | The graph module imports and uses `Graph` as the graph-construction context and as the owner of per-device chain state [max/python/max/graph/graph.py:79-89] [max/python/max/graph/graph.py:125-152](). |
| `Value` | Imported as a generic graph value and accepted as a `GraphOutputs` leaf [max/python/max/graph/graph.py:65-76](). |
| `TensorValue` / `TensorValueLike` | Imported graph value types; `TensorValueLike` may be used as a `GraphOutputs` leaf [max/python/max/graph/graph.py:65-76](). |
| `BufferValue` | Imported from the graph value module. The supplied excerpt does not show its implementation or behavior [max/python/max/graph/graph.py:65-66](). |
| `Type` / `TensorType` / `BufferType` | Imported from the graph type module. The supplied excerpt does not show their definitions or conversion rules [max/python/max/graph/graph.py:57-64](). |
| `SymbolicDim` | Imported from the graph type module; the supplied excerpt does not show its definition or arithmetic behavior [max/python/max/graph/graph.py:57-64](). |
| `Weight` | Imported by the graph module; the supplied excerpt does not show its implementation or loading behavior [max/python/max/graph/graph.py:77](). |

Sources: [max/python/max/graph/graph.py:32-77]()

### Data Flow and Context Management

`CURRENT_GRAPH` is a module-level `ContextVar` typed to hold a `Graph`. The module also declares `_CURRENT_PROFILE_SCOPES` as a context variable holding a tuple of `(name, color)` pairs; its comments note that it is shared at module level rather than scoped per graph, and caution against constructing a nested graph while a sibling graph’s profile scope is active [max/python/max/graph/graph.py:79-89]().

`_DeviceChainMap` subclasses `OrderedDict` and keeps a reference to its `Graph`. On access to a device with no registered chain, it either asks the graph to add a chain block argument or seeds the chain from the CPU chain, depending on the graph’s chain-input and current-block state. The code comments explain that control-flow regions currently merge new device chains with the global chain rather than passing those chains through parent-scope block arguments. Iteration sorts devices by device type and ID; `pack` appends ordered chain values to user values, and `unpack` is documented as the inverse operation [max/python/max/graph/graph.py:125-152] [max/python/max/graph/graph.py:154-181]().

#### Diagram: Natural-Language Graph Concepts to Code Entities

```mermaid
graph LR
    subgraph "Natural Language Space"
        GraphContainer["Graph container"]
        GraphOutput["Graph output tree"]
        DeviceOrdering["Per-device operation ordering"]
    end
    subgraph "Code Entity Space"
        Graph["Graph"]
        GraphOutputs["GraphOutputs"]
        CurrentGraph["CURRENT_GRAPH"]
        DeviceChainMap["_DeviceChainMap"]
        ChainValue["_ChainValue"]
        MoDialect["mo"]
    end
    GraphContainer --> Graph
    GraphOutput --> GraphOutputs
    Graph --> CurrentGraph
    DeviceOrdering --> DeviceChainMap
    DeviceChainMap --> ChainValue
    ChainValue --> MoDialect
```

Sources: [max/python/max/graph/graph.py:38-43] [max/python/max/graph/graph.py:65-89] [max/python/max/graph/graph.py:121-181]()

## Operations (`ops`)

The supplied graph tests demonstrate construction of graphs using `ops.add`, `ops.transpose`, and `ops.cast`, and tensor-value arithmetic using `+`. They check the resulting graph operation text for `rmo.add`, `mo.output`, and output types containing propagated shape, dtype, and device information. These are examples of tested behavior, not a complete inventory of available operations [max/tests/tests/graph/test_graph.py:64-123] [max/tests/tests/graph/test_graph.py:135-164] [max/tests/tests/graph/test_graph.py:167-181]().

The graph module imports the `mo` dialect through both `max._core.dialects` and `max.mlir.dialects`. The graph tests also import the `rmo` dialect and assert that an addition graph contains `rmo.add`. The provided excerpts do not establish the complete dialect lowering or optimization path for each operation [max/python/max/graph/graph.py:38-49] [max/tests/tests/graph/test_graph.py:24-36] [max/tests/tests/graph/test_graph.py:150-164]().

Sources: [max/python/max/graph/graph.py:38-49] [max/tests/tests/graph/test_graph.py:24-36] [max/tests/tests/graph/test_graph.py:64-123] [max/tests/tests/graph/test_graph.py:135-181]()

## Weight Loading and Model Formats

The graph module imports `Weight` from `.weight`, but the supplied excerpt does not include the class definition or weight-loading implementation. The integration-test BUILD file identifies `test_load_weights_no_deps.py` as a separate graph test and lists `gguf` as a dependency for the common graph tests, with a comment describing it as an optional dependency of `max.graph` used to test loading weights. These references establish test and dependency coverage, not supported formats, placement behavior, or loading semantics [max/python/max/graph/graph.py:77] [max/tests/integration/graph/BUILD.bazel:49-54] [max/tests/integration/graph/BUILD.bazel:99-117] [max/tests/integration/graph/BUILD.bazel:146-150]().

Sources: [max/python/max/graph/graph.py:77] [max/tests/integration/graph/BUILD.bazel:49-54] [max/tests/integration/graph/BUILD.bazel:99-117] [max/tests/integration/graph/BUILD.bazel:146-150]()

## MLIR Dialect Bindings

The graph implementation imports core IR classes (`Block`, `OpBuilder`, `Operation`, `Type`, and `Value`) from `max._core`, and imports `builtin`, `kgen`, and `mo` dialect modules from `max._core.dialects`. It also imports `mo` from `max.mlir.dialects`. The excerpt shows these bindings as graph-module dependencies; it does not define the dialect operations or describe a complete lowering pipeline [max/python/max/graph/graph.py:32-49]().

The graph tests exercise MLIR packaging by creating an `mlir.Context`, an unknown `mlir.Location`, and an `mlir.Module`. Other tests inspect the string form of `graph._mlir_op`, including checks for `mo.tensor` output types and `rmo.add` / `mo.output` [max/tests/tests/graph/test_graph.py:55-62] [max/tests/tests/graph/test_graph.py:79-103] [max/tests/tests/graph/test_graph.py:150-164]().

#### Diagram: Python Graph Construction to MLIR-Binding Entities

```mermaid
graph LR
    subgraph "Natural Language Space"
        PythonGraph["Python graph definition"]
        TensorOperation["Tensor operation"]
        GraphIR["Graph IR representation"]
    end
    subgraph "Code Entity Space"
        Graph["Graph"]
        GraphInputs["graph.inputs"]
        Ops["ops"]
        MlirModule["mlir.Module"]
        MlirOp["_mlir_op"]
        RmoAdd["rmo.add"]
        MoOutput["mo.output"]
        CoreValue["max._core.Value"]
        CoreOperation["max._core.Operation"]
    end
    PythonGraph --> Graph
    Graph --> GraphInputs
    GraphInputs --> Ops
    Ops --> RmoAdd
    Ops --> MoOutput
    Graph --> MlirOp
    MlirOp --> CoreOperation
    MlirOp --> CoreValue
    GraphIR --> MlirModule
```

Sources: [max/python/max/graph/graph.py:32-49] [max/python/max/graph/graph.py:65-77] [max/tests/tests/graph/test_graph.py:24-36] [max/tests/tests/graph/test_graph.py:55-62] [max/tests/tests/graph/test_graph.py:135-164]()

## Integration and Execution

### Inference Session and Model Execution

The generated `_core.engine` binding interface describes `Model` as a loaded model that can execute, and says not to instantiate it directly: it is created through `InferenceSession.load` or `InferenceSession.init`. The same interface documents callable-model argument binding and input metadata [max/python/max/_core/engine.pyi:159-177]().

The Python engine API imports `Graph`, `Module`, `Buffer`, `Device`, and the core `InferenceSession` and `Model` bindings. Its `_Model_execute` wrapper checks input contiguity, passes `Buffer` inputs through, converts DLPack-compatible arrays with `Buffer.from_dlpack`, converts supported scalar inputs using model input metadata and devices, marks the resulting buffers as used, and dispatches to `_execute_device_tensors`. `_Model_call` binds positional and keyword arguments to the model signature and forwards the bound values to `execute` [max/python/max/engine/api.py:28-47] [max/python/max/engine/api.py:96-145] [max/python/max/engine/api.py:148-152]().

The engine binding interface describes `TensorSpec` metadata as including dtype, name, and shape; its shape may be unknown or dynamic. It also documents compiled artifacts through `CompiledModels` and `read`, including reading MEF artifacts from a path or bytes [max/python/max/_core/engine.pyi:40-62] [max/python/max/_core/engine.pyi:74-88] [max/python/max/_core/engine.pyi:131-157]().

#### Diagram: Graph-to-Execution Code Entity Map

```mermaid
graph LR
    subgraph "Natural Language Space"
        BuildGraph["Build computation graph"]
        LoadForExecution["Load graph for execution"]
        SupplyInputs["Supply tensor or scalar inputs"]
        ReceiveOutputs["Receive execution buffers"]
    end
    subgraph "Code Entity Space"
        Graph["max.graph.Graph"]
        Session["InferenceSession"]
        Model["Model"]
        Execute["_Model_execute"]
        DLPack["DLPackArray"]
        Buffer["Buffer"]
        DeviceTensors["_execute_device_tensors"]
    end
    BuildGraph --> Graph
    LoadForExecution --> Session
    Graph --> Session
    Session --> Model
    SupplyInputs --> Execute
    DLPack --> Execute
    Execute --> Buffer
    Buffer --> DeviceTensors
    DeviceTensors --> ReceiveOutputs
```

Sources: [max/python/max/graph/graph.py:32-49] [max/python/max/engine/api.py:28-47] [max/python/max/engine/api.py:96-152] [max/python/max/_core/engine.pyi:159-177]()

### Graph API Test Coverage

The unit graph tests cover graph creation, graph inputs and outputs, MLIR module creation, simple elementwise operations, device propagation in graph IR, operation names, and nested output trees [max/tests/tests/graph/test_graph.py:38-62] [max/tests/tests/graph/test_graph.py:64-123] [max/tests/tests/graph/test_graph.py:135-191]().

The integration-test BUILD file defines shared graph-test dependencies, data, environment variables, GPU constraints, and MEF precompilation settings. It separates CPU-only, NVIDIA-only, AMD-only, and specially configured tests from the bulk `graph` target; the target fans test files out into individual targets and specifies GPU memory resources [max/tests/integration/graph/BUILD.bazel:10-67] [max/tests/integration/graph/BUILD.bazel:69-117] [max/tests/integration/graph/BUILD.bazel:119-180]().

Integration tests for row-wise reductions document graph compilation with symbolic dimensions followed by execution over concrete shapes. They compare results against PyTorch references and exercise CPU and GPU cases; the test source notes that precompiled MEFs are initialized on GPU workers rather than compiled there [max/tests/integration/graph/test_rowwise_reductions.py:13-39]().

Sources: [max/tests/tests/graph/test_graph.py:38-191] [max/tests/integration/graph/BUILD.bazel:10-180] [max/tests/integration/graph/test_rowwise_reductions.py:13-39]()

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [max/docs/site/models.mdx](max/docs/site/models.mdx)
- [max/docs/site/sidebars.json](max/docs/site/sidebars.json)
- [max/python/docs/pipelines.architectures.rst](max/python/docs/pipelines.architectures.rst)
- [max/python/docs/pipelines.lib.arch_lookup.rst](max/python/docs/pipelines.lib.arch_lookup.rst)
- [max/python/docs/pipelines.lib.generate.rst](max/python/docs/pipelines.lib.generate.rst)
- [max/python/docs/pipelines.lib.rst](max/python/docs/pipelines.lib.rst)
- [max/python/docs/pipelines.rst](max/python/docs/pipelines.rst)
- [max/python/max/nn/common_layers/kv_cache.py](max/python/max/nn/common_layers/kv_cache.py)
- [max/python/max/pipelines/__init__.py](max/python/max/pipelines/__init__.py)
- [max/python/max/pipelines/architectures/BUILD.bazel](max/python/max/pipelines/architectures/BUILD.bazel)
- [max/python/max/pipelines/architectures/__init__.py](max/python/max/pipelines/architectures/__init__.py)
- [max/python/max/pipelines/architectures/all_arches.bzl](max/python/max/pipelines/architectures/all_arches.bzl)
- [max/python/max/pipelines/architectures/deepseekV4_modulev3/layers/cache.py](max/python/max/pipelines/architectures/deepseekV4_modulev3/layers/cache.py)
- [max/python/max/pipelines/architectures/diffusion_gemma/text_model.py](max/python/max/pipelines/architectures/diffusion_gemma/text_model.py)
- [max/python/max/pipelines/architectures/dspark_draft/arch.py](max/python/max/pipelines/architectures/dspark_draft/arch.py)
- [max/python/max/pipelines/architectures/dspark_draft/model.py](max/python/max/pipelines/architectures/dspark_draft/model.py)
- [max/python/max/pipelines/architectures/flint/layers/hybrid_kv_cache.py](max/python/max/pipelines/architectures/flint/layers/hybrid_kv_cache.py)
- [max/python/max/pipelines/architectures/gemma3/model_config.py](max/python/max/pipelines/architectures/gemma3/model_config.py)
- [max/python/max/pipelines/architectures/gemma3_modulev3/model_config.py](max/python/max/pipelines/architectures/gemma3_modulev3/model_config.py)
- [max/python/max/pipelines/architectures/gemma3multimodal/model_config.py](max/python/max/pipelines/architectures/gemma3multimodal/model_config.py)
- [max/python/max/pipelines/architectures/gemma3multimodal_modulev3/model_config.py](max/python/max/pipelines/architectures/gemma3multimodal_modulev3/model_config.py)
- [max/python/max/pipelines/architectures/gemma4/recipes/gemma4_12b_dspark.yaml](max/python/max/pipelines/architectures/gemma4/recipes/gemma4_12b_dspark.yaml)
- [max/python/max/pipelines/architectures/gemma4/recipes/gemma4_31b_dspark.yaml](max/python/max/pipelines/architectures/gemma4/recipes/gemma4_31b_dspark.yaml)
- [max/python/max/pipelines/architectures/gemma4/recipes/gemma4_31b_dspark_nvfp4.yaml](max/python/max/pipelines/architectures/gemma4/recipes/gemma4_31b_dspark_nvfp4.yaml)
- [max/python/max/pipelines/architectures/gpt_oss/model_config.py](max/python/max/pipelines/architectures/gpt_oss/model_config.py)
- [max/python/max/pipelines/architectures/gpt_oss_modulev3/model_config.py](max/python/max/pipelines/architectures/gpt_oss_modulev3/model_config.py)
- [max/python/max/pipelines/architectures/hf_config_shims.py](max/python/max/pipelines/architectures/hf_config_shims.py)
- [max/python/max/pipelines/architectures/idefics3_modulev3/model_config.py](max/python/max/pipelines/architectures/idefics3_modulev3/model_config.py)
- [max/python/max/pipelines/architectures/lfm3/layers/attention.py](max/python/max/pipelines/architectures/lfm3/layers/attention.py)
- [max/python/max/pipelines/architectures/lfm3/lfm3.py](max/python/max/pipelines/architectures/lfm3/lfm3.py)
- [max/python/max/pipelines/architectures/lfm3_audio/BUILD.bazel](max/python/max/pipelines/architectures/lfm3_audio/BUILD.bazel)
- [max/python/max/pipelines/architectures/lfm3_audio/lfm3_audio.py](max/python/max/pipelines/architectures/lfm3_audio/lfm3_audio.py)
- [max/python/max/pipelines/architectures/lfm3_audio/model.py](max/python/max/pipelines/architectures/lfm3_audio/model.py)
- [max/python/max/pipelines/architectures/lfm3_audio/model_config.py](max/python/max/pipelines/architectures/lfm3_audio/model_config.py)
- [max/python/max/pipelines/architectures/lfm3_audio/speech.py](max/python/max/pipelines/architectures/lfm3_audio/speech.py)
- [max/python/max/pipelines/architectures/lfm3_omni/model.py](max/python/max/pipelines/architectures/lfm3_omni/model.py)
- [max/python/max/pipelines/architectures/lfm3_vl/model.py](max/python/max/pipelines/architectures/lfm3_vl/model.py)
- [max/python/max/pipelines/architectures/lfm3_vl/tokenizer.py](max/python/max/pipelines/architectures/lfm3_vl/tokenizer.py)
- [max/python/max/pipelines/architectures/llama3/model_config.py](max/python/max/pipelines/architectures/llama3/model_config.py)
- [max/python/max/pipelines/architectures/llama3_modulev3/model_config.py](max/python/max/pipelines/architectures/llama3_modulev3/model_config.py)
- [max/python/max/pipelines/architectures/mistral/model_config.py](max/python/max/pipelines/architectures/mistral/model_config.py)
- [max/python/max/pipelines/architectures/nemotron_h_modulev3/layers/quantized.py](max/python/max/pipelines/architectures/nemotron_h_modulev3/layers/quantized.py)
- [max/python/max/pipelines/architectures/olmo2/model_config.py](max/python/max/pipelines/architectures/olmo2/model_config.py)
- [max/python/max/pipelines/architectures/olmo2_modulev3/model_config.py](max/python/max/pipelines/architectures/olmo2_modulev3/model_config.py)
- [max/python/max/pipelines/architectures/olmo3/model_config.py](max/python/max/pipelines/architectures/olmo3/model_config.py)
- [max/python/max/pipelines/architectures/pixtral_modulev3/pixtral.py](max/python/max/pipelines/architectures/pixtral_modulev3/pixtral.py)
- [max/python/max/pipelines/architectures/qwen3/model_config.py](max/python/max/pipelines/architectures/qwen3/model_config.py)
- [max/python/max/pipelines/architectures/speculators_common/__init__.py](max/python/max/pipelines/architectures/speculators_common/__init__.py)
- [max/python/max/pipelines/architectures/speculators_common/draft_config.py](max/python/max/pipelines/architectures/speculators_common/draft_config.py)
- [max/python/max/pipelines/architectures/speculators_common/weight_adapters.py](max/python/max/pipelines/architectures/speculators_common/weight_adapters.py)
- [max/python/max/pipelines/lib/__init__.py](max/python/max/pipelines/lib/__init__.py)
- [max/python/max/pipelines/lib/interfaces/__init__.py](max/python/max/pipelines/lib/interfaces/__init__.py)
- [max/python/max/pipelines/lib/interfaces/arch_config.py](max/python/max/pipelines/lib/interfaces/arch_config.py)
- [max/python/max/pipelines/lib/interfaces/pipeline_model.py](max/python/max/pipelines/lib/interfaces/pipeline_model.py)
- [max/tests/integration/architectures/dspark_draft/test_weight_audit.py](max/tests/integration/architectures/dspark_draft/test_weight_audit.py)
- [max/tests/integration/architectures/lfm3_audio/BUILD.bazel](max/tests/integration/architectures/lfm3_audio/BUILD.bazel)
- [max/tests/integration/architectures/lfm3_audio/test_media_order.py](max/tests/integration/architectures/lfm3_audio/test_media_order.py)
- [max/tests/tests/nn/module_v3/common_layers/test_kv_cache.py](max/tests/tests/nn/module_v3/common_layers/test_kv_cache.py)

</details>



This page provides a high-level overview of the model architecture subsystem within the MAX AI platform. MAX supports a broad catalog of models—ranging from Large Language Models (LLMs) and Mixture-of-Experts (MoE) to Vision-Language Models (VLMs), audio processors, and diffusion pipelines—using a unified framework built on Python graph construction and high-performance Mojo kernels.

As a parent architectural overview, this page focuses on the cross-cutting mechanics of architecture registration, model configuration (`ArchConfig`), and weight adaptation. For deep technical dives into specific families, refer to the child pages:
- [LLM and MoE Architectures](#3.8.1) — Covers text LLMs (Llama3, DeepSeek V3/V3.2/V4, Qwen3.5, GLM, Kimi K2.5, Nemotron-H, MiniMax M2) and Mixture-of-Experts routing, gating, and expert parallelism.
- [Multimodal and Diffusion Architectures](#3.8.2) — Covers Vision-Language Models (Gemma4 multimodal, InternVL, Qwen-VL, Pixtral, Idefics3), diffusion/video models (FLUX.2, Wan), autoencoders, and vision encoder caching.

Sources: [max/python/max/pipelines/architectures/__init__.py:14-20]()

---

## Architecture Registration and Lazy Lookup

To optimize startup performance and avoid loading massive architecture modules upfront, MAX employs a lazy registry pattern [max/python/max/pipelines/architectures/__init__.py:14-20](). The `max.pipelines.architectures` package exposes `register_all_models()`, which maps architecture name strings to lightweight `_LazyArch` descriptors stored inside the global `PIPELINE_REGISTRY` [max/python/max/pipelines/architectures/__init__.py:22-69]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserStringModelName" --> B["Llama3" 3.8]
        C["DeepseekV3" --> D["DeepseekV3ForCausalLM" 3.8]
        E["Flux2" --> F["Flux2Pipeline" 3.8]
    end

    subgraph "CodeEntitySpace"
        G["_LazyArch" max/python/max/pipelines/architectures/__init__.py:30-38]
        H["register_all_models" max/python/max/pipelines/architectures/__init__.py:52-53]
        I["PIPELINE_REGISTRY" max/python/max/pipelines/lib/registry.py:125]
    end

    B --> G
    D --> G
    F --> G
    G --> H
    H --> I
```
Sources: [max/python/max/pipelines/architectures/__init__.py:22-69](), [max/python/max/pipelines/lib/registry.py:125-125]()

---

## Model Configuration (`ArchConfig`)

Every supported model family implements an architecture-specific configuration class conforming to the `ArchConfig` protocol [max/python/max/pipelines/lib/interfaces/arch_config.py:33-43](). These classes validate HuggingFace `AutoConfig` parameters, normalize sequence bounds, compute attention multipliers, and define KV-cache parameters. Additionally, `hf_config_shims.py` provides eager configuration shims for model types not natively recognized by external `transformers` packages [max/python/max/pipelines/architectures/hf_config_shims.py:14-18]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserConfigurationInput" --> B["ModelParameters" 3.8]
    end

    subgraph "CodeEntitySpace"
        C["Step3p5PretrainedConfig" max/python/max/pipelines/architectures/hf_config_shims.py:84-85]
        D["Llama3Config" max/python/max/pipelines/architectures/llama3/model_config.py:107-108]
        E["KVCacheConfig" max/python/max/pipelines/lib/config/model_config.py:47]
    end

    B --> C
    C --> D
    D --> E
```
Sources: [max/python/max/pipelines/architectures/hf_config_shims.py:14-95](), [max/python/max/pipelines/architectures/llama3/model_config.py:107-135]()

---

## Weight Adapters and Quantization

MAX converts external checkpoint weights (such as HuggingFace safetensors or PyTorch weights) into internal execution layouts through modular quantization and weight adapters. Supported encodings include raw floating-point types (`bfloat16`, `float32`), FP8 formats (`float8_e4m3fn`), NVFP4, and GGUF-style block quantization schemes [max/docs/site/models.mdx:31-51](). Furthermore, `_cast_to_parameter_dtypes()` automatically casts float checkpoint weights to match parameter types during initialization inside daemonic serve workers [max/python/max/pipelines/lib/interfaces/pipeline_model.py:97-121]().

Sources: [max/docs/site/models.mdx:31-51](), [max/python/max/pipelines/lib/interfaces/pipeline_model.py:97-138]()

---

# Page: LLM and MoE Architectures

# LLM and MoE Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [max/kernels/benchmarks/gpu/linalg/bench_router_gate_prefill_sm100.mojo](max/kernels/benchmarks/gpu/linalg/bench_router_gate_prefill_sm100.mojo)
- [max/kernels/benchmarks/gpu/linalg/bench_router_gemv_sm100.mojo](max/kernels/benchmarks/gpu/linalg/bench_router_gemv_sm100.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_moe_create_indices_prefill.mojo](max/kernels/benchmarks/gpu/nn/bench_moe_create_indices_prefill.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_moe_glue_chain.mojo](max/kernels/benchmarks/gpu/nn/bench_moe_glue_chain.mojo)
- [max/kernels/src/nn/moe.mojo](max/kernels/src/nn/moe.mojo)
- [max/kernels/src/nn/moe_indices_packed.mojo](max/kernels/src/nn/moe_indices_packed.mojo)
- [max/kernels/src/nn/routed_rows_finalize.mojo](max/kernels/src/nn/routed_rows_finalize.mojo)
- [max/kernels/src/nn/sampling/dspark_draft.mojo](max/kernels/src/nn/sampling/dspark_draft.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_moe_router.mojo](max/kernels/test/gpu/fuzz/fuzz_moe_router.mojo)
- [max/kernels/test/gpu/linalg/test_router_gate_mixed_gemv_amd.mojo](max/kernels/test/gpu/linalg/test_router_gate_mixed_gemv_amd.mojo)
- [max/kernels/test/gpu/linalg/test_router_gate_mixed_gemv_sm100.mojo](max/kernels/test/gpu/linalg/test_router_gate_mixed_gemv_sm100.mojo)
- [max/kernels/test/gpu/nn/test_moe_gather_quantize.mojo](max/kernels/test/gpu/nn/test_moe_gather_quantize.mojo)
- [max/kernels/test/gpu/nn/test_moe_indices.mojo](max/kernels/test/gpu/nn/test_moe_indices.mojo)
- [max/kernels/test/gpu/nn/test_moe_routing_packed.mojo](max/kernels/test/gpu/nn/test_moe_routing_packed.mojo)
- [max/kernels/test/gpu/nn/test_moe_routing_pdl.mojo](max/kernels/test/gpu/nn/test_moe_routing_pdl.mojo)
- [max/kernels/test/gpu/nn/test_warp_bitonic_sort.mojo](max/kernels/test/gpu/nn/test_warp_bitonic_sort.mojo)
- [max/python/max/pipelines/architectures/deepseekV2/model.py](max/python/max/pipelines/architectures/deepseekV2/model.py)
- [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py](max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py)
- [max/python/max/pipelines/architectures/deepseekV3/model.py](max/python/max/pipelines/architectures/deepseekV3/model.py)
- [max/python/max/pipelines/architectures/deepseekV3/model_config.py](max/python/max/pipelines/architectures/deepseekV3/model_config.py)
- [max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py](max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py)
- [max/python/max/pipelines/architectures/deepseekV3_2/layers/indexer.py](max/python/max/pipelines/architectures/deepseekV3_2/layers/indexer.py)
- [max/python/max/pipelines/architectures/deepseekV3_2/layers/sparse_mla.py](max/python/max/pipelines/architectures/deepseekV3_2/layers/sparse_mla.py)
- [max/python/max/pipelines/architectures/deepseekV3_2/model.py](max/python/max/pipelines/architectures/deepseekV3_2/model.py)
- [max/python/max/pipelines/architectures/deepseekV3_2/model_config.py](max/python/max/pipelines/architectures/deepseekV3_2/model_config.py)
- [max/python/max/pipelines/architectures/deepseekV3_2_modulev3/layers/indexer.py](max/python/max/pipelines/architectures/deepseekV3_2_modulev3/layers/indexer.py)
- [max/python/max/pipelines/architectures/deepseekV3_2_nextn/deepseekV3_2_nextn.py](max/python/max/pipelines/architectures/deepseekV3_2_nextn/deepseekV3_2_nextn.py)
- [max/python/max/pipelines/architectures/deepseekV3_nextn/deepseekV3_nextn.py](max/python/max/pipelines/architectures/deepseekV3_nextn/deepseekV3_nextn.py)
- [max/python/max/pipelines/architectures/deepseekV3_nextn/model.py](max/python/max/pipelines/architectures/deepseekV3_nextn/model.py)
- [max/python/max/pipelines/architectures/deepseekV41/deepseekV41.py](max/python/max/pipelines/architectures/deepseekV41/deepseekV41.py)
- [max/python/max/pipelines/architectures/deepseekV41/dspark_drafter.py](max/python/max/pipelines/architectures/deepseekV41/dspark_drafter.py)
- [max/python/max/pipelines/architectures/deepseekV41/kv_leaves.py](max/python/max/pipelines/architectures/deepseekV41/kv_leaves.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/__init__.py](max/python/max/pipelines/architectures/deepseekV41/layers/__init__.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/attention.py](max/python/max/pipelines/architectures/deepseekV41/layers/attention.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/compressor.py](max/python/max/pipelines/architectures/deepseekV41/layers/compressor.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/csa2.py](max/python/max/pipelines/architectures/deepseekV41/layers/csa2.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/dspark.py](max/python/max/pipelines/architectures/deepseekV41/layers/dspark.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/dspark_moe.py](max/python/max/pipelines/architectures/deepseekV41/layers/dspark_moe.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/hyper_connection.py](max/python/max/pipelines/architectures/deepseekV41/layers/hyper_connection.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/indexer.py](max/python/max/pipelines/architectures/deepseekV41/layers/indexer.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/moe.py](max/python/max/pipelines/architectures/deepseekV41/layers/moe.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/mxfp8_matmul.py](max/python/max/pipelines/architectures/deepseekV41/layers/mxfp8_matmul.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/query.py](max/python/max/pipelines/architectures/deepseekV41/layers/query.py)
- [max/python/max/pipelines/architectures/deepseekV41/model.py](max/python/max/pipelines/architectures/deepseekV41/model.py)
- [max/python/max/pipelines/architectures/deepseekV41/model_config.py](max/python/max/pipelines/architectures/deepseekV41/model_config.py)
- [max/python/max/pipelines/architectures/deepseekV41/spec_adapters.py](max/python/max/pipelines/architectures/deepseekV41/spec_adapters.py)
- [max/python/max/pipelines/architectures/deepseekV41/weight_adapters.py](max/python/max/pipelines/architectures/deepseekV41/weight_adapters.py)
- [max/python/max/pipelines/architectures/dflash2_qwen3_5/arch.py](max/python/max/pipelines/architectures/dflash2_qwen3_5/arch.py)
- [max/python/max/pipelines/architectures/dflash2_qwen3_5/model.py](max/python/max/pipelines/architectures/dflash2_qwen3_5/model.py)
- [max/python/max/pipelines/architectures/glm5_1/model_config.py](max/python/max/pipelines/architectures/glm5_1/model_config.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/kimi_k3.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/kimi_k3.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/amd_w4a8_validation.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/amd_w4a8_validation.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/attn_residual.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/attn_residual.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/decoder_layer.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/decoder_layer.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/mla_attention.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/mla_attention.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/mlp.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/mlp.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/moe_latent.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/moe_latent.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/moe_router.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/moe_router.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/tensor_parallel.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/tensor_parallel.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/model.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/model.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/model_config.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/model_config.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/scripts/verify_full_depth.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/scripts/verify_full_depth.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/weight_adapters.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/weight_adapters.py)
- [max/python/max/pipelines/architectures/mtp_qwen3_5/arch.py](max/python/max/pipelines/architectures/mtp_qwen3_5/arch.py)
- [max/python/max/pipelines/architectures/mtp_qwen3_5/model.py](max/python/max/pipelines/architectures/mtp_qwen3_5/model.py)
- [max/python/max/pipelines/architectures/qwen2_5vl/nn/visual_transformer.py](max/python/max/pipelines/architectures/qwen2_5vl/nn/visual_transformer.py)
- [max/python/max/pipelines/architectures/qwen3_5/arch.py](max/python/max/pipelines/architectures/qwen3_5/arch.py)
- [max/python/max/pipelines/architectures/qwen3_5/batch_processor.py](max/python/max/pipelines/architectures/qwen3_5/batch_processor.py)
- [max/python/max/pipelines/architectures/qwen3_5/layers/attention.py](max/python/max/pipelines/architectures/qwen3_5/layers/attention.py)
- [max/python/max/pipelines/architectures/qwen3_5/layers/gated_deltanet.py](max/python/max/pipelines/architectures/qwen3_5/layers/gated_deltanet.py)
- [max/python/max/pipelines/architectures/qwen3_5/layers/visual_transformer.py](max/python/max/pipelines/architectures/qwen3_5/layers/visual_transformer.py)
- [max/python/max/pipelines/architectures/qwen3_5/model.py](max/python/max/pipelines/architectures/qwen3_5/model.py)
- [max/python/max/pipelines/architectures/qwen3_5/model_config.py](max/python/max/pipelines/architectures/qwen3_5/model_config.py)
- [max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py](max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py)
- [max/python/max/pipelines/architectures/qwen3_5/state_cache.py](max/python/max/pipelines/architectures/qwen3_5/state_cache.py)
- [max/python/max/pipelines/architectures/qwen3_5/vision_packing.py](max/python/max/pipelines/architectures/qwen3_5/vision_packing.py)
- [max/python/max/pipelines/architectures/qwen3_5/weight_adapters.py](max/python/max/pipelines/architectures/qwen3_5/weight_adapters.py)
- [max/python/max/pipelines/architectures/qwen3vl_moe/nn/data_processing.py](max/python/max/pipelines/architectures/qwen3vl_moe/nn/data_processing.py)
- [max/python/max/pipelines/architectures/qwen3vl_moe/nn/visual_transformer.py](max/python/max/pipelines/architectures/qwen3vl_moe/nn/visual_transformer.py)
- [max/tests/integration/architectures/deepseekV3_2/test_indexer.py](max/tests/integration/architectures/deepseekV3_2/test_indexer.py)
- [max/tests/integration/architectures/deepseekV3_2/test_mla_sparse_decode_graph_gpu.py](max/tests/integration/architectures/deepseekV3_2/test_mla_sparse_decode_graph_gpu.py)
- [max/tests/integration/architectures/deepseekV41/BUILD.bazel](max/tests/integration/architectures/deepseekV41/BUILD.bazel)
- [max/tests/integration/architectures/deepseekV41/bench_prefill_glue.py](max/tests/integration/architectures/deepseekV41/bench_prefill_glue.py)
- [max/tests/integration/architectures/deepseekV41/prefill_glue_cases.py](max/tests/integration/architectures/deepseekV41/prefill_glue_cases.py)
- [max/tests/integration/architectures/deepseekV41/test_arch_registration.py](max/tests/integration/architectures/deepseekV41/test_arch_registration.py)
- [max/tests/integration/architectures/deepseekV41/test_dspark_draft_block.py](max/tests/integration/architectures/deepseekV41/test_dspark_draft_block.py)
- [max/tests/integration/architectures/deepseekV41/test_dspark_engram_lookback_overlap.py](max/tests/integration/architectures/deepseekV41/test_dspark_engram_lookback_overlap.py)
- [max/tests/integration/architectures/deepseekV41/test_dspark_graph_construction.py](max/tests/integration/architectures/deepseekV41/test_dspark_graph_construction.py)
- [max/tests/integration/architectures/deepseekV41/test_dspark_replica_head_gpu.py](max/tests/integration/architectures/deepseekV41/test_dspark_replica_head_gpu.py)
- [max/tests/integration/architectures/deepseekV41/test_kv_leaves.py](max/tests/integration/architectures/deepseekV41/test_kv_leaves.py)
- [max/tests/integration/architectures/deepseekV41/test_mhc_mxfp8_gpu.py](max/tests/integration/architectures/deepseekV41/test_mhc_mxfp8_gpu.py)
- [max/tests/integration/architectures/deepseekV41/test_mxfp4_experts_gpu.py](max/tests/integration/architectures/deepseekV41/test_mxfp4_experts_gpu.py)
- [max/tests/integration/architectures/deepseekV41/test_mxfp8_matmul_op_gpu.py](max/tests/integration/architectures/deepseekV41/test_mxfp8_matmul_op_gpu.py)
- [max/tests/integration/architectures/deepseekV41/test_prefill_glue_gpu.py](max/tests/integration/architectures/deepseekV41/test_prefill_glue_gpu.py)
- [max/tests/integration/architectures/deepseekV41/test_query_fused_norm_quant_gpu.py](max/tests/integration/architectures/deepseekV41/test_query_fused_norm_quant_gpu.py)
- [max/tests/integration/architectures/deepseekV41/test_replay_dspark.py](max/tests/integration/architectures/deepseekV41/test_replay_dspark.py)
- [max/tests/integration/architectures/deepseekV41/test_routed_expert_format.py](max/tests/integration/architectures/deepseekV41/test_routed_expert_format.py)
- [max/tests/integration/architectures/deepseekV41/test_swa_floor.py](max/tests/integration/architectures/deepseekV41/test_swa_floor.py)
- [max/tests/integration/architectures/deepseekV41/test_weight_adapters.py](max/tests/integration/architectures/deepseekV41/test_weight_adapters.py)
- [max/tests/integration/architectures/glm5_1/test_indexer.py](max/tests/integration/architectures/glm5_1/test_indexer.py)
- [max/tests/integration/architectures/glm5_1/torch_reference/modeling_glm.py](max/tests/integration/architectures/glm5_1/torch_reference/modeling_glm.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/BUILD.bazel](max/tests/integration/architectures/kimi_k3_modulev3/BUILD.bazel)
- [max/tests/integration/architectures/kimi_k3_modulev3/_tp_model_test_utils.py](max/tests/integration/architectures/kimi_k3_modulev3/_tp_model_test_utils.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_attn_residual.py](max/tests/integration/architectures/kimi_k3_modulev3/test_attn_residual.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_decoder_layer_mla_ragged.py](max/tests/integration/architectures/kimi_k3_modulev3/test_decoder_layer_mla_ragged.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_ep_decoder_layer.py](max/tests/integration/architectures/kimi_k3_modulev3/test_ep_decoder_layer.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_kda_attention_parity.py](max/tests/integration/architectures/kimi_k3_modulev3/test_kda_attention_parity.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_kda_attention_parity_original_gate.py](max/tests/integration/architectures/kimi_k3_modulev3/test_kda_attention_parity_original_gate.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_mla_attention.py](max/tests/integration/architectures/kimi_k3_modulev3/test_mla_attention.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_mla_attention_ragged.py](max/tests/integration/architectures/kimi_k3_modulev3/test_mla_attention_ragged.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_mlp.py](max/tests/integration/architectures/kimi_k3_modulev3/test_mlp.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_model_config.py](max/tests/integration/architectures/kimi_k3_modulev3/test_model_config.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_model_kda_shared_pool.py](max/tests/integration/architectures/kimi_k3_modulev3/test_model_kda_shared_pool.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_model_mla_ragged.py](max/tests/integration/architectures/kimi_k3_modulev3/test_model_mla_ragged.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_moe_gather_quantize_wiring.py](max/tests/integration/architectures/kimi_k3_modulev3/test_moe_gather_quantize_wiring.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_moe_latent_megaffn_gpu.py](max/tests/integration/architectures/kimi_k3_modulev3/test_moe_latent_megaffn_gpu.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_moe_latent_mxfp4_gpu.py](max/tests/integration/architectures/kimi_k3_modulev3/test_moe_latent_mxfp4_gpu.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_moe_router.py](max/tests/integration/architectures/kimi_k3_modulev3/test_moe_router.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_tp_attention.py](max/tests/integration/architectures/kimi_k3_modulev3/test_tp_attention.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_tp_attn_residual.py](max/tests/integration/architectures/kimi_k3_modulev3/test_tp_attn_residual.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_tp_decoder_layer.py](max/tests/integration/architectures/kimi_k3_modulev3/test_tp_decoder_layer.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_tp_lazy_load.py](max/tests/integration/architectures/kimi_k3_modulev3/test_tp_lazy_load.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_tp_mlp_moe.py](max/tests/integration/architectures/kimi_k3_modulev3/test_tp_mlp_moe.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_tp_model.py](max/tests/integration/architectures/kimi_k3_modulev3/test_tp_model.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_weight_adapters.py](max/tests/integration/architectures/kimi_k3_modulev3/test_weight_adapters.py)
- [max/tests/integration/architectures/qwen3_5/BUILD.bazel](max/tests/integration/architectures/qwen3_5/BUILD.bazel)
- [max/tests/integration/architectures/qwen3_5/test_config_init.py](max/tests/integration/architectures/qwen3_5/test_config_init.py)
- [max/tests/integration/architectures/qwen3_5/test_gdn_prefill_routing.py](max/tests/integration/architectures/qwen3_5/test_gdn_prefill_routing.py)
- [max/tests/integration/architectures/qwen3_5/test_mixed_step_chunk.py](max/tests/integration/architectures/qwen3_5/test_mixed_step_chunk.py)
- [max/tests/integration/architectures/qwen3_5/test_mrope.py](max/tests/integration/architectures/qwen3_5/test_mrope.py)
- [max/tests/integration/architectures/qwen3_5/test_tokenizer.py](max/tests/integration/architectures/qwen3_5/test_tokenizer.py)
- [max/tests/integration/architectures/qwen3_5/test_vision_cache.py](max/tests/integration/architectures/qwen3_5/test_vision_cache.py)
- [max/tests/integration/architectures/qwen3_5/test_vision_clip_graph.py](max/tests/integration/architectures/qwen3_5/test_vision_clip_graph.py)
- [max/tests/integration/nn/test_moe_router_fused_scores_gpu.py](max/tests/integration/nn/test_moe_router_fused_scores_gpu.py)
- [max/tests/integration/nn/test_moe_routing_packed_gpu.py](max/tests/integration/nn/test_moe_routing_packed_gpu.py)
- [max/tests/integration/nn/test_routed_rows_norm_gpu.py](max/tests/integration/nn/test_routed_rows_norm_gpu.py)
- [max/tests/integration/nn/test_router_gate_mixed_gemv_gpu.py](max/tests/integration/nn/test_router_gate_mixed_gemv_gpu.py)

</details>



This page covers the technical implementation of Large Language Models (LLMs) and Mixture-of-Experts (MoE) architectures within the MAX AI platform. It details model pipelines, weight adapters, state management for hybrid architectures (e.g., linear attention and full attention), and specialized layers such as Multi-Latent Attention (MLA), Expert Parallelism (EP) communication, sparse latent attention, gated delta networks, and quantized grouped matrix multiplication.

---

## 1. Architecture Family Mapping (Natural Language Space to Code Entity Space)

The MAX engine implements modern transformer variants, hybrid state-space models, and sparse mixture-of-experts architectures through modular pipeline and graph construction classes. The mapping from conversational model families to underlying MAX code entities is structured as follows.

### Diagram: Architecture Family Mapping to Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DeepSeek[""DeepSeek V3 / V3.2 / V4.1""]
        Qwen[""Qwen 3.5 Hybrid / DeltaNet""]
        Kimi[""Kimi K3 / K2.5 Multimodal MoE""]
        Llama[""Llama 3 / Standard Transformers""]
    end

    subgraph "CodeEntitySpace"
        DS_Mod[""max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:DeepseekV3""]
        DS_V2[""max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py:DeepseekV3_2""]
        QW_Mod[""max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:Qwen3_5FullAttentionBlock""]
        DN_Mod[""max/python/max/pipelines/architectures/qwen3_5/layers/gated_deltanet.py:GatedDeltaNet""]
        KM_Mod[""max/python/max/pipelines/architectures/kimi_k3_modulev3/model.py:KimiK3ModelConfig""]
        LL_Mod[""max/python/max/pipelines/architectures/deepseekV3/model.py:DeepseekV3Model""]
    end

    DeepSeek --> DS_Mod
    DeepSeek --> DS_V2
    Qwen --> QW_Mod
    Qwen --> DN_Mod
    Kimi --> KM_Mod
    Llama --> LL_Mod
```
Sources: `max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:89-138` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:89-138](), `max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py:86-112` [max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py:86-112](), `max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:117-180` [max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:117-180](), `max/python/max/pipelines/architectures/kimi_k3_modulev3/model.py:123-166` [max/python/max/pipelines/architectures/kimi_k3_modulev3/model.py:123-166]()

---

## 2. DeepSeek V3, V3.2, V4.1, and Sparse Latent Attention

DeepSeek architectures utilize Multi-Latent Attention (MLA) and Sparse Latent Attention to compress key-value caches into lower-dimensional latent vectors, combined with massive Mixture-of-Experts (MoE) layers featuring shared and routed experts.

### Parallelism Modes and Configuration
`DeepseekV3` and `DeepseekV3_2` support core execution modes defined via `ParallelismMode` (`max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:89-107` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:89-107]()):
- `DP_EP`: Data-parallel attention combined with expert-parallel MoE. No inter-device communication is required on the residual attention path (`max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:96-98` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:96-98]()).
- `TP_EP`: Tensor-parallel attention coupled with expert-parallel MoE. A reduce-scatter operation occurs after attention to transition hidden states to sequence-parallel `[S/P, H]` format, followed by an allgather after MoE (`max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:99-105` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:99-105]()).
- `TP_TP`: Pure tensor parallelism across both attention and MoE (`max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:106-107` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:106-107]()).

Validation functions such as `_validate_parallelism_config` enforce that multi-GPU deployments configure expert parallelism (`ep_config`) appropriately when data-parallel attention is enabled (`max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:108-138` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:108-138](), `max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py:86-112` [max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py:86-112]()).

### DeepSeek V3.2 Sparse Latent Attention
DeepSeek V3.2 introduces `_select_rows` and index-sharing schedules (`indexer_types`), where `full` layers run an `Indexer` to select top-k physical cache rows, and `shared` layers reuse previous top-k selections (`max/python/max/pipelines/architectures/deepseekV3_2/layers/sparse_mla.py:114-180` [max/python/max/pipelines/architectures/deepseekV3_2/layers/sparse_mla.py:114-180]()).
- **Indexer Validation**: Ensures that indexer schedules start with `full` so that subsequent layers have a valid prior top-k selection to reference (`max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py:114-126` [max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py:114-126]()).
- **Sparse Prefill and Decode Routing**: Prefill routes through combined prefill/decode ops or sparse decode kernels depending on supported head counts (`max/python/max/pipelines/architectures/deepseekV3_2/layers/sparse_mla.py:50-101` [max/python/max/pipelines/architectures/deepseekV3_2/layers/sparse_mla.py:50-101]()).

### Diagram: Sparse Latent Attention Data Flow
```mermaid
graph TD
    subgraph "SparseMLAFlow"
        InputQuery[""Input Hidden States X""] --> IndexerModule[""Indexer Top-K Selection""]
        IndexerModule --> TopKIndices[""Top-K Indices Tensor""]
        TopKIndices --> MLAKernel[""sparse_mla_decode_graph / mla_prefill_decode_graph""]
        MLAKernel --> CacheFetch[""PagedCacheValues / MLA Cache Rows""]
        CacheFetch --> AttentionOut[""Attention Output Projection""]
    end
```
Sources: `max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:89-138` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:89-138](), `max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py:86-126` [max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py:86-126](), `max/python/max/pipelines/architectures/deepseekV3_2/layers/sparse_mla.py:114-180` [max/python/max/pipelines/architectures/deepseekV3_2/layers/sparse_mla.py:114-180]()

---

## 3. Qwen 3.5 Hybrid Architecture and State Cache

Qwen 3.5 implements a hybrid architecture combining recurrent linear attention blocks (`GatedDeltaNet`) with traditional multi-head full attention transformer blocks (`Qwen3_5FullAttentionBlock`) (`max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:13-85` [max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:13-85](), `max/python/max/pipelines/architectures/qwen3_5/model_config.py:100-131` [max/python/max/pipelines/architectures/qwen3_5/model_config.py:100-131]()).

### GatedDeltaNet and State Management
Linear attention layers bypass traditional KV caches by maintaining recurrent hidden states across generation steps via `GatedDeltaNet` and state accessors (`max/python/max/pipelines/architectures/qwen3_5/state_cache.py:73-85` [max/python/max/pipelines/architectures/qwen3_5/state_cache.py:73-85]()). The configuration (`Qwen3_5Config`) supports storage dtype overrides via `storage_dtype` to control recurrence precision (`max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:70-74` [max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:70-74]()).

### Diagram: Qwen 3.5 Hybrid Block Topology
```mermaid
graph TD
    subgraph "Qwen35HybridPipeline"
        InputTokens[""Input Tokens & Embeddings""] --> Selector{""Layer Selector""}
        Selector -->|Full Attention| FullAttnBlock[""Qwen3_5FullAttentionBlock (KV Cache)""]
        Selector -->|Linear Attention| DeltaNetBlock[""GatedDeltaNet (Recurrent State Pool)""]
        FullAttnBlock --> ShardedMLP[""Sharded MLP & RMSNorm & Allreduce""]
        DeltaNetBlock --> ShardedMLP
    end
```
Sources: `max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:117-180` [max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:117-180](), `max/python/max/pipelines/architectures/qwen3_5/model_config.py:100-168` [max/python/max/pipelines/architectures/qwen3_5/model_config.py:100-168]()

---

## 4. MoE Layers, Indexing Kernels (`moe.mojo`), and Quantization

Mixture-of-Experts (MoE) layers route tokens dynamically to a subset of available feed-forward expert networks. MAX implements MoE via `MoE` and specialized expert classes, supported by high-performance Mojo routing and indexing kernels (`max/kernels/src/nn/moe.mojo:13-45` [max/kernels/src/nn/moe.mojo:13-45]()).

### Routing Index Generation in Mojo
The kernel `moe_create_indices_kernel` builds routing indices in a single cooperative thread array (CTA) using block-wide scans (`max/kernels/src/nn/moe.mojo:110-189` [max/kernels/src/nn/moe.mojo:110-189]()). It groups tokens by their assigned expert so downstream grouped matrix multiplication kernels can process each expert's tokens contiguously (`max/kernels/src/nn/moe.mojo:180-194` [max/kernels/src/nn/moe.mojo:180-194]()).
- `expert_usage_stats`: Tracks the largest per-expert token count and total experts (`max/kernels/src/nn/moe.mojo:163-169` [max/kernels/src/nn/moe.mojo:163-169]()).
- `restore_token_order`: Inverts expert-parallel ordering back to original sequence token positions (`max/kernels/src/nn/moe.mojo:149-155` [max/kernels/src/nn/moe.mojo:149-155]()).

Sources: `max/kernels/src/nn/moe.mojo:13-194` [max/kernels/src/nn/moe.mojo:13-194]()

---

## 5. Expert Parallelism (EP) and Communication Engine

When expert counts exceed single-device capacity, Expert Parallelism (EP) shards experts across multiple cluster ranks using `EPBatchManager`, `EPConfig`, and `EPCommInitializer` (`max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:41-56` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:41-56](), `max/python/max/pipelines/architectures/deepseekV3_2/model.py:121-169` [max/python/max/pipelines/architectures/deepseekV3_2/model.py:121-169]()).

### Token Dispatch and Rank Synchronization
Communication helper classes manage token reordering, atomics counters, and dispatch buffers across ranks (`max/python/max/pipelines/architectures/deepseekV3/model.py:73-75` [max/python/max/pipelines/architectures/deepseekV3/model.py:73-75]()). Rank send token limits are dynamically computed via helper functions (`ep_max_rank_send_tokens_for_pipeline`) to size communication buffers appropriately during model initialization (`max/python/max/pipelines/architectures/deepseekV3_2/model.py:134-153` [max/python/max/pipelines/architectures/deepseekV3_2/model.py:134-153]()).

Sources: `max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:41-56` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:41-56](), `max/python/max/pipelines/architectures/deepseekV3_2/model.py:121-169` [max/python/max/pipelines/architectures/deepseekV3_2/model.py:121-169]()

---

## 6. Summary Table of Core LLM / MoE Entities

| Architecture | Model Class / File | Key Features & Optimizations |
| :--- | :--- | :--- |
| **DeepSeek V3/V3.2/V4.1** | `DeepseekV3`<br>`max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:86-107]() | Multi-Latent Attention (MLA), Sparse Latent Attention, shared/routed experts, FP8/NVFP4 grouped GEMMs. |
| **Qwen 3.5** | `Qwen3_5FullAttentionBlock`<br>`max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py` [max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:117-180]() | Hybrid architecture, GatedDeltaNet linear attention, recurrent state pools, M-RoPE. |
| **Kimi K3** | `KimiK3ModelConfig`<br>`max/python/max/pipelines/architectures/kimi_k3_modulev3/model.py` [max/python/max/pipelines/architectures/kimi_k3_modulev3/model.py:123-166]() | Full-depth ModuleV3 assembly, KDA/MLA attention mixture, EP communication and MoE latent gating. |

Sources: `max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:86-107` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:86-107](), `max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:117-180` [max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:117-180](), `max/python/max/pipelines/architectures/kimi_k3_modulev3/model.py:123-166` [max/python/max/pipelines/architectures/kimi_k3_modulev3/model.py:123-166]()

---

# Page: Multimodal and Diffusion Architectures

# Multimodal and Diffusion Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [bazel/pip/pycross/dependency.py](bazel/pip/pycross/dependency.py)
- [bazel/pip/pycross/generate.py](bazel/pip/pycross/generate.py)
- [bazel/pip/pycross/package.py](bazel/pip/pycross/package.py)
- [bazel/pip/pycross/template.py](bazel/pip/pycross/template.py)
- [bazel/pip/pycross/test_dependency.py](bazel/pip/pycross/test_dependency.py)
- [bazel/pip/pydeps/import_dependency_compare.py](bazel/pip/pydeps/import_dependency_compare.py)
- [bazel/pip/requirements/pycross_lock_file.bzl](bazel/pip/requirements/pycross_lock_file.bzl)
- [bazel/pip/requirements/pyproject.toml](bazel/pip/requirements/pyproject.toml)
- [bazel/pip/requirements/uv.lock](bazel/pip/requirements/uv.lock)
- [bazel/public-patches/torch-cuda-deps.patch](bazel/public-patches/torch-cuda-deps.patch)
- [max/CLAUDE.md](max/CLAUDE.md)
- [max/examples/diffusion/BUILD.bazel](max/examples/diffusion/BUILD.bazel)
- [max/examples/diffusion/flux2_comparison.py](max/examples/diffusion/flux2_comparison.py)
- [max/examples/diffusion/simple_offline_generation.py](max/examples/diffusion/simple_offline_generation.py)
- [max/examples/diffusion/wan_comparison.py](max/examples/diffusion/wan_comparison.py)
- [max/examples/diffusion/wan_mem_repro.py](max/examples/diffusion/wan_mem_repro.py)
- [max/python/max/benchmark/pyproject.toml](max/python/max/benchmark/pyproject.toml)
- [max/python/max/pipelines/architectures/gemma4/BUILD.bazel](max/python/max/pipelines/architectures/gemma4/BUILD.bazel)
- [max/python/max/pipelines/architectures/gemma4/__init__.py](max/python/max/pipelines/architectures/gemma4/__init__.py)
- [max/python/max/pipelines/architectures/gemma4/arch.py](max/python/max/pipelines/architectures/gemma4/arch.py)
- [max/python/max/pipelines/architectures/gemma4/batch_processor.py](max/python/max/pipelines/architectures/gemma4/batch_processor.py)
- [max/python/max/pipelines/architectures/gemma4/batch_vision_inputs.py](max/python/max/pipelines/architectures/gemma4/batch_vision_inputs.py)
- [max/python/max/pipelines/architectures/gemma4/context.py](max/python/max/pipelines/architectures/gemma4/context.py)
- [max/python/max/pipelines/architectures/gemma4/gemma4.py](max/python/max/pipelines/architectures/gemma4/gemma4.py)
- [max/python/max/pipelines/architectures/gemma4/layers/attention.py](max/python/max/pipelines/architectures/gemma4/layers/attention.py)
- [max/python/max/pipelines/architectures/gemma4/layers/decoder_layer.py](max/python/max/pipelines/architectures/gemma4/layers/decoder_layer.py)
- [max/python/max/pipelines/architectures/gemma4/layers/moe.py](max/python/max/pipelines/architectures/gemma4/layers/moe.py)
- [max/python/max/pipelines/architectures/gemma4/layers/multimodal_embedder.py](max/python/max/pipelines/architectures/gemma4/layers/multimodal_embedder.py)
- [max/python/max/pipelines/architectures/gemma4/model.py](max/python/max/pipelines/architectures/gemma4/model.py)
- [max/python/max/pipelines/architectures/gemma4/model_config.py](max/python/max/pipelines/architectures/gemma4/model_config.py)
- [max/python/max/pipelines/architectures/gemma4/video_processor.py](max/python/max/pipelines/architectures/gemma4/video_processor.py)
- [max/python/max/pipelines/architectures/gemma4/vision_model/attention.py](max/python/max/pipelines/architectures/gemma4/vision_model/attention.py)
- [max/python/max/pipelines/architectures/gemma4/vision_model/embedding.py](max/python/max/pipelines/architectures/gemma4/vision_model/embedding.py)
- [max/python/max/pipelines/architectures/gemma4/vision_model/encoding.py](max/python/max/pipelines/architectures/gemma4/vision_model/encoding.py)
- [max/python/max/pipelines/architectures/gemma4/vision_model/projection.py](max/python/max/pipelines/architectures/gemma4/vision_model/projection.py)
- [max/python/max/pipelines/architectures/gemma4/vision_model/vision_model.py](max/python/max/pipelines/architectures/gemma4/vision_model/vision_model.py)
- [max/python/max/pipelines/architectures/gemma4/weight_adapters.py](max/python/max/pipelines/architectures/gemma4/weight_adapters.py)
- [max/python/max/pipelines/architectures/kimik2_5/BUILD.bazel](max/python/max/pipelines/architectures/kimik2_5/BUILD.bazel)
- [max/python/max/pipelines/architectures/kimik2_5/__init__.py](max/python/max/pipelines/architectures/kimik2_5/__init__.py)
- [max/python/max/pipelines/architectures/kimik2_5/arch.py](max/python/max/pipelines/architectures/kimik2_5/arch.py)
- [max/python/max/pipelines/architectures/kimik2_5/batch_processor.py](max/python/max/pipelines/architectures/kimik2_5/batch_processor.py)
- [max/python/max/pipelines/architectures/kimik2_5/kimik2_5.py](max/python/max/pipelines/architectures/kimik2_5/kimik2_5.py)
- [max/python/max/pipelines/architectures/kimik2_5/layers/language_model.py](max/python/max/pipelines/architectures/kimik2_5/layers/language_model.py)
- [max/python/max/pipelines/architectures/kimik2_5/layers/vision/attention.py](max/python/max/pipelines/architectures/kimik2_5/layers/vision/attention.py)
- [max/python/max/pipelines/architectures/kimik2_5/layers/vision/data_processing.py](max/python/max/pipelines/architectures/kimik2_5/layers/vision/data_processing.py)
- [max/python/max/pipelines/architectures/kimik2_5/layers/vision/encoder.py](max/python/max/pipelines/architectures/kimik2_5/layers/vision/encoder.py)
- [max/python/max/pipelines/architectures/kimik2_5/layers/vision/mlp.py](max/python/max/pipelines/architectures/kimik2_5/layers/vision/mlp.py)
- [max/python/max/pipelines/architectures/kimik2_5/layers/vision/patch_embedding.py](max/python/max/pipelines/architectures/kimik2_5/layers/vision/patch_embedding.py)
- [max/python/max/pipelines/architectures/kimik2_5/layers/vision/patch_merger.py](max/python/max/pipelines/architectures/kimik2_5/layers/vision/patch_merger.py)
- [max/python/max/pipelines/architectures/kimik2_5/layers/vision/rotary_embedding.py](max/python/max/pipelines/architectures/kimik2_5/layers/vision/rotary_embedding.py)
- [max/python/max/pipelines/architectures/kimik2_5/layers/vision/transformer.py](max/python/max/pipelines/architectures/kimik2_5/layers/vision/transformer.py)
- [max/python/max/pipelines/architectures/kimik2_5/model.py](max/python/max/pipelines/architectures/kimik2_5/model.py)
- [max/python/max/pipelines/architectures/kimik2_5/model_config.py](max/python/max/pipelines/architectures/kimik2_5/model_config.py)
- [max/python/max/pipelines/architectures/kimik2_5/vision_processor.py](max/python/max/pipelines/architectures/kimik2_5/vision_processor.py)
- [max/python/max/pipelines/architectures/kimik2_5/weight_adapters.py](max/python/max/pipelines/architectures/kimik2_5/weight_adapters.py)
- [max/python/max/pipelines/architectures/llama3/batch_processor.py](max/python/max/pipelines/architectures/llama3/batch_processor.py)
- [max/python/max/pipelines/lib/_model_components.py](max/python/max/pipelines/lib/_model_components.py)
- [max/python/max/pipelines/lib/interfaces/batch_processor.py](max/python/max/pipelines/lib/interfaces/batch_processor.py)
- [max/python/max/pipelines/lib/pixel_tokenizer.py](max/python/max/pipelines/lib/pixel_tokenizer.py)
- [max/python/max/pipelines/lib/vision_encoder_cache.py](max/python/max/pipelines/lib/vision_encoder_cache.py)
- [max/tests/integration/architectures/gemma4/BUILD.bazel](max/tests/integration/architectures/gemma4/BUILD.bazel)
- [max/tests/integration/architectures/gemma4/_attention_helpers.py](max/tests/integration/architectures/gemma4/_attention_helpers.py)
- [max/tests/integration/architectures/gemma4/configs/gemma4_e4b/config.json](max/tests/integration/architectures/gemma4/configs/gemma4_e4b/config.json)
- [max/tests/integration/architectures/gemma4/conftest.py](max/tests/integration/architectures/gemma4/conftest.py)
- [max/tests/integration/architectures/gemma4/test_attention.py](max/tests/integration/architectures/gemma4/test_attention.py)
- [max/tests/integration/architectures/gemma4/test_batch_vision_inputs.py](max/tests/integration/architectures/gemma4/test_batch_vision_inputs.py)
- [max/tests/integration/architectures/gemma4/test_config_init.py](max/tests/integration/architectures/gemma4/test_config_init.py)
- [max/tests/integration/architectures/gemma4/test_per_layer_embeddings.py](max/tests/integration/architectures/gemma4/test_per_layer_embeddings.py)
- [max/tests/integration/architectures/gemma4/test_video_processor.py](max/tests/integration/architectures/gemma4/test_video_processor.py)
- [max/tests/integration/architectures/kimik2_5/test_graph_capture_vision_inputs.py](max/tests/integration/architectures/kimik2_5/test_graph_capture_vision_inputs.py)
- [max/tests/integration/architectures/kimik2_5/vision/BUILD.bazel](max/tests/integration/architectures/kimik2_5/vision/BUILD.bazel)
- [max/tests/integration/architectures/kimik2_5/vision/_transformer_graphs.py](max/tests/integration/architectures/kimik2_5/vision/_transformer_graphs.py)
- [max/tests/integration/architectures/kimik2_5/vision/conftest.py](max/tests/integration/architectures/kimik2_5/vision/conftest.py)
- [max/tests/integration/architectures/kimik2_5/vision/precompile_transformer.py](max/tests/integration/architectures/kimik2_5/vision/precompile_transformer.py)
- [max/tests/integration/architectures/kimik2_5/vision/test_encoder.py](max/tests/integration/architectures/kimik2_5/vision/test_encoder.py)
- [max/tests/integration/architectures/kimik2_5/vision/test_mlp.py](max/tests/integration/architectures/kimik2_5/vision/test_mlp.py)
- [max/tests/integration/architectures/kimik2_5/vision/test_patch_embedding.py](max/tests/integration/architectures/kimik2_5/vision/test_patch_embedding.py)
- [max/tests/integration/architectures/kimik2_5/vision/test_patch_merger.py](max/tests/integration/architectures/kimik2_5/vision/test_patch_merger.py)
- [max/tests/integration/architectures/kimik2_5/vision/test_tpool_patch_merger.py](max/tests/integration/architectures/kimik2_5/vision/test_tpool_patch_merger.py)
- [max/tests/integration/architectures/kimik2_5/vision/test_transformer.py](max/tests/integration/architectures/kimik2_5/vision/test_transformer.py)
- [max/tests/integration/architectures/kimik2_5/vision/test_vision_processor.py](max/tests/integration/architectures/kimik2_5/vision/test_vision_processor.py)
- [max/tests/integration/architectures/kimik2_5/vision/test_vision_transformer_eval.py](max/tests/integration/architectures/kimik2_5/vision/test_vision_transformer_eval.py)
- [max/tests/integration/unorganized/test_vision_encoder_cache.py](max/tests/integration/unorganized/test_vision_encoder_cache.py)

</details>



This wiki page details the implementation of multimodal and diffusion models within the MAX AI platform. It covers Vision-Language Models (VLMs) such as Gemma 4 multimodal, Kimi K2.5 vision, InternVL, Qwen-VL, and Idefics3, along with vision encoder caching infrastructure. It also covers diffusion and video generation models like FLUX.2 and Wan, their executors, block-level compilation components, autoencoders, schedulers, and pixel generation pipelines.

---

## 1. Vision-Language Models (VLMs) & Vision Encoder Caching

The MAX platform supports state-of-the-art Vision-Language Models, combining a vision encoder for spatial/temporal visual features and a language model for reasoning and text generation.

### Gemma 4 Multimodal Architecture

Gemma 4 Multimodal integrates text generation with high-throughput vision encoders and supports speculative decoding via unified multi-token prediction (MTP) graphs.

The primary VLM model implementation is `Gemma3_MultiModalModel` [max/python/max/pipelines/architectures/gemma4/model.py:170-176], which inherits from `AlwaysSignalBuffersMixin` and `PipelinedModel` [max/python/max/pipelines/architectures/gemma4/model.py:170-176]. Its inputs are structured via `Gemma3MultiModalModelInputs` [max/python/max/pipelines/architectures/gemma4/model.py:133-167], encapsulating `tokens`, `input_row_offsets`, `signal_buffers`, `return_n_logits`, and dynamic `vision_embeddings` / `vision_scatter_indices`.

Raw image/video inputs are prepared using `VisionRawInputs` [max/python/max/pipelines/architectures/gemma4/batch_vision_inputs.py:39-51] and packed via host staging buffers for high-speed host-to-device transfers.

```mermaid
graph TD
    UserReq["OpenResponsesRequest"] --> PixelTokenizer["PixelGenerationTokenizer"]
    PixelTokenizer --> Context["Gemma4Context"]
    Context --> RawInputs["VisionRawInputs"]
    RawInputs --> ModalModel["Gemma3_MultiModalModel"]
    ModalModel --> TextModel["Gemma4TextModel"]
    ModalModel --> VisionModel["Gemma4VisionModel"]
    TextModel --> KVCache["MultiKVCacheParams"]
    VisionModel --> KVCache
    KVCache --> Outputs["ModelOutputs"]

    subgraph "Natural Language to Code Entities"
        UserReq -->|"Mapped by Pipeline"| PixelTokenizer
        ModalModel -->|"Instantiates"| TextModel
        ModalModel -->|"Instantiates"| VisionModel
    end

    style UserReq fill:#fff,stroke:#333,stroke-width:2px
    style ModalModel fill:#fff,stroke:#333,stroke-width:2px
    style TextModel fill:#fff,stroke:#333,stroke-width:2px
    style VisionModel fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Natural Language Space to Code Entity Space mapping for Gemma 4 Multimodal execution.*

Sources:
- [max/python/max/pipelines/architectures/gemma4/model.py:133-167]()
- [max/python/max/pipelines/architectures/gemma4/model.py:170-176]()
- [max/python/max/pipelines/architectures/gemma4/batch_vision_inputs.py:39-51]()

### Kimi K2.5 Vision Architecture

Kimi K2.5 / Kimi-VL integrates multimodal capabilities (such as NVFP4 and MXFP4 weight configs) using `KimiK2_5Model` [max/python/max/pipelines/architectures/kimik2_5/model.py:170-176] registered via `kimik2_5_arch` and `kimivl_arch` [max/python/max/pipelines/architectures/kimik2_5/arch.py:26-93]. 

- **`KimiK2_5ModelInputs`**: Encapsulates `image_token_indices`, `precomputed_image_embeddings`, `pixel_values`, `grid_thws`, `cu_seqlens`, `max_seqlen`, and `vision_position_ids` [max/python/max/pipelines/architectures/kimik2_5/model.py:130-166].
- **Weight Adapters & Quantization**: Handles FP8 attention quant configs and NVFP4/MXFP4 weight layouts via `kimik2_5_weight_rules` [max/python/max/pipelines/architectures/kimik2_5/arch.py:43-43].

Sources:
- [max/python/max/pipelines/architectures/kimik2_5/model.py:130-166]()
- [max/python/max/pipelines/architectures/kimik2_5/arch.py:26-93]()

### Vision Encoder Caching

To prevent redundant computation, MAX employs a reference-counted LRU cache for vision encoder outputs (`VisionEncoderCache`) [max/python/max/pipelines/lib/vision_encoder_cache.py:14-18]. It stores per-image/video encoder embeddings so the vision encoder runs once per unique image hash.

- **`VisionCachePlan`**: Resolved block-mode vision encoder cache reservation containing `bytes_per_device`, `hidden_size`, and `dtype` [max/python/max/pipelines/lib/vision_encoder_cache.py:72-91].
- **`concat_device_buffers`**: Concatenates 2D `Buffer` objects along dimension 0 on device [max/python/max/pipelines/lib/vision_encoder_cache.py:94-135].
- **`_VisionBlockPool`**: Fixed-size block storage backing the cache, sharded across devices where block `b` resides on device `b % n_devices` [max/python/max/pipelines/lib/vision_encoder_cache.py:153-193].

Sources:
- [max/python/max/pipelines/lib/vision_encoder_cache.py:14-18]()
- [max/python/max/pipelines/lib/vision_encoder_cache.py:72-91]()
- [max/python/max/pipelines/lib/vision_encoder_cache.py:94-135]()
- [max/python/max/pipelines/lib/vision_encoder_cache.py:153-193]()

### InternVL, Qwen-VL, Pixtral, and Idefics3

Additional VLM architectures are supported through dedicated integration modules:
- **InternVL**: Implemented in `max/python/max/pipelines/architectures/internvl/model.py`.
- **Qwen-VL**: Includes support for chat and image editing pipelines (`QwenImageEditPipeline`).
- **Pixtral**: Implemented in `max/python/max/pipelines/architectures/pixtral/model.py`.
- **Idefics3**: Implemented in `max/python/max/pipelines/architectures/idefics3/model.py`.

Sources:
- [max/python/max/pipelines/architectures/internvl/model.py]()
- [max/python/max/pipelines/architectures/pixtral/model.py]()
- [max/python/max/pipelines/architectures/idefics3/model.py]()

---

## 2. Diffusion and Video Generation Models

MAX provides high-performance execution engines for state-of-the-art image and video diffusion models.

### FLUX.2

`Flux2Executor` implements the `PipelineExecutor` interface for FLUX.2 image generation [max/examples/diffusion/flux2_comparison.py:58-60]. 

- **`Flux2ExecutorInputs`**: Structured input dataclass encapsulating `tokens`, `text_ids`, `latents`, `latent_image_ids`, `timesteps`, `dts`, `guidance`, and optional `input_image`.
- **`Flux2TimestepGuidanceEmbeddings`**: Computes combined timestep and guidance embeddings via sinusoidal time projections and MLP blocks.
- **`Flux2Modulation`**: Generates shift, scale, and gate parameters from timestep embeddings.
- **`DenoiseStep`**: Fused module performing concat, transformer denoiser forward, and Euler scheduler integration in a single graph.

```mermaid
graph TD
    FluxReq["Prompt / Image Request"] --> FluxExec["PixelGenerationPipeline"]
    FluxExec --> TextEnc["Text Encoder Component"]
    FluxExec --> ImgEnc["Image Encoder Component"]
    TextEnc --> DenoiserComp["DenoiseStep (Flux2Transformer2DModel)"]
    ImgEnc --> DenoiserComp
    DenoiserComp --> EulerSched["Euler Scheduler Step"]
    EulerSched --> VaeDec["VaeDecoder"]
    VaeDec --> FinalImage["Decoded Pixel Image"]

    subgraph "Natural Language to Code Entities"
        FluxReq -->|"Creates"| FluxExec
        FluxExec -->|"Invokes"| DenoiserComp
    end

    style FluxReq fill:#fff,stroke:#333,stroke-width:2px
    style FluxExec fill:#fff,stroke:#333,stroke-width:2px
    style DenoiserComp fill:#fff,stroke:#333,stroke-width:2px
    style VaeDec fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Natural Language Space to Code Entity Space mapping for FLUX.2 generation.*

Sources:
- [max/examples/diffusion/flux2_comparison.py:58-60]()

### Wan (Video Diffusion)

`WanExecutor` implements video generation (Text-to-Video and Image-to-Video).
- **`WanExecutorInputs`**: Encapsulates `tokens`, `latents`, `timesteps`, `step_coefficients`, `rope_cos`, `rope_sin`, and video dimensions.
- **`WanTransformer`**: Utilizes block-level compilation where each transformer block is compiled independently to minimize peak VRAM for 14B models, with dual-expert MoE support.

Sources:
- [max/examples/diffusion/wan_comparison.py]()

---

## 3. Autoencoders, Schedulers, and Pixel Generation Pipelines

Diffusion models rely on VAE autoencoders and schedulers for latent-pixel roundtrips.

- **Autoencoders**: Variational autoencoders like `VAE_FLUX2` [max/python/max/pipelines/architectures/autoencoders/vae_flux2.py] translate between latents and pixel space.
- **Schedulers**: Managed via `SchedulerFactory` in `max.pipelines.diffusion.schedulers` [max/python/max/pipelines/diffusion/schedulers.py] to configure step deltas and noise schedules.
- **Pixel Generation Pipelines**: Orchestrated via `PixelGenerationPipeline` [max/python/max/pipelines/diffusion/pipeline.py], utilizing `PixelGenerationTokenizer` [max/python/max/pipelines/lib/pixel_tokenizer.py:162-180] (featuring `LockedTokenizer` for thread-safe encoding) and `PixelContext` [max/python/max/pipelines/context/pixel_context.py].

Sources:
- [max/python/max/pipelines/architectures/autoencoders/vae_flux2.py]()
- [max/python/max/pipelines/diffusion/schedulers.py]()
- [max/python/max/pipelines/diffusion/pipeline.py]()
- [max/python/max/pipelines/lib/pixel_tokenizer.py:162-180]()
- [max/python/max/pipelines/context/pixel_context.py]()

---

# Page: Distributed Computing and Communication

# Distributed Computing and Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mojo/stdlib/benchmarks/algorithm/bench_elementwise.mojo](Mojo/stdlib/benchmarks/algorithm/bench_elementwise.mojo)
- [Mojo/stdlib/std/_gpu/__init__.mojo](Mojo/stdlib/std/_gpu/__init__.mojo)
- [Mojo/stdlib/std/_gpu/primitives/__init__.mojo](Mojo/stdlib/std/_gpu/primitives/__init__.mojo)
- [Mojo/stdlib/std/builtin/_coroutine.mojo](Mojo/stdlib/std/builtin/_coroutine.mojo)
- [Mojo/stdlib/std/runtime/_asyncrt.mojo](Mojo/stdlib/std/runtime/_asyncrt.mojo)
- [max/kernels/benchmarks/gpu/comm/bench_ep_combine.mojo](max/kernels/benchmarks/gpu/comm/bench_ep_combine.mojo)
- [max/kernels/benchmarks/gpu/comm/bench_ep_dispatch.mojo](max/kernels/benchmarks/gpu/comm/bench_ep_dispatch.mojo)
- [max/kernels/src/comm/allgather.mojo](max/kernels/src/comm/allgather.mojo)
- [max/kernels/src/comm/allgather_rmsnorm.mojo](max/kernels/src/comm/allgather_rmsnorm.mojo)
- [max/kernels/src/comm/allreduce.mojo](max/kernels/src/comm/allreduce.mojo)
- [max/kernels/src/comm/allreduce_lamport_rmsnorm.mojo](max/kernels/src/comm/allreduce_lamport_rmsnorm.mojo)
- [max/kernels/src/comm/allreduce_residual_rmsnorm.mojo](max/kernels/src/comm/allreduce_residual_rmsnorm.mojo)
- [max/kernels/src/comm/broadcast.mojo](max/kernels/src/comm/broadcast.mojo)
- [max/kernels/src/comm/device_collective.mojo](max/kernels/src/comm/device_collective.mojo)
- [max/kernels/src/comm/lamport.mojo](max/kernels/src/comm/lamport.mojo)
- [max/kernels/src/comm/reducescatter.mojo](max/kernels/src/comm/reducescatter.mojo)
- [max/kernels/src/comm/reducescatter_rmsnorm.mojo](max/kernels/src/comm/reducescatter_rmsnorm.mojo)
- [max/kernels/src/comm/rms_norm_fp8.mojo](max/kernels/src/comm/rms_norm_fp8.mojo)
- [max/kernels/src/comm/scatter.mojo](max/kernels/src/comm/scatter.mojo)
- [max/kernels/src/comm/sync.mojo](max/kernels/src/comm/sync.mojo)
- [max/kernels/src/graph_compiler/builtin_kernels/distributed.mojo](max/kernels/src/graph_compiler/builtin_kernels/distributed.mojo)
- [max/kernels/src/graph_compiler/builtin_kernels/ep.mojo](max/kernels/src/graph_compiler/builtin_kernels/ep.mojo)
- [max/kernels/src/internal_utils/_cache_busting.mojo](max/kernels/src/internal_utils/_cache_busting.mojo)
- [max/kernels/src/shmem/ep.mojo](max/kernels/src/shmem/ep.mojo)
- [max/kernels/src/shmem/ep_comm.mojo](max/kernels/src/shmem/ep_comm.mojo)
- [max/kernels/test/gpu/comm/BUILD.bazel](max/kernels/test/gpu/comm/BUILD.bazel)
- [max/kernels/test/gpu/comm/test_allgather.mojo](max/kernels/test/gpu/comm/test_allgather.mojo)
- [max/kernels/test/gpu/comm/test_allgather_rmsnorm.mojo](max/kernels/test/gpu/comm/test_allgather_rmsnorm.mojo)
- [max/kernels/test/gpu/comm/test_allgather_rmsnorm_mxfp8.mojo](max/kernels/test/gpu/comm/test_allgather_rmsnorm_mxfp8.mojo)
- [max/kernels/test/gpu/comm/test_allreduce.mojo](max/kernels/test/gpu/comm/test_allreduce.mojo)
- [max/kernels/test/gpu/comm/test_allreduce_determinism.mojo](max/kernels/test/gpu/comm/test_allreduce_determinism.mojo)
- [max/kernels/test/gpu/comm/test_allreduce_residual_rmsnorm.mojo](max/kernels/test/gpu/comm/test_allreduce_residual_rmsnorm.mojo)
- [max/kernels/test/gpu/comm/test_blocking_driver_calls.mojo](max/kernels/test/gpu/comm/test_blocking_driver_calls.mojo)
- [max/kernels/test/gpu/comm/test_broadcast.mojo](max/kernels/test/gpu/comm/test_broadcast.mojo)
- [max/kernels/test/gpu/comm/test_broadcast_subgroup.mojo](max/kernels/test/gpu/comm/test_broadcast_subgroup.mojo)
- [max/kernels/test/gpu/comm/test_ep_dispatch_prefill_send.mojo](max/kernels/test/gpu/comm/test_ep_dispatch_prefill_send.mojo)
- [max/kernels/test/gpu/comm/test_ep_p2p_small_gate.mojo](max/kernels/test/gpu/comm/test_ep_p2p_small_gate.mojo)
- [max/kernels/test/gpu/comm/test_ep_p2p_small_path.mojo](max/kernels/test/gpu/comm/test_ep_p2p_small_path.mojo)
- [max/kernels/test/gpu/comm/test_fused_lamport_rmsnorm.mojo](max/kernels/test/gpu/comm/test_fused_lamport_rmsnorm.mojo)
- [max/kernels/test/gpu/comm/test_kernel_load_gate.mojo](max/kernels/test/gpu/comm/test_kernel_load_gate.mojo)
- [max/kernels/test/gpu/comm/test_kernel_load_gate_nested.mojo](max/kernels/test/gpu/comm/test_kernel_load_gate_nested.mojo)
- [max/kernels/test/gpu/comm/test_lamport_allreduce.mojo](max/kernels/test/gpu/comm/test_lamport_allreduce.mojo)
- [max/kernels/test/gpu/comm/test_p2p_ep_combine.mojo](max/kernels/test/gpu/comm/test_p2p_ep_combine.mojo)
- [max/kernels/test/gpu/comm/test_p2p_ep_dispatch.mojo](max/kernels/test/gpu/comm/test_p2p_ep_dispatch.mojo)
- [max/kernels/test/gpu/comm/test_p2p_ep_skip_a2a.mojo](max/kernels/test/gpu/comm/test_p2p_ep_skip_a2a.mojo)
- [max/kernels/test/gpu/comm/test_reducescatter.mojo](max/kernels/test/gpu/comm/test_reducescatter.mojo)
- [max/kernels/test/gpu/comm/test_reducescatter_rmsnorm.mojo](max/kernels/test/gpu/comm/test_reducescatter_rmsnorm.mojo)
- [max/kernels/test/gpu/comm/test_scatter.mojo](max/kernels/test/gpu/comm/test_scatter.mojo)
- [max/kernels/test/gpu/compile/BUILD.bazel](max/kernels/test/gpu/compile/BUILD.bazel)
- [max/kernels/test/gpu/compile/test_amd_gfx1250_sync.mojo](max/kernels/test/gpu/compile/test_amd_gfx1250_sync.mojo)
- [max/kernels/test/gpu/compile/test_amd_gfx1250_tdm.mojo](max/kernels/test/gpu/compile/test_amd_gfx1250_tdm.mojo)
- [max/kernels/test/gpu/compile/test_amd_gfx1250_tdm_pack.mojo](max/kernels/test/gpu/compile/test_amd_gfx1250_tdm_pack.mojo)
- [max/kernels/test/gpu/compile/test_amd_gfx1250_wmma.mojo](max/kernels/test/gpu/compile/test_amd_gfx1250_wmma.mojo)
- [max/kernels/test/gpu/compile/test_fp8_cast_nvptx.mojo](max/kernels/test/gpu/compile/test_fp8_cast_nvptx.mojo)
- [max/kernels/test/gpu/shmem/test_ep_combine.mojo](max/kernels/test/gpu/shmem/test_ep_combine.mojo)
- [max/kernels/test/gpu/shmem/test_ep_dispatch.mojo](max/kernels/test/gpu/shmem/test_ep_dispatch.mojo)
- [max/kernels/test/gpu/shmem/test_ep_dispatch_fp8.mojo](max/kernels/test/gpu/shmem/test_ep_dispatch_fp8.mojo)
- [max/mojo/max/gpu/__init__.mojo](max/mojo/max/gpu/__init__.mojo)
- [max/mojo/max/gpu/_utils.mojo](max/mojo/max/gpu/_utils.mojo)
- [max/mojo/max/gpu/compute/__init__.mojo](max/mojo/max/gpu/compute/__init__.mojo)
- [max/mojo/max/gpu/compute/arch/mma_amd.mojo](max/mojo/max/gpu/compute/arch/mma_amd.mojo)
- [max/mojo/max/gpu/compute/arch/mma_amd_rdna.mojo](max/mojo/max/gpu/compute/arch/mma_amd_rdna.mojo)
- [max/mojo/max/gpu/compute/arch/mma_apple.mojo](max/mojo/max/gpu/compute/arch/mma_apple.mojo)
- [max/mojo/max/gpu/compute/arch/mma_nvidia.mojo](max/mojo/max/gpu/compute/arch/mma_nvidia.mojo)
- [max/mojo/max/gpu/compute/mma.mojo](max/mojo/max/gpu/compute/mma.mojo)
- [max/mojo/max/gpu/globals.mojo](max/mojo/max/gpu/globals.mojo)
- [max/mojo/max/gpu/host/nvidia/tma.mojo](max/mojo/max/gpu/host/nvidia/tma.mojo)
- [max/mojo/max/gpu/intrinsics.mojo](max/mojo/max/gpu/intrinsics.mojo)
- [max/mojo/max/gpu/memory/memory.mojo](max/mojo/max/gpu/memory/memory.mojo)
- [max/mojo/max/gpu/primitives/__init__.mojo](max/mojo/max/gpu/primitives/__init__.mojo)
- [max/mojo/max/gpu/primitives/id.mojo](max/mojo/max/gpu/primitives/id.mojo)
- [max/mojo/max/gpu/primitives/warp.mojo](max/mojo/max/gpu/primitives/warp.mojo)
- [max/mojo/max/gpu/sync/__init__.mojo](max/mojo/max/gpu/sync/__init__.mojo)
- [max/mojo/max/gpu/sync/sync.mojo](max/mojo/max/gpu/sync/sync.mojo)
- [max/mojo/max/gpu/tdm.mojo](max/mojo/max/gpu/tdm.mojo)
- [max/mojo/max/runtime/tracing.mojo](max/mojo/max/runtime/tracing.mojo)
- [max/mojo/test/gpu/codegen/BUILD.bazel](max/mojo/test/gpu/codegen/BUILD.bazel)
- [max/mojo/test/gpu/codegen/test_vote_match_codegen.mojo](max/mojo/test/gpu/codegen/test_vote_match_codegen.mojo)
- [max/python/max/functional/collective_ops.py](max/python/max/functional/collective_ops.py)
- [max/python/max/graph/ops/__init__.py](max/python/max/graph/ops/__init__.py)
- [max/python/max/graph/ops/allgather_rms_norm.py](max/python/max/graph/ops/allgather_rms_norm.py)
- [max/python/max/graph/ops/reduce_scatter_rms_norm.py](max/python/max/graph/ops/reduce_scatter_rms_norm.py)
- [max/python/max/nn/ep_config.py](max/python/max/nn/ep_config.py)
- [max/python/max/nn/legacy/comm/ep/ep_config.py](max/python/max/nn/legacy/comm/ep/ep_config.py)
- [max/python/max/pipelines/architectures/glm5_next/model_config.py](max/python/max/pipelines/architectures/glm5_next/model_config.py)
- [max/tests/integration/graph/multi_gpu/test_allgather_column_norms.py](max/tests/integration/graph/multi_gpu/test_allgather_column_norms.py)
- [max/tests/integration/graph/multi_gpu/test_allgather_rms_norm.py](max/tests/integration/graph/multi_gpu/test_allgather_rms_norm.py)
- [max/tests/integration/graph/multi_gpu/test_reduce_scatter_rms_norm.py](max/tests/integration/graph/multi_gpu/test_reduce_scatter_rms_norm.py)
- [max/tests/integration/nn/ep/test_ep_init.py](max/tests/integration/nn/ep/test_ep_init.py)
- [max/tests/tests/engine/test_grouped_collectives_compile.py](max/tests/tests/engine/test_grouped_collectives_compile.py)
- [max/tests/tests/engine/test_grouped_quant_collectives_compile.py](max/tests/tests/engine/test_grouped_quant_collectives_compile.py)
- [max/tests/tests/graph/ops/test_reduce_scatter_rms_norm.py](max/tests/tests/graph/ops/test_reduce_scatter_rms_norm.py)
- [max/tests/tests/nn/test_ep_config.py](max/tests/tests/nn/test_ep_config.py)

</details>



This section details the communication primitives and distributed computing infrastructure in the MAX AI platform. The system provides high-performance implementations for multi-GPU and multi-node synchronization, collective operations, fused communication with normalization layers, and Expert Parallelism (EP) communication patterns over NVSHMEM supporting tensor and data parallelism.

---

## 1. Communication Collectives

The codebase implements a suite of communication primitives optimized for both Peer-to-Peer (P2P) hardware (NVLink/xGMI) and non-P2P fallbacks.

### 1.1 AllReduce
The AllReduce implementation defined in `[max/kernels/src/comm/allreduce.mojo:13-101]()` uses the `AllReduceAlgorithm` selector structure (`ONE_STAGE`, `TWO_STAGE`) `[max/kernels/src/comm/allreduce.mojo:173-186]()` to determine execution paths:
*   **1-Stage P2P (Latency-bound):** Each GPU reads its portion from every peer buffer directly via P2P, accumulates in high-precision, and writes the result using an elementwise epilogue `[max/kernels/src/comm/allreduce.mojo:71-86]()`.
*   **2-Stage P2P (Bandwidth-bound):** Consists of a **Reduce-Scatter** stage where each GPU reduces its assigned partition into its `Signal` payload, followed by an **All-Gather** stage where peers gather those payloads `[max/kernels/src/comm/allreduce.mojo:88-98]()`.
*   **Lamport Algorithm:** A barrier-free negative-zero sentinel path (`Lamport`, `LamportGeneration`) is available for small messages to reduce synchronization overhead `[max/kernels/src/comm/allreduce.mojo:144-150]`, `[max/kernels/src/comm/lamport.mojo:1-156]()`.
*   **Tuning Infrastructure:** Uses `allreduce_tuning_table` containing `CommTuningConfig` entries to dispatch optimal `num_blocks` based on architecture (`sm_90a`, `sm_100a`, `CDNA4`) `[max/kernels/src/comm/allreduce.mojo:152-167]()`.

Sources:
* [max/kernels/src/comm/allreduce.mojo:13-186]()
* [max/kernels/src/comm/lamport.mojo:1-156]()

### 1.2 AllGather and ReduceScatter
*   **AllGather:** Gathers data from multiple GPUs into a single output buffer. The P2P kernel uses a round-robin access pattern via `circular_add` to balance NVLink traffic `[max/kernels/src/comm/allgather.mojo:172-195]()`. It includes a fallback `_allgather_naive` for non-P2P systems `[max/kernels/src/comm/allgather.mojo:169-190]()`. Tuning parameters are loaded from `allgather_tuning_table` and `allgather_relay_tuning_table` `[max/kernels/src/comm/allgather.mojo:91-165]()`.
*   **ReduceScatter:** Partitions a tensor across GPUs, reducing values along a specified axis. It utilizes `ReduceScatterConfig` and supports hardware-accelerated reductions like `multimem_ld_reduce` via `_load_reduce` `[max/kernels/src/comm/reducescatter.mojo:78-128]()`.

Sources:
* [max/kernels/src/comm/allgather.mojo:91-195]()
* [max/kernels/src/comm/reducescatter.mojo:78-166]()

### 1.3 Broadcast and Scatter
*   **Multimem Broadcast:** Utilizes NVIDIA `multimem_st` for multicast writes in `broadcast_multimem_kernel`. The root GPU writes once to a multicast address, and data appears on all participating GPUs simultaneously `[max/kernels/src/comm/broadcast.mojo:53-168]()`.
*   **Pull-based Scatter:** Implements a pull-based approach where each GPU reads its specific chunk from the root GPU via P2P in `scatter_pull_kernel` `[max/kernels/src/comm/scatter.mojo:1-112]()`. This distributes data-parallel (DP) replicas across tensor-parallel (TP) devices.

Sources:
* [max/kernels/src/comm/broadcast.mojo:53-168]()
* [max/kernels/src/comm/scatter.mojo:1-112]()

### 1.4 Fused Communication and RMSNorm Kernels
To minimize memory round-trips in transformer architectures, MAX implements specialized fused kernels combining communication primitives with normalization layers:
*   **`lamport_allreduce_rmsnorm`**: Combines Lamport-based AllReduce with root RMSNorm `[max/kernels/src/comm/allreduce_lamport_rmsnorm.mojo:1-40]()`.
*   **`allreduce_residual_rmsnorm`**: Fuses AllReduce accumulation with residual addition and RMSNorm `[max/kernels/src/comm/allreduce_residual_rmsnorm.mojo:1-40]()`.
*   **`_dispatch_ag_norm` & `_dispatch_rs_norm`**: Fuses AllGather and ReduceScatter with RMSNorm computations across multiple data types and quantization formats `[max/kernels/src/comm/allgather_rmsnorm.mojo:1-50]`, `[max/kernels/src/comm/reducescatter_rmsnorm.mojo:1-60]()`.

Sources:
* [max/kernels/src/comm/allreduce_lamport_rmsnorm.mojo:1-40]()
* [max/kernels/src/comm/allreduce_residual_rmsnorm.mojo:1-40]()
* [max/kernels/src/comm/allgather_rmsnorm.mojo:1-50]()
* [max/kernels/src/comm/reducescatter_rmsnorm.mojo:1-60]()

### 1.5 Vendor Integration (CCL)
While the repository provides native Mojo implementations, it also includes a unified CCL loader (`vendor_ccl`). This selects between **NCCL** (NVIDIA) and **RCCL** (AMD) at runtime via `_init_ccl_dylib` `[max/kernels/src/comm/vendor/ccl.mojo:115-120]()` to provide a standard interface for `_ccl_allreduce` and other collectives `[max/kernels/src/comm/vendor/ccl.mojo:193-202]()`.

Sources:
* [max/kernels/src/comm/vendor/ccl.mojo:115-202]()

---

## 2. Expert Parallelism (EP) Communication over NVSHMEM

Expert Parallelism requires complex data shuffling (dispatch and combine) to route tokens to specialized experts distributed across nodes.

### 2.1 Symmetric Memory and `ep.init`
EP implementation relies on symmetric memory allocated via the SHMEM runtime (`shmem_malloc`, `shmem_my_pe`) `[max/kernels/src/graph_compiler/builtin_kernels/ep.mojo:52-57]()`. The initialization op `Struct_ep_init` initializes the vendor library and allocates symmetric memory buffers for send, receive, and receive counts `[max/kernels/src/graph_compiler/builtin_kernels/ep.mojo:84-138]()`.
*   **Sync Counters:** `EPLocalSyncCounters` and `get_ep_local_sync_counters_size` manage atomic state across expert dispatch and combine phases `[max/kernels/src/shmem/ep_comm.mojo:149-154]()`.

Sources:
* [max/kernels/src/graph_compiler/builtin_kernels/ep.mojo:52-183]()
* [max/kernels/src/shmem/ep_comm.mojo:149-154]()

### 2.2 Dispatch and Combine Flow
The EP communication is split into asynchronous and waiting phases:
1.  **Dispatch (Scatter):** `ep_dispatch_async_kernel_api` and `ep_dispatch_wait_kernel_api` route tokens from the model's hidden state to expert buffers `[max/kernels/src/shmem/ep.mojo:181-190]()`.
2.  **Combine (Gather):** `ep_combine_async_kernel_api` and `ep_combine_wait_kernel_api` gather expert computation results back to originating ranks `[max/kernels/src/shmem/ep.mojo:28-42]()`.
3.  **Synchronization:** Uses atomic counters and signal flags (`EP_DATA_READY_FLAG`) to track per-rank expert completion `[max/kernels/src/shmem/ep_comm.mojo:117-118]()`.

Sources:
* [max/kernels/src/shmem/ep.mojo:28-190]()
* [max/kernels/src/shmem/ep_comm.mojo:117-118]()

### 2.3 EP Token Formats and Quantization
EP communication supports bandwidth-limited quantization formats:
*   **`BlockwiseFP8TokenFormat`**: Block-scaled FP8 token layout `[max/kernels/src/graph_compiler/builtin_kernels/ep.mojo:156-163]()`.
*   **`MXTokenFormat`**: Microscaling formats (`MXFP4`, `MXFP6`, `MXFP8`) `[max/kernels/src/graph_compiler/builtin_kernels/ep.mojo:179-183]()`.
*   **`NVBlockScaledTokenFormat`**: NVIDIA block-scaled formats (NVFP4) with optional dynamic global scales `[max/kernels/src/graph_compiler/builtin_kernels/ep.mojo:167-175]()`.

Sources:
* [max/kernels/src/graph_compiler/builtin_kernels/ep.mojo:156-183]()

### Expert Parallelism Dispatch/Combine Flow

Title: "Expert Parallelism Dispatch and Combine Execution Flow"
```mermaid
graph TD
    subgraph Python_API_Layer
        EPManager["EPManager max/python/max/nn/comm/ep/ep_manager.py"]
        EPKernels["ep_kernels.py max/python/max/nn/comm/ep/ep_kernels.py"]
    end

    subgraph Graph_Compiler_Registry
        EPInitOp["Struct_ep_init max/kernels/src/graph_compiler/builtin_kernels/ep.mojo"]
    end

    subgraph Mojo_Kernel_Layer
        DispatchAsync["ep_dispatch_async_kernel_api max/kernels/src/shmem/ep.mojo"]
        DispatchWait["ep_dispatch_wait_kernel_api max/kernels/src/shmem/ep.mojo"]
        CombineAsync["ep_combine_async_kernel_api max/kernels/src/shmem/ep.mojo"]
        CombineWait["ep_combine_wait_kernel_api max/kernels/src/shmem/ep.mojo"]
        TokenFormat["MXTokenFormat max/kernels/src/shmem/ep_comm.mojo"]
    end

    subgraph SHMEM_Primitives
        PutNBI["shmem_put_nbi max/kernels/src/shmem/ep_comm.mojo"]
        SignalOp["shmem_signal_op max/kernels/src/shmem/ep_comm.mojo"]
    end

    EPManager --> EPKernels
    EPKernels --> EPInitOp
    EPInitOp --> DispatchAsync
    EPInitOp --> CombineAsync
    
    DispatchAsync --> TokenFormat
    DispatchAsync --> PutNBI
    DispatchWait --> SignalOp

    CombineAsync --> TokenFormat
    CombineAsync --> PutNBI
    CombineWait --> SignalOp
```

Sources:
* [max/kernels/src/graph_compiler/builtin_kernels/ep.mojo:52-183]()
* [max/kernels/src/shmem/ep.mojo:28-42]()
* [max/kernels/src/shmem/ep_comm.mojo:117-118]()

---

## 3. Tensor, Data, and Expert Parallelism Integration

Distributed execution in MAX combines Tensor Parallelism (TP), Data Parallelism (DP), and Expert Parallelism (EP) via the graph compiler backend:
*   **Graph Operators:** Operations like `mo.distributed.allreduce.sum` are registered in the graph compiler via `DistributedAllReduceSum` `[max/kernels/src/graph_compiler/builtin_kernels/distributed.mojo:189-191]()`.
*   **Uniform Column Validation:** `_check_uniform_cols` rejects heterogeneous device column counts while allowing varying row counts for partitioned dimensions `[max/kernels/src/graph_compiler/builtin_kernels/distributed.mojo:111-149]()`.
*   **Grouped Collectives:** Support independent communication groups via grouping parameters, enabling hybrid TP+DP topologies where ranks form isolated communication rings `[max/kernels/src/graph_compiler/builtin_kernels/distributed.mojo:111-149]()`.

Sources:
* [max/kernels/src/graph_compiler/builtin_kernels/distributed.mojo:111-191]()

---

## 4. Implementation Details and Synchronization

### 4.1 Synchronization Mechanisms
Multi-GPU operations are synchronized using a `Signal` structure and barrier primitives:
*   **`_multi_gpu_barrier`**: Coordinates parallel execution across participating GPUs using phase control `[max/kernels/src/comm/sync.mojo:1-100]()`.
*   **Barrier Domains**: The `Signal` struct supports domain management to prevent desync when different collective groups share a signal buffer `[max/kernels/src/comm/sync.mojo:1-100]()`.
*   **Lamport Sentinels**: Uses a `-0.0` sentinel to mark unwritten slots in barrier-free communication `[max/kernels/src/comm/lamport.mojo:144-156]()`.

Sources:
* [max/kernels/src/comm/sync.mojo:1-100]()
* [max/kernels/src/comm/lamport.mojo:144-156]()

### 4.2 Memory Layout and Tensors
The communication system utilizes `TileTensor` and `DeviceBuffer` abstractions:
*   **`DeviceBuffer`**: Encapsulates GPU memory pointers and provides buffer management `[max/kernels/src/comm/allgather.mojo:1-50]()`.
*   **`TileTensor`**: Wraps pointers with `TensorLayout` (e.g., `row_major`) to enable vectorized loads/stores `[max/kernels/src/comm/allgather.mojo:1-50]()`.

Sources:
* [max/kernels/src/comm/allgather.mojo:1-50]()

### Collective Execution Model

Title: "Collective Operation Execution Architecture"
```mermaid
graph LR
    subgraph Execution_Context
        DC["DeviceContext max/gpu/host"]
        SignalStruct["Signal max/kernels/src/comm/sync.mojo"]
    end

    subgraph Kernel_Implementation
        AR["_allreduce_p2p_kernel max/kernels/src/comm/allreduce.mojo"]
        AG["_allgather_naive max/kernels/src/comm/allgather.mojo"]
        RS["_load_reduce max/kernels/src/comm/reducescatter.mojo"]
        BCAST["broadcast max/kernels/src/comm/broadcast.mojo"]
    end

    subgraph Memory_Abstraction
        TT["TileTensor layout"]
        DB["DeviceBuffer max/gpu/host"]
    end

    DC --> AR
    DC --> AG
    DC --> RS
    DC --> BCAST

    AR --> TT
    AG --> TT
    RS --> TT
    BCAST --> TT

    TT --> DB

    AR -.->|Sync| SignalStruct
    AG -.->|Sync| SignalStruct
    RS -.->|Sync| SignalStruct
    BCAST -.->|Sync| SignalStruct
```

Sources:
* [max/kernels/src/comm/allreduce.mojo:13-101]()
* [max/kernels/src/comm/allgather.mojo:1-190]()
* [max/kernels/src/comm/reducescatter.mojo:78-128]()
* [max/kernels/src/comm/broadcast.mojo:1-64]()
* [max/kernels/src/comm/sync.mojo:1-100]()

---

## 5. Testing and Verification

Distributed kernels are verified using specialized test suites that simulate multi-GPU environments:
*   **AllReduce Testing**: Validates numerical accuracy across different lengths, including ragged tails and SIMD-aligned chunks `[max/kernels/test/gpu/comm/BUILD.bazel:70-75]()`.
*   **ReduceScatter Testing**: Covers 1D and 2D partitioning along different axes, ensuring correct distribution of values `[max/kernels/test/gpu/comm/BUILD.bazel:80-85]()`.
*   **P2P Verification**: Tests explicitly enable peer access and initialize signal buffers to ensure deterministic barrier behavior `[max/kernels/test/gpu/comm/BUILD.bazel:65-70]()`.

Sources:
* [max/kernels/test/gpu/comm/BUILD.bazel:65-85]()

---

# Page: GEMM and Linear Algebra Kernels

# GEMM and Linear Algebra Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [max/kernels/benchmarks/gpu/linalg/bench_block_scaled_matmul.mojo](max/kernels/benchmarks/gpu/linalg/bench_block_scaled_matmul.mojo)
- [max/kernels/benchmarks/gpu/linalg/bench_blockwise_fp8_1d2d.mojo](max/kernels/benchmarks/gpu/linalg/bench_blockwise_fp8_1d2d.mojo)
- [max/kernels/benchmarks/gpu/linalg/bench_bmm.mojo](max/kernels/benchmarks/gpu/linalg/bench_bmm.mojo)
- [max/kernels/benchmarks/gpu/linalg/bench_grouped_matmul.mojo](max/kernels/benchmarks/gpu/linalg/bench_grouped_matmul.mojo)
- [max/kernels/benchmarks/gpu/linalg/bench_grouped_matmul_amd_mxfp8_m3.yaml](max/kernels/benchmarks/gpu/linalg/bench_grouped_matmul_amd_mxfp8_m3.yaml)
- [max/kernels/benchmarks/gpu/linalg/bench_matmul.mojo](max/kernels/benchmarks/gpu/linalg/bench_matmul.mojo)
- [max/kernels/benchmarks/gpu/linalg/bench_matmul_1d_tma_epilogue.mojo](max/kernels/benchmarks/gpu/linalg/bench_matmul_1d_tma_epilogue.mojo)
- [max/kernels/benchmarks/gpu/linalg/bench_matmul_tma_epilogue.mojo](max/kernels/benchmarks/gpu/linalg/bench_matmul_tma_epilogue.mojo)
- [max/kernels/benchmarks/gpu/linalg/bench_mma_throughput_sm100.mojo](max/kernels/benchmarks/gpu/linalg/bench_mma_throughput_sm100.mojo)
- [max/kernels/benchmarks/gpu/linalg/bench_mma_throughput_sm100.yaml](max/kernels/benchmarks/gpu/linalg/bench_mma_throughput_sm100.yaml)
- [max/kernels/benchmarks/gpu/linalg/profile_grouped_matmul_swiglu_nvfp4.mojo](max/kernels/benchmarks/gpu/linalg/profile_grouped_matmul_swiglu_nvfp4.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_conv2d_sm100.mojo](max/kernels/benchmarks/gpu/nn/bench_conv2d_sm100.mojo)
- [max/kernels/benchmarks/misc/analyze_4wave_autotune.py](max/kernels/benchmarks/misc/analyze_4wave_autotune.py)
- [max/kernels/benchmarks/misc/bench_4wave_matmul.mojo](max/kernels/benchmarks/misc/bench_4wave_matmul.mojo)
- [max/kernels/src/_cublas/cublas.mojo](max/kernels/src/_cublas/cublas.mojo)
- [max/kernels/src/_cublas/cublaslt.mojo](max/kernels/src/_cublas/cublaslt.mojo)
- [max/kernels/src/_cublas/dtype.mojo](max/kernels/src/_cublas/dtype.mojo)
- [max/kernels/src/_cudnn/backend.mojo](max/kernels/src/_cudnn/backend.mojo)
- [max/kernels/src/_cudnn/cnn_infer.mojo](max/kernels/src/_cudnn/cnn_infer.mojo)
- [max/kernels/src/_cudnn/infer.mojo](max/kernels/src/_cudnn/infer.mojo)
- [max/kernels/src/_cufft/cufft.mojo](max/kernels/src/_cufft/cufft.mojo)
- [max/kernels/src/_cufft/types.mojo](max/kernels/src/_cufft/types.mojo)
- [max/kernels/src/_cufft/utils.mojo](max/kernels/src/_cufft/utils.mojo)
- [max/kernels/src/_miopen/__init__.mojo](max/kernels/src/_miopen/__init__.mojo)
- [max/kernels/src/_miopen/miopen.mojo](max/kernels/src/_miopen/miopen.mojo)
- [max/kernels/src/_miopen/types.mojo](max/kernels/src/_miopen/types.mojo)
- [max/kernels/src/_rocblas/hipblaslt.mojo](max/kernels/src/_rocblas/hipblaslt.mojo)
- [max/kernels/src/_rocblas/rocblas.mojo](max/kernels/src/_rocblas/rocblas.mojo)
- [max/kernels/src/_rocblas/types.mojo](max/kernels/src/_rocblas/types.mojo)
- [max/kernels/src/_rocblas/utils.mojo](max/kernels/src/_rocblas/utils.mojo)
- [max/kernels/src/comm/vendor/ccl.mojo](max/kernels/src/comm/vendor/ccl.mojo)
- [max/kernels/src/internal_utils/_measure.mojo](max/kernels/src/internal_utils/_measure.mojo)
- [max/kernels/src/linalg/__init__.mojo](max/kernels/src/linalg/__init__.mojo)
- [max/kernels/src/linalg/bmm.mojo](max/kernels/src/linalg/bmm.mojo)
- [max/kernels/src/linalg/gemv.mojo](max/kernels/src/linalg/gemv.mojo)
- [max/kernels/src/linalg/grouped_matmul.mojo](max/kernels/src/linalg/grouped_matmul.mojo)
- [max/kernels/src/linalg/grouped_matmul_block_scaled_dispatch.mojo](max/kernels/src/linalg/grouped_matmul_block_scaled_dispatch.mojo)
- [max/kernels/src/linalg/grouped_matmul_sm100.mojo](max/kernels/src/linalg/grouped_matmul_sm100.mojo)
- [max/kernels/src/linalg/grouped_matmul_sm100_blockwise_fp8.mojo](max/kernels/src/linalg/grouped_matmul_sm100_blockwise_fp8.mojo)
- [max/kernels/src/linalg/lora.mojo](max/kernels/src/linalg/lora.mojo)
- [max/kernels/src/linalg/matmul/__init__.mojo](max/kernels/src/linalg/matmul/__init__.mojo)
- [max/kernels/src/linalg/matmul/cpu/apple_accelerate.mojo](max/kernels/src/linalg/matmul/cpu/apple_accelerate.mojo)
- [max/kernels/src/linalg/matmul/cpu/impl.mojo](max/kernels/src/linalg/matmul/cpu/impl.mojo)
- [max/kernels/src/linalg/matmul/gpu/__init__.mojo](max/kernels/src/linalg/matmul/gpu/__init__.mojo)
- [max/kernels/src/linalg/matmul/gpu/amd/amd_4wave_matmul.mojo](max/kernels/src/linalg/matmul/gpu/amd/amd_4wave_matmul.mojo)
- [max/kernels/src/linalg/matmul/gpu/amd/amd_4wave_split_k_matmul.mojo](max/kernels/src/linalg/matmul/gpu/amd/amd_4wave_split_k_matmul.mojo)
- [max/kernels/src/linalg/matmul/gpu/amd/amd_matmul.mojo](max/kernels/src/linalg/matmul/gpu/amd/amd_matmul.mojo)
- [max/kernels/src/linalg/matmul/gpu/amd/amd_ping_pong_matmul.mojo](max/kernels/src/linalg/matmul/gpu/amd/amd_ping_pong_matmul.mojo)
- [max/kernels/src/linalg/matmul/gpu/amd/block_scaled_grouped_matmul_amd.mojo](max/kernels/src/linalg/matmul/gpu/amd/block_scaled_grouped_matmul_amd.mojo)
- [max/kernels/src/linalg/matmul/gpu/amd/block_scaled_matmul_amd.mojo](max/kernels/src/linalg/matmul/gpu/amd/block_scaled_matmul_amd.mojo)
- [max/kernels/src/linalg/matmul/gpu/amd/block_scaled_matmul_amd_preb.mojo](max/kernels/src/linalg/matmul/gpu/amd/block_scaled_matmul_amd_preb.mojo)
- [max/kernels/src/linalg/matmul/gpu/amd/block_scaled_preshuffle_loaders.mojo](max/kernels/src/linalg/matmul/gpu/amd/block_scaled_preshuffle_loaders.mojo)
- [max/kernels/src/linalg/matmul/gpu/amd/matmul_mma.mojo](max/kernels/src/linalg/matmul/gpu/amd/matmul_mma.mojo)
- [max/kernels/src/linalg/matmul/gpu/amd/tuning_table_mi355_bf16.yaml](max/kernels/src/linalg/matmul/gpu/amd/tuning_table_mi355_bf16.yaml)
- [max/kernels/src/linalg/matmul/gpu/sm100/block_scaled_dispatch.mojo](max/kernels/src/linalg/matmul/gpu/sm100/block_scaled_dispatch.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100/block_scaled_matmul.mojo](max/kernels/src/linalg/matmul/gpu/sm100/block_scaled_matmul.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100/block_scaled_matmul_small_bn.mojo](max/kernels/src/linalg/matmul/gpu/sm100/block_scaled_matmul_small_bn.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100/blockwise_fp8.mojo](max/kernels/src/linalg/matmul/gpu/sm100/blockwise_fp8.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100/matmul.mojo](max/kernels/src/linalg/matmul/gpu/sm100/matmul.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100/testbed_block_scaled_fp4.mojo](max/kernels/src/linalg/matmul/gpu/sm100/testbed_block_scaled_fp4.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100/warp_specialized_blockwise_fp8.mojo](max/kernels/src/linalg/matmul/gpu/sm100/warp_specialized_blockwise_fp8.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/block_scaled/block_scaled_matmul.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/block_scaled/block_scaled_matmul.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/block_scaled/block_scaled_matmul_kernel.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/block_scaled/block_scaled_matmul_kernel.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/blockwise_fp8/blockwise_fp8_accumulator.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/blockwise_fp8/blockwise_fp8_accumulator.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/blockwise_fp8/blockwise_fp8_matmul.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/blockwise_fp8/blockwise_fp8_matmul.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/blockwise_fp8/blockwise_fp8_matmul_kernel.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/blockwise_fp8/blockwise_fp8_matmul_kernel.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/blockwise_fp8/blockwise_fp8_output_writer.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/blockwise_fp8/blockwise_fp8_output_writer.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/blockwise_fp8_1d2d/blockwise_fp8_1d2d_matmul.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/blockwise_fp8_1d2d/blockwise_fp8_1d2d_matmul.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/blockwise_fp8_1d2d/blockwise_fp8_1d2d_matmul_kernel.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/blockwise_fp8_1d2d/blockwise_fp8_1d2d_matmul_kernel.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/dispatch.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/default/dispatch.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/dispatch_fused_bias_residual.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/default/dispatch_fused_bias_residual.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/matmul.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/default/matmul.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/matmul_kernels.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/default/matmul_kernels.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/tuning_configs.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/default/tuning_configs.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/tuning_small_mn.mojo.snippet](max/kernels/src/linalg/matmul/gpu/sm100_structured/default/tuning_small_mn.mojo.snippet)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/tuning_table_sm100_batched_bf16.yaml](max/kernels/src/linalg/matmul/gpu/sm100_structured/default/tuning_table_sm100_batched_bf16.yaml)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/tuning_table_sm100_batched_fp8.yaml](max/kernels/src/linalg/matmul/gpu/sm100_structured/default/tuning_table_sm100_batched_fp8.yaml)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/tuning_table_sm100_bf16.yaml](max/kernels/src/linalg/matmul/gpu/sm100_structured/default/tuning_table_sm100_bf16.yaml)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/tuning_table_sm100_small_mn_bf16.yaml](max/kernels/src/linalg/matmul/gpu/sm100_structured/default/tuning_table_sm100_small_mn_bf16.yaml)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled/grouped_block_scaled_matmul_kernel.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled/grouped_block_scaled_matmul_kernel.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled/grouped_tile_scheduler.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled/grouped_tile_scheduler.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/__init__.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/__init__.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/dispatch.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/dispatch.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/grouped_1d1d_matmul.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/grouped_1d1d_matmul.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/grouped_1d1d_matmul_kernel.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/grouped_1d1d_matmul_kernel.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/grouped_1d1d_smem.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/grouped_1d1d_smem.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/grouped_1d1d_tile_scheduler.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/grouped_1d1d_tile_scheduler.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/grouped_matmul_block_scaled_swiglu.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/grouped_matmul_block_scaled_swiglu.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/grouped_matmul_swiglu_mxfp8.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/grouped_matmul_swiglu_mxfp8.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/grouped_matmul_swiglu_nvfp4.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/grouped_matmul_swiglu_nvfp4.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/structured_kernels/config.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/structured_kernels/config.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/structured_kernels/epilogue_components.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/structured_kernels/epilogue_components.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/structured_kernels/output_writer.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/structured_kernels/output_writer.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/structured_kernels/row_scales.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/structured_kernels/row_scales.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/structured_kernels/tile_scheduler_splitk.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/structured_kernels/tile_scheduler_splitk.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/structured_kernels/tmem.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/structured_kernels/tmem.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm90/config.mojo](max/kernels/src/linalg/matmul/gpu/sm90/config.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm90/dispatch.mojo](max/kernels/src/linalg/matmul/gpu/sm90/dispatch.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm90/grouped_matmul.mojo](max/kernels/src/linalg/matmul/gpu/sm90/grouped_matmul.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm90/matmul.mojo](max/kernels/src/linalg/matmul/gpu/sm90/matmul.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm90/matmul_kernel_persistent.mojo](max/kernels/src/linalg/matmul/gpu/sm90/matmul_kernel_persistent.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm90/matmul_kernels.mojo](max/kernels/src/linalg/matmul/gpu/sm90/matmul_kernels.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm90/matmul_output.mojo](max/kernels/src/linalg/matmul/gpu/sm90/matmul_output.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm90/testbed.mojo](max/kernels/src/linalg/matmul/gpu/sm90/testbed.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm90/testbed_swapAB.mojo](max/kernels/src/linalg/matmul/gpu/sm90/testbed_swapAB.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm90/tile_loader.mojo](max/kernels/src/linalg/matmul/gpu/sm90/tile_loader.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm90/tile_writer.mojo](max/kernels/src/linalg/matmul/gpu/sm90/tile_writer.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm90/tuning.mojo.snippet](max/kernels/src/linalg/matmul/gpu/sm90/tuning.mojo.snippet)
- [max/kernels/src/linalg/matmul/gpu/sm90/tuning_configs.mojo](max/kernels/src/linalg/matmul/gpu/sm90/tuning_configs.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm90/tuning_custom.mojo.snippet](max/kernels/src/linalg/matmul/gpu/sm90/tuning_custom.mojo.snippet)
- [max/kernels/src/linalg/matmul/gpu/sm90/tuning_custom_grid.mojo.snippet](max/kernels/src/linalg/matmul/gpu/sm90/tuning_custom_grid.mojo.snippet)
- [max/kernels/src/linalg/matmul/gpu/sm90/tuning_custom_scaled.mojo.snippet](max/kernels/src/linalg/matmul/gpu/sm90/tuning_custom_scaled.mojo.snippet)
- [max/kernels/src/linalg/matmul/gpu/sm90/tuning_custom_scaled_grid.mojo.snippet](max/kernels/src/linalg/matmul/gpu/sm90/tuning_custom_scaled_grid.mojo.snippet)
- [max/kernels/src/linalg/matmul/gpu/sm90/tuning_table_bf16.yaml](max/kernels/src/linalg/matmul/gpu/sm90/tuning_table_bf16.yaml)
- [max/kernels/src/linalg/matmul/vendor/blas.mojo](max/kernels/src/linalg/matmul/vendor/blas.mojo)
- [max/kernels/src/linalg/matmul/vendor/matmul.mojo](max/kernels/src/linalg/matmul/vendor/matmul.mojo)
- [max/kernels/src/linalg/packing.mojo](max/kernels/src/linalg/packing.mojo)
- [max/kernels/src/linalg/transpose.mojo](max/kernels/src/linalg/transpose.mojo)
- [max/kernels/src/linalg/utils.mojo](max/kernels/src/linalg/utils.mojo)
- [max/kernels/src/linalg/utils_gpu.mojo](max/kernels/src/linalg/utils_gpu.mojo)
- [max/kernels/src/nn/attention/cpu/mha.mojo](max/kernels/src/nn/attention/cpu/mha.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/mha_mma_op.mojo](max/kernels/src/nn/attention/gpu/amd_structured/mha_mma_op.mojo)
- [max/kernels/src/nn/conv/gpu/amd/amd_4wave_conv.mojo](max/kernels/src/nn/conv/gpu/amd/amd_4wave_conv.mojo)
- [max/kernels/src/nn/conv/gpu/amd/amd_4wave_conv_residual.mojo](max/kernels/src/nn/conv/gpu/amd/amd_4wave_conv_residual.mojo)
- [max/kernels/src/nn/conv/gpu/amd/dispatch.mojo](max/kernels/src/nn/conv/gpu/amd/dispatch.mojo)
- [max/kernels/src/nn/conv/gpu/amd/dispatch_3d.mojo](max/kernels/src/nn/conv/gpu/amd/dispatch_3d.mojo)
- [max/kernels/src/shmem/_mpi.mojo](max/kernels/src/shmem/_mpi.mojo)
- [max/kernels/src/shmem/_nvshmem.mojo](max/kernels/src/shmem/_nvshmem.mojo)
- [max/kernels/src/shmem/_rocshmem.mojo](max/kernels/src/shmem/_rocshmem.mojo)
- [max/kernels/src/structured_kernels/amd_tile_io_conv.mojo](max/kernels/src/structured_kernels/amd_tile_io_conv.mojo)
- [max/kernels/src/structured_kernels/kernel_common.mojo](max/kernels/src/structured_kernels/kernel_common.mojo)
- [max/kernels/src/structured_kernels/tile_types.mojo](max/kernels/src/structured_kernels/tile_types.mojo)
- [max/kernels/test/gpu/device_context/test_external_stream.mojo](max/kernels/test/gpu/device_context/test_external_stream.mojo)
- [max/kernels/test/gpu/examples/test_matmul_int.mojo](max/kernels/test/gpu/examples/test_matmul_int.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_fused_swiglu_dispatch.mojo](max/kernels/test/gpu/fuzz/fuzz_fused_swiglu_dispatch.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_fused_swiglu_mxfp8.mojo](max/kernels/test/gpu/fuzz/fuzz_fused_swiglu_mxfp8.mojo)
- [max/kernels/test/gpu/linalg/test_4wave_epilogue.mojo](max/kernels/test/gpu/linalg/test_4wave_epilogue.mojo)
- [max/kernels/test/gpu/linalg/test_4wave_split_k.mojo](max/kernels/test/gpu/linalg/test_4wave_split_k.mojo)
- [max/kernels/test/gpu/linalg/test_batched_matmul.mojo](max/kernels/test/gpu/linalg/test_batched_matmul.mojo)
- [max/kernels/test/gpu/linalg/test_fused_silu_mxfp8_interleave.mojo](max/kernels/test/gpu/linalg/test_fused_silu_mxfp8_interleave.mojo)
- [max/kernels/test/gpu/linalg/test_gemm_mma_cpasync.mojo](max/kernels/test/gpu/linalg/test_gemm_mma_cpasync.mojo)
- [max/kernels/test/gpu/linalg/test_gemv.mojo](max/kernels/test/gpu/linalg/test_gemv.mojo)
- [max/kernels/test/gpu/linalg/test_gemv2.mojo](max/kernels/test/gpu/linalg/test_gemv2.mojo)
- [max/kernels/test/gpu/linalg/test_gemv_multirow.mojo](max/kernels/test/gpu/linalg/test_gemv_multirow.mojo)
- [max/kernels/test/gpu/linalg/test_grouped_matmul_1d1d_block_fp4_smoke.mojo](max/kernels/test/gpu/linalg/test_grouped_matmul_1d1d_block_fp4_smoke.mojo)
- [max/kernels/test/gpu/linalg/test_grouped_matmul_mxfp8_decode_dispatch.mojo](max/kernels/test/gpu/linalg/test_grouped_matmul_mxfp8_decode_dispatch.mojo)
- [max/kernels/test/gpu/linalg/test_grouped_matmul_nvfp4_dispatch.mojo](max/kernels/test/gpu/linalg/test_grouped_matmul_nvfp4_dispatch.mojo)
- [max/kernels/test/gpu/linalg/test_grouped_matmul_sm100_block_fp4.mojo](max/kernels/test/gpu/linalg/test_grouped_matmul_sm100_block_fp4.mojo)
- [max/kernels/test/gpu/linalg/test_grouped_matmul_sm100_mxfp8.mojo](max/kernels/test/gpu/linalg/test_grouped_matmul_sm100_mxfp8.mojo)
- [max/kernels/test/gpu/linalg/test_grouped_matmul_sm100_w4a8.mojo](max/kernels/test/gpu/linalg/test_grouped_matmul_sm100_w4a8.mojo)
- [max/kernels/test/gpu/linalg/test_grouped_matmul_swiglu_mxfp8_dispatch.mojo](max/kernels/test/gpu/linalg/test_grouped_matmul_swiglu_mxfp8_dispatch.mojo)
- [max/kernels/test/gpu/linalg/test_grouped_matmul_swiglu_nvfp4_dispatch.mojo](max/kernels/test/gpu/linalg/test_grouped_matmul_swiglu_nvfp4_dispatch.mojo)
- [max/kernels/test/gpu/linalg/test_grouped_matmul_swiglu_nvfp4_interleave.mojo](max/kernels/test/gpu/linalg/test_grouped_matmul_swiglu_nvfp4_interleave.mojo)
- [max/kernels/test/gpu/linalg/test_grouped_tile_scheduler.mojo](max/kernels/test/gpu/linalg/test_grouped_tile_scheduler.mojo)
- [max/kernels/test/gpu/linalg/test_matmul_amd.mojo](max/kernels/test/gpu/linalg/test_matmul_amd.mojo)
- [max/kernels/test/gpu/linalg/test_matmul_compute_fn_sm100.mojo](max/kernels/test/gpu/linalg/test_matmul_compute_fn_sm100.mojo)
- [max/kernels/test/gpu/linalg/test_matmul_custom.mojo](max/kernels/test/gpu/linalg/test_matmul_custom.mojo)
- [max/kernels/test/gpu/linalg/test_matmul_epilogue_fn_sm100_dispatch.mojo](max/kernels/test/gpu/linalg/test_matmul_epilogue_fn_sm100_dispatch.mojo)
- [max/kernels/test/gpu/linalg/test_matmul_gpu_epilogue_closures.mojo](max/kernels/test/gpu/linalg/test_matmul_gpu_epilogue_closures.mojo)
- [max/kernels/test/gpu/linalg/test_matmul_sm100_bf16_muse_spark_tp8.mojo](max/kernels/test/gpu/linalg/test_matmul_sm100_bf16_muse_spark_tp8.mojo)
- [max/kernels/test/gpu/linalg/test_matmul_sm100_block_scaled_fp4_2sm.mojo](max/kernels/test/gpu/linalg/test_matmul_sm100_block_scaled_fp4_2sm.mojo)
- [max/kernels/test/gpu/linalg/test_matmul_sm100_block_scaled_fp4_small_bn.mojo](max/kernels/test/gpu/linalg/test_matmul_sm100_block_scaled_fp4_small_bn.mojo)
- [max/kernels/test/gpu/linalg/test_matmul_sm100_block_scaled_fp4_small_bn_2sm.mojo](max/kernels/test/gpu/linalg/test_matmul_sm100_block_scaled_fp4_small_bn_2sm.mojo)
- [max/kernels/test/gpu/linalg/test_matmul_sm100_fp32_precision.mojo](max/kernels/test/gpu/linalg/test_matmul_sm100_fp32_precision.mojo)
- [max/kernels/test/gpu/linalg/test_matmul_sm100_fp8_smallm_band_dispatch.mojo](max/kernels/test/gpu/linalg/test_matmul_sm100_fp8_smallm_band_dispatch.mojo)
- [max/kernels/test/gpu/linalg/test_matmul_sm100_splitk_parallel.mojo](max/kernels/test/gpu/linalg/test_matmul_sm100_splitk_parallel.mojo)
- [max/kernels/test/gpu/linalg/test_mma_ws_partial_sm100.mojo](max/kernels/test/gpu/linalg/test_mma_ws_partial_sm100.mojo)
- [max/kernels/test/gpu/linalg/test_multistage_gemm_closures_nvidia.mojo](max/kernels/test/gpu/linalg/test_multistage_gemm_closures_nvidia.mojo)
- [max/kernels/test/gpu/linalg/test_mx_split_k_epilogue_amd.mojo](max/kernels/test/gpu/linalg/test_mx_split_k_epilogue_amd.mojo)
- [max/kernels/test/gpu/linalg/test_mxfp4_matmul_amd_preb.mojo](max/kernels/test/gpu/linalg/test_mxfp4_matmul_amd_preb.mojo)
- [max/kernels/test/gpu/linalg/test_mxfp6_grouped_matmul_amd.mojo](max/kernels/test/gpu/linalg/test_mxfp6_grouped_matmul_amd.mojo)
- [max/kernels/test/gpu/linalg/test_mxfp6_matmul_amd_preb.mojo](max/kernels/test/gpu/linalg/test_mxfp6_matmul_amd_preb.mojo)
- [max/kernels/test/gpu/linalg/test_mxfp6_matmul_amd_preb_epilogue.mojo](max/kernels/test/gpu/linalg/test_mxfp6_matmul_amd_preb_epilogue.mojo)
- [max/kernels/test/gpu/linalg/test_mxfp8_matmul_amd.mojo](max/kernels/test/gpu/linalg/test_mxfp8_matmul_amd.mojo)
- [max/kernels/test/gpu/linalg/test_mxfp8_matmul_amd_preb.mojo](max/kernels/test/gpu/linalg/test_mxfp8_matmul_amd_preb.mojo)
- [max/kernels/test/gpu/linalg/test_small_mn_gemms_row_oob.mojo](max/kernels/test/gpu/linalg/test_small_mn_gemms_row_oob.mojo)
- [max/kernels/test/gpu/linalg/test_stream_k.mojo](max/kernels/test/gpu/linalg/test_stream_k.mojo)
- [max/kernels/test/gpu/nn/test_amd_4wave_conv_residual.mojo](max/kernels/test/gpu/nn/test_amd_4wave_conv_residual.mojo)
- [max/kernels/test/gpu/nn/test_conv_grouped.mojo](max/kernels/test/gpu/nn/test_conv_grouped.mojo)
- [max/kernels/test/gpu/nn/test_conv_sm100_flux.mojo](max/kernels/test/gpu/nn/test_conv_sm100_flux.mojo)
- [max/kernels/test/gpu/nn/test_cudnn_bindings.mojo](max/kernels/test/gpu/nn/test_cudnn_bindings.mojo)
- [max/kernels/test/gpu/nn/test_cudnn_conv.mojo](max/kernels/test/gpu/nn/test_cudnn_conv.mojo)
- [max/kernels/test/gpu/nn/test_miopen_conv.mojo](max/kernels/test/gpu/nn/test_miopen_conv.mojo)
- [max/kernels/test/gpu/nn/test_mla_layout_g_mma_smoke.mojo](max/kernels/test/gpu/nn/test_mla_layout_g_mma_smoke.mojo)
- [max/kernels/test/gpu/nn/test_mma_ws_ts.mojo](max/kernels/test/gpu/nn/test_mma_ws_ts.mojo)
- [max/kernels/test/gpu/nn/test_winograd_conv.mojo](max/kernels/test/gpu/nn/test_winograd_conv.mojo)
- [max/kernels/test/linalg/test_transpose.mojo](max/kernels/test/linalg/test_transpose.mojo)
- [max/tests/integration/graph/test_splitk_matmul_device_graph.py](max/tests/integration/graph/test_splitk_matmul_device_graph.py)

</details>



This page documents the high-performance linear algebra kernels within the Modular repository, focusing on Matrix Multiplication (GEMM), General Matrix-Vector Multiplication (GEMV), Batched Matrix Multiplication (BMM), and Grouped Matmul for Mixture of Experts (MoE). The codebase provides specialized implementations across target architectures including NVIDIA (SM80 Ampere, SM90 Hopper, SM100 Blackwell), AMD (CDNA and RDNA), Apple Silicon, and CPU backends [max/kernels/src/linalg/matmul/gpu/__init__.mojo:13-76]().

---

## 1. Architecture Overview and Dispatch Mechanics

The linear algebra system is structured as a tiered dispatch hierarchy [max/kernels/src/linalg/matmul/gpu/__init__.mojo:13-98](). High-level APIs resolve to architecture-specific dispatchers which select the most efficient kernel based on problem shape ($M, N, K$), data types, and hardware capabilities. For instance, the generic GPU entry point `matmul_kernel` allocates shared memory tiles and maps threads to grid indices [max/kernels/src/linalg/matmul/gpu/__init__.mojo:106-168]().

### Matmul Dispatch and Code Entities

```mermaid
graph TD
    API["matmul()"] --> DISP_SM100["matmul_dispatch_sm100"]
    API --> DISP_SM90["matmul_dispatch_sm90"]
    API --> DISP_AMD["AMDMatmul"]
    API --> DISP_CPU["tiled_matmul_run"]

    DISP_SM100 -->|"M=1 or N=1"| K_GEMV["gemv_gpu_dispatch"]
    DISP_SM100 -->|"Default"| K_SM100["blackwell_matmul_tma_umma_warp_specialized"]
    DISP_SM100 -->|"Fallback"| K_VEND["matmul_vendor"]

    DISP_SM90 --> K_SM90["multistage_gemm_kernel"]
    DISP_AMD --> K_VEND
    DISP_CPU --> K_CPU["_submatmul_sequential_sync"]
```
*Figure 1: Dispatch routing from high-level `matmul()` down to architecture-specific kernel entry points [max/kernels/src/linalg/matmul/gpu/__init__.mojo:79-98](), [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/dispatch.mojo:64-67](), [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/dispatch.mojo:96-98]().*

Sources: [max/kernels/src/linalg/matmul/gpu/__init__.mojo:73-168](), [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/dispatch.mojo:64-98]()

---

## 2. NVIDIA SM100 (Blackwell) Kernels and Quantized Architectures

The SM100 implementation leverages Blackwell features, including the `tcgen05` (Tensor Core Generation 05) and `UMMA` (Unified Matrix Multiply-Accumulate) instructions [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/dispatch.mojo:78-79]().

### 2.1. Warp-Specialized Architecture

The Blackwell kernels use a **Warp-Specialized** architecture where different warps within a thread block are assigned distinct roles (such as Scheduler, TMA Load, MMA, and Epilogue) to hide latency and maximize throughput [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/matmul_kernels.mojo:25-30](). The `blackwell_matmul_tma_umma_warp_specialized` function is the primary entry point for these kernels [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/dispatch.mojo:78](), supported by shared memory structures like `B200MatmulSmem` [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/matmul_kernels.mojo:157-164]().

Sources: [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/dispatch.mojo:78-79](), [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/matmul_kernels.mojo:25-30,157-164]()

### 2.2. Block-Scaled FP8 and FP4

For modern LLM inference, the codebase supports block-scaled quantization formats (MXFP8, MXFP4, NVFP4) [max/kernels/src/linalg/matmul/gpu/sm100/block_scaled_matmul.mojo:14-15]() via dynamic scaling and dispatch paths [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/dispatch.mojo:56-58]().

*   **Implementation:** The SM100 dispatch selects appropriate configurations from `TuningConfigSM100` [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/tuning_configs.mojo:26-55]() which includes parameters for MMA shape, block tile shape, and pipeline stages. Block-scaled variations are encapsulated in `BlockScaledMatmulConfig` and `B200BlockScaledMatmulSmem` [max/kernels/src/linalg/matmul/gpu/sm100/block_scaled_matmul.mojo:121-134]().
*   **Scales Management:** Specific tuning lists like `_get_tuning_list_sm100_fp8` [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/dispatch.mojo:84]() are used to select optimal configurations for FP8.

Sources: [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/dispatch.mojo:56-58,84](), [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/tuning_configs.mojo:26-55](), [max/kernels/src/linalg/matmul/gpu/sm100/block_scaled_matmul.mojo:14-15,121-134]()

---

## 3. NVIDIA SM90 (Hopper) Kernels

SM90 kernels utilize TMA and `WGMMA` (Warpgroup Matrix Multiply-Accumulate) for high throughput.

*   **Multistage GEMM:** `multistage_gemm_kernel` [max/kernels/src/linalg/matmul/gpu/__init__.mojo:74-78]() implements software pipelining to overlap global memory loads with tensor core computation. This kernel is defined in `max/kernels/src/linalg/matmul/gpu/_multistage_gemm_gpu.mojo` [max/kernels/src/linalg/matmul/gpu/_multistage_gemm_gpu.mojo:1-12]().
*   **Dispatch:** The `matmul_dispatch_sm90` [max/kernels/src/linalg/matmul/gpu/__init__.mojo:99-100]() function selects between optimized paths based on input types and hardware alignment.

Sources: [max/kernels/src/linalg/matmul/gpu/__init__.mojo:73-100](), [max/kernels/src/linalg/matmul/gpu/_multistage_gemm_gpu.mojo:1-12]()

---

## 4. AMD CDNA4, RDNA, and Apple Silicon Kernels

### 4.1. AMD CDNA4 (MI355X) and RDNA
The AMD backend includes native support for block-scaled matmul on CDNA4 hardware [max/kernels/src/linalg/matmul/gpu/__init__.mojo:33]().
*   **Optimization:** The dispatcher `AMDMatmul` [max/kernels/src/linalg/matmul/gpu/__init__.mojo:84-86]() handles hardware-specific configuration, including `AMDPingPongMatmul` [max/kernels/src/linalg/matmul/gpu/__init__.mojo:87]() for overlapping communication and computation, alongside RDNA-specific kernels like `gemm_kernel_rdna` [max/kernels/src/linalg/matmul/gpu/__init__.mojo:92-96]().
*   **Block-Scaled FP8/FP4:** `block_scaled_matmul_amd` [max/kernels/src/linalg/matmul/gpu/amd/block_scaled_matmul_amd.mojo:13-18]() implements native MXFP4 block-scaled matmul on CDNA4 via `f8f6f4 MFMA` instructions. This includes handling MXFP4 data layout and MFMA lane-to-data mapping [max/kernels/src/linalg/matmul/gpu/amd/block_scaled_matmul_amd.mojo:20-51]().
*   **4-Wave Matmul:** `structured_4wave_matmul` [max/kernels/src/linalg/matmul/gpu/__init__.mojo:89]() provides a multi-wave layout with cross-stage register rotation for FP8, BF16, and FP16.

Sources: [max/kernels/src/linalg/matmul/gpu/__init__.mojo:33,84-96](), [max/kernels/src/linalg/matmul/gpu/amd/block_scaled_matmul_amd.mojo:13-51]()

### 4.2. Apple GPU Backends
Apple Silicon target integration is handled via `enqueue_apple_matmul` [max/kernels/src/linalg/matmul/gpu/__init__.mojo:79]() and `enqueue_apple_matmul_8x8` [max/kernels/src/linalg/matmul/gpu/__init__.mojo:97](), executing matrix multiplication using Apple's hardware matrix instruction sets.

Sources: [max/kernels/src/linalg/matmul/gpu/__init__.mojo:33,79-97]()

---

## 5. Grouped Matmul (MoE) and Ragged Workloads

Grouped matmul is a critical primitive for Mixture-of-Experts (MoE) layers, allowing different tokens to be processed by different expert weights in a single kernel launch.

### 5.1. Execution Model
The grouped matmul logic computes jagged token-to-expert workloads using offset-based addressing [max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/grouped_1d1d_matmul_kernel.mojo:13-23](). Naive implementations are provided via `naive_grouped_matmul_kernel` [max/kernels/src/linalg/grouped_matmul.mojo:95-137](), while persistent warp-specialized implementations for SM100 are handled by `grouped_matmul_sm100_persistent` [max/kernels/src/linalg/grouped_matmul.mojo:71]() and associated 1D-1D layout schedulers [max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/grouped_1d1d_matmul_kernel.mojo:157-162]().

### Grouped Matmul and MoE Code Entities

```mermaid
graph LR
    subgraph "Inputs"
        A["Matrix A (Tokens)"]
        B["3D Tensor B (Experts)"]
        OFF["a_offsets"]
        EIDS["expert_ids"]
    end

    subgraph "Scheduler and Control"
        SCHED["TileScheduler"]
        GWORK["GroupedWorkContext1D1D"]
    end

    subgraph "Kernel Execution Space"
        SM100P["grouped_matmul_sm100_persistent"]
        SM1001D1D["grouped_1d1d_matmul_kernel"]
        AMD_GROUPED["block_scaled_grouped_matmul_amd"]
    end

    OFF --> SCHED
    EIDS --> SCHED
    SCHED --> GWORK
    GWORK --> SM100P
    GWORK --> SM1001D1D
    GWORK --> AMD_GROUPED
    A --> GWORK
    B --> GWORK
```
*Figure 2: Data flow and execution path mapping for Grouped Matmul and MoE layers [max/kernels/src/linalg/grouped_matmul.mojo:71](), [max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/grouped_1d1d_matmul_kernel.mojo:157-162](), [max/kernels/src/linalg/matmul/gpu/amd/block_scaled_grouped_matmul_amd.mojo:13-18].*

Sources: [max/kernels/src/linalg/grouped_matmul.mojo:71,95-137](), [max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled_1d1d/grouped_1d1d_matmul_kernel.mojo:13-38,157-162](), [max/kernels/src/linalg/matmul/gpu/amd/block_scaled_grouped_matmul_amd.mojo:13-18]()

---

## 6. GEMV, Small-MN Optimization, and Batched Matmul (BMM)

### 6.1. GEMV (Matrix-Vector Multiplication)
GEMV is optimized for the inference "decode" phase where the activation is a single vector [max/kernels/src/linalg/gemv.mojo:14-15](). The `GEMVAlgorithm` enum [max/kernels/src/linalg/gemv.mojo:95-134]() enumerates different kernel variants such as `GemvKernel`, `GemvSplitK`, and `GemmMmaCpasync` [max/kernels/src/linalg/gemv.mojo:127-133](). Apple GEMV variants are invoked via `enqueue_apple_gemv` [max/kernels/src/linalg/matmul/gpu/__init__.mojo:82]().

Sources: [max/kernels/src/linalg/gemv.mojo:14-15,95-134](), [max/kernels/src/linalg/matmul/gpu/__init__.mojo:82]()

### 6.2. Small-MN Optimization
For shapes that are too large for GEMV but too small for standard warp-specialized GEMM, `_small_MN_gemms_impl` [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/dispatch.mojo:102-118]() selects between `gemm_mma_cpasync` and `gemv_split_k` based on tuning configurations [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/dispatch.mojo:123-145](). The `TuningConfigSmallMNGemms` struct [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/tuning_configs.mojo:159-178]() defines these parameters.

Sources: [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/dispatch.mojo:102-145](), [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/tuning_configs.mojo:159-178]()

### 6.3. Batched Matrix Multiplication (BMM)
Batched matrix multiplication handles multidimensional batch tensors by reshaping batch dimensions into a unified 3D representation via `_reshape_tile_tensor_with_batch_to_3d` [max/kernels/src/linalg/bmm.mojo:154-167]() before dispatching to target-specific backend kernels.

Sources: [max/kernels/src/linalg/bmm.mojo:14-15,154-167]()

---

## 7. Vendor Integration and BLAS Fallbacks

The codebase integrates with vendor-provided BLAS libraries via `matmul_vendor` [max/kernels/src/linalg/matmul/gpu/__init__.mojo:72](), falling back when untuned or low-performance shapes are encountered [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/dispatch.mojo:13-18]().

| Backend | Library | Dispatch Entity |
| :--- | :--- | :--- |
| NVIDIA | cuBLAS / cuBLASLt | `matmul_vendor` [max/kernels/src/linalg/matmul/gpu/__init__.mojo:72]() |
| AMD | rocBLAS / hipBLASLt | `matmul_vendor` [max/kernels/src/linalg/matmul/gpu/__init__.mojo:72]() |

Sources: [max/kernels/src/linalg/matmul/gpu/__init__.mojo:72](), [max/kernels/src/linalg/matmul/gpu/sm100_structured/default/dispatch.mojo:13-18]()

---

# Page: Neural Network Operator Kernels

# Neural Network Operator Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GraphCompiler/lib/MODialect/Patterns/ShapeOpSinking.cpp](GraphCompiler/lib/MODialect/Patterns/ShapeOpSinking.cpp)
- [GraphCompiler/test/integration/cpu/E2E/inline-broadcast-constant-scalars.mlir](GraphCompiler/test/integration/cpu/E2E/inline-broadcast-constant-scalars.mlir)
- [GraphCompiler/test/integration/cpu/MODialect/softmax.mlir](GraphCompiler/test/integration/cpu/MODialect/softmax.mlir)
- [GraphCompiler/test/mo-opt/MAPDialect/Transforms/PrologueFusion/prologue_fusion.mlir](GraphCompiler/test/mo-opt/MAPDialect/Transforms/PrologueFusion/prologue_fusion.mlir)
- [GraphCompiler/test/mo-opt/MODialect/Transforms/SymbolicOptimization/sink-reshape-like-ops.mlir](GraphCompiler/test/mo-opt/MODialect/Transforms/SymbolicOptimization/sink-reshape-like-ops.mlir)
- [GraphCompiler/test/mo-opt/MODialect/Transforms/flatten-elementwise.mlir](GraphCompiler/test/mo-opt/MODialect/Transforms/flatten-elementwise.mlir)
- [max/kernels/benchmarks/gpu/nn/bench_attention_unfused.mojo](max/kernels/benchmarks/gpu/nn/bench_attention_unfused.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_concat.mojo](max/kernels/benchmarks/gpu/nn/bench_concat.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_conv2d.mojo](max/kernels/benchmarks/gpu/nn/bench_conv2d.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_conv3d.mojo](max/kernels/benchmarks/gpu/nn/bench_conv3d.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_softmax.mojo](max/kernels/benchmarks/gpu/nn/bench_softmax.mojo)
- [max/kernels/src/graph_compiler/builtin_kernels/qk_rms_norm_rope_store.mojo](max/kernels/src/graph_compiler/builtin_kernels/qk_rms_norm_rope_store.mojo)
- [max/kernels/src/graph_compiler/builtin_kernels/routed_rows_rms_norm.mojo](max/kernels/src/graph_compiler/builtin_kernels/routed_rows_rms_norm.mojo)
- [max/kernels/src/linalg/matmul/gpu/amd/smallm_streaming_matmul.mojo](max/kernels/src/linalg/matmul/gpu/amd/smallm_streaming_matmul.mojo)
- [max/kernels/src/linalg/matmul/gpu/amd_rdna/__init__.mojo](max/kernels/src/linalg/matmul/gpu/amd_rdna/__init__.mojo)
- [max/kernels/src/linalg/matmul/gpu/amd_rdna/matmul.mojo](max/kernels/src/linalg/matmul/gpu/amd_rdna/matmul.mojo)
- [max/kernels/src/nn/concat.mojo](max/kernels/src/nn/concat.mojo)
- [max/kernels/src/nn/conv/conv.mojo](max/kernels/src/nn/conv/conv.mojo)
- [max/kernels/src/nn/conv/conv_transpose.mojo](max/kernels/src/nn/conv/conv_transpose.mojo)
- [max/kernels/src/nn/conv/conv_utils.mojo](max/kernels/src/nn/conv/conv_utils.mojo)
- [max/kernels/src/nn/conv/gpu/amd/rdna/conv2d_kernel.mojo](max/kernels/src/nn/conv/gpu/amd/rdna/conv2d_kernel.mojo)
- [max/kernels/src/nn/conv/gpu/amd/rdna/dispatch.mojo](max/kernels/src/nn/conv/gpu/amd/rdna/dispatch.mojo)
- [max/kernels/src/nn/conv/gpu/im2col_matmul_2d.mojo](max/kernels/src/nn/conv/gpu/im2col_matmul_2d.mojo)
- [max/kernels/src/nn/conv/gpu/im2col_matmul_3d.mojo](max/kernels/src/nn/conv/gpu/im2col_matmul_3d.mojo)
- [max/kernels/src/nn/conv/gpu/matmul_1x1x1_conv3d.mojo](max/kernels/src/nn/conv/gpu/matmul_1x1x1_conv3d.mojo)
- [max/kernels/src/nn/conv/gpu/nvidia/sm100/dispatch.mojo](max/kernels/src/nn/conv/gpu/nvidia/sm100/dispatch.mojo)
- [max/kernels/src/nn/conv/gpu/nvidia/sm100/qslice_conv3d.mojo](max/kernels/src/nn/conv/gpu/nvidia/sm100/qslice_conv3d.mojo)
- [max/kernels/src/nn/pad.mojo](max/kernels/src/nn/pad.mojo)
- [max/kernels/src/nn/softmax.mojo](max/kernels/src/nn/softmax.mojo)
- [max/kernels/src/nn/toppminp.mojo](max/kernels/src/nn/toppminp.mojo)
- [max/kernels/src/state_space/causal_conv1d.mojo](max/kernels/src/state_space/causal_conv1d.mojo)
- [max/kernels/src/state_space/causal_conv1d_ops.mojo](max/kernels/src/state_space/causal_conv1d_ops.mojo)
- [max/kernels/src/state_space/mamba2_ssd_scan.mojo](max/kernels/src/state_space/mamba2_ssd_scan.mojo)
- [max/kernels/src/state_space/selective_scan.mojo](max/kernels/src/state_space/selective_scan.mojo)
- [max/kernels/src/state_space/selective_scan_ops.mojo](max/kernels/src/state_space/selective_scan_ops.mojo)
- [max/kernels/src/state_space/varlen_causal_conv1d.mojo](max/kernels/src/state_space/varlen_causal_conv1d.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_causal_conv1d_varlen.mojo](max/kernels/test/gpu/fuzz/fuzz_causal_conv1d_varlen.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_mamba2_ssd_scan.mojo](max/kernels/test/gpu/fuzz/fuzz_mamba2_ssd_scan.mojo)
- [max/kernels/test/gpu/linalg/test_smallm_streaming_matmul.mojo](max/kernels/test/gpu/linalg/test_smallm_streaming_matmul.mojo)
- [max/kernels/test/gpu/nn/test_concat.mojo](max/kernels/test/gpu/nn/test_concat.mojo)
- [max/kernels/test/gpu/nn/test_concat_coverage.mojo](max/kernels/test/gpu/nn/test_concat_coverage.mojo)
- [max/kernels/test/gpu/nn/test_conv2d_sm100.mojo](max/kernels/test/gpu/nn/test_conv2d_sm100.mojo)
- [max/kernels/test/gpu/nn/test_conv3d_qslice_sm100.mojo](max/kernels/test/gpu/nn/test_conv3d_qslice_sm100.mojo)
- [max/kernels/test/gpu/nn/test_conv_gpu.mojo](max/kernels/test/gpu/nn/test_conv_gpu.mojo)
- [max/kernels/test/gpu/nn/test_dual_concat.mojo](max/kernels/test/gpu/nn/test_dual_concat.mojo)
- [max/kernels/test/gpu/nn/test_softmax.mojo](max/kernels/test/gpu/nn/test_softmax.mojo)
- [max/kernels/test/gpu/state_space/test_causal_conv1d.mojo](max/kernels/test/gpu/state_space/test_causal_conv1d.mojo)
- [max/kernels/test/gpu/state_space/test_causal_conv1d_update.mojo](max/kernels/test/gpu/state_space/test_causal_conv1d_update.mojo)
- [max/kernels/test/gpu/state_space/test_mamba2_ssd_scan.mojo](max/kernels/test/gpu/state_space/test_mamba2_ssd_scan.mojo)
- [max/kernels/test/gpu/state_space/test_mamba2_ssd_split_compile.mojo](max/kernels/test/gpu/state_space/test_mamba2_ssd_split_compile.mojo)
- [max/kernels/test/gpu/state_space/test_mamba_split_conv1d_scan_combined.mojo](max/kernels/test/gpu/state_space/test_mamba_split_conv1d_scan_combined.mojo)
- [max/kernels/test/gpu/state_space/test_selective_scan.mojo](max/kernels/test/gpu/state_space/test_selective_scan.mojo)
- [max/kernels/test/gpu/state_space/test_ssd_combined.mojo](max/kernels/test/gpu/state_space/test_ssd_combined.mojo)
- [max/kernels/test/gpu/state_space/test_varlen_causal_conv1d.mojo](max/kernels/test/gpu/state_space/test_varlen_causal_conv1d.mojo)
- [max/kernels/test/nn/test_concat.mojo](max/kernels/test/nn/test_concat.mojo)
- [max/kernels/test/nn/test_concat_coverage.mojo](max/kernels/test/nn/test_concat_coverage.mojo)
- [max/kernels/test/nn/test_conv1d.mojo](max/kernels/test/nn/test_conv1d.mojo)
- [max/kernels/test/nn/test_conv1d_register_tiling.mojo](max/kernels/test/nn/test_conv1d_register_tiling.mojo)
- [max/kernels/test/nn/test_conv3d.mojo](max/kernels/test/nn/test_conv3d.mojo)
- [max/kernels/test/nn/test_conv_transposed_naive.mojo](max/kernels/test/nn/test_conv_transposed_naive.mojo)
- [max/kernels/test/nn/test_cumsum.mojo](max/kernels/test/nn/test_cumsum.mojo)
- [max/kernels/test/nn/test_direct_conv.mojo](max/kernels/test/nn/test_direct_conv.mojo)
- [max/kernels/test/nn/test_direct_conv_int8.mojo](max/kernels/test/nn/test_direct_conv_int8.mojo)
- [max/kernels/test/nn/test_fold.mojo](max/kernels/test/nn/test_fold.mojo)
- [max/kernels/test/nn/test_fused_qk_rope_ragged.mojo](max/kernels/test/nn/test_fused_qk_rope_ragged.mojo)
- [max/kernels/test/nn/test_fused_qk_rope_ragged_3d.mojo](max/kernels/test/nn/test_fused_qk_rope_ragged_3d.mojo)
- [max/kernels/test/nn/test_fused_qk_rope_ragged_with_position_ids.mojo](max/kernels/test/nn/test_fused_qk_rope_ragged_with_position_ids.mojo)
- [max/kernels/test/nn/test_pad.mojo](max/kernels/test/nn/test_pad.mojo)
- [max/kernels/test/nn/test_pad_bench.mojo](max/kernels/test/nn/test_pad_bench.mojo)
- [max/kernels/test/nn/test_static_conv.mojo](max/kernels/test/nn/test_static_conv.mojo)
- [max/kernels/test/nn/test_static_conv_small_shapes.mojo](max/kernels/test/nn/test_static_conv_small_shapes.mojo)
- [max/kernels/test/nn/test_top_k.mojo](max/kernels/test/nn/test_top_k.mojo)
- [max/kernels/test/nn/test_toppminp.mojo](max/kernels/test/nn/test_toppminp.mojo)
- [max/kernels/test/state_space/test_causal_conv1d.mojo](max/kernels/test/state_space/test_causal_conv1d.mojo)
- [max/kernels/test/state_space/test_causal_conv1d_channel_last.mojo](max/kernels/test/state_space/test_causal_conv1d_channel_last.mojo)
- [max/kernels/test/state_space/test_causal_conv1d_update.mojo](max/kernels/test/state_space/test_causal_conv1d_update.mojo)
- [max/kernels/test/state_space/test_mamba_split_conv1d_scan_combined.mojo](max/kernels/test/state_space/test_mamba_split_conv1d_scan_combined.mojo)
- [max/kernels/test/state_space/test_selective_scan.mojo](max/kernels/test/state_space/test_selective_scan.mojo)
- [max/kernels/test/state_space/test_ssd_combined.mojo](max/kernels/test/state_space/test_ssd_combined.mojo)
- [max/kernels/test/state_space/test_varlen_causal_conv1d.mojo](max/kernels/test/state_space/test_varlen_causal_conv1d.mojo)
- [max/python/max/_interpreter_ops/reduce_axis_gc.py](max/python/max/_interpreter_ops/reduce_axis_gc.py)
- [max/python/max/graph/ops/concat.py](max/python/max/graph/ops/concat.py)
- [max/python/max/graph/ops/conditional.py](max/python/max/graph/ops/conditional.py)
- [max/python/max/graph/ops/conv.py](max/python/max/graph/ops/conv.py)
- [max/python/max/graph/ops/conv_transpose.py](max/python/max/graph/ops/conv_transpose.py)
- [max/python/max/graph/ops/elementwise.py](max/python/max/graph/ops/elementwise.py)
- [max/python/max/graph/ops/group_norm.py](max/python/max/graph/ops/group_norm.py)
- [max/python/max/graph/ops/layer_norm.py](max/python/max/graph/ops/layer_norm.py)
- [max/python/max/graph/ops/matmul.py](max/python/max/graph/ops/matmul.py)
- [max/python/max/graph/ops/reduction.py](max/python/max/graph/ops/reduction.py)
- [max/python/max/graph/ops/rms_norm.py](max/python/max/graph/ops/rms_norm.py)
- [max/python/max/graph/ops/while_loop.py](max/python/max/graph/ops/while_loop.py)
- [max/tests/integration/graph/test_causal_conv1d_channels_last.py](max/tests/integration/graph/test_causal_conv1d_channels_last.py)
- [max/tests/integration/graph/test_static_scaled_fp8_quant_fusion.py](max/tests/integration/graph/test_static_scaled_fp8_quant_fusion.py)
- [max/tests/integration/nn/test_smallm_streaming_matmul_gpu.py](max/tests/integration/nn/test_smallm_streaming_matmul_gpu.py)

</details>



## Purpose and Scope
This page documents the implementation, data flow, and architecture of non-attention neural network operator kernels within the MAX AI platform (`max/kernels/src/nn/` and `max/kernels/src/state_space/`). These kernels provide optimized execution paths across CPU and GPU hardware backends (NVIDIA CUDA, AMD ROCm, Apple Metal, and host CPUs) for operations critical to modern deep learning and large language model (LLM) architectures. 

The scope covers normalization primitives (`RMSNorm`, `LayerNorm`, `GroupNorm`), stable reduction and activation operators (`softmax`, `topk`, `toppminp_gpu`) [max/kernels/src/nn/softmax.mojo:1-207](), structural tensor manipulation (`gather`, `scatter`, `concat`, `split`, `pad`) [max/kernels/src/nn/concat.mojo:1-201](), spatial and rotary embeddings (`rope`, `conv`) [max/kernels/src/nn/conv/conv.mojo:1-206](), and state-space model operators (`causal_conv1d`, `selective_scan`, `gated_delta`) [max/kernels/src/state_space/causal_conv1d.mojo:1-190](). These kernels expose direct Mojo APIs and interface with the MAX Graph Compiler via registry bindings [max/kernels/src/state_space/causal_conv1d_ops.mojo:46-95]().

Sources: `max/kernels/src/nn/softmax.mojo:1-207](), [max/kernels/src/nn/concat.mojo:1-201](), [max/kernels/src/nn/conv/conv.mojo:1-206](), [max/kernels/src/state_space/causal_conv1d.mojo:1-190](), [max/kernels/src/state_space/causal_conv1d_ops.mojo:46-95`

---

## Normalization Kernels (`RMSNorm`, `LayerNorm`, `GroupNorm`)

Normalization operators maintain training stability and inference convergence by scaling activations across tensor dimensions. The MAX kernel library implements these operators utilizing warp-level primitives, Welford's online variance algorithm, and fused residual additions.

### Implementation and Reduction Strategies
Layer normalization and RMS normalization require computing reduction statistics (mean and variance, or root mean square) across feature dimensions. The implementation optimizes this using hierarchical block reductions (`block_reduce` and `block_reduce_dual_sum`) that leverage shared memory and warp shuffle intrinsics (`warp.sum`) [max/kernels/src/nn/softmax.mojo:27-30]().

For single-pass variance and mean computations without catastrophic cancellation, Welford's online algorithm is implemented via online update helpers [max/kernels/src/nn/softmax.mojo:79-115](). Fused operations combine elementwise residual addition with normalization to eliminate intermediate global memory roundtrips.

```mermaid
graph TD
    InputTensor["InputTensor"] --> Load["StridedLoad / VectorizedRead"]
    Load --> Welford["WelfordOnlineUpdate / RMSAccumulation"]
    Welford --> WarpRed["WarpLevelReduction (warp.sum)"]
    WarpRed --> BlockSync["SharedMemorySync (barrier)"]
    BlockSync --> Norm["NormalizationScale & GammaBetaApp"]
    Norm --> OutputTensor["NormalizedOutputTensor"]

    style InputTensor fill:none,stroke:#333,stroke-width:2px
    style OutputTensor fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: Normalization Data Flow and Block Reduction Hierarchy.*

Below is a code entity bridge diagram mapping the conceptual normalization pipeline to concrete source files and functions:

```mermaid
graph TD
    Subsystem["NormalizationSubsystem"] --> File["softmax.mojo"]
    File --> Fn1["reduce_add_simd"]
    File --> Fn2["_exp_concrete"]
    File --> Fn3["_fma_f32x2"]

    style Subsystem fill:none,stroke:#333,stroke-width:2px
    style File fill:none,stroke:#333,stroke-width:2px
```
*Figure 1b: Normalization Natural Language to Code Entity Mapping.*

Sources: `max/kernels/src/nn/softmax.mojo:27-115` [max/kernels/src/nn/softmax.mojo:27-115]()

---

## Softmax and TopK Selection Kernels

Softmax and Top-K selection operators handle probability normalization and token ranking during logit processing and sampling stages.

### Softmax Implementation
Softmax kernels in `max/kernels/src/nn/softmax.mojo` provide numerically stable calculations by subtracting the maximum element before exponentiation. Helper functions manage SIMD vector widths and compiler dispatch over floating-point types [max/kernels/src/nn/softmax.mojo:171-207]().

### TopK and Sampling Kernels
Top-K selection is implemented using shared memory threadgroup allocations combined with block-level reductions to iteratively select the largest or smallest elements [max/kernels/src/nn/softmax.mojo:27-30](). Nucleus (`top-p`) and min-p sampling routines dynamically adjust probability thresholds and manage sort-skipping paths based on cumulative probability calculations [max/kernels/src/nn/softmax.mojo:13-17]().

```mermaid
graph TD
    LogitsInput["LogitsTensor"] --> TopKStage1["TopKBlockReduction (_block_reduce_topk)"]
    TopKStage1 --> SRAM["SharedMemoryStorage (topk_sram)"]
    SRAM --> ThresholdCheck["ThresholdEvaluation (top_p / min_p)"]
    ThresholdCheck -->|SkipSortTrue| DirectSample["DirectSample / Truncate"]
    ThresholdCheck -->|SkipSortFalse| RadixSort["RadixSort & CumulativeProbabilityPass"]
    DirectSample --> FinalTokens["SelectedTokenIndices & Values"]
    RadixSort --> FinalTokens

    style LogitsInput fill:none,stroke:#333,stroke-width:2px
    style FinalTokens fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Top-K and Nucleus/Min-P Sampling Pipeline.*

Sources: `max/kernels/src/nn/softmax.mojo:13-30` [max/kernels/src/nn/softmax.mojo:13-30]()

---

## Gather, Scatter, Concat, Split, and Pad Operators

Structural tensor operations rearrange memory layouts, gather sparse embeddings, and concatenate, split, or pad tensors across dimensions.

### Gather, Scatter, and Reduce
Tensor operations implement `gather`, `gather_nd`, `scatter_elements`, and `gather_reduce`. The `gather_reduce` kernel serves as the high-performance equivalent to PyTorch's `EmbeddingBag`, computing multi-hot sparse embedding reductions across batch and embedding dimensions. Negative index normalization is handled via helper functions [max/kernels/src/nn/concat.mojo:48-48]().

### Concatenation, Splitting, and Padding
Tensor concatenation (`max/kernels/src/nn/concat.mojo`) performs direct byte copies or applies epilogue functions elementwise during copy operations via `_no_epilogue_body` [max/kernels/src/nn/concat.mojo:74-77](). GPU vectorization widths are dynamically determined using `preferred_simd_width` [max/kernels/src/nn/concat.mojo:107-123](). GPU padding operations implement vectorized row copies ensuring memory coalescing across thread blocks.

Sources: `max/kernels/src/nn/concat.mojo:48-123` [max/kernels/src/nn/concat.mojo:48-123]()

---

## Rotary Position Embedding (RoPE) and Convolutions

### Rotary Position Embedding (RoPE)
RoPE operators apply rotational matrices to query and key tensors in attention-adjacent layers, embedding relative positional information directly into token representations.

### Convolution Kernels
Convolutions (`max/kernels/src/nn/conv/conv.mojo`) support 1D, 2D, and 3D variants in `NHWC`/`NDHWC` layouts. The subsystem acts as a dispatch router combining:
- Direct register-tiled convolution micro-kernels [max/kernels/src/nn/conv/conv.mojo:14-19]().
- Vendor library integrations via cuDNN wrappers (`cudnnConvolutionForward`) for NVIDIA GPUs [max/kernels/src/nn/conv/conv.mojo:31-46]() and MIOpen wrappers (`miopenConvolutionForward`) for AMD GPUs [max/kernels/src/nn/conv/conv.mojo:68-88]().
- Naive reference implementations (`Naive2dConvolution`) for validation and fallback execution [max/kernels/src/nn/conv/conv.mojo:167-206]().
- Transposed convolution variants in `max/kernels/src/nn/conv/conv_transpose.mojo` [max/kernels/src/nn/conv/conv_transpose.mojo:100-131]().

Sources: `max/kernels/src/nn/conv/conv.mojo:14-206](), [max/kernels/src/nn/conv/conv_transpose.mojo:100-131` [max/kernels/src/nn/conv/conv_transpose.mojo:100-131]()

---

## State-Space Kernels (Causal Conv1D, Selective Scan, Gated Delta)

State-space models (such as Mamba, Mamba-2, and related architectures) rely on recurrent state updates, causal convolutions, and selective scans.

### Causal Conv1D and Varlen Support
`max/kernels/src/state_space/varlen_causal_conv1d.mojo` and related state-space modules implement causal 1D convolutions supporting variable-length sequences compatible with vLLM-style inference layouts [max/kernels/src/state_space/varlen_causal_conv1d.mojo:13-31]().

Key code entities involved in state-space operations include:
- `_apply_silu`: Applies SiLU activation preserving precision [max/kernels/src/state_space/varlen_causal_conv1d.mojo:82-119]().
- `_channel_weights`: Loads channel convolution weights into register vectors [max/kernels/src/state_space/varlen_causal_conv1d.mojo:123-154]().
- `mamba2_ssd_chunk_scan_varlen_fwd_inplace_cpu`: Executes Mamba-2 SSD varlen forward scans on CPU [max/kernels/src/state_space/mamba2_ssd_scan.mojo:14-52]().
- `causal_conv1d_channel_first_fwd_cpu`: Runs channel-first causal convolutions on CPU [max/kernels/src/state_space/causal_conv1d.mojo:94-110]().

```mermaid
graph TD
    VarlenInput["InputTensor (x)"] --> ConvIO["VarlenConvIO Reader"]
    ConvIO --> ChannelWeights["Load Channel Taps"]
    ChannelWeights --> ConvCompute["CausalConv1D DotProduct"]
    ConvCompute --> SiLU["SiLU Activation"]
    SiLU --> OutStore["Store Output TileTensor"]

    style VarlenInput fill:none,stroke:#333,stroke-width:2px
    style OutStore fill:none,stroke:#333,stroke-width:2px
```
*Figure 3: Variable-Length Causal Conv1D Execution Pipeline.*

Below is a code entity bridge diagram mapping state-space operations to their respective codebase modules and functions:

```mermaid
graph TD
    SSSystem["StateSpaceSubsystem"] --> File1["varlen_causal_conv1d.mojo"]
    SSSystem --> File2["mamba2_ssd_scan.mojo"]
    SSSystem --> File3["causal_conv1d.mojo"]
    File1 --> Fn1["_apply_silu"]
    File2 --> Fn2["mamba2_ssd_chunk_scan_varlen_fwd_inplace_cpu"]
    File3 --> Fn3["causal_conv1d_channel_first_fwd_cpu"]

    style SSSystem fill:none,stroke:#333,stroke-width:2px
    style File1 fill:none,stroke:#333,stroke-width:2px
    style File2 fill:none,stroke:#333,stroke-width:2px
    style File3 fill:none,stroke:#333,stroke-width:2px
```
*Figure 3b: State-Space Natural Language to Code Entity Mapping.*

Sources: `max/kernels/src/state_space/varlen_causal_conv1d.mojo:13-119](), [max/kernels/src/state_space/mamba2_ssd_scan.mojo:14-52](), [max/kernels/src/state_space/causal_conv1d.mojo:94-110` [max/kernels/src/state_space/causal_conv1d.mojo:94-110]()

---

# Page: Graph Compiler (MLIR Dialects and Lowering)

# Graph Compiler (MLIR Dialects and Lowering)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GraphCompiler/docs/ExtensibilityUserGuide.md](GraphCompiler/docs/ExtensibilityUserGuide.md)
- [GraphCompiler/docs/GraphCompiler.md](GraphCompiler/docs/GraphCompiler.md)
- [GraphCompiler/docs/Passes.md](GraphCompiler/docs/Passes.md)
- [GraphCompiler/docs/UsingTraitsToImplementInterfaceMethods.md](GraphCompiler/docs/UsingTraitsToImplementInterfaceMethods.md)
- [GraphCompiler/docs/mt.md](GraphCompiler/docs/mt.md)
- [GraphCompiler/include/GraphCompiler/Driver/Common/DriverConfig.h](GraphCompiler/include/GraphCompiler/Driver/Common/DriverConfig.h)
- [GraphCompiler/include/GraphCompiler/Interfaces/EmitMojoState.h](GraphCompiler/include/GraphCompiler/Interfaces/EmitMojoState.h)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPAttrs.td](GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPAttrs.td)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPDialect.td](GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPDialect.td)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOpInterfaces.h](GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOpInterfaces.h)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOpInterfaces.td](GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOpInterfaces.td)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOps.h](GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOps.h)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOps.td](GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOps.td)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Transforms/MAPTransforms.td](GraphCompiler/include/GraphCompiler/MAPDialect/Transforms/MAPTransforms.td)
- [GraphCompiler/include/GraphCompiler/MEFModel/MEFModel.h](GraphCompiler/include/GraphCompiler/MEFModel/MEFModel.h)
- [GraphCompiler/include/GraphCompiler/MGPDialect/Dialect/MGPDeviceGraphOps.td](GraphCompiler/include/GraphCompiler/MGPDialect/Dialect/MGPDeviceGraphOps.td)
- [GraphCompiler/include/GraphCompiler/MODialect/MOCompositeOps.td](GraphCompiler/include/GraphCompiler/MODialect/MOCompositeOps.td)
- [GraphCompiler/include/GraphCompiler/MODialect/MOOps.h](GraphCompiler/include/GraphCompiler/MODialect/MOOps.h)
- [GraphCompiler/include/GraphCompiler/MODialect/MOOps.td](GraphCompiler/include/GraphCompiler/MODialect/MOOps.td)
- [GraphCompiler/include/GraphCompiler/MODialect/Patterns/Fusion.h](GraphCompiler/include/GraphCompiler/MODialect/Patterns/Fusion.h)
- [GraphCompiler/include/GraphCompiler/MODialect/ShapeFunctions.h](GraphCompiler/include/GraphCompiler/MODialect/ShapeFunctions.h)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/Analysis/KernelDeclAdaptor.h](GraphCompiler/include/GraphCompiler/MOGGDialect/Analysis/KernelDeclAdaptor.h)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/Analysis/MojoRegistry.h](GraphCompiler/include/GraphCompiler/MOGGDialect/Analysis/MojoRegistry.h)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td](GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGPasses.td](GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGPasses.td)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/Support/MojoBuilder.h](GraphCompiler/include/GraphCompiler/MOGGDialect/Support/MojoBuilder.h)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/Support/MojoIdentifiers.h](GraphCompiler/include/GraphCompiler/MOGGDialect/Support/MojoIdentifiers.h)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/Support/PlatformPredicate.h](GraphCompiler/include/GraphCompiler/MOGGDialect/Support/PlatformPredicate.h)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/Support/SplitSlicePatterns.h](GraphCompiler/include/GraphCompiler/MOGGDialect/Support/SplitSlicePatterns.h)
- [GraphCompiler/lib/Conversion/MOToMAP/MOToMAP.cpp](GraphCompiler/lib/Conversion/MOToMAP/MOToMAP.cpp)
- [GraphCompiler/lib/GraphCompiler.cpp](GraphCompiler/lib/GraphCompiler.cpp)
- [GraphCompiler/lib/Interfaces/EmitMojoState.cpp](GraphCompiler/lib/Interfaces/EmitMojoState.cpp)
- [GraphCompiler/lib/MAPDialect/Dialect/MAPAttrs.cpp](GraphCompiler/lib/MAPDialect/Dialect/MAPAttrs.cpp)
- [GraphCompiler/lib/MAPDialect/Dialect/MAPDialect.cpp](GraphCompiler/lib/MAPDialect/Dialect/MAPDialect.cpp)
- [GraphCompiler/lib/MAPDialect/Dialect/MAPOps.cpp](GraphCompiler/lib/MAPDialect/Dialect/MAPOps.cpp)
- [GraphCompiler/lib/MAPDialect/Dialect/MAPOpsAsm.cpp](GraphCompiler/lib/MAPDialect/Dialect/MAPOpsAsm.cpp)
- [GraphCompiler/lib/MAPDialect/Dialect/MAPOpsLowerableToMOGG.cpp](GraphCompiler/lib/MAPDialect/Dialect/MAPOpsLowerableToMOGG.cpp)
- [GraphCompiler/lib/MAPDialect/Dialect/MAPOpsTraits.cpp](GraphCompiler/lib/MAPDialect/Dialect/MAPOpsTraits.cpp)
- [GraphCompiler/lib/MAPDialect/Transforms/FuseKernels.cpp](GraphCompiler/lib/MAPDialect/Transforms/FuseKernels.cpp)
- [GraphCompiler/lib/MAPDialect/Transforms/InferMaxSimdWidth.cpp](GraphCompiler/lib/MAPDialect/Transforms/InferMaxSimdWidth.cpp)
- [GraphCompiler/lib/MEFModel/MEFModel.cpp](GraphCompiler/lib/MEFModel/MEFModel.cpp)
- [GraphCompiler/lib/MGPDialect/Dialect/MGPDeviceGraphOps.cpp](GraphCompiler/lib/MGPDialect/Dialect/MGPDeviceGraphOps.cpp)
- [GraphCompiler/lib/MGPDialect/Primitives/MGPPrimitives.cpp](GraphCompiler/lib/MGPDialect/Primitives/MGPPrimitives.cpp)
- [GraphCompiler/lib/MGPDialect/Transforms/ComputeDeviceGraphDependenciesPass.cpp](GraphCompiler/lib/MGPDialect/Transforms/ComputeDeviceGraphDependenciesPass.cpp)
- [GraphCompiler/lib/MGPDialect/Transforms/FinalizeDeviceGraphsPass.cpp](GraphCompiler/lib/MGPDialect/Transforms/FinalizeDeviceGraphsPass.cpp)
- [GraphCompiler/lib/MGPDialect/Transforms/GenerateBuildGraphStubsPass.cpp](GraphCompiler/lib/MGPDialect/Transforms/GenerateBuildGraphStubsPass.cpp)
- [GraphCompiler/lib/MGPDialect/Transforms/SimpleBufferReusePass.cpp](GraphCompiler/lib/MGPDialect/Transforms/SimpleBufferReusePass.cpp)
- [GraphCompiler/lib/MGPDialect/Transforms/StageDeviceGraphsPass.cpp](GraphCompiler/lib/MGPDialect/Transforms/StageDeviceGraphsPass.cpp)
- [GraphCompiler/lib/MODialect/Canonicalize.cpp](GraphCompiler/lib/MODialect/Canonicalize.cpp)
- [GraphCompiler/lib/MODialect/MOOps.cpp](GraphCompiler/lib/MODialect/MOOps.cpp)
- [GraphCompiler/lib/MODialect/Patterns/Fusion.cpp](GraphCompiler/lib/MODialect/Patterns/Fusion.cpp)
- [GraphCompiler/lib/MODialect/ShapeFunctions.cpp](GraphCompiler/lib/MODialect/ShapeFunctions.cpp)
- [GraphCompiler/lib/MODialect/Transforms/PatternFusion.cpp](GraphCompiler/lib/MODialect/Transforms/PatternFusion.cpp)
- [GraphCompiler/lib/MOGGDialect/Analysis/KernelDeclAdaptor.cpp](GraphCompiler/lib/MOGGDialect/Analysis/KernelDeclAdaptor.cpp)
- [GraphCompiler/lib/MOGGDialect/Analysis/MojoRegistry.cpp](GraphCompiler/lib/MOGGDialect/Analysis/MojoRegistry.cpp)
- [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp](GraphCompiler/lib/MOGGDialect/MOGGOps.cpp)
- [GraphCompiler/lib/MOGGDialect/MOGGOpsAsm.cpp](GraphCompiler/lib/MOGGDialect/MOGGOpsAsm.cpp)
- [GraphCompiler/lib/MOGGDialect/MOGGOpsEmitters.cpp](GraphCompiler/lib/MOGGDialect/MOGGOpsEmitters.cpp)
- [GraphCompiler/lib/MOGGDialect/MOGGOpsVerifiers.cpp](GraphCompiler/lib/MOGGDialect/MOGGOpsVerifiers.cpp)
- [GraphCompiler/lib/MOGGDialect/Support/MojoBuilder.cpp](GraphCompiler/lib/MOGGDialect/Support/MojoBuilder.cpp)
- [GraphCompiler/lib/MOGGDialect/Support/PlatformPredicate.cpp](GraphCompiler/lib/MOGGDialect/Support/PlatformPredicate.cpp)
- [GraphCompiler/lib/MOGGDialect/Transforms/EmitMojo.cpp](GraphCompiler/lib/MOGGDialect/Transforms/EmitMojo.cpp)
- [GraphCompiler/lib/MOGGDialect/Transforms/ImportPackages.cpp](GraphCompiler/lib/MOGGDialect/Transforms/ImportPackages.cpp)
- [GraphCompiler/lib/MOGGDialect/Transforms/TestKernelRegistrations.cpp](GraphCompiler/lib/MOGGDialect/Transforms/TestKernelRegistrations.cpp)
- [GraphCompiler/lib/MOGGDialect/Transforms/ValidateKernelRegistry.cpp](GraphCompiler/lib/MOGGDialect/Transforms/ValidateKernelRegistry.cpp)
- [GraphCompiler/lib/MOGGDialect/VerifyKernels.cpp](GraphCompiler/lib/MOGGDialect/VerifyKernels.cpp)
- [GraphCompiler/test/integration/cpu/BUILD.bazel](GraphCompiler/test/integration/cpu/BUILD.bazel)
- [GraphCompiler/test/integration/cpu/MODialect/custom-reduce-min-max.mlir](GraphCompiler/test/integration/cpu/MODialect/custom-reduce-min-max.mlir)
- [GraphCompiler/test/integration/cpu/MODialect/rms-norm-fused-residual-add-fusion.mlir](GraphCompiler/test/integration/cpu/MODialect/rms-norm-fused-residual-add-fusion.mlir)
- [GraphCompiler/test/integration/cpu/MODialect/rms-norm-fusion.mlir](GraphCompiler/test/integration/cpu/MODialect/rms-norm-fusion.mlir)
- [GraphCompiler/test/integration/cpu/OptimizationPatterns/allreduce-rms-norm-fused-no-quantize.mlir](GraphCompiler/test/integration/cpu/OptimizationPatterns/allreduce-rms-norm-fused-no-quantize.mlir)
- [GraphCompiler/test/integration/cpu/OptimizationPatterns/allreduce-rms-norm-fused-quantize-dynamic-scaled-fp8.mlir](GraphCompiler/test/integration/cpu/OptimizationPatterns/allreduce-rms-norm-fused-quantize-dynamic-scaled-fp8.mlir)
- [GraphCompiler/test/integration/cpu/OptimizationPatterns/gemv-partial-rms-norm-fusion.mlir](GraphCompiler/test/integration/cpu/OptimizationPatterns/gemv-partial-rms-norm-fusion.mlir)
- [GraphCompiler/test/integration/cpu/OptimizationPatterns/layer-norm-rope-ragged-fusion.mlir](GraphCompiler/test/integration/cpu/OptimizationPatterns/layer-norm-rope-ragged-fusion.mlir)
- [GraphCompiler/test/integration/cpu/OptimizationPatterns/rms-norm-fused-quantize-dynamic-scaled-fp8.mlir](GraphCompiler/test/integration/cpu/OptimizationPatterns/rms-norm-fused-quantize-dynamic-scaled-fp8.mlir)
- [GraphCompiler/test/integration/gpu/MODialect/rowwise-max-simd-width.mlir](GraphCompiler/test/integration/gpu/MODialect/rowwise-max-simd-width.mlir)
- [GraphCompiler/test/kernels/testing_kernels.mojo](GraphCompiler/test/kernels/testing_kernels.mojo)
- [GraphCompiler/test/kernels/unfused_execute_invalid_stubs/unfused_execute_invalid_kernels.mojo](GraphCompiler/test/kernels/unfused_execute_invalid_stubs/unfused_execute_invalid_kernels.mojo)
- [GraphCompiler/test/kernels/view_kernel_stubs/view_kernels.mojo](GraphCompiler/test/kernels/view_kernel_stubs/view_kernels.mojo)
- [GraphCompiler/test/mo-opt/Conversion/MAPToMOGG/rowwise-max-simd-width.mlir](GraphCompiler/test/mo-opt/Conversion/MAPToMOGG/rowwise-max-simd-width.mlir)
- [GraphCompiler/test/mo-opt/Conversion/MOToPrimitives/while.mlir](GraphCompiler/test/mo-opt/Conversion/MOToPrimitives/while.mlir)
- [GraphCompiler/test/mo-opt/MAPDialect/Parsing/gcd-attr.mlir](GraphCompiler/test/mo-opt/MAPDialect/Parsing/gcd-attr.mlir)
- [GraphCompiler/test/mo-opt/MAPDialect/Transforms/InferMaxSimdWidth/existing-limit.mlir](GraphCompiler/test/mo-opt/MAPDialect/Transforms/InferMaxSimdWidth/existing-limit.mlir)
- [GraphCompiler/test/mo-opt/MAPDialect/Transforms/InferMaxSimdWidth/rowwise-phases.mlir](GraphCompiler/test/mo-opt/MAPDialect/Transforms/InferMaxSimdWidth/rowwise-phases.mlir)
- [GraphCompiler/test/mo-opt/MAPDialect/Transforms/InferMaxSimdWidth/rowwise.mlir](GraphCompiler/test/mo-opt/MAPDialect/Transforms/InferMaxSimdWidth/rowwise.mlir)
- [GraphCompiler/test/mo-opt/MGPDialect/Dialect/mgp-device-graph-errors.mlir](GraphCompiler/test/mo-opt/MGPDialect/Dialect/mgp-device-graph-errors.mlir)
- [GraphCompiler/test/mo-opt/MGPDialect/Dialect/mgp-device-graph-staging-canonicalize.mlir](GraphCompiler/test/mo-opt/MGPDialect/Dialect/mgp-device-graph-staging-canonicalize.mlir)
- [GraphCompiler/test/mo-opt/MGPDialect/Dialect/mgp-device-graph-staging-errors.mlir](GraphCompiler/test/mo-opt/MGPDialect/Dialect/mgp-device-graph-staging-errors.mlir)
- [GraphCompiler/test/mo-opt/MGPDialect/Dialect/mgp-device-graph-staging.mlir](GraphCompiler/test/mo-opt/MGPDialect/Dialect/mgp-device-graph-staging.mlir)
- [GraphCompiler/test/mo-opt/MGPDialect/Transforms/collective-device-graph-emit-mojo.mlir](GraphCompiler/test/mo-opt/MGPDialect/Transforms/collective-device-graph-emit-mojo.mlir)
- [GraphCompiler/test/mo-opt/MGPDialect/Transforms/device-graph-synthesis-emit-mojo.mlir](GraphCompiler/test/mo-opt/MGPDialect/Transforms/device-graph-synthesis-emit-mojo.mlir)
- [GraphCompiler/test/mo-opt/MGPDialect/Transforms/mgp-compute-device-graph-dependencies.mlir](GraphCompiler/test/mo-opt/MGPDialect/Transforms/mgp-compute-device-graph-dependencies.mlir)
- [GraphCompiler/test/mo-opt/MGPDialect/Transforms/mgp-finalize-device-graphs-errors.mlir](GraphCompiler/test/mo-opt/MGPDialect/Transforms/mgp-finalize-device-graphs-errors.mlir)
- [GraphCompiler/test/mo-opt/MGPDialect/Transforms/mgp-finalize-device-graphs.mlir](GraphCompiler/test/mo-opt/MGPDialect/Transforms/mgp-finalize-device-graphs.mlir)
- [GraphCompiler/test/mo-opt/MGPDialect/Transforms/mgp-generate-build-graph-stubs-errors.mlir](GraphCompiler/test/mo-opt/MGPDialect/Transforms/mgp-generate-build-graph-stubs-errors.mlir)
- [GraphCompiler/test/mo-opt/MGPDialect/Transforms/mgp-generate-build-graph-stubs.mlir](GraphCompiler/test/mo-opt/MGPDialect/Transforms/mgp-generate-build-graph-stubs.mlir)
- [GraphCompiler/test/mo-opt/MGPDialect/Transforms/mgp-stage-device-graphs.mlir](GraphCompiler/test/mo-opt/MGPDialect/Transforms/mgp-stage-device-graphs.mlir)
- [GraphCompiler/test/mo-opt/MODialect/Transforms/PatternFusion/fusion-allreduce-rms-norm-quantize-fp8.mlir](GraphCompiler/test/mo-opt/MODialect/Transforms/PatternFusion/fusion-allreduce-rms-norm-quantize-fp8.mlir)
- [GraphCompiler/test/mo-opt/MODialect/Transforms/PatternFusion/matmul-add-pattern-fusion.mlir](GraphCompiler/test/mo-opt/MODialect/Transforms/PatternFusion/matmul-add-pattern-fusion.mlir)
- [GraphCompiler/test/mo-opt/MODialect/Transforms/PatternFusion/megaffn-fusion-non-sm100.mlir](GraphCompiler/test/mo-opt/MODialect/Transforms/PatternFusion/megaffn-fusion-non-sm100.mlir)
- [GraphCompiler/test/mo-opt/MODialect/Transforms/PatternFusion/megaffn-fusion.mlir](GraphCompiler/test/mo-opt/MODialect/Transforms/PatternFusion/megaffn-fusion.mlir)
- [GraphCompiler/test/mo-opt/MODialect/Transforms/PatternFusion/pattern-fusion.mlir](GraphCompiler/test/mo-opt/MODialect/Transforms/PatternFusion/pattern-fusion.mlir)
- [GraphCompiler/test/mo-opt/MODialect/Transforms/PatternFusion/slice-to-split-dynamic-stop.mlir](GraphCompiler/test/mo-opt/MODialect/Transforms/PatternFusion/slice-to-split-dynamic-stop.mlir)
- [GraphCompiler/test/mo-opt/MODialect/Transforms/SymbolicOptimization/sink-split-through-activation.mlir](GraphCompiler/test/mo-opt/MODialect/Transforms/SymbolicOptimization/sink-split-through-activation.mlir)
- [GraphCompiler/test/mo-opt/MODialect/Transforms/SymbolicOptimization/slice-to-split.mlir](GraphCompiler/test/mo-opt/MODialect/Transforms/SymbolicOptimization/slice-to-split.mlir)
- [GraphCompiler/test/mo-opt/MODialect/Transforms/SymbolicOptimization/split-to-slice.mlir](GraphCompiler/test/mo-opt/MODialect/Transforms/SymbolicOptimization/split-to-slice.mlir)
- [GraphCompiler/test/mo-opt/MODialect/Transforms/propagate-shapes.mlir](GraphCompiler/test/mo-opt/MODialect/Transforms/propagate-shapes.mlir)
- [GraphCompiler/test/mo-opt/MODialect/distributed-ops-errors.mlir](GraphCompiler/test/mo-opt/MODialect/distributed-ops-errors.mlir)
- [GraphCompiler/test/mo-opt/MODialect/distributed-ops.mlir](GraphCompiler/test/mo-opt/MODialect/distributed-ops.mlir)
- [GraphCompiler/test/mo-opt/MODialect/misc-ops-errors.mlir](GraphCompiler/test/mo-opt/MODialect/misc-ops-errors.mlir)
- [GraphCompiler/test/mo-opt/MODialect/misc-ops.mlir](GraphCompiler/test/mo-opt/MODialect/misc-ops.mlir)
- [GraphCompiler/test/mo-opt/MODialect/sequence-canonicalization.mlir](GraphCompiler/test/mo-opt/MODialect/sequence-canonicalization.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Parsing/rowwise-errors.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Parsing/rowwise-errors.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/anonymize-dim-names.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/anonymize-dim-names.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/codegen-map-abi-rowwise-max-simd-width.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/codegen-map-abi-rowwise-max-simd-width.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/import-platforms.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/import-platforms.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/mogg-import-unfused-execute-errors.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/mogg-import-unfused-execute-errors.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/test-kernel-registrations.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/test-kernel-registrations.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/validate-builtin-kernel-registry.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/validate-builtin-kernel-registry.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/validate-kernel-registry.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/validate-kernel-registry.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/canonicalize.mlir](GraphCompiler/test/mo-opt/MOGGDialect/canonicalize.mlir)
- [GraphCompiler/test/mo-opt/RMODialect/reshape.mlir](GraphCompiler/test/mo-opt/RMODialect/reshape.mlir)
- [Kernels/lib/max_license/MojoString/mojo_string_c_api.mojo](Kernels/lib/max_license/MojoString/mojo_string_c_api.mojo)
- [MLRT/docs/Driver/DeviceArchitecture.md](MLRT/docs/Driver/DeviceArchitecture.md)
- [MLRT/docs/Driver/DeviceContextDebugging.md](MLRT/docs/Driver/DeviceContextDebugging.md)
- [MLRT/docs/Driver/DeviceContextUsage.md](MLRT/docs/Driver/DeviceContextUsage.md)
- [MLRT/docs/Driver/MemoryManagerOverview.md](MLRT/docs/Driver/MemoryManagerOverview.md)
- [MLRT/docs/Driver/MemoryManagerTestPlan.md](MLRT/docs/Driver/MemoryManagerTestPlan.md)
- [MLRT/docs/GraphRT/DefiningPrimitives.md](MLRT/docs/GraphRT/DefiningPrimitives.md)
- [MLRT/docs/GraphRT/KeyConceptsInGraphRT.md](MLRT/docs/GraphRT/KeyConceptsInGraphRT.md)
- [MLRT/docs/GraphRT/ModularExecutorFormat.md](MLRT/docs/GraphRT/ModularExecutorFormat.md)
- [MLRT/docs/GraphRT/README.md](MLRT/docs/GraphRT/README.md)
- [MLRT/include/MLRT/GraphRT/MEF/MEFEncoding.h](MLRT/include/MLRT/GraphRT/MEF/MEFEncoding.h)
- [MLRT/unittests/Driver/GraphCaptureMultiDeviceTest.cpp](MLRT/unittests/Driver/GraphCaptureMultiDeviceTest.cpp)
- [MLRT/unittests/Driver/GraphCaptureTest.cpp](MLRT/unittests/Driver/GraphCaptureTest.cpp)
- [Mojo/test/mojo-integration/max_license/unified_closures_device_passable.mojo](Mojo/test/mojo-integration/max_license/unified_closures_device_passable.mojo)
- [max/kernels/src/graph_compiler/extensibility/decorators.mojo](max/kernels/src/graph_compiler/extensibility/decorators.mojo)
- [max/lib/max_license/BUILD.bazel](max/lib/max_license/BUILD.bazel)
- [max/lib/max_license/libmax_exports.bzl](max/lib/max_license/libmax_exports.bzl)
- [max/python/max/_core/max_license/include/_core/Engine/DebugConfig.h](max/python/max/_core/max_license/include/_core/Engine/DebugConfig.h)
- [max/python/max/_core/max_license/include/_core/Engine/InferenceSession.h](max/python/max/_core/max_license/include/_core/Engine/InferenceSession.h)
- [max/python/max/_core/max_license/lib/Engine/DebugConfig.cpp](max/python/max/_core/max_license/lib/Engine/DebugConfig.cpp)
- [max/python/max/_core/max_license/lib/Engine/InferenceSession.cpp](max/python/max/_core/max_license/lib/Engine/InferenceSession.cpp)
- [max/python/max/_core/max_license/modules/engine.cpp](max/python/max/_core/max_license/modules/engine.cpp)
- [max/tests/integration/graph/_mega_ffn_graphs.py](max/tests/integration/graph/_mega_ffn_graphs.py)
- [max/tests/integration/graph/test_mega_ffn_nvfp4_fusion_gpu.py](max/tests/integration/graph/test_mega_ffn_nvfp4_fusion_gpu.py)
- [max/tests/integration/graph/test_mega_ffn_nvfp4_fusion_ir.py](max/tests/integration/graph/test_mega_ffn_nvfp4_fusion_ir.py)
- [max/tests/tests/engine/test_compile_only_model.py](max/tests/tests/engine/test_compile_only_model.py)

</details>



## Purpose and Scope

The C++/MLIR graph compiler, located under `GraphCompiler/`, forms the core lowering and optimization infrastructure of the MAX AI inference platform. It transforms high-level graph representations into optimized multi-device hardware execution structures. The compiler manages a multi-level MLIR dialect stack (`MO`, `MAP`, `MOGG`, `MOSH`, `MGP`, `RMO`), performs kernel fusion and outlining, queries the Mojo kernel registry via `@extensibility.register` package imports, synthesizes device graphs, and emits models into Modular Executable Format (MEF) bundles executable by `MLRT` (`MLRT/GraphRT/MEFExecutor`) [GraphCompiler/lib/GraphCompiler.cpp:61-67]().

```mermaid
graph TD
  MOD["MO::MODialect"] -->|MOToMAP| MAPD["MAP::MAPDialect"]
  MAPD -->|MAPToMOGG| MOGGD["MOGG::MOGGDialect"]
  MOGGD -->|MOGGToMGP| MGPD["MGP::MGPDialect"]
  MGPD -->|MLIRToMEF| MEFE["MEFExecutor"]
```
Sources: [GraphCompiler/lib/GraphCompiler.cpp:61-67]()

---

## 1. MLIR Dialect Stack (`MO`, `MAP`, `MOGG`, `MOSH`, `MGP`, `RMO`)

The graph compiler relies on a layered hierarchy of MLIR dialects, each addressing a specific abstraction level during graph lowering:

*   **`MO` Dialect (`GraphCompiler/include/GraphCompiler/MODialect/`)**: The top-level tensor and operator dialect. It defines abstract tensor computations (`!mo.tensor`, `!mo.buffer`), shape constraints, device references via `MO_HasDeviceInterface`, and composite operators like `MOComposite_ReduceRMSNormRoPEOp` [GraphCompiler/include/GraphCompiler/MODialect/MOOps.td:41-88](), [GraphCompiler/include/GraphCompiler/MODialect/MOCompositeOps.td:128-172]().
*   **`MAP` Dialect (`GraphCompiler/include/GraphCompiler/MAPDialect/`)**: The mid-level iteration and loop-nest dialect. It models explicit loops, elementwise routines (`map.iter.elementwise`), opaque kernels (`map.iter.opaque`), and point-level loads/stores (`map.load`, `map.store`) [GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOps.td:50-100]().
*   **`MOGG` Dialect (`GraphCompiler/include/GraphCompiler/MOGGDialect/`)**: The kernel abstraction and fusion dialect. It represents outlined routines (`mogg.routine`), kernel calls (`mogg.call`), shapes (`mogg.shape`), and runtime error handling [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td:79-197]().
*   **`MOSH` Dialect**: Shape attributes and symbolic dimension management (`mosh.shape`), used extensively across lowering passes to track dynamic dimensions [GraphCompiler/lib/MAPDialect/Dialect/MAPOpsLowerableToMOGG.cpp:48-76]().
*   **`MGP` Dialect (`GraphCompiler/include/GraphCompiler/MGPDialect/`)**: The device-graph synthesis dialect. It manages device placement, multi-device communication, and execution stubs.
*   **`RMO` Dialect**: Low-level reshaping and memory layout transformations [GraphCompiler/lib/GraphCompiler.cpp:61-67]().

Sources: [GraphCompiler/lib/GraphCompiler.cpp:61-67](), [GraphCompiler/include/GraphCompiler/MODialect/MOOps.td:41-88](), [GraphCompiler/include/GraphCompiler/MODialect/MOCompositeOps.td:128-172](), [GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOps.td:50-100](), [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td:79-197](), [GraphCompiler/lib/MAPDialect/Dialect/MAPOpsLowerableToMOGG.cpp:48-76]()

---

## 2. Lowering Pipelines (`MOToMAP`, `MAPToMOGG`, `MOGGToMGP`)

The transformation of an input model graph into executable primitives proceeds through structured lowering pipelines registered in `GraphCompiler/lib/GraphCompiler.cpp`:

1.  **`MOToMAP` (`GraphCompiler/lib/Conversion/MOToMAP/MOToMAP.cpp`)**: Lowers high-level `mo` operations into `map` iteration primitives. Elementwise operations are translated into `map.iter.elementwise` loops containing explicit `map.load` and `map.store` operations. Opaque operations with registered Mojo kernels become `map.iter.opaque` blocks wrapping `map.call.opaque` [GraphCompiler/lib/GraphCompiler.cpp:18-18]().
2.  **`MAPToMOGG` (`GraphCompiler/lib/Conversion/MAPToMOGG/`)**: Converts mapped regions and shape functions (e.g., converting `MO::InvokeShapeFuncOp` to `MOGG::RoutineOp` wrapping `mogg.call.shape` using `MAPToMOGGState`) [GraphCompiler/lib/MAPDialect/Dialect/MAPOpsLowerableToMOGG.cpp:128-158]().
3.  **`MOGGToMGP` (`GraphCompiler/lib/Conversion/MOGGToMGP/`)**: Lowers MOGG routines and fused operations into MGP device-graph structures, preparing them for final JIT compilation and MEF emission [GraphCompiler/lib/GraphCompiler.cpp:75-84]().

```mermaid
graph TD
  MOOp["MO::InvokeShapeFuncOp"] -->|lowerInvokeShapeFuncToMOGG| State["MAPToMOGGState"]
  State -->|buildShape| MoggShape["MOGG::ShapeCreateOp"]
  State -->|create| MoggRoutine["MOGG::RoutineOp"]
  MoggRoutine --> MoggCall["mogg.call.shape"]
```
Sources: [GraphCompiler/lib/GraphCompiler.cpp:18-84](), [GraphCompiler/lib/MAPDialect/Dialect/MAPOpsLowerableToMOGG.cpp:128-158]()

---

## 3. Mojo Kernel Registry and Package Import

The graph compiler bridges MLIR graph representations with Mojo kernel implementations via the `MojoRegistry` and package import mechanism.

*   **`MojoRegistry`**: Discovers and indexes Mojo kernel modules (such as `builtin_kernels` and `builtin_primitives`) defined with decorators like `@extensibility.register` [GraphCompiler/include/GraphCompiler/MOGGDialect/Support/MojoIdentifiers.h:139-142]().
*   **`ParameterInference` and `OperandInference`**: Shared helper libraries that extract KGEN parameter dictionaries and operand mappings from MO operations to instantiate Mojo kernel generic arguments [GraphCompiler/lib/MAPDialect/Dialect/MAPOpsLowerableToMOGG.cpp:19-20]().
*   **Identifiers Catalog (`MojoIdentifiers.h`)**: Centralizes all Mojo struct names, free functions, and attribute keys (`kOpaqueTypeMappingAttrName`, `kFnRegister`, `kPackageExtensibility`) used during code emission and lowering [GraphCompiler/include/GraphCompiler/MOGGDialect/Support/MojoIdentifiers.h:57-101]().

Sources: [GraphCompiler/include/GraphCompiler/MOGGDialect/Support/MojoIdentifiers.h:57-142](), [GraphCompiler/lib/MAPDialect/Dialect/MAPOpsLowerableToMOGG.cpp:19-20]()

---

## 4. Kernel Fusion, Outlining, and Optimization Passes

Kernel optimization within `GraphCompiler/` relies on several key analysis and transformation passes:

*   **`PackParamCache`**: Caches mapping between tensor types and KGEN parameter dictionaries during matrix multiplication packing transformations (`GraphCompiler/lib/MODialect/Patterns/Fusion.cpp:49-65`) [GraphCompiler/lib/MODialect/Patterns/Fusion.cpp:49-65]().
*   **Outline Routines (`OutlineStructuredKernelBodies`)**: Outlines fused compute regions into standalone symbol-table functions (`mogg.func`), assigning mangled names via `getFuncName` [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:64-70]().
*   **Cleanup Passes**: Standard MLIR canonicalization, Common Subexpression Elimination (`mlir::createCSEPass`), and constant folding (`MO::ConstantFoldPass`) execute iteratively during JIT pipeline stages [GraphCompiler/lib/GraphCompiler.cpp:26-84]().

Sources: [GraphCompiler/lib/MODialect/Patterns/Fusion.cpp:49-65](), [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:64-70](), [GraphCompiler/lib/GraphCompiler.cpp:26-84]()

---

## 5. Device-Graph Synthesis and Model Emission (`MGP` and `MEF`)

Once optimization and lowering passes complete, the graph compiler prepares execution artifacts:

*   **Device-Graph Synthesis (`MGP`)**: Passes organize operations into targeted device graphs (`mgp.device_graph`), ensuring proper ordering and asynchronous stream synchronization [GraphCompiler/lib/GraphCompiler.cpp:75-84]().
*   **MEF Emission (`MLIRToMEF`)**: The finalized MLIR module is translated into Modular Executable Format (`MEF`), a serialized container format consumed by the `MLRT` runtime execution engine (`MLRT/GraphRT/MLIRToMEF.h`) [GraphCompiler/lib/GraphCompiler.cpp:37-37]().

Sources: [GraphCompiler/lib/GraphCompiler.cpp:37-84]()

---

## 6. Tooling and Test Infrastructure (`mo-opt`, `lit`)

*   **`mo-opt`**: The primary diagnostic and testing tool for the graph compiler, analogous to `mlir-opt`. It registers all graph compiler dialects and pass pipelines, enabling direct invocation of passes on MLIR input files [GraphCompiler/test/integration/cpu/BUILD.bazel:30-47]().
*   **Test Suites & Kernels**: Integration tests and LIT (LLVM Integrated Tester) suites reside under `GraphCompiler/test/`, using test kernels defined in `GraphCompiler/test/kernels/testing_kernels.mojo` to validate dialect verification, parameter inference, and execution pipelines [GraphCompiler/test/integration/cpu/BUILD.bazel:21-77](), [GraphCompiler/test/kernels/testing_kernels.mojo:1-25]().

Sources: [GraphCompiler/test/integration/cpu/BUILD.bazel:21-77](), [GraphCompiler/test/kernels/testing_kernels.mojo:1-25]()

---

# Page: MLRT Runtime and Device Driver Layer

# MLRT Runtime and Device Driver Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MLRT/BUILD.bazel](MLRT/BUILD.bazel)
- [MLRT/include/MLRT/Driver/CAPI/DriverCAPI.h](MLRT/include/MLRT/Driver/CAPI/DriverCAPI.h)
- [MLRT/include/MLRT/Driver/DeviceContext/DeviceContext.h](MLRT/include/MLRT/Driver/DeviceContext/DeviceContext.h)
- [MLRT/include/MLRT/Driver/DeviceContext/DeviceGraphBuilder.h](MLRT/include/MLRT/Driver/DeviceContext/DeviceGraphBuilder.h)
- [MLRT/lib/Driver/CAPI/DriverCAPI.cpp](MLRT/lib/Driver/CAPI/DriverCAPI.cpp)
- [MLRT/lib/Driver/DeviceContext/CPU/CpuDeviceContext.cpp](MLRT/lib/Driver/DeviceContext/CPU/CpuDeviceContext.cpp)
- [MLRT/lib/Driver/DeviceContext/CUDA/CUDACompilationDevice.cpp](MLRT/lib/Driver/DeviceContext/CUDA/CUDACompilationDevice.cpp)
- [MLRT/lib/Driver/DeviceContext/CUDA/CUDACompilationDriver.cpp](MLRT/lib/Driver/DeviceContext/CUDA/CUDACompilationDriver.cpp)
- [MLRT/lib/Driver/DeviceContext/CUDA/CUDACompilationDriver.h](MLRT/lib/Driver/DeviceContext/CUDA/CUDACompilationDriver.h)
- [MLRT/lib/Driver/DeviceContext/CUDA/CUDADeviceContext.cpp](MLRT/lib/Driver/DeviceContext/CUDA/CUDADeviceContext.cpp)
- [MLRT/lib/Driver/DeviceContext/CUDA/CUDADeviceContext.h](MLRT/lib/Driver/DeviceContext/CUDA/CUDADeviceContext.h)
- [MLRT/lib/Driver/DeviceContext/CUDA/CUDADeviceGraphBuilder.cpp](MLRT/lib/Driver/DeviceContext/CUDA/CUDADeviceGraphBuilder.cpp)
- [MLRT/lib/Driver/DeviceContext/CUDA/CUDADeviceGraphBuilder.h](MLRT/lib/Driver/DeviceContext/CUDA/CUDADeviceGraphBuilder.h)
- [MLRT/lib/Driver/DeviceContext/CUDA/CUDADriver.cpp](MLRT/lib/Driver/DeviceContext/CUDA/CUDADriver.cpp)
- [MLRT/lib/Driver/DeviceContext/CUDA/CUDADriver.h](MLRT/lib/Driver/DeviceContext/CUDA/CUDADriver.h)
- [MLRT/lib/Driver/DeviceContext/CUDA/CUDADriver.inc](MLRT/lib/Driver/DeviceContext/CUDA/CUDADriver.inc)
- [MLRT/lib/Driver/DeviceContext/CUDA/NVML.cpp](MLRT/lib/Driver/DeviceContext/CUDA/NVML.cpp)
- [MLRT/lib/Driver/DeviceContext/CUDA/NVML.h](MLRT/lib/Driver/DeviceContext/CUDA/NVML.h)
- [MLRT/lib/Driver/DeviceContext/CUDA/NVML.inc](MLRT/lib/Driver/DeviceContext/CUDA/NVML.inc)
- [MLRT/lib/Driver/DeviceContext/DeviceContext.cpp](MLRT/lib/Driver/DeviceContext/DeviceContext.cpp)
- [MLRT/lib/Driver/DeviceContext/DeviceGraphBuilder.cpp](MLRT/lib/Driver/DeviceContext/DeviceGraphBuilder.cpp)
- [MLRT/lib/Driver/DeviceContext/HIP/HIPCompilationDevice.cpp](MLRT/lib/Driver/DeviceContext/HIP/HIPCompilationDevice.cpp)
- [MLRT/lib/Driver/DeviceContext/HIP/HIPDeviceContext.cpp](MLRT/lib/Driver/DeviceContext/HIP/HIPDeviceContext.cpp)
- [MLRT/lib/Driver/DeviceContext/HIP/HIPDeviceContext.h](MLRT/lib/Driver/DeviceContext/HIP/HIPDeviceContext.h)
- [MLRT/lib/Driver/DeviceContext/HIP/HIPDeviceGraphBuilder.cpp](MLRT/lib/Driver/DeviceContext/HIP/HIPDeviceGraphBuilder.cpp)
- [MLRT/lib/Driver/DeviceContext/HIP/HIPDeviceGraphBuilder.h](MLRT/lib/Driver/DeviceContext/HIP/HIPDeviceGraphBuilder.h)
- [MLRT/lib/Driver/DeviceContext/HIP/HIPDriver.cpp](MLRT/lib/Driver/DeviceContext/HIP/HIPDriver.cpp)
- [MLRT/lib/Driver/DeviceContext/HIP/HIPDriver.h](MLRT/lib/Driver/DeviceContext/HIP/HIPDriver.h)
- [MLRT/lib/Driver/DeviceContext/HIP/HIPDriver.inc](MLRT/lib/Driver/DeviceContext/HIP/HIPDriver.inc)
- [MLRT/lib/Driver/DeviceContext/MemoryManager.cpp](MLRT/lib/Driver/DeviceContext/MemoryManager.cpp)
- [MLRT/lib/Driver/DeviceContext/MemoryManager.h](MLRT/lib/Driver/DeviceContext/MemoryManager.h)
- [MLRT/lib/Driver/DeviceContext/Metal/MetalDeviceContext.cpp](MLRT/lib/Driver/DeviceContext/Metal/MetalDeviceContext.cpp)
- [MLRT/lib/Driver/DeviceContext/Metal/MetalDeviceContext.h](MLRT/lib/Driver/DeviceContext/Metal/MetalDeviceContext.h)
- [MLRT/lib/Driver/DeviceContext/MojoBindings.cpp](MLRT/lib/Driver/DeviceContext/MojoBindings.cpp)
- [MLRT/lib/Driver/DeviceContext/Virtual/VirtualDeviceContext.cpp](MLRT/lib/Driver/DeviceContext/Virtual/VirtualDeviceContext.cpp)
- [MLRT/lib/Driver/DeviceContext/Virtual/VirtualDeviceContext.h](MLRT/lib/Driver/DeviceContext/Virtual/VirtualDeviceContext.h)
- [MLRT/test/Driver/HAL/BUILD.bazel](MLRT/test/Driver/HAL/BUILD.bazel)
- [MLRT/test/Driver/HAL/mock_plugin.c](MLRT/test/Driver/HAL/mock_plugin.c)
- [MLRT/test/Driver/HAL/test_e2e_driver.mojo](MLRT/test/Driver/HAL/test_e2e_driver.mojo)
- [MLRT/test/Driver/HAL/test_hal_driver.mojo](MLRT/test/Driver/HAL/test_hal_driver.mojo)
- [MLRT/test/Driver/HAL/test_hal_function_cache.mojo](MLRT/test/Driver/HAL/test_hal_function_cache.mojo)
- [MLRT/test/Driver/HAL/test_hal_mock.mojo](MLRT/test/Driver/HAL/test_hal_mock.mojo)
- [MLRT/test/Driver/HAL/test_hal_ops.mojo](MLRT/test/Driver/HAL/test_hal_ops.mojo)
- [MLRT/test/Driver/HAL/test_python_hal.py](MLRT/test/Driver/HAL/test_python_hal.py)
- [MLRT/test/Driver/HAL/vec_add.mojo](MLRT/test/Driver/HAL/vec_add.mojo)
- [MLRT/unittests/Driver/BUILD.bazel](MLRT/unittests/Driver/BUILD.bazel)
- [MLRT/unittests/Driver/CAPITest.cpp](MLRT/unittests/Driver/CAPITest.cpp)
- [MLRT/unittests/Driver/CUDADeviceContextTest.cpp](MLRT/unittests/Driver/CUDADeviceContextTest.cpp)
- [MLRT/unittests/Driver/DeviceGraphBuilderTest.cpp](MLRT/unittests/Driver/DeviceGraphBuilderTest.cpp)
- [MLRT/unittests/Driver/DriverCAPIHeaderCheck.c](MLRT/unittests/Driver/DriverCAPIHeaderCheck.c)
- [MLRT/unittests/Driver/GPUMemoryManagerFallthroughTest.cpp](MLRT/unittests/Driver/GPUMemoryManagerFallthroughTest.cpp)
- [MLRT/unittests/Driver/GPUMemoryManagerTest.cpp](MLRT/unittests/Driver/GPUMemoryManagerTest.cpp)
- [MLRT/unittests/Driver/HALPluginAPITest.cpp](MLRT/unittests/Driver/HALPluginAPITest.cpp)
- [MLRT/unittests/Driver/HALVirtualDeviceTest.cpp](MLRT/unittests/Driver/HALVirtualDeviceTest.cpp)
- [MLRT/unittests/Driver/MemoryManagerChunkGrowthTest.cpp](MLRT/unittests/Driver/MemoryManagerChunkGrowthTest.cpp)
- [MLRT/unittests/Driver/MemoryManagerTest.cpp](MLRT/unittests/Driver/MemoryManagerTest.cpp)
- [MLRT/unittests/Driver/MemoryManagerVMMTest.cpp](MLRT/unittests/Driver/MemoryManagerVMMTest.cpp)
- [MLRT/unittests/Driver/MetalDeviceContextTest.cpp](MLRT/unittests/Driver/MetalDeviceContextTest.cpp)
- [MLRT/unittests/Driver/MultiGPUDeviceTest.cpp](MLRT/unittests/Driver/MultiGPUDeviceTest.cpp)
- [MLRT/unittests/Driver/VirtualDeviceContextTest.cpp](MLRT/unittests/Driver/VirtualDeviceContextTest.cpp)
- [SDK/BUILD.bazel](SDK/BUILD.bazel)
- [SDK/include/HAL/M_driver_context.h](SDK/include/HAL/M_driver_context.h)
- [SDK/include/HAL/M_driver_hal_symbols.inc](SDK/include/HAL/M_driver_hal_symbols.inc)
- [SDK/include/HAL/M_driver_memory.h](SDK/include/HAL/M_driver_memory.h)
- [SDK/include/HAL/M_driver_queue.h](SDK/include/HAL/M_driver_queue.h)
- [Target/BUILD.bazel](Target/BUILD.bazel)
- [Target/lib/CPU/Memory.cpp](Target/lib/CPU/Memory.cpp)
- [Target/lib/CUDA/Context.cpp](Target/lib/CUDA/Context.cpp)
- [Target/lib/CUDA/Context.h](Target/lib/CUDA/Context.h)
- [Target/lib/CUDA/M_driver_memory.cpp](Target/lib/CUDA/M_driver_memory.cpp)
- [Target/lib/CUDA/M_driver_queue.cpp](Target/lib/CUDA/M_driver_queue.cpp)
- [Target/lib/CUDA/Queue.cpp](Target/lib/CUDA/Queue.cpp)
- [Target/lib/CUDA/Queue.h](Target/lib/CUDA/Queue.h)
- [Target/lib/HIP/Context.cpp](Target/lib/HIP/Context.cpp)
- [Target/lib/HIP/Context.h](Target/lib/HIP/Context.h)
- [Target/lib/HIP/HIPApi.h](Target/lib/HIP/HIPApi.h)
- [Target/lib/HIP/M_driver_memory.cpp](Target/lib/HIP/M_driver_memory.cpp)
- [Target/lib/HIP/M_driver_queue.cpp](Target/lib/HIP/M_driver_queue.cpp)
- [Target/lib/HIP/Queue.cpp](Target/lib/HIP/Queue.cpp)
- [Target/lib/HIP/Queue.h](Target/lib/HIP/Queue.h)
- [Target/lib/Metal/Context.cpp](Target/lib/Metal/Context.cpp)
- [Target/lib/Metal/Context.h](Target/lib/Metal/Context.h)
- [Target/lib/Metal/Memory.cpp](Target/lib/Metal/Memory.cpp)
- [Target/lib/Metal/Memory.h](Target/lib/Metal/Memory.h)
- [Target/lib/Metal/Queue.cpp](Target/lib/Metal/Queue.cpp)
- [Target/lib/Metal/Queue.h](Target/lib/Metal/Queue.h)
- [Target/test/MetalPluginTest.cpp](Target/test/MetalPluginTest.cpp)
- [Target/test/PluginTest.cpp](Target/test/PluginTest.cpp)
- [max/mojo/max/_driver/AGENTS.md](max/mojo/max/_driver/AGENTS.md)
- [max/mojo/max/_driver/CLAUDE.md](max/mojo/max/_driver/CLAUDE.md)
- [max/mojo/max/_driver/__init__.mojo](max/mojo/max/_driver/__init__.mojo)
- [max/mojo/max/_driver/max_license/README.md](max/mojo/max/_driver/max_license/README.md)
- [max/mojo/max/_driver/max_license/device_context_hal/_device_context_hal_extras.mojo](max/mojo/max/_driver/max_license/device_context_hal/_device_context_hal_extras.mojo)
- [max/mojo/max/_driver/max_license/hal/__init__.mojo](max/mojo/max/_driver/max_license/hal/__init__.mojo)
- [max/mojo/max/_driver/max_license/hal/_plugin/__init__.mojo](max/mojo/max/_driver/max_license/hal/_plugin/__init__.mojo)
- [max/mojo/max/_driver/max_license/hal/_plugin/_trait.mojo](max/mojo/max/_driver/max_license/hal/_plugin/_trait.mojo)
- [max/mojo/max/_driver/max_license/hal/buffer.mojo](max/mojo/max/_driver/max_license/hal/buffer.mojo)
- [max/mojo/max/_driver/max_license/hal/context.mojo](max/mojo/max/_driver/max_license/hal/context.mojo)
- [max/mojo/max/_driver/max_license/hal/device.mojo](max/mojo/max/_driver/max_license/hal/device.mojo)
- [max/mojo/max/_driver/max_license/hal/driver.mojo](max/mojo/max/_driver/max_license/hal/driver.mojo)
- [max/mojo/max/_driver/max_license/hal/extensions/completion_flag.mojo](max/mojo/max/_driver/max_license/hal/extensions/completion_flag.mojo)
- [max/mojo/max/_driver/max_license/hal/extensions/cuda.mojo](max/mojo/max/_driver/max_license/hal/extensions/cuda.mojo)
- [max/mojo/max/_driver/max_license/hal/extensions/hip.mojo](max/mojo/max/_driver/max_license/hal/extensions/hip.mojo)
- [max/mojo/max/_driver/max_license/hal/extensions/metal.mojo](max/mojo/max/_driver/max_license/hal/extensions/metal.mojo)
- [max/mojo/max/_driver/max_license/hal/extensions/peer_access.mojo](max/mojo/max/_driver/max_license/hal/extensions/peer_access.mojo)
- [max/mojo/max/_driver/max_license/hal/extensions/traits.mojo](max/mojo/max/_driver/max_license/hal/extensions/traits.mojo)
- [max/mojo/max/_driver/max_license/hal/host.mojo](max/mojo/max/_driver/max_license/hal/host.mojo)
- [max/mojo/max/_driver/max_license/hal/plugin.mojo](max/mojo/max/_driver/max_license/hal/plugin.mojo)
- [max/mojo/max/_driver/max_license/hal/plugins/__init__.mojo](max/mojo/max/_driver/max_license/hal/plugins/__init__.mojo)
- [max/mojo/max/_driver/max_license/hal/queue.mojo](max/mojo/max/_driver/max_license/hal/queue.mojo)
- [max/mojo/max/_driver/max_license/hal/stream.mojo](max/mojo/max/_driver/max_license/hal/stream.mojo)
- [max/mojo/max/gpu/host/_legacy/dim.mojo](max/mojo/max/gpu/host/_legacy/dim.mojo)
- [max/python/docs/driver.rst](max/python/docs/driver.rst)
- [max/python/max/_core/driver.pyi](max/python/max/_core/driver.pyi)
- [max/python/max/_core/max_license/include/_core/Driver/Buffer.h](max/python/max/_core/max_license/include/_core/Driver/Buffer.h)
- [max/python/max/_core/max_license/include/_core/Driver/Device.h](max/python/max/_core/max_license/include/_core/Driver/Device.h)
- [max/python/max/_core/max_license/lib/Driver/Buffer.cpp](max/python/max/_core/max_license/lib/Driver/Buffer.cpp)
- [max/python/max/_core/max_license/lib/Driver/Device.cpp](max/python/max/_core/max_license/lib/Driver/Device.cpp)
- [max/python/max/_core/max_license/modules/driver.cpp](max/python/max/_core/max_license/modules/driver.cpp)
- [max/python/max/driver/__init__.py](max/python/max/driver/__init__.py)
- [max/python/max/driver/buffer.py](max/python/max/driver/buffer.py)
- [max/tests/tests/driver/BUILD.bazel](max/tests/tests/driver/BUILD.bazel)
- [max/tests/tests/driver/accelerator_tests/test_buffer.py](max/tests/tests/driver/accelerator_tests/test_buffer.py)
- [max/tests/tests/driver/accelerator_tests/test_symmetric_pool.py](max/tests/tests/driver/accelerator_tests/test_symmetric_pool.py)
- [max/tests/tests/driver/test_buffer.py](max/tests/tests/driver/test_buffer.py)
- [max/tests/tests/driver/test_host_func.py](max/tests/tests/driver/test_host_func.py)
- [max/tests/tests/serve/scheduler/test_overlap_gpu.py](max/tests/tests/serve/scheduler/test_overlap_gpu.py)

</details>



This page documents the MLRT (Modular Machine Learning Runtime) C++ runtime architecture, device abstraction layer (`SDK/` and `MLRT/lib/Driver/`), memory management systems, Mojo FFI bindings, the HAL plugin ABI, and GraphRT/MEF execution models.

---

## 1. DeviceContext Hardware Abstraction Layer & Vendor Backends

The MLRT driver layer provides a unified C++ abstraction over heterogeneous hardware accelerators and host CPU execution contexts. At its core are the `M::Driver::Device` and `M::Driver::DeviceContext` classes, which virtualize physical hardware operations such as buffer allocation, asynchronous streams, events, and kernel launches across backends like CUDA, HIP, Metal, CPU, and Virtual devices.

### Class Hierarchy and Interfaces
* `M::Driver::Device`: Defined in `[MLRT/include/MLRT/Driver/DeviceContext/DeviceContext.h:145-211]()`, this base class represents a physical or logical device, exposing attributes, memory information, and driver versions.
* `M::Driver::CUDADevice`: Declared in `[MLRT/lib/Driver/DeviceContext/CUDA/CUDADeviceContext.h:60-174]()`, this class implements NVIDIA GPU support via driver APIs.
* `M::Driver::MetalDevice`: Declared in `[MLRT/lib/Driver/DeviceContext/Metal/MetalDeviceContext.h:55-156]()`, this class implements Apple Silicon GPU support via Metal.
* `M::Driver::DeviceContextScope`: Declared in `[MLRT/include/MLRT/Driver/DeviceContext/DeviceContext.h:132-143]()`, this RAII helper manages thread-local driver context binding.

```mermaid
graph TD
    Device[Device] -->|C++ Inheritance| CUDADevice[CUDADevice]
    Device -->|C++ Inheritance| HIPDevice[HIPDevice]
    Device -->|C++ Inheritance| MetalDevice[MetalDevice]
    Device -->|C++ Inheritance| CpuDevice[CpuDevice]
    Device -->|C++ Inheritance| VirtualDevice[VirtualDevice]

    DeviceContext[DeviceContext] -->|Manages state for| Device
    CUDAContextScope[CUDAContextScope] -->|Binds CUcontext| CUDADevice
    
    subgraph Code_Entity_Space ["Code Entity Space"]
        CUDADevice -.->|Defined in| CUDADeviceContextH["CUDADeviceContext.h"]
        MetalDevice -.->|Defined in| MetalDeviceContextH["MetalDeviceContext.h"]
        DeviceContext -.->|Defined in| DeviceContextH["DeviceContext.h"]
    end
```
Sources: `[MLRT/include/MLRT/Driver/DeviceContext/DeviceContext.h:132-211](), [MLRT/lib/Driver/DeviceContext/CUDA/CUDADeviceContext.h:60-174](), [MLRT/lib/Driver/DeviceContext/Metal/MetalDeviceContext.h:55-156]()`

---

## 2. Memory Management, Chunks, and VMM Arenas

Memory allocation for device buffers and host staging areas is centralized in `M::Driver::MemoryManager` `[MLRT/lib/Driver/DeviceContext/MemoryManager.cpp:71-180]()`. The memory manager coordinates both classic freelist allocators and modern Virtual Memory Management (VMM) arenas.

### Memory Structures
* `MemoryManager::Chunk`: Declared in `[MLRT/lib/Driver/DeviceContext/MemoryManager.cpp:72-108]()`, a `Chunk` manages a contiguous block of virtual or physical device memory, maintaining a linked list of descriptors (`MemoryManager::Desc`) representing allocated and free sub-regions.
* `MemoryManager::Desc`: Declared in `[MLRT/lib/Driver/DeviceContext/MemoryManager.cpp:115-189]`, descriptors are maintained out-of-line from the allocated blocks so they can be accessed by the host while memory resides on the device.
* VMM Backing: On NVIDIA and supported platforms, `vmmBacked_` grants lazy physical mapping over reserved virtual address spaces using granule allocations.

```mermaid
graph TD
    MemoryManager[MemoryManager] -->|Manages list of| Chunk[Chunk]
    Chunk -->|Contains Descriptors| Desc[Desc]
    Chunk -->|VMM Granules| Granules[vmmHandles_]
    
    subgraph Code_Entity_Space ["Code Entity Space"]
        MemoryManager -.->|Implemented in| MemoryManagerCpp["MemoryManager.cpp"]
        Chunk -.->|Defined in| MemoryManagerHeader["MemoryManager.h"]
    end
```
Sources: `[MLRT/lib/Driver/DeviceContext/MemoryManager.cpp:71-189]()`

---

## 3. Mojo FFI Bindings (`AsyncRT_*`) & Runtime Integration

Mojo interactively interfaces with the C++ MLRT runtime through exported C FFI entrypoints prefixed with `AsyncRT_`. These functions allow Mojo code to construct device contexts, manage retain/release lifecycle semantics, and dispatch asynchronous operations.

### Key FFI Functions
* `AsyncRT_DeviceContext_create`: Implemented in `[MLRT/lib/Driver/DeviceContext/MojoBindings.cpp:93-97]()`, instantiates a backend-specific device context for a given device kind and ID.
* `AsyncRT_DeviceContext_retain` / `AsyncRT_DeviceContext_release`: Implemented in `[MLRT/lib/Driver/DeviceContext/MojoBindings.cpp:99-112]()`, reference-counted handle maintenance.
* `AsyncRT_DeviceContextScope_create`: Implemented in `[MLRT/lib/Driver/DeviceContext/MojoBindings.cpp:137-146]()`, RAII scope management for thread-local driver context binding.

```mermaid
sequenceDiagram
    participant Mojo as MojoRuntime
    participant FFI as MojoBindings.cpp
    participant DC as DeviceContext

    Mojo->>FFI: AsyncRT_DeviceContext_create(&result, "cuda", 0)
    FFI->>DC: DeviceContext::create("cuda", 0)
    DC-->>FFI: ErrorOr<DeviceContextRef>
    FFI-->>Mojo: Returns status pointer & transfers ownership
```
Sources: `[MLRT/lib/Driver/DeviceContext/MojoBindings.cpp:88-146]()`

---

## 4. HAL Plugin ABI and Vendor Driver Plugins

The Hardware Abstraction Layer (HAL) defines a pure C interface under `SDK/include/HAL/` that isolates vendor-specific driver implementations (`Target/`) from core runtime consumers (`MLRT/`).

### Architecture Components
* Headers: `SDK/include/HAL/M_driver_common.h`, `SDK/include/HAL/M_driver_queue.h`, and `M_driver_hal_symbols.inc` define the ABI function pointers and structures.
* Bazel Build: `SDK/BUILD.bazel` packages the `HAL` library with strict tag checks (`clang-tidy-is-c-tu`) to enforce pure C compliance.

```mermaid
graph LR
    Consumers[MLRT / Max Consumers] -->|Depends on HAL Target| HALLib[SDK/include/HAL]
    HALLib -->|Pure C ABI Bindings| TargetPlugins[Target/ Vendor Plugins]
    TargetPlugins -->|CUDA Driver| CUDABackend[libcuda.so]
    TargetPlugins -->|HIP Driver| HIPBackend[libamdhip64.so]
    TargetPlugins -->|Metal Driver| MetalBackend[Metal.framework]
```
Sources: `[SDK/BUILD.bazel:1-27]()`

---

## 5. GraphRT, MEF Execution, and NIXL Transports

High-level graph execution in MLRT is handled via GraphRT and the MEF (Modular Executable Format) dialect stack.

### Subsystems
* **MEF Dialect**: Defined via TableGen in `[MLRT/BUILD.bazel:89-106]()`, `mef` is the execution-format dialect handling non-strict operations, control flow interfaces, and model serialization.
* **GraphRT**: Manages execution scheduling, async stream coordination, and memory reuse optimizations for compiled graphs.
* **NIXL Transport**: Provides cross-node and cross-accelerator transport integration for high-performance distributed tensor movement (e.g., KV cache transfers and expert parallelism).

```mermaid
graph TD
    MEF[MEF Dialect MLIR] -->|Lowers to| GraphRT[GraphRT Execution Engine]
    GraphRT -->|Dispatches via| DeviceContext[DeviceContext Streams]
    DeviceContext -->|Transfers via| NIXL[NIXL Transport Layer]
```
Sources: `[MLRT/BUILD.bazel:86-201]()`

---

# Page: Build System and Dependency Management

# Build System and Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [BUILD.bazel](BUILD.bazel)
- [MODULE.bazel](MODULE.bazel)
- [Mojo/include/Mojo/ToolCommon/PassManagerConfigOptions.h](Mojo/include/Mojo/ToolCommon/PassManagerConfigOptions.h)
- [Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/LLVMIRDowngradePass.h](Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/LLVMIRDowngradePass.h)
- [Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/PointerRewriter.h](Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/PointerRewriter.h)
- [Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/SetFunctionAttributes.h](Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/SetFunctionAttributes.h)
- [Mojo/lib/Compiler/ObjectCompiler/MCLinker.cpp](Mojo/lib/Compiler/ObjectCompiler/MCLinker.cpp)
- [Mojo/lib/Compiler/ObjectCompiler/ObjectCompiler.cpp](Mojo/lib/Compiler/ObjectCompiler/ObjectCompiler.cpp)
- [Mojo/lib/ToolCommon/PassManagerConfigOptions.cpp](Mojo/lib/ToolCommon/PassManagerConfigOptions.cpp)
- [Mojo/tools/kgen-llvm-opt/kgen-llvm-opt.cpp](Mojo/tools/kgen-llvm-opt/kgen-llvm-opt.cpp)
- [Support/include/Support/Profiling/PluginABI.h](Support/include/Support/Profiling/PluginABI.h)
- [Support/include/Support/Profiling/Ranges.h](Support/include/Support/Profiling/Ranges.h)
- [Support/include/Support/TypeID.h](Support/include/Support/TypeID.h)
- [Support/lib/ProfilerHostGlue.cpp](Support/lib/ProfilerHostGlue.cpp)
- [Support/lib/Profiling/Ranges.cpp](Support/lib/Profiling/Ranges.cpp)
- [Support/lib/Profiling/TimeProfiler.cpp](Support/lib/Profiling/TimeProfiler.cpp)
- [Support/lib/TypeID.cpp](Support/lib/TypeID.cpp)
- [bazel/api.bzl](bazel/api.bzl)
- [bazel/common.MODULE.bazel](bazel/common.MODULE.bazel)
- [bazel/config.bzl](bazel/config.bzl)
- [bazel/internal/BUILD.bazel](bazel/internal/BUILD.bazel)
- [bazel/internal/cc-toolchain/args/modular/BUILD.bazel](bazel/internal/cc-toolchain/args/modular/BUILD.bazel)
- [bazel/internal/cc_transition.bzl](bazel/internal/cc_transition.bzl)
- [bazel/internal/modular_versioned_expand_template.bzl](bazel/internal/modular_versioned_expand_template.bzl)
- [bazel/internal/use_aiperf_transition.bzl](bazel/internal/use_aiperf_transition.bzl)
- [bazel/public-patches/dynolog.BUILD](bazel/public-patches/dynolog.BUILD)
- [bazel/public-patches/jemalloc-no-debug.patch](bazel/public-patches/jemalloc-no-debug.patch)
- [bazel/public-patches/jemalloc-no-private-namespace.patch](bazel/public-patches/jemalloc-no-private-namespace.patch)
- [bazel/public-patches/libkineto.BUILD](bazel/public-patches/libkineto.BUILD)
- [bazel/public-patches/libkineto.bzl](bazel/public-patches/libkineto.bzl)
- [bazel/public-patches/llvm-hexagon-qfp-pair-refill.patch](bazel/public-patches/llvm-hexagon-qfp-pair-refill.patch)
- [bazel/public-patches/llvm.MODULE.bazel](bazel/public-patches/llvm.MODULE.bazel)
- [rust_kv/Cargo.lock](rust_kv/Cargo.lock)
- [rust_kv/kv-tier-connector/BUILD.bazel](rust_kv/kv-tier-connector/BUILD.bazel)
- [rust_kv/kv-tier-connector/Cargo.toml](rust_kv/kv-tier-connector/Cargo.toml)
- [rust_kv/kv-tier-connector/src/connector.rs](rust_kv/kv-tier-connector/src/connector.rs)
- [rust_kv/kv-tier-connector/src/disk_tier.rs](rust_kv/kv-tier-connector/src/disk_tier.rs)

</details>



## Purpose and Scope

This page documents the build system architecture and dependency management infrastructure for the Modular repository. It provides a high-level overview of how Bazel, `uv`, and `pycross` work together to provide a hermetic, multi-platform build environment for Mojo and MAX.

- **Bazel build system**: Module configuration via `MODULE.bazel` [MODULE.bazel:1-6], root and internal configurations [BUILD.bazel:1-10], toolchains, and build orchestration wrappers [bazel/internal/BUILD.bazel:194-211].
- **Python dependency resolution**: `uv`-based resolution with multi-platform support, managed via Bazel rules [bazel/internal/BUILD.bazel:59-65].
- **Mojo toolchain**: Compiler distribution and platform-specific packaging registered in `MODULE.bazel` [MODULE.bazel:44-49] and defined in `bazel/internal/BUILD.bazel` [bazel/internal/BUILD.bazel:194-211].
- **Multi-platform support**: Cross-compilation, platform markers, and environment configuration in `BUILD.bazel` [BUILD.bazel:154-176] and `bazel/internal/BUILD.bazel` [bazel/internal/BUILD.bazel:167-186].

For deep technical details, see the following child pages:
- [Python Dependency Management](#4.1) — Python dependency resolution using `uv` and `pycross`, GPU-specific package variants, platform markers, Conda/Pixi integration, and multi-accelerator abstraction via Bazel `select()`.
- [Mojo Toolchain Configuration](#4.2) — Mojo compiler distribution, platform-specific wheels, `mblack` formatter, `module_platlib` packages, Pixi environment setup, and GPU toolchain mapping.
- [CI/CD, Bazel Macros, and Workspace Conventions](#4.3) — Repository-level build/test automation and conventions: GitHub Actions workflows, custom Bazel macros/rules (`api.bzl`, `mojo_library.bzl`, `mojodoc`), `cc-toolchain` config, external patches, linting infrastructure, and CODEOWNERS [.github/CODEOWNERS:1-8], [bazel/api.bzl:1-61].

Sources: [MODULE.bazel:1-6](), [MODULE.bazel:44-49](), [BUILD.bazel:1-10](), [BUILD.bazel:154-176](), [bazel/internal/BUILD.bazel:59-65](), [bazel/internal/BUILD.bazel:167-211](), [.github/CODEOWNERS:1-8](), [bazel/api.bzl:1-61]()

---

## Architecture Overview

The build system uses a multi-stage pipeline to bridge standard Python packaging with Bazel's hermetic execution model. It leverages `uv` for resolution [bazel/internal/BUILD.bazel:59-65] and `rules_pycross` [bazel/common.MODULE.bazel:26] to generate Bazel-consumable targets, while registering toolchains via `MODULE.bazel` [MODULE.bazel:44-49] and custom build targets [bazel/internal/BUILD.bazel:194-211].

Title: "BuildSystemDataFlow"
```mermaid
graph TB
subgraph "SourceDefinition"
    A["pyproject.toml"] -- "defines dependencies" --> B["uv_resolver"]
    C["MODULE.bazel"] -- "Bzlmod config" --> D["BazelEngine"]
end

subgraph "ResolutionLayer"
    B -- "resolves platforms" --> E["rules_pycross"]
    F["bazel/internal/BUILD.bazel"] -- "toolchain wiring" --> D
end

subgraph "BazelIntegration"
    E -- "Generated targets" --> D
end

subgraph "ArtifactSources"
    G["bazel/common.MODULE.bazel"] -. "registers common deps" .-> C
    H["bazel/config.bzl"] -. "configures flags" .-> D
end

D -- "outputs" --> I["CompiledArtifacts"]
```
Sources: [MODULE.bazel:1-55](), [bazel/common.MODULE.bazel:1-34](), [bazel/config.bzl:1-37](), [bazel/internal/BUILD.bazel:59-65]()

---

Title: "CodeEntitySpaceBridgeBuild"
```mermaid
graph LR
subgraph "Code Entity Space"
    MB["MODULE.bazel"]
    BZ["bazel/common.MODULE.bazel"]
    BIB["bazel/internal/BUILD.bazel"]
    API["bazel/api.bzl"]
    CFG["bazel/config.bzl"]
end

MB -->|"includes common"| BZ
BIB -->|"defines mojo_toolchain"| MB
API -->|"exports modular_cc_library"| BIB
CFG -->|"defines MODULAR_CONFIGS"| BIB
```
Sources: [MODULE.bazel:1-10](), [bazel/common.MODULE.bazel:1-5](), [bazel/internal/BUILD.bazel:194-211](), [bazel/api.bzl:1-12](), [bazel/config.bzl:25-37]()

---

## Python Dependency Management

Modular uses `uv` for high-performance dependency resolution, integrated into Bazel via `rules_pycross` and single version overrides. Dependencies are resolved across multiple target platforms and mapped to Bazel targets through custom macros like `requirement()` defined in `bazel/api.bzl` [bazel/api.bzl:37,58] and configured in `bazel/internal/BUILD.bazel` [bazel/internal/BUILD.bazel:59-65].

For details on GPU-specific package variants, platform markers, Conda/Pixi integration, and multi-accelerator abstraction via Bazel `select()`, see [Python Dependency Management](#4.1).

Sources: [bazel/api.bzl:37-58](), [bazel/internal/BUILD.bazel:59-65]()

---

## Mojo Toolchain Configuration

The Mojo toolchain is distributed and configured via `rules_mojo` and registered in `MODULE.bazel` [MODULE.bazel:44-49]. Platform-specific compilation options are managed via `mojo_copts_toolchain` and `mojo_toolchain` targets defined in `bazel/internal/BUILD.bazel` [bazel/internal/BUILD.bazel:165-211].

For details on the Mojo compiler distribution, platform-specific wheels, `mblack` formatter, `module_platlib` packages, Pixi environment setup, and GPU toolchain mapping, see [Mojo Toolchain Configuration](#4.2).

Sources: [MODULE.bazel:44-49](), [bazel/internal/BUILD.bazel:165-211]()

---

## CI/CD, Bazel Macros, and Workspace Conventions

Repository-level build and test automation rely on shared module definitions (`bazel/common.MODULE.bazel`) [bazel/common.MODULE.bazel:1-34], root workspace rules (`MODULE.bazel`) [MODULE.bazel:1-56], custom Bazel macros (`bazel/api.bzl`) [bazel/api.bzl:1-61], and ownership definitions (`.github/CODEOWNERS`) [.github/CODEOWNERS:1-12]. 

For details on GitHub Actions workflows, `bazelrc` defaults, custom Bazel macros/rules (`api.bzl`, `mojo_library.bzl`, `mojodoc`), linting infrastructure, and CODEOWNERS, see [CI/CD, Bazel Macros, and Workspace Conventions](#4.3).

Sources: [bazel/common.MODULE.bazel:1-34](), [MODULE.bazel:1-55](), [bazel/api.bzl:1-61](), [.github/CODEOWNERS:1-12]()

---

# Page: Python Dependency Management

# Python Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mojo/AGENTS.md](Mojo/AGENTS.md)
- [Mojo/CLAUDE.md](Mojo/CLAUDE.md)
- [Mojo/docs/compiler/manual/CompileTimeProfiling.md](Mojo/docs/compiler/manual/CompileTimeProfiling.md)
- [bazel/lint/.rumdl.toml](bazel/lint/.rumdl.toml)
- [bazel/pip/pycross/dependency.py](bazel/pip/pycross/dependency.py)
- [bazel/pip/pycross/generate.py](bazel/pip/pycross/generate.py)
- [bazel/pip/pycross/package.py](bazel/pip/pycross/package.py)
- [bazel/pip/pycross/template.py](bazel/pip/pycross/template.py)
- [bazel/pip/pycross/test_dependency.py](bazel/pip/pycross/test_dependency.py)
- [bazel/pip/pydeps/import_dependency_compare.py](bazel/pip/pydeps/import_dependency_compare.py)
- [bazel/pip/requirements/pycross_lock_file.bzl](bazel/pip/requirements/pycross_lock_file.bzl)
- [bazel/pip/requirements/pyproject.toml](bazel/pip/requirements/pyproject.toml)
- [bazel/pip/requirements/uv.lock](bazel/pip/requirements/uv.lock)
- [bazel/public-patches/torch-cuda-deps.patch](bazel/public-patches/torch-cuda-deps.patch)
- [max/AGENTS.md](max/AGENTS.md)
- [max/examples/capi/README.md](max/examples/capi/README.md)
- [max/examples/capi/test_capi_v3.py](max/examples/capi/test_capi_v3.py)
- [max/examples/diffusion/BUILD.bazel](max/examples/diffusion/BUILD.bazel)
- [max/examples/diffusion/flux2_comparison.py](max/examples/diffusion/flux2_comparison.py)
- [max/examples/diffusion/simple_offline_generation.py](max/examples/diffusion/simple_offline_generation.py)
- [max/examples/diffusion/wan_comparison.py](max/examples/diffusion/wan_comparison.py)
- [max/examples/diffusion/wan_mem_repro.py](max/examples/diffusion/wan_mem_repro.py)
- [max/kernels/AGENTS.md](max/kernels/AGENTS.md)
- [max/kernels/CLAUDE.md](max/kernels/CLAUDE.md)
- [max/kernels/benchmarks/gpu/linalg/bench_matmul.yaml](max/kernels/benchmarks/gpu/linalg/bench_matmul.yaml)
- [max/kernels/test/gpu/compile/test_compile_gcn.mojo](max/kernels/test/gpu/compile/test_compile_gcn.mojo)
- [max/python/docs/AGENTS.md](max/python/docs/AGENTS.md)
- [max/python/docs/BUILD.bazel](max/python/docs/BUILD.bazel)
- [max/python/docs/CLAUDE.md](max/python/docs/CLAUDE.md)
- [max/python/docs/README.md](max/python/docs/README.md)
- [max/python/docs/check_api_coverage.py](max/python/docs/check_api_coverage.py)
- [max/python/docs/conf.py.in](max/python/docs/conf.py.in)
- [max/python/docs/functional.rst](max/python/docs/functional.rst)
- [max/python/docs/nn.kv_cache.rst](max/python/docs/nn.kv_cache.rst)
- [max/python/docs/sphinx_ext/__init__.py](max/python/docs/sphinx_ext/__init__.py)
- [max/python/docs/sphinx_ext/docstring_sources.py](max/python/docs/sphinx_ext/docstring_sources.py)
- [max/python/docs/sphinx_ext/markdown_builder.py](max/python/docs/sphinx_ext/markdown_builder.py)
- [max/python/docs/sphinx_ext/nanobind_methods.py](max/python/docs/sphinx_ext/nanobind_methods.py)
- [max/python/docs/sphinx_ext/signatures.py](max/python/docs/sphinx_ext/signatures.py)
- [max/python/docs/sphinx_ext/source_files.py](max/python/docs/sphinx_ext/source_files.py)
- [max/python/docs/sphinx_ext/typing_xrefs.py](max/python/docs/sphinx_ext/typing_xrefs.py)
- [max/python/max/_core/__init__.pyi](max/python/max/_core/__init__.pyi)
- [max/python/max/_core/dlpack.pyi](max/python/max/_core/dlpack.pyi)
- [max/python/max/_core/metrics.pyi](max/python/max/_core/metrics.pyi)
- [max/python/max/benchmark/pyproject.toml](max/python/max/benchmark/pyproject.toml)
- [max/python/max/pipelines/lib/_model_components.py](max/python/max/pipelines/lib/_model_components.py)
- [max/python/max/pipelines/lib/eplb_rebalance.py](max/python/max/pipelines/lib/eplb_rebalance.py)
- [max/python/max/pipelines/lib/pixel_tokenizer.py](max/python/max/pipelines/lib/pixel_tokenizer.py)
- [max/python/max/serve/media/generated_media.py](max/python/max/serve/media/generated_media.py)
- [max/tests/integration/graph/test_graph_copy.py](max/tests/integration/graph/test_graph_copy.py)
- [max/tests/integration/graph/test_graph_error_messages.py](max/tests/integration/graph/test_graph_error_messages.py)
- [max/tests/integration/tensor/distributed/rules/_fixtures.py](max/tests/integration/tensor/distributed/rules/_fixtures.py)
- [max/tests/tests/test_generated_dialects.py](max/tests/tests/test_generated_dialects.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

The Python dependency management system in the Modular repository handles:
- Declaring dependencies with GPU-specific variants (`amd`, `nvidia`, `cpu`) using `uv` dependency groups [bazel/pip/requirements/pyproject.toml:174-225]().
- Resolving dependencies across multiple platform and Python version combinations using `uv` lockfiles [bazel/pip/requirements/uv.lock:1-21]().
- Transforming resolved dependencies into Bazel targets using `rules_pycross` [bazel/pip/requirements/pycross_lock_file.bzl:1-33]().
- Managing platform-specific packages such as PyTorch, vLLM, and SGLang variants via multi-target selection [bazel/pip/pycross/template.py:56-122]().
- Supporting Python versions 3.10 through 3.14 across `x86_64` and `aarch64` architectures [bazel/pip/requirements/uv.lock:3-21]().
- Validating source-level imports against declared Bazel dependencies to prevent hidden transitive dependency usage [bazel/pip/pydeps/import_dependency_compare.py:29-175]().

Sources: [bazel/pip/requirements/pyproject.toml:1-225](), [bazel/pip/requirements/uv.lock:1-21]()

## Dependency Resolution Pipeline

The dependency management system follows a three-stage pipeline that transforms human-readable dependency declarations into Bazel build targets via `uv` and `rules_pycross`.

### Data Flow: Declaration to Target

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        PYPROJECT["pyproject.toml<br/>[project.dependencies]<br/>[dependency-groups]"]
    end
    
    subgraph ResolutionEngine["Resolution Engine"]
        UV["uv lock<br/>--python_3.10-3.14<br/>--platform_linux/darwin"]
        UVLOCK["uv.lock<br/>Platform_markers<br/>Version_pins<br/>Wheel_URLs"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        GEN["generate.py<br/>pycross_lock_file.bzl"]
        PYCROSS["pycross_wheel_library<br/>Bazel_targets<br/>select()_statements"]
    end
    
    PYPROJECT -->|"uv lock"| UV
    UV --> UVLOCK
    UVLOCK -->|"bazel/pip/pycross/generate.py"| GEN
    GEN --> PYCROSS
    
    PYCROSS --> TARGETS["Bazel_targets<br/>@@modular_pip_lock_file_repo//:package"]
```
*Figure 1: Data flow from human-readable declarations in `pyproject.toml` to Bazel targets via `uv` and `rules_pycross`.*

Sources: [bazel/pip/requirements/pyproject.toml:1-225](), [bazel/pip/requirements/uv.lock:1-21](), [bazel/pip/pycross/generate.py:143-163](), [bazel/pip/requirements/pycross_lock_file.bzl:1-179]()

## Source Definition in pyproject.toml

Dependencies are declared in `bazel/pip/requirements/pyproject.toml` with a two-tier structure: common dependencies in `[project.dependencies]` and specialized configurations in `[dependency-groups]` [bazel/pip/requirements/pyproject.toml:5-172]().

### Common Dependencies

Common dependencies are required across all build configurations [bazel/pip/requirements/pyproject.toml:5-172]():

```toml
[project]
dependencies = [
  "transformers>=5.12.0,<5.13.0",
  "huggingface-hub[hf_xet]>=0.27.1",
  "fastapi[standard]>=0.115.3",
  "numpy==2.2.6; python_version < '3.11'",
  "numpy>=2.3.0; python_version >= '3.11'",
  "protobuf==6.33.5",
]
```

Version constraints support exact pins and ranges. Platform markers enable conditional dependencies based on the Python version or host platform [bazel/pip/requirements/pyproject.toml:51-53]().

Sources: [bazel/pip/requirements/pyproject.toml:1-172]()

### GPU-Specific and Serving Dependency Groups

Mutually exclusive dependency groups provide GPU-specific and serving framework packages [bazel/pip/requirements/pyproject.toml:174-225]():

| Group | Purpose | Key Packages |
|-------|---------|--------------|
| `common` | Shared base versions for acceleration groups | `transformers>=5.12.0,<5.13.0`, `openai==2.11.0`, `mcp==1.30.0` [bazel/pip/requirements/pyproject.toml:176-202]() |
| `amd` | AMD ROCm support | `torch==2.10.0`, `triton==3.6.0`, `tilelang==0.1.8`, `pybind11==3.0.3` [bazel/pip/requirements/pyproject.toml:204-219]() |
| `cpu` | CPU-only execution | `torch==2.10.0`, `torchvision==0.25.0+cpu` [bazel/pip/requirements/pyproject.toml:221-225]() |

Sources: [bazel/pip/requirements/pyproject.toml:174-225]()

## Resolution with uv

The `uv` resolver generates the `bazel/pip/requirements/uv.lock` file by solving dependencies comprehensively across all supported platform and Python version combinations.

### Resolution Markers

The lock file contains markers mapping dependencies to Python versions, platforms, and extra feature groups [bazel/pip/requirements/uv.lock:4-21]():

```toml
resolution-markers = [
    "python_full_version >= '3.15' and sys_platform == 'darwin' and extra == 'group-15-bazel-pyproject-nvidia-vllm'",
    ...
]
```

These encode:
- Python versions: `3.10` through `3.14` [bazel/pip/requirements/uv.lock:3]()
- Platforms: `darwin` (macOS), `linux` [bazel/pip/requirements/uv.lock:5-21]()
- GPU groups and serving integrations: Mapped to `extra` flags in the lock file [bazel/pip/requirements/uv.lock:5-21]()

Sources: [bazel/pip/requirements/uv.lock:1-21]()

## Bazel Integration with rules_pycross

The `rules_pycross` extension, driven by generator scripts such as `bazel/pip/pycross/generate.py` and `bazel/pip/pycross/package.py`, converts the resolved dependency graph into Bazel targets.

### Package Mapping and Build Rules

`bazel/pip/pycross/package.py` defines the `Package` class, which handles sdist downloading, wheel matching against platform constraints, and building dependency variables [bazel/pip/pycross/package.py:25-112]().

```python
class Package:
    def __init__(
        self,
        blob: dict[str, Any],
        all_versions: dict[str, str],
        skip_optional_deps: Collection[tuple[str, str]] = (),
    ):
        ...
```

Sources: [bazel/pip/pycross/package.py:25-84](), [bazel/pip/pycross/generate.py:143-163]()

## Multi-Accelerator Abstraction via Bazel select()

The generated `pycross_lock_file.bzl` (and template `bazel/pip/pycross/template.py`) implements GPU-specific and framework-specific variants of packages like `torch`, `triton`, and `transformers` using `select()` statements.

### Code-to-System Mapping Diagram

```mermaid
graph TD
    subgraph BazelTargetSpace["Bazel Target Space"]
        REQ["requirement('torch')"]
    end

    subgraph CodeEntitySpace["Code Entity Space: template.py / pycross_lock_file.bzl"]
        ALIAS["native.alias(name='torch@multiple')"]
        SELECT["select()"]
        AMD_T[":torch@2.10.0+rocm"]
        NVIDIA_T[":torch@2.10.0+cu128"]
        SGLANG_T[":torch@2.11.0+cu130"]
        VLLM_T[":torch@2.14.0+cu130"]
        CPU_T[":torch@2.10.0+cpu"]
    end

    subgraph BuildConfigSpace["Build Config Space"]
        SGL_SET["@@//:use_sglang_setting"]
        VLLM_SET["@@//:use_vllm_setting"]
        AMD_FLAG["@@//:amd_gpu"]
        NVIDIA_FLAG["@@//:nvidia_gpu"]
        DEF["//conditions:default"]
    end

    REQ --> ALIAS
    ALIAS --> SELECT
    SELECT -- "match: use_sglang_setting" --> SGLANG_T
    SELECT -- "match: use_vllm_setting" --> VLLM_T
    SELECT -- "match: amd_gpu" --> AMD_T
    SELECT -- "match: nvidia_gpu" --> NVIDIA_T
    SELECT -- "match: default" --> CPU_T
    
    SGL_SET -.-> SELECT
    VLLM_SET -.-> SELECT
    AMD_FLAG -.-> SELECT
    NVIDIA_FLAG -.-> SELECT
```
*Figure 2: Multi-accelerator package resolution mapping via Bazel `select()` statements.*

Sources: [bazel/pip/pycross/template.py:56-66](), [bazel/pip/requirements/pycross_lock_file.bzl:1-100]()

### Package Aliases Generation

The template `bazel/pip/pycross/template.py` defines aliases with fallback selection for conflicting upstream packages [bazel/pip/pycross/template.py:56-122]():

```python
    native.alias(
        name = "torch@multiple",
        actual = select({
            "@@//:use_sglang_setting": ":torch@2.11.0+cu130",
            "@@//:use_vllm_setting": ":torch@2.14.0+cu130",
            "@@//:amd_gpu": ":torch@2.10.0+rocm7.2.3.lw.git1a270074",
            "@@//:nvidia_gpu": ":torch@2.10.0+cu128",
            "@platforms//os:macos": ":torch@2.10.0",
            "//conditions:default": ":torch@2.10.0+cpu",
        }),
    )
```

Sources: [bazel/pip/pycross/template.py:56-66]()

## Import Validation (pydeps)

To prevent hidden dependencies, the repository uses a custom validation tool `bazel/pip/pydeps/import_dependency_compare.py` alongside `bazel/pip/pydeps/pydeps_test.py` to verify that all Python `import` statements correspond to declared Bazel dependencies [bazel/pip/pydeps/import_dependency_compare.py:154-175]().

### Dependency Mapping

The tool maps third-party module import paths to their respective Bazel pip requirements [bazel/pip/pydeps/import_dependency_compare.py:29-79]():

| Package Label | Python Import Path(s) |
|---------------|-----------------------|
| `opencv_python` | `cv2` [bazel/pip/pydeps/import_dependency_compare.py:47]() |
| `pyyaml` | `yaml` [bazel/pip/pydeps/import_dependency_compare.py:75]() |
| `protobuf` | `google.protobuf` [bazel/pip/pydeps/import_dependency_compare.py:44]() |
| `grpcio` | `grpc` [bazel/pip/pydeps/import_dependency_compare.py:43]() |
| `pillow` | `PIL` [bazel/pip/pydeps/import_dependency_compare.py:71]() |
| `z3_solver` | `z3` [bazel/pip/pydeps/import_dependency_compare.py:78]() |

Sources: [bazel/pip/pydeps/import_dependency_compare.py:29-79]()

### Validation Flow

1. **Extraction**: `_ImportFinder` parses source files via `libcst` to extract import statements and decorator usage [bazel/pip/pydeps/import_dependency_compare.py:117-153]().
2. **Comparison**: `check_dependencies_against_imports` compares extracted module paths against the target's declared dependencies [bazel/pip/pydeps/import_dependency_compare.py:147-156]().
3. **Reporting**: If unresolved imports or unused dependencies are detected, `pydeps_test.py` reports errors and emits JUnit XML output [bazel/pip/pydeps/pydeps_test.py:33-76]().

Sources: [bazel/pip/pydeps/import_dependency_compare.py:117-181](), [bazel/pip/pydeps/pydeps_test.py:33-191]()

## Patching Mechanism and Advanced Build Rules

Modular applies patches and custom wrapper libraries for specialized environments. The mechanism relies on `modular_py_library` with `imports` attributes pointing to specific site-packages within the `rules_pycross` generated repository.

Sources: [bazel/api.bzl:18]()

---

# Page: Mojo Toolchain Configuration

# Mojo Toolchain Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mojo/examples/life/pixi.lock](Mojo/examples/life/pixi.lock)
- [Mojo/examples/operators/pixi.lock](Mojo/examples/operators/pixi.lock)
- [Mojo/examples/python-interop/pixi.lock](Mojo/examples/python-interop/pixi.lock)
- [Mojo/examples/testing/pixi.lock](Mojo/examples/testing/pixi.lock)
- [Mojo/pixi.lock](Mojo/pixi.lock)
- [bazel/internal/lit.bzl](bazel/internal/lit.bzl)
- [bazel/internal/mef.bzl](bazel/internal/mef.bzl)
- [bazel/internal/modular_py_binary.bzl](bazel/internal/modular_py_binary.bzl)
- [bazel/internal/modular_py_library.bzl](bazel/internal/modular_py_library.bzl)
- [bazel/internal/modular_py_test.bzl](bazel/internal/modular_py_test.bzl)
- [bazel/internal/mojo_test.bzl](bazel/internal/mojo_test.bzl)
- [bazel/internal/overlay.bzl](bazel/internal/overlay.bzl)
- [bazel/internal/test_resources.bzl](bazel/internal/test_resources.bzl)
- [bazel/mojo.MODULE.bazel](bazel/mojo.MODULE.bazel)
- [bazel/mojo_aliases.bzl](bazel/mojo_aliases.bzl)
- [max/examples/capi/pixi.lock](max/examples/capi/pixi.lock)
- [max/examples/custom-models/pixi.lock](max/examples/custom-models/pixi.lock)
- [max/examples/custom_ops/pixi.lock](max/examples/custom_ops/pixi.lock)
- [max/examples/gpu-block-and-warp/pixi.lock](max/examples/gpu-block-and-warp/pixi.lock)
- [max/examples/gpu-functions/pixi.lock](max/examples/gpu-functions/pixi.lock)
- [max/examples/gpu-intro/pixi.lock](max/examples/gpu-intro/pixi.lock)
- [max/examples/modules/pixi.lock](max/examples/modules/pixi.lock)
- [max/examples/music_generation/pixi.lock](max/examples/music_generation/pixi.lock)
- [max/examples/pytorch_custom_ops/pixi.lock](max/examples/pytorch_custom_ops/pixi.lock)
- [max/kernels/src/algorithm/BUILD.bazel](max/kernels/src/algorithm/BUILD.bazel)
- [max/kernels/src/comm/BUILD.bazel](max/kernels/src/comm/BUILD.bazel)
- [max/kernels/src/graph_compiler/builtin_kernels/BUILD.bazel](max/kernels/src/graph_compiler/builtin_kernels/BUILD.bazel)
- [max/kernels/src/graph_compiler/builtin_primitives/BUILD.bazel](max/kernels/src/graph_compiler/builtin_primitives/BUILD.bazel)
- [max/kernels/src/graph_compiler/extensibility/BUILD.bazel](max/kernels/src/graph_compiler/extensibility/BUILD.bazel)
- [max/kernels/src/internal_utils/BUILD.bazel](max/kernels/src/internal_utils/BUILD.bazel)
- [max/kernels/src/kv_cache/BUILD.bazel](max/kernels/src/kv_cache/BUILD.bazel)
- [max/kernels/src/layout/BUILD.bazel](max/kernels/src/layout/BUILD.bazel)
- [max/kernels/src/linalg/BUILD.bazel](max/kernels/src/linalg/BUILD.bazel)
- [max/kernels/src/nn/BUILD.bazel](max/kernels/src/nn/BUILD.bazel)
- [max/kernels/src/pipeline/BUILD.bazel](max/kernels/src/pipeline/BUILD.bazel)
- [max/kernels/src/quantization/BUILD.bazel](max/kernels/src/quantization/BUILD.bazel)
- [max/kernels/src/shmem/BUILD.bazel](max/kernels/src/shmem/BUILD.bazel)
- [max/kernels/src/state_space/BUILD.bazel](max/kernels/src/state_space/BUILD.bazel)
- [max/kernels/src/structured_kernels/BUILD.bazel](max/kernels/src/structured_kernels/BUILD.bazel)

</details>



## Purpose and Scope

This page details the configuration and distribution of the Mojo toolchain within the Modular codebase. It covers the compiler distribution setup, platform-specific wheel repositories, the `mblack` code formatter, `module_platlib` packages, hermetic `pixi.lock` environment specifications, and package alias resolution via Bazel (`bazel/mojo_aliases.bzl` and `bazel/internal/mef.bzl`).

---

## Mojo Toolchain Definition

### Version and Distribution Setup in `bazel/mojo.MODULE.bazel`

The Mojo compiler toolchain versioning and remote wheel distribution are centrally defined in `bazel/mojo.MODULE.bazel`. The module specifies version constants and uses the `@rules_mojo` Bzlmod extension to wire prebuilt packages:

- `MAX_PACKAGE_VERSION` defines the MAX platform bundle version [bazel/mojo.MODULE.bazel:3-3].
- `MOJO_PACKAGE_VERSION` defines the core Mojo language compiler version [bazel/mojo.MODULE.bazel:5-5].
- `BASE_URL` points to the primary nightly wheel registry `https://whl.modular.com/nightly` [bazel/mojo.MODULE.bazel:7-7].

The `mojo.toolchain()` declaration configures the toolchain parameters with `use_prebuilt_packages = False` and connects `MOJO_PACKAGE_VERSION` [bazel/mojo.MODULE.bazel:9-14].

Sources: [bazel/mojo.MODULE.bazel:1-15]()

### Platform-Specific Wheel Repositories and `module_platlib`

To support cross-compilation and execution across multiple architectures, Bazel external repositories are created using the `rebuild_wheel` rule defined in `bazel/modular_wheel_repository.bzl` [bazel/mojo.MODULE.bazel:19-36]. The supported target platforms are `linux_aarch64`, `linux_x86_64`, and `macos_arm64` [bazel/mojo.MODULE.bazel:21-25]. 

Each platform generates a repository named `module_platlib_<platform>` which fetches the corresponding prebuilt wheel using `MAX_PACKAGE_VERSION` and `MOJO_PACKAGE_VERSION` [bazel/mojo.MODULE.bazel:27-36]. Additionally, the `mblack` code formatter is fetched as a universal wheel via an `http_file` repository rule [bazel/mojo.MODULE.bazel:38-47].

Sources: [bazel/mojo.MODULE.bazel:17-47]()

### Diagram: Toolchain Distribution (Natural Language to Code Entities)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A1["MaxPackageVersion"]
        A2["MojoCompilerVersion"]
        A3["PlatformWheels"]
    end

    subgraph "CodeEntitySpace"
        B1["MAX_PACKAGE_VERSION" bazel/mojo.MODULE.bazel:3-3]
        B2["MOJO_PACKAGE_VERSION" bazel/mojo.MODULE.bazel:5-5]
        B3["mojo.toolchain" bazel/mojo.MODULE.bazel:9-14]
        B4["rebuild_wheel" bazel/mojo.MODULE.bazel:28-34]
        B5["mblack_wheel" bazel/mojo.MODULE.bazel:38-47]
    end

    A1 --> B1
    A2 --> B2
    B1 --> B3
    B2 --> B3
    B1 --> B4
    B2 --> B4
    B1 --> B5
```

Sources: [bazel/mojo.MODULE.bazel:1-47]()

---

## Pixi Environment Specification

### Hermetic Conda Environments in `pixi.lock`

Mojo and MAX development environments are governed by declarative `pixi.lock` files across examples and submodules (e.g., `max/examples/custom_ops/pixi.lock`, `max/examples/capi/pixi.lock`, `max/examples/modules/pixi.lock`) [max/examples/custom_ops/pixi.lock:1-3], [max/examples/capi/pixi.lock:1-3], [max/examples/modules/pixi.lock:1-3]. 

These lockfiles pin explicit package versions from channels such as `conda-forge`, `pytorch`, and `conda.modular.com/max-nightly` [max/examples/custom_ops/pixi.lock:22-24], [max/examples/pytorch_custom_ops/pixi.lock:23-25].

- **Platforms:** Environments target `linux-64`, `linux-aarch64`, and `osx-arm64` with virtual package specs for glibc and architecture flags [max/examples/custom_ops/pixi.lock:2-19].
- **Conda Packages:** Core packages like `mojo-compiler`, `mojo-python`, `max`, and `max-core` are resolved with exact nightly build identifiers [max/examples/custom_ops/pixi.lock:87-90].

Sources: [max/examples/custom_ops/pixi.lock:1-91](), [max/examples/capi/pixi.lock:1-74](), [max/examples/modules/pixi.lock:1-94]()

### Diagram: Pixi Environment Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        C1["CondaChannels"]
        C2["EnvironmentLockfiles"]
    end

    subgraph "CodeEntitySpace"
        D1["conda.modular.com/max-nightly" max/examples/custom_ops/pixi.lock:24-24]
        D2["pixi.lock" max/examples/custom_ops/pixi.lock:1-1]
        D3["mojo-compiler" max/examples/custom_ops/pixi.lock:89-89]
        D4["max-core" max/examples/custom_ops/pixi.lock:88-88]
    end

    C1 --> D1
    C2 --> D2
    D2 --> D3
    D2 --> D4
    D1 --> D3
    D1 --> D4
```

Sources: [max/examples/custom_ops/pixi.lock:1-91]()

---

## Package Aliases and Build Integration

### Bazel Package Aliasing in `bazel/mojo_aliases.bzl`

The `mojo_aliases` repository rule establishes workspace-level aliases for Mojo standard library components and MAX kernel packages [bazel/mojo_aliases.bzl:3-39]. It defines dictionaries mapping short names to Bazel targets:

- `_PACKAGES`: Maps standard library packages like `std` and `python` to `@mojo//:std` [bazel/mojo_aliases.bzl:3-7].
- `_MAX_PACKAGES`: Maps kernel packages such as `algorithm`, `linalg`, `nn`, `kv_cache`, and `max_mojo` to their corresponding paths under `//max` [bazel/mojo_aliases.bzl:14-39].
- `ALL_MOJOPKGS` and `PROD_MOJOPKGS`: Aggregate lists used by Bazel macros to bundle Mojo packages for compilation and generation passes [bazel/mojo_aliases.bzl:82-93].

Sources: [bazel/mojo_aliases.bzl:1-154]()

### MEF Generation and Mojo Dependencies (`bazel/internal/mef.bzl`)

The `mef` macro compiles Python execution scripts into Model Exchange Format (`.mef`) targets [bazel/internal/mef.bzl:35-38]. It defines `MOJO_DEPS`, an explicit list of transitive Mojo dependencies including `//max:linalg`, `//max:nn`, `//max:kv_cache`, and `@mojo//:std`, which are supplied to the Python runner via the `MODULAR_MOJO_MAX_IMPORT_PATH` environment variable [bazel/internal/mef.bzl:9-33, 70-73].

Sources: [bazel/internal/mef.bzl:1-78]()

---

## Library Build Targets and Documentation

### Mojo Library Definitions

Mojo libraries within MAX and the graph compiler use the `mojo_library` build macro to compile source files and generate documentation targets [max/mojo/max/BUILD.bazel:14-22], [max/kernels/src/graph_compiler/builtin_kernels/BUILD.bazel:6-28].

- **`//max/mojo/max`**: Defines the `max` mojo library encompassing all subpackages under `max/mojo/max/**/*.mojo` with dependencies on `//MLRT:Driver/DeviceContext` and `@mojo//:std` [max/mojo/max/BUILD.bazel:8-22].
- **`//max/kernels/src/graph_compiler/builtin_kernels`**: Compiles built-in compiler kernels with dependencies on linear algebra, quantization, shmem, and memory layout packages [max/kernels/src/graph_compiler/builtin_kernels/BUILD.bazel:6-28].

Sources: [max/mojo/max/BUILD.bazel:1-33](), [max/kernels/src/graph_compiler/builtin_kernels/BUILD.bazel:1-28]()

---

# Page: CI/CD, Bazel Macros, and Workspace Conventions

# CI/CD, Bazel Macros, and Workspace Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.bazelversion](.bazelversion)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [BUILD.bazel](BUILD.bazel)
- [MODULE.bazel](MODULE.bazel)
- [Mojo/include/Mojo/ToolCommon/PassManagerConfigOptions.h](Mojo/include/Mojo/ToolCommon/PassManagerConfigOptions.h)
- [Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/LLVMIRDowngradePass.h](Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/LLVMIRDowngradePass.h)
- [Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/PointerRewriter.h](Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/PointerRewriter.h)
- [Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/SetFunctionAttributes.h](Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/SetFunctionAttributes.h)
- [Mojo/lib/Compiler/ObjectCompiler/MCLinker.cpp](Mojo/lib/Compiler/ObjectCompiler/MCLinker.cpp)
- [Mojo/lib/Compiler/ObjectCompiler/ObjectCompiler.cpp](Mojo/lib/Compiler/ObjectCompiler/ObjectCompiler.cpp)
- [Mojo/lib/ToolCommon/PassManagerConfigOptions.cpp](Mojo/lib/ToolCommon/PassManagerConfigOptions.cpp)
- [Mojo/tools/kgen-llvm-opt/kgen-llvm-opt.cpp](Mojo/tools/kgen-llvm-opt/kgen-llvm-opt.cpp)
- [Support/include/Support/Profiling/PluginABI.h](Support/include/Support/Profiling/PluginABI.h)
- [Support/include/Support/Profiling/Ranges.h](Support/include/Support/Profiling/Ranges.h)
- [Support/include/Support/TypeID.h](Support/include/Support/TypeID.h)
- [Support/lib/ProfilerHostGlue.cpp](Support/lib/ProfilerHostGlue.cpp)
- [Support/lib/Profiling/Ranges.cpp](Support/lib/Profiling/Ranges.cpp)
- [Support/lib/Profiling/TimeProfiler.cpp](Support/lib/Profiling/TimeProfiler.cpp)
- [Support/lib/TypeID.cpp](Support/lib/TypeID.cpp)
- [bazel/api.bzl](bazel/api.bzl)
- [bazel/common.MODULE.bazel](bazel/common.MODULE.bazel)
- [bazel/config.bzl](bazel/config.bzl)
- [bazel/internal/BUILD.bazel](bazel/internal/BUILD.bazel)
- [bazel/internal/bazel-debug.sh](bazel/internal/bazel-debug.sh)
- [bazel/internal/cc-toolchain/args/modular/BUILD.bazel](bazel/internal/cc-toolchain/args/modular/BUILD.bazel)
- [bazel/internal/cc_transition.bzl](bazel/internal/cc_transition.bzl)
- [bazel/internal/common.bazelrc](bazel/internal/common.bazelrc)
- [bazel/internal/detect_local_resources.sh](bazel/internal/detect_local_resources.sh)
- [bazel/internal/modular_versioned_expand_template.bzl](bazel/internal/modular_versioned_expand_template.bzl)
- [bazel/internal/pytest_runner.py](bazel/internal/pytest_runner.py)
- [bazel/internal/use_aiperf_transition.bzl](bazel/internal/use_aiperf_transition.bzl)
- [bazel/public-patches/dynolog.BUILD](bazel/public-patches/dynolog.BUILD)
- [bazel/public-patches/grpc-loads.patch](bazel/public-patches/grpc-loads.patch)
- [bazel/public-patches/jemalloc-no-debug.patch](bazel/public-patches/jemalloc-no-debug.patch)
- [bazel/public-patches/jemalloc-no-private-namespace.patch](bazel/public-patches/jemalloc-no-private-namespace.patch)
- [bazel/public-patches/libkineto.BUILD](bazel/public-patches/libkineto.BUILD)
- [bazel/public-patches/libkineto.bzl](bazel/public-patches/libkineto.bzl)
- [bazel/public-patches/llvm-hexagon-qfp-pair-refill.patch](bazel/public-patches/llvm-hexagon-qfp-pair-refill.patch)
- [bazel/public-patches/llvm.MODULE.bazel](bazel/public-patches/llvm.MODULE.bazel)
- [bazel/public-patches/rules_pycross_exports.patch](bazel/public-patches/rules_pycross_exports.patch)
- [max/examples/custom-models/qwen2/__init__.py](max/examples/custom-models/qwen2/__init__.py)
- [max/examples/custom-models/qwen2/arch.py](max/examples/custom-models/qwen2/arch.py)
- [max/examples/custom-models/qwen2/model.py](max/examples/custom-models/qwen2/model.py)
- [max/examples/pytorch_custom_ops/addition.py](max/examples/pytorch_custom_ops/addition.py)
- [max/tests/integration/accuracy/smoke_tests/bisect_smoke_test.py](max/tests/integration/accuracy/smoke_tests/bisect_smoke_test.py)
- [max/tests/integration/architectures/dspark_draft/BUILD.bazel](max/tests/integration/architectures/dspark_draft/BUILD.bazel)
- [rust_kv/Cargo.lock](rust_kv/Cargo.lock)
- [rust_kv/kv-tier-connector/BUILD.bazel](rust_kv/kv-tier-connector/BUILD.bazel)
- [rust_kv/kv-tier-connector/Cargo.toml](rust_kv/kv-tier-connector/Cargo.toml)
- [rust_kv/kv-tier-connector/src/connector.rs](rust_kv/kv-tier-connector/src/connector.rs)
- [rust_kv/kv-tier-connector/src/disk_tier.rs](rust_kv/kv-tier-connector/src/disk_tier.rs)
- [tools/bazel](tools/bazel)

</details>



This page documents the repository-level automation, build configurations, and custom Bazel infrastructure that power the Modular unified codebase. It covers how the repository maintains consistency across C++, Mojo, and Python components through centralized Bazel macros, standardized Bzlmod declarations, C++ and Mojo toolchain rules, linting infrastructure, test runners, external patches, and repository governance via `CODEOWNERS`.

---

## Workspace Conventions and Bazel Configuration

The repository utilizes a centralized `.bazelrc` structure alongside `tools/bazel` and Bzlmod dependency management (`MODULE.bazel`) to manage build flags across local and remote environments. The core build configuration is defined in `bazel/internal/common.bazelrc` [bazel/internal/common.bazelrc:1-164](), which sets defaults for hermeticity, performance, and hardware-specific constraints.

### Key Build Defaults
*   **Performance & Hashing**: Uses the `blake3` digest function for faster hashing [bazel/internal/common.bazelrc:2-2]() and enables `remote_cache_async` for non-blocking uploads to BuildBuddy [bazel/internal/common.bazelrc:109-110]().
*   **Hermeticity**: Enforces strict repository environments via `--experimental_strict_repo_env` [bazel/internal/common.bazelrc:15-16]() and disables host tool/compiler detection by setting `BAZEL_DO_NOT_DETECT_CPP_TOOLCHAIN=1` [bazel/internal/common.bazelrc:87-88]().
*   **GPU Constraints**: To prevent resource contention during testing, default GPU memory management is restricted via environment variables like `MODULAR_DEVICE_CONTEXT_MEMORY_MANAGER_SIZE=0` [bazel/internal/common.bazelrc:139-142]().
*   **Path Mapping**: Reduces the impact of transitions on C++ rebuilds by enabling path mapping attributes via `--modify_execution_info` for `CppCompile`, `CppArchive`, and related actions [bazel/internal/common.bazelrc:147-155]().
*   **Python Settings**: Disables legacy `__init__.py` creation behavior [bazel/internal/common.bazelrc:50-51]() and ensures user-installed modules do not leak into the build via `PYTHONNOUSERSITE` [bazel/internal/common.bazelrc:80-81]().
*   **Wrapper & Environment Scripting**: The `./tools/bazel` script dynamically checks Xcode installations on macOS, configures local resource detection (`local-resources.bazelrc`), and sets up public remote cache connections [tools/bazel:10-74]().

Sources: [bazel/internal/common.bazelrc:1-164](), [tools/bazel:10-74](), [.bazelrc:1-38]()

---

## Custom Bazel Macros and Rule Abstractions

The repository uses a facade pattern for Bazel rules, exposed via standard APIs and wrapper scripts (`bazel/api.bzl`). This allows the infrastructure team to inject cross-cutting concerns without modifying every `BUILD.bazel` file.

### Core Macros and Build Utilities

*   **`modular_cc_library`**: Wraps native C++ library targets while supporting custom configuration overrides and stubbing out profiling dependencies in open-source builds [bazel/api.bzl:78-102]().
*   **`modular_py_test`**: Intercepts Python test definitions to automatically append execution constraints, junit output configuration, and resource configurations via wrappers like `pytest_runner.py` [bazel/internal/pytest_runner.py:174-185]().
*   **`mojo_library`**: Compiles Mojo source files into reusable packages, integrated via `rules_mojo` and patched for bitcode embedding [bazel/common.MODULE.bazel:46-64]().
*   **`mojodoc` Subsystem**: Generates and formats documentation via dedicated binaries like `mojodoc_json_to_markdown` and `mojodoc_api_href_lib` [bazel/internal/BUILD.bazel:67-81]().
*   **`requirement`**: A wrapper for `pip_requirement` to access third-party Python dependencies resolved via `pycross` [bazel/api.bzl:37-58]().

### Build Entity Mapping Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserBuild["Define Modular C++ Library"]
        MojoLib["Compile Mojo Library Package"]
        DocGen["Generate Mojodoc Documentation"]
        PyTest["Configure Python Test Sandbox"]
    end

    subgraph "Code Entity Space (bazel/internal/BUILD.bazel)"
        UserBuild --> M_CC_LIB["modular_cc_library target"]
        MojoLib --> M_LIB["mojo_toolchain target"]
        DocGen --> M_DOC["mojodoc_json_to_markdown"]
        PyTest --> M_TEST["pytest_runner python binary"]
        
        M_CC_LIB --> M_CC_INT["//bazel/internal:gtest_main_objc_pool_check"]
        M_LIB --> M_RULES["@rules_mojo//mojo:toolchain.bzl"]
        M_DOC --> M_DOC_BIN["bazel/internal/BUILD.bazel:74"]
        M_TEST --> M_TEST_INT["bazel/internal/pytest_runner.py:76"]
    end

    subgraph "Low-Level Implementation"
        M_CC_INT --> CC_LIB["native.cc_library"]
        M_RULES --> MOJO_EXEC["mojo_toolchain rule"]
        M_DOC_BIN --> JINJA["jinja2 rendering engine"]
        M_TEST_INT --> PY_TEST_IMPL["pytest execution wrapper"]
    end
```
Sources: [bazel/api.bzl:78-102](), [bazel/internal/BUILD.bazel:67-209](), [bazel/internal/pytest_runner.py:76-197]()

---

## CC-Toolchain Configuration and Mojo Toolchain

To ensure hermeticity and cross-platform consistency, toolchain configurations are defined explicitly in `bazel/internal/BUILD.bazel` [bazel/internal/BUILD.bazel:165-218]() and root module files.

### Toolchain Rules
*   **`_mojo_copts_toolchain`**: Configures platform-specific optimization flags and target triples for `x86_64-unknown-linux-gnu` (`--target-cpu=x86-64-v3`), `aarch64-unknown-linux-gnu` (`--target-cpu=neoverse-n1`), and macOS (`--target-cpu=apple-m1`), alongside sanitizers and `-Werror` enforcement on CI builds [bazel/internal/BUILD.bazel:165-192]().
*   **`mojo_toolchain`**: Registers the source-built Mojo compiler toolchain (`//Mojo/tools/mojo`) with `rules_mojo` [bazel/internal/BUILD.bazel:194-211]().
*   **`python_extension_name_toolchain`**: Supplies extension suffix variables (`$(PYTHON_EXTENSION_NAME)`) for building nanobind C++ extensions across Linux and macOS [bazel/internal/BUILD.bazel:223-230]().

Sources: [bazel/internal/BUILD.bazel:165-230](), [MODULE.bazel:44-49]()

---

## External Dependencies, Bzlmod, and Patch Infrastructure

Repository-level external dependencies are declared via Bzlmod in `bazel/common.MODULE.bazel` [bazel/common.MODULE.bazel:1-157]() and `MODULE.bazel` [MODULE.bazel:1-55](), managing external rulesets such as `rules_mojo`, `rules_python`, `rules_pycross`, `rules_mypy`, `rules_rs`, and `grpc`.

### Patch Management and Overrides
Because third-party modules often require custom modifications for hermetic builds or platform support, explicit patches are applied via `archive_override` and `single_version_override`:
*   **Rules Overrides**: Custom patches such as `rules_mojo_toolchain.patch` and `rules_mojo_bitcode_libs.patch` adapt `rules_mojo` to support embedding generated `.bc` bitcode libraries [bazel/common.MODULE.bazel:46-64]().
*   **Rust & MyPy Patches**: Overrides for `rules_mypy` apply fixes for stub files and transitive dependency resolution during type analysis [bazel/common.MODULE.bazel:120-138](), while `rules_rs` links interface libraries correctly [bazel/common.MODULE.bazel:98-110]().

### Dependency & Patch Mapping Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Deps["Declare External Bazel Modules"]
        NL_Patch["Apply Rules Mojo Bitcode Patch"]
        NL_Crates["Import Rust KV Workspace Crates"]
    end

    subgraph "Code Entity Space"
        NL_Deps --> CE_Mod["bazel_dep() in bazel/common.MODULE.bazel:3"]
        NL_Patch --> CE_Patch["rules_mojo_bitcode_libs.patch in bazel/common.MODULE.bazel:58"]
        NL_Crates --> CE_Crate["crate.from_cargo() in MODULE.bazel:14"]
    end
```
Sources: [bazel/common.MODULE.bazel:1-157](), [MODULE.bazel:1-55]()

---

## Linting Infrastructure, Testing Runners, and Formatting Rules

Code quality, formatting, and test executions are governed by automated linting scripts, specialized test wrappers, and configuration definitions.

### Testing Architecture
*   **Pytest Test Runner**: `bazel/internal/pytest_runner.py` acts as a hermetic test entry point under Bazel, handling HuggingFace cache directory configurations, thread limits, PyTorch GPU memory allocations (`__set_torch_memory_limit`), and automatic LLDB/debugging environment setup on failure [bazel/internal/pytest_runner.py:43-160]().

Sources: [bazel/internal/pytest_runner.py:43-197]()

---

## Repository Governance (`CODEOWNERS`)

The `.github/CODEOWNERS` file establishes granular code ownership and review requirements across subsystems [.github/CODEOWNERS:1-73]():
*   **Global Governance**: Global maintainers oversee the root repository (`* @modular/public-repo-maintainers`) [.github/CODEOWNERS:1-1]().
*   **SDLC & Infrastructure**: Subsystem teams govern build infrastructure and toolchains (`@modular/sdlc` for `.bazel*`, `bazel*`, and tool configurations) [.github/CODEOWNERS:10-12]().
*   **Subsystem Boundaries**: Specialized routing handles components such as `/AsyncRT/` (`@modular/runtime`) [.github/CODEOWNERS:74-74](), Mojo compiler sources (`@modular/mojo-compiler`), and Mojo standard library sources (`@modular/stdlib`) [.github/CODEOWNERS:82-99]().

Sources: [.github/CODEOWNERS:1-128]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [max/python/max/benchmark/BUILD.bazel](max/python/max/benchmark/BUILD.bazel)
- [max/python/max/benchmark/benchmark_shared/BUILD.bazel](max/python/max/benchmark/benchmark_shared/BUILD.bazel)
- [max/python/max/benchmark/benchmark_shared/backend_names.py](max/python/max/benchmark/benchmark_shared/backend_names.py)
- [max/python/max/benchmark/benchmark_shared/datasets/_tokenizer_pool.py](max/python/max/benchmark/benchmark_shared/datasets/_tokenizer_pool.py)
- [max/python/max/benchmark/benchmark_shared/datasets/distribution.py](max/python/max/benchmark/benchmark_shared/datasets/distribution.py)
- [max/python/max/benchmark/benchmark_shared/datasets/image_augmentation.py](max/python/max/benchmark/benchmark_shared/datasets/image_augmentation.py)
- [max/python/max/benchmark/benchmark_shared/datasets/interface.py](max/python/max/benchmark/benchmark_shared/datasets/interface.py)
- [max/python/max/benchmark/benchmark_shared/datasets/turn_profile.py](max/python/max/benchmark/benchmark_shared/datasets/turn_profile.py)
- [max/python/max/benchmark/benchmark_shared/model_csv.py](max/python/max/benchmark/benchmark_shared/model_csv.py)
- [max/python/max/benchmark/benchmark_shared/utils.py](max/python/max/benchmark/benchmark_shared/utils.py)
- [max/python/max/benchmark/benchmarking_mixed_images.md](max/python/max/benchmark/benchmarking_mixed_images.md)
- [max/python/max/benchmark/results_to_csv.py](max/python/max/benchmark/results_to_csv.py)
- [max/python/max/benchmark/sweep_benchmark_serving.py](max/python/max/benchmark/sweep_benchmark_serving.py)
- [max/python/max/benchmark/sweep_benchmark_serving_result_utils.py](max/python/max/benchmark/sweep_benchmark_serving_result_utils.py)
- [max/tests/tests/benchmark/BUILD.bazel](max/tests/tests/benchmark/BUILD.bazel)
- [max/tests/tests/benchmark/benchmark_fakes.py](max/tests/tests/benchmark/benchmark_fakes.py)
- [max/tests/tests/benchmark/test_benchmark_datasets_functional.py](max/tests/tests/benchmark/test_benchmark_datasets_functional.py)
- [max/tests/tests/benchmark/test_benchmark_distribution.py](max/tests/tests/benchmark/test_benchmark_distribution.py)
- [max/tests/tests/benchmark/test_benchmark_shared_utils.py](max/tests/tests/benchmark/test_benchmark_shared_utils.py)
- [max/tests/tests/benchmark/test_image_augmentation.py](max/tests/tests/benchmark/test_image_augmentation.py)
- [max/tests/tests/benchmark/test_model_csv.py](max/tests/tests/benchmark/test_model_csv.py)
- [max/tests/tests/benchmark/test_response_format_augmentation.py](max/tests/tests/benchmark/test_response_format_augmentation.py)
- [max/tests/tests/benchmark/test_results_to_csv.py](max/tests/tests/benchmark/test_results_to_csv.py)
- [max/tests/tests/benchmark/test_sse.py](max/tests/tests/benchmark/test_sse.py)
- [max/tests/tests/benchmark/test_sweep_benchmark_serving.py](max/tests/tests/benchmark/test_sweep_benchmark_serving.py)
- [max/tests/tests/benchmark/test_sweep_benchmark_serving_result_utils.py](max/tests/tests/benchmark/test_sweep_benchmark_serving_result_utils.py)
- [max/tests/tests/benchmark/test_text_to_video_payload.py](max/tests/tests/benchmark/test_text_to_video_payload.py)

</details>



This page provides a high-level overview of the development tools, testing frameworks, and benchmarking utilities used throughout the Modular repository. These tools support both the Mojo language core and the MAX AI inference platform, enabling performance tuning, autotuning, integration validation, and developer productivity [max/kernels/benchmarks/autotune/BUILD.bazel:1-58]() [max/kernels/benchmarks/misc/comparison/BUILD.bazel:1-12]().

Modular organizes specialized tooling into clear layers, with this page serving as a parent index linking to detailed child pages:

- [Benchmarking Framework](#51-benchmarking-framework) — Mojo benchmark API, kernel autotuning (`kbench`/`kprofile`/`kdiff`), GPU kernel benchmarks, serving benchmark suites (TTFT, ITL, TPOT, sweeps, datasets), and result-processing utilities [max/python/max/benchmark/sweep_benchmark_serving.py:104-142]() [max/python/max/benchmark/results_to_csv.py:102-184]().
- [Integration Testing Infrastructure](#52-integration-testing-infrastructure) — CPU/GPU test organization, Bazel test targets and resource constraints, kernel fuzzing, and MAX Engine API test suites [max/tests/tests/benchmark/BUILD.bazel:9-32]().
- [Examples and Documentation](#53-examples-and-documentation) — GPU programming examples, custom ops, MAX Graph examples, PyTorch custom ops, offline inference, diffusion examples, and docs site structure [max/python/max/benchmark/benchmarking_mixed_images.md:1-36]().
- [MAX Engine Python API](#54-max-engine-python-api) — Python-facing MAX Engine API including `InferenceSession`, `Model`, `Tensor`, Device, DType, driver layer, profiler/tracing, and PyTorch integration.
- [Kernel Extensibility and Custom Ops](#55-kernel-extensibility-and-custom-ops) — Extensibility layer for writing custom Mojo kernels that integrate with the MAX graph compiler (`ManagedTensorSlice`, `TensorSpec`, `IOSpec`).
- [Experimental APIs (Eager Tensor, Interpreter Ops, Cascade)](#56-experimental-apis-eager-tensor-interpreter-ops-cascade) — Experimental and eager-execution surfaces including `max.experimental` tensor/Module/functional APIs and the Cascade distributed serving prototype.

---

## 5.1 Benchmarking Framework

Performance is a first-class citizen in the Modular ecosystem. The repository contains comprehensive infrastructure for low-level kernel timing, autotuning code generation, and high-level serving throughput analysis [max/python/max/benchmark/sweep_benchmark_serving.py:104-142]() [max/python/max/benchmark/results_to_csv.py:102-184]().

- **Serving Sweeps & CLI Runners**: Orchestrated via modules like `sweep_benchmark_serving.py`, which manages parameter sweeps across concurrency levels, handles dataset validation, and integrates with result publication sinks [max/python/max/benchmark/sweep_benchmark_serving.py:104-142]().
- **Result Post-Processing**: Tools like `results_to_csv.py` and `model_csv.py` flatten rich benchmark JSON blobs into structured CSV reports using configurable column profiles and grouping flags [max/python/max/benchmark/results_to_csv.py:102-184]().
- **Process Pooling & Tokenization**: Heavy components utilize helper utilities such as `TokenizerPool` to offload pure-Python tokenization and session building to dedicated worker processes [max/python/max/benchmark/benchmark_shared/datasets/_tokenizer_pool.py:149-167]().

For details, see [Benchmarking Framework](#5.1).

**Sources:**
[max/python/max/benchmark/sweep_benchmark_serving.py:104-142](), [max/python/max/benchmark/results_to_csv.py:102-184](), [max/python/max/benchmark/benchmark_shared/datasets/_tokenizer_pool.py:149-167]()

---

## 5.2 Integration Testing Infrastructure

The repository uses Bazel to orchestrate a robust testing matrix across hardware targets (CPU, NVIDIA GPUs, AMD CDNA4), validating low-level numerical correctness, precision limits, and end-to-end inference APIs [max/tests/tests/benchmark/BUILD.bazel:9-54]().

- **Test Suite Organization & Fuzzing**: Kernel and serving tests verify correctness across varied data patterns, scale distributions, and concurrency constraints [max/tests/tests/benchmark/BUILD.bazel:9-54]() [max/tests/tests/benchmark/test_sweep_benchmark_serving.py:141-154]().
- **Bazel Test Target Integration**: Build rules define automated binary tests, thread-capped worker pools, and platform compatibility constraints (`target_compatible_with`) for specialized hardware [max/tests/tests/benchmark/BUILD.bazel:18-32]().

For details, see [Integration Testing Infrastructure](#5.2).

**Sources:**
[max/tests/tests/benchmark/BUILD.bazel:9-54](), [max/tests/tests/benchmark/test_sweep_benchmark_serving.py:141-154]()

---

## 5.3 Examples and Documentation

The repository provides structured examples and setup utilities to lower the barrier for developers building custom apps, running inference, and bringing new models to the platform.

- **GPU & Custom Op Examples**: Demonstrates writing hardware-accelerated code, integrating PyTorch custom ops, and utilizing MAX Graph builders.
- **Documentation Structure & Workloads**: Guides developers through configuring serving parameters, mixing multi-modal payloads (e.g., image augmentation fractions) [max/python/max/benchmark/benchmarking_mixed_images.md:21-36](), and executing offline evaluations.

For details, see [Examples and Documentation](#5.3).

**Sources:**
[max/python/max/benchmark/benchmarking_mixed_images.md:21-36]()

---

## 5.4 MAX Engine Python API

The MAX Engine is exposed to Python through a high-performance driver layer designed for benchmarking, graph compilation, and production serving.

- **InferenceSession & Pipeline Integration**: Pipelines orchestrate inference loops, managing states like paged KV caches and compiling neural network modules into optimized hardware executables.
- **Driver and Profiling Layer**: Built-in support for device buffers, tracing context managers, and PyTorch integration via the `max.experimental.torch` bindings.

For details, see [MAX Engine Python API](#5.4).

**Sources:**
[max/python/max/benchmark/BUILD.bazel:5-33]()

---

## 5.5 Kernel Extensibility and Custom Ops

Developers can extend the MAX Graph compiler by writing custom Mojo kernels that integrate directly into inference pipelines.

- **Managed Tensors & Specs**: Custom operations utilize `ManagedTensorSlice`, `TensorSpec`, and `IOSpec` structures to ensure layout compatibility across hardware backends.
- **Compiler Directives**: Facilitates user-defined op registration, tile tensor adapters, and low-level kernel dispatch.

For details, see [Kernel Extensibility and Custom Ops](#5.5).

**Sources:**
[max/python/max/benchmark/BUILD.bazel:5-33]()

---

## 5.6 Experimental APIs (Eager Tensor, Interpreter Ops, Cascade)

Experimental and eager-execution surfaces allow developers to prototype models outside of strict static graph compilation.

- **Eager Tensor & Functional APIs**: The `max.experimental` namespace provides eager tensor operations, `Module` abstractions, and sharding utilities.
- **Interpreter & Cascade**: Offers runtime realization contexts, interpreter op caches, and the Cascade distributed serving prototype.

For details, see [Experimental APIs (Eager Tensor, Interpreter Ops, Cascade)](#5.6).

**Sources:**
[max/python/max/benchmark/BUILD.bazel:5-33]()

---

# Bridging Natural Language Space to Code Entity Space

## Benchmark Sweep Orchestration and Result Export Pipeline

This diagram maps benchmarking command-line operations and sweep configurations to the corresponding Python execution modules and output processing targets.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Sweep["Execute Serving Concurrency Sweep"]
        NL_Export["Convert Result JSON to Summary CSV"]
        NL_Pool["Offload Tokenizer Work to Worker Pool"]
    end

    subgraph "Code_Entity_Space"
        CE_Sweep["sweep_benchmark_serving.py"] --> CE_Run["run_sweep"]
        CE_Csv["results_to_csv.py"] --> CE_ModelCsv["model_csv.py"]
        CE_Pool["TokenizerPool"] --> CE_Init["_init_encoder"]
    end

    NL_Sweep -.-> CE_Sweep
    NL_Export -.-> CE_Csv
    NL_Pool -.-> CE_Pool
```
**Sources:** [max/python/max/benchmark/sweep_benchmark_serving.py:104-142](), [max/python/max/benchmark/results_to_csv.py:102-184](), [max/python/max/benchmark/benchmark_shared/datasets/_tokenizer_pool.py:149-167]()

## Integration Test Verification Pipeline

This diagram maps integration test targets and timeout configurations to their corresponding Bazel build rules and test modules.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_TestRun["Run Benchmark Integration Test Suite"]
        NL_Caps["Cap Tokenizer Spawn Threads"]
        NL_Verify["Validate Percentile Output Rules"]
    end

    subgraph "Code_Entity_Space"
        CE_Build["BUILD.bazel"] --> CE_Target["modular_py_test"]
        CE_Env["MAX_BENCHMARK_MAX_TOKENIZER_THREADS"] --> CE_Arg["tests"]
        CE_Val["validate_sweep_serving_percentiles"] --> CE_TestUtil["test_sweep_benchmark_serving_result_utils.py"]
    end

    NL_TestRun -.-> CE_Target
    NL_Caps -.-> CE_Env
    NL_Verify -.-> CE_Val
```
**Sources:** [max/tests/tests/benchmark/BUILD.bazel:9-54](), [max/tests/tests/benchmark/test_sweep_benchmark_serving_result_utils.py:24-35]()

---

# Page: Benchmarking Framework

# Benchmarking Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [max/kernels/benchmarks/algorithm/parallelize_overhead.mojo](max/kernels/benchmarks/algorithm/parallelize_overhead.mojo)
- [max/kernels/benchmarks/autotune/BUILD.bazel](max/kernels/benchmarks/autotune/BUILD.bazel)
- [max/kernels/benchmarks/autotune/README_kprofile.md](max/kernels/benchmarks/autotune/README_kprofile.md)
- [max/kernels/benchmarks/autotune/kbench.py](max/kernels/benchmarks/autotune/kbench.py)
- [max/kernels/benchmarks/autotune/kbench_model.py](max/kernels/benchmarks/autotune/kbench_model.py)
- [max/kernels/benchmarks/autotune/kdiff.py](max/kernels/benchmarks/autotune/kdiff.py)
- [max/kernels/benchmarks/autotune/kplot.py](max/kernels/benchmarks/autotune/kplot.py)
- [max/kernels/benchmarks/autotune/kprofile.py](max/kernels/benchmarks/autotune/kprofile.py)
- [max/kernels/benchmarks/autotune/tests/sample_failure.mojo](max/kernels/benchmarks/autotune/tests/sample_failure.mojo)
- [max/kernels/benchmarks/autotune/tests/test_crash.yaml](max/kernels/benchmarks/autotune/tests/test_crash.yaml)
- [max/kernels/benchmarks/autotune/tests/test_kbench.py](max/kernels/benchmarks/autotune/tests/test_kbench.py)
- [max/kernels/benchmarks/autotune/tests/test_timeout.yaml](max/kernels/benchmarks/autotune/tests/test_timeout.yaml)
- [max/kernels/benchmarks/autotune/utils.py](max/kernels/benchmarks/autotune/utils.py)
- [max/kernels/benchmarks/gpu/linalg/bench_dequant_mxfp4_stack.mojo](max/kernels/benchmarks/gpu/linalg/bench_dequant_mxfp4_stack.mojo)
- [max/kernels/benchmarks/misc/blackwell_bench/BUILD.bazel](max/kernels/benchmarks/misc/blackwell_bench/BUILD.bazel)
- [max/kernels/benchmarks/misc/blackwell_bench/wheels.bzl](max/kernels/benchmarks/misc/blackwell_bench/wheels.bzl)
- [max/kernels/benchmarks/misc/comparison/BUILD.bazel](max/kernels/benchmarks/misc/comparison/BUILD.bazel)
- [max/kernels/benchmarks/misc/comparison/bench_amd_mx_gemm.py](max/kernels/benchmarks/misc/comparison/bench_amd_mx_gemm.py)
- [max/kernels/benchmarks/misc/comparison/bench_amd_mx_gemm.yaml](max/kernels/benchmarks/misc/comparison/bench_amd_mx_gemm.yaml)
- [max/kernels/benchmarks/misc/utils/bench_vllm_flashinfer_attention.py](max/kernels/benchmarks/misc/utils/bench_vllm_flashinfer_attention.py)
- [max/kernels/benchmarks/misc/utils/cutlass_profiler_parser.py](max/kernels/benchmarks/misc/utils/cutlass_profiler_parser.py)
- [max/kernels/src/internal_utils/__init__.mojo](max/kernels/src/internal_utils/__init__.mojo)
- [max/kernels/test/gpu/linalg/test_mxfp6_grouped_matmul_amd_kernels.mojo](max/kernels/test/gpu/linalg/test_mxfp6_grouped_matmul_amd_kernels.mojo)
- [max/kernels/test/gpu/linalg/test_mxfp6_matmul_amd.mojo](max/kernels/test/gpu/linalg/test_mxfp6_matmul_amd.mojo)
- [max/kernels/test/internal_utils/test_dispatch.mojo](max/kernels/test/internal_utils/test_dispatch.mojo)
- [max/python/max/benchmark/BUILD.bazel](max/python/max/benchmark/BUILD.bazel)
- [max/python/max/benchmark/benchmark_serving.py](max/python/max/benchmark/benchmark_serving.py)
- [max/python/max/benchmark/benchmark_shared/BUILD.bazel](max/python/max/benchmark/benchmark_shared/BUILD.bazel)
- [max/python/max/benchmark/benchmark_shared/backend_metric_names.py](max/python/max/benchmark/benchmark_shared/backend_metric_names.py)
- [max/python/max/benchmark/benchmark_shared/backend_names.py](max/python/max/benchmark/benchmark_shared/backend_names.py)
- [max/python/max/benchmark/benchmark_shared/config.py](max/python/max/benchmark/benchmark_shared/config.py)
- [max/python/max/benchmark/benchmark_shared/datasets/__init__.py](max/python/max/benchmark/benchmark_shared/datasets/__init__.py)
- [max/python/max/benchmark/benchmark_shared/datasets/_tokenizer_pool.py](max/python/max/benchmark/benchmark_shared/datasets/_tokenizer_pool.py)
- [max/python/max/benchmark/benchmark_shared/datasets/agentic_code.py](max/python/max/benchmark/benchmark_shared/datasets/agentic_code.py)
- [max/python/max/benchmark/benchmark_shared/datasets/all.py](max/python/max/benchmark/benchmark_shared/datasets/all.py)
- [max/python/max/benchmark/benchmark_shared/datasets/artificial_analysis.py](max/python/max/benchmark/benchmark_shared/datasets/artificial_analysis.py)
- [max/python/max/benchmark/benchmark_shared/datasets/distribution.py](max/python/max/benchmark/benchmark_shared/datasets/distribution.py)
- [max/python/max/benchmark/benchmark_shared/datasets/image_augmentation.py](max/python/max/benchmark/benchmark_shared/datasets/image_augmentation.py)
- [max/python/max/benchmark/benchmark_shared/datasets/instruct_coder.py](max/python/max/benchmark/benchmark_shared/datasets/instruct_coder.py)
- [max/python/max/benchmark/benchmark_shared/datasets/interface.py](max/python/max/benchmark/benchmark_shared/datasets/interface.py)
- [max/python/max/benchmark/benchmark_shared/datasets/multiturn_distribution_fit.py](max/python/max/benchmark/benchmark_shared/datasets/multiturn_distribution_fit.py)
- [max/python/max/benchmark/benchmark_shared/datasets/nemotron_opencode.py](max/python/max/benchmark/benchmark_shared/datasets/nemotron_opencode.py)
- [max/python/max/benchmark/benchmark_shared/datasets/random.py](max/python/max/benchmark/benchmark_shared/datasets/random.py)
- [max/python/max/benchmark/benchmark_shared/datasets/registry.py](max/python/max/benchmark/benchmark_shared/datasets/registry.py)
- [max/python/max/benchmark/benchmark_shared/datasets/turn_profile.py](max/python/max/benchmark/benchmark_shared/datasets/turn_profile.py)
- [max/python/max/benchmark/benchmark_shared/datasets/types.py](max/python/max/benchmark/benchmark_shared/datasets/types.py)
- [max/python/max/benchmark/benchmark_shared/metrics.py](max/python/max/benchmark/benchmark_shared/metrics.py)
- [max/python/max/benchmark/benchmark_shared/model_csv.py](max/python/max/benchmark/benchmark_shared/model_csv.py)
- [max/python/max/benchmark/benchmark_shared/multi_turn.py](max/python/max/benchmark/benchmark_shared/multi_turn.py)
- [max/python/max/benchmark/benchmark_shared/percentile_metrics.py](max/python/max/benchmark/benchmark_shared/percentile_metrics.py)
- [max/python/max/benchmark/benchmark_shared/request.py](max/python/max/benchmark/benchmark_shared/request.py)
- [max/python/max/benchmark/benchmark_shared/result_groups.py](max/python/max/benchmark/benchmark_shared/result_groups.py)
- [max/python/max/benchmark/benchmark_shared/server_metrics.py](max/python/max/benchmark/benchmark_shared/server_metrics.py)
- [max/python/max/benchmark/benchmark_shared/serving_metrics.py](max/python/max/benchmark/benchmark_shared/serving_metrics.py)
- [max/python/max/benchmark/benchmark_shared/serving_result_output.py](max/python/max/benchmark/benchmark_shared/serving_result_output.py)
- [max/python/max/benchmark/benchmark_shared/single_turn.py](max/python/max/benchmark/benchmark_shared/single_turn.py)
- [max/python/max/benchmark/benchmark_shared/utils.py](max/python/max/benchmark/benchmark_shared/utils.py)
- [max/python/max/benchmark/benchmarking_mixed_images.md](max/python/max/benchmark/benchmarking_mixed_images.md)
- [max/python/max/benchmark/results_to_csv.py](max/python/max/benchmark/results_to_csv.py)
- [max/python/max/benchmark/sweep_benchmark_serving.py](max/python/max/benchmark/sweep_benchmark_serving.py)
- [max/python/max/benchmark/sweep_benchmark_serving_result_utils.py](max/python/max/benchmark/sweep_benchmark_serving_result_utils.py)
- [max/tests/integration/architectures/qwen2_5vl/tests/test_get_rope_index.py](max/tests/integration/architectures/qwen2_5vl/tests/test_get_rope_index.py)
- [max/tests/integration/architectures/qwen3vl/test_vision_functions.py](max/tests/integration/architectures/qwen3vl/test_vision_functions.py)
- [max/tests/integration/test_common/distance_metrics.py](max/tests/integration/test_common/distance_metrics.py)
- [max/tests/integration/test_common/verify_utils.py](max/tests/integration/test_common/verify_utils.py)
- [max/tests/tests/benchmark/BUILD.bazel](max/tests/tests/benchmark/BUILD.bazel)
- [max/tests/tests/benchmark/benchmark_fakes.py](max/tests/tests/benchmark/benchmark_fakes.py)
- [max/tests/tests/benchmark/test_benchmark_config.py](max/tests/tests/benchmark/test_benchmark_config.py)
- [max/tests/tests/benchmark/test_benchmark_datasets.py](max/tests/tests/benchmark/test_benchmark_datasets.py)
- [max/tests/tests/benchmark/test_benchmark_datasets_functional.py](max/tests/tests/benchmark/test_benchmark_datasets_functional.py)
- [max/tests/tests/benchmark/test_benchmark_distribution.py](max/tests/tests/benchmark/test_benchmark_distribution.py)
- [max/tests/tests/benchmark/test_benchmark_requests.py](max/tests/tests/benchmark/test_benchmark_requests.py)
- [max/tests/tests/benchmark/test_benchmark_server_metrics.py](max/tests/tests/benchmark/test_benchmark_server_metrics.py)
- [max/tests/tests/benchmark/test_benchmark_serving.py](max/tests/tests/benchmark/test_benchmark_serving.py)
- [max/tests/tests/benchmark/test_benchmark_shared_utils.py](max/tests/tests/benchmark/test_benchmark_shared_utils.py)
- [max/tests/tests/benchmark/test_calculate_metrics.py](max/tests/tests/benchmark/test_calculate_metrics.py)
- [max/tests/tests/benchmark/test_image_augmentation.py](max/tests/tests/benchmark/test_image_augmentation.py)
- [max/tests/tests/benchmark/test_metrics.py](max/tests/tests/benchmark/test_metrics.py)
- [max/tests/tests/benchmark/test_model_csv.py](max/tests/tests/benchmark/test_model_csv.py)
- [max/tests/tests/benchmark/test_multi_turn.py](max/tests/tests/benchmark/test_multi_turn.py)
- [max/tests/tests/benchmark/test_response_format_augmentation.py](max/tests/tests/benchmark/test_response_format_augmentation.py)
- [max/tests/tests/benchmark/test_result_groups.py](max/tests/tests/benchmark/test_result_groups.py)
- [max/tests/tests/benchmark/test_results_to_csv.py](max/tests/tests/benchmark/test_results_to_csv.py)
- [max/tests/tests/benchmark/test_serving_result_output.py](max/tests/tests/benchmark/test_serving_result_output.py)
- [max/tests/tests/benchmark/test_single_turn.py](max/tests/tests/benchmark/test_single_turn.py)
- [max/tests/tests/benchmark/test_sse.py](max/tests/tests/benchmark/test_sse.py)
- [max/tests/tests/benchmark/test_sweep_benchmark_serving.py](max/tests/tests/benchmark/test_sweep_benchmark_serving.py)
- [max/tests/tests/benchmark/test_sweep_benchmark_serving_result_utils.py](max/tests/tests/benchmark/test_sweep_benchmark_serving_result_utils.py)
- [max/tests/tests/benchmark/test_text_to_video_payload.py](max/tests/tests/benchmark/test_text_to_video_payload.py)

</details>



## Purpose and Scope

The Benchmarking Framework provides comprehensive infrastructure for measuring performance both at the Mojo language level and the MAX AI platform kernel and serving layers. It supports precise timing and throughput benchmarking for Mojo code (via `benchmark.run`, `Bench`, and `BenchConfig`), kernel autotuning and profiling frameworks (`kbench`, `kprofile`, `kdiff`), GPU kernel benchmarks, and an end-to-end online serving benchmark suite (`max/python/max/benchmark/benchmark_serving.py`) that tracks metrics such as Time to First Token (TTFT), Inter-Token Latency (ITL), Time Per Output Token (TPOT), workload sweeps, and dataset-driven request generation.

This page covers:
- Mojo standard library benchmarking APIs and throughput tracking.
- The MAX kernel autotuning harness (`kbench`), parameter spaces, and code generation (`max/kernels/benchmarks/autotune/BUILD.bazel`).
- Serving throughput benchmarking infrastructure, configuration models (`ServingBenchmarkConfig`), request drivers, and GPU/CPU metric recording.
- Dataset integration and parallel tokenization pools (`TokenizerPool`).

Sources: [mojo/stdlib/std/benchmark/bencher.mojo:13-19](), [max/kernels/benchmarks/autotune/kbench_model.py:1-43](), [max/python/max/benchmark/benchmark_serving.py:14-145](), [max/python/max/benchmark/benchmark_shared/config.py:14-86](), [max/python/max/benchmark/benchmark_shared/request.py:14-52]()

---

## Mojo Standard Library Benchmarking

Mojo provides built-in benchmarking utilities within its standard library to measure function execution time and throughput, supporting both simple quick checks and advanced multi-iteration workloads.

### Core Components and APIs

| Interface | Description | Use Case |
| :--- | :--- | :--- |
| `benchmark.run()` | Performs quick timing of a provided function with automatic iteration heuristics. | Simple quick checks of function execution time. |
| `Bench` class | Represents a named benchmark, allowing batch runs and reporting of throughput metrics. | Complex benchmarking suites with rich metrics. |
| `BenchConfig` class | Configuration for benchmark runs including iteration limits and runtime constraints. | Fine-grained control over benchmark running criteria. |
| `BenchMetric` | Defines throughput op-codes (elements, bytes, flops). | Standardizing throughput units across kernels. |

The `BenchMetric` struct provides standard definitions for throughput measurements, such as arithmetic rate (`GFLOPS/s`) and data movement (`GB/s`) [mojo/stdlib/std/benchmark/bencher.mojo:37-60]().

### Throughput Measurement
The `ThroughputMeasure` struct records a metric and its associated count [mojo/stdlib/std/benchmark/bencher.mojo:161-168](). It computes final throughput rates via `compute(elapsed_sec: Float64)` which returns a `Float64` value expressed in the units defined by `BenchMetric` [mojo/stdlib/std/benchmark/bencher.mojo:216-222]().

Sources: [mojo/stdlib/std/benchmark/bencher.mojo:38-67](), [mojo/stdlib/std/benchmark/bencher.mojo:162-169](), [mojo/stdlib/std/benchmark/benchmark.mojo:1-50]()

---

## MAX Kernel Autotuning and Benchmarking (`kbench`)

The `kbench` subsystem is a Python-based autotuning and benchmarking framework targeting MAX operators, such as matrix multiplications (matmul), multi-head attention (MHA), and reduction kernels.

### Architectural Overview

Title: "KBench Autotuning and Execution Architecture"
```mermaid
graph TD
    subgraph InputLayer ["Input Layer"]
        YAML["YAMLConfig[yaml]"]
        CLI["CLIParameters"]
    end

    subgraph SpecManagement ["Spec Management"]
        Spec["Spec[kbench_model.py]"]
        SpecInstance["SpecInstance[kbench_model.py]"]
    end

    subgraph CoreBenchmarking ["Core Benchmarking"]
        Scheduler["Scheduler[kbench.py]"]
        KbenchCache["KbenchCache[kbench_model.py]"]
    end

    subgraph ExecutionLayer ["Execution Layer"]
        MojoBin["mojo_binary()"]
        RunCmd["_run_cmdline()"]
        Wrapper["_WRAPPER_SOURCE"]
    end

    subgraph OutputAnalysis ["Output & Analysis"]
        ResultsCSV["ResultsCSV"]
        KPlot["kplot.py Visualizer"]
        KProfile["kprofile.py Profiler"]
    end

    YAML --> Spec
    CLI --> Spec
    Spec --> SpecInstance
    SpecInstance --> Scheduler
    Scheduler --> KbenchCache
    Scheduler --> MojoBin
    MojoBin --> RunCmd
    RunCmd --> ResultsCSV
    ResultsCSV --> KPlot
    ResultsCSV --> KProfile
```
Sources: [max/kernels/benchmarks/autotune/kbench_model.py:92-110](), [max/kernels/benchmarks/autotune/kbench_model.py:128-174](), [max/kernels/benchmarks/autotune/kbench_model.py:186-200]()

### Key Classes and Roles

| Component | Description |
| :--- | :--- |
| `SpecInstance` | Represents a specific shape and parameter set for a kernel run instance [max/kernels/benchmarks/autotune/kbench_model.py:128-140](). |
| `Lang` | Abstraction for supported languages (`mojo`, `python`) and their execution wrappers [max/kernels/benchmarks/autotune/kbench_model.py:176-181](). |
| `Param` | Manages parameter definitions and CLI argument generation for generated drivers [max/kernels/benchmarks/autotune/kbench_model.py:222-235](). |
| `ProcessOutput` | Container for command execution results, capturing stdout, stderr, and return codes [max/kernels/benchmarks/autotune/kbench_model.py:114-125](). |

Sources: [max/kernels/benchmarks/autotune/kbench_model.py:114-235]()

---

## Serving Benchmark Suite & Workload Engine

The online serving benchmark suite (`max/python/max/benchmark/benchmark_serving.py`) measures end-to-end performance, scalability, and resource utilization for MAX model servers and OpenAI-compatible endpoints [max/python/max/benchmark/benchmark_serving.py:14-169]().

### Request Flow and Metrics Pipeline

Title: "Serving Benchmark Request and Metrics Flow"
```mermaid
graph LR
    RequestDriver["RequestDriver[request.py]"] -- "POST /v1/chat/completions" --> Server["MAX Server"]
    Server -- "ServerTokenStats" --> RequestDriver
    
    subgraph MetricsComputation ["Metrics Computation"]
        ThroughputMetrics["ThroughputMetrics[metrics.py]"]
        PercentileMetrics["PercentileMetrics[percentile_metrics.py]"]
        ConfidenceInfo["ConfidenceInfo[percentile_metrics.py]"]
    end
    
    RequestDriver --> ThroughputMetrics
    ThroughputMetrics --> PercentileMetrics
    PercentileMetrics --> ConfidenceInfo
```
Sources: [max/python/max/benchmark/benchmark_shared/request.py:91-135](), [max/python/max/benchmark/benchmark_shared/metrics.py:135-174](), [max/python/max/benchmark/benchmark_shared/percentile_metrics.py:40-47]()

### Key Serving Metrics and Calculations
- **Throughput**: Calculated for tokens per second and requests per second. Percentiles are reversed for throughput (where p99 corresponds to the bottom 1% performance) [max/python/max/benchmark/benchmark_shared/metrics.py:135-184]().
- **TTFT (Time to First Token)**: Latency from request submission until the first generated token arrives [max/python/max/benchmark/benchmark_shared/metrics.py:128-128]().
- **ITL (Inter-Token Latency)**: Duration between successive token arrivals [max/python/max/benchmark/benchmark_shared/metrics.py:124-124]().
- **TPOT (Time Per Output Token)**: Average duration per generated token after the first. The framework tracks two distinct definitions:
    - Per-request TPOT (`tpot_ms`): `(latency - ttft) / (output_len - 1)` [max/tests/tests/benchmark/test_calculate_metrics.py:125-128]().
    - Per-step TPOT (`step_tpot_ms`): Collected directly from individual chunk/step iteration timestamps [max/tests/tests/benchmark/test_calculate_metrics.py:122-124]().
- **Confidence Intervals**: 95% confidence intervals are computed via `compute_confidence_info` to verify statistical reliability [max/python/max/benchmark/benchmark_shared/percentile_metrics.py:40-47]().

### Configuration and Supported Backends
The benchmark suite supports multiple inference engines and serving backends, including `modular`, `vllm`, `sglang`, and `atom`, and maps prefix cache clearing endpoints using `CACHE_RESET_ENDPOINT_MAP` [max/python/max/benchmark/benchmark_shared/config.py:60-70]().

The configuration model `ServingBenchmarkConfig` manages model selection, tokenizers, datasets, concurrency levels, and request rates [max/python/max/benchmark/benchmark_shared/config.py:162-187](). Command-line parsing and YAML config file loading are handled through `cyclopts` and `ConfigFileModel` [max/python/max/benchmark/benchmark_serving.py:42-43](), [max/tests/tests/benchmark/test_benchmark_config.py:113-138]().

Sources: [max/python/max/benchmark/benchmark_serving.py:14-169](), [max/python/max/benchmark/benchmark_shared/config.py:60-70](), [max/python/max/benchmark/benchmark_shared/metrics.py:135-184](), [max/tests/tests/benchmark/test_calculate_metrics.py:122-128]()

---

## Dataset Infrastructure and Tokenizer Pools

The framework provides a robust dataset registry and parallel tokenization pipelines to process prompts without blocking test execution [max/tests/tests/benchmark/test_benchmark_datasets.py:27-50]().

| Dataset Class | Purpose |
| :--- | :--- |
| `ShareGPTBenchmarkDataset` | Multi-turn chat conversations derived from ShareGPT [max/tests/tests/benchmark/test_benchmark_datasets.py:46-46](). |
| `ArxivSummarizationBenchmarkDataset` | Long-context scientific paper summarization benchmarks [max/tests/tests/benchmark/test_benchmark_datasets.py:31-31](). |
| `SyntheticPixelBenchmarkDataset` | Synthetic image and video generation prompt workloads [max/tests/tests/benchmark/test_benchmark_datasets.py:48-48](). |
| `LocalImageBenchmarkDataset` | Local image-augmented benchmarking inputs [max/tests/tests/benchmark/test_benchmark_datasets.py:38-38](). |
| `ChatJudgeBenchmarkDataset` | Multi-turn dialogue evaluation samples [max/python/max/benchmark/benchmark_shared/datasets/chat_judge.py:60-66](). |
| `RandomBenchmarkDataset` | Randomly generated synthetic token length distributions [max/python/max/benchmark/benchmark_shared/datasets/random.py:1-25](). |

The `TokenizerPool` and initializer `_init_encoder` handle parallel dataset tokenization across spawned background processes to prevent bottlenecks [max/tests/tests/benchmark/test_benchmark_datasets.py:54-57](), [max/tests/tests/benchmark/test_benchmark_datasets.py:168-190]().

Sources: [max/tests/tests/benchmark/test_benchmark_datasets.py:27-57](), [max/tests/tests/benchmark/test_benchmark_datasets.py:168-190]()

---

## Autotune YAML Configuration and Codegen Integration

Kernel autotuning relies on YAML manifests that define parameter grids and search spaces for high-performance operations [max/kernels/benchmarks/autotune/BUILD.bazel:33-58]().

```yaml
# Example Structure (Tuning Table)
- name: "sm100_fp8_tuning"
  manifest: "tuning_table_sm100_fp8.yaml"
  snippet: "tuning_fp8.mojo.snippet"
  target: "tuning_configs.mojo"
  markers: ["BEGIN-TUNING-LIST-SM100-FP8", "END-TUNING-LIST-SM100-FP8"]
```

The `tuning_codegen` binary parses these manifests and validates or updates the respective `tuning_configs.mojo` files, ensuring that kernel dispatch paths use optimal tile and layout parameters [max/kernels/benchmarks/autotune/BUILD.bazel:14-22](), [max/kernels/benchmarks/autotune/BUILD.bazel:60-74]().

Sources: [max/kernels/benchmarks/autotune/BUILD.bazel:14-74](), [max/kernels/benchmarks/autotune/BUILD.bazel:136-150]()

---

# Page: Integration Testing Infrastructure

# Integration Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazel/internal/find_tests_missing_on_ci.py](bazel/internal/find_tests_missing_on_ci.py)
- [bazel/pip/pydeps/BUILD.bazel](bazel/pip/pydeps/BUILD.bazel)
- [bazel/pip/pydeps/pydeps_test.py](bazel/pip/pydeps/pydeps_test.py)
- [bazel/pip/pydeps/test_pydeps_xml.py](bazel/pip/pydeps/test_pydeps_xml.py)
- [max/kernels/test/gpu/fuzz/BUILD.bazel](max/kernels/test/gpu/fuzz/BUILD.bazel)
- [max/kernels/test/gpu/fuzz/README.md](max/kernels/test/gpu/fuzz/README.md)
- [max/kernels/test/gpu/fuzz/corpus/argsort/argsort_pass_n257_ascending0_dist0_data_seed12345.json](max/kernels/test/gpu/fuzz/corpus/argsort/argsort_pass_n257_ascending0_dist0_data_seed12345.json)
- [max/kernels/test/gpu/fuzz/corpus/argsort/argsort_pass_n512_ascending1_dist0_data_seed12345.json](max/kernels/test/gpu/fuzz/corpus/argsort/argsort_pass_n512_ascending1_dist0_data_seed12345.json)
- [max/kernels/test/gpu/fuzz/corpus/megaffn_nvfp4/megaffn_nvfp4_pass_one_hot_rows2006_spin64_launches4.json](max/kernels/test/gpu/fuzz/corpus/megaffn_nvfp4/megaffn_nvfp4_pass_one_hot_rows2006_spin64_launches4.json)
- [max/kernels/test/gpu/fuzz/corpus/topk_topp_masked_probs/topk_topp_masked_probs_pass_d221185_dist0_k0_rows8_temp_milli1000_top_p_milli1000.json](max/kernels/test/gpu/fuzz/corpus/topk_topp_masked_probs/topk_topp_masked_probs_pass_d221185_dist0_k0_rows8_temp_milli1000_top_p_milli1000.json)
- [max/kernels/test/gpu/fuzz/corpus/topk_topp_masked_probs/topk_topp_masked_probs_pass_d8193_dist4_k0_rows24_temp_milli0_top_p_milli188.json](max/kernels/test/gpu/fuzz/corpus/topk_topp_masked_probs/topk_topp_masked_probs_pass_d8193_dist4_k0_rows24_temp_milli0_top_p_milli188.json)
- [max/kernels/test/gpu/fuzz/corpus/topk_topp_sampling_dist/topk_topp_sampling_dist_pass_d200064_dist1_k0_min_p_milli0_rows40_seed7919_temp_milli1000_top_p_milli950.json](max/kernels/test/gpu/fuzz/corpus/topk_topp_sampling_dist/topk_topp_sampling_dist_pass_d200064_dist1_k0_min_p_milli0_rows40_seed7919_temp_milli1000_top_p_milli950.json)
- [max/kernels/test/gpu/fuzz/corpus/topk_topp_sampling_dist/topk_topp_sampling_dist_pass_d2_dist5_k0_min_p_milli0_rows192_seed123_temp_milli1000_top_p_milli1000.json](max/kernels/test/gpu/fuzz/corpus/topk_topp_sampling_dist/topk_topp_sampling_dist_pass_d2_dist5_k0_min_p_milli0_rows192_seed123_temp_milli1000_top_p_milli1000.json)
- [max/kernels/test/gpu/fuzz/corpus/topk_topp_sampling_dist/topk_topp_sampling_dist_pass_d3_dist0_k0_min_p_milli149_rows1_seed0_temp_milli500_top_p_milli951.json](max/kernels/test/gpu/fuzz/corpus/topk_topp_sampling_dist/topk_topp_sampling_dist_pass_d3_dist0_k0_min_p_milli149_rows1_seed0_temp_milli500_top_p_milli951.json)
- [max/kernels/test/gpu/fuzz/fuzz.py](max/kernels/test/gpu/fuzz/fuzz.py)
- [max/kernels/test/gpu/fuzz/fuzz_argsort.mojo](max/kernels/test/gpu/fuzz/fuzz_argsort.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_block_scaled_mxfp8.mojo](max/kernels/test/gpu/fuzz/fuzz_block_scaled_mxfp8.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_ep_combine.mojo](max/kernels/test/gpu/fuzz/fuzz_ep_combine.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_fused_qk_rms_norm.mojo](max/kernels/test/gpu/fuzz/fuzz_fused_qk_rms_norm.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_fused_qk_rope.mojo](max/kernels/test/gpu/fuzz/fuzz_fused_qk_rope.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_fused_qkv_index_matmul_mxfp8.mojo](max/kernels/test/gpu/fuzz/fuzz_fused_qkv_index_matmul_mxfp8.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_fused_qkv_matmul_mxfp8.mojo](max/kernels/test/gpu/fuzz/fuzz_fused_qkv_matmul_mxfp8.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_fused_rope_rmsnorm.mojo](max/kernels/test/gpu/fuzz/fuzz_fused_rope_rmsnorm.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_grouped_matmul_mxfp8.mojo](max/kernels/test/gpu/fuzz/fuzz_grouped_matmul_mxfp8.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_mha_causal.mojo](max/kernels/test/gpu/fuzz/fuzz_mha_causal.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_mla_decode.mojo](max/kernels/test/gpu/fuzz/fuzz_mla_decode.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_mxfp8_quantize.mojo](max/kernels/test/gpu/fuzz/fuzz_mxfp8_quantize.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_sparse_indexer.mojo](max/kernels/test/gpu/fuzz/fuzz_sparse_indexer.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_topk_topp_masked_probs.mojo](max/kernels/test/gpu/fuzz/fuzz_topk_topp_masked_probs.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_topk_topp_sampling_dist.mojo](max/kernels/test/gpu/fuzz/fuzz_topk_topp_sampling_dist.mojo)
- [max/kernels/test/gpu/fuzz/run_nightly_fuzz.sh](max/kernels/test/gpu/fuzz/run_nightly_fuzz.sh)
- [max/kernels/test/gpu/nn/test_argsort.mojo](max/kernels/test/gpu/nn/test_argsort.mojo)
- [max/python/max/_entrypoints/BUILD.bazel](max/python/max/_entrypoints/BUILD.bazel)
- [max/python/max/_entrypoints/cli/quant_error_report.py](max/python/max/_entrypoints/cli/quant_error_report.py)
- [max/python/max/_entrypoints/cli/quantize.py](max/python/max/_entrypoints/cli/quantize.py)
- [max/python/max/_entrypoints/pipelines.py](max/python/max/_entrypoints/pipelines.py)
- [max/python/max/nn/common_layers/quant_ops.py](max/python/max/nn/common_layers/quant_ops.py)
- [max/python/max/nn/common_layers/quant_tensor.py](max/python/max/nn/common_layers/quant_tensor.py)
- [max/python/max/nn/legacy/quant_config.py](max/python/max/nn/legacy/quant_config.py)
- [max/python/max/pipelines/weights/BUILD.bazel](max/python/max/pipelines/weights/BUILD.bazel)
- [max/python/max/pipelines/weights/checkpoint_files.py](max/python/max/pipelines/weights/checkpoint_files.py)
- [max/python/max/pipelines/weights/fp4_quantization.py](max/python/max/pipelines/weights/fp4_quantization.py)
- [max/python/max/pipelines/weights/fp6_quantization.py](max/python/max/pipelines/weights/fp6_quantization.py)
- [max/python/max/pipelines/weights/quantize_checkpoint.py](max/python/max/pipelines/weights/quantize_checkpoint.py)
- [max/python/max/pipelines/weights/quantize_checkpoint_main.py](max/python/max/pipelines/weights/quantize_checkpoint_main.py)
- [max/python/max/pipelines/weights/rounding_error.py](max/python/max/pipelines/weights/rounding_error.py)
- [max/python/max/pipelines/weights/rounding_error_main.py](max/python/max/pipelines/weights/rounding_error_main.py)
- [max/tests/integration/cli/test_pipelines_cli_help.py](max/tests/integration/cli/test_pipelines_cli_help.py)
- [max/tests/integration/nn/BUILD.bazel](max/tests/integration/nn/BUILD.bazel)
- [max/tests/integration/nn/module_v3/BUILD.bazel](max/tests/integration/nn/module_v3/BUILD.bazel)
- [max/tests/integration/nn/module_v3/test_grouped_matmul_silu_nvfp4_gpu.py](max/tests/integration/nn/module_v3/test_grouped_matmul_silu_nvfp4_gpu.py)
- [max/tests/integration/nn/module_v3/test_hyper_connection_gpu.py](max/tests/integration/nn/module_v3/test_hyper_connection_gpu.py)
- [max/tests/integration/nn/module_v3/test_linear_fp8_gpu.py](max/tests/integration/nn/module_v3/test_linear_fp8_gpu.py)
- [max/tests/integration/nn/module_v3/test_moe_gpu.py](max/tests/integration/nn/module_v3/test_moe_gpu.py)
- [max/tests/integration/nn/test_fused_qkv_mxfp8_matmul_gpu.py](max/tests/integration/nn/test_fused_qkv_mxfp8_matmul_gpu.py)
- [max/tests/integration/nn/test_grouped_matmul_swiglu_nvfp4_gpu.py](max/tests/integration/nn/test_grouped_matmul_swiglu_nvfp4_gpu.py)
- [max/tests/integration/nn/test_swiglu_nvfp4_graph_capture_mwe_gpu.py](max/tests/integration/nn/test_swiglu_nvfp4_graph_capture_mwe_gpu.py)
- [max/tests/integration/unorganized/BUILD.bazel](max/tests/integration/unorganized/BUILD.bazel)
- [max/tests/integration/unorganized/compare_fusion_errors.py](max/tests/integration/unorganized/compare_fusion_errors.py)
- [max/tests/integration/unorganized/fusion_error_scenarios.py](max/tests/integration/unorganized/fusion_error_scenarios.py)
- [max/tests/integration/unorganized/test_fusion_error_messages.py](max/tests/integration/unorganized/test_fusion_error_messages.py)
- [max/tests/tests/kv_cache/test_mxfp8_matmul.py](max/tests/tests/kv_cache/test_mxfp8_matmul.py)
- [max/tests/tests/nn/module_v3/quant_layers/conftest.py](max/tests/tests/nn/module_v3/quant_layers/conftest.py)
- [max/tests/tests/nn/module_v3/quant_layers/test_quant_linear.py](max/tests/tests/nn/module_v3/quant_layers/test_quant_linear.py)
- [max/tests/tests/nn/module_v3/quant_layers/test_quant_moe.py](max/tests/tests/nn/module_v3/quant_layers/test_quant_moe.py)
- [max/tests/tests/nn/module_v3/quant_layers/test_quant_ops.py](max/tests/tests/nn/module_v3/quant_layers/test_quant_ops.py)
- [max/tests/tests/nn/module_v3/quant_layers/test_quant_tensor.py](max/tests/tests/nn/module_v3/quant_layers/test_quant_tensor.py)
- [max/tests/tests/pipelines/lib/test_quantize_layers.py](max/tests/tests/pipelines/lib/test_quantize_layers.py)
- [max/tests/tests/pipelines/test_fp4_quantization.py](max/tests/tests/pipelines/test_fp4_quantization.py)
- [max/tests/tests/pipelines/test_fp6_quantization.py](max/tests/tests/pipelines/test_fp6_quantization.py)
- [max/tests/tests/pipelines/test_quantize_checkpoint.py](max/tests/tests/pipelines/test_quantize_checkpoint.py)
- [max/tests/tests/pipelines/test_rounding_error.py](max/tests/tests/pipelines/test_rounding_error.py)

</details>



## Purpose and Scope

This document details the integration testing infrastructure in the Modular codebase, focusing on test organization and management across CPU and GPU environments. It covers how test targets are configured with Bazel, how resource constraints and platform compatibility are enforced, how kernel fuzzing operates via `max/kernels/test/gpu/fuzz/fuzz.py` [max/kernels/test/gpu/fuzz/fuzz.py:13-38](), and how these tests integrate with serving and engine validation suites.

---

## Test Organization Structure

The integration tests are organized according to functionality and platform specificity, supporting modular and scalable validation efforts across various hardware architectures (such as NVIDIA Hopper/Blackwell, AMD CDNA, and Apple Silicon).

### Test Categories and Directory Structure

```mermaid
graph TB
    subgraph "Kernel & Fuzz Infrastructure"
        FUZZ["python3 max/kernels/test/gpu/fuzz/fuzz.py"]
        FUZZ_BUILD["fuzz_build_test max/kernels/test/gpu/fuzz/BUILD.bazel"]
        NN_KERN["nn_gpu_tests max/tests/integration/nn/BUILD.bazel"]
    end

    subgraph "Integration & Serving Suites"
        SERVE_INT["tests-pure-hf max/tests/integration/unorganized/BUILD.bazel"]
        PIPELINE_INT["nn_tests max/tests/integration/nn/BUILD.bazel"]
    end

    subgraph "Metrics & Verification"
        MODULE_V3["tests max/tests/integration/nn/module_v3/BUILD.bazel"]
        QUANT_OPS["test_quant_ops.py max/tests/tests/nn/module_v3/quant_layers/test_quant_ops.py"]
    end

    FUZZ -->|Orchestrates Subprocesses| NN_KERN
    FUZZ_BUILD -->|Compile-Guards| FUZZ
    PIPELINE_INT -->|Validates MLPs and Convs| SERVE_INT
    QUANT_OPS -->|Verifies Quantization Predicates| MODULE_V3
```

Sources:
[max/kernels/test/gpu/fuzz/BUILD.bazel:20-60](),
[max/kernels/test/gpu/fuzz/fuzz.py:13-37](),
[max/tests/integration/nn/BUILD.bazel:74-201](),
[max/tests/integration/nn/module_v3/BUILD.bazel:10-69](),
[max/tests/integration/unorganized/BUILD.bazel:79-117]()

The GPU kernel tests validate low-level hardware compute blocks:
- **Fuzzing Infrastructure**: Resides in `max/kernels/test/gpu/fuzz/`, utilizing a Python orchestrator (`fuzz.py`) to drive Mojo-based boundary tests [max/kernels/test/gpu/fuzz/fuzz.py:13-37](). Compile-guards such as `fuzz_build_test` and `fuzz_build_test_mi355` ensure all fuzz targets remain buildable in the Bazel graph across architectures [max/kernels/test/gpu/fuzz/BUILD.bazel:20-72]().
- **GEMM & Linear Algebra**: Located in kernel test suites, including grouped matmul and block-scaled FP8/FP4 kernels.
- **NN & Attention**: Covered under `max/tests/integration/nn/` and kernel test suites, covering MHA, MLA, normalization, and convolutions with architecture-specific constraints (`//:has_gpu`, `//:b200_gpu`) [max/tests/integration/nn/BUILD.bazel:139-201]().
- **Communication & State Space**: Validating multi-GPU collectives and state-space models like Mamba-2 SSD scans (`fuzz_mamba2_ssd_scan.mojo.test`) [max/kernels/test/gpu/fuzz/BUILD.bazel:152-177]().

Sources:
[max/kernels/test/gpu/fuzz/BUILD.bazel:20-177](),
[max/kernels/test/gpu/fuzz/fuzz.py:13-37](),
[max/tests/integration/nn/BUILD.bazel:139-201]()

---

## Bazel Test Targets, Rules, and Resource Constraints

Integration tests are managed using Bazel with configuration rules that specify test size, execution properties, and platform compatibility constraints.

### Test Rule Types and Attributes

- **`mojo_test`**: Compiles and executes Mojo-native kernel tests, filecheck tests, and GPU unit tests with customized `exec_properties` and `target_compatible_with` clauses [max/kernels/test/gpu/fuzz/BUILD.bazel:91-113]().
- **`modular_py_test`**: Wraps Python integration tests for serving architectures, CLI entrypoints, and pipeline orchestrations [max/tests/integration/nn/BUILD.bazel:74-117](), [max/tests/integration/unorganized/BUILD.bazel:79-117]().
- **`modular_eager_py_test`**: Specialized eager test macro for validating model components and tensor operations under simulated or real execution contexts [max/tests/integration/nn/module_v3/BUILD.bazel:10-69]().

### Hardware Constraints and Resource Management
GPU tests enforce memory bounds using `exec_properties` to avoid OOM crashes on shared runners, and restrict execution via `target_compatible_with` or `gpu_constraints`:
- `"test.resources:gpu-memory"`: Allocates specific GPU memory requirements (e.g., `"1"` to `"8"` GB depending on the kernel and state pool dimensions) [max/kernels/test/gpu/fuzz/BUILD.bazel:160-162](), [max/tests/integration/nn/BUILD.bazel:165-167](), [max/tests/integration/nn/module_v3/BUILD.bazel:120-122]().
- `target_compatible_with`: Filters targets based on available hardware, using selectors like `//:has_gpu`, `//:b200_gpu`, `//:mi355_gpu`, or excluding Apple GPU via `@platforms//os:macos` when Metal constraints apply [max/kernels/test/gpu/fuzz/BUILD.bazel:168-172](), [max/tests/integration/nn/BUILD.bazel:96-100]().

Sources:
[max/kernels/test/gpu/fuzz/BUILD.bazel:99-172](),
[max/tests/integration/nn/BUILD.bazel:96-100](),
[max/tests/integration/nn/module_v3/BUILD.bazel:51-55]()

---

## Kernel Fuzzing Infrastructure

The kernel-level fuzzing system uses a Python orchestrator (`fuzz.py`) [max/kernels/test/gpu/fuzz/fuzz.py:13-37]() working alongside Mojo kernel harness files (`_fuzz.mojo`) [max/kernels/test/gpu/fuzz/BUILD.bazel:76-89]() to search input spaces, enforce boundary constraints, and run checks against multiple correctness oracles.

### Fuzz Orchestration Architecture

```mermaid
graph LR
    subgraph "Python Control Plane"
        FP["python3 fuzz.py max/kernels/test/gpu/fuzz/fuzz.py"]
        FT["FuzzTarget Registry"]
    end

    subgraph "Execution Process Boundary"
        MJ["_fuzz.mojo max/kernels/test/gpu/fuzz/_fuzz.mojo"]
        KER["fuzz_argsort.mojo.test max/kernels/test/gpu/fuzz/BUILD.bazel"]
        ORC["Oracle Verification memcheck / ref / determinism"]
    end

    FP -->|Invokes Subprocess mode single| MJ
    FT -->|Configures target attributes| FP
    MJ -->|Drives target execution| KER
    KER -->|Outputs checked by| ORC
```

Sources:
[max/kernels/test/gpu/fuzz/BUILD.bazel:76-113](),
[max/kernels/test/gpu/fuzz/fuzz.py:58-76](),
[max/kernels/test/gpu/fuzz/README.md:11-28]()

### Key Oracles and Execution Modes
The orchestrator supports a rich set of oracles selectable via `--oracle` [max/kernels/test/gpu/fuzz/README.md:112-140]():
- **`memcheck` / `initcheck`**: Compute Sanitizer integrations with device pools disabled to isolate exact line OOB reads and uninitialized memory access [max/kernels/test/gpu/fuzz/README.md:130-140]().
- **`ref`**: Compares output tensors against a high-precision host or reference implementation [max/kernels/test/gpu/fuzz/README.md:115-117]().
- **`contract`**: Injects NaN/Inf/denormal values to ensure invariant propagation rules hold (e.g., softmax output bounds) [max/kernels/test/gpu/fuzz/README.md:118-120]().
- **`determinism` / `schedule`**: Validates bit-stability across multiple re-runs (`--rerun`) or forced split-K decompositions to detect race conditions [max/kernels/test/gpu/fuzz/README.md:121-125]().
- **`redzone` / `poison`**: Uses memory poisoning to catch uninitialized reads [max/kernels/test/gpu/fuzz/README.md:135-140]().

Sources:
[max/kernels/test/gpu/fuzz/fuzz.py:13-37](),
[max/kernels/test/gpu/fuzz/README.md:11-140]()

---

## MAX Engine API and Pipeline Test Suites

The MAX integration suite verifies high-level serving pipelines, metrics emitters, model execution workflows, and specialized quantization operator paths in both CPU and GPU environments [max/tests/integration/nn/BUILD.bazel:74-117](), [max/tests/integration/unorganized/BUILD.bazel:79-117]().

### Serving and Numerical Verification (`nn_tests`, `tests-pure-cpu`)
Integration tests in `max/tests/integration/nn/` and `max/tests/integration/unorganized/` validate Python-level graph construction, execution sessions, and hardware-specific fused kernels [max/tests/integration/nn/BUILD.bazel:74-201](), [max/tests/integration/unorganized/BUILD.bazel:79-117](). For instance, graph execution and quantization predicate tests check operators like `quant_ops.is_fp8_block_quantized` against expected numerical boundaries [max/tests/tests/nn/module_v3/quant_layers/test_quant_ops.py:66-83]().

```mermaid
graph TB
    subgraph "Python Integration Test Suite"
        TST["tests-pure-cpu max/tests/integration/unorganized/BUILD.bazel"]
        INF["InferenceSession max/python/max/engine/"]
        GRF["quant_ops max/python/max/nn/common_layers/quant_ops.py"]
    end

    subgraph "Kernel & Driver Execution"
        FQKV["EPDispatchPayload max/python/max/nn/common_layers/quant_ops.py"]
        PAGED["test_quant_ops.py max/tests/tests/nn/module_v3/quant_layers/test_quant_ops.py"]
        ACC["Device max/python/max/driver/"]
    end

    TST -->|Constructs Model Graph| GRF
    GRF -->|Lowers to Engine Session| INF
    INF -->|Dispatches Operator| FQKV
    FQKV -->|Validates Payload| PAGED
    PAGED -->|Executes via| ACC
```

Sources:
[max/tests/integration/unorganized/BUILD.bazel:79-117](),
[max/python/max/nn/common_layers/quant_ops.py:115-140](),
[max/tests/tests/nn/module_v3/quant_layers/test_quant_ops.py:66-83]()

---

# Page: Examples and Documentation

# Examples and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/mojo_feature_request.yaml](.github/ISSUE_TEMPLATE/mojo_feature_request.yaml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Kernels/lib/max_license/BUILD.bazel](Kernels/lib/max_license/BUILD.bazel)
- [LICENSE](LICENSE)
- [Licenses/APACHE_LICENSE](Licenses/APACHE_LICENSE)
- [Licenses/BUILD.bazel](Licenses/BUILD.bazel)
- [Licenses/MAX_LICENSE](Licenses/MAX_LICENSE)
- [Licenses/README.md](Licenses/README.md)
- [Licenses/Third-Party-Notices](Licenses/Third-Party-Notices)
- [Mojo/docs/compiler/WorkingInOSRepo.md](Mojo/docs/compiler/WorkingInOSRepo.md)
- [Mojo/examples/life/pixi.lock](Mojo/examples/life/pixi.lock)
- [Mojo/examples/operators/pixi.lock](Mojo/examples/operators/pixi.lock)
- [Mojo/examples/python-interop/pixi.lock](Mojo/examples/python-interop/pixi.lock)
- [Mojo/examples/testing/pixi.lock](Mojo/examples/testing/pixi.lock)
- [Mojo/pixi.lock](Mojo/pixi.lock)
- [Mojo/stdlib/test/math/test_erfc_cases.mojo](Mojo/stdlib/test/math/test_erfc_cases.mojo)
- [README.md](README.md)
- [bazel/docs/usage.md](bazel/docs/usage.md)
- [max/docs/site/develop/build-custom-ops.mdx](max/docs/site/develop/build-custom-ops.mdx)
- [max/docs/site/develop/custom-ops-matmul.mdx](max/docs/site/develop/custom-ops-matmul.mdx)
- [max/examples/custom_ops/benchmarks.mojo](max/examples/custom_ops/benchmarks.mojo)
- [max/examples/custom_ops/kernels/add_constant.mojo](max/examples/custom_ops/kernels/add_constant.mojo)
- [max/examples/custom_ops/kernels/add_one.mojo](max/examples/custom_ops/kernels/add_one.mojo)
- [max/examples/custom_ops/kernels/amd_helpers.mojo](max/examples/custom_ops/kernels/amd_helpers.mojo)
- [max/examples/custom_ops/kernels/fused_attention.mojo](max/examples/custom_ops/kernels/fused_attention.mojo)
- [max/examples/custom_ops/kernels/histogram.mojo](max/examples/custom_ops/kernels/histogram.mojo)
- [max/examples/custom_ops/kernels/image_pipeline.mojo](max/examples/custom_ops/kernels/image_pipeline.mojo)
- [max/examples/custom_ops/kernels/mandelbrot.mojo](max/examples/custom_ops/kernels/mandelbrot.mojo)
- [max/examples/custom_ops/kernels/matrix_multiplication.mojo](max/examples/custom_ops/kernels/matrix_multiplication.mojo)
- [max/examples/custom_ops/kernels/tensor_core_mma.mojo](max/examples/custom_ops/kernels/tensor_core_mma.mojo)
- [max/examples/custom_ops/kernels/top_k.mojo](max/examples/custom_ops/kernels/top_k.mojo)
- [max/examples/custom_ops/kernels/vector_addition.mojo](max/examples/custom_ops/kernels/vector_addition.mojo)
- [max/examples/custom_ops/matrix_multiplication.py](max/examples/custom_ops/matrix_multiplication.py)
- [max/examples/gpu-block-and-warp/pixi.lock](max/examples/gpu-block-and-warp/pixi.lock)
- [max/examples/gpu-functions/pixi.lock](max/examples/gpu-functions/pixi.lock)
- [max/examples/gpu-intro/pixi.lock](max/examples/gpu-intro/pixi.lock)
- [max/examples/music_generation/pixi.lock](max/examples/music_generation/pixi.lock)

</details>



## Purpose and Scope

This page details the example projects, documentation structure, and tutorial guides within the Modular repository (`https://github.com/modular/modular`). It covers hands-on implementations for Mojo GPU programming, custom operator optimization via `extensibility` (`max/examples/custom_ops/kernels/matrix_multiplication.mojo`), MAX Graph applications, PyTorch custom ops, offline inference, diffusion and music generation pipelines, alongside the `docs/` site layout and release documentation.

Sources: [`README.md:46-66`](), [`max/examples/custom_ops/kernels/matrix_multiplication.mojo:1-21`]()

---

## 1. Example Categories and Structure

The repository organizes examples into focused directories covering Mojo language features, GPU acceleration, and MAX AI platform pipelines.

### Mojo Language and GPU Examples

These demonstrate Mojo's capabilities in general-purpose programming and low-level hardware control:
- **GPU Introductory Examples**: Basic vector addition, kernel launch, and thread synchronization (`max/examples/gpu-intro/pixiserver`).
- **Advanced GPU Programming**: Block and warp-level primitives, thread coordination, and shared memory tiling (`max/examples/gpu-block-and-warp`).
- **Layouts and Tile Abstractions**: Demonstrating `TileTensor` configurations and layout transformations (`max/examples/layouts`).
- **GPU Functions**: Modular device function definitions and cooperative thread arrays [`max/examples/gpu-functions/pixi.lock:1-94`]().

Sources: [`max/examples/gpu-functions/pixi.lock:1-94`](), [`README.md:46-66`]()

---

## 2. GPU Programming & Custom Ops Optimization

The custom operator and GPU function examples walk through hardware-accelerated computation using Mojo and MAX Graph bindings, implementing multi-tiered optimization progressions from naive implementations to hardware-specific Tensor Core operations.

### Optimization Progression
1. **Naive CPU/GPU implementations**: Baseline performance analysis using naive matrix multiplication and elementwise routines, such as `naive_matrix_multiplication_cpu` [max/examples/custom_ops/kernels/matrix_multiplication.mojo:71-89]() and GPU baseline kernels [`max/examples/custom_ops/kernels/matrix_multiplication.mojo:98-164`]().
2. **Memory Coalescing**: Streamlining global memory access patterns via `TileTensor` layouts (`coalescing_matrix_multiplication`) [`max/examples/custom_ops/kernels/matrix_multiplication.mojo:176-195`]().
3. **Tensor Core (MMA) Utilization**: Interfacing directly with hardware matrix-multiply-accumulate units using `TensorCoreMMA` struct abstractions [`max/examples/custom_ops/kernels/tensor_core_mma.mojo:58-80`]().
4. **Hardware-Specific Scheduling**: Target-specific scheduling hints, barrier synchronization, and compiler directives.

Sources: [`max/examples/custom_ops/kernels/matrix_multiplication.mojo:71-195`](), [`max/examples/custom_ops/kernels/tensor_core_mma.mojo:58-80`]()

---

## 3. Diffusion and Offline Inference Pipelines

The pipeline and generation directories provide reference scripts for text, image, video, and audio generation workloads using modular model authoring frameworks:
- **Simple Offline Generation**: End-to-end inference utilizing model loading, tokenizer configuration, and generation iterators.
- **Music and Audio Generation**: Pipeline configuration and weight management for audio tasks [`max/examples/music_generation/pixi.lock:1-91`]().
- **Hugging Face Utilities**: Weight downloading, repository access validation, and cache lookups via `pixi.lock` environments [`max/examples/music_generation/pixi.lock:1-91`]().

Sources: [`max/examples/music_generation/pixi.lock:1-91`](), [`README.md:46-66`]()

---

## 4. Documentation Structure, Sidebars, and Bring-Up Guides

The `docs/` directory houses documentation built for Docusaurus, structured via sidebars, release notes, and OpenAPI definitions for REST endpoints.

### Site Layout and Navigation
- **REST API Reference**: Details OpenAI-compatible endpoints for text, image, video, and audio generation.
- **Release Documentation**: Archival and versioned release notes detailing new model architectures, hardware targets (such as AMD MI355 and NVIDIA B200), and optimizations.

Sources: [`README.md:46-66`]()

---

## 5. AI Coding Assistants, Context, and LLM Documentation

MAX supports developer acceleration via integrated tooling, specialized documentation, and strict environment configuration files:
- **Environment & Build Guidelines**: Managed via workspace configuration files and `pixi.lock` environments across GPU examples, custom operators, and serving modules [`max/examples/gpu-functions/pixi.lock:1-94`](), [`max/examples/music_generation/pixi.lock:1-91`]().

Sources: [`max/examples/gpu-functions/pixi.lock:1-94`](), [`max/examples/music_generation/pixi.lock:1-91`]()

---

## 6. Natural Language to Code Entity Mappings

### Diagram: GPU Custom Ops & Execution Space

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_GPU["GPU Custom Op Optimization"]
        NL_MMA["Tensor Core Matrix Multiplication"]
        NL_NAIVE["Naive Matrix Multiplication"]
    end

    subgraph "CodeEntitySpace"
        CE_GPU_FUNCS["max/examples/gpu-functions/pixi.lock"]
        CE_TENSOR_MMA["max/examples/custom_ops/kernels/tensor_core_mma.mojo"]
        CE_MATMUL["max/examples/custom_ops/kernels/matrix_multiplication.mojo"]
    end

    NL_GPU --> CE_GPU_FUNCS
    NL_MMA --> CE_TENSOR_MMA
    NL_NAIVE --> CE_MATMUL
```
Sources: [`max/examples/gpu-functions/pixi.lock:1-94`](), [`max/examples/custom_ops/kernels/tensor_core_mma.mojo:58-80`](), [`max/examples/custom_ops/kernels/matrix_multiplication.mojo:71-89`]()

### Diagram: Pipeline Weights & Documentation Infrastructure Space

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_README["Repository Platform Overview"]
        NL_MUSIC["Music and Audio Generation Pipeline"]
        NL_LOCK["Environment Lock Files"]
    end

    subgraph "CodeEntitySpace"
        CE_README["README.md"]
        CE_MUSIC["max/examples/music_generation/pixi.lock"]
        CE_GPULOCK["max/examples/gpu-functions/pixi.lock"]
    end

    NL_README --> CE_README
    NL_MUSIC --> CE_MUSIC
    NL_LOCK --> CE_GPULOCK
```
Sources: [`README.md:46-66`](), [`max/examples/music_generation/pixi.lock:1-91`](), [`max/examples/gpu-functions/pixi.lock:1-94`]()

---

# Page: MAX Engine Python API

# MAX Engine Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MLRT/include/MLRT/Driver/CAPI/DriverCAPI.h](MLRT/include/MLRT/Driver/CAPI/DriverCAPI.h)
- [MLRT/lib/Driver/CAPI/DriverCAPI.cpp](MLRT/lib/Driver/CAPI/DriverCAPI.cpp)
- [MLRT/unittests/Driver/CAPITest.cpp](MLRT/unittests/Driver/CAPITest.cpp)
- [MLRT/unittests/Driver/DriverCAPIHeaderCheck.c](MLRT/unittests/Driver/DriverCAPIHeaderCheck.c)
- [MLRT/unittests/Driver/MemoryManagerVMMTest.cpp](MLRT/unittests/Driver/MemoryManagerVMMTest.cpp)
- [Mojo/stdlib/std/memory/_poison.mojo](Mojo/stdlib/std/memory/_poison.mojo)
- [Mojo/stdlib/test/memory/uninit_check/BUILD.bazel](Mojo/stdlib/test/memory/uninit_check/BUILD.bazel)
- [Mojo/stdlib/test/memory/uninit_check/test_uninit_check_report_mode.mojo](Mojo/stdlib/test/memory/uninit_check/test_uninit_check_report_mode.mojo)
- [max/python/docs/driver.rst](max/python/docs/driver.rst)
- [max/python/docs/engine.rst](max/python/docs/engine.rst)
- [max/python/max/_core/driver.pyi](max/python/max/_core/driver.pyi)
- [max/python/max/_core/dtype.pyi](max/python/max/_core/dtype.pyi)
- [max/python/max/_core/engine.pyi](max/python/max/_core/engine.pyi)
- [max/python/max/_core/graph.pyi](max/python/max/_core/graph.pyi)
- [max/python/max/_core/max_license/include/_core/Driver/Buffer.h](max/python/max/_core/max_license/include/_core/Driver/Buffer.h)
- [max/python/max/_core/max_license/include/_core/Driver/Device.h](max/python/max/_core/max_license/include/_core/Driver/Device.h)
- [max/python/max/_core/max_license/lib/Driver/Buffer.cpp](max/python/max/_core/max_license/lib/Driver/Buffer.cpp)
- [max/python/max/_core/max_license/lib/Driver/Device.cpp](max/python/max/_core/max_license/lib/Driver/Device.cpp)
- [max/python/max/_core/max_license/modules/driver.cpp](max/python/max/_core/max_license/modules/driver.cpp)
- [max/python/max/_core/profiler.pyi](max/python/max/_core/profiler.pyi)
- [max/python/max/_core/safetensors.pyi](max/python/max/_core/safetensors.pyi)
- [max/python/max/driver/__init__.py](max/python/max/driver/__init__.py)
- [max/python/max/driver/buffer.py](max/python/max/driver/buffer.py)
- [max/python/max/dtype/dtype.py](max/python/max/dtype/dtype.py)
- [max/python/max/dtype/dtype_extension.py](max/python/max/dtype/dtype_extension.py)
- [max/python/max/engine/__init__.py](max/python/max/engine/__init__.py)
- [max/python/max/engine/_precompiled_mefs.py](max/python/max/engine/_precompiled_mefs.py)
- [max/python/max/engine/api.py](max/python/max/engine/api.py)
- [max/python/max/graph/dtype_promotion.py](max/python/max/graph/dtype_promotion.py)
- [max/python/max/graph/graph.py](max/python/max/graph/graph.py)
- [max/python/max/graph/ops/constant.py](max/python/max/graph/ops/constant.py)
- [max/python/max/graph/ops/sequence.py](max/python/max/graph/ops/sequence.py)
- [max/tests/integration/graph/test_debug_config.py](max/tests/integration/graph/test_debug_config.py)
- [max/tests/integration/graph/test_debug_config_integration.py](max/tests/integration/graph/test_debug_config_integration.py)
- [max/tests/integration/unorganized/test_dtype.py](max/tests/integration/unorganized/test_dtype.py)
- [max/tests/tests/driver/BUILD.bazel](max/tests/tests/driver/BUILD.bazel)
- [max/tests/tests/driver/accelerator_tests/test_buffer.py](max/tests/tests/driver/accelerator_tests/test_buffer.py)
- [max/tests/tests/driver/accelerator_tests/test_symmetric_pool.py](max/tests/tests/driver/accelerator_tests/test_symmetric_pool.py)
- [max/tests/tests/driver/test_buffer.py](max/tests/tests/driver/test_buffer.py)
- [max/tests/tests/driver/test_host_func.py](max/tests/tests/driver/test_host_func.py)
- [max/tests/tests/engine/BUILD.bazel](max/tests/tests/engine/BUILD.bazel)
- [max/tests/tests/engine/test_precompiled_mefs.py](max/tests/tests/engine/test_precompiled_mefs.py)
- [max/tests/tests/graph/conftest.py](max/tests/tests/graph/conftest.py)
- [max/tests/tests/graph/ops/test_constant.py](max/tests/tests/graph/ops/test_constant.py)
- [max/tests/tests/graph/ops/test_random.py](max/tests/tests/graph/ops/test_random.py)
- [max/tests/tests/graph/test_graph.py](max/tests/tests/graph/test_graph.py)
- [max/tests/tests/graph/utils/test_load_safetensors.py](max/tests/tests/graph/utils/test_load_safetensors.py)
- [max/tests/tests/profiler/BUILD.bazel](max/tests/tests/profiler/BUILD.bazel)
- [max/tests/tests/profiler/test_enum_tracing.py](max/tests/tests/profiler/test_enum_tracing.py)
- [max/tests/tests/profiler/test_profiling.py](max/tests/tests/profiler/test_profiling.py)
- [max/tests/tests/serve/scheduler/test_overlap_gpu.py](max/tests/tests/serve/scheduler/test_overlap_gpu.py)

</details>



The MAX Engine Python API provides a high-performance interface for AI model inference and tensor computations, bridging high-level Python workflows with the Mojo-based kernel execution runtime and the MAX Graph compiler. This page covers core classes such as `InferenceSession`, `Model`, `Tensor`, `Device`, `DType`, the driver layer, profiler/tracing infrastructure, PyTorch integration, and CLI entrypoints.

---

## Core Components and Data Flow

The API connects Python-level constructs with underlying Mojo and C++ execution engines. Below is a breakdown of the core classes and their roles in the codebase.

### Principal Components and Their Roles

| Entity Name         | Code Identifier                                | Role & Description                                                                                                  |
|---------------------|------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| **InferenceSession** | `max.engine.api.InferenceSession`               | Main entry point for loading models and managing execution, GPU profiling modes, and debug configurations. [max/python/max/engine/api.py:32-89]() |
| **Model**           | `max.engine.api.Model`                           | Represents a loaded, executable model. Supports inference with `execute()`, call signatures, and metadata inspection. [max/python/max/engine/api.py:120-170]() |
| **Tensor**          | `max.experimental.tensor.Tensor`                | High-level tensor abstraction supporting eager/lazy execution with automatic JIT compilation through MAX. [max/python/max/engine/api.py:45-46]() |
| **Device**          | `max.driver.Device`                              | Abstract base for hardware devices (`CPU`, `Accelerator`). Exposes synchronization, peer access, and utilization stats. [max/python/max/_core/driver.pyi:32-236]() |
| **Buffer**          | `max.driver.Buffer`                              | Low-level data storage on devices supporting DLPack interop, slicing, and scalar conversions. [max/python/max/driver/__init__.py:52-58]() |
| **CompiledModels**  | `max._core.engine.CompiledModels`                | Compiled model artifact container holding one or more submodel metadata objects (`ModelMetadata`). [max/python/max/_core/engine.pyi:69-84]() |

### System Architecture Diagram (Code Entity Mapping)

Title: "System Architecture Code Entity Mapping"

```mermaid
graph TD
    subgraph "Python API Space"
        IS["InferenceSession"] --> M["Model"]
        M --> EXEC["_Model_execute"]
    end

    subgraph "Driver and Memory Layer"
        EXEC --> BUF["Buffer"]
        BUF --> DEV["Device"]
        DEV --> CPU["CPU"]
        DEV --> ACC["Accelerator"]
    end

    subgraph "Core Engine Runtime"
        IS --> READ["read"]
        READ --> CM["CompiledModels"]
        EXEC --> CCORE["ModelExecute"]
    end
```

Sources:  
[max/python/max/engine/api.py:32-147](), [max/python/max/_core/driver.pyi:32-46](), [max/python/max/_core/engine.pyi:69-137](), [max/python/max/driver/__init__.py:52-58]()

---

## Model Execution and Graph Capture

The `Model` class handles executing inference and managing graph behaviors. 

### Execution Path and Contiguity Enforcement
- When executing inputs via `Model.execute(*args)`, every argument is checked for contiguity using `_raise_if_not_contiguous()` [max/python/max/engine/api.py:98-117](). Non-contiguous PyTorch tensors, NumPy arrays, or Buffers raise a `ValueError` requiring `.contiguous()` copies [max/python/max/engine/api.py:98-117]().
- Inputs are normalized into `max.driver.Buffer` instances: native `Buffer` objects pass through, DLPack arrays are wrapped via `Buffer.from_dlpack()`, and Python scalars are converted using model input metadata dtypes and target devices [max/python/max/engine/api.py:120-145]().
- The `_Model_execute` function is instrumented with `@traced` and invokes the underlying C++ model execution method `_execute_device_tensors()` [max/python/max/engine/api.py:120-147]().

### Graph Capture & Normalization
- Graph keys passed to capture functions are strictly validated via `_normalize_graph_key()`, ensuring they are non-boolean integers within `[0, 2^64 - 1]` [max/python/max/engine/api.py:170-175]().

Sources:  
[max/python/max/engine/api.py:98-175]()

---

## Driver and Device Layer

The `max.driver` module exposes hardware abstractions and zero-copy memory buffers.

### Device Subsystem
- The `Device` base class manages target hardware (`CPU` or `Accelerator`) [max/python/max/_core/driver.pyi:32-38]().
- Key methods and properties:
  - `can_access(other)`: Checks peer direct memory access between devices [max/python/max/_core/driver.pyi:48-67]().
  - `synchronize()`: Blocks until all enqueued device tasks complete [max/python/max/_core/driver.pyi:69-75]().
  - `api`, `architecture_name`, `model_name`: Hardware specifiers (e.g., `"cuda"`, `"sm_80"`, `"NVIDIA H100 80GB HBM3"`) [max/python/max/_core/driver.pyi:145-201]().
- The underlying driver layer includes C-ABI wrappers defined in `MLRT/include/MLRT/Driver/CAPI/DriverCAPI.h` which expose status codes (`M_DriverStatus`) and refcounted handles (`M_DriverDevice`, `M_DriverStream`, `M_DriverBuffer`) [MLRT/include/MLRT/Driver/CAPI/DriverCAPI.h:111-185]().

### Buffer Management and DLPack Interop
- `Buffer` supports views, in-place copies (`inplace_copy_from`), numpy interop, and DLPack ingestion [max/python/max/driver/__init__.py:52-58]().
- `launch_trace()` provides a context manager wrapping `begin_launch_trace()` and `take_launch_trace()` to record enqueued GPU operations for telemetry and debugging [max/python/max/driver/__init__.py:65-130]().

Sources:  
[max/python/max/_core/driver.pyi:32-236](), [max/python/max/driver/__init__.py:52-130](), [MLRT/include/MLRT/Driver/CAPI/DriverCAPI.h:111-185]()

---

## Profiler, Debugging, and Configuration

The engine exposes runtime debugging configurations and profiling instrumentation through `max._core.profiler` and `max.engine`.

### Profiling Infrastructure
- `Trace`: A context manager for creating profiling spans with optional colors [max/python/max/_core/profiler.pyi:18-44]().
- `start_capture()` and `stop_capture()`: Manage libkineto trace captures programmatically [max/python/max/_core/profiler.pyi:97-127]().
- `range_begin_with_id()` and `range_end()`: Correlate host-side work ranges (such as batch IDs) with accelerator device execution [max/python/max/_core/profiler.pyi:54-84]().

### GPU Profiling Modes
Controlled via `GPUProfilingMode` (`"off"`, `"on"`, `"detailed"`), GPU profiling sets instrumentation levels for NVIDIA Nsight Systems/Compute and NVTX markers [max/python/max/engine/api.py:73-91]().

### Debug Configuration Mechanisms
Debug flags (such as `nan_check`, `device_sync_mode`, `assert_level`) can be configured across three tiers with precedence:
1. Python API (`InferenceSession.debug.<flag> = True`)
2. Environment variable (`MODULAR_DEBUG=nan-check,device-sync-mode`)
3. Config file (`modular.cfg` under `[max-debug]`) [max/tests/integration/graph/test_debug_config_integration.py:13-25]()

Sources:  
[max/python/max/_core/profiler.pyi:18-156](), [max/python/max/engine/api.py:32-91](), [max/tests/integration/graph/test_debug_config_integration.py:13-25]()

---

## CLI Entrypoints and Pipeline Arguments

MAX CLI commands and pipelines utilize lazy option loading and structured configuration via pipeline arguments.

### Lazy Pipeline Options
- `WithLazyPipelineOptions` and `WithLazySamplingAndPipelineOptions` inherit from `click.Command` to defer loading heavy pipeline configurations until command help or execution is requested, minimizing CLI startup latency [max/python/max/_entrypoints/pipelines.py:66-141]().

### CLI Architecture Diagram (Code Entity Mapping)

Title: "CLI Architecture Code Entity Mapping"

```mermaid
graph TD
    subgraph "CLI Entrypoints"
        CLI["ModelGroup"] --> CMD["WithLazyPipelineOptions"]
        CMD --> PARSE["check_model_flag_conflict"]
    end

    subgraph "Pipeline Configuration"
        CMD --> PARGS["PipelineArgs"]
        PARGS --> NEST["_nest_flat_kwargs"]
        NEST --> CFG["ConfigFileModel"]
    end
```

Sources:  
[max/python/max/_entrypoints/pipelines.py:66-155]()

---

# End of Section 5.4: MAX Engine Python API

---

# Page: Kernel Extensibility and Custom Ops

# Kernel Extensibility and Custom Ops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GraphCompiler/test/kernels/declarative_invalid_stubs/declarative_invalid_kernels.mojo](GraphCompiler/test/kernels/declarative_invalid_stubs/declarative_invalid_kernels.mojo)
- [GraphCompiler/test/kernels/tensor_arg_trait_invalid_stubs/tensor_arg_trait_invalid_kernels.mojo](GraphCompiler/test/kernels/tensor_arg_trait_invalid_stubs/tensor_arg_trait_invalid_kernels.mojo)
- [GraphCompiler/test/kernels/tensor_arg_trait_stubs/tensor_arg_trait_kernels.mojo](GraphCompiler/test/kernels/tensor_arg_trait_stubs/tensor_arg_trait_kernels.mojo)
- [GraphCompiler/test/kernels/tile_rms_norm_stub.mojo](GraphCompiler/test/kernels/tile_rms_norm_stub.mojo)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/codegen-declarative-fused.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/codegen-declarative-fused.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/codegen-declarative-launch-mutable-input.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/codegen-declarative-launch-mutable-input.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/codegen-declarative-launch.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/codegen-declarative-launch.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/codegen-graph-blob-fused.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/codegen-graph-blob-fused.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/codegen-graph-blob-shared-operand.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/codegen-graph-blob-shared-operand.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/codegen-graph-blob.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/codegen-graph-blob.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/infra-import-tensor-arg-traits-invalid.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/infra-import-tensor-arg-traits-invalid.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/infra-lower-tensor-arg-stable.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/infra-lower-tensor-arg-stable.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/infra-lower-tensor-arg-traits.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/infra-lower-tensor-arg-traits.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/mogg-verify-kernels-declarative-errors.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/mogg-verify-kernels-declarative-errors.mlir)
- [MLRT/include/MLRT/Driver/DeviceContext/HALDeviceContext.h](MLRT/include/MLRT/Driver/DeviceContext/HALDeviceContext.h)
- [MLRT/lib/Driver/DeviceContext/HAL/HALDeviceContext.cpp](MLRT/lib/Driver/DeviceContext/HAL/HALDeviceContext.cpp)
- [MLRT/lib/Driver/DeviceContext/HAL/hal_device_context_exports.mojo](MLRT/lib/Driver/DeviceContext/HAL/hal_device_context_exports.mojo)
- [max/docs/site/develop/custom-kernels-pytorch.mdx](max/docs/site/develop/custom-kernels-pytorch.mdx)
- [max/examples/pytorch_custom_ops/operations/add_custom.mojo](max/examples/pytorch_custom_ops/operations/add_custom.mojo)
- [max/examples/pytorch_custom_ops/operations/fused_attention.mojo](max/examples/pytorch_custom_ops/operations/fused_attention.mojo)
- [max/examples/pytorch_custom_ops/operations/grayscale.mojo](max/examples/pytorch_custom_ops/operations/grayscale.mojo)
- [max/kernels/src/graph_compiler/builtin_kernels/_naive_tile_matmul.mojo](max/kernels/src/graph_compiler/builtin_kernels/_naive_tile_matmul.mojo)
- [max/kernels/src/graph_compiler/builtin_kernels/elementwise.mojo](max/kernels/src/graph_compiler/builtin_kernels/elementwise.mojo)
- [max/kernels/src/graph_compiler/builtin_primitives/primitives.mojo](max/kernels/src/graph_compiler/builtin_primitives/primitives.mojo)
- [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo](max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo)
- [max/kernels/src/nn/attention/operand_masks.mojo](max/kernels/src/nn/attention/operand_masks.mojo)
- [max/kernels/test/buffer/test_managed_tensor_slice.mojo](max/kernels/test/buffer/test_managed_tensor_slice.mojo)
- [max/kernels/test/buffer/test_naive_matmul.mojo](max/kernels/test/buffer/test_naive_matmul.mojo)
- [max/kernels/test/buffer/test_strsv.mojo](max/kernels/test/buffer/test_strsv.mojo)
- [max/kernels/test/gpu/device_context/test_device_graph_builder.mojo](max/kernels/test/gpu/device_context/test_device_graph_builder.mojo)
- [max/kernels/test/gpu/graph_compiler/test_mha_mixed_split_strided.mojo](max/kernels/test/gpu/graph_compiler/test_mha_mixed_split_strided.mojo)
- [max/kernels/test/gpu/kv_cache/test_ragged_matmul_native_views.mojo](max/kernels/test/gpu/kv_cache/test_ragged_matmul_native_views.mojo)
- [max/mojo/max/_driver/max_license/BUILD.bazel](max/mojo/max/_driver/max_license/BUILD.bazel)
- [max/mojo/max/_driver/max_license/device_context_dispatch/backend_names.mojo](max/mojo/max/_driver/max_license/device_context_dispatch/backend_names.mojo)
- [max/mojo/max/_driver/max_license/device_context_dispatch/graph_names.mojo](max/mojo/max/_driver/max_license/device_context_dispatch/graph_names.mojo)
- [max/mojo/max/_driver/max_license/device_context_hal/_amdgpu_hip_hal.mojo](max/mojo/max/_driver/max_license/device_context_hal/_amdgpu_hip_hal.mojo)
- [max/mojo/max/_driver/max_license/device_context_hal/_dcc_overlay.mojo](max/mojo/max/_driver/max_license/device_context_hal/_dcc_overlay.mojo)
- [max/mojo/max/_driver/max_license/device_context_hal/_nvidia_cuda_hal.mojo](max/mojo/max/_driver/max_license/device_context_hal/_nvidia_cuda_hal.mojo)
- [max/mojo/max/_driver/max_license/device_context_hal/device_context_hal.mojo](max/mojo/max/_driver/max_license/device_context_hal/device_context_hal.mojo)
- [max/mojo/max/_driver/max_license/device_context_hal/device_graph_hal.mojo](max/mojo/max/_driver/max_license/device_context_hal/device_graph_hal.mojo)
- [max/mojo/max/_plugin/_trait.mojo](max/mojo/max/_plugin/_trait.mojo)
- [max/mojo/max/gpu/host/__init__.mojo](max/mojo/max/gpu/host/__init__.mojo)
- [max/mojo/max/gpu/host/_legacy/__init__.mojo](max/mojo/max/gpu/host/_legacy/__init__.mojo)
- [max/mojo/max/gpu/host/_legacy/_amdgpu_hip.mojo](max/mojo/max/gpu/host/_legacy/_amdgpu_hip.mojo)
- [max/mojo/max/gpu/host/_legacy/_device_context_extras.mojo](max/mojo/max/gpu/host/_legacy/_device_context_extras.mojo)
- [max/mojo/max/gpu/host/_legacy/_device_context_metal.mojo](max/mojo/max/gpu/host/_legacy/_device_context_metal.mojo)
- [max/mojo/max/gpu/host/_legacy/_metal.mojo](max/mojo/max/gpu/host/_legacy/_metal.mojo)
- [max/mojo/max/gpu/host/_legacy/_nvidia_cuda.mojo](max/mojo/max/gpu/host/_legacy/_nvidia_cuda.mojo)
- [max/mojo/max/gpu/host/_legacy/device_context.mojo](max/mojo/max/gpu/host/_legacy/device_context.mojo)
- [max/mojo/max/gpu/host/_legacy/device_graph.mojo](max/mojo/max/gpu/host/_legacy/device_graph.mojo)
- [max/mojo/max/gpu/host/_overlay.mojo](max/mojo/max/gpu/host/_overlay.mojo)
- [max/mojo/max/gpu/host/device_context.mojo](max/mojo/max/gpu/host/device_context.mojo)
- [max/mojo/max/gpu/host/device_graph.mojo](max/mojo/max/gpu/host/device_graph.mojo)
- [max/tests/integration/Inputs/attention_mask_ops/attention_mask_ops.mojo](max/tests/integration/Inputs/attention_mask_ops/attention_mask_ops.mojo)
- [max/tests/integration/Inputs/flashinfer_fp4_gemm_ops/__init__.mojo](max/tests/integration/Inputs/flashinfer_fp4_gemm_ops/__init__.mojo)
- [max/tests/integration/Inputs/flashinfer_fp4_gemm_ops/dlpack.mojo](max/tests/integration/Inputs/flashinfer_fp4_gemm_ops/dlpack.mojo)
- [max/tests/integration/Inputs/flashinfer_fp4_gemm_ops/tvm_ffi.mojo](max/tests/integration/Inputs/flashinfer_fp4_gemm_ops/tvm_ffi.mojo)
- [max/tests/integration/Inputs/kernel_override_ops/BUILD.bazel](max/tests/integration/Inputs/kernel_override_ops/BUILD.bazel)
- [max/tests/integration/Inputs/kernel_override_ops/__init__.mojo](max/tests/integration/Inputs/kernel_override_ops/__init__.mojo)
- [max/tests/integration/Inputs/kernel_verification_ops/__init__.mojo](max/tests/integration/Inputs/kernel_verification_ops/__init__.mojo)
- [max/tests/integration/Inputs/test_user_op/user_inplace.mojo](max/tests/integration/Inputs/test_user_op/user_inplace.mojo)
- [max/tests/integration/Inputs/test_user_op/user_ops.mojo](max/tests/integration/Inputs/test_user_op/user_ops.mojo)
- [max/tests/integration/Inputs/test_user_op/user_ops_with_parameter_name_overload.mojo](max/tests/integration/Inputs/test_user_op/user_ops_with_parameter_name_overload.mojo)
- [max/tests/integration/graph/multi_gpu/testdata/shape_kernel_ops/__init__.mojo](max/tests/integration/graph/multi_gpu/testdata/shape_kernel_ops/__init__.mojo)
- [max/tests/integration/graph/test_attention_operand_masks.py](max/tests/integration/graph/test_attention_operand_masks.py)
- [max/tests/integration/graph/test_device_graph_synthesis.py](max/tests/integration/graph/test_device_graph_synthesis.py)
- [max/tests/integration/graph/test_mojo_analysis.py](max/tests/integration/graph/test_mojo_analysis.py)
- [max/tests/integration/graph/testdata/compile_config_ops/__init__.mojo](max/tests/integration/graph/testdata/compile_config_ops/__init__.mojo)
- [max/tests/integration/graph/testdata/counter_ops/__init__.mojo](max/tests/integration/graph/testdata/counter_ops/__init__.mojo)
- [max/tests/integration/graph/testdata/tile_store_ops/__init__.mojo](max/tests/integration/graph/testdata/tile_store_ops/__init__.mojo)
- [max/tests/integration/tensor/testdata/custom_op_def_kernels/BUILD.bazel](max/tests/integration/tensor/testdata/custom_op_def_kernels/BUILD.bazel)
- [max/tests/integration/tensor/testdata/custom_op_def_kernels/__init__.mojo](max/tests/integration/tensor/testdata/custom_op_def_kernels/__init__.mojo)
- [max/tests/tests/graph/uninit_check/read_uninit_op/read_uninit.mojo](max/tests/tests/graph/uninit_check/read_uninit_op/read_uninit.mojo)
- [max/tests/tests/mojo-importer/mojo_module.mojo](max/tests/tests/mojo-importer/mojo_module.mojo)
- [max/tests/tests/torch/custom_ops/custom_ops.mojo](max/tests/tests/torch/custom_ops/custom_ops.mojo)

</details>



The kernel extensibility layer in MAX provides the framework for developers to write custom Mojo kernels that integrate directly with the MAX graph compiler and execution runtime [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:13-26](). This subsystem enables defining high-performance user-defined operations (Custom Ops) that cooperate with MAX's memory management, device contexts, and operator fusion pipelines [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:13-26]().

---

## Overview of the Extensibility Layer

At the core of the extensibility layer is `ManagedTensorSlice`, which provides a non-owning view over tensor data passed into graph compiler entry points [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:13-20](). Kernel authors implement compute logic against these slices using compile-time static typing, tensor layout introspection, and SIMD hardware acceleration.

Tensors and their parameter bindings are governed by metadata types such as `StaticTensorSpec`, `IOSpec`, and `IO` tags [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:73-154](). These structures encode element type, rank, compile-time memory strides, and directionality (e.g., input, output, mutable input, or fused variants).

| Component | Description | Code Symbol |
|---|---|---|
| Tensor View | Non-owning tensor slice supporting static/dynamic indexing and coordinate mapping | `ManagedTensorSlice` [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:17]() |
| Tensor Metadata | Compile-time shape tuples, stride tuples, element type, and alignment attributes | `StaticTensorSpec` [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:19]() |
| IO Mutability & Tagging | Parameter spec combining mutability flags and `IO` directionality tags | `IOSpec` / `IO` [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:73-121]() |

Sources:
- [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:13-154]()

---

## Custom Op Registration Pattern

User-defined kernels integrate with the MAX graph compiler via the `@extensibility.register` decorator or internal registration utilities like `register_internal` [max/kernels/src/graph_compiler/extensibility/__init__.mojo:15-24](). These decorators bind a Mojo struct with a static `execute` method that the compiler invokes during graph construction and lowering.

During lowering, registry lookups load and query these kernels by inspecting kernel declaration operations (`KernelDeclOp`) and mapping them to graph compilation targets via `DeviceContext` handles [GraphCompiler/lib/MOGGDialect/Analysis/MojoRegistry.cpp:49-63]().

### Custom Op Registration and Compilation Flow

Diagram: Custom Op Registration and Compilation Flow (Natural Language Space to Code Entity Space)
```mermaid
graph TD
    UserCode["@extensibility.register('op_name')"] --> KernelStruct["Mojo Kernel Struct"]
    KernelStruct --> StaticExecute["static def execute[target: StaticString](output, inputs..., ctx)"]
    
    subgraph "Graph Compiler Pass"
        StaticExecute --> MojoRegistryLookup["MojoRegistry::lookupKernel"]
        MojoRegistryLookup --> IOSpecMapping["IOSpec & StaticTensorSpec Binding"]
        IOSpecMapping --> MLIREmitter["MLIR kgen / mo Dialect Generation"]
    end

    MLIREmitter --> Lowering["AOT / JIT Code Generation via DeviceContext"]
    Lowering --> RuntimeExecution["DeviceBuffer / AnyAsyncValueRef Dispatch"]
```
Sources:
- [max/kernels/src/graph_compiler/builtin_primitives/primitives.mojo:21-41]()
- [max/kernels/src/graph_compiler/extensibility/__init__.mojo:15-24]()
- [GraphCompiler/lib/MOGGDialect/Analysis/MojoRegistry.cpp:49-63]()

---

## ManagedTensorSlice and SIMD Operations

`ManagedTensorSlice` provides methods for coordinate indexing, multi-dimensional stride interrogation, and vectorized memory access.

- **Layout Introspection:** Methods query compile-time and runtime dimensions and strides [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:13-20]().
- **SIMD Vectorization:** Functions such as `simd_load_from_managed_tensor_slice` enable explicit SIMD register manipulation across CPU and GPU targets [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:92-94]().
- **Array Conversion:** Tensors convert to `TileTensor` or layout representations using adapter functions to leverage advanced hardware instructions [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:13-26]().

Sources:
- [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:13-94]()

---

## TileTensor and Layout Abstractions

For compute-intensive operations like matrix multiplications and reductions, kernels bridge `ManagedTensorSlice` objects to `TileTensor` and `TensorLayout` abstractions [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:45-58]().

`TileTensor` represents multi-dimensional blocked tensors equipped with hierarchical layouts (`row_major`, swizzling policies) [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:45-65](). These layout specifications allow the compiler to unroll loops, align memory accesses, and target hardware acceleration via `DeviceContext` streams [max/mojo/max/gpu/host/device_context.mojo:13-38]().

### Layout System and TileTensor Architecture

Diagram: Layout System and TileTensor Architecture (Natural Language Space to Code Entity Space)
```mermaid
graph LR
    subgraph "Tensor View Layer"
        ManagedSlice["ManagedTensorSlice"] -->|to_tile_tensor| TileTensorView["TileTensor[dtype, layout, origin]"]
        ManagedSlice -->|TileTensorable| TensorArg["Tensor"]
    end

    subgraph "Layout Engine"
        TileTensorView --> TensorLayoutRef["TensorLayout"]
        TensorLayoutRef --> RowMajor["row_major"]
        TensorLayoutRef --> SwizzleEngine["TileLayout / ComposedLayout"]
    end

    subgraph "Hardware Target"
        RowMajor --> VectorizedLoad["simd_load_from_managed_tensor_slice"]
        SwizzleEngine --> DeviceBuffer["DeviceBuffer / Memory Access"]
    end
```
Sources:
- [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:45-84]()
- [max/kernels/src/graph_compiler/extensibility/__init__.mojo:34]()
- [max/mojo/max/gpu/host/device_context.mojo:13-38]()

---

## Compiler Directives and Fusion Traits

The extensibility layer defines orthogonal traits and enums that govern operator fusion and memory mutability during graph compilation [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:70-152]().

- **Role Tags (`IO`):** Enums like `IO.Input`, `IO.Output`, and `IO.FusedInput` declare how the kernel uses an argument (read-only, write-only destination, or read-write through an injected fusion lambda) [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:70-116]().
- **Specification Structs (`IOSpec`):** Parameterized structs encoding mutability and IO flags for tensor arguments [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:117-152]().
- **Stable Addresses:** Integration with `StableAddr` ensures that tensor buffers retain stable memory locations across graph replays and async dispatches [max/kernels/src/graph_compiler/builtin_primitives/primitives.mojo:38-45]().

Sources:
- [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo:70-152]()
- [max/kernels/src/graph_compiler/builtin_primitives/primitives.mojo:38-45]()

---

## References

- [max/kernels/src/graph_compiler/extensibility/managed_tensor_slice.mojo]()
- [max/kernels/src/graph_compiler/extensibility/__init__.mojo]()
- [GraphCompiler/lib/MOGGDialect/Analysis/MojoRegistry.cpp]()
- [max/mojo/max/gpu/host/device_context.mojo]()

---

# Page: Experimental APIs (Eager Tensor, Interpreter Ops, Cascade)

# Experimental APIs (Eager Tensor, Interpreter Ops, Cascade)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [max/python/max/_interpreter.py](max/python/max/_interpreter.py)
- [max/python/max/_interpreter_ops/BUILD.bazel](max/python/max/_interpreter_ops/BUILD.bazel)
- [max/python/max/_interpreter_ops/__init__.py](max/python/max/_interpreter_ops/__init__.py)
- [max/python/max/_interpreter_ops/elementwise_binary_gc.py](max/python/max/_interpreter_ops/elementwise_binary_gc.py)
- [max/python/max/_interpreter_ops/gc_compile.py](max/python/max/_interpreter_ops/gc_compile.py)
- [max/python/max/_interpreter_ops/handlers.py](max/python/max/_interpreter_ops/handlers.py)
- [max/python/max/_interpreter_ops/matmul_gc.py](max/python/max/_interpreter_ops/matmul_gc.py)
- [max/python/max/_interpreter_ops/shape_rearrange_gc.py](max/python/max/_interpreter_ops/shape_rearrange_gc.py)
- [max/python/max/_interpreter_ops/unary_elementwise_gc.py](max/python/max/_interpreter_ops/unary_elementwise_gc.py)
- [max/python/max/tensor/realization_context.py](max/python/max/tensor/realization_context.py)
- [max/tests/integration/tensor/test_functional_custom.py](max/tests/integration/tensor/test_functional_custom.py)
- [max/tests/integration/xarch_warm/BUILD.bazel](max/tests/integration/xarch_warm/BUILD.bazel)
- [max/tests/integration/xarch_warm/interp_cache.bzl](max/tests/integration/xarch_warm/interp_cache.bzl)
- [max/tests/integration/xarch_warm/warm_accelerators.py](max/tests/integration/xarch_warm/warm_accelerators.py)
- [max/tests/integration/xarch_warm/warm_cpu.py](max/tests/integration/xarch_warm/warm_cpu.py)
- [max/tests/integration/xarch_warm/warm_lib.py](max/tests/integration/xarch_warm/warm_lib.py)
- [max/tests/tests/BUILD.bazel](max/tests/tests/BUILD.bazel)
- [max/tests/tests/test_executor.py](max/tests/tests/test_executor.py)
- [max/tests/tests/test_interpreter.py](max/tests/tests/test_interpreter.py)
- [max/tests/tests/test_interpreter_ops.py](max/tests/tests/test_interpreter_ops.py)
- [max/tests/tests/test_interpreter_ops_gpu.py](max/tests/tests/test_interpreter_ops_gpu.py)
- [max/tests/tests/test_realization_context.py](max/tests/tests/test_realization_context.py)

</details>



## Purpose and Scope

This page documents the experimental and eager-execution surfaces of the MAX platform. It covers graph-compiler-backed eager operation caches and interpreter handlers (`max/python/max/_interpreter_ops/__init__.py` [max/python/max/_interpreter_ops/__init__.py:14-75](), `max/python/max/_interpreter_ops/handlers.py` [max/python/max/_interpreter_ops/handlers.py:1-21](), `max/python/max/_interpreter_ops/gc_compile.py` [max/python/max/_interpreter_ops/gc_compile.py:14-33]()), realization contexts and test fixtures (`max/tests/tests/test_interpreter_ops.py` [max/tests/tests/test_interpreter_ops.py:13-17](), `max/tests/tests/test_interpreter_ops_gpu.py` [max/tests/tests/test_interpreter_ops_gpu.py:13-17](), `max/tests/tests/test_realization_context.py` [max/tests/tests/test_realization_context.py:13-33]()), and warm cache infrastructure (`max/tests/integration/xarch_warm/BUILD.bazel` [max/tests/integration/xarch_warm/BUILD.bazel:64-122]()).

Sources:
- `max/python/max/_interpreter_ops/__init__.py`
- `max/python/max/_interpreter_ops/handlers.py`
- `max/python/max/_interpreter_ops/gc_compile.py`
- `max/tests/tests/test_interpreter_ops.py`
- `max/tests/tests/test_interpreter_ops_gpu.py`
- `max/tests/tests/test_realization_context.py`
- `max/tests/integration/xarch_warm/BUILD.bazel`

---

## Realization Contexts and Eager/Lazy Interpreters

Computation management relies on realization contexts and execution strategy overrides to bridge declarative graph construction with eager execution semantics:

1. **`InterpreterExecutor`**: Executes graphs via interpreted operation handlers rather than compiled execution engines [max/tests/tests/test_interpreter_ops.py:72-95]().
2. **`EagerRealizationContext`**: Automatically constructs a computation DAG of tensor operations and executes them upon exiting the context block, enabling fine-grained automatic fusion boundaries [max/tests/tests/test_realization_context.py:102-111](). It also supports failure retry logic, ensuring that execution failures correctly clean up and allow re-evaluation without corrupting the underlying node state [max/tests/tests/test_realization_context.py:174-189]().

Title: Realization and Execution Data Flow
```mermaid
graph TD
    UserCode[""TestBinaryElementwiseOps (test_interpreter_ops.py)""] --> RealizationCtx[""EagerRealizationContext (realization_context.py)""]
    RealizationCtx --> Exec[""InterpreterExecutor (test_interpreter_ops.py)""]
    Exec --> Lookup[""lookup_handler (handlers.py)""]
    Lookup --> Handler[""OpHandler (handlers.py)""]
    Handler --> Buffer[""Buffer (driver/__init__.py)""]
```
Sources:
- `max/tests/tests/test_interpreter_ops.py`
- `max/python/max/_interpreter_ops/handlers.py`
- `max/tests/tests/test_realization_context.py`

---

## Graph-Compiler-Backed Eager Op Caches (`max._interpreter_ops`)

To avoid high dispatch latencies during eager execution, MAX implements graph-compiler-backed eager op handlers (`max/python/max/_interpreter_ops/handlers.py` [max/python/max/_interpreter_ops/handlers.py:1-213]()) and precompilation sweeps (`max/python/max/_interpreter_ops/gc_compile.py` [max/python/max/_interpreter_ops/gc_compile.py:14-33]()).

### Op Handler Registration and Lookup
Operations in the `mo` dialect are registered via `register_op_handler`, mapping operation classes (`_core.Operation`) to Python callables taking an operation and a sequence of input `Buffer` objects [max/python/max/_interpreter_ops/handlers.py:98-128](). A fallback mechanism (`lookup_handler`) performs name-based lookup when distinct class objects are created across nanobind boundaries [max/python/max/_interpreter_ops/handlers.py:131-153]().

```python
OpHandler = Callable[[Any, Sequence[Buffer | None]], Sequence[Buffer | None]]
```

Sources:
- `max/python/max/_interpreter_ops/handlers.py`

### Precompilation and Manifest Warmth
The package inspects precompiled op families (`GC_FAMILIES`) on initialization (`max/python/max/_interpreter_ops/__init__.py` [max/python/max/_interpreter_ops/__init__.py:60-75]()). When `MAX_EAGER_OP_PRECOMPILE=1` is set, the entire operator matrix is compiled and cached [max/python/max/_interpreter_ops/__init__.py:77-100](). Lazy compilation is supported per-target when precompilation is disabled, provided `ALLOW_LAZY_COMPILE` permits it [max/python/max/_interpreter_ops/__init__.py:79-90]().

Title: Interpreter Op Cache Code-Entity Space
```mermaid
graph TD
    subgraph "Interpreter Package Space"
        Init[""_precompile_gc_models (__init__.py)""]
        Families[""GC_FAMILIES (__init__.py)""]
        Compile[""compile_all_families (__init__.py)""]
    end
    subgraph "Handler Space"
        Reg[""register_op_handler (handlers.py)""]
        Lookup[""lookup_handler (handlers.py)""]
    end
    Init --> Families
    Families --> Compile
    Compile --> Reg
    Reg --> Lookup
```
Sources:
- `max/python/max/_interpreter_ops/__init__.py`
- `max/python/max/_interpreter_ops/handlers.py`

### Specialized GC Model Caches
Individual operator families implement graph-compiler model caches (`*_gc.py`) to manage per-target compiled graphs:
- **`unary_elementwise_gc.py`**: Sweeps unary mathematical and activation operations over conservative input dtypes (`FLOAT`, `ABS`, `NEGATIVE`, `BOOL`) [max/python/max/_interpreter_ops/unary_elementwise_gc.py:14-34]().
- **`matmul_gc.py`**: Manages batched matrix multiplication models across uniform and mixed dtypes (e.g., `CompilationTarget` with `_COMPILATION_TARGETS`) [max/python/max/_interpreter_ops/matmul_gc.py:14-104]().
- **`shape_rearrange_gc.py`**: Covers pure data movement operations (`Concat`, `Split`, `Slice`, `Pad`, `Tile`) by reinterpreting dtypes as same-width unsigned integers via `uint_view_dtype` to maximize cache hit rates across disparate dtypes [max/python/max/_interpreter_ops/shape_rearrange_gc.py:14-47]().

Sources:
- `max/python/max/_interpreter_ops/unary_elementwise_gc.py`
- `max/python/max/_interpreter_ops/matmul_gc.py`
- `max/python/max/_interpreter_ops/shape_rearrange_gc.py`
- `max/python/max/_interpreter_ops/gc_compile.py`

---

## Cascade and Distributed Warm Infrastructure

Cascade and distributed execution rely on rigorous warm-up validation and target-specific build rules configured through Bazel test suites (`max/tests/integration/xarch_warm/BUILD.bazel` [max/tests/integration/xarch_warm/BUILD.bazel:64-122]()).

### Key Components
- **Warm Adoption Gate**: GPU test suites enforce that eager-GC warm stores are correctly loaded (`adopted_from_store` check in `test_interpreter_ops_gpu.py` [max/tests/tests/test_interpreter_ops_gpu.py:85-112]()).
- **Build Fragments**: Multi-platform binary producers (`warm_cpu_bin`, `warm_accelerators_bin`) pre-compile operator suites to ensure sub-millisecond eager invocation on both CPU and accelerator nodes (`max/tests/integration/xarch_warm/BUILD.bazel` [max/tests/integration/xarch_warm/BUILD.bazel:107-143]()).

Sources:
- `max/tests/tests/test_interpreter_ops_gpu.py`
- `max/tests/integration/xarch_warm/BUILD.bazel`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GraphCompiler/include/GraphCompiler/Interfaces/EmitMojoState.h](GraphCompiler/include/GraphCompiler/Interfaces/EmitMojoState.h)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPAttrs.td](GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPAttrs.td)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPDialect.td](GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPDialect.td)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOpInterfaces.h](GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOpInterfaces.h)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOpInterfaces.td](GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOpInterfaces.td)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOps.h](GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOps.h)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOps.td](GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOps.td)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Transforms/MAPTransforms.td](GraphCompiler/include/GraphCompiler/MAPDialect/Transforms/MAPTransforms.td)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/Analysis/KernelDeclAdaptor.h](GraphCompiler/include/GraphCompiler/MOGGDialect/Analysis/KernelDeclAdaptor.h)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/Analysis/MojoRegistry.h](GraphCompiler/include/GraphCompiler/MOGGDialect/Analysis/MojoRegistry.h)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td](GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGPasses.td](GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGPasses.td)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/Support/MojoBuilder.h](GraphCompiler/include/GraphCompiler/MOGGDialect/Support/MojoBuilder.h)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/Support/MojoIdentifiers.h](GraphCompiler/include/GraphCompiler/MOGGDialect/Support/MojoIdentifiers.h)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/Support/PlatformPredicate.h](GraphCompiler/include/GraphCompiler/MOGGDialect/Support/PlatformPredicate.h)
- [GraphCompiler/lib/Conversion/MOToMAP/MOToMAP.cpp](GraphCompiler/lib/Conversion/MOToMAP/MOToMAP.cpp)
- [GraphCompiler/lib/GraphCompiler.cpp](GraphCompiler/lib/GraphCompiler.cpp)
- [GraphCompiler/lib/Interfaces/EmitMojoState.cpp](GraphCompiler/lib/Interfaces/EmitMojoState.cpp)
- [GraphCompiler/lib/MAPDialect/Dialect/MAPAttrs.cpp](GraphCompiler/lib/MAPDialect/Dialect/MAPAttrs.cpp)
- [GraphCompiler/lib/MAPDialect/Dialect/MAPDialect.cpp](GraphCompiler/lib/MAPDialect/Dialect/MAPDialect.cpp)
- [GraphCompiler/lib/MAPDialect/Dialect/MAPOps.cpp](GraphCompiler/lib/MAPDialect/Dialect/MAPOps.cpp)
- [GraphCompiler/lib/MAPDialect/Dialect/MAPOpsAsm.cpp](GraphCompiler/lib/MAPDialect/Dialect/MAPOpsAsm.cpp)
- [GraphCompiler/lib/MAPDialect/Dialect/MAPOpsLowerableToMOGG.cpp](GraphCompiler/lib/MAPDialect/Dialect/MAPOpsLowerableToMOGG.cpp)
- [GraphCompiler/lib/MAPDialect/Dialect/MAPOpsTraits.cpp](GraphCompiler/lib/MAPDialect/Dialect/MAPOpsTraits.cpp)
- [GraphCompiler/lib/MAPDialect/Transforms/FuseKernels.cpp](GraphCompiler/lib/MAPDialect/Transforms/FuseKernels.cpp)
- [GraphCompiler/lib/MAPDialect/Transforms/InferMaxSimdWidth.cpp](GraphCompiler/lib/MAPDialect/Transforms/InferMaxSimdWidth.cpp)
- [GraphCompiler/lib/MOGGDialect/Analysis/KernelDeclAdaptor.cpp](GraphCompiler/lib/MOGGDialect/Analysis/KernelDeclAdaptor.cpp)
- [GraphCompiler/lib/MOGGDialect/Analysis/MojoRegistry.cpp](GraphCompiler/lib/MOGGDialect/Analysis/MojoRegistry.cpp)
- [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp](GraphCompiler/lib/MOGGDialect/MOGGOps.cpp)
- [GraphCompiler/lib/MOGGDialect/Support/MojoBuilder.cpp](GraphCompiler/lib/MOGGDialect/Support/MojoBuilder.cpp)
- [GraphCompiler/lib/MOGGDialect/Support/PlatformPredicate.cpp](GraphCompiler/lib/MOGGDialect/Support/PlatformPredicate.cpp)
- [GraphCompiler/lib/MOGGDialect/Transforms/EmitMojo.cpp](GraphCompiler/lib/MOGGDialect/Transforms/EmitMojo.cpp)
- [GraphCompiler/lib/MOGGDialect/Transforms/ImportPackages.cpp](GraphCompiler/lib/MOGGDialect/Transforms/ImportPackages.cpp)
- [GraphCompiler/lib/MOGGDialect/Transforms/TestKernelRegistrations.cpp](GraphCompiler/lib/MOGGDialect/Transforms/TestKernelRegistrations.cpp)
- [GraphCompiler/lib/MOGGDialect/Transforms/ValidateKernelRegistry.cpp](GraphCompiler/lib/MOGGDialect/Transforms/ValidateKernelRegistry.cpp)
- [GraphCompiler/lib/MOGGDialect/VerifyKernels.cpp](GraphCompiler/lib/MOGGDialect/VerifyKernels.cpp)
- [GraphCompiler/test/integration/cpu/BUILD.bazel](GraphCompiler/test/integration/cpu/BUILD.bazel)
- [GraphCompiler/test/kernels/testing_kernels.mojo](GraphCompiler/test/kernels/testing_kernels.mojo)
- [GraphCompiler/test/kernels/unfused_execute_invalid_stubs/unfused_execute_invalid_kernels.mojo](GraphCompiler/test/kernels/unfused_execute_invalid_stubs/unfused_execute_invalid_kernels.mojo)
- [GraphCompiler/test/kernels/view_kernel_stubs/view_kernels.mojo](GraphCompiler/test/kernels/view_kernel_stubs/view_kernels.mojo)
- [GraphCompiler/test/mo-opt/MAPDialect/Parsing/gcd-attr.mlir](GraphCompiler/test/mo-opt/MAPDialect/Parsing/gcd-attr.mlir)
- [GraphCompiler/test/mo-opt/MAPDialect/Transforms/InferMaxSimdWidth/existing-limit.mlir](GraphCompiler/test/mo-opt/MAPDialect/Transforms/InferMaxSimdWidth/existing-limit.mlir)
- [GraphCompiler/test/mo-opt/MAPDialect/Transforms/InferMaxSimdWidth/rowwise-phases.mlir](GraphCompiler/test/mo-opt/MAPDialect/Transforms/InferMaxSimdWidth/rowwise-phases.mlir)
- [GraphCompiler/test/mo-opt/MAPDialect/Transforms/InferMaxSimdWidth/rowwise.mlir](GraphCompiler/test/mo-opt/MAPDialect/Transforms/InferMaxSimdWidth/rowwise.mlir)
- [GraphCompiler/test/mo-opt/MGPDialect/Transforms/collective-device-graph-emit-mojo.mlir](GraphCompiler/test/mo-opt/MGPDialect/Transforms/collective-device-graph-emit-mojo.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/import-platforms.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/import-platforms.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/mogg-import-unfused-execute-errors.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/mogg-import-unfused-execute-errors.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/test-kernel-registrations.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/test-kernel-registrations.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/validate-builtin-kernel-registry.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/validate-builtin-kernel-registry.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/validate-kernel-registry.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/validate-kernel-registry.mlir)
- [Kernels/lib/max_license/MojoString/mojo_string_c_api.mojo](Kernels/lib/max_license/MojoString/mojo_string_c_api.mojo)
- [Mojo/test/mojo-integration/max_license/unified_closures_device_passable.mojo](Mojo/test/mojo-integration/max_license/unified_closures_device_passable.mojo)
- [max/kernels/benchmarks/BUILD.bazel](max/kernels/benchmarks/BUILD.bazel)
- [max/kernels/benchmarks/gpu/linalg/bench_grouped_matmul_amd.mojo](max/kernels/benchmarks/gpu/linalg/bench_grouped_matmul_amd.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_mla.mojo](max/kernels/benchmarks/gpu/nn/bench_mla.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_mla_decode_sparse_bf16_amd.mojo](max/kernels/benchmarks/gpu/nn/bench_mla_decode_sparse_bf16_amd.mojo)
- [max/kernels/src/graph_compiler/extensibility/decorators.mojo](max/kernels/src/graph_compiler/extensibility/decorators.mojo)
- [max/kernels/src/linalg/matmul/gpu/amd/__init__.mojo](max/kernels/src/linalg/matmul/gpu/amd/__init__.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/attention.mojo](max/kernels/src/nn/attention/gpu/amd_structured/attention.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/buffers.mojo](max/kernels/src/nn/attention/gpu/amd_structured/buffers.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/config.mojo](max/kernels/src/nn/attention/gpu/amd_structured/config.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/kv_buffer.mojo](max/kernels/src/nn/attention/gpu/amd_structured/kv_buffer.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/mha_decode.mojo](max/kernels/src/nn/attention/gpu/amd_structured/mha_decode.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/mha_decode_streaming.mojo](max/kernels/src/nn/attention/gpu/amd_structured/mha_decode_streaming.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/mha_prefill.mojo](max/kernels/src/nn/attention/gpu/amd_structured/mha_prefill.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/mla_decode.mojo](max/kernels/src/nn/attention/gpu/amd_structured/mla_decode.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/mla_prefill.mojo](max/kernels/src/nn/attention/gpu/amd_structured/mla_prefill.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/softmax.mojo](max/kernels/src/nn/attention/gpu/amd_structured/softmax.mojo)
- [max/kernels/src/nn/attention/gpu/mha.mojo](max/kernels/src/nn/attention/gpu/mha.mojo)
- [max/kernels/src/nn/attention/gpu/mha_decode_partition_heuristic.mojo](max/kernels/src/nn/attention/gpu/mha_decode_partition_heuristic.mojo)
- [max/kernels/src/nn/attention/gpu/mla.mojo](max/kernels/src/nn/attention/gpu/mla.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm90/attention.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm90/attention.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm90/mha.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm90/mha.mojo)
- [max/kernels/src/nn/attention/mha_mask.mojo](max/kernels/src/nn/attention/mha_mask.mojo)
- [max/kernels/src/nn/attention/mha_utils.mojo](max/kernels/src/nn/attention/mha_utils.mojo)
- [max/kernels/src/structured_kernels/amd_tile_io.mojo](max/kernels/src/structured_kernels/amd_tile_io.mojo)
- [max/kernels/test/gpu/fuzz/corpus/mla_prefill/mla_prefill_pass_batch_size1_mu_target_x10990_num_keys67_spike_mode1.json](max/kernels/test/gpu/fuzz/corpus/mla_prefill/mla_prefill_pass_batch_size1_mu_target_x10990_num_keys67_spike_mode1.json)
- [max/kernels/test/gpu/kv_cache/BUILD.bazel](max/kernels/test/gpu/kv_cache/BUILD.bazel)
- [max/kernels/test/gpu/kv_cache/test_mha_rel_logits_ragged_paged.mojo](max/kernels/test/gpu/kv_cache/test_mha_rel_logits_ragged_paged.mojo)
- [max/kernels/test/gpu/linalg/BUILD.bazel](max/kernels/test/gpu/linalg/BUILD.bazel)
- [max/kernels/test/gpu/linalg/test_mxfp4_grouped_matmul_amd_kernels.mojo](max/kernels/test/gpu/linalg/test_mxfp4_grouped_matmul_amd_kernels.mojo)
- [max/kernels/test/gpu/linalg/test_mxfp4_moe_matmul_amd_routed.mojo](max/kernels/test/gpu/linalg/test_mxfp4_moe_matmul_amd_routed.mojo)
- [max/kernels/test/gpu/linalg/test_mxfp4_preshuffle_layouts.mojo](max/kernels/test/gpu/linalg/test_mxfp4_preshuffle_layouts.mojo)
- [max/kernels/test/gpu/nn/BUILD.bazel](max/kernels/test/gpu/nn/BUILD.bazel)
- [max/kernels/test/gpu/nn/test_attention_fp8_tail_stress_amd.mojo](max/kernels/test/gpu/nn/test_attention_fp8_tail_stress_amd.mojo)
- [max/kernels/test/gpu/nn/test_flash_attention_amd.mojo](max/kernels/test/gpu/nn/test_flash_attention_amd.mojo)
- [max/kernels/test/gpu/nn/test_mha_causal_mask_amd.mojo](max/kernels/test/gpu/nn/test_mha_causal_mask_amd.mojo)
- [max/kernels/test/gpu/nn/test_mha_sink_weights.mojo](max/kernels/test/gpu/nn/test_mha_sink_weights.mojo)
- [max/kernels/test/gpu/nn/test_mla_decode_fold.mojo](max/kernels/test/gpu/nn/test_mla_decode_fold.mojo)
- [max/kernels/test/gpu/nn/test_mla_decode_partition_policy_amd.mojo](max/kernels/test/gpu/nn/test_mla_decode_partition_policy_amd.mojo)
- [max/kernels/test/gpu/nn/test_mla_decode_sparse_bf16_key_amd.mojo](max/kernels/test/gpu/nn/test_mla_decode_sparse_bf16_key_amd.mojo)
- [max/kernels/test/gpu/nn/test_mla_decode_sparse_rows_bf16_amd.mojo](max/kernels/test/gpu/nn/test_mla_decode_sparse_rows_bf16_amd.mojo)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager_interface.py](max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager_interface.py)
- [max/python/max/pipelines/lib/arch_lookup.py](max/python/max/pipelines/lib/arch_lookup.py)
- [max/python/max/pipelines/lib/config/__init__.py](max/python/max/pipelines/lib/config/__init__.py)
- [max/python/max/pipelines/lib/config/config.py](max/python/max/pipelines/lib/config/config.py)
- [max/python/max/pipelines/lib/config/model_config.py](max/python/max/pipelines/lib/config/model_config.py)
- [max/python/max/pipelines/lib/config/profiling_config.py](max/python/max/pipelines/lib/config/profiling_config.py)
- [max/python/max/pipelines/lib/model_manifest.py](max/python/max/pipelines/lib/model_manifest.py)
- [max/python/max/pipelines/lib/pipeline_args.py](max/python/max/pipelines/lib/pipeline_args.py)
- [max/python/max/pipelines/lib/pipeline_runtime_config.py](max/python/max/pipelines/lib/pipeline_runtime_config.py)
- [max/python/max/pipelines/lib/registry.py](max/python/max/pipelines/lib/registry.py)
- [max/python/max/pipelines/lora/config.py](max/python/max/pipelines/lora/config.py)
- [max/python/max/serve/scheduler/base.py](max/python/max/serve/scheduler/base.py)
- [max/python/max/serve/scheduler/batch_constructor/text_batch_constructor.py](max/python/max/serve/scheduler/batch_constructor/text_batch_constructor.py)
- [max/python/max/serve/scheduler/batch_constructor/token_budget.py](max/python/max/serve/scheduler/batch_constructor/token_budget.py)
- [max/python/max/serve/scheduler/config.py](max/python/max/serve/scheduler/config.py)
- [max/python/max/serve/scheduler/decode_scheduler.py](max/python/max/serve/scheduler/decode_scheduler.py)
- [max/python/max/serve/scheduler/di_dispatchers.py](max/python/max/serve/scheduler/di_dispatchers.py)
- [max/python/max/serve/scheduler/prefill_scheduler.py](max/python/max/serve/scheduler/prefill_scheduler.py)
- [max/tests/integration/pipelines/test_model_config_encoding_resolution.py](max/tests/integration/pipelines/test_model_config_encoding_resolution.py)
- [max/tests/integration/pipelines/test_model_config_subfolder.py](max/tests/integration/pipelines/test_model_config_subfolder.py)
- [max/tests/integration/pipelines/test_model_manifest.py](max/tests/integration/pipelines/test_model_manifest.py)
- [max/tests/integration/pipelines/test_pipeline_config_model_override.py](max/tests/integration/pipelines/test_pipeline_config_model_override.py)
- [max/tests/integration/pipelines/test_pipeline_config_resolve.py](max/tests/integration/pipelines/test_pipeline_config_resolve.py)
- [max/tests/integration/test_common/mocks/pipeline_config.py](max/tests/integration/test_common/mocks/pipeline_config.py)
- [max/tests/integration/unorganized/test_config_pure.py](max/tests/integration/unorganized/test_config_pure.py)
- [max/tests/integration/unorganized/test_registry.py](max/tests/integration/unorganized/test_registry.py)
- [max/tests/tests/pipelines/lib/test_cli_config_file_precedence.py](max/tests/tests/pipelines/lib/test_cli_config_file_precedence.py)
- [max/tests/tests/pipelines/lib/test_max_config_basic.py](max/tests/tests/pipelines/lib/test_max_config_basic.py)
- [max/tests/tests/pipelines/lib/test_pipeline_args.py](max/tests/tests/pipelines/lib/test_pipeline_args.py)
- [max/tests/tests/serve/scheduler/common.py](max/tests/tests/serve/scheduler/common.py)
- [max/tests/tests/serve/scheduler/test_decode_scheduler_cancel_race.py](max/tests/tests/serve/scheduler/test_decode_scheduler_cancel_race.py)
- [max/tests/tests/serve/scheduler/test_decode_ttl.py](max/tests/tests/serve/scheduler/test_decode_ttl.py)
- [max/tests/tests/serve/scheduler/test_di.py](max/tests/tests/serve/scheduler/test_di.py)
- [max/tests/tests/serve/scheduler/test_paged_scheduler.py](max/tests/tests/serve/scheduler/test_paged_scheduler.py)
- [max/tests/tests/serve/scheduler/test_scheduler_config.py](max/tests/tests/serve/scheduler/test_scheduler_config.py)
- [max/tests/tests/serve/scheduler/test_text_batch_constructor.py](max/tests/tests/serve/scheduler/test_text_batch_constructor.py)
- [max/tests/tests/serve/scheduler/test_token_budget.py](max/tests/tests/serve/scheduler/test_token_budget.py)
- [max/tests/tests/serve/test_di_prefill_context_serialization.py](max/tests/tests/serve/test_di_prefill_context_serialization.py)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Modular repository at https://github.com/modular/modular. It serves as a comprehensive reference for onboarding engineers to understand the relationship between high-level concepts, MLIR dialects, and their implementation in the Mojo language and MAX platform ecosystems.

Sources: [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:14-38](), [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td:14-28]()

---

## 1. Mojo Language Core & Compiler Terms

Foundational concepts related to the Mojo programming language, standard library primitives, type systems, and the compiler dialect stack (`LIT`, `KGEN`, `POP`, `CO`, `HLCF`).

- **`Parameter`**
  A compile-time constant or type passed to a struct or function inside square brackets `[]`, enabling genericity and specialization. Parameters influence code generation and are represented by compiler attributes and manipulated via parameter evaluation contexts.
  Implementation: Handled in the parser and elaborator, mapped to backend attributes.
  See: [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:64-70]()

- **`TileTensor`**
  A core data structure providing structured memory access with compile-time layout information, multi-dimensional coordinate spaces, and architecture-specific optimizations (such as TMA and swizzling).
  Implementation: Defined in layout modules and utilized extensively in tensor computations.
  See: [max/kernels/src/nn/attention/gpu/mha.mojo:68-76]()

- **`Origin`**
  A metadata construct used to track ownership, lifetime, and mutability invariants for references, ensuring memory safety across asynchronous tasks and GPU memory spaces.
  See: [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:128-133]()

- **`DType`**
  Represents data types such as `float32`, `bfloat16`, `int8`, and `fp8` variants used throughout MAX and Mojo compiler IR for tensor elements and kernel dispatch.
  See: [max/tests/integration/unorganized/test_config_pure.py:25-26]()

- **`KGEN Dialect`**
  The MLIR dialect responsible for kernel generation, parameterized types, low-level intrinsics, and SIMD vector operations within the Mojo compiler toolchain.
  See: [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:38-39]()

### Diagram: Mojo Language Concepts to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ParamConcept["Compile-Time Parameter"]
        LayoutConcept["Structured Tensor Layout"]
        MemoryConcept["Reference Lifetime & Ownership"]
    end

    subgraph "CodeEntitySpace"
        ParamEntity["FusionInfoAttr"]
        LayoutEntity["TileTensor"]
        MemoryEntity["UntrackedOrigin"]
    end

    ParamConcept --> ParamEntity
    LayoutConcept --> LayoutEntity
    MemoryConcept --> MemoryEntity
```
Sources: [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:64-70](), [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:128-133](), [max/kernels/src/nn/attention/gpu/mha.mojo:68-76]()

---

## 2. MAX Platform & MLIR Dialects

Core architectural abstractions powering the MAX inference engine, pipelines, graph compiler, and internal MLIR dialects (`MO`, `MAP`, `MOGG`, `MGP`).

- **`Pipeline`**
  An end-to-end inference workflow orchestrating model execution stages, tokenizers, request scheduling, and memory management.
  Implementation: Configured via pipeline manifests and model execution registries.
  See: [max/python/max/pipelines/lib/config/config.py:14-15]()

- **`KVCacheConfig`**
  A configuration structure managing paged key-value cache memory blocks across layers to support continuous batching and efficient memory utilization during autoregressive generation.
  See: [max/python/max/pipelines/lib/config/config.py:28-28]()

- **`MO Dialect (!mo)`**
  The high-level graph compiler MLIR dialect representing architecture-agnostic tensor operations, shapes, and composite data flows.
  See: [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td:27-28]()

- **`MAP Dialect (!map)`**
  An intermediate MLIR dialect in the graph compiler handling parallel loop nests, index spaces, and affine tensor transformations before kernel fusion.
  See: [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td:21-25]()

- **`MOGG Dialect (!mogg)`**
  The graph compiler dialect responsible for kernel outlining, fusion analysis, and generating Mojo kernel stubs from tensor operations.
  See: [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:17-18]()

- **`MGP Dialect (!mgp)`**
  The lower-level device-graph synthesis dialect that maps fused execution routines and memory barriers to hardware targets.
  See: [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:21-23]()

### Diagram: MAX Platform Concepts to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        KVCacheStore["KV Cache Configuration"]
        DialectMO["MO Tensor Operations"]
        DialectMAP["MAP Parallel Loop Dialect"]
        DialectMOGG["MOGG Kernel Fusion"]
    end

    subgraph "CodeEntitySpace"
        CacheEntity["KVCacheConfig"]
        MOEntity["GraphCompiler/MODialect"]
        MAPEntity["GraphCompiler/MAPDialect"]
        MOGGEntity["GraphCompiler/MOGGDialect"]
    end

    KVCacheStore --> CacheEntity
    DialectMO --> MOEntity
    DialectMAP --> MAPEntity
    DialectMOGG --> MOGGEntity
```
Sources: [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td:21-28](), [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:17-23](), [max/python/max/pipelines/lib/config/config.py:28-28]()

---

## 3. GPU Architecture & Quantization Terminology

Hardware-specific acceleration concepts, matrix multiplication kernels, and precision formats.

- **`TMA (Tensor Memory Accelerator)`**
  A hardware feature on NVIDIA Hopper (SM90) and Blackwell (SM100) GPUs for asynchronous, multi-dimensional tensor copies between global memory (DRAM) and shared memory (SRAM).
  See: [max/kernels/src/nn/attention/gpu/mha.mojo:77-82]()

- **`MMA / WGMMA (Matrix Multiply-Accumulate)`**
  Hardware-accelerated matrix multiplication instructions executed at warp and block granularity (e.g., Hopper WGMMA, Blackwell tcgen05, AMD MFMA).
  See: [max/kernels/src/nn/attention/gpu/mha.mojo:87-90]()

- **`Flash Attention (FA2 / FA3)`**
  Optimized attention algorithms minimizing high-bandwidth memory (HBM) round-trips via tiling, online softmax, and recomputation.
  Implementation: `flash_attention` in `max/kernels/src/nn/attention/gpu/mha.mojo`.
  See: [max/kernels/src/nn/attention/gpu/mha.mojo:13-20]()

- **`MLA (Multi-head Latent Attention)`**
  Attention mechanism compressing key-value states into low-rank latent vectors (used in models like DeepSeek-V3), supported by specialized decode and prefill kernels.
  See: [max/kernels/src/nn/attention/gpu/mla.mojo:14-20]()

- **`Block-Scaled Quantization (MXFP4 / MXFP8 / NVFP4)`**
  Quantization formats where blocks of elements share scale factors (microscaling formats), executed via specialized block-scaled tensor core instructions.
  See: [max/kernels/test/gpu/linalg/BUILD.bazel:24-32]()

Sources: [max/kernels/src/nn/attention/gpu/mha.mojo:13-90](), [max/kernels/src/nn/attention/gpu/mla.mojo:14-20](), [max/kernels/test/gpu/linalg/BUILD.bazel:24-32]()

---

## 4. Serving, Pipelines & Benchmarking Metrics

Operational terms and performance indicators for MAX serving infrastructure.

- **`Ragged Batching`**
  A sequence batching strategy where variable-length input sequences are concatenated into a single flat tensor along the sequence dimension, tracked via row offsets.
  Implementation: Handled in ragged KV cache and attention kernels.
  See: [max/kernels/src/nn/attention/gpu/mla.mojo:105-112]()

- **`TTFT (Time To First Token)`**
  The latency duration from receiving an inference request until the first output token is generated, dominated by the prefill phase.

- **`ITL (Inter-Token Latency)`**
  The average time elapsed between consecutive generated tokens during autoregressive decoding.

Sources: [max/kernels/src/nn/attention/gpu/mla.mojo:105-112]()

---

## 5. Comprehensive Abbreviations Reference

| Term | Full Name | Context / Notes |
|---|---|---|
| **AST** | Abstract Syntax Tree | Parsed syntactic representation of Mojo code. |
| **FA2 / FA3** | FlashAttention-2 / FlashAttention-3 | High-performance GPU attention algorithms. [max/kernels/src/nn/attention/gpu/mha.mojo:13-20]() |
| **ITL** | Inter-Token Latency | Serving metric measuring time between output tokens. |
| **MAP** | Mapped Parallel Dialect | MLIR dialect for parallel loops and affine index spaces. [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td:21-25]() |
| **MEF** | Model Emission Format | Compiled model serialization format for MLRT. [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td:49-49]() |
| **MGP** | Modular GPU Dialect | Device-graph synthesis MLIR dialect. [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:21-23]() |
| **MLA** | Multi-head Latent Attention | Low-rank compressed KV attention architecture. [max/kernels/src/nn/attention/gpu/mla.mojo:14-20]() |
| **MMA** | Matrix Multiply-Accumulate | Hardware tensor core instruction primitive. [max/kernels/src/nn/attention/gpu/mha.mojo:87-90]() |
| **MO** | Modular Operations Dialect | High-level graph compiler MLIR dialect for tensor ops. [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td:27-28]() |
| **MOGG** | Modular Graph Generator | MLIR dialect for kernel outlining and stub generation. [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:17-18]() |
| **MTP** | Multi-Token Prediction | Speculative decoding draft mechanism. [max/kernels/src/nn/attention/gpu/mla.mojo:14-19]() |
| **MXFP** | Microscaling Formats | Block-scaled low-precision data types (MXFP4, MXFP8). [max/kernels/test/gpu/linalg/BUILD.bazel:24-32]() |
| **TMA** | Tensor Memory Accelerator | Asynchronous memory copy engine on modern GPUs. [max/kernels/src/nn/attention/gpu/mha.mojo:77-82]() |
| **TTFT** | Time To First Token | Serving latency metric for request prefill phase. |
| **WGMMA** | Warpgroup Matrix Multiply-Accumulate | NVIDIA Hopper tensor core intrinsic. [max/kernels/src/nn/attention/gpu/mha.mojo:87-90]() |

Sources: [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td:21-49](), [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:17-23](), [max/kernels/src/nn/attention/gpu/mha.mojo:13-90](), [max/kernels/src/nn/attention/gpu/mla.mojo:14-20](), [max/kernels/test/gpu/linalg/BUILD.bazel:24-32]()