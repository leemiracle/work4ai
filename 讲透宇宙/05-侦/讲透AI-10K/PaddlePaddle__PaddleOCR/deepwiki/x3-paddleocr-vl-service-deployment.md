<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleOCR · extra page PaddleOCR-VL Service Deployment · fetched 2026-11-19 -->

# PaddleOCR-VL Service Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/paddleocr_vl_docker/build_pipeline.sh](deploy/paddleocr_vl_docker/build_pipeline.sh)
- [deploy/paddleocr_vl_docker/build_vlm.sh](deploy/paddleocr_vl_docker/build_vlm.sh)
- [deploy/paddleocr_vl_docker/hps/.env.example](deploy/paddleocr_vl_docker/hps/.env.example)
- [deploy/paddleocr_vl_docker/hps/README.md](deploy/paddleocr_vl_docker/hps/README.md)
- [deploy/paddleocr_vl_docker/hps/README_en.md](deploy/paddleocr_vl_docker/hps/README_en.md)
- [deploy/paddleocr_vl_docker/hps/compose.yaml](deploy/paddleocr_vl_docker/hps/compose.yaml)
- [deploy/paddleocr_vl_docker/hps/gateway.Dockerfile](deploy/paddleocr_vl_docker/hps/gateway.Dockerfile)
- [deploy/paddleocr_vl_docker/hps/gateway/app.py](deploy/paddleocr_vl_docker/hps/gateway/app.py)
- [deploy/paddleocr_vl_docker/hps/gateway/requirements.txt](deploy/paddleocr_vl_docker/hps/gateway/requirements.txt)
- [deploy/paddleocr_vl_docker/hps/pipeline.Dockerfile](deploy/paddleocr_vl_docker/hps/pipeline.Dockerfile)
- [deploy/paddleocr_vl_docker/hps/prepare.sh](deploy/paddleocr_vl_docker/hps/prepare.sh)
- [deploy/paddleocr_vl_docker/pipeline_config_fastdeploy.yaml](deploy/paddleocr_vl_docker/pipeline_config_fastdeploy.yaml)
- [deploy/paddleocr_vl_docker/pipeline_config_vllm.yaml](deploy/paddleocr_vl_docker/pipeline_config_vllm.yaml)
- [docs/version3.x/paddleocr_and_paddlex.en.md](docs/version3.x/paddleocr_and_paddlex.en.md)
- [docs/version3.x/paddleocr_and_paddlex.md](docs/version3.x/paddleocr_and_paddlex.md)
- [paddleocr/_common_args.py](paddleocr/_common_args.py)
- [paddleocr/_constants.py](paddleocr/_constants.py)
- [paddleocr/_models/base.py](paddleocr/_models/base.py)
- [paddleocr/_pipelines/base.py](paddleocr/_pipelines/base.py)
- [paddleocr/_pipelines/doc_preprocessor.py](paddleocr/_pipelines/doc_preprocessor.py)
- [paddleocr/_utils/cli.py](paddleocr/_utils/cli.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This page documents the production-grade deployment of PaddleOCR-VL as a network-accessible API service. It covers the two-tier service architecture, hardware-accelerated Docker Compose deployments, and the high-performance Triton-based serving solution (HPS) designed for high-concurrency request processing.

---

## Service Architecture

PaddleOCR-VL service deployment employs a decoupled multi-tier architecture to separate layout detection and document post-processing from the resource-intensive Vision-Language Model (VLM) inference stage.

### Standard Two-Tier Architecture
In the standard deployment pattern, the gateway container handles HTTP requests and orchestrates tasks between layout processing and VLM execution.

**Architecture: Standard Pipeline Service**
```mermaid
flowchart TD
  Client["Client (HTTP)"]
  subgraph Pipeline_Service_Container["Pipeline Container (paddleocr-vl-api)"]
    API["FastAPI HTTP Server\n(gateway/app.py)"]
    PipelineCode["PaddleOCRVL Pipeline\n(paddleocr/_pipelines/paddleocr_vl.py)"]
    LayoutDet["Layout Detection Module\n(PP-DocLayoutV3)"]
    API --> PipelineCode
    PipelineCode --> LayoutDet
  end
  subgraph VLM_Server_Container["VLM Service Container (paddleocr-vlm-server)"]
    VLMServer["vllm-server / fastdeploy-server\n(deploy/paddleocr_vl_docker/hps/gateway.Dockerfile)"]
    Backend["Backend: vLLM / FastDeploy"]
    VLMServer --> Backend
  end
  Client -- "POST /paddleocr-vl" --> API
  PipelineCode -- "REST API (server_url)" --> VLMServer
```
Sources: `[deploy/paddleocr_vl_docker/hps/README_en.md:9-19]()`, `[deploy/paddleocr_vl_docker/hps/gateway/app.py:131-136]()`, `[deploy/paddleocr_vl_docker/pipeline_config_vllm.yaml:24-65]()`

### High-Performance Serving (HPS) Architecture
For enterprise workloads, the High-Performance Serving (HPS) architecture integrates NVIDIA Triton Inference Server to manage concurrent layout parsing and page restructuring, coupled with a vLLM continuous batching backend.

**Architecture: High-Performance Serving (HPS)**
```mermaid
flowchart TD
  Client["Client (HTTP)"]
  subgraph Gateway_Container["Gateway Container (paddleocr-vl-api)"]
    FastAPI["FastAPI Gateway\n(deploy/paddleocr_vl_docker/hps/gateway/app.py)"]
    ConcControl["Concurrency Manager\n(asyncio.Semaphore)"]
  end
  subgraph Triton_Container["Triton Container (paddleocr-vl-pipeline)"]
    Layout["layout-parsing model\n(PP-DocLayoutV3)"]
    Restruct["restructure-pages model\n(CPU Post-processing)"]
  end
  subgraph VLM_Container["VLM Container (paddleocr-vlm-server)"]
    vLLM["vLLM Engine\n(PaddleOCR-VL-1.6-0.9B)"]
  end

  Client --> FastAPI
  FastAPI -- "gRPC (triton_grpc_aio)" --> Layout
  Layout -- "HTTP (vllm-server)" --> vLLM
  vLLM -- "Result" --> Restruct
  Restruct -- "Final JSON" --> FastAPI
```
Sources: `[deploy/paddleocr_vl_docker/hps/README_en.md:9-19]()`, `[deploy/paddleocr_vl_docker/hps/gateway/app.py:108-119]()`, `[deploy/paddleocr_vl_docker/hps/gateway/app.py:54-55]()`

---

## Deployment Method 1: Docker Compose (Standard)

Docker Compose provides containerized orchestration for the API gateway, Triton server, and VLM backend.

### Hardware-Specific Support
PaddleOCR-VL provides tailored build scripts and configurations supporting multiple hardware targets:

| Hardware Accelerator | Device Type Argument | Supported Backends |
|---|---|---|
| **NVIDIA GPU** | `nvidia-gpu` | vLLM, FastDeploy `[deploy/paddleocr_vl_docker/build_vlm.sh:57-57]()` |
| **Hygon DCU** | `hygon-dcu` | FastDeploy `[deploy/paddleocr_vl_docker/build_vlm.sh:57-57]()` |
| **Kunlunxin XPU** | `kunlunxin-xpu` | FastDeploy `[deploy/paddleocr_vl_docker/build_vlm.sh:57-57]()` |
| **Huawei Ascend NPU** | `huawei-npu` | FastDeploy `[deploy/paddleocr_vl_docker/build_vlm.sh:57-57]()` |

### Startup Procedure
1. Prepare the serving environment by executing `prepare.sh`, which downloads the high-stability serving SDK and configures the Triton pipeline configuration `[deploy/paddleocr_vl_docker/hps/prepare.sh:1-68]()`.
2. Configure environment overrides in `.env` (such as `HPS_PIPELINE_NAME` and `HPS_DEVICE_ID`) `[deploy/paddleocr_vl_docker/hps/.env.example:10-58]()`.
3. Launch services using Docker Compose:
```bash
cd deploy/paddleocr_vl_docker/hps
docker compose up
```

Sources: `[deploy/paddleocr_vl_docker/hps/compose.yaml:1-77]()`, `[deploy/paddleocr_vl_docker/hps/README_en.md:57-67]()`, `[deploy/paddleocr_vl_docker/build_vlm.sh:57-192]()`, `[deploy/paddleocr_vl_docker/hps/prepare.sh:1-68]()`

---

## Deployment Method 2: High-Performance Service (HPS)

The HPS infrastructure is implemented in `deploy/paddleocr_vl_docker/hps/gateway/app.py` and managed via `compose.yaml`.

### Implementation Details & Concurrency Control
The FastAPI gateway manages asynchronous client requests using independent concurrency semaphores defined in `_lifespan()`:
- **Inference Semaphore**: Governs parallel execution of GPU-bound models like `layout-parsing` (`PP-DocLayoutV3`), controlled by `HPS_MAX_CONCURRENT_INFERENCE_REQUESTS` (default: `16`) `[deploy/paddleocr_vl_docker/hps/gateway/app.py:35-37]()`.
- **Non-Inference Semaphore**: Governs CPU-bound post-processing tasks like `restructure-pages`, controlled by `HPS_MAX_CONCURRENT_NON_INFERENCE_REQUESTS` (default: `64`) `[deploy/paddleocr_vl_docker/hps/gateway/app.py:38-40]()`.
- **Triton Client**: Uses `triton_grpc_aio.InferenceServerClient` configured with custom keep-alive options and inference timeouts `[deploy/paddleocr_vl_docker/hps/gateway/app.py:108-113]()`.

### Configuration Parameters

| Environment Variable | Default | Purpose |
|---|---|---|
| `HPS_MAX_CONCURRENT_INFERENCE_REQUESTS` | `16` | Maximum concurrent layout parsing requests on GPU `[deploy/paddleocr_vl_docker/hps/gateway/app.py:35-37]()`. |
| `HPS_MAX_CONCURRENT_NON_INFERENCE_REQUESTS` | `64` | Maximum concurrent page restructuring tasks on CPU `[deploy/paddleocr_vl_docker/hps/gateway/app.py:38-40]()`. |
| `HPS_INFERENCE_TIMEOUT` | `600` | Request timeout duration in seconds `[deploy/paddleocr_vl_docker/hps/gateway/app.py:41-41]()`. |
| `HPS_UVICORN_WORKERS` | `4` | Number of worker processes spawned by Uvicorn `[deploy/paddleocr_vl_docker/hps/gateway/app.py:27-27]()`. |

Sources: `[deploy/paddleocr_vl_docker/hps/README_en.md:15-19]()`, `[deploy/paddleocr_vl_docker/hps/gateway/app.py:89-123]()`, `[deploy/paddleocr_vl_docker/hps/compose.yaml:1-28]()`

---

## Configuration and Pipeline Orchestration

Pipeline execution behavior is defined in YAML configuration files such as `pipeline_config_vllm.yaml` and `pipeline_config_fastdeploy.yaml`.

### Data Flow and Code Mapping
The data flow bridges the gateway concurrency primitives to the underlying Triton models and VLM backend servers.

**Data Flow: Gateway Concurrency to Triton and vLLM**
```mermaid
flowchart LR
  subgraph GatewayApp["gateway/app.py"]
    SemInf["inference_semaphore (asyncio.Semaphore)"]
    SemNonInf["non_inference_semaphore (asyncio.Semaphore)"]
    TritonClient["triton_client (triton_grpc_aio.InferenceServerClient)"]
  end
  subgraph PipelineConfig["pipeline_config_vllm.yaml"]
    LayoutMod["LayoutDetection\n(PP-DocLayoutV3)"]
    VLMod["VLRecognition\n(vllm-server backend)"]
  end
  subgraph ServingBackends["Backend Containers"]
    TritonSrv["Triton Server (layout-parsing)"]
    vLLMSrv["vLLM Server (vl_recognition)"]
  end

  TritonClient -- "gRPC infer()" --> TritonSrv
  TritonSrv -- "HTTP REST" --> vLLMSrv
  LayoutMod -.-> TritonSrv
  VLMod -.-> vLLMSrv
  SemInf -.-> TritonClient
```
Sources: `[deploy/paddleocr_vl_docker/hps/gateway/app.py:108-119]()`, `[deploy/paddleocr_vl_docker/pipeline_config_vllm.yaml:24-65]()`, `[deploy/paddleocr_vl_docker/hps/prepare.sh:51-55]()`

---

## Health Checks

The HPS Gateway exposes endpoints in `gateway/app.py` to monitor service liveness and backend readiness.

| Endpoint | Method | Implementation Details |
|---|---|---|
| `/health` | `GET` | Executes `health()` returning a standardized AIStudio response confirming the gateway process is running `[deploy/paddleocr_vl_docker/hps/gateway/app.py:139-142]()`. |
| `/health/ready` | `GET` | Executes `ready(request)` which calls `client.is_server_ready()` for Triton, verifies model readiness for `TRITON_MODELS` (`layout-parsing`, `restructure-pages`), and queries the VLM server health endpoint via `_check_vlm_ready()` `[deploy/paddleocr_vl_docker/hps/gateway/app.py:159-202]()`. |

Sources: `[deploy/paddleocr_vl_docker/hps/gateway/app.py:139-210]()`, `[deploy/paddleocr_vl_docker/hps/README_en.md:133-141]()`

---

