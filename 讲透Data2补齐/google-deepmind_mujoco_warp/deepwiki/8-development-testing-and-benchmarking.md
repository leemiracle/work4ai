<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_warp · page 8 Development, Testing and Benchmarking · fetched 2026-11-22 -->

# Development, Testing and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agent/rules/project.md](.agent/rules/project.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [AUTHORS](AUTHORS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [contrib/kernel_analyzer/kernel-analyzer-0.9.0.vsix](contrib/kernel_analyzer/kernel-analyzer-0.9.0.vsix)

</details>



## Purpose and Scope

This page provides a high-level overview of the development workflows, test infrastructure, CI/CD pipelines, benchmarking tools, tooling, and framework integrations in `mujoco_warp`. For detailed coverage of specific sub-systems, refer to the designated child pages:

- **Testing Infrastructure**: See [Testing Infrastructure](#8.1) for pytest configuration, conftest fixtures, model test corpora, pre-commit validation, and MuJoCo C reference comparisons [CONTRIBUTING.md:41-61]().
- **Benchmarking and Profiling**: See [Benchmarking and Profiling](#8.2) for `mjwarp-testspeed`, event tracing, performance measurement, and the `benchmarks/` suite [CONTRIBUTING.md:62-87]().
- **JAX Integration**: See [JAX Integration](#8.3) for differentiable physics wrapping via `ffi.jax_callable`, `io_jax`, and unrolling patterns.
- **Contrib Tooling and Kernel Analyzer**: See [Contrib Tooling and Kernel Analyzer](#8.4) for the `contrib/` directory, kernel argument conventions, and the kernel analyzer LSP/CLI tool [CONTRIBUTING.md:28-30]().

---

## Development Workflow and Environment Setup

The repository utilizes `uv` for dependency management, Python virtual environments, and reproducible builds [CONTRIBUTING.md:16-20](). Code formatting, linting, and structural quality checks are strictly enforced via Ruff, pre-commit hooks, and the local kernel analyzer [.github/workflows/ci.yml:12-67](), [.pre-commit-config.yaml:1-24]().

```mermaid
graph TB
    subgraph "WorkspaceConfiguration"
        PYPROJECT["pyproject.toml"]
        UV_LOCK["uv.lock"]
        CI_YML[".github/workflows/ci.yml"]
    end
    
    subgraph "QualityEnforcement"
        PRECOMMIT[".pre-commit-config.yaml"]
        RUFF["Ruff Linter and Formatter"]
        ANALYZER["kernel_analyzer cli.py"]
    end
    
    subgraph "ExecutionPipeline"
        PYTEST["pytest and xdist"]
        NIGHTLY[".github/workflows/nightly.yml"]
    end
    
    PYPROJECT --> UV_LOCK
    UV_LOCK --> CI_YML
    PRECOMMIT --> RUFF
    PRECOMMIT --> ANALYZER
    RUFF --> PYTEST
    ANALYZER --> PYTEST
    CI_YML --> NIGHTLY
```
*Diagram 1: Development toolchain and configuration entity mapping.*

Sources: [.github/workflows/ci.yml:1-147](), [.pre-commit-config.yaml:1-24](), [CONTRIBUTING.md:11-20]()

---

## 8.1 Testing Infrastructure

The testing framework leverages `pytest` alongside custom `conftest.py` command-line options (`--cpu`, `--verify_cuda`, `--lineinfo`, `--debug_mode`) to validate warp kernels and physics pipelines. Tests compare `mujoco_warp` simulation outputs directly against the upstream MuJoCo C reference implementation using standardized tolerances (`rtol=1e-5, atol=1e-5`) [CONTRIBUTING.md:53-54]().

For detailed information on conftest fixtures, model test corpora, CI workflows, and validation suites, see [Testing Infrastructure](#8.1).

Sources: [CONTRIBUTING.md:41-61](), [.github/workflows/ci.yml:68-131]()

---

## 8.2 Benchmarking and Profiling

Performance evaluation is driven by utilities such as `mjwarp-testspeed` and the `benchmarks/` directory [CONTRIBUTING.md:62-87](). These tools capture simulation execution graphs via Warp capture scopes and analyze kernel-level latencies using event tracing [mujoco_warp/_src/benchmark.py:1-171]().

```mermaid
graph LR
    subgraph "BenchmarkEntrypoints"
        RUN_PY["benchmarks/run.py"]
        SWEEP_PY["benchmarks/sweep.py"]
        TESTSPEED["mjwarp-testspeed"]
    end
    
    subgraph "ExecutionPipeline"
        BENCH_MOD["mujoco_warp/_src/benchmark.py"]
        WARP_CAP["wp.ScopedCapture"]
        TRACER["EventTracer"]
    end
    
    subgraph "MetricsOutput"
        METRICS["Throughput and Timing"]
        TRACE_DATA["Kernel Profiling Traces"]
    end
    
    RUN_PY --> BENCH_MOD
    SWEEP_PY --> BENCH_MOD
    TESTSPEED --> BENCH_MOD
    BENCH_MOD --> WARP_CAP
    BENCH_MOD --> TRACER
    WARP_CAP --> METRICS
    TRACER --> TRACE_DATA
```
*Diagram 2: Benchmarking control flow and performance metric collection.*

For detailed configuration of assets, menagerie fetching, trajectory replays, and sweep scripts, see [Benchmarking and Profiling](#8.2).

Sources: [CONTRIBUTING.md:62-87]()

---

## 8.3 JAX Integration

`mujoco_warp` integrates seamlessly with JAX via the `warp.jax_experimental.ffi` module. This bridge exposes an `ffi.jax_callable` wrapper that wraps Warp kernels, enabling differentiable physics and JIT-compiled simulation loops within JAX workflows.

For complete implementation patterns, `io_jax` utilities, unrolling strategies, and tutorial notebooks, see [JAX Integration](#8.3).

Sources: [CONTRIBUTING.md:1-101]()

---

## 8.4 Contrib Tooling and Kernel Analyzer

The `contrib/` directory hosts auxiliary scripts and quality tools, most notably the `kernel_analyzer` [contrib/kernel_analyzer/kernel_analyzer/cli.py](). The analyzer inspects kernel argument conventions (`_in` for inputs, `_out` for outputs) and enforces parameter ordering rules in accordance with `Model` and `Data` structures [CONTRIBUTING.md:28-30]().

For detailed documentation on the VS Code extension, LSP server integration, and automated verification scripts, see [Contrib Tooling and Kernel Analyzer](#8.4).

Sources: [.github/workflows/ci.yml:132-147](), [CONTRIBUTING.md:24-30](), [.pre-commit-config.yaml:17-24]()

---

