<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/vllm · page 11 Build System and Deployment · fetched 2026-11-22 -->

# Build System and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/image_build/image_build.sh](.buildkite/image_build/image_build.sh)
- [.buildkite/image_build/image_build_arm64.sh](.buildkite/image_build/image_build_arm64.sh)
- [.buildkite/image_build/image_build_cpu.sh](.buildkite/image_build/image_build_cpu.sh)
- [.buildkite/image_build/image_build_cpu_arm64.sh](.buildkite/image_build/image_build_cpu_arm64.sh)
- [.buildkite/image_build/image_build_hpu.sh](.buildkite/image_build/image_build_hpu.sh)
- [.buildkite/image_build/image_build_torch_nightly.sh](.buildkite/image_build/image_build_torch_nightly.sh)
- [.buildkite/image_build/image_build_xpu.sh](.buildkite/image_build/image_build_xpu.sh)
- [.buildkite/image_build/zstd.hcl](.buildkite/image_build/zstd.hcl)
- [.buildkite/release-pipeline.yaml](.buildkite/release-pipeline.yaml)
- [.buildkite/scripts/annotate-image-build.sh](.buildkite/scripts/annotate-image-build.sh)
- [.buildkite/scripts/cleanup-nightly-builds.sh](.buildkite/scripts/cleanup-nightly-builds.sh)
- [.buildkite/scripts/docker-build-metadata-args.sh](.buildkite/scripts/docker-build-metadata-args.sh)
- [.buildkite/scripts/publish-release-images.sh](.buildkite/scripts/publish-release-images.sh)
- [.buildkite/scripts/publish-zstd-image.sh](.buildkite/scripts/publish-zstd-image.sh)
- [.buildkite/scripts/push-nightly-builds-cpu.sh](.buildkite/scripts/push-nightly-builds-cpu.sh)
- [.buildkite/scripts/push-nightly-builds.sh](.buildkite/scripts/push-nightly-builds.sh)
- [.buildkite/scripts/rocm/publish.sh](.buildkite/scripts/rocm/publish.sh)
- [.buildkite/scripts/xpu/push-nightly-builds-xpu.sh](.buildkite/scripts/xpu/push-nightly-builds-xpu.sh)
- [.buildkite/test_areas/docker.yaml](.buildkite/test_areas/docker.yaml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.cpu](docker/Dockerfile.cpu)
- [docker/versions.json](docker/versions.json)
- [docs/assets/contributing/dockerfile-stages-dependency.png](docs/assets/contributing/dockerfile-stages-dependency.png)
- [docs/benchmarking/README.md](docs/benchmarking/README.md)
- [docs/configuration/serve_args.md](docs/configuration/serve_args.md)
- [docs/contributing/ci/nightly_builds.md](docs/contributing/ci/nightly_builds.md)
- [docs/contributing/dockerfile/dockerfile.md](docs/contributing/dockerfile/dockerfile.md)
- [docs/deployment/docker.md](docs/deployment/docker.md)
- [docs/getting_started/installation/gpu.cuda.inc.md](docs/getting_started/installation/gpu.cuda.inc.md)
- [requirements/cuda.txt](requirements/cuda.txt)
- [requirements/rubin-prerelease.txt](requirements/rubin-prerelease.txt)
- [setup.py](setup.py)
- [tests/tools/test_docker_build_metadata_args.py](tests/tools/test_docker_build_metadata_args.py)
- [tools/ci/kernel_symbol_map.py](tools/ci/kernel_symbol_map.py)
- [tools/pre_commit/update-dockerfile-graph.sh](tools/pre_commit/update-dockerfile-graph.sh)

</details>



This page gives a high-level overview of how vLLM is built, packaged, installed, and published. It connects Docker builds, dependencies and platform variants, installation paths, and runtime kernel preparation; detailed explanations are in the child pages below. [docker/Dockerfile:1-6](), [docs/getting_started/installation/gpu.cuda.inc.md:17-27]()

For runtime environment variables, see [Environment Variables System](#2.3). For `torch.compile` configuration, see [Compilation Configuration and Optimization Levels](#2.4). For hardware-specific runtime behavior, see [Platform Support](#10).

Sources: [docker/Dockerfile:1-6](), [docs/getting_started/installation/gpu.cuda.inc.md:17-27]()

---

## Overview

Build and deployment span several connected stages: platform-specific dependencies and build arguments shape the artifact; Docker can build and package vLLM; installation can use precompiled wheels or a source checkout; and some kernels may be installed or compiled at runtime. The GPU Dockerfile exposes configurable base images and package indexes, while the CUDA requirements file pins a platform-specific dependency set. [docker/Dockerfile:25-50](), [docker/Dockerfile:66-80](), [requirements/cuda.txt:1-18](), [docs/getting_started/installation/gpu.cuda.inc.md:17-27](), [docs/getting_started/installation/gpu.cuda.inc.md:36-48]()

The CPU Dockerfile is a separate build path that documents `linux/amd64` and `linux/arm64` support and provides targets for serving, tests, and development. Release automation builds platform-specific wheels, while image publishing assembles and promotes image families. [docker/Dockerfile.cpu:1-18](), [.buildkite/release-pipeline.yaml:21-48](), [.buildkite/scripts/publish-release-images.sh:33-63]()

### Build and deployment concepts mapped to code

```mermaid
flowchart LR
    subgraph NaturalLanguage["Build and deployment stages"]
        direction LR
        BuildInputs["Build versions and indexes"] --> DockerBuild["Docker image build"]
        DockerBuild --> WheelBuild["Wheel artifact"]
        WheelBuild --> Install["Python installation"]
        Install --> KernelSetup["Kernel download or runtime compilation"]
    end

    subgraph CodeEntities["Code entities"]
        direction LR
        DockerArgs["docker/Dockerfile ARG"]
        DockerStages["docker/Dockerfile AS base"]
        ReleaseBuild[".buildkite/release-pipeline.yaml"]
        Requirements["requirements/cuda.txt"]
        PrebuiltInstall["gpu.cuda.inc.md pre-built wheels"]
        KernelCommand["vllm download-kernels"]
    end

    BuildInputs -.-> DockerArgs
    DockerBuild -.-> DockerStages
    WheelBuild -.-> ReleaseBuild
    Install -.-> Requirements
    Install -.-> PrebuiltInstall
    KernelSetup -.-> KernelCommand
```

Sources: [docker/Dockerfile:25-50](), [docker/Dockerfile:66-80](), [docker/Dockerfile:100-103](), [requirements/cuda.txt:1-18](), [.buildkite/release-pipeline.yaml:21-48](), [docs/getting_started/installation/gpu.cuda.inc.md:22-48]()

### Build variants mapped to code entities

```mermaid
flowchart TD
    subgraph NaturalLanguage["Platform and release variants"]
        direction TB
        CUDA["CUDA build"]
        CPU["CPU build"]
        ROCm["ROCm image"]
        XPU["XPU image"]
        Architecture["Architecture-specific artifacts"]
    end

    subgraph CodeEntities["Build and publishing entities"]
        direction TB
        CudaRequirements["requirements/cuda.txt"]
        CudaRelease[".buildkite/release-pipeline.yaml CUDA wheel steps"]
        CpuRelease[".buildkite/release-pipeline.yaml CPU wheel steps"]
        ImagePublisher["publish-release-images.sh target list"]
        ArchArgs["CUDA_ARCH_X86 and CUDA_ARCH_AARCH64"]
    end

    CUDA -.-> CudaRequirements
    CUDA -.-> CudaRelease
    CPU -.-> CpuRelease
    ROCm -.-> ImagePublisher
    XPU -.-> ImagePublisher
    Architecture -.-> ArchArgs
```

Sources: [requirements/cuda.txt:1-18](), [.buildkite/release-pipeline.yaml:1-12](), [.buildkite/release-pipeline.yaml:21-48](), [.buildkite/release-pipeline.yaml:57-75](), [.buildkite/scripts/publish-release-images.sh:11-18]()

---

## 11.1 Docker Multi-Stage Build

`docker/Dockerfile` defines build arguments for versions, base images, package indexes, and optional build features, then begins its staged pipeline with a `base` stage. Release automation invokes Docker builds for wheel artifacts, while separate image-publishing automation handles platform-specific image families. [docker/Dockerfile:25-50](), [docker/Dockerfile:66-103](), [.buildkite/release-pipeline.yaml:21-48](), [.buildkite/scripts/publish-release-images.sh:11-18]()

The CPU build uses `docker/Dockerfile.cpu`, which documents serving, test, and development targets for supported CPU architectures. For details on stage dependencies, image variants, and optimization, see [Docker Multi-Stage Build](#11.1). [docker/Dockerfile.cpu:1-18]()

Sources: [docker/Dockerfile:25-50](), [docker/Dockerfile:66-103](), [.buildkite/release-pipeline.yaml:21-48](), [.buildkite/scripts/publish-release-images.sh:11-18](), [docker/Dockerfile.cpu:1-18]()

---

## 11.2 Dependency Management

Dependencies are organized by platform: `requirements/cuda.txt` includes shared requirements and NVIDIA-specific packages, including pinned PyTorch and related CUDA ecosystem dependencies. The Docker build exposes configurable package indexes, and the CUDA installation documentation describes prebuilt-wheel installation as well as source-based and Python-only development paths. [requirements/cuda.txt:1-18](), [docker/Dockerfile:66-80](), [docs/getting_started/installation/gpu.cuda.inc.md:22-27](), [docs/getting_started/installation/gpu.cuda.inc.md:101-120]()

For requirements-file structure, PyTorch version handling, precompiled wheels, and setup/CMake/Rust integration, see [Dependency Management](#11.2). The build configuration in `setup.py` selects a target device and includes integration points for CMake extensions and Rust builds. [setup.py:17-23](), [setup.py:49-66](), [setup.py:202-208]()

Sources: [requirements/cuda.txt:1-18](), [docker/Dockerfile:66-80](), [docs/getting_started/installation/gpu.cuda.inc.md:22-27](), [docs/getting_started/installation/gpu.cuda.inc.md:101-120](), [setup.py:17-23](), [setup.py:49-66](), [setup.py:202-208]()

---

## 11.3 Build Variants and Configuration

The repository’s release automation builds CUDA wheels for `x86_64` and `aarch64`, and includes CPU wheel jobs for multiple targets. Release image publishing recognizes CUDA, ROCm, XPU, and CPU targets; the Dockerfile’s arguments and version metadata provide configurable build inputs. [docker/Dockerfile:25-50](), [docker/versions.json:1-23](), [.buildkite/release-pipeline.yaml:1-12](), [.buildkite/release-pipeline.yaml:21-48](), [.buildkite/release-pipeline.yaml:57-75](), [.buildkite/scripts/publish-release-images.sh:11-18]()

For CUDA, ROCm, XPU, and CPU configurations, nightly PyTorch builds, architecture targets, and build-time options, see [Build Variants and Configuration](#11.3). The CPU Dockerfile also documents `PYTHON_VERSION` and architecture-specific build arguments. [docker/Dockerfile.cpu:10-18]()

Sources: [docker/Dockerfile:25-50](), [docker/versions.json:1-23](), [.buildkite/release-pipeline.yaml:1-12](), [.buildkite/release-pipeline.yaml:21-48](), [.buildkite/release-pipeline.yaml:57-75](), [.buildkite/scripts/publish-release-images.sh:11-18](), [docker/Dockerfile.cpu:10-18]()

---

## 11.4 Runtime JIT Compilation

Installation and runtime setup can involve kernel artifacts in addition to the vLLM package. The CUDA installation documentation recommends `vllm download-kernels` for FlashInfer precompiled kernels and explains that, without them, kernels may be downloaded and compiled at startup. The GPU Dockerfile describes its final base image as including minimal dependencies for JIT compilation. [docs/getting_started/installation/gpu.cuda.inc.md:22-48](), [docker/Dockerfile:47-50]()

For FlashInfer, DeepGemm, Triton, warmup, and runtime kernel generation details, see [Runtime JIT Compilation](#11.4).

Sources: [docs/getting_started/installation/gpu.cuda.inc.md:22-48](), [docker/Dockerfile:47-50]()

---

## Related child pages

| Child page | Focus |
|---|---|
| [Docker Multi-Stage Build](#11.1) | Docker stages, dependencies, image variants, and optimization |
| [Dependency Management](#11.2) | Requirements, PyTorch versions, wheels, and native/Rust build integration |
| [Build Variants and Configuration](#11.3) | Platform targets, architecture support, and build-time options |
| [Runtime JIT Compilation](#11.4) | Runtime kernel compilation, warmup, and generated kernels |

Sources: [docker/Dockerfile:25-50](), [requirements/cuda.txt:1-18](), [.buildkite/release-pipeline.yaml:1-12](), [docs/getting_started/installation/gpu.cuda.inc.md:36-48]()

---

