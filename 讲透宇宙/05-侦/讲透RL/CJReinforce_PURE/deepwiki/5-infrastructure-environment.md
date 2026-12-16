<!-- source: DeepWiki mcp.deepwiki.com · repo CJReinforce/PURE · page 5 Infrastructure & Environment · fetched 2026-12-07 -->

# Infrastructure & Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)
- [.github/workflows/e2e_sft.yml](.github/workflows/e2e_sft.yml)
- [.github/workflows/model.yml](.github/workflows/model.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document describes the execution infrastructure and runtime environment for the PURE repository. It covers the hardware configuration (self-hosted GPU runners), containerized execution environments, environment variables, storage layout, and external service integrations required to train and evaluate Process Reward Models.

For documentation on how these infrastructure components are tested, see [Testing Strategy & Architecture](#4.1). For training system configuration that runs on this infrastructure, see [Training Configurations](#2.6). For container setup procedures, see [Container Environments](#5.2).

## Infrastructure Overview

The PURE repository operates on a self-hosted, containerized infrastructure designed for large-scale GPU-accelerated training and evaluation workloads. All CI/CD workflows and training jobs execute on dedicated GPU runners within Docker containers that provide a consistent, reproducible environment with pre-configured ML frameworks.

```mermaid
graph TB
    subgraph "Physical Infrastructure"
        L20_0["l20-0 Runner<br/>8x L20 GPUs"]
        L20_1["l20-1 Runner<br/>8x L20 GPUs"]
    end
    
    subgraph "Container Runtime"
        VERL_IMG["verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3<br/>--gpus all<br/>--shm-size=10g"]
    end
    
    subgraph "Environment Configuration"
        PROXY_ENV["HTTP_PROXY<br/>HTTPS_PROXY<br/>NO_PROXY"]
        HF_ENV["HF_HUB_ENABLE_HF_TRANSFER=1"]
    end
    
    subgraph "Storage Layout"
        CKPT["~/ckpt/<br/>$HOME/ckpts/"]
        DATA["~/verl-data/"]
        OUTPUT["~/data/gen/"]
        WANDB["wandb/"]
    end
    
    subgraph "External Services"
        HF_HUB["Hugging Face Hub<br/>Models & Datasets"]
        WANDB_SVC["Weights & Biases<br/>Experiment Tracking"]
    end
    
    L20_0 --> VERL_IMG
    L20_1 --> VERL_IMG
    
    VERL_IMG --> PROXY_ENV
    VERL_IMG --> HF_ENV
    
    VERL_IMG --> CKPT
    VERL_IMG --> DATA
    VERL_IMG --> OUTPUT
    VERL_IMG --> WANDB
    
    PROXY_ENV --> HF_HUB
    HF_ENV --> HF_HUB
    VERL_IMG --> WANDB_SVC
```

**Infrastructure Architecture**: Physical GPU runners host Docker containers with full GPU access and 10GB shared memory. Containers access external services through proxy configuration and store training artifacts in persistent directories.

**Sources:** [.github/workflows/e2e_gsm8k.yml:29-36](), [.github/workflows/e2e_sft.yml:28-36](), [.github/workflows/model.yml:27-35]()

## Self-Hosted Runner Configuration

### Runner Pool Architecture

The infrastructure consists of two self-hosted runner pools, each equipped with 8 L20 GPUs:

| Runner Label | GPU Count | GPU Type | Primary Use Cases |
|--------------|-----------|----------|-------------------|
| `l20-0` | 8 | NVIDIA L20 | Reserved for future workloads |
| `l20-1` | 8 | NVIDIA L20 | Active CI/CD workflows, E2E tests |

Currently, all workflows execute on the `l20-1` runner pool as specified in workflow definitions:

```yaml
runs-on: [self-hosted, l20-1]
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:29](), [.github/workflows/e2e_sft.yml:28](), [.github/workflows/model.yml:27]()

### GPU Access Configuration

All containers are launched with full GPU access and elevated shared memory:

```yaml
container:
  options: --gpus all --shm-size=10g
```

The `--gpus all` flag exposes all 8 GPUs to the container, while `--shm-size=10g` provides 10GB of shared memory required for multi-process GPU training with Ray and distributed frameworks.

**Sources:** [.github/workflows/e2e_gsm8k.yml:37](), [.github/workflows/e2e_sft.yml:36](), [.github/workflows/model.yml:35]()

## Container Environment Specifications

### Base Container Image

All workflows use the `verlai/verl` container image with a comprehensive ML stack:

```
verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3
```

This image tag encodes the following component versions:

| Component | Version | Purpose |
|-----------|---------|---------|
| PyTorch | 2.4.0 | Deep learning framework |
| CUDA | 12.4 | GPU acceleration |
| vLLM | 0.6.3 | Fast inference engine |
| Ray | 2.10 | Distributed computing |
| Transformer Engine (TE) | 1.7 | NVIDIA transformer optimizations |

**Sources:** [.github/workflows/e2e_gsm8k.yml:36](), [.github/workflows/e2e_sft.yml:35](), [.github/workflows/model.yml:34]()

### Container Software Stack

```mermaid
graph TD
    BASE["verlai/verl Container Image"]
    
    BASE --> TORCH["PyTorch 2.4.0<br/>CUDA 12.4"]
    BASE --> VLLM["vLLM 0.6.3<br/>Inference Engine"]
    BASE --> RAY["Ray 2.10<br/>Distributed Framework"]
    BASE --> TE["Transformer Engine 1.7<br/>NVIDIA Optimizations"]
    
    subgraph "Additional Runtime Dependencies"
        HF_TRANS["hf_transfer<br/>Fast HF Downloads"]
        FLASH_ATTN["flash_attn 2.5.8+<br/>Memory-Efficient Attention"]
        TRANSFORMERS["transformers<br/>Latest or Pinned Versions"]
        LIGER["Liger Kernel<br/>GPU Optimizations"]
    end
    
    BASE --> HF_TRANS
    BASE --> FLASH_ATTN
    BASE --> TRANSFORMERS
    BASE --> LIGER
    
    subgraph "Test Installation"
        PURE_REPO["pip install -e .[test,gpu]<br/>PURE Repository"]
    end
    
    BASE --> PURE_REPO
```

**Container Dependency Stack**: The base image provides core ML frameworks, with additional dependencies installed at runtime based on test requirements.

**Sources:** [.github/workflows/e2e_gsm8k.yml:42-45](), [.github/workflows/model.yml:40-49]()

### Runtime Dependency Installation

Workflows install additional dependencies after container initialization:

```bash
# Fast Hugging Face Hub transfers
pip3 install hf_transfer

# Install PURE repository with test dependencies
pip3 install -e .[test,gpu]

# Upgrade to latest transformers (optional)
pip3 install --upgrade transformers

# Upgrade flash_attn (optional)
pip3 install --upgrade flash_attn --no-build-isolation
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:43-45](), [.github/workflows/model.yml:40-49]()

## Environment Variables

### Network Proxy Configuration

All workflows configure HTTP/HTTPS proxy access through GitHub secrets:

```yaml
env:
  HTTP_PROXY: ${{ secrets.PROXY_HTTP }}
  HTTPS_PROXY: ${{ secrets.PROXY_HTTPS }}
  NO_PROXY: "localhost,127.0.0.1"
```

The `NO_PROXY` variable ensures local connections bypass the proxy, which is essential for Ray's distributed communication between worker processes on localhost.

**Sources:** [.github/workflows/e2e_gsm8k.yml:30-33](), [.github/workflows/e2e_sft.yml:29-33](), [.github/workflows/model.yml:28-32]()

### Hugging Face Hub Optimization

The `HF_HUB_ENABLE_HF_TRANSFER` environment variable enables accelerated downloads from Hugging Face Hub using the `hf_transfer` library:

```yaml
env:
  HF_HUB_ENABLE_HF_TRANSFER: 1
```

This significantly improves download speeds for large model weights and datasets. The corresponding `hf_transfer` package must be installed in the container.

**Sources:** [.github/workflows/e2e_gsm8k.yml:34](), [.github/workflows/e2e_sft.yml:33](), [.github/workflows/model.yml:32]()

### Environment Variable Summary Table

| Variable | Value/Source | Purpose |
|----------|--------------|---------|
| `HTTP_PROXY` | `${{ secrets.PROXY_HTTP }}` | HTTP proxy for external network access |
| `HTTPS_PROXY` | `${{ secrets.PROXY_HTTPS }}` | HTTPS proxy for external network access |
| `NO_PROXY` | `"localhost,127.0.0.1"` | Bypass proxy for local connections |
| `HF_HUB_ENABLE_HF_TRANSFER` | `1` | Enable fast HF Hub downloads |

## Storage and Filesystem Layout

### Checkpoint Storage

Training checkpoints are stored in one of two locations depending on the workflow:

- `~/ckpt/` - Primary checkpoint directory for E2E GSM8K tests
- `$HOME/ckpts/` - Alternative checkpoint directory for SFT tests

Workflows explicitly clean up checkpoints after test completion:

```bash
rm -rf ~/ckpt/*
rm -rf $HOME/ckpts/
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:51-86](), [.github/workflows/e2e_sft.yml:56-65]()

### Ignored Directories and Artifacts

The `.gitignore` configuration excludes various runtime artifacts and outputs from version control:

```mermaid
graph LR
    subgraph "Excluded Artifacts"
        MODELS["Model Files<br/>*.pt<br/>*.ckpt<br/>*.tar.gz"]
        DIRS["Directories<br/>checkpoints/<br/>outputs/<br/>wandb/<br/>playground/"]
        DATA["Data Files<br/>dataset/*<br/>tensorflow/my_graph/*"]
        BUILD["Build Artifacts<br/>_build/<br/>__pycache__/<br/>*.pyc"]
    end
    
    subgraph "Persistent Storage"
        CKPT_PERSIST["~/ckpt/<br/>$HOME/ckpts/"]
        DATA_PERSIST["~/verl-data/<br/>~/data/gen/"]
    end
    
    MODELS -.excluded.-> GIT[".gitignore"]
    DIRS -.excluded.-> GIT
    DATA -.excluded.-> GIT
    BUILD -.excluded.-> GIT
    
    CKPT_PERSIST -.runtime.-> MODELS
    DATA_PERSIST -.runtime.-> DATA
```

**Filesystem Exclusion Patterns**: The `.gitignore` prevents large model files, temporary outputs, and build artifacts from being committed while allowing persistent storage directories to maintain training state.

**Sources:** [.gitignore:1-117]()

### Storage Directory Categories

| Directory Pattern | Purpose | Lifecycle |
|-------------------|---------|-----------|
| `**/*.pt`, `**/*.ckpt` | Model checkpoint files | Cleaned between tests |
| `**/checkpoints`, `**/outputs` | Training outputs | Excluded from git |
| `**/wandb` | Weights & Biases logs | Excluded from git |
| `**/playground` | Experimental workspaces | Excluded from git |
| `dataset/*` | Preprocessed datasets | Excluded from git |
| `**/_build/`, `__pycache__/` | Build artifacts | Excluded from git |

**Sources:** [.gitignore:1-117]()

## Ray Distributed Framework Integration

### Ray Process Management

All workflows explicitly stop Ray processes before initiating new training runs to prevent resource conflicts:

```bash
ray stop --force
```

This command appears before every training step in E2E workflows to ensure clean initialization of distributed workers.

**Sources:** [.github/workflows/e2e_gsm8k.yml:48-86](), [.github/workflows/e2e_sft.yml:47-60]()

### Ray Execution Pattern

```mermaid
sequenceDiagram
    participant GH as "GitHub Workflow"
    participant RAY as "Ray Framework"
    participant GPU as "GPU Workers (8x)"
    participant TRAIN as "Training Process"
    
    GH->>RAY: ray stop --force
    RAY-->>GH: Cleanup complete
    
    GH->>TRAIN: bash tests/e2e/run_*.sh
    TRAIN->>RAY: Initialize Ray cluster
    RAY->>GPU: Spawn worker processes
    GPU->>TRAIN: Report worker ready
    TRAIN->>GPU: Execute training
    GPU-->>TRAIN: Training metrics
    TRAIN-->>GH: Training complete
    
    GH->>RAY: ray stop --force
    RAY->>GPU: Terminate workers
    RAY-->>GH: Cleanup complete
```

**Ray Lifecycle Management**: Each test explicitly stops Ray before and after execution to maintain clean process isolation between sequential test runs.

**Sources:** [.github/workflows/e2e_gsm8k.yml:48-86](), [.github/workflows/e2e_sft.yml:47-65]()

## External Service Integration

### Hugging Face Hub Access

The infrastructure connects to Hugging Face Hub for:
- Model weight downloads (e.g., Qwen, Deepseek models)
- Dataset downloads (e.g., GSM8K, MATH500)
- Checkpoint uploads (if configured)

Access is optimized through:
1. `HF_HUB_ENABLE_HF_TRANSFER=1` environment variable
2. `hf_transfer` package installation
3. Proxy configuration for network access

**Sources:** [.github/workflows/e2e_gsm8k.yml:30-34](), [.github/workflows/e2e_gsm8k.yml:43-44]()

### Weights & Biases Integration

The infrastructure supports Weights & Biases experiment tracking through:
- `wandb/` directories for local logs (excluded from git)
- Network access through configured proxies
- Project configuration in training scripts (e.g., `PRM_Math_Shepherd`)

**Sources:** [.gitignore:9]()

### External Service Access Flow

```mermaid
graph LR
    subgraph "Container Environment"
        WORKFLOW["Training Workflow"]
        HF_CLIENT["HF Hub Client<br/>hf_transfer enabled"]
        WANDB_CLIENT["WandB Client"]
    end
    
    subgraph "Network Layer"
        PROXY["Corporate Proxy<br/>HTTP_PROXY<br/>HTTPS_PROXY"]
    end
    
    subgraph "External Services"
        HF_HUB["Hugging Face Hub<br/>huggingface.co"]
        WANDB_SVC["Weights & Biases<br/>wandb.ai"]
    end
    
    WORKFLOW --> HF_CLIENT
    WORKFLOW --> WANDB_CLIENT
    
    HF_CLIENT --> PROXY
    WANDB_CLIENT --> PROXY
    
    PROXY --> HF_HUB
    PROXY --> WANDB_SVC
```

**External Service Architecture**: All external service access is routed through corporate proxies with optimized transfer protocols for Hugging Face Hub downloads.

**Sources:** [.github/workflows/e2e_gsm8k.yml:30-34](), [.github/workflows/e2e_sft.yml:29-33]()

## Multi-Version Compatibility Testing

### Transformers Version Matrix

The model compatibility workflow tests against multiple versions of the `transformers` library to ensure compatibility across version ranges:

```bash
# Latest version
pip3 install --upgrade transformers

# Specific version testing
pip3 install transformers==4.48.0
pip3 install transformers==4.47.0
pip3 install transformers==4.46.0
pip3 install transformers==4.45.0
```

This ensures the Ulysses sequence parallelism implementation and other model components work across the supported version range.

**Sources:** [.github/workflows/model.yml:40-73]()

### Flash Attention Version Matrix

Flash Attention compatibility is tested across versions:

```bash
# Base version (from container)
flash_attn 2.5.8

# Latest version
pip3 install --upgrade flash_attn --no-build-isolation
```

The `--no-build-isolation` flag is required for Flash Attention compilation to access system CUDA libraries.

**Sources:** [.github/workflows/model.yml:44-50]()

## Infrastructure Requirements Summary

### Minimum Hardware Requirements

- **GPU**: 8x NVIDIA L20 GPUs (or equivalent with similar memory and compute)
- **Shared Memory**: 10GB minimum for multi-GPU training
- **Storage**: Sufficient space for checkpoints (~10GB+ per experiment)

### Required Software Stack

- **Container Runtime**: Docker with GPU support (nvidia-docker2)
- **CUDA**: 12.4 (provided by container)
- **Python**: 3.x (provided by container)
- **Base Image**: `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3`

### Network Requirements

- **Proxy Access**: HTTP/HTTPS proxy configuration for external services
- **Hugging Face Hub**: Internet access for model/dataset downloads
- **Weights & Biases**: (Optional) Internet access for experiment tracking
- **Local Communication**: Unrestricted localhost access for Ray workers

### Environment Configuration Checklist

| Configuration | Required | Purpose |
|---------------|----------|---------|
| GPU access (`--gpus all`) | Yes | Training and inference |
| Shared memory (`--shm-size=10g`) | Yes | Multi-process communication |
| `HTTP_PROXY` | If behind proxy | External network access |
| `HTTPS_PROXY` | If behind proxy | External network access |
| `NO_PROXY` | If using proxy | Local Ray communication |
| `HF_HUB_ENABLE_HF_TRANSFER` | Recommended | Fast downloads |
| `hf_transfer` package | If transfer enabled | Download acceleration |

**Sources:** [.github/workflows/e2e_gsm8k.yml:28-45](), [.github/workflows/e2e_sft.yml:28-44](), [.github/workflows/model.yml:27-42]()

---

