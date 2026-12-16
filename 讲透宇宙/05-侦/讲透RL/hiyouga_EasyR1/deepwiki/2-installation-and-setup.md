<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/EasyR1 · page 2 Installation and Setup · fetched 2026-11-13 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Dockerfile.legacy](Dockerfile.legacy)
- [README.md](README.md)
- [examples/runtime_env.yaml](examples/runtime_env.yaml)

</details>



This page provides an overview of installation options and environment setup requirements for EasyR1. It covers system prerequisites, compares installation approaches, and outlines key environment configuration variables.

For detailed step-by-step instructions, see:
- [Docker and Apptainer Setup](#2.1) - Container-based installation
- [Manual Installation](#2.2) - Installation from source

## Purpose and Scope

EasyR1 installation prepares a distributed reinforcement learning training environment with:

- Python runtime with core dependencies (PyTorch, vLLM, Ray, transformers)
- CUDA-enabled GPU drivers
- Ray cluster infrastructure for distributed orchestration
- Model hub access configuration (HuggingFace or ModelScope)

After installation, proceed to [Quick Start Guide](#10.1) for running your first training job.
</thinking>

**Sources:** [README.md:38-88]()

## System Requirements

### Software Requirements

EasyR1 requires the following software components:

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.9+ | Runtime environment |
| PyTorch | 2.7.1+ or 2.8.0+ | Deep learning framework |
| CUDA | 12.6+ or 12.9+ | GPU acceleration |
| transformers | ≥4.54.0 | Model loading and tokenization |
| flash-attn | ≥2.4.3 | Efficient attention computation |
| vLLM | ≥0.8.3 (0.10.0 or 0.11.0 recommended) | Fast inference engine |
| Ray | Latest | Distributed orchestration |

**Additional Required Packages:**
- `accelerate`, `datasets`, `peft` - HuggingFace ecosystem
- `qwen-vl-utils` - Vision-language model utilities
- `wandb`, `tensorboard`, `mlflow` - Experiment tracking
- `numpy<2.0.0`, `pandas`, `pyarrow≥15.0.0` - Data processing

**Sources:** [README.md:38-46](), [Dockerfile:54-58](), [Dockerfile.legacy:54-58]()

### Hardware Requirements

The following table shows estimated GPU requirements for different model sizes and training configurations:

| Method | Precision | 1.5B | 3B | 7B | 32B | 72B |
|--------|-----------|------|----|----|-----|-----|
| GRPO Full Fine-Tuning | AMP | 2×24GB | 4×40GB | 8×40GB | 16×80GB | 32×80GB |
| GRPO Full Fine-Tuning | BF16 | 1×24GB | 1×40GB | 4×40GB | 8×80GB | 16×80GB |
| GRPO LoRA Fine-Tuning | AMP | 1×12GB | 1×24GB | 2×32GB | 2×80GB | 4×80GB |

**Notes:**
- AMP (Automatic Mixed Precision) uses dynamic precision selection
- BF16 training can be enabled via `worker.actor.fsdp.torch_dtype=bf16` and `worker.actor.optim.strategy=adamw_bf16`
- Multi-node setups require high-bandwidth network interconnects (InfiniBand or 100+ Gbps Ethernet recommended)

**Sources:** [README.md:65-76]()

## Installation Approaches

EasyR1 supports three installation methods:

**Installation Approach Decision Flow**

```mermaid
graph TB
    Start["Choose Installation Method"]
    
    Docker["Docker<br/>(Recommended)"]
    Apptainer["Apptainer<br/>(HPC Clusters)"]
    Manual["pip install<br/>(Custom Setup)"]
    
    Start -->|"Standard environment"| Docker
    Start -->|"HPC/No root access"| Apptainer
    Start -->|"Development/Custom"| Manual
    
    Docker --> DockerDetails["See section 2.1"]
    Apptainer --> ApptainerDetails["See section 2.1"]
    Manual --> ManualDetails["See section 2.2"]
```

### Method Comparison

| Method | Setup Time | Complexity | Use Case |
|--------|------------|------------|----------|
| **Pre-built Docker** | ~5 minutes | Low | Production, quick start |
| **Custom Dockerfile** | ~30-60 minutes | Medium | Custom dependencies |
| **Apptainer** | ~10 minutes | Low | HPC clusters, no root access |
| **pip install -e .** | ~15-45 minutes | High | Development, integration |

**Key Differences:**
- Docker/Apptainer provide pre-configured environments with verified dependency versions
- Manual installation requires managing PyTorch, CUDA, vLLM, and flash-attn compatibility
- All methods support the same training features once configured

For implementation details:
- Container setup: See [Docker and Apptainer Setup](#2.1)
- Source installation: See [Manual Installation](#2.2)

**Sources:** [README.md:47-88](), [Dockerfile:1-69](), [Dockerfile.legacy:1-69]()

## Available Docker Images

EasyR1 provides pre-built Docker images with verified dependency versions:

**Docker Image Variants**

| Image Tag | PyTorch | CUDA | vLLM | Python | Base Image |
|-----------|---------|------|------|--------|------------|
| `ngc-th2.8.0-cu12.9-vllm0.11.0` | 2.8.0 | 12.9 | 0.11.0 | 3.12 | `nvcr.io/nvidia/pytorch:25.05-py3` |
| `ngc-th2.7.1-cu12.6-vllm0.10.0` | 2.7.1 | 12.6 | 0.10.0 | 3.10 | `nvcr.io/nvidia/pytorch:24.08-py3` |

**Container Build Process (Dockerfile)**

```mermaid
graph LR
    FROM["FROM nvcr.io/nvidia/pytorch:25.05-py3"]
    ENV["ENV Variables<br/>MAX_JOBS=32<br/>VLLM_WORKER_MULTIPROC_METHOD=spawn"]
    UNINSTALL["RUN pip uninstall<br/>NV-forked packages"]
    TORCH["RUN pip install<br/>torch==2.8.0"]
    VLLM["RUN pip install<br/>vllm==0.11.0"]
    DEPS["RUN pip install<br/>transformers accelerate<br/>ray qwen-vl-utils"]
    FLASH["RUN wget + pip install<br/>flash_attn-2.8.3 wheel"]
    
    FROM --> ENV
    ENV --> UNINSTALL
    UNINSTALL --> TORCH
    TORCH --> VLLM
    VLLM --> DEPS
    DEPS --> FLASH
```

**Key Dockerfile Configurations:**
- [Dockerfile:6-11](): Environment variables for vLLM multiprocessing and HuggingFace transfer
- [Dockerfile:42-45](): Removes NVIDIA's custom PyTorch/flash-attn to avoid version conflicts
- [Dockerfile:54-58](): Installs core dependencies (vLLM, Ray, transformers, qwen-vl-utils)
- [Dockerfile:60-64](): Installs pre-compiled flash-attn wheel matching PyTorch ABI

For detailed container usage instructions, see [Docker and Apptainer Setup](#2.1).

For manual installation from source, see [Manual Installation](#2.2).

**Sources:** [Dockerfile:1-69](), [Dockerfile.legacy:1-69](), [README.md:47-88]()

## Environment Configuration

EasyR1 behavior is controlled through environment variables configured at runtime. Key configuration areas include model hub selection, vLLM settings, and Ray cluster setup.

### Model Hub Selection

**ModelScope Hub Integration Logic**

```mermaid
graph TB
    Import["import verl<br/>(verl/__init__.py)"]
    
    CheckEnv{"os.getenv('USE_MODELSCOPE_HUB')<br/>in {'1', 'true', 'y'}?"}
    
    TryImport["try:<br/>from modelscope.utils.hf_util<br/>import patch_hub"]
    
    PatchHub["patch_hub()<br/>Redirect HF → ModelScope"]
    
    ImportError["except ImportError:<br/>raise 'install modelscope'"]
    
    HFDefault["Use HuggingFace Hub<br/>(default)"]
    
    Import --> CheckEnv
    CheckEnv -->|Yes| TryImport
    CheckEnv -->|No| HFDefault
    TryImport --> PatchHub
    TryImport --> ImportError
```

**Environment Variables:**

| Variable | Values | Purpose | Default |
|----------|--------|---------|---------|
| `USE_MODELSCOPE_HUB` | `1`, `true`, `y` | Enable ModelScope hub (China mirror) | Unset (use HF) |
| `HF_ENDPOINT` | URL | HuggingFace mirror endpoint | `https://huggingface.co` |
| `USE_HF_MIRROR` | `1` | Shortcut for `HF_ENDPOINT=https://hf-mirror.com` | Unset |

**Implementation:** [verl/__init__.py:15-33]() checks `USE_MODELSCOPE_HUB` at import time and applies `patch_hub()` to redirect model/dataset downloads.

**Sources:** [verl/__init__.py:15-33](), [README.md:63,109]()

### vLLM Runtime Configuration

**Key Environment Variables (examples/runtime_env.yaml):**

```mermaid
graph LR
    EnvVars["Environment Variables<br/>(examples/runtime_env.yaml)"]
    
    VLLM["VLLM_WORKER_MULTIPROC_METHOD=spawn<br/>VLLM_LOGGING_LEVEL=WARN<br/>VLLM_ALLREDUCE_USE_SYMM_MEM=0"]
    
    NCCL["NCCL_DEBUG=WARN<br/>TORCH_NCCL_AVOID_RECORD_STREAMS=1"]
    
    CUDA["CUDA_DEVICE_MAX_CONNECTIONS=1<br/>PYTORCH_CUDA_ALLOC_CONF=expandable_segments:False"]
    
    EnvVars --> VLLM
    EnvVars --> NCCL
    EnvVars --> CUDA
```

| Variable | Value | Purpose |
|----------|-------|---------|
| `VLLM_WORKER_MULTIPROC_METHOD` | `spawn` | Required for Ray integration |
| `VLLM_LOGGING_LEVEL` | `WARN` | Reduce vLLM log verbosity |
| `TORCH_NCCL_AVOID_RECORD_STREAMS` | `1` | Prevent NCCL memory leaks |
| `PYTORCH_CUDA_ALLOC_CONF` | `expandable_segments:False` | Reduce memory fragmentation |
| `CUDA_DEVICE_MAX_CONNECTIONS` | `1` | Optimize CUDA kernel launches |

**Sources:** [examples/runtime_env.yaml:1-11](), [Dockerfile:7]()

### Ray Cluster Setup

For multi-node distributed training, Ray must be started on all nodes. See [Ray-Based Distribution](#3.1) for architectural details.

**Ray Cluster Initialization:**

```bash
# Head node
ray start --head --port=6379 --dashboard-host=0.0.0.0

# Worker nodes (on each worker)
ray start --address=<head_node_ip>:6379

# Verify cluster
ray status
```

**Working Directory Sync:** [examples/runtime_env.yaml:1-2]() configures Ray to sync the current directory (`working_dir: ./`) to all worker nodes, excluding `.git/` directories.

For detailed multi-node setup, see [README.md:128-154]().

**Sources:** [README.md:128-154](), [examples/runtime_env.yaml:1-11]()

## Verification and Troubleshooting

### Installation Verification

After installation, verify core dependencies are correctly configured:

**Critical Component Checks:**

```bash
# Python version (≥3.9)
python --version

# PyTorch + CUDA
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"

# vLLM (≥0.8.3)
python -c "import vllm; print(vllm.__version__)"

# transformers (≥4.54.0)
python -c "import transformers; print(transformers.__version__)"

# flash-attn (≥2.4.3)
python -c "import flash_attn"

# GPU visibility
nvidia-smi

# Ray (for multi-node)
ray status
```

**Expected Results:**
- `torch.cuda.is_available()` returns `True`
- All version constraints are satisfied
- `nvidia-smi` shows expected GPUs

### Common Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| **CUDA mismatch** | `RuntimeError: CUDA version mismatch` | Use pre-built Docker image or ensure PyTorch CUDA version matches system CUDA |
| **vLLM import error** | `ImportError: cannot import 'LLM'` | Set `VLLM_WORKER_MULTIPROC_METHOD=spawn` ([Dockerfile:7]()) |
| **Flash attention failure** | `ERROR: Failed building wheel` | Use pre-compiled wheels ([Dockerfile:60-64]()) or set `MAX_JOBS` appropriately |
| **ModelScope error** | `ImportError: install modelscope` | Run `pip install modelscope` when using `USE_MODELSCOPE_HUB=1` ([verl/__init__.py:27-32]()) |
| **OOM during inference** | `CUDA Error: out of memory` | Reduce `worker.rollout.gpu_memory_utilization` or enable `worker.actor.offload.offload_params` |
| **Ray driver conflict** | `0 active drivers` | Uninstall DeepSpeed: `pip uninstall deepspeed` |

See [README.md:211-223]() for additional FAQs.

**Sources:** [README.md:38-46,211-223](), [Dockerfile:7,60-64](), [verl/__init__.py:27-32]()

## Next Steps

After completing installation:

1. **Configure training parameters:** See [Configuration System](#4) for details on setting up `config.yaml`
2. **Prepare datasets:** See [Data Processing Pipeline](#5) for dataset formatting requirements
3. **Run first training job:** See [Quick Start Guide](#10.1) for a step-by-step tutorial
4. **Set up monitoring:** See [Logging System](#9.1) for experiment tracking configuration

For detailed instructions on specific installation methods:
- Docker/Apptainer: See [Docker and Apptainer Setup](#2.1)
- Manual pip installation: See [Manual Installation](#2.2)

**Sources:** [README.md:78-112]()

---

