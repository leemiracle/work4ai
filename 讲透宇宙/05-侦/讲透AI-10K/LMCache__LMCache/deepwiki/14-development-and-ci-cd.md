<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · page 14 Development and CI/CD · fetched 2026-11-19 -->

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_cli_artifacts.yml](.github/workflows/build_cli_artifacts.yml)
- [.github/workflows/build_cpu_artifacts.yml](.github/workflows/build_cpu_artifacts.yml)
- [.github/workflows/build_rbln_artifacts.yml](.github/workflows/build_rbln_artifacts.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/cpu_device.yml](.github/workflows/cpu_device.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [lmcache/integration/vllm/experimental/token_drop_adapter.py](lmcache/integration/vllm/experimental/token_drop_adapter.py)
- [pyproject.toml](pyproject.toml)
- [tests/v1/test_token_drop_prefix_caching_publication_guard.py](tests/v1/test_token_drop_prefix_caching_publication_guard.py)

</details>



This page provides an overview of LMCache's development infrastructure, including the build system, continuous integration pipelines (`.github/workflows/test.yml` [__file__:1-10]()), testing frameworks, benchmarking tools, and documentation [docs/source/developer_guide/contributing.rst:1-127](). LMCache supports multiple hardware accelerators, platforms, and Python versions (3.10–3.14), distributing packages through PyPI, TestPyPI, and Docker Hub [.github/workflows/test.yml:86-91]().

As a parent page, this section summarizes the core components and links to detailed child pages:
- [Build System](#14.1) — `pyproject.toml`, `pyproject_cli.toml`, `setup.py`, setup_extensions build profiles (CUDA, ROCm, SYCL, MUSA, RBLN) and storage backend profiles, Rust crate, wheel builds [pyproject.toml:1-20](), [.github/workflows/build_cli_artifacts.yml:14-16]().
- [CI/CD Pipelines](#14.2) — GitHub Actions workflows (`test.yml`, `cpu_device.yml`, `build_cli_artifacts.yml`, `codeql.yml`, `build_rbln_artifacts.yml`, `build_cpu_artifacts.yml`) and e2e helper scripts [.github/workflows/test.yml:1-10](), [.github/workflows/cpu_device.yml:1-15]().
- [Testing Infrastructure](#14.3) — `pytest` organization under `tests/`, native C++ tests, token-dropping integration adapters (`lmcache/integration/vllm/experimental/token_drop_adapter.py`) and publication guards [lmcache/integration/vllm/experimental/token_drop_adapter.py:98-149](), [tests/v1/test_token_drop_prefix_caching_publication_guard.py:11-31]().
- [Benchmarking Tools](#14.4) — `benchmarks/` suite and CLI bench subcommands (`server_bench`, `engine_bench`, `l2_adapter_bench`, `quality_bench`) [docs/source/developer_guide/contributing.rst:1-127]().
- [Documentation, Examples and Community](#14.5) — Sphinx docs build and `zh_CN` locale, design docs layout, `examples/` catalog, agent skills (`.claude/.agents`), contributing guidelines [docs/source/developer_guide/contpline:1-127]().

---

## 14.1 Build System

The LMCache build system compiles Python extensions and custom C++, CUDA, and Rust modules for high-performance KV cache operations. Build configuration is driven by `pyproject.toml`, `pyproject_cli.toml`, and `setup.py` [pyproject.toml:1-20](), [.github/workflows/build_cli_artifacts.yml:14-16](), [.github/workflows/build_cpu_artifacts.yml:13-18](). Compilation options and target device profiles are toggled via environment flags like `NO_GPU_EXT=1` and `NO_NATIVE_EXT=1` [.github/workflows/test.yml:129](), [.github/workflows/build_cli_artifacts.yml:65](), [.github/workflows/build_cpu_artifacts.yml:74-75]().

Title: Build System and Wheel Configuration
```mermaid
graph TB
    subgraph Configuration_Files["Configuration Entities"]
        pyproj["pyproject.toml"]
        pycli["pyproject_cli.toml"]
        setup["setup.py"]
    end

    subgraph Build_Environments["Environment Flags & Profiles"]
        no_gpu["NO_GPU_EXT=1"]
        no_native["NO_NATIVE_EXT=1"]
        rbln_ver["RBLN_VERSION"]
    end

    subgraph Compiled_Artifacts["Wheel Outputs"]
        cpu_whl["dist/lmcache-*.whl"]
        cli_whl["dist/lmcache_cli-*.whl"]
        rbln_whl["dist/*+rbln.whl"]
    end

    setup -->|CompilesExtensions| no_gpu
    pyproj -->|BuildsCpuWheel| cpu_whl
    pycli -->|BuildsCliWheel| cli_whl
    rbln_ver -->|BuildsRblnWheel| rbln_whl
```
Sources: [pyproject.toml:1-20](), [.github/workflows/build_cli_artifacts.yml:14-65](), [.github/workflows/build_cpu_artifacts.yml:13-74](), [.github/workflows/build_rbln_artifacts.yml:43-104]()

For details on profiles, extensions, and packaging workflows, see [Build System](#14.1).

---

## 14.2 CI/CD Pipelines

LMCache relies on a suite of GitHub Actions workflows to manage continuous integration, multi-platform artifact generation, security scanning, and automated publishing [.github/workflows/test.yml:1-10](), [.github/workflows/codeql.yml:1-22](), [.github/workflows/cpu_device.yml:1-15](). Workflows are partitioned by responsibility—such as CPU unit tests, GPU device tests, and CLI artifact building—to optimize execution times [.github/workflows/test.yml:79-138](), [.github/workflows/build_cli_artifacts.yml:36-40](), [.github/workflows/cpu_device.yml:41-56]().

Title: CI/CD Workflow and Job Execution Hierarchy
```mermaid
graph TD
    subgraph Workflows[".github/workflows/ Files"]
        test_yml[".github/workflows/test.yml"]
        cpu_yml[".github/workflows/cpu_device.yml"]
        cli_yml[".github/workflows/build_cli_artifacts.yml"]
        codeql_yml[".github/workflows/codeql.yml"]
    end

    subgraph Workflow_Jobs["Workflow Jobs and Steps"]
        changes_job["changes"]
        test_job["test"]
        cpu_device_job["cpu-device-test"]
        cli_artifact_job["build-cli-artifacts"]
        codeql_job["analyze"]
    end

    test_yml --> changes_job
    changes_job --> test_job
    cpu_yml --> cpu_device_job
    cli_yml --> cli_artifact_job
    codeql_yml --> codeql_job
```
Sources: [.github/workflows/test.yml:29-84](), [.github/workflows/cpu_device.yml:41-88](), [.github/workflows/build_cli_artifacts.yml:36-40](), [.github/workflows/codeql.yml:24-32]()

For details, see [CI/CD Pipelines](#14.2).

---

## 14.3 Testing Infrastructure

The testing infrastructure runs unit, integration, and end-to-end correctness validations across multiple Python runtimes (3.10–3.14) and hardware backends [.github/workflows/test.yml:86-91](). Tests are organized under `tests/` using `pytest`, supporting device-specific markers (`cuda`, `musa`, `xpu`, `npu`, `neuron`, `rbln`) [.github/workflows/test.yml:137](). Specialized hooks and guards, such as `install_token_drop_allocator_adapter()` and `install_token_drop_prefix_caching_publication_guard()`, are validated in dedicated test modules like `tests/v1/test_token_drop_prefix_caching_publication_guard.py` [lmcache/integration/vllm/experimental/token_drop_adapter.py:98-149](), [tests/v1/test_token_drop_prefix_caching_publication_guard.py:11-31]().

Sources: [.github/workflows/test.yml:131-197](), [lmcache/integration/vllm/experimental/token_drop_adapter.py:98-149](), [tests/v1/test_token_drop_prefix_caching_publication_guard.py:11-31]()

For details, see [Testing Infrastructure](#14.3).

---

## 14.4 Benchmarking Tools

LMCache provides a dedicated benchmarking suite (`benchmarks/`) along with CLI subcommands (`server_bench`, `engine_bench`, `l2_adapter_bench`, `quality_bench`) to evaluate serving performance, Time to First Token (TTFT), inter-token latency, and L2 storage backend throughput [docs/source/developer_guide/contributing.rst:1-127]().

Sources: [docs/source/developer_guide/contributing.rst:1-127]()

For details, see [Benchmarking Tools](#14.4).

---

## 14.5 Documentation, Examples and Community

Documentation is built using Sphinx with support for multi-language locales (such as `zh_CN`), structured design docs, and an extensive `examples/` catalog [docs/source/developer_guide/contributing.rst:1-127](). Additionally, the project incorporates agent skills under `.claude/.agents` and contribution guidelines to assist developers [docs/source/developer_guide/contributing.rst:1-127]().

Sources: [docs/source/developer_guide/contributing.rst:1-127]()

For details, see [Documentation, Examples and Community](#14.5).

---

