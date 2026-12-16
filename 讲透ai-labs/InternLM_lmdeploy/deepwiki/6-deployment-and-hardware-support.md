<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/lmdeploy · page 6 Deployment and Hardware Support · fetched 2026-11-19 -->

# Deployment and Hardware Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/docker-build/SKILL.md](.claude/skills/docker-build/SKILL.md)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docker_dev.yml](.github/workflows/docker_dev.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [.github/workflows/test_docker.yml](.github/workflows/test_docker.yml)
- [builder/manywheel/README.md](builder/manywheel/README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.jetson](docker/Dockerfile.jetson)
- [docker/Dockerfile_dev](docker/Dockerfile_dev)
- [docker/build.sh](docker/build.sh)
- [docker/install.sh](docker/install.sh)
- [docker/prepare_3rdparty_wheel.sh](docker/prepare_3rdparty_wheel.sh)
- [lmdeploy/pytorch/backends/dlinfer/camb/op_backend.py](lmdeploy/pytorch/backends/dlinfer/camb/op_backend.py)
- [lmdeploy/pytorch/backends/dlinfer/maca/op_backend.py](lmdeploy/pytorch/backends/dlinfer/maca/op_backend.py)
- [requirements/runtime_ascend.txt](requirements/runtime_ascend.txt)
- [requirements/runtime_camb.txt](requirements/runtime_camb.txt)
- [requirements/runtime_cuda.txt](requirements/runtime_cuda.txt)
- [requirements/runtime_maca.txt](requirements/runtime_maca.txt)
- [requirements/runtime_rocm.txt](requirements/runtime_rocm.txt)
- [setup.py](setup.py)

</details>



This section provides an overview of LMDeploy's deployment options and hardware platform compatibility. LMDeploy is a toolkit for compressing, deploying, and serving Large Language Models (LLMs) and Vision-Language Models (VLMs). It supports a wide array of hardware accelerators, including NVIDIA GPUs, Huawei Ascend NPUs, AMD ROCm GPUs, Cambricon MLUs, and MACA accelerators [requirements/runtime_cuda.txt:1-13](), [requirements/runtime_ascend.txt:1-10](), [requirements/runtime_camb.txt:1-9](), [requirements/runtime_maca.txt:1-10]().

For detailed Docker configuration and multi-stage build processes, see [Docker Deployment](#6.1). For platform-specific setup instructions and execution modes, see [Multi-Platform Support](#6.2). For inference optimization techniques including blocked KV cache and MoE optimizations, see [Performance Optimization Features](#6.3).

## Deployment Architecture

LMDeploy uses a robust multi-stage Docker build process to create efficient runtime images while managing dependencies and build tools separately. This process allows for including platform-specific compilation steps, Python virtual environment setup, and third-party wheel preparation during build stages, ultimately producing lean production containers with all required optimizations and accelerators integrated [docker/Dockerfile:1-117](), [docker/install.sh:1-112](), [docker/prepare_3rdparty_wheel.sh:1-64]().

The deployment supports multiple installation workflows including direct `pip install`, editable source builds, and Docker container builds enabling flexible development and production usage.

### Deployment Workflow Diagram

This diagram links high-level deployment methods to concrete code entities such as Dockerfile stages and install scripts:

```mermaid
graph TB
    subgraph Deployment_Methods
        PIP["pip install lmdeploy"]
        SOURCE["Source Build<br/>pip install -e ."]
        DOCKER["Docker Build<br/>docker build ."]
    end
    
    subgraph Code_Entities_and_Scripts
        DOCKERFILE["docker/Dockerfile"]
        INSTALL_SH["docker/install.sh"]
        BUILD_SH["docker/build.sh"]
        PREPARE_3RD["docker/prepare_3rdparty_wheel.sh"]
        
        subgraph Docker_Build_Stages
            DEV_STAGE["'dev' stage<br/>Base CUDA + uv venv"]
            DEPS_STAGE["'runtime-deps-pip' stage<br/>requirements/runtime_cuda.txt"]
            THIRDPARTY_STAGE["'thirdparty-wheels' stage<br/>prepare_3rdparty_wheel.sh"]
            WHEEL_STAGE["'lmdeploy-wheel' stage<br/>Runs build.sh"]
            FINAL_STAGE["'final' stage<br/>Runs install.sh"]
        end
    end
    
    DOCKER --> DOCKERFILE
    DOCKERFILE --> DEV_STAGE
    DEV_STAGE --> DEPS_STAGE
    DEPS_STAGE --> THIRDPARTY_STAGE
    THIRDPARTY_STAGE --> PREPARE_3RD
    THIRDPARTY_STAGE --> WHEEL_STAGE
    WHEEL_STAGE --> BUILD_SH
    THIRDPARTY_STAGE --> FINAL_STAGE
    FINAL_STAGE --> INSTALL_SH
    
    SOURCE --> BUILD_SH
```

**Sources:** [docker/Dockerfile:19-112](), [docker/install.sh:1-112](), [docker/build.sh:1-11](), [docker/prepare_3rdparty_wheel.sh:1-64]()

## Hardware Platform Compatibility

LMDeploy supports multiple hardware platforms through specialized requirement files, Dockerfile configurations, and backend integration layers. These enable model execution and acceleration on diverse devices including mainstream GPUs and specialized AI hardware.

### Platform Support Matrix

| Platform        | Requirement File           | Key Dependencies                    | Docker Target / File                    |
|-----------------|----------------------------|-----------------------------------|---------------------------------------|
| **NVIDIA GPU**  | `runtime_cuda.txt`          | `torch`, `triton`, `flash-attn-3` | CUDA versions `cu128`, `cu130` [docker/Dockerfile:5-12]() |
| **Huawei Ascend** | `runtime_ascend.txt`       | `torch-npu`, `dlinfer-ascend`     | `Dockerfile_ascend_a3` [.github/workflows/docker.yml:151]() |
| **AMD GPU (ROCm)** | `runtime_rocm.txt`         | `torch`, `triton`                  | Platform-specific ROCm runtime        |
| **MACA Accelerator** | `runtime_maca.txt`         | `dlinfer-maca`, `triton`           | Platform-specific MACA support         |
| **Cambricon NPU** | `runtime_camb.txt`          | `dlinfer-camb`                     | Platform-specific Cambricon integration  |
| **NVIDIA Jetson** | `runtime_cuda.txt`          | `torch`, `torchvision`             | `Dockerfile.jetson` [.github/workflows/test_docker.yml:136]() |

**Sources:** [requirements/runtime_cuda.txt:1-13](), [requirements/runtime_ascend.txt:1-10](), [requirements/runtime_maca.txt:1-10](), [requirements/runtime_camb.txt:1-9](), [.github/workflows/docker.yml:42-46]()

### Hardware-to-Code Mapping Diagram

This diagram illustrates key hardware platforms and their associated code-level artifacts within LMDeploy’s deployment and environment validation infrastructure:

```mermaid
graph TD
    subgraph Environment_Validation
        CHECK_ENV["`lmdeploy check_env` CLI"]
        TRITON_CHECK["`TritonChecker` class<br/>method: `check_version()`"]
    end

    subgraph Build_Infrastructure
        MANY_WHEEL["`builder/manywheel`<br/>`build_all_wheel.sh`"]
        DOCKER_CUDA["`docker/Dockerfile`<br/>ARG `CUDA_VERSION`"]
        DOCKER_ASCEND["`docker/Dockerfile_ascend_a3`"]
    end

    subgraph Platform_Dependencies
        NVSHMEM["`nvidia-nvshmem-cu12` / `cu13` wheels"]
        NCCL["`nvidia-nccl-cu12/13>=2.30.4`"]
        DLSLIME["`dlslime==0.0.2.post1`"]
        DEEP_EP["`DeepEP` wheel"]
    end

    CHECK_ENV --> TRITON_CHECK
    DOCKER_CUDA --> NVSHMEM
    DOCKER_CUDA --> NCCL
    DOCKER_CUDA --> DLSLIME
    DOCKER_CUDA --> DEEP_EP
    MANY_WHEEL --> DOCKER_CUDA
```

**Sources:** [lmdeploy/pytorch/check_env/triton.py:10-29](), [docker/install.sh:80-115](), [builder/manywheel/README.md:1-37](), [docker/prepare_3rdparty_wheel.sh:15-35]()

## Docker Deployment Overview

LMDeploy offers highly optimized Docker images tailored to diverse deployment environments and hardware targets. The principal `docker/Dockerfile` supports CUDA versions 12.8 and 13.0, leveraging the `uv` tool for fast Python package install and virtual environment setup during the dev stage [docker/Dockerfile:5-48]().

### Docker Image Variants

- **CUDA Versions:** Targets include `cu128` (PyTorch wheels built for CUDA 12.6 compatibility) and `cu130` (CUDA 13.0) [docker/Dockerfile:9-12]().
- **Huawei Ascend:** Special image built for Ascend NPUs with ARM64 platform support, defined by `docker/Dockerfile_ascend_a3` and CI workflows [.github/workflows/docker.yml:151]().
- **Jetson:** ARM64-targeted image optimized for NVIDIA Jetson devices, managed via `docker/Dockerfile.jetson` [.github/workflows/test_docker.yml:136]().

### 3rd-Party Performance Optimizations in Docker

The build process integrates several performance-enhancing third-party components:

- **NVSHMEM:** Enables high throughput GPU-to-GPU communication with versions matched to CUDA 12 or 13 [docker/install.sh:80-84]().
- **DeepSeek Libraries:** Includes `DeepEP`, `DeepGEMM` (efficient matrix multiplication), and `FlashMLA` kernels to accelerate MoE and attention-heavy workloads [docker/prepare_3rdparty_wheel.sh:16-35]().
- **NCCL Upgrade:** Ensures NVIDIA Collective Communications Library version `2.30.4` or higher for enhanced multi-GPU operations, with explicit version checks during install [docker/install.sh:111-115]().

**Sources:** [docker/Dockerfile:1-117](), [docker/install.sh:80-151](), [.github/workflows/docker.yml:36-153]()

## Multi-Platform Support Details

LMDeploy supports diverse hardware backends through modular backend implementations and customized runtime dependencies.

1. **Huawei Ascend:** Uses the customized `torch-npu` runtime and leverages `dlinfer-ascend` for device-specific acceleration [requirements/runtime_ascend.txt:5-9]().
2. **MACA Accelerator:** Integrates via `dlinfer-maca` with special attention to MacaOpsBackend for layer-level execution [requirements/runtime_maca.txt:5-10](), [lmdeploy/pytorch/backends/dlinfer/maca/op_backend.py:1-120]().
3. **Cambricon MLU:** Support via `dlinfer-camb` backend [requirements/runtime_camb.txt:5-9]().

Triton kernel support is validated with version checks for runtime compatibility (from 3.0.0 up to 3.7.1) on NVIDIA and MACA platforms [lmdeploy/pytorch/check_env/triton.py:1-60](). This ensures kernel primitives like flash attention and FP8 blocked GEMM can run efficiently.

For deeper technical details about each platform including kernel usage and system integration, see the dedicated pages [Multi-Platform Support](#6.2) and [Performance Optimization Features](#6.3).

**Sources:** [requirements/runtime_ascend.txt:1-10](), [requirements/runtime_maca.txt:1-10](), [lmdeploy/pytorch/check_env/triton.py:1-60](), [lmdeploy/pytorch/backends/dlinfer/maca/op_backend.py:1-120]()

---

