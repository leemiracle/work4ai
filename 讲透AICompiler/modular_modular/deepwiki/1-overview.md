<!-- source: DeepWiki mcp.deepwiki.com · repo modular/modular · page 1 Overview · fetched 2026-11-17 -->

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

