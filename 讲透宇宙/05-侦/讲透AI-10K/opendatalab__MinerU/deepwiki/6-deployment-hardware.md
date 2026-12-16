<!-- source: DeepWiki mcp.deepwiki.com · repo opendatalab/MinerU · page 6 Deployment & Hardware · fetched 2026-11-19 -->

# Deployment & Hardware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/china/Dockerfile](docker/china/Dockerfile)
- [docker/compose.yaml](docker/compose.yaml)
- [docker/global/Dockerfile](docker/global/Dockerfile)
- [docs/en/quick_start/docker_deployment.md](docs/en/quick_start/docker_deployment.md)
- [docs/en/usage/advanced_cli_parameters.md](docs/en/usage/advanced_cli_parameters.md)
- [docs/zh/quick_start/docker_deployment.md](docs/zh/quick_start/docker_deployment.md)
- [docs/zh/usage/advanced_cli_parameters.md](docs/zh/usage/advanced_cli_parameters.md)

</details>



This page provides a high-level overview of deployment options and hardware accelerator support for MinerU 4.x. MinerU supports flexible containerized deployments via Docker and Docker Compose, alongside cross-platform hardware acceleration spanning NVIDIA, AMD, and diverse domestic accelerators.

For detailed instructions on container builds, regional Dockerfiles, and compose profiles, see [Docker Deployment](#6.1). For specific configurations regarding hardware accelerators, device-specific runtimes, and environment variables, see [Hardware Acceleration](#6.2).

---

## Docker Deployment & Compose Profiles

MinerU provides containerized environments optimized for production deployments and multi-service orchestration [docs/en/quick_start/docker_deployment.md:17-25]().

### Regional Dockerfiles & Baked-in Models
Two primary Dockerfile variants are maintained:
- **Global Dockerfile** (`docker/global/Dockerfile`): Uses official `vllm/vllm-openai` base images and fetches model weights from Hugging Face [docker/global/Dockerfile:1-25]().
- **China Dockerfile** (`docker/china/Dockerfile`): Uses DaoCloud-mirrored base images and ModelScope for domestic model weight retrieval [docker/china/Dockerfile:1-25]().

Both images install `mineru[torch]` and pre-download standard models during the build phase while locking runtime selection with `MINERU_MODEL_SOURCE=local` [docker/global/Dockerfile:15-27](), [docker/china/Dockerfile:15-27]().

### Compose Profiles
The repository provides a `docker/compose.yaml` file defining distinct service profiles (`openai-server`, `api`, `router`, and `webui`) [docker/compose.yaml:1-132](). The following diagram illustrates how these compose services map to container execution entrypoints and `mineru-kit` command line interfaces:

**Docker Service and Entrypoint Mapping**
```mermaid
graph TD
    subgraph "Compose_Profiles"
        "openai_server_profile"["openai-server"] --> "mineru_openai_server"["mineru-openai-server"]
        "api_profile"["api"] --> "mineru_api"["mineru-api"]
        "router_profile"["router"] --> "mineru_router"["mineru-router"]
        "webui_profile"["webui"] --> "mineru_webui"["mineru-webui"]
    end

    subgraph "Container_Runtime"
        "mineru_openai_server" --> |"mineru-kit vlm-server"| "vlm_server_cmd"["vlm-server"]
        "mineru_api" --> |"mineru-kit api-server"| "api-server"]
        "mineru_router" --> |"mineru-kit router"| "router"]
        "mineru_webui" --> |"mineru-kit webui"| "webui"]
    end

    subgraph "Hardware_Reservation"
        "mineru_openai_server" --> "nvidia_reservation"["NVIDIA GPU Reservation"]
        "mineru_api" --> "nvidia_reservation"
        "mineru_router" --> "nvidia_reservation"
        "mineru_webui" --> "nvidia_reservation"
    end
```
Sources: [docker/compose.yaml:1-132](), [docs/en/quick_start/docker_deployment.md:69-86]()

For complete details on building images, provenance checks, and running compose setups, see [Docker Deployment](#6.1).

Sources: [docker/global/Dockerfile:1-27](), [docker/china/Dockerfile:1-27](), [docker/compose.yaml:1-132](), [docs/en/quick_start/docker_deployment.md:1-93]()

---

## Hardware Acceleration & Accelerator Ecosystems

MinerU abstracts hardware acceleration to support standard GPU architectures as well as specialized domestic processors. Device selection and backend routing are controlled via environment variables such as `MINERU_MODEL_SMALL_BACKEND` and `MINERU_MODEL_VLM_ENGINE`, alongside device visibility masks like `CUDA_VISIBLE_DEVICES` [docker/global/Dockerfile:19-21](), [docs/en/usage/advanced_cli_parameters.md:12-21]().

### Supported Hardware Families
- **NVIDIA & AMD**: Standard CUDA and ROCm runtimes via `vLLM` and PyTorch backends.
- **Domestic Accelerators**: Dedicated container configurations and runtime bindings for Huawei Ascend (NPU), Cambricon (MLU), METAX (MACA), Enflame (GCU), MooreThreads (MUSA), Iluvatar (Corex), Hygon (DCU), and Kunlunxin (KXPU).

The relationship between environment variable flags, device runtimes, and hardware targets is structured as follows:

**Hardware Acceleration Mapping**
```mermaid
graph LR
    subgraph "Environment_Variables"
        "env_small"["MINERU_MODEL_SMALL_BACKEND"]
        "env_vlm"["MINERU_MODEL_VLM_ENGINE"]
        "env_cuda"["CUDA_VISIBLE_DEVICES"]
    end

    subgraph "Execution_Backends"
        "vllm_runtime"["vLLM Runtime"]
        "lmdeploy_runtime"["LMDeploy Runtime"]
        "torch_backend"["Torch Small Backend"]
    end

    subgraph "Hardware_Targets"
        "nvidia_cuda"["NVIDIA CUDA"]
        "huawei_npu"["Huawei Ascend NPU"]
        "domestic_accelerators"["Domestic Accelerators"]
    end

    "env_small" --> "torch_backend"
    "env_vlm" --> "vllm_runtime"
    "env_vlm" --> "lmdeploy_runtime"
    "env_cuda" --> "nvidia_cuda"

    "torch_backend" --> "nvidia_cuda"
    "torch_backend" --> "huawei_npu"
    "vllm_runtime" --> "nvidia_cuda"
    "vllm_runtime" --> "domestic_accelerators"
    "lmdeploy_runtime" --> "domestic_accelerators"
```
Sources: [docker/china/Dockerfile:19-21](), [docker/global/Dockerfile:19-21](), [docker/compose.yaml:1-132]()

For deep-dive documentation on vendor-specific Dockerfiles, environment variables, and hardware tuning, see [Hardware Acceleration](#6.2).

Sources: [docker/china/Dockerfile:1-27](), [docker/global/Dockerfile:1-27](), [docs/en/quick_start/docker_deployment.md:1-3](), [docker/compose.yaml:1-132]()

---

