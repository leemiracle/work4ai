<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 2 Installation and Deployment · fetched 2026-11-22 -->

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-docker-npu-nightly.yml](.github/workflows/release-docker-npu-nightly.yml)
- [.github/workflows/release-docker-npu.yml](.github/workflows/release-docker-npu.yml)
- [3rdparty/amd/wheel/sglang/pyproject.toml](3rdparty/amd/wheel/sglang/pyproject.toml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.cu134](docker/Dockerfile.cu134)
- [docker/npu.Dockerfile](docker/npu.Dockerfile)
- [python/pyproject.toml](python/pyproject.toml)
- [python/pyproject_cpu.toml](python/pyproject_cpu.toml)
- [python/pyproject_npu.toml](python/pyproject_npu.toml)
- [python/pyproject_other.toml](python/pyproject_other.toml)
- [python/pyproject_xpu.toml](python/pyproject_xpu.toml)
- [python/sglang/srt/entrypoints/engine.py](python/sglang/srt/entrypoints/engine.py)
- [python/sglang/srt/utils/common.py](python/sglang/srt/utils/common.py)
- [scripts/ci/npu/npu_ci_install_dependency.sh](scripts/ci/npu/npu_ci_install_dependency.sh)
- [test/registered/unit/utils/test_common.py](test/registered/unit/utils/test_common.py)

</details>



## Purpose and scope

This page gives a high-level map of SGLang installation and deployment choices. It connects the Python package and runtime entrypoints to platform-specific dependency manifests and Docker builds; detailed procedures belong on the child pages. The main package metadata requires Python 3.11 or newer [python/pyproject.toml:16]() and defines the `sglang` and `killall_sglang` CLI scripts under `[project.scripts]` [python/pyproject.toml:221-223]().

Sources: [python/pyproject.toml:16](), [python/pyproject.toml:221-223]()

---

## Package Architecture Overview

The `sglang` Python distribution includes runtime package data and exposes the `sglang` CLI [python/pyproject.toml:221-223](), [python/pyproject.toml:225-231](). Its runtime engine entrypoint is implemented in `python/sglang/srt/entrypoints/engine.py`, which coordinates the tokenizer manager, scheduler processes, detokenizer, data-parallel controller, and platform interfaces [python/sglang/srt/entrypoints/engine.py:72-78](), [python/sglang/srt/entrypoints/engine.py:113-132](). The standard dependency set defined in `python/pyproject.toml` includes PyTorch and a collection of runtime and kernel-related packages [python/pyproject.toml:24-108]().

Title: "Installation Package and Runtime Entry Points"
```mermaid
graph LR
    User["User application"]
    CLI["sglang CLI (sglang.cli.main:main)"]
    Engine["Engine entrypoint (python/sglang/srt/entrypoints/engine.py)"]
    Managers["TokenizerManager and scheduler processes"]
    Package["python/pyproject.toml"]
    Deps["Runtime dependencies"]
    User --> CLI
    User --> Engine
    CLI --> Engine
    Engine --> Managers
    Package --> CLI
    Package --> Deps
```

Sources: [python/pyproject.toml:24-108](), [python/pyproject.toml:221-223](), [python/pyproject.toml:225-231](), [python/sglang/srt/entrypoints/engine.py:72-78](), [python/sglang/srt/entrypoints/engine.py:113-132]()

---

## Installation Method Overview

The project metadata defines the core `sglang` package, its required dependencies, optional dependency groups, and CLI scripts [python/pyproject.toml:11-16](), [python/pyproject.toml:115-223](). The repository also provides alternate manifests for CPU, NPU, XPU, and other platform-specific configurations [python/pyproject_npu.toml:1-18](), [python/pyproject_xpu.toml:1-18](), [python/pyproject_other.toml:1-22](). Dockerfiles offer containerized deployment paths, including CUDA multi-stage builds and specialized CUDA 13.4 variants [docker/Dockerfile:1-18](), [docker/Dockerfile.cu134:1-27]().

Title: "Installation Choices and Repository Entities"
```mermaid
graph LR
    Install["Installation route"]
    PyPI["python/pyproject.toml"]
    Platform["python/pyproject_npu.toml and python/pyproject_xpu.toml"]
    Source["Source build inputs"]
    Docker["docker/Dockerfile"]
    Runtime["sglang CLI and SRT runtime"]
    Install --> PyPI
    Install --> Platform
    Install --> Source
    Install --> Docker
    PyPI --> Runtime
    Platform --> Runtime
    Source --> Runtime
    Docker --> Runtime
```

For details, see [Installation Methods](#2.1).

Sources: [python/pyproject.toml:11-16](), [python/pyproject.toml:115-223](), [python/pyproject_npu.toml:1-18](), [python/pyproject_xpu.toml:1-18](), [python/pyproject_other.toml:1-22](), [docker/Dockerfile:1-18]()

---

## Hardware Platform Configuration

Platform manifests express differences in dependency pins and package sources across hardware targets. For instance, `python/pyproject_xpu.toml` specifies XPU-specific Torch and Triton packages [python/pyproject_xpu.toml:62-99](), while `python/pyproject_npu.toml` provides an Ascend NPU manifest [python/pyproject_npu.toml:1-18](); alternate configurations also cover ROCm, HPU, MUSA, and MPS [python/pyproject_other.toml:113-230](). At runtime, `engine.py` imports `current_platform` [python/sglang/srt/entrypoints/engine.py:131](), and `common.py` implements hardware checks such as `is_mlu()` [python/sglang/srt/utils/common.py:76-79]().

Title: "Hardware Choices to Platform Manifests and Runtime"
```mermaid
graph LR
    Hardware["Target hardware"]
    CUDA["python/pyproject.toml"]
    ROCm["python/pyproject_other.toml srt_hip groups"]
    NPU["python/pyproject_npu.toml"]
    XPU["python/pyproject_xpu.toml"]
    MPS["python/pyproject_other.toml srt_mps"]
    Runtime["current_platform in engine.py"]
    Hardware --> CUDA
    Hardware --> ROCm
    Hardware --> NPU
    Hardware --> XPU
    Hardware --> MPS
    CUDA --> Runtime
    ROCm --> Runtime
    NPU --> Runtime
    XPU --> Runtime
    MPS --> Runtime
```

For details, see [Hardware Platform Configuration](#2.2).

Sources: [python/pyproject.toml:24-108](), [python/pyproject_other.toml:113-230](), [python/pyproject_npu.toml:1-18](), [python/pyproject_xpu.toml:62-99](), [python/sglang/srt/entrypoints/engine.py:131](), [python/sglang/srt/utils/common.py:76-79]()

---

## Docker Deployment

The primary `docker/Dockerfile` starts from an NVIDIA CUDA development image, establishes a virtual environment using `uv`, installs system packages, and defines parallel builder stages [docker/Dockerfile:5-18](), [docker/Dockerfile:44-64](), [docker/Dockerfile:66-136](), [docker/Dockerfile:162-179](). The `docker/Dockerfile.cu134` variant targets CUDA 13.4 and exposes build arguments for selecting source builds or prebuilt wheels [docker/Dockerfile.cu134:5-27]().

### Multi-Stage Docker Build Pipeline

The Dockerfile implements a BuildKit stage layout where a base stage feeds dependency builders, whose artifacts are combined in the framework stage [docker/Dockerfile:162-179](). Image variants and deployment best practices are documented in the child section.

Title: "Docker Build Stage Relationships"
```mermaid
graph TB
    Base["base"]
    TorchDeps["torch_deps"]
    FlashCache["flashinfer_cache"]
    HPC["hpc_ops_builder"]
    DevTools["devtools_builder"]
    Router["router_builder"]
    Framework["framework"]
    Base --> TorchDeps
    TorchDeps --> FlashCache
    TorchDeps --> HPC
    Base --> DevTools
    Base --> Router
    TorchDeps --> Framework
    FlashCache --> Framework
    HPC --> Framework
    DevTools --> Framework
    Router --> Framework
```

### Supported Docker Image Variants

Provided Dockerfiles define configurations for CUDA 13.0.3 and CUDA 13.4.1 [docker/Dockerfile:5-11](), [docker/Dockerfile.cu134:5-27](). Alternative hardware platform manifests are maintained separately [python/pyproject_other.toml:113-230](), [python/pyproject_npu.toml:1-18](), [python/pyproject_xpu.toml:1-18]().

For details, see [Docker Deployment](#2.3).

Sources: [docker/Dockerfile:5-18](), [docker/Dockerfile:44-64](), [docker/Dockerfile:66-136](), [docker/Dockerfile:162-179](), [docker/Dockerfile.cu134:5-27](), [python/pyproject_other.toml:113-230](), [python/pyproject_npu.toml:1-18](), [python/pyproject_xpu.toml:1-18]()

---

## Multi-Node and Distributed Deployment

The engine entrypoint imports process-launch functions such as `run_scheduler_process`, `run_detokenizer_process`, and `run_data_parallel_controller_process`, alongside `ServerArgs` and network utility functions [python/sglang/srt/entrypoints/engine.py:72-78](), [python/sglang/srt/entrypoints/engine.py:113-118](), [python/sglang/srt/entrypoints/engine.py:146-167](). Additionally, container definitions bundle InfiniBand/RDMA and OpenMPI libraries to support distributed transport across nodes [docker/Dockerfile:86-104]().

Title: "Deployment Concepts and Engine Entities"
```mermaid
graph TB
    Cluster["Multi-node deployment"]
    Engine["engine.py"]
    Args["ServerArgs"]
    DP["run_data_parallel_controller_process"]
    Scheduler["run_scheduler_process"]
    Detokenizer["run_detokenizer_process"]
    Network["NetworkAddress and ZMQ socket utilities"]
    Cluster --> Engine
    Engine --> Args
    Engine --> DP
    Engine --> Scheduler
    Engine --> Detokenizer
    Engine --> Network
```

For details, see [Multi-Node and Distributed Deployment](#2.4), including Kubernetes-native fleet orchestration.

Sources: [python/sglang/srt/entrypoints/engine.py:72-78](), [python/sglang/srt/entrypoints/engine.py:113-118](), [python/sglang/srt/entrypoints/engine.py:146-167](), [docker/Dockerfile:86-104]()

---

This parent page links to the detailed topics:

- [Installation Methods](#2.1) — PyPI installation, source builds, and platform-specific procedures.
- [Hardware Platform Configuration](#2.2) — Platform detection and platform-specific dependencies.
- [Docker Deployment](#2.3) — Image variants, build stages, and container deployment.
- [Multi-Node and Distributed Deployment](#2.4) — Distributed setup, networking, and Kubernetes-native fleet orchestration.

---

