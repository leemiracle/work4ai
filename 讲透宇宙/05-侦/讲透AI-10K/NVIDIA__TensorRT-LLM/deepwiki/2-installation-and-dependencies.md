<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 2 Installation and Dependencies · fetched 2026-11-19 -->

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/CMakeLists.txt](3rdparty/CMakeLists.txt)
- [3rdparty/fetch_content.json](3rdparty/fetch_content.json)
- [3rdparty/patches/deep_ep_runtime_timeout.patch](3rdparty/patches/deep_ep_runtime_timeout.patch)
- [3rdparty/patches/deepgemm_configurable_barrier_timeout.patch](3rdparty/patches/deepgemm_configurable_barrier_timeout.patch)
- [3rdparty/patches/nccl_ep_group_timeout.patch](3rdparty/patches/nccl_ep_group_timeout.patch)
- [cpp/tensorrt_llm/cutlass_extensions/include/cutlass_extensions/gemm/collective/builders/sm90_gmma_builder_mixed_input.inl](cpp/tensorrt_llm/cutlass_extensions/include/cutlass_extensions/gemm/collective/builders/sm90_gmma_builder_mixed_input.inl)
- [cpp/tensorrt_llm/deep_gemm/CMakeLists.txt](cpp/tensorrt_llm/deep_gemm/CMakeLists.txt)
- [cpp/tensorrt_llm/flash_mla/CMakeLists.txt](cpp/tensorrt_llm/flash_mla/CMakeLists.txt)
- [docs/source/developer-guide/overview.md](docs/source/developer-guide/overview.md)
- [examples/models/core/deepseek_v4/README.md](examples/models/core/deepseek_v4/README.md)
- [scripts/attribution/data/dependency_metadata.yml](scripts/attribution/data/dependency_metadata.yml)
- [scripts/attribution/data/files_to_dependency.yml](scripts/attribution/data/files_to_dependency.yml)
- [security_scanning/docs/poetry.lock](security_scanning/docs/poetry.lock)
- [security_scanning/examples/apps/poetry.lock](security_scanning/examples/apps/poetry.lock)
- [security_scanning/examples/models/contrib/hyperclovax/poetry.lock](security_scanning/examples/models/contrib/hyperclovax/poetry.lock)
- [security_scanning/examples/ngram/poetry.lock](security_scanning/examples/ngram/poetry.lock)
- [security_scanning/examples/quantization/poetry.lock](security_scanning/examples/quantization/poetry.lock)
- [security_scanning/examples/ray_orchestrator/poetry.lock](security_scanning/examples/ray_orchestrator/poetry.lock)
- [security_scanning/examples/trtllm-eval/poetry.lock](security_scanning/examples/trtllm-eval/poetry.lock)
- [security_scanning/metadata.json](security_scanning/metadata.json)
- [security_scanning/poetry.lock](security_scanning/poetry.lock)
- [security_scanning/pyproject.toml](security_scanning/pyproject.toml)
- [security_scanning/triton_backend/poetry.lock](security_scanning/triton_backend/poetry.lock)
- [tensorrt_llm/_torch/pyexecutor/hang_detector.py](tensorrt_llm/_torch/pyexecutor/hang_detector.py)
- [tensorrt_llm/_torch/pyexecutor/hang_diagnostics.py](tensorrt_llm/_torch/pyexecutor/hang_diagnostics.py)
- [tests/unittest/_torch/executor/test_hang_detector_kill.py](tests/unittest/_torch/executor/test_hang_detector_kill.py)
- [tests/unittest/_torch/executor/test_hang_diagnostics.py](tests/unittest/_torch/executor/test_hang_diagnostics.py)
- [tests/unittest/disaggregated/test_kv_transfer_fail_stop.py](tests/unittest/disaggregated/test_kv_transfer_fail_stop.py)
- [tests/unittest/disaggregated/test_unsubmitted_session.py](tests/unittest/disaggregated/test_unsubmitted_session.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the installation process for TensorRT-LLM, focusing on dependency management and environment setup for local development, production, and distributed environments. It outlines the primary installation paths, Python package version constraints, and native build environments.

This is a PARENT page. For detailed coverage of Python package management, Poetry configuration, version management, and the `build_wheel.py` script, see [Python Package and Dependencies](#2.1). For comprehensive documentation on Docker multi-stage container builds, container images, installation scripts, and third-party networking dependencies such as NIXL and UCX, refer to [Docker Images and Container Setup](#2.2).

Sources: `security_scanning/pyproject.toml:1-95`(), `3rdparty/fetch_content.json:1-133`()

---

## Installation Methods Overview

TensorRT-LLM supports multiple installation workflows tailored to various deployment scenarios, spanning pre-built container images, multi-stage container build recipes, and native Python wheels defined via Poetry (`security_scanning/pyproject.toml`) [security_scanning/pyproject.toml:1-95]().

| Method | Usage Scenario | Complexity | Key Files/Artifacts |
| :--- | :--- | :--- | :--- |
| **Pre-built Docker Images** | Production deployments and automated CI/CD | Low | NGC container registry release images |
| **Docker Build from Source** | Custom image builds and containerized workflows | Medium | `docker/Dockerfile.multi`, `docker/Makefile` |
| **Python Package / Wheel** | Local development and python-native integration | High | `security_scanning/pyproject.toml` [security_scanning/pyproject.toml:1-95](), `requirements.txt` |

### Installation Workflow and Code Entities

Title: Installation Workflow and Code Entity Mapping

```mermaid
graph TB
    subgraph "Source Space"
        PyProject["security_scanning/pyproject.toml"]
        Dockerfile["docker/Dockerfile.multi"]
        CppSrc["cpp/ directory"]
    end

    subgraph "Compilation Stage"
        CMake["CMake Build System"]
        DockerBuild["Docker Multi-Stage Build"]
    end

    subgraph "Artifact Space"
        DevelStage["devel stage container"]
        Wheel["tensorrt-llm wheel"]
    end

    PyProject --> CMake
    CppSrc --> CMake
    Dockerfile --> DockerBuild
    CMake --> Wheel
    DockerBuild --> DevelStage
```
*Figure 1: High-level compilation and packaging flow mapping source files to container stages and Python wheels.*

Sources: `security_scanning/pyproject.toml:1-95`(), `3rdparty/fetch_content.json:1-133`()

---

## Python Package and Dependencies

Python dependencies are managed via Poetry configurations and standard requirement files [security_scanning/pyproject.toml:1-95](). TensorRT-LLM targets Python versions `>=3.10,<3.13` [security_scanning/pyproject.toml:9](). 

Key package constraints include core execution runtimes (`torch>=2.14.0a0,<=2.14.0` [security_scanning/pyproject.toml:30](), `triton==3.8.0` [security_scanning/pyproject.toml:68]()), attention backends (`flashinfer-python==0.6.18` [security_scanning/pyproject.toml:59]()), and distributed communication packages (`nvidia-nccl-cu13` [security_scanning/pyproject.toml:32](), `mpi4py` [security_scanning/pyproject.toml:20](), `mooncake-transfer-engine-cuda13` [security_scanning/pyproject.toml:93]()). Additionally, native C++ dependencies are fetched via `3rdparty/fetch_content.json` [3rdparty/fetch_content.json:1-133]().

For detailed Python package specifications, Poetry configurations, lockfile version management, and the C++ FetchContent mechanism (`3rdparty/`), see [Python Package and Dependencies](#2.1).

### Dependency Subsystems and Code Entities

Title: Poetry Dependency to Runtime Subsystem Mapping

```mermaid
graph LR
    subgraph "Python Dependencies"
        TorchPkg["torch (security_scanning/pyproject.toml)"]
        TritonPkg["triton (security_scanning/pyproject.toml)"]
        FlashInferPkg["flashinfer-python (security_scanning/pyproject.toml)"]
        NcclPkg["nvidia-nccl-cu13 (security_scanning/pyproject.toml)"]
    end

    subgraph "Subsystems"
        ComputeEngine["Model Engine & Forward Pass"]
        AttentionBackends["Attention Backends"]
        DistributedInf["Distributed Execution"]
    end

    TorchPkg --> ComputeEngine
    TritonPkg --> ComputeEngine
    FlashInferPkg --> AttentionBackends
    NcclPkg --> DistributedInf
```
*Figure 2: Association between Poetry dependency declarations in `security_scanning/pyproject.toml` and core runtime subsystems.*

Sources: `security_scanning/pyproject.toml:1-95`(), `3rdparty/fetch_content.json:1-133`()

---

## Docker Images and Container Setup

Container-based deployments encapsulate the complex software stack—including CUDA toolkits, PyTorch runtimes, C++ libraries, and MPI stacks—into pre-built or custom container images. Docker multi-stage builds leverage target-specific stages defined in multi-stage Dockerfiles.

For full documentation on container image layers, multi-stage build arguments, installation scripts under `docker/common/`, and high-performance networking plugins like NIXL and UCX, see [Docker Images and Container Setup](#2.2).

Sources: `security_scanning/pyproject.toml:1-95`(), `3rdparty/fetch_content.json:1-133`()

---

# Summary

TensorRT-LLM provides flexible installation vectors spanning containerized production images, container build scripts, and native Python wheels (`security_scanning/pyproject.toml`) [security_scanning/pyproject.toml:1-95](). Precise version constraints ensure stability across complex acceleration and communication layers. For deeper technical details, consult the child pages linked above.

Sources: `security_scanning/pyproject.toml:1-95`(), `3rdparty/fetch_content.json:1-133`()

---

