<!-- source: DeepWiki mcp.deepwiki.com · repo google/gemma_pytorch · page 5 Deployment · fetched 2026-11-26 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/xla.Dockerfile](docker/xla.Dockerfile)
- [docker/xla_gpu.Dockerfile](docker/xla_gpu.Dockerfile)

</details>



This page documents the deployment options for Gemma PyTorch models across different hardware platforms (CPU, GPU, and TPU). It covers Docker-based deployment methods and configuration options to efficiently run Gemma models in various environments.

For information about running inference with specific model variants, see [Usage & Inference](#4).

## Deployment Overview

Gemma PyTorch supports deployment on three primary hardware platforms using Docker containers optimized for each environment:

```mermaid
flowchart TD
    subgraph "Hardware Platforms"
        CPU["CPU"]
        GPU["GPU"]
        TPU["TPU"]
    end
    
    subgraph "Docker Environments"
        Standard["docker/Dockerfile<br>Standard PyTorch"]
        XLA_CPU_TPU["docker/xla.Dockerfile<br>PyTorch/XLA for CPU/TPU"]
        XLA_GPU["docker/xla_gpu.Dockerfile<br>PyTorch/XLA for GPU"]
    end
    
    subgraph "Runtime Scripts"
        Standard_Run["scripts/run.py<br>scripts/run_multimodal.py"]
        XLA_Run["scripts/run_xla.py"]
    end
    
    CPU --> Standard
    CPU --> XLA_CPU_TPU
    GPU --> Standard
    GPU --> XLA_GPU
    TPU --> XLA_CPU_TPU
    
    Standard --> Standard_Run
    XLA_CPU_TPU --> XLA_Run
    XLA_GPU --> XLA_Run
```

Sources: [README.md:58-170](), [docker/Dockerfile:1-38](), [docker/xla.Dockerfile:1-38](), [docker/xla_gpu.Dockerfile:1-41]()

## Docker Containers

The repository provides three specialized Docker containers for different deployment scenarios:

### Standard PyTorch Container

This container supports CPU and GPU deployment using standard PyTorch.

```mermaid
graph TD
    subgraph "Standard PyTorch Container"
        BaseImage["pytorch/pytorch:2.1.2-cuda11.8-cudnn8-runtime"]
        Dependencies["Dependencies:<br>- numpy<br>- sentencepiece"]
        GemmaPackage["Gemma PyTorch Package"]
    end
    
    BaseImage --> Dependencies
    Dependencies --> GemmaPackage
```

**Build Command:**
```bash
docker build -f docker/Dockerfile ./ -t gemma:${USER}
```

Sources: [docker/Dockerfile:1-38](), [README.md:67-73]()

### PyTorch/XLA Container for TPU

This container is optimized for TPU deployment using PyTorch/XLA.

```mermaid
graph TD
    subgraph "PyTorch/XLA Container (TPU)"
        BaseImage["us-central1-docker.pkg.dev/tpu-pytorch-releases/docker/xla:nightly_3.8_tpuvm_20231128"]
        Dependencies["Dependencies:<br>- numpy<br>- sentencepiece"]
        GemmaPackage["Gemma PyTorch Package"]
    end
    
    BaseImage --> Dependencies
    Dependencies --> GemmaPackage
```

**Build Command:**
```bash
docker build -f docker/xla.Dockerfile ./ -t gemma_xla:${USER}
```

Sources: [docker/xla.Dockerfile:1-38](), [README.md:107-113]()

### PyTorch/XLA Container for GPU

This container enables XLA acceleration on GPU hardware.

```mermaid
graph TD
    subgraph "PyTorch/XLA Container (GPU)"
        BaseImage["us-central1-docker.pkg.dev/tpu-pytorch-releases/docker/xla:nightly_3.8_cuda_11.8_20231128"]
        TorchReplacement["Replace torch with:<br>- torch 2.1.1<br>- torch_xla 2.2.0rc1 (CUDA 11.8)"]
        Dependencies["Dependencies:<br>- numpy<br>- sentencepiece"]
        GemmaPackage["Gemma PyTorch Package"]
    end
    
    BaseImage --> TorchReplacement
    TorchReplacement --> Dependencies
    Dependencies --> GemmaPackage
```

**Build Command:**
```bash
docker build -f docker/xla_gpu.Dockerfile ./ -t gemma_xla_gpu:${USER}
```

Sources: [docker/xla_gpu.Dockerfile:1-41](), [README.md:116-121]()

## Runtime Environments and Configuration

Each deployment option requires specific runtime configurations:

### Standard PyTorch (CPU/GPU)

Standard PyTorch deployment supports both CPU and GPU environments with direct hardware access.

```mermaid
sequenceDiagram
    participant User
    participant Docker as "Docker Container"
    participant Runtime as "run.py/run_multimodal.py"
    participant Model as "GemmaForCausalLM"
    
    User->>Docker: Run container with:<br>- Volume mounts for model checkpoints<br>- GPU access (if using GPU)
    Docker->>Runtime: Execute with variant and device arguments
    Runtime->>Model: Load model with appropriate device placement
    Model-->>User: Inference results
```

**Key Configuration Parameters:**
- `--device`: Specify `cpu` or `cuda` for device placement
- `--variant`: Model variant (e.g., `1b`, `4b`, `27b_v3`)
- `--quant`: Optional flag to use int8 quantized model

Sources: [README.md:75-103]()

### PyTorch/XLA (CPU, TPU, GPU)

PyTorch/XLA deployment leverages the XLA compiler for optimized execution on TPUs or GPUs.

```mermaid
sequenceDiagram
    participant User
    participant Docker as "Docker Container"
    participant Runtime as "run_xla.py"
    participant XLA as "PyTorch/XLA"
    participant Model as "GemmaForCausalLM"
    
    User->>Docker: Run container with:<br>- Volume mounts for model checkpoints<br>- Hardware-specific environment variables<br>- Hardware access
    Docker->>Runtime: Execute with variant and device arguments
    Runtime->>XLA: Initialize XLA device
    XLA->>Model: Set up model with XLA placement
    Model-->>User: Inference results
```

**Key Configuration Parameters:**
- Environment variables:
  - `PJRT_DEVICE`: Set to `CPU`, `TPU`, or `CUDA` based on target hardware
  - `USE_CUDA`: Set to `1` when using CUDA with XLA
- Command arguments:
  - `--variant`: Model variant (e.g., `1b`, `4b`, `27b_v3`)
  - `--quant`: Optional flag to use int8 quantized model

Sources: [README.md:124-170]()

## Deployment Examples

### Standard PyTorch on CPU

```bash
docker run -t --rm \
    -v ${CKPT_PATH}:/tmp/ckpt \
    gemma:${USER} \
    python scripts/run.py \
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"
```

### Standard PyTorch on GPU

```bash
docker run -t --rm \
    --gpus all \
    -v ${CKPT_PATH}:/tmp/ckpt \
    gemma:${USER} \
    python scripts/run.py \
    --device=cuda \
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"
```

### PyTorch/XLA on CPU

```bash
docker run -t --rm \
    --shm-size 4gb \
    -e PJRT_DEVICE=CPU \
    -v ${CKPT_PATH}:/tmp/ckpt \
    gemma_xla:${USER} \
    python scripts/run_xla.py \
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"
```

### PyTorch/XLA on TPU

```bash
docker run -t --rm \
    --shm-size 4gb \
    -e PJRT_DEVICE=TPU \
    -v ${CKPT_PATH}:/tmp/ckpt \
    gemma_xla:${USER} \
    python scripts/run_xla.py \
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"
```

### PyTorch/XLA on GPU

```bash
docker run -t --rm --privileged \
    --shm-size=16g --net=host --gpus all \
    -e USE_CUDA=1 \
    -e PJRT_DEVICE=CUDA \
    -v ${CKPT_PATH}:/tmp/ckpt \
    gemma_xla_gpu:${USER} \
    python scripts/run_xla.py \
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"
```

Sources: [README.md:75-170]()

## Multimodal Deployment

For running multimodal models (Gemma 3 with image processing capabilities), use the `run_multimodal.py` script:

```bash
docker run -t --rm \
    --gpus all \  # for GPU deployment
    -v ${CKPT_PATH}:/tmp/ckpt \
    gemma:${USER} \
    python scripts/run_multimodal.py \
    --device=cuda \  # or "cpu"
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"  # use a multimodal variant
```

Sources: [README.md:76-103]()

## Hardware Requirements and Considerations

The hardware requirements depend on the model size:

| Model Variant | Minimum RAM (CPU) | GPU Memory | Recommended Deployment |
|---------------|-------------------|------------|------------------------|
| 1b            | 4GB               | 2GB        | CPU, GPU              |
| 4b            | 16GB              | 8GB        | GPU                   |
| 12b           | 48GB              | 24GB       | GPU, TPU              |
| 27b_v3        | 108GB             | 54GB       | GPU (multi), TPU      |

For optimal performance:
- Use GPU or TPU for larger models (4B+)
- XLA acceleration can improve throughput on both GPU and TPU
- Quantization (`--quant` flag) reduces memory requirements at the cost of some accuracy

Sources: [README.md:45-51](), [README.md:75-170]()

---

