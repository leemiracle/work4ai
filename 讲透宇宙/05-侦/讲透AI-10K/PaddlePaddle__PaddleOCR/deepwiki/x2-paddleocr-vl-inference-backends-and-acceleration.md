<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleOCR · extra page PaddleOCR-VL Inference Backends and Acceleration · fetched 2026-11-19 -->

# PaddleOCR-VL Inference Backends and Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Hygon-DCU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Hygon-DCU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Hygon-DCU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Hygon-DCU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL.md](docs/version3.x/pipeline_usage/PaddleOCR-VL.md)

</details>



This page covers the available inference modes, hardware requirements, and acceleration backend options for PaddleOCR-VL. It focuses on the runtime execution layer: how to choose an inference method, what hardware it requires, and how to configure it for production use.

For the overall architecture of the PaddleOCR-VL pipeline — including its models, configuration parameters, and pipeline versions — see [2.2.1](). For service deployment (Docker Compose, API endpoints, and client invocation), see [2.2.3]().

---

## Inference Method Overview

PaddleOCR-VL decomposes inference into two independent stages:

1.  **Layout analysis stage** — The model (e.g., `PP-DocLayoutV2` or `PP-DocLayoutV3`) takes the entire image as input, detects elements (tables, formulas, etc.), determines reading order, and crops sub-images [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:16-20]().
2.  **VLM-based recognition stage** — Each sub-image is fed into the VLM (e.g., `PaddleOCR-VL-0.9B`) to produce Markdown text, which is then merged [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:20-20]().

The naming convention for inference methods follows the format `<layout detection backend> + <VLM backend>`. The baseline mode where both components use PaddlePaddle natively is referred to simply as **PaddlePaddle** [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:67-69]().

**Inference Method × Hardware Support Matrix**

| Inference Method | NVIDIA GPU | Kunlunxin XPU | Hygon DCU | MetaX GPU | Iluvatar GPU | Huawei Ascend NPU | x64 CPU | Apple Silicon | AMD GPU | Intel Arc |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| PaddlePaddle | ✅ | ✅ | ✅ | ✅ | ✅ | 🚧 | ✅ | ✅ | ✅ | 🚧 |
| Transformers | ✅ | 🚧 | 🚧 | 🚧 | 🚧 | 🚧 | ✅ | 🚧 | 🚧 | 🚧 |
| PaddlePaddle + vLLM | ✅ | 🚧 | ✅ | 🚧 | 🚧 | ✅ | ❌ | ❌ | ✅ | ✅ |
| PaddlePaddle + SGLang | ✅ | 🚧 | 🚧 | 🚧 | 🚧 | 🚧 | ❌ | ❌ | 🚧 | 🚧 |
| PaddlePaddle + FastDeploy | ✅ | ✅ | 🚧 | ✅ | ✅ | 🚧 | ❌ | ❌ | 🚧 | 🚧 |
| PaddlePaddle + MLX-VLM | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ | ❌ |
| PaddlePaddle + llama.cpp | ✅ | 🚧 | 🚧 | 🚧 | 🚧 | 🚧 | ✅ | 🚧 | 🚧 | 🚧 |

✅ = supported, 🚧 = adaptation in progress, ❌ = not currently supported/applicable

> **Note:** Huawei Ascend NPU and Intel Arc GPU do not support the baseline PaddlePaddle inference method for the full pipeline; it is recommended to use the vLLM backend for VLM recognition [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md:20-21](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md:20-21]().

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:42-73](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md:20-21](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md:20-21]()

---

## NVIDIA GPU Compute Capability Requirements

When using NVIDIA GPUs, the minimum Compute Capability (CC) and CUDA version vary by backend.

| Backend | Min. Compute Capability | Min. CUDA Version |
| :--- | :--- | :--- |
| PaddlePaddle | CC ≥ 7.0 | CUDA ≥ 11.8 |
| vLLM | CC ≥ 8.0 | CUDA ≥ 12.6 |
| SGLang | 8.0 ≤ CC < 12.0 | CUDA ≥ 12.6 |
| FastDeploy | 8.0 ≤ CC < 12.0 | CUDA ≥ 12.6 |

-   Common GPUs with CC ≥ 8.0: RTX 30/40/50 series, A10, A100 [docs/version3.x/pipeline_usage/PaddleOCR-VL.md:85-85]().
-   GPUs with CC 7.x (T4, V100) can start vLLM but may encounter timeout or OOM errors — not recommended [docs/version3.x/pipeline_usage/PaddleOCR-VL.md:87-87]().
-   vLLM, SGLang, and FastDeploy do not run natively on Windows; use the provided Docker images [docs/version3.x/pipeline_usage/PaddleOCR-VL.md:73-73]().
-   NVIDIA Blackwell-architecture GPUs (RTX 50 series) require CUDA 12.9 or higher and a separate image tag (`latest-nvidia-gpu-sm120`) [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md:22-69]().

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL.md:78-88](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md:12-22]()

---

## Inference Architecture and Code Entity Mapping

The two-tier separation between the pipeline and the VLM inference service is a core design point. When a production acceleration framework is used, the VLM component runs as a standalone network service (`paddleocr genai_server`) that the pipeline (`PaddleOCRVL`) queries over HTTP.

Diagram: Two-tier Inference Architecture and Code Entities
```mermaid
graph TD
    Client["ClientCLI or Python API"] --> Pipeline["PaddleOCRVL Pipeline"]
    subgraph Local_Execution_Environment
    Pipeline --> LayoutStage["PP-DocLayoutV2/V3 Layout Analysis"]
    end
    Pipeline --> BackendRouter{"vl_rec_backend Selector"}
    subgraph Native_Local_Inference
    BackendRouter --> PaddlePredictor["PaddlePaddlePredictor paddle_static/paddle_dynamic"]
    end
    subgraph VLM_Inference_Service
    BackendRouter --> VLLMServer["vllm_server paddleocr genai_server --backend vllm"]
    BackendRouter --> SGLangServer["sglang_server paddleocr genai_server --backend sglang"]
    BackendRouter --> FastDeployServer["fastdeploy_server paddleocr genai_server --backend fastdeploy"]
    BackendRouter --> MLXServer["mlx_vlm_server mlx_vlm.server"]
    BackendRouter --> LlamaServer["llama_cpp_server"]
    end
    Pipeline --> Output["Output: Merged Markdown/JSON Result"]
```

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:16-22](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:90-94]()

---

## Default Mode: PaddlePaddle Inference

The `PaddleOCRVL` class from `paddleocr` uses PaddlePaddle inference for both layout detection and VLM by default. This mode is the simplest to set up but is not optimized for high-throughput production.

**CLI usage:**

```shell
paddleocr doc_parser --input ./input.png                        # NVIDIA GPU (default)
paddleocr doc_parser --input ./input.png --device xpu           # Kunlunxin XPU
paddleocr doc_parser --input ./input.png --device metax_gpu     # MetaX GPU
paddleocr doc_parser --input ./input.png --device iluvatar_gpu  # Iluvatar GPU
```

**Python API:**

```python
from paddleocr import PaddleOCRVL

pipeline = PaddleOCRVL()                        # NVIDIA GPU
# pipeline = PaddleOCRVL(device="xpu")          # Kunlunxin XPU
# pipeline = PaddleOCRVL(device="metax_gpu")    # MetaX GPU
# pipeline = PaddleOCRVL(device="iluvatar_gpu") # Iluvatar GPU

output = pipeline.predict("./input.png")
```

The `device` parameter accepts hardware identifiers such as `gpu`, `cpu`, `npu`, `xpu`, `dcu`, `metax_gpu`, and `iluvatar_gpu` [docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.en.md:101-101](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.en.md:97-97]().

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.en.md:101-101](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.en.md:97-97]()

---

## Inference Acceleration Frameworks

For production use, it is strongly recommended to run the VLM as a dedicated inference service using one of the supported acceleration frameworks. The `paddleocr genai_server` CLI command starts this service.

### Starting the VLM Inference Service

The `genai_server` subcommand parameters are:

| Parameter | Description |
| :--- | :--- |
| `--model_name` | Model identifier (e.g., `PaddleOCR-VL-1.6-0.9B`) |
| `--model_dir` | Local directory for model weights |
| `--host` | Server bind address |
| `--port` | Server listen port |
| `--backend` | Backend name: `vllm`, `sglang`, or `fastdeploy` |
| `--backend_config` | Path to a YAML file with backend-specific parameters |

Install the relevant backend dependencies using `paddleocr install_genai_server_deps`:

```shell
paddleocr install_genai_server_deps vllm      # installs vLLM
paddleocr install_genai_server_deps sglang    # installs SGLang
```

> **Important:** Because vLLM and SGLang may have dependency conflicts with the `transformers` library used by the local engine, it is recommended to install them in a separate virtual environment [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.md:199-199]().

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.md:204-215]()

### Connecting the Pipeline to an Acceleration Service

Once the VLM inference service is running, tell the `PaddleOCRVL` pipeline to use it via `vl_rec_backend` and `vl_rec_server_url`.

**CLI:**

```shell
paddleocr doc_parser \
  --input input.png \
  --vl_rec_backend vllm \
  --vl_rec_server_url http://localhost:8118/
```

**Python API:**

```python
from paddleocr import PaddleOCRVL

pipeline = PaddleOCRVL(
    vl_rec_backend="vllm",
    vl_rec_server_url="http://localhost:8118/",
)
```

For MLX-VLM on Apple Silicon, also specify the model identifier:

```python
pipeline = PaddleOCRVL(
    vl_rec_backend="mlx-vlm-server", 
    vl_rec_server_url="http://localhost:8111/",
    vl_rec_api_model_name="PaddlePaddle/PaddleOCR-VL-1.6",
)
```

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:100-121]()

---

## Backend-Specific Acceleration Details

### vLLM (NVIDIA GPU, Hygon DCU, Huawei Ascend NPU, Intel Arc GPU)

vLLM is the recommended backend for production on NVIDIA GPUs, Huawei Ascend NPUs, and Intel Arc GPUs. It requires FlashAttention; if CUDA compilation tools are unavailable, prebuilt wheels (version 2.8.3) are available [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.md:179-179]().

Start via Docker image (NVIDIA Blackwell architecture):

```shell
docker run -it --gpus all --network host \
    ccr-2vdh3abv-pub.cnc.bj.baidubce.com/paddlepaddle/paddleocr-genai-vllm-server:latest-nvidia-gpu-sm120 \
    paddleocr genai_server --model_name PaddleOCR-VL-1.6-0.9B --host 0.0.0.0 --port 8118 --backend vllm
```

### SGLang (NVIDIA GPU)

SGLang is supported on NVIDIA GPUs with CC in range [8.0, 12.0) [docs/version3.x/pipeline_usage/PaddleOCR-VL.md:83-83]().

```shell
paddleocr genai_server --model_name PaddleOCR-VL-1.6-0.9B --backend sglang --port 8118
```

### FastDeploy (NVIDIA GPU, MetaX GPU, Iluvatar GPU, Kunlunxin XPU)

FastDeploy is the recommended backend for non-NVIDIA accelerators that support it, such as MetaX and Iluvatar.

Start via Docker image (Iluvatar GPU example):

```shell
docker run -it --privileged --network host \
  ccr-2vdh3abv-pub.cnc.bj.baidubce.com/paddlepaddle/paddleocr-genai-fastdeploy-server:latest-iluvatar-gpu \
  paddleocr genai_server --model_name PaddleOCR-VL-1.6-0.9B --host 0.0.0.0 --port 8118 --backend fastdeploy
```

### MLX-VLM (Apple Silicon only)

MLX-VLM uses Apple's MLX framework and runs on the unified memory of Apple Silicon (M1/M2/M3/M4) [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:12-17]().

```shell
python -m pip install "mlx-vlm>=0.3.11"
mlx_vlm.server --port 8111
```

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:84-94](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.en.md:120-135](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md:134-143]()

---

## Decision Guide and Code Entity Routing

Diagram: Hardware Decision Guide and Code Routing
```mermaid
flowchart TD
    Start["User Hardware Input"] --> CheckNVIDIA{"NVIDIA GPU?"}
    CheckNVIDIA -- "Yes" --> CheckCC{"Compute Capability >= 8.0?"}
    CheckCC -- "No (T4/V100)" --> NativePaddle["PaddleOCRVL Native PaddlePaddle Mode"]
    CheckCC -- "Yes" --> CheckBlackwell{"Blackwell RTX 50?"}
    CheckBlackwell -- "Yes" --> VLLMBlackwell["vllm_server latest-nvidia-gpu-sm120"]
    CheckBlackwell -- "No" --> VLLMStandard["vllm_server or sglang_server"]
    CheckNVIDIA -- "No" --> CheckArch{"Architecture?"}
    CheckArch -- "Apple_Silicon" --> MLXBackend["PaddleOCRVL with mlx_vlm_server"]
    CheckArch -- "x64_CPU" --> CPUMode["PaddleOCRVL or llama.cpp_server"]
    CheckArch -- "Kunlunxin_XPU" --> XPUBackend["PaddlePaddle or fastdeploy_server"]
    CheckArch -- "MetaX / Iluvatar_GPU" --> FastDeployBackend["fastdeploy_server backend=fastdeploy"]
    CheckArch -- "Hygon_DCU" --> DCUBackend["PaddlePaddle or vllm_server"]
    CheckArch -- "Huawei_Ascend_NPU / Intel_Arc" --> NPUBackend["vllm_server backend=vllm"]
```

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:46-60](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md:20-21](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md:20-21]()

---

