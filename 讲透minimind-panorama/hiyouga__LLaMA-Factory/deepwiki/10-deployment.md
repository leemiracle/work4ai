<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LLaMA-Factory · page 10 Deployment · fetched 2026-11-26 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docker_npu.yml](.github/workflows/docker_npu.yml)
- [docker/docker-cuda/Dockerfile](docker/docker-cuda/Dockerfile)
- [docker/docker-cuda/Dockerfile.base](docker/docker-cuda/Dockerfile.base)
- [docker/docker-cuda/docker-compose.yml](docker/docker-cuda/docker-compose.yml)
- [docker/docker-npu/Dockerfile](docker/docker-npu/Dockerfile)
- [docker/docker-npu/OVERVIEW.md](docker/docker-npu/OVERVIEW.md)
- [docker/docker-npu/OVERVIEW.zh.md](docker/docker-npu/OVERVIEW.zh.md)
- [docker/docker-npu/docker-compose.yml](docker/docker-npu/docker-compose.yml)
- [docker/docker-rocm/Dockerfile](docker/docker-rocm/Dockerfile)
- [docker/docker-rocm/docker-compose.yml](docker/docker-rocm/docker-compose.yml)

</details>



This page describes the production deployment options for LLaMA Factory: containerized deployment via Docker, runtime environment variable configuration, and model export and quantization. It serves as an orientation and decision guide. For detailed coverage of each topic, see the child pages:

- Docker images, build arguments, and compose files → [Docker Deployment](#10.1)
- Runtime environment variables → [Environment Configuration](#10.2)
- Merging adapters, quantizing, and pushing to Hub → [Model Export and Quantization](#10.3)

For launching inference interactively or via the HTTP API, see [Inference](#8) and the [OpenAI-style API](#8.3).

---

## Deployment Options

LLaMA Factory can be deployed in three ways depending on the environment and use case:

| Method | Use Case | Entry Point |
|---|---|---|
| Docker (CUDA) | GPU servers with NVIDIA hardware | `docker/docker-cuda/Dockerfile` |
| Docker (NPU) | Ascend AI hardware (A2/A3) | `docker/docker-npu/Dockerfile` |
| Docker (ROCm) | AMD GPU servers | `docker/docker-rocm/Dockerfile` |
| Bare-metal pip install | Development, custom hardware | `pip install -e .` |
| Exported model | Serving without LLaMA Factory runtime | `llamafactory-cli export` |

The Docker images expose two standard ports: **7860** for the Gradio Web UI (LlamaBoard) and **8000** for the OpenAI-compatible API server.

Sources: [docker/docker-cuda/Dockerfile:49-54](), [docker/docker-npu/Dockerfile:48-53](), [docker/docker-rocm/Dockerfile:50-55]()

---

## Architecture Overview

**Diagram: Deployment topology and entry points**

```mermaid
graph TD
    subgraph "Hardware Targets"
        CUDA["CUDA (NVIDIA)"]
        NPU["NPU (Ascend A2/A3)"]
        ROCm["ROCm (AMD)"]
    end

    subgraph "Container Layer"
        DockerCUDA["docker-cuda/Dockerfile"]
        DockerNPU["docker-npu/Dockerfile"]
        DockerROCm["docker-rocm/Dockerfile"]
        ComposeCUDA["docker-cuda/docker-compose.yml"]
        ComposeNPU["docker-npu/docker-compose.yml"]
        ComposeROCm["docker-rocm/docker-compose.yml"]
    end

    subgraph "LLaMA Factory Runtime"
        CLI["llamafactory-cli"]
        WebUI["webui (port 7860)"]
        API["api (port 8000)"]
        Train["train"]
        Export["export"]
    end

    subgraph "Configuration"
        EnvVars["Environment Variables"]
        YAMLConfig["YAML / JSON Config Files"]
    end

    CUDA --> DockerCUDA
    NPU --> DockerNPU
    ROCm --> DockerROCm

    DockerCUDA --> ComposeCUDA
    DockerNPU --> ComposeNPU
    DockerROCm --> ComposeROCm

    ComposeCUDA & ComposeNPU & ComposeROCm --> CLI

    EnvVars --> CLI
    YAMLConfig --> CLI

    CLI --> WebUI
    CLI --> API
    CLI --> Train
    CLI --> Export
```

Sources: [docker/docker-cuda/Dockerfile](), [docker/docker-npu/Dockerfile](), [docker/docker-rocm/Dockerfile](), [docker/docker-cuda/docker-compose.yml](), [docker/docker-npu/docker-compose.yml](), [docker/docker-rocm/docker-compose.yml]()

---

## Docker Images

Three Dockerfiles are provided, one per hardware target. All share the same structure: a hardware-specific base image, `pip install -e .`, optional extras, and port declarations.

**Diagram: Dockerfile structure (code entities)**

```mermaid
graph LR
    subgraph "docker-cuda/Dockerfile"
        B1["BASE_IMAGE\nhiyouga/pytorch:th2.6.0-cu124-flashattn..."]
        A1["pip install -e ."]
        A2["requirements/metrics.txt\nrequirements/deepspeed.txt"]
        A3["INSTALL_FLASHATTN=true → flash-attn"]
        ENV1["GRADIO_SERVER_PORT=7860\nAPI_PORT=8000"]
    end

    subgraph "docker-npu/Dockerfile"
        B2["BASE_IMAGE\nquay.io/ascend/cann:9.0.0-910b..."]
        A4["requirements/npu.txt"]
        A5["pip install -e ."]
        A6["requirements/metrics.txt\nrequirements/deepspeed.txt"]
        ENV2["GRADIO_SERVER_PORT=7860\nAPI_PORT=8000"]
    end

    subgraph "docker-rocm/Dockerfile"
        B3["BASE_IMAGE\nrocm/pytorch:rocm7.2_ubuntu24.04..."]
        A7["pip install -e . --pre"]
        A8["requirements/deepspeed.txt\nrequirements/liger-kernel.txt\nrequirements/bitsandbytes.txt"]
        A9["INSTALL_FLASHATTN=true → flash-attn"]
        ENV3["GRADIO_SERVER_PORT=7860\nAPI_PORT=8000"]
    end
```

### Build Arguments

All three Dockerfiles accept common build arguments:

| Argument | Default | Effect |
|---|---|---|
| `BASE_IMAGE` | Hardware-specific image (see each Dockerfile) | Base image to build from |
| `PIP_INDEX` | `https://pypi.org/simple` | pip index URL (override for mirrors) |
| `INSTALL_FLASHATTN` | `false` | Rebuild Flash Attention from source inside the image |
| `HTTP_PROXY` | `""` | Proxy URL for pip/apt during build |

For NPU images only, `PYTORCH_INDEX` controls where `torch` and `torch-npu` wheels are fetched from.

Sources: [docker/docker-cuda/Dockerfile:2-8](), [docker/docker-npu/Dockerfile:3-9](), [docker/docker-rocm/Dockerfile:3-9]()

### Exposed Ports

| Port | Service | Environment Variable |
|---|---|---|
| `7860` | Gradio Web UI (LlamaBoard) | `GRADIO_SERVER_PORT` |
| `8000` | OpenAI-compatible API server | `API_PORT` |

Sources: [docker/docker-cuda/Dockerfile:49-54](), [docker/docker-npu/Dockerfile:48-53](), [docker/docker-rocm/Dockerfile:50-55]()

### Docker Compose

Each hardware variant ships a `docker-compose.yml` that builds the image and maps both ports. Hardware devices are reserved as follows:

| Compose file | Device reservation |
|---|---|
| `docker-cuda/docker-compose.yml` | `driver: nvidia`, `count: all`, `capabilities: [gpu]` |
| `docker-npu/docker-compose.yml` | `/dev/davinci0`, `/dev/davinci_manager`, `/dev/devmm_svm`, `/dev/hisi_hdc` |
| `docker-rocm/docker-compose.yml` | `/dev/kfd`, `/dev/dri` |

The NPU compose file defines multiple services for different CANN base images (Ubuntu vs. openEuler) and accelerators (A2 vs. A3), mapping unique host ports (7860-7863) to the container port 7860.

Sources: [docker/docker-cuda/docker-compose.yml:17-23](), [docker/docker-npu/docker-compose.yml:19-23](), [docker/docker-rocm/docker-compose.yml:17-19]()

---

## Environment Variables

Runtime behavior is controlled through environment variables rather than code changes. Key categories are:

| Category | Variables |
|---|---|
| Model hub selection | `USE_MODELSCOPE_HUB`, `USE_OPENMIND_HUB` |
| Authentication | `HF_TOKEN`, `WANDB_API_KEY`, `SWANLAB_API_KEY` |
| Distributed training | `FORCE_TORCHRUN`, `NNODES`, `NPROC_PER_NODE`, `MASTER_ADDR`, `RDZV_ID` |
| Behavior flags | `DISABLE_VERSION_CHECK`, `FORCE_CHECK_IMPORTS` |
| Container ports | `GRADIO_SERVER_PORT`, `API_PORT` |

Hardware-specific variables like `FLASH_ATTENTION_FORCE_BUILD` and `VLLM_WORKER_MULTIPROC_METHOD` are preset in the Dockerfiles.

For full details on every environment variable, see [Environment Configuration](#10.2).

Sources: [docker/docker-cuda/Dockerfile:10-18](), [docker/docker-npu/Dockerfile:11-20](), [docker/docker-rocm/Dockerfile:11-19]()

---

## Model Export

After training, adapters can be merged into the base model weights and optionally quantized using `llamafactory-cli export`. This produces a self-contained model directory that can be served without LLaMA Factory.

Supported operations during export:

- Merge LoRA/QLoRA adapters into base weights
- Quantize with bitsandbytes (4-bit/8-bit), GPTQ, or AWQ
- Push the resulting model to the Hugging Face Hub

The export process is driven by `ExportArguments` fields such as `export_dir`, `export_hub_model_id`, and `export_quantization_bit`.

For full details on export options and the underlying `export_model` function, see [Model Export and Quantization](#10.3).

---

## Pre-built Docker Images on Docker Hub

Images are built and published automatically by GitHub Actions workflows. The NPU images use a detailed tagging scheme including CANN and `torch-npu` versions.

| Image Registry | Hardware Support |
|---|---|
| `docker.io/hiyouga/llamafactory` | CUDA (default), NPU |
| `quay.io/ascend/llamafactory` | NPU (Ascend) |

NPU image tags follow the format: `<version>-cann<cann>-torch_npu<npu>-<accel>-<os>-<python>`.

Sources: [.github/workflows/docker.yml:72-81](), [.github/workflows/docker_npu.yml:104-116](), [docker/docker-npu/OVERVIEW.md:52-73]()

---

