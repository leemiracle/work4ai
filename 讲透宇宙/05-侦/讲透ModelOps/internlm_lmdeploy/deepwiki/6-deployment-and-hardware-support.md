<!-- source: DeepWiki mcp.deepwiki.com · repo internlm/lmdeploy · page 6 Deployment and Hardware Support · fetched 2026-11-28 -->

# Deployment and Hardware Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/docker-build/SKILL.md](.claude/skills/docker-build/SKILL.md)
- [.github/md-link-config.json](.github/md-link-config.json)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docker_dev.yml](.github/workflows/docker_dev.yml)
- [.github/workflows/test_docker.yml](.github/workflows/test_docker.yml)
- [.gitignore](.gitignore)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.jetson](docker/Dockerfile.jetson)
- [docker/Dockerfile_dev](docker/Dockerfile_dev)
- [docker/build.sh](docker/build.sh)
- [docker/install.sh](docker/install.sh)
- [docker/prepare_3rdparty_wheel.sh](docker/prepare_3rdparty_wheel.sh)
- [docs/en/get_started/ascend/get_started.md](docs/en/get_started/ascend/get_started.md)
- [docs/en/get_started/installation.md](docs/en/get_started/installation.md)
- [docs/zh_cn/get_started/ascend/get_started.md](docs/zh_cn/get_started/ascend/get_started.md)
- [docs/zh_cn/get_started/installation.md](docs/zh_cn/get_started/installation.md)
- [generate.sh](generate.sh)
- [lmdeploy/__main__.py](lmdeploy/__main__.py)
- [lmdeploy/version.py](lmdeploy/version.py)

</details>



This section provides an overview of LMDeploy's deployment options and hardware platform compatibility. LMDeploy is a Python library for compressing, deploying, and serving Large Language Models (LLMs) and Vision-Language Models (VLMs) [docs/en/get_started/installation.md:3-4](). It supports deployment across multiple hardware platforms including NVIDIA CUDA GPUs, Huawei Ascend NPUs, AMD ROCm GPUs, Cambricon MLUs, and MACA accelerators [docs/en/get_started/installation.md:6-47]().

For detailed Docker configuration and multi-stage build processes, see [Docker Deployment](#6.1). For platform-specific setup instructions and execution modes, see [Multi-Platform Support](#6.2). For inference optimization techniques including blocked KV cache and MoE optimizations, see [Performance Optimization Features](#6.3).

## Deployment Architecture

LMDeploy provides three primary deployment methods: `pip` installation (recommended), source builds, and Docker containers [docs/en/get_started/installation.md:13-31](). The system utilizes a multi-stage build process to ensure that runtime images remain lean while containing necessary platform-specific kernels and drivers [docker/Dockerfile:1-94]().

### Deployment Workflow Diagram

This diagram bridges the high-level deployment methods to the specific scripts and Docker stages used in the codebase.

```mermaid
graph TB
    subgraph "Deployment_Methods"
        PIP["pip install lmdeploy"]
        SOURCE["Source Build<br/>pip install git+..."]
        DOCKER["Docker Build<br/>docker build ."]
    end
    
    subgraph "Code_Entities_Scripts_and_Stages"
        DOCKERFILE["docker/Dockerfile"]
        INSTALL_SH["docker/install.sh"]
        BUILD_SH["docker/build.sh"]
        PREPARE_3RD["docker/prepare_3rdparty_wheel.sh"]
        
        subgraph "Docker_Stages"
            DEV_STAGE["'dev' stage<br/>Base CUDA + uv venv"]
            DEPS_STAGE["'runtime-deps-pip' stage<br/>requirements/runtime_cuda.txt"]
            WHEEL_STAGE["'lmdeploy-wheel' stage<br/>Runs build.sh"]
            FINAL_STAGE["'final' stage<br/>Runs install.sh"]
        end
    end
    
    DOCKER --> DOCKERFILE
    DOCKERFILE --> DEV_STAGE
    DEV_STAGE --> DEPS_STAGE
    DEPS_STAGE --> WHEEL_STAGE
    WHEEL_STAGE --> BUILD_SH
    DEPS_STAGE --> FINAL_STAGE
    FINAL_STAGE --> INSTALL_SH
    
    PREPARE_3RD -.-> FINAL_STAGE
    SOURCE --> BUILD_SH
```
**Sources:** [docker/Dockerfile:1-94](), [docker/install.sh:1-89](), [docker/build.sh:1-63](), [docs/en/get_started/installation.md:13-31]()

## Hardware Platform Compatibility

LMDeploy supports multiple hardware platforms through a unified architecture. While NVIDIA remains the primary target with the C++ TurboMind engine, extensive support for Huawei Ascend, AMD, and other accelerators is provided via the PyTorch engine [docs/en/get_started/installation.md:4-47]().

### Platform Support Matrix

| Platform | Backend Implementation | Supported Engines | Minimum Requirements / Specifics |
|----------|------------------------|-------------------|----------------------------------|
| **NVIDIA GPU** | `cuda` | TurboMind, PyTorch | CUDA 11.3+, Volta (sm70) to Ada (sm89) [docs/en/get_started/installation.md:6-11]() |
| **Huawei Ascend** | `ascend` | PyTorch | Atlas 800T A2/A3, 300I Duo [docs/en/get_started/ascend/get_started.md:3]() |
| **AMD GPU** | `rocm` | PyTorch | ROCm official PyTorch Docker recommended [docs/en/get_started/installation.md:47-61]() |
| **MACA** | `maca` | PyTorch | Built with `LMDEPLOY_TARGET_DEVICE=maca` [docs/en/get_started/installation.md:45]() |
| **Cambricon** | `camb` | PyTorch | Built with `LMDEPLOY_TARGET_DEVICE=camb` [docs/en/get_started/installation.md:45]() |
| **NVIDIA Jetson** | `cuda` | PyTorch | ARM64 support via `Dockerfile.jetson` [.github/workflows/test_docker.yml:106-136]() |

**Sources:** [docs/en/get_started/installation.md:6-66](), [docs/en/get_started/ascend/get_started.md:1-5]()

### Hardware-to-Code Mapping

The following diagram shows how hardware-specific logic is organized within the deployment and build infrastructure.

```mermaid
graph TD
    subgraph "Hardware_Dispatch_Logic"
        direction TB
        PT_CONFIG["PytorchEngineConfig<br/>device_type='ascend'|'cuda'|'rocm'"]
        PIPELINE["pipeline(...)<br/>backend_config=PT_CONFIG"]
    end

    subgraph "Build_Infrastructure"
        GENERATE_SH["generate.sh<br/>-DBUILD_MULTI_GPU=ON"]
        DOCKER_D["docker/Dockerfile<br/>ARG CUDA_VERSION"]
        DOCKER_A["docker/Dockerfile_ascend_a3<br/>--platform linux/arm64"]
    end

    subgraph "Runtime_Dependencies"
        NVSHMEM["nvidia-nvshmem-cu12/13"]
        NCCL["nvidia-nccl-cu12>2.29"]
        DLBLAS["dlblas==0.0.7"]
    end

    PIPELINE --> PT_CONFIG
    PT_CONFIG --> NVSHMEM
    PT_CONFIG --> NCCL
    
    GENERATE_SH --> DOCKER_D
    DOCKER_D --> NVSHMEM
    DOCKER_D --> DLBLAS
```
**Sources:** [docs/en/get_started/ascend/get_started.md:35-41](), [docker/install.sh:49-56](), [generate.sh:10-18](), [docker/Dockerfile:1-13]()

## Docker Deployment Overview

LMDeploy provides highly optimized Docker images for various environments. The standard `Dockerfile` supports multiple CUDA versions (12.6, 12.8, 13.0) and uses `uv` for fast dependency management [docker/Dockerfile:5-31]().

### Docker Image Variants
The build system produces several specialized variants:
- **CUDA Variants:** `cu12`, `cu12.8`, `cu13` targets for different NVIDIA driver generations [docker/Dockerfile:5-13]().
- **Ascend Variant:** A specialized image for Huawei Ascend NPUs using `Dockerfile_ascend_a3` and `linux/arm64` platform [.github/workflows/docker.yml:145]().
- **Jetson Variant:** Optimized for NVIDIA Jetson (L4T) via `Dockerfile.jetson` [.github/workflows/test_docker.yml:136]().

### 3rd-Party Optimizations
The build process integrates specialized libraries for performance:
- **NVSHMEM:** High-performance GPU-to-GPU communication for distributed inference [docker/install.sh:49-53]().
- **DLBLAS & DLSLIME:** Optimized BLAS and slime kernels [docker/install.sh:56]().
- **NCCL:** Optimized for specific versions to resolve memory leaks (e.g., NCCL > 2.29 for cu128) [docker/install.sh:65-70]().

**Sources:** [docker/Dockerfile:1-94](), [docker/install.sh:1-71](), [.github/workflows/docker.yml:35-147]()

## Multi-Platform Support Details

LMDeploy provides platform-specific configurations through its engine settings:

1.  **Ascend Specifics:** Supports Atlas 800T A2 (eager mode) and Atlas 300I Duo (graph mode). It supports quantization via `auto_awq` and `smooth_quant` with `--device npu` [docs/en/get_started/ascend/get_started.md:3-125]().
2.  **AMD Specifics:** Support for ROCm environments, typically deployed using the official ROCm PyTorch Docker image [docs/en/get_started/installation.md:47-66]().
3.  **General Hardware Dispatch:** The `PytorchEngineConfig` allows users to specify the `device_type` (e.g., "ascend", "cuda") to target specific hardware during initialization [docs/en/get_started/ascend/get_started.md:35-41]().

For details on how these platforms implement specific kernels, see [Performance Optimization Features](#6.3).

**Sources:** [docs/en/get_started/ascend/get_started.md:1-140](), [docs/en/get_started/installation.md:45-66]()

---

