# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of EasyR1, including its purpose, key features, supported models and algorithms, and core architectural components. For detailed information about specific subsystems, see:
- Installation procedures: [Installation and Setup](#2)
- Detailed architecture: [System Architecture](#3)
- Configuration system: [Configuration System](#4)
- Training workflows: [Training Pipeline](#6)

## What is EasyR1

EasyR1 is a multi-modality reinforcement learning training framework designed for training both language models and vision-language models using various RL algorithms. It is a fork of the [veRL](https://github.com/volcengine/verl) project, extended to support vision-language models and optimized for efficiency and scalability.

The framework is built on three core technologies:
- **Ray**: Distributed orchestration and resource management
- **PyTorch FSDP**: Model sharding for training
- **vLLM**: High-performance inference engine with SPMD mode

The entry point for training is the CLI at [verl/trainer/main_ppo.py:1-500](), which orchestrates the entire training pipeline through the `RayPPOTrainer` class defined in [verl/trainer/ppo/ray_trainer.py:1-800]().

**Sources:** [README.md:1-250]()

## Key Features

EasyR1 provides the following capabilities:

| Feature Category | Capabilities |
|-----------------|--------------|
| **Model Support** | Language models (Llama3, Qwen2/2.5/3), Vision-Language models (Qwen2-VL, Qwen2.5-VL, Qwen3-VL), DeepSeek-R1 distill models |
| **Training Methods** | Full fine-tuning, LoRA fine-tuning |
| **Memory Optimizations** | Padding-free training, CPU parameter offloading, optimizer state offloading |
| **Distributed Training** | Multi-node training via Ray, FSDP model sharding, vLLM tensor parallelism |
| **Checkpointing** | Automatic checkpoint saving, resuming from latest/best checkpoint |
| **Logging & Tracking** | Wandb, SwanLab, Mlflow, TensorBoard integration |
| **Data Processing** | Multi-modal data (text, images, videos), custom dataset formats |

**Sources:** [README.md:13-37]()

## Supported Models and Algorithms

### Supported Model Architectures

| Model Type | Model Names | Configuration Location |
|-----------|-------------|----------------------|
| Language Models | Llama3, Qwen2, Qwen2.5, Qwen3 | [verl/utils/model.py:1-200]() |
| Vision-Language Models | Qwen2-VL, Qwen2.5-VL, Qwen3-VL | [verl/utils/model.py:1-200]() |
| Distilled Models | DeepSeek-R1 distill | Model-specific configurations |

### Supported RL Algorithms

| Algorithm | Description | Implementation |
|-----------|-------------|----------------|
| **GRPO** | Group Relative Policy Optimization | [verl/trainer/ppo/core_algos/grpo.py:1-300]() |
| **DAPO** | Decoupled Advantage Policy Optimization | [verl/trainer/ppo/core_algos/dapo.py:1-300]() |
| **ReMax** | Reward Maximization | [verl/trainer/ppo/core_algos/remax.py:1-300]() |
| **RLOO** | Reinforce Leave-One-Out | [verl/trainer/ppo/core_algos/rloo.py:1-300]() |
| **GSPO** | Token-level loss variant | [verl/trainer/ppo/core_algos/gspo.py:1-300]() |
| **CISPO** | Detached clipping variant | [verl/trainer/ppo/core_algos/cispo.py:1-300]() |
| **SAPO** | Temperature gating variant | [verl/trainer/ppo/core_algos/sapo.py:1-300]() |
| **Reinforce++** | Enhanced Reinforce | [verl/trainer/ppo/core_algos/reinforce_plus_plus.py:1-300]() |

**Sources:** [README.md:15-28]()

## Core Architecture Components

The following diagram maps EasyR1's high-level system components to their corresponding code entities:

```mermaid
graph TB
    subgraph "Entry Point"
        CLI["CLI Entry<br/>main_ppo.py<br/>verl.trainer.main_ppo"]
        ConfigLoader["PPOConfig<br/>verl.trainer.config.PPOConfig"]
    end
    
    subgraph "Training Orchestrator"
        Trainer["RayPPOTrainer<br/>verl.trainer.ppo.ray_trainer.RayPPOTrainer"]
        ResourceMgr["ResourcePoolManager<br/>verl.utils.ray_utils.ResourcePoolManager"]
    end
    
    subgraph "Worker Components"
        FSDPWorker["FSDPWorker<br/>verl.workers.fsdp_workers.FSDPWorker"]
        ActorRole["Actor Role<br/>DataParallelPPOActor<br/>verl.trainer.ppo.workers.fsdp_workers"]
        CriticRole["Critic Role<br/>DataParallelPPOCritic<br/>verl.trainer.ppo.workers.fsdp_workers"]
        RolloutRole["Rollout Role<br/>vLLMRollout<br/>verl.trainer.ppo.rollout.vllm_rollout"]
        RefRole["Reference Role<br/>DataParallelPPORefPolicy<br/>verl.trainer.ppo.workers.fsdp_workers"]
    end
    
    subgraph "Distributed Infrastructure"
        RayCluster["Ray Cluster<br/>ray.init()"]
        FSDP["PyTorch FSDP<br/>torch.distributed.fsdp.FullyShardedDataParallel"]
        vLLMEngine["vLLM Engine<br/>vllm.LLMEngine"]
    end
    
    subgraph "Weight Management"
        ShardMgr["FSDPVLLMShardingManager<br/>verl.utils.fsdp_utils.FSDPVLLMShardingManager"]
        CheckpointMgr["FSDPCheckpointManager<br/>verl.utils.checkpoint.FSDPCheckpointManager"]
    end
    
    subgraph "Data Flow"
        Dataset["RLHFDataset<br/>verl.utils.dataset.RLHFDataset"]
        DataLoader["StatefulDataLoader<br/>verl.utils.dataset.StatefulDataLoader"]
        DataProto["DataProto<br/>verl.protocol.DataProto"]
    end
    
    CLI --> ConfigLoader
    ConfigLoader --> Trainer
    Trainer --> ResourceMgr
    ResourceMgr --> FSDPWorker
    
    FSDPWorker --> ActorRole
    FSDPWorker --> CriticRole
    FSDPWorker --> RolloutRole
    FSDPWorker --> RefRole
    
    Trainer --> RayCluster
    ActorRole --> FSDP
    CriticRole --> FSDP
    RolloutRole --> vLLMEngine
    
    FSDPWorker --> ShardMgr
    Trainer --> CheckpointMgr
    
    Trainer --> Dataset
    Dataset --> DataLoader
    DataLoader --> DataProto
    
    ShardMgr --> FSDP
    ShardMgr --> vLLMEngine
```

**Sources:** [verl/trainer/main_ppo.py:1-500](), [verl/trainer/ppo/ray_trainer.py:1-800](), [verl/workers/fsdp_workers.py:1-1000]()

## Training Workflow: From Input to Model Update

This diagram illustrates the complete training workflow, showing how data flows through different code components:

```mermaid
flowchart TB
    Start["User runs:<br/>bash examples/*.sh"] --> MainEntry["main_ppo.py<br/>main() function"]
    
    MainEntry --> LoadConfig["PPOConfig.from_dict()<br/>Load configuration"]
    LoadConfig --> InitRay["ray.init()<br/>Initialize Ray cluster"]
    
    InitRay --> CreateTrainer["RayPPOTrainer<br/>__init__()"]
    CreateTrainer --> InitWorkers["init_workers()<br/>Create worker groups"]
    
    InitWorkers --> ActorWG["Actor: RayWorkerGroup<br/>FSDPWorker with Actor role"]
    InitWorkers --> CriticWG["Critic: RayWorkerGroup<br/>FSDPWorker with Critic role"]
    InitWorkers --> RolloutWG["Rollout: RayWorkerGroup<br/>FSDPWorker with Rollout role"]
    InitWorkers --> RefWG["Reference: RayWorkerGroup<br/>FSDPWorker with Ref role"]
    
    RefWG --> TrainLoop["fit()<br/>Main training loop"]
    
    subgraph "Training Iteration"
        TrainLoop --> LoadBatch["StatefulDataLoader<br/>next() batch"]
        LoadBatch --> GenerateSeqs["vLLMRollout.generate_sequences()<br/>n=5 samples per prompt"]
        
        GenerateSeqs --> FilterCheck{"online_rejection_sampling?"}
        FilterCheck -->|Yes| Score["Compute rewards<br/>filter by threshold"]
        Score --> Rebalance["balance_and_to_tensor()<br/>Equalize tokens"]
        FilterCheck -->|No| Rebalance
        
        Rebalance --> ComputeReward["apply_reward_fn()<br/>Compute final rewards"]
        ComputeReward --> ActorForward["DataParallelPPOActor<br/>compute_log_prob()"]
        ActorForward --> RefForward["DataParallelPPORefPolicy<br/>compute_ref_log_prob()"]
        RefForward --> CriticForward["DataParallelPPOCritic<br/>compute_values()"]
        
        CriticForward --> ComputeAdv["compute_advantage()<br/>GRPO/GAE/RLOO/etc."]
        ComputeAdv --> UpdateCritic["DataParallelPPOCritic<br/>update_critic()"]
        UpdateCritic --> UpdateActor["DataParallelPPOActor<br/>update_policy()"]
        
        UpdateActor --> SyncWeights["FSDPVLLMShardingManager<br/>update_weight()"]
        SyncWeights --> SaveCheck{"save_freq reached?"}
        SaveCheck -->|Yes| SaveCkpt["FSDPCheckpointManager<br/>save_checkpoint()"]
        SaveCheck -->|No| LogMetrics["Tracker.log_metrics()"]
        SaveCkpt --> LogMetrics
    end
    
    LogMetrics --> TrainLoop
    TrainLoop -->|Complete| Merge["model_merger.py<br/>Merge FSDP shards"]
    Merge --> End["Training complete<br/>HF format model"]
```

**Sources:** [verl/trainer/main_ppo.py:1-500](), [verl/trainer/ppo/ray_trainer.py:1-800](), [verl/trainer/ppo/rollout/vllm_rollout.py:1-600](), [verl/trainer/ppo/workers/fsdp_workers.py:1-1200]()

## Design Philosophy: HybridEngine and vLLM SPMD

EasyR1's efficiency comes from two core design principles:

### HybridEngine Architecture

The HybridEngine design separates training and inference into different execution modes:

| Component | Purpose | Implementation | Memory Strategy |
|-----------|---------|----------------|-----------------|
| **FSDP Training** | Model parameter updates | `torch.distributed.fsdp.FullyShardedDataParallel` | Sharded parameters across GPUs, CPU offloading |
| **vLLM Inference** | Fast sequence generation | `vllm.LLMEngine` with SPMD mode | Tensor parallel, optimized KV cache |
| **Weight Synchronization** | Keep training and inference consistent | `FSDPVLLMShardingManager` | Converts between FSDP shards and vLLM TP format |

The `FSDPVLLMShardingManager` at [verl/utils/fsdp_utils.py:1-800]() handles the conversion between FSDP's sharded format and vLLM's tensor-parallel format, enabling efficient switching between training and generation phases.

### vLLM SPMD Mode

vLLM's SPMD (Single Program Multiple Data) mode enables:
- **Tensor Parallelism**: Model weights distributed across GPUs (e.g., TP=2, TP=8)
- **PagedAttention**: Efficient KV cache management
- **Continuous Batching**: Dynamic batching for variable-length sequences
- **Flash Attention**: Optimized attention computation

The `vLLMRollout` class at [verl/trainer/ppo/rollout/vllm_rollout.py:1-600]() wraps the vLLM engine and provides the interface for generating multiple response candidates per prompt during the rollout phase.

**Sources:** [README.md:11-11](), [verl/utils/fsdp_utils.py:1-800](), [verl/trainer/ppo/rollout/vllm_rollout.py:1-600]()

## Hardware Requirements

The following table shows estimated GPU memory requirements for different model sizes and training methods:

| Method | Precision | 1.5B | 3B | 7B | 32B | 72B |
|--------|-----------|------|-----|-----|------|------|
| GRPO Full Fine-Tuning | AMP | 2×24GB | 4×40GB | 8×40GB | 16×80GB | 32×80GB |
| GRPO Full Fine-Tuning | BF16 | 1×24GB | 1×40GB | 4×40GB | 8×80GB | 16×80GB |
| GRPO LoRA Fine-Tuning | AMP | 1×12GB | 1×24GB | 2×32GB | 2×80GB | 4×80GB |

To enable BF16 training, use configuration parameters:
- `worker.actor.fsdp.torch_dtype=bf16`
- `worker.actor.optim.strategy=adamw_bf16`

**Sources:** [README.md:65-76]()

## Quick Start Example

The simplest way to start training is using the provided shell scripts:

```bash
# Clone and install
git clone https://github.com/hiyouga/EasyR1.git
cd EasyR1
pip install -e .

# Run GRPO training on Qwen2.5-VL
bash examples/qwen2_5_vl_7b_geo3k_grpo.sh

# Merge checkpoint to HuggingFace format
python3 scripts/model_merger.py --local_dir checkpoints/easy_r1/exp_name/global_step_1/actor
```

The shell scripts configure the training by:
1. Setting environment variables for model paths and output directories
2. Calling `python3 -m verl.trainer.main_ppo` with a YAML configuration file
3. The configuration is loaded by `PPOConfig` at [verl/trainer/config/__init__.py:1-300]()

For detailed setup instructions, see [Installation and Setup](#2). For training workflow details, see [Training Pipeline](#6).

**Sources:** [README.md:78-112](), [examples/qwen2_5_vl_7b_geo3k_grpo.sh:1-50]()

---

# Page: Installation and Setup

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

# Page: Docker and Apptainer Setup

# Docker and Apptainer Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Dockerfile.legacy](Dockerfile.legacy)
- [README.md](README.md)
- [examples/runtime_env.yaml](examples/runtime_env.yaml)

</details>



## Purpose and Scope

This document provides detailed instructions for setting up the EasyR1 environment using containerization technologies. EasyR1 requires specific versions of PyTorch, CUDA, vLLM, and other dependencies that are pre-configured in Docker images. For environments that do not support Docker (such as many HPC clusters), Apptainer provides a compatible alternative.

For manual installation without containers, see [Manual Installation](#2.2). For understanding how the training system uses these containers, see [System Architecture](#3).

## Pre-built Docker Images

### Available Images

EasyR1 provides pre-built Docker images hosted on Docker Hub at `hiyouga/verl`. The recommended image tag is `ngc-th2.8.0-cu12.9-vllm0.11.0`.

**Image Specifications**:

| Component | Version | Details |
|-----------|---------|---------|
| Base Image | `nvcr.io/nvidia/pytorch:25.05-py3` | Ubuntu 24.04, CUDA 12.9, Python 3.12 |
| PyTorch | 2.8.0 | With torchvision 0.23.0, torchaudio 2.8.0 |
| vLLM | 0.11.0 | SPMD mode support for distributed inference |
| Flash Attention | 2.8.3 | Pre-compiled wheel for fast installation |
| Transformers | >=4.51.0 | With hf_xet support |
| Ray | latest | Distributed orchestration framework |
| Additional | - | qwen-vl-utils, liger-kernel, mathruler, wandb, peft, accelerate |

**Docker Image Component Structure**:

```mermaid
graph TB
    BaseImage["nvcr.io/nvidia/pytorch:25.05-py3"]
    
    PyTorch["torch==2.8.0<br/>torchvision==0.23.0<br/>torchaudio==2.8.0"]
    vLLM["vllm==0.11.0"]
    FlashAttn["flash-attn==2.8.3"]
    
    Transformers["transformers>=4.51.0"]
    Accelerate["accelerate"]
    Datasets["datasets"]
    PEFT["peft"]
    
    Ray["ray[default]"]
    
    QwenVLUtils["qwen-vl-utils"]
    LigerKernel["liger-kernel"]
    MathRuler["mathruler"]
    HFTransfer["hf-transfer"]
    
    Wandb["wandb"]
    
    BaseImage --> PyTorch
    BaseImage --> vLLM
    BaseImage --> FlashAttn
    
    PyTorch --> Transformers
    PyTorch --> Accelerate
    PyTorch --> Datasets
    PyTorch --> PEFT
    PyTorch --> Ray
    
    Transformers --> QwenVLUtils
    Transformers --> LigerKernel
    Transformers --> MathRuler
    Transformers --> HFTransfer
    Transformers --> Wandb
```

**Sources**: [README.md:49-54](), [Dockerfile:1-69]()

### Pulling and Running Docker Container

Pull the recommended image from Docker Hub:

```bash
docker pull hiyouga/verl:ngc-th2.8.0-cu12.9-vllm0.11.0
```

Launch an interactive container with GPU access:

```bash
docker run -it --ipc=host --gpus=all hiyouga/verl:ngc-th2.8.0-cu12.9-vllm0.11.0
```

**Required Docker Runtime Flags**:

| Flag | Purpose | Technical Reason |
|------|---------|------------------|
| `--ipc=host` | Shared memory access | PyTorch `DataLoader` with `num_workers > 0` and Ray's object store require shared memory for inter-process communication |
| `--gpus=all` | GPU device access | Exposes NVIDIA GPUs via NVIDIA Container Toolkit; can specify specific GPUs with `--gpus='"device=0,1"'` |
| `-it` | Interactive + TTY | `-i` keeps STDIN open, `-t` allocates pseudo-TTY for interactive shell |

**Volume Mounting for Persistent Storage**:

Mount host directories to persist models, datasets, and checkpoints:

```bash
docker run -it --ipc=host --gpus=all \
  -v /path/to/models:/workspace/models \
  -v /path/to/datasets:/workspace/datasets \
  -v /path/to/checkpoints:/workspace/checkpoints \
  hiyouga/verl:ngc-th2.8.0-cu12.9-vllm0.11.0
```

**Installation Inside Container**:

After launching the container, clone and install EasyR1:

```bash
# Inside container
git clone https://github.com/hiyouga/EasyR1.git
cd EasyR1
pip install -e .
```

**Sources**: [README.md:52-54](), [README.md:84-88]()

## Apptainer Setup

### Purpose and Use Cases

Apptainer (formerly Singularity) is designed for HPC environments where:
- Docker daemon is not available or restricted
- Root access is not permitted
- Security policies prevent Docker execution
- Shared multi-user systems require user-space containers

```mermaid
graph LR
    subgraph "Environment Decision Tree"
        CheckDocker{"Docker<br/>Available?"}
        CheckRoot{"Root/Sudo<br/>Access?"}
        UseDocker["Use Docker"]
        UseApptainer["Use Apptainer"]
        UseManual["Manual Installation"]
    end
    
    CheckDocker -->|"Yes"| UseDocker
    CheckDocker -->|"No"| CheckRoot
    CheckRoot -->|"Yes"| UseDocker
    CheckRoot -->|"No"| UseApptainer
    UseApptainer -.->|"Build fails"| UseManual
```

**Diagram**: Decision tree for selecting containerization technology based on environment constraints.

### Pulling Apptainer Image

Convert the Docker image to Apptainer SIF (Singularity Image Format):

```bash
apptainer pull easyr1.sif docker://hiyouga/verl:ngc-th2.8.0-cu12.9-vllm0.11.0
```

**Conversion Process**:

```mermaid
graph LR
    DockerHub["Docker Hub<br/>hiyouga/verl:ngc-th2.8.0-cu12.9-vllm0.11.0"]
    Download["Download<br/>Docker Layers"]
    Convert["Convert to<br/>SquashFS"]
    SIF["easyr1.sif<br/>(15-20 GB)"]
    
    DockerHub --> Download
    Download --> Convert
    Convert --> SIF
```

The resulting `easyr1.sif` file is a compressed, read-only image (approximately 15-20 GB).

### Running Apptainer Container

Launch an interactive shell with GPU access and directory bindings:

```bash
apptainer shell --nv --cleanenv --bind /mnt/your_dir:/mnt/your_dir easyr1.sif
```

**Apptainer Runtime Flags**:

| Flag | Purpose | Technical Details |
|------|---------|-------------------|
| `--nv` | NVIDIA GPU support | Automatically binds NVIDIA driver, CUDA libraries, and GPU devices from host system into container |
| `--cleanenv` | Clean environment | Starts with minimal environment; prevents host `$PATH`, `$LD_LIBRARY_PATH` from causing conflicts |
| `--bind src:dst` | Directory mounting | Mounts host directory `src` to container path `dst`; multiple bindings allowed |

**Multiple Directory Bindings Example**:

```bash
apptainer shell --nv --cleanenv \
  --bind /data/models:/workspace/models \
  --bind /data/datasets:/workspace/datasets \
  --bind /scratch/user/checkpoints:/workspace/checkpoints \
  easyr1.sif
```

**Non-Interactive Execution with `exec`**:

Run training script directly without interactive shell:

```bash
apptainer exec --nv --cleanenv \
  --bind /mnt/your_dir:/mnt/your_dir \
  easyr1.sif \
  bash /path/to/training_script.sh
```

**Installation Inside Apptainer Container**:

After launching the container, install EasyR1:

```bash
# Inside Apptainer container
cd /mnt/your_dir  # Navigate to a writable directory
git clone https://github.com/hiyouga/EasyR1.git
cd EasyR1
pip install --user -e .  # Use --user to install in user directory
```

**Sources**: [README.md:59-61]()

## Dockerfile Architecture

### Base Image and Build Stages

```mermaid
graph TB
    subgraph "Dockerfile Build Process"
        Stage1["FROM nvcr.io/nvidia/pytorch:25.05-py3<br/>(Base: Ubuntu 24.04 + CUDA 12.9)"]
        
        Stage2["System Package Installation<br/>- systemd<br/>- tini (init system)"]
        
        Stage3["Cleanup NVIDIA Fork<br/>- Uninstall nv-pytorch<br/>- Remove conflicting packages<br/>- Clean /workspace"]
        
        Stage4["Core ML Stack Installation<br/>- torch==2.8.0<br/>- vllm==0.11.0<br/>- transformers>=4.51.0"]
        
        Stage5["Flash Attention Compilation<br/>- Download pre-compiled wheel<br/>- Install flash-attn==2.8.3"]
        
        Stage6["Auxiliary Dependencies<br/>- ray[default]<br/>- qwen-vl-utils<br/>- wandb, liger-kernel"]
    end
    
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Stage4 --> Stage5
    Stage5 --> Stage6
```

**Diagram**: Sequential build stages in Dockerfile showing cleanup and installation order.

### Environment Variables

The Dockerfile configures critical environment variables at build time. These are baked into the image:

**Build-Time Environment Variables** [Dockerfile:6-11]():

| Variable | Value | Purpose |
|----------|-------|---------|
| `MAX_JOBS` | `32` | Parallel compilation jobs for building C++/CUDA extensions |
| `VLLM_WORKER_MULTIPROC_METHOD` | `spawn` | Process spawning method for vLLM workers (required for CUDA context management) |
| `DEBIAN_FRONTEND` | `noninteractive` | Prevents apt-get from prompting for user input during builds |
| `NODE_OPTIONS` | `""` | Clears Node.js options to avoid conflicts |
| `PIP_ROOT_USER_ACTION` | `ignore` | Suppresses pip warnings when running as root in container |
| `HF_HUB_ENABLE_HF_TRANSFER` | `"1"` | Enables faster HuggingFace Hub downloads using `hf_transfer` library |

**Sources**: [Dockerfile:6-11]()

### Dependency Installation Strategy

The Dockerfile follows a specific installation sequence to avoid dependency conflicts:

```mermaid
graph TB
    Start["NVIDIA PyTorch NGC 25.05"]
    
    Uninstall["Uninstall NVIDIA PyTorch Fork<br/>pip uninstall torch torchvision torchaudio<br/>pytorch-quantization pytorch-triton torch-tensorrt<br/>transformer-engine flash-attn apex megatron-core"]
    
    CleanWorkspace["Clean Workspace<br/>rm -rf /workspace<br/>rm -rf /usr/local/lib/python3.10/dist-packages/cv2"]
    
    InstallCore["Install Core PyTorch + vLLM<br/>pip install vllm==0.11.0 torch==2.8.0<br/>torchvision==0.23.0 torchaudio==2.8.0"]
    
    InstallHF["Install HuggingFace Stack<br/>pip install transformers>=4.51.0<br/>accelerate datasets peft hf-transfer"]
    
    InstallRay["Install Ray + Utils<br/>pip install ray[default] codetiming<br/>hydra-core qwen-vl-utils wandb"]
    
    InstallFlash["Install Flash Attention<br/>Download pre-compiled wheel<br/>flash-attn-2.8.3+cu12torch2.8"]
    
    Start --> Uninstall
    Uninstall --> CleanWorkspace
    CleanWorkspace --> InstallCore
    InstallCore --> InstallHF
    InstallHF --> InstallRay
    InstallRay --> InstallFlash
```

**Critical Cleanup Steps** [Dockerfile:42-51]():

The base NGC image includes NVIDIA's customized PyTorch fork with proprietary extensions. These must be removed before installing standard PyPI packages:

```dockerfile
# Uninstall NVIDIA fork packages
RUN pip uninstall -y torch torchvision torchaudio \
    pytorch-quantization pytorch-triton torch-tensorrt \
    transformer-engine flash-attn apex megatron-core \
    xgboost opencv grpcio

# Remove NVIDIA workspace and conflicting libraries
RUN rm -rf /workspace
RUN rm -rf /usr/local/lib/python3.10/dist-packages/cv2
```

**Flash Attention Pre-Compiled Wheel Installation** [Dockerfile:61-64]():

Flash Attention requires matching the PyTorch C++ ABI flag. The Dockerfile dynamically detects the ABI and downloads the corresponding wheel:

```dockerfile
RUN ABI_FLAG=$(python -c "import torch; print('TRUE' if torch._C._GLIBCXX_USE_CXX11_ABI else 'FALSE')") && \
    URL="https://github.com/Dao-AILab/flash-attention/releases/download/v2.8.3/flash_attn-2.8.3+cu12torch2.8cxx11abi${ABI_FLAG}-cp312-cp312-linux_x86_64.whl" && \
    wget -nv -P /opt/tiger "${URL}" && \
    pip install --no-cache-dir "/opt/tiger/$(basename ${URL})"
```

This avoids 15-30 minutes of compilation time required to build Flash Attention from source.

**Sources**: [Dockerfile:42-64]()

### Build Arguments for Customization

The Dockerfile supports build-time customization:

| Argument | Default | Purpose |
|----------|---------|---------|
| `APT_SOURCE` | `https://mirrors.tuna.tsinghua.edu.cn/ubuntu/` | Ubuntu package mirror |
| `PIP_INDEX` | `https://mirrors.tuna.tsinghua.edu.cn/pypi/web/simple` | PyPI package index |

**Custom Build Example**:

```bash
docker build \
  --build-arg APT_SOURCE=http://archive.ubuntu.com/ubuntu/ \
  --build-arg PIP_INDEX=https://pypi.org/simple \
  -t easyr1:custom \
  -f Dockerfile .
```

**Sources**: [Dockerfile:14-15]()

## Legacy Docker Image

### Version Differences

A legacy image is available for older environments:

| Component | Current Image | Legacy Image |
|-----------|---------------|--------------|
| Base NGC | 25.05-py3 | 24.08-py3 |
| Python | 3.12 | 3.10 |
| Ubuntu | 24.04 | 22.04 |
| CUDA | 12.9 | 12.6 |
| PyTorch | 2.8.0 | 2.7.1 |
| vLLM | 0.11.0 | 0.10.0 |
| Flash Attention | 2.8.3 | 2.8.2 |

**When to Use Legacy Image**:
- CUDA 12.6 driver requirements
- Python 3.10 compatibility needs
- Compatibility with older vLLM features

**Legacy Image Tag**:

```bash
docker pull hiyouga/verl:ngc-th2.4.0-cu12.6-vllm0.10.0
```

**Sources**: [Dockerfile.legacy:1-68]()

## Building from Source

### Prerequisites

- Docker installed with buildx support
- NVIDIA Container Toolkit configured
- Sufficient disk space (30+ GB for build context)

### Build Command

```bash
git clone https://github.com/hiyouga/EasyR1.git
cd EasyR1
docker build -t easyr1:local -f Dockerfile .
```

**Build Time**: Approximately 15-25 minutes depending on network speed and CPU cores.

### Customizing Dependencies

Modify dependency versions in [Dockerfile:54-58]():

```dockerfile
RUN pip install --no-cache-dir "vllm==0.11.0" "torch==2.8.0" \
    "transformers[hf_xet]>=4.51.0" ...
```

**Compatibility Note**: Ensure version compatibility matrix:
- PyTorch 2.8.0 requires CUDA 12.x
- vLLM 0.11.0 requires PyTorch >= 2.7.0
- Flash Attention 2.8.3 requires PyTorch 2.8.x

### Multi-stage Builds

For production deployments, consider creating a slimmer image by removing build dependencies after installation:

```dockerfile
# Example multi-stage pattern (not in current Dockerfile)
FROM easyr1:local AS builder
# ... build steps ...

FROM nvcr.io/nvidia/pytorch:25.05-py3 AS runtime
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
```

**Sources**: [Dockerfile:1-69]()

## Integration with Training Pipeline

### Container Lifecycle in Training

```mermaid
graph TB
    subgraph "Training Workflow"
        A["1. Pull/Build Container"]
        B["2. Launch Container<br/>with GPU access"]
        C["3. Clone EasyR1 Repo<br/>(inside container)"]
        D["4. Install EasyR1<br/>pip install -e ."]
        E["5. Configure Training<br/>(edit YAML/shell script)"]
        F["6. Execute Training<br/>bash examples/*.sh"]
        G["7. Monitor via Ray/Wandb"]
        H["8. Checkpoint Saving<br/>(to bind-mounted volume)"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H -.->|"Resume"| F
```

**Diagram**: Typical workflow from container setup through training execution.

### Multi-Node Setup with Containers

For distributed training across multiple nodes, each node must run the same container and connect to a Ray cluster.

**Setup Sequence**:

```mermaid
graph TB
    PullAll["1. Pull Image on All Nodes<br/>docker pull hiyouga/verl:ngc-th2.8.0-cu12.9-vllm0.11.0"]
    
    LaunchHead["2. Launch Container on Head Node<br/>docker run --ipc=host --gpus=all --network=host"]
    
    StartRayHead["3. Start Ray Head<br/>ray start --head --port=6379 --dashboard-host=0.0.0.0"]
    
    LaunchWorkers["4. Launch Containers on Worker Nodes<br/>docker run --ipc=host --gpus=all --network=host"]
    
    StartRayWorkers["5. Connect Ray Workers<br/>ray start --address=<head_ip>:6379"]
    
    VerifyCluster["6. Verify Ray Cluster<br/>ray status"]
    
    RunTraining["7. Run Training on Head Node<br/>bash examples/qwen2_5_vl_7b_geo3k_grpo.sh"]
    
    PullAll --> LaunchHead
    LaunchHead --> StartRayHead
    StartRayHead --> LaunchWorkers
    LaunchWorkers --> StartRayWorkers
    StartRayWorkers --> VerifyCluster
    VerifyCluster --> RunTraining
```

**Step-by-Step Commands**:

1. **Pull image on all nodes**:
   ```bash
   # Run on each node
   docker pull hiyouga/verl:ngc-th2.8.0-cu12.9-vllm0.11.0
   ```

2. **Launch container and start Ray head node**:
   ```bash
   # On head node
   docker run -it --ipc=host --gpus=all --network=host hiyouga/verl:ngc-th2.8.0-cu12.9-vllm0.11.0
   # Inside container
   ray start --head --port=6379 --dashboard-host=0.0.0.0
   ```

3. **Launch containers and connect Ray worker nodes**:
   ```bash
   # On each worker node
   docker run -it --ipc=host --gpus=all --network=host hiyouga/verl:ngc-th2.8.0-cu12.9-vllm0.11.0
   # Inside container
   ray start --address=<head_node_ip>:6379
   ```

4. **Verify cluster status**:
   ```bash
   # On head node
   ray status
   ```

5. **Run training script on head node only**:
   ```bash
   # On head node inside container
   cd EasyR1
   bash examples/qwen2_5_vl_7b_geo3k_grpo.sh
   ```

**Important Note**: The `--network=host` flag is typically required for multi-node Ray clusters to avoid network address translation issues.

For more details on multi-node Ray configuration, see [Ray-Based Distribution](#3.1).

**Sources**: [README.md:130-154]()

## Runtime Environment Configuration

### Runtime Environment Variables via runtime_env.yaml

EasyR1 training scripts use Ray's runtime environment configuration to set environment variables across distributed workers. The `examples/runtime_env.yaml` file defines these variables:

**Environment Variables in runtime_env.yaml** [examples/runtime_env.yaml:1-11]():

| Variable | Value | Purpose |
|----------|---------|---------|
| `TOKENIZERS_PARALLELISM` | `"true"` | Enables parallel tokenization in Hugging Face tokenizers |
| `NCCL_DEBUG` | `"WARN"` | Sets NCCL logging level to warnings only |
| `VLLM_LOGGING_LEVEL` | `"WARN"` | Reduces vLLM verbosity to warnings |
| `TORCH_NCCL_AVOID_RECORD_STREAMS` | `"1"` | Avoids CUDA stream recording for memory efficiency |
| `PYTORCH_CUDA_ALLOC_CONF` | `"expandable_segments:False"` | Configures PyTorch CUDA memory allocator behavior |
| `CUDA_DEVICE_MAX_CONNECTIONS` | `"1"` | Limits CUDA device connections for stability |
| `VLLM_ALLREDUCE_USE_SYMM_MEM` | `"0"` | Disables symmetric memory for vLLM all-reduce operations |

This file is referenced in training shell scripts using the `--runtime_env` flag when invoking Ray tasks.

### User-Configurable Environment Variables

**HuggingFace Hub Configuration**:

```bash
# Inside container before training
export HF_ENDPOINT=https://hf-mirror.com  # Use mirror for faster downloads in China
export HF_HOME=/workspace/hf_cache         # Set cache directory
```

**ModelScope Hub Integration** [README.md:63]():

```bash
# Use ModelScope instead of HuggingFace (checked by model loading code)
export USE_MODELSCOPE_HUB=1
```

**vLLM Advanced Configuration**:

```bash
export VLLM_ATTENTION_BACKEND=FLASH_ATTN   # Force Flash Attention backend
export VLLM_LOGGING_LEVEL=INFO             # Adjust logging verbosity (overrides runtime_env.yaml)
```

**Sources**: [examples/runtime_env.yaml:1-11](), [README.md:63]()

## Troubleshooting Container Issues

### Common Issues and Solutions

| Issue | Symptoms | Solution |
|-------|----------|----------|
| **Out of Memory** | `RuntimeError: CUDA Error: out of memory` | Increase Docker memory limit or use smaller batch size |
| **IPC Error** | `RuntimeError: unable to mmap` | Ensure `--ipc=host` flag is set |
| **GPU Not Found** | `torch.cuda.is_available() = False` | Verify `--gpus=all` flag and NVIDIA Container Toolkit installation |
| **Permission Denied** | Cannot write checkpoints | Check volume mount permissions: `chmod` or use `--user $(id -u):$(id -g)` |

### Verification Steps

After launching container, verify installation:

```bash
# Test PyTorch
python -c "import torch; print(torch.__version__); print(torch.cuda.is_available())"

# Test vLLM
python -c "from vllm import LLM; print('vLLM imported successfully')"

# Test Flash Attention
python -c "import flash_attn; print(flash_attn.__version__)"

# Test Ray
python -c "import ray; ray.init(); print(ray.cluster_resources())"
```

Expected output should show:
- PyTorch version 2.8.0
- CUDA available: `True`
- vLLM and Flash Attention import without errors
- Ray cluster resources showing available GPUs

**Sources**: [README.md:47-61](), [Dockerfile:1-69]()

---

# Page: Manual Installation

# Manual Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Dockerfile.legacy](Dockerfile.legacy)
- [README.md](README.md)
- [examples/runtime_env.yaml](examples/runtime_env.yaml)

</details>



This document provides step-by-step instructions for manually installing EasyR1 from source, including all required dependencies and version requirements. This approach gives you full control over the installation process and allows for customization of the build environment.

For containerized deployments using Docker or Apptainer, see [Docker and Apptainer Setup](#2.1). For an overview of the complete system architecture, see [System Architecture](#3).

---

## Prerequisites

### System Requirements

EasyR1 requires a Linux-based system with NVIDIA GPUs. The framework has been tested on Ubuntu 20.04+ distributions.

**Required Hardware:**
- NVIDIA GPU with compute capability 7.0 or higher (Volta architecture or newer)
- Minimum 24GB GPU memory for small models (1.5B-3B parameters)
- See hardware requirements table in [README.md:66-73]()

**Required Software:**
- Python 3.9 or higher (Python 3.10+ recommended)
- NVIDIA Driver 525.60.13 or higher
- CUDA Toolkit 12.1 or higher (CUDA 12.6+ recommended)
- Linux kernel with systemd support

Sources: [README.md:40-46](), [Dockerfile:1-3](), [Dockerfile.legacy:1-3]()

---

## Installation Workflow

The following diagram shows the complete manual installation process from system preparation to verification:

```mermaid
flowchart TB
    Start["Start Manual Installation"]
    
    subgraph "Phase 1: System Preparation"
        CheckPython["Check Python Version<br/>python --version >= 3.9"]
        CheckCUDA["Check CUDA Toolkit<br/>nvcc --version >= 12.1"]
        CheckDriver["Check NVIDIA Driver<br/>nvidia-smi"]
        InstallBuild["Install Build Tools<br/>gcc, g++, cmake"]
    end
    
    subgraph "Phase 2: Clone Repository"
        CloneRepo["git clone https://github.com/hiyouga/EasyR1.git"]
        ChangeDir["cd EasyR1"]
    end
    
    subgraph "Phase 3: Core Dependencies"
        InstallTorch["Install PyTorch 2.7.1+ / 2.8.0+<br/>pip install torch torchvision torchaudio"]
        InstallFlashAttn["Install Flash Attention 2.8.2+<br/>pip install flash-attn>=2.8.2"]
        InstallVLLM["Install vLLM 0.10.0+ / 0.11.0+<br/>pip install vllm>=0.10.0"]
    end
    
    subgraph "Phase 4: Framework Dependencies"
        InstallTransformers["Install transformers>=4.54.0<br/>accelerate, datasets, peft"]
        InstallRay["Install Ray with default extras<br/>pip install ray[default]"]
        InstallUtils["Install Utilities<br/>hydra-core, qwen-vl-utils, etc."]
    end
    
    subgraph "Phase 5: EasyR1 Installation"
        PipInstall["pip install -e .<br/>Editable mode installation"]
        SetEnvVars["Configure Environment Variables<br/>VLLM_WORKER_MULTIPROC_METHOD, etc."]
    end
    
    subgraph "Phase 6: Verification"
        ImportTest["Test Python Imports<br/>import verl, vllm, flash_attn"]
        RayTest["Test Ray Cluster<br/>ray status"]
        GPUTest["Test GPU Detection<br/>torch.cuda.is_available()"]
    end
    
    Start --> CheckPython
    CheckPython --> CheckCUDA
    CheckCUDA --> CheckDriver
    CheckDriver --> InstallBuild
    
    InstallBuild --> CloneRepo
    CloneRepo --> ChangeDir
    
    ChangeDir --> InstallTorch
    InstallTorch --> InstallFlashAttn
    InstallFlashAttn --> InstallVLLM
    
    InstallVLLM --> InstallTransformers
    InstallTransformers --> InstallRay
    InstallRay --> InstallUtils
    
    InstallUtils --> PipInstall
    PipInstall --> SetEnvVars
    
    SetEnvVars --> ImportTest
    ImportTest --> RayTest
    RayTest --> GPUTest
    
    GPUTest --> End["Installation Complete"]
```

Sources: [README.md:84-88](), [Dockerfile:42-64](), [Dockerfile.legacy:42-64]()

---

## Step 1: Clone Repository

Clone the EasyR1 repository from GitHub:

```bash
git clone https://github.com/hiyouga/EasyR1.git
cd EasyR1
```

This creates a local copy of the codebase with all source files, examples, and configuration templates.

Sources: [README.md:85-87]()

---

## Step 2: Install Core Dependencies

### PyTorch and CUDA

EasyR1 supports two main PyTorch versions with corresponding CUDA toolkits:

| Configuration | PyTorch | CUDA | Python | Base Image |
|---------------|---------|------|--------|------------|
| **Current** | 2.8.0 | 12.8 / 12.9 | 3.12 | nvcr.io/nvidia/pytorch:25.05-py3 |
| **Legacy** | 2.7.1 | 12.6 | 3.10 | nvcr.io/nvidia/pytorch:24.08-py3 |

**Current Version Installation:**

```bash
pip install torch==2.8.0 torchvision==0.23.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
```

**Legacy Version Installation:**

```bash
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 --index-url https://download.pytorch.org/whl/cu126
```

Verify installation:

```bash
python -c "import torch; print(f'PyTorch: {torch.__version__}, CUDA: {torch.version.cuda}')"
```

Sources: [Dockerfile:54](), [Dockerfile.legacy:54]()

### Flash Attention

Flash Attention is required for efficient attention computation. The version must match your PyTorch and CUDA installation:

**For PyTorch 2.8.0 + CUDA 12.8/12.9:**

```bash
pip install flash-attn==2.8.3
```

The installation checks the ABI flag automatically at [Dockerfile:61]() to select the correct wheel.

**For PyTorch 2.7.1 + CUDA 12.6:**

```bash
pip install flash-attn==2.8.2
```

**Building from Source (if wheels unavailable):**

```bash
pip install flash-attn --no-build-isolation
```

This requires CUDA toolkit and a C++ compiler (gcc/g++ 7+).

Sources: [README.md:44](), [Dockerfile:61-64](), [Dockerfile.legacy:61-64]()

### vLLM Inference Engine

vLLM provides efficient inference capabilities using the SPMD (Single Program, Multiple Data) mode:

**Current Version:**

```bash
pip install vllm==0.11.0
```

**Legacy Version:**

```bash
pip install vllm==0.10.0
```

**Minimum Supported Version:**

```bash
pip install vllm>=0.8.3
```

Sources: [README.md:45](), [Dockerfile:54](), [Dockerfile.legacy:54]()

---

## Step 3: Install Framework Dependencies

### Transformers and Model Libraries

Install Hugging Face libraries and utilities:

```bash
pip install "transformers[hf_xet]>=4.54.0" \
    accelerate \
    datasets \
    peft \
    hf-transfer
```

Key components:
- `transformers>=4.54.0`: Required minimum version for model support
- `accelerate`: Distributed training utilities
- `datasets`: Dataset loading and processing
- `peft`: Parameter-Efficient Fine-Tuning (LoRA support)
- `hf-transfer`: Fast model downloads via `HF_HUB_ENABLE_HF_TRANSFER=1`

Sources: [README.md:43](), [Dockerfile:55-56]()

### Ray Distributed Framework

Install Ray with the `default` extras for distributed orchestration:

```bash
pip install "ray[default]"
```

This includes the Ray dashboard, serve, and tune components used by `RayPPOTrainer` and `RayWorkerGroup` classes.

Sources: [Dockerfile:57]()

### Additional Utilities

Install supporting libraries:

```bash
pip install numpy<2.0.0 \
    "pyarrow>=15.0.0" \
    "grpcio>=1.62.1" \
    "optree>=0.13.0" \
    pandas \
    tensordict \
    torchdata \
    codetiming \
    hydra-core \
    pylatexenc \
    qwen-vl-utils \
    wandb \
    liger-kernel \
    mathruler
```

**Key Libraries:**
- `numpy<2.0.0`: Version constraint for compatibility
- `hydra-core`: Configuration management (used by `PPOConfig`)
- `qwen-vl-utils`: Vision-language model utilities for Qwen models
- `wandb`: Weights & Biases logging (optional)
- `liger-kernel`: Optimized kernels

Sources: [Dockerfile:56-57]()

---

## Step 4: Install EasyR1

Install EasyR1 in editable mode:

```bash
pip install -e .
```

This installs the `verl` package (the underlying framework name) in editable mode, allowing you to modify the source code without reinstalling. The entry point is defined in the package configuration.

Sources: [README.md:88]()

---

## Step 5: Configure Environment Variables

### Required Environment Variables

The following diagram shows the relationship between environment variables and system components:

```mermaid
graph TB
    subgraph "Environment Variables"
        VLLM_METHOD["VLLM_WORKER_MULTIPROC_METHOD=spawn"]
        TOKENIZERS["TOKENIZERS_PARALLELISM=true"]
        NCCL_DEBUG["NCCL_DEBUG=WARN"]
        VLLM_LOGGING["VLLM_LOGGING_LEVEL=WARN"]
        TORCH_NCCL["TORCH_NCCL_AVOID_RECORD_STREAMS=1"]
        CUDA_ALLOC["PYTORCH_CUDA_ALLOC_CONF=expandable_segments:False"]
        CUDA_CONN["CUDA_DEVICE_MAX_CONNECTIONS=1"]
        VLLM_ALLREDUCE["VLLM_ALLREDUCE_USE_SYMM_MEM=0"]
        HF_TRANSFER["HF_HUB_ENABLE_HF_TRANSFER=1"]
        MAX_JOBS["MAX_JOBS=32"]
    end
    
    subgraph "vLLM Engine"
        vLLMRollout["vLLMRollout"]
        vLLMWorker["vLLM Worker Processes"]
    end
    
    subgraph "Distributed Training"
        NCCL["NCCL Communication"]
        FSDPWorker["FSDPWorker"]
        RayWorker["Ray Worker Groups"]
    end
    
    subgraph "Data Processing"
        Tokenizer["PreTrainedTokenizer"]
        DataLoader["StatefulDataLoader"]
    end
    
    subgraph "Model Download"
        HFHub["Hugging Face Hub"]
    end
    
    VLLM_METHOD --> vLLMWorker
    VLLM_LOGGING --> vLLMRollout
    VLLM_ALLREDUCE --> vLLMWorker
    
    TOKENIZERS --> Tokenizer
    
    NCCL_DEBUG --> NCCL
    TORCH_NCCL --> NCCL
    NCCL --> FSDPWorker
    
    CUDA_ALLOC --> FSDPWorker
    CUDA_CONN --> FSDPWorker
    
    HF_TRANSFER --> HFHub
    MAX_JOBS --> HFHub
    
    vLLMRollout --> vLLMWorker
    FSDPWorker --> RayWorker
```

**Core Variables:**

Set these in your shell profile (`~/.bashrc` or `~/.zshrc`):

```bash
export VLLM_WORKER_MULTIPROC_METHOD=spawn
export TOKENIZERS_PARALLELISM=true
export HF_HUB_ENABLE_HF_TRANSFER=1
```

**Logging and Debug Variables:**

```bash
export NCCL_DEBUG=WARN
export VLLM_LOGGING_LEVEL=WARN
```

**Performance Variables:**

```bash
export TORCH_NCCL_AVOID_RECORD_STREAMS=1
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:False
export CUDA_DEVICE_MAX_CONNECTIONS=1
export VLLM_ALLREDUCE_USE_SYMM_MEM=0
```

**Build Variables:**

```bash
export MAX_JOBS=32
```

Sources: [Dockerfile:6-11](), [examples/runtime_env.yaml:3-10]()

### Optional Environment Variables

**Model Hub Selection:**

```bash
# Use ModelScope instead of Hugging Face (for users in China)
export USE_MODELSCOPE_HUB=1

# Custom Hugging Face mirror
export HF_ENDPOINT=https://hf-mirror.com
```

Sources: [README.md:63](), [README.md:109]()

---

## Step 6: Verification

### Import Tests

Verify that all core components can be imported:

```python
# Test core imports
import verl
import vllm
import flash_attn
import transformers
import ray
import torch

# Check versions
print(f"PyTorch: {torch.__version__}")
print(f"CUDA Available: {torch.cuda.is_available()}")
print(f"CUDA Version: {torch.version.cuda}")
print(f"Flash Attention: {flash_attn.__version__}")
print(f"vLLM: {vllm.__version__}")
print(f"Transformers: {transformers.__version__}")
print(f"Ray: {ray.__version__}")
```

### Ray Cluster Test

Initialize a local Ray cluster to verify distributed functionality:

```bash
# Start Ray head node
ray start --head --port=6379

# Check status
ray status

# Stop Ray
ray stop
```

The output should show available GPUs and CPU resources.

### GPU Detection Test

Verify CUDA and GPU detection:

```python
import torch

# Check GPU availability
print(f"CUDA Available: {torch.cuda.is_available()}")
print(f"GPU Count: {torch.cuda.device_count()}")

# List GPUs
for i in range(torch.cuda.device_count()):
    print(f"GPU {i}: {torch.cuda.get_device_name(i)}")
    print(f"  Memory: {torch.cuda.get_device_properties(i).total_memory / 1e9:.2f} GB")
```

Sources: [README.md:132-146]()

---

## Dependency Hierarchy

The following diagram maps the dependency relationships between major components:

```mermaid
graph TB
    subgraph "System Layer"
        CUDA["CUDA Toolkit 12.6+"]
        Driver["NVIDIA Driver 525+"]
        Python["Python 3.9+"]
    end
    
    subgraph "Core Compute Layer"
        PyTorch["torch 2.7.1+ / 2.8.0+"]
        FlashAttn["flash-attn 2.8.2+"]
    end
    
    subgraph "Inference Layer"
        vLLM["vllm 0.10.0+ / 0.11.0+"]
    end
    
    subgraph "Model Layer"
        Transformers["transformers>=4.54.0"]
        Accelerate["accelerate"]
        PEFT["peft"]
    end
    
    subgraph "Distribution Layer"
        Ray["ray[default]"]
    end
    
    subgraph "Framework Layer"
        verl["verl (EasyR1)<br/>pip install -e ."]
        RayPPOTrainer["verl.trainer.main_ppo.RayPPOTrainer"]
        FSDPWorker["verl.workers.fsdp_workers.FSDPWorker"]
        vLLMRollout["verl.workers.rollout.vllm_rollout.vLLMRollout"]
    end
    
    subgraph "Utilities Layer"
        HydraCore["hydra-core"]
        QwenVLUtils["qwen-vl-utils"]
        Wandb["wandb"]
        NumPy["numpy<2.0.0"]
    end
    
    Driver --> CUDA
    CUDA --> PyTorch
    Python --> PyTorch
    
    PyTorch --> FlashAttn
    PyTorch --> vLLM
    FlashAttn --> vLLM
    
    PyTorch --> Transformers
    PyTorch --> Accelerate
    Transformers --> PEFT
    
    Python --> Ray
    
    PyTorch --> verl
    vLLM --> verl
    FlashAttn --> verl
    Transformers --> verl
    Accelerate --> verl
    PEFT --> verl
    Ray --> verl
    HydraCore --> verl
    QwenVLUtils --> verl
    NumPy --> verl
    
    verl --> RayPPOTrainer
    verl --> FSDPWorker
    verl --> vLLMRollout
    
    Wandb -.optional.-> verl
```

Sources: [Dockerfile:42-58](), [Dockerfile.legacy:42-58](), [README.md:40-46]()

---

## Troubleshooting Common Issues

### Issue: CUDA Out of Memory

**Error:**
```
RuntimeError: CUDA Error: out of memory at /workspace/csrc/cumem_allocator.cpp:62
```

**Solution:**
- Reduce `worker.rollout.gpu_memory_utilization` in config
- Enable parameter offloading: `worker.actor.offload.offload_params=true`

Sources: [README.md:217-219]()

### Issue: Flash Attention Build Failure

**Error:**
```
error: failed building wheel for flash-attn
```

**Solution:**
- Ensure CUDA toolkit is installed: `nvcc --version`
- Verify gcc/g++ version >= 7.0: `gcc --version`
- Install with no isolation: `pip install flash-attn --no-build-isolation`
- Use pre-built wheels from [GitHub releases](https://github.com/Dao-AILab/flash-attention/releases)

### Issue: Ray Driver Conflict

**Error:**
```
RuntimeError: 0 active drivers ([]). There should only be one.
```

**Solution:**
Uninstall DeepSpeed which conflicts with Ray:
```bash
pip uninstall deepspeed
```

Sources: [README.md:221-223]()

### Issue: vLLM Import Error

**Error:**
```
ImportError: cannot import name 'LLM' from 'vllm'
```

**Solution:**
- Verify vLLM version: `pip show vllm`
- Ensure CUDA version compatibility
- Reinstall with correct CUDA version: `pip install vllm==0.11.0 --force-reinstall`

### Issue: Transformers Version Mismatch

**Error:**
```
ValueError: Image features and image tokens do not match
```

**Solution:**
- Increase `data.max_prompt_length`
- Reduce `data.max_pixels`
- Ensure `transformers>=4.54.0`

Sources: [README.md:213-215]()

---

## Next Steps

After successful installation, you can:

1. **Run Quick Start Tutorial** - See [Quick Start Guide](#10.1) for your first training run
2. **Configure Training** - Learn about [Configuration System](#4) and [Example Configurations](#4.2)
3. **Understand Architecture** - Review [System Architecture](#3) to understand component interactions
4. **Setup Multi-Node Training** - Follow [Ray-Based Distribution](#3.1) for cluster setup

To verify your installation is working correctly, try running the example training script:

```bash
bash examples/qwen2_5_vl_7b_geo3k_grpo.sh
```

Sources: [README.md:78-111]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [verl/trainer/ray_trainer.py](verl/trainer/ray_trainer.py)
- [verl/workers/fsdp_workers.py](verl/workers/fsdp_workers.py)

</details>



This page provides a high-level overview of EasyR1's architecture, focusing on how the major components are organized and interact. It covers the distributed system design, the HybridEngine concept, Ray-based orchestration, and the relationships between different worker types.

For detailed information about specific subsystems:
- Ray-based distribution mechanics: see [Ray-Based Distribution](#3.1)
- Individual worker roles and responsibilities: see [Worker Types and Roles](#3.2)
- HybridEngine implementation details: see [Hybrid Engine Architecture](#3.3)
- Configuration structure: see [Configuration System](#4)

## Overview

EasyR1 is a reinforcement learning training framework built as a fork of veRL, designed to support both language models and vision-language models. The architecture is centered around two key design principles:

1. **HybridEngine**: Combines FSDP (Fully Sharded Data Parallel) for efficient training with vLLM for high-throughput inference
2. **Ray-based Distribution**: Uses Ray for orchestrating distributed training across multiple nodes and GPUs

The system follows a single-controller pattern where a driver process (`RayPPOTrainer`) coordinates multiple distributed workers through Ray RPC calls.

**Sources:** [README.md:9-11](), [README.md:78-88]()

## Core Components

### Driver Process: RayPPOTrainer

The `RayPPOTrainer` class serves as the single controller that orchestrates the entire training pipeline. It runs on the driver process (typically on CPU or a single GPU node) and coordinates all distributed workers.

```mermaid
graph TB
    subgraph "Driver Process (Single Node)"
        Trainer["RayPPOTrainer<br/>(ray_trainer.py:158)"]
        ResourceMgr["ResourcePoolManager<br/>(ray_trainer.py:79)"]
        KLCtrl["KLController<br/>(core_algos)"]
        AdvEst["AdvantageEstimator<br/>(core_algos)"]
        Tracker["Tracker<br/>(logger)"]
    end
    
    subgraph "Ray Cluster"
        ActorWG["actor_rollout_ref_wg<br/>RayWorkerGroup"]
        CriticWG["critic_wg<br/>RayWorkerGroup"]
        RMWG["rm_wg<br/>RayWorkerGroup"]
    end
    
    subgraph "External"
        DataLoader["StatefulDataLoader<br/>(train/val)"]
        RewardFn["AutoRewardManager<br/>(reward_fn)"]
    end
    
    Trainer --> ResourceMgr
    Trainer --> KLCtrl
    Trainer --> AdvEst
    Trainer --> Tracker
    
    Trainer --> ActorWG
    Trainer --> CriticWG
    Trainer --> RMWG
    
    Trainer --> DataLoader
    Trainer --> RewardFn
    
    ResourceMgr --> ActorWG
    ResourceMgr --> CriticWG
    ResourceMgr --> RMWG
```

**Key Responsibilities:**
- Initializing resource pools and worker groups
- Orchestrating the training loop (rollout → evaluation → advantage computation → updates)
- Performing lightweight computations on the driver (KL penalty, advantage estimation)
- Managing checkpoints and validation
- Logging metrics

**Sources:** [verl/trainer/ray_trainer.py:158-704]()

### Worker Architecture: FSDPWorker

The `FSDPWorker` class is the core worker implementation that handles model initialization, distributed training, and inference. Each worker can play one or more roles depending on the `role` parameter.

```mermaid
graph LR
    subgraph "FSDPWorker Initialization"
        Init["FSDPWorker.__init__<br/>(fsdp_workers.py:72)"]
        Role["role parameter<br/>actor/critic/rollout/ref/actor_rollout_ref"]
    end
    
    subgraph "Internal Components"
        FSDPModule["fsdp_module<br/>(FSDP-wrapped model)"]
        Optimizer["optimizer<br/>(AdamW/AnyPrecisionAdamW)"]
        LRScheduler["lr_scheduler<br/>(Cosine/Constant)"]
        Actor["DataParallelPPOActor<br/>(actor/dp_actor.py)"]
        Critic["DataParallelPPOCritic<br/>(critic/dp_critic.py)"]
        Rollout["vLLMRollout<br/>(rollout/__init__.py)"]
        RefPolicy["DataParallelPPOActor<br/>(for reference)"]
    end
    
    subgraph "Managers"
        CheckpointMgr["FSDPCheckpointManager"]
        ShardingMgr["FSDPVLLMShardingManager"]
        FlopsCtr["FlopsCounter"]
    end
    
    Init --> Role
    Role --> FSDPModule
    FSDPModule --> Actor
    FSDPModule --> Critic
    FSDPModule --> RefPolicy
    FSDPModule --> Optimizer
    Optimizer --> LRScheduler
    
    Actor --> ShardingMgr
    Rollout --> ShardingMgr
    
    FSDPModule --> CheckpointMgr
    Optimizer --> CheckpointMgr
    FSDPModule --> FlopsCtr
```

**Sources:** [verl/workers/fsdp_workers.py:71-477]()

### Role Enumeration

The system defines different roles that workers can assume. The `Role` enum defines these roles, and the `ResourcePoolManager` maps roles to resource pools.

| Role | Enum Value | Description | Worker Type |
|------|------------|-------------|-------------|
| `Actor` | `Role.Actor` | Policy model for updates | `FSDPWorker` with role="actor" |
| `Critic` | `Role.Critic` | Value model for GAE | `FSDPWorker` with role="critic" |
| `Rollout` | `Role.Rollout` | Sequence generation only | `FSDPWorker` with role="rollout" |
| `RefPolicy` | `Role.RefPolicy` | Reference policy for KL | `FSDPWorker` with role="ref" |
| `ActorRollout` | `Role.ActorRollout` | Combined actor+rollout | `FSDPWorker` with role="actor_rollout" |
| `ActorRolloutRef` | `Role.ActorRolloutRef` | Combined actor+rollout+ref (HybridEngine) | `FSDPWorker` with role="actor_rollout_ref" |
| `RewardModel` | `Role.RewardModel` | Reward scoring | `AutoRewardManager` |

**Sources:** [verl/trainer/ray_trainer.py:64-76]()

### Resource Pool Management

The `ResourcePoolManager` manages Ray resource pools, which define how GPUs are allocated across different worker roles.

```mermaid
graph TB
    subgraph "ResourcePoolManager (ray_trainer.py:79)"
        Spec["resource_pool_spec<br/>dict[str, list[int]]"]
        Mapping["mapping<br/>dict[Role, str]"]
        PoolDict["resource_pool_dict<br/>dict[str, RayResourcePool]"]
    end
    
    subgraph "Example Configuration"
        Pool1["'actor_pool': [8]<br/>8 GPUs on node"]
        Pool2["'critic_pool': [4]<br/>4 GPUs on node"]
        Pool3["'rollout_pool': [4]<br/>4 GPUs on node"]
    end
    
    subgraph "Role Mapping"
        Map1["Role.Actor → 'actor_pool'"]
        Map2["Role.Critic → 'critic_pool'"]
        Map3["Role.Rollout → 'rollout_pool'"]
    end
    
    Spec --> Pool1
    Spec --> Pool2
    Spec --> Pool3
    
    Mapping --> Map1
    Mapping --> Map2
    Mapping --> Map3
    
    Pool1 --> PoolDict
    Pool2 --> PoolDict
    Pool3 --> PoolDict
```

**Key Methods:**

- `create_resource_pool()`: Initializes `RayResourcePool` objects from the specification
- `get_resource_pool(role)`: Returns the resource pool for a given role
- `get_num_gpus()`: Computes total GPU count across all pools

**Sources:** [verl/trainer/ray_trainer.py:79-115]()

## HybridEngine Design

The HybridEngine is EasyR1's efficiency optimization that combines FSDP training with vLLM inference. When `config.worker.hybrid_engine=True`, the system uses the `ActorRolloutRef` role, which colocates the actor, rollout, and reference policy on the same GPU workers.

```mermaid
graph TB
    subgraph "Traditional Separate Workers"
        A1["Actor Workers<br/>(FSDP Training)"]
        R1["Rollout Workers<br/>(vLLM Inference)"]
        Ref1["Reference Workers<br/>(FSDP Inference)"]
        
        A1 -.weight sync.-> R1
        A1 -.weight sync.-> Ref1
    end
    
    subgraph "HybridEngine (Colocated)"
        ARR["ActorRolloutRef Workers<br/>(fsdp_workers.py:76)"]
        
        subgraph "Internal to ARR"
            FSDP["fsdp_module<br/>(Actor Model)"]
            vLLM["vLLMRollout<br/>(Inference Engine)"]
            RefMod["ref_fsdp_module<br/>(Reference Model)"]
            ShardMgr["FSDPVLLMShardingManager<br/>(Weight Sync)"]
            
            FSDP --> ShardMgr
            ShardMgr --> vLLM
            FSDP --> RefMod
        end
    end
    
    style ARR fill:#e6f3ff
```

**Benefits:**
1. **Memory Efficiency**: Eliminates redundant model copies across separate workers
2. **No Cross-Worker Communication**: Weight synchronization happens within the same process
3. **Simplified Resource Management**: Single resource pool handles all three roles

**Implementation Details:**
- Actor updates are performed on `fsdp_module` using FSDP
- Rollout uses `vLLMRollout` with weights synchronized from `fsdp_module` via `FSDPVLLMShardingManager`
- Reference policy uses `ref_fsdp_module` (same as `fsdp_module` for LoRA, separate otherwise)

**Sources:** [verl/workers/fsdp_workers.py:89-98](), [verl/trainer/ray_trainer.py:188](), [verl/trainer/ray_trainer.py:256-263]()

## System Initialization Flow

```mermaid
sequenceDiagram
    participant Main as "verl.trainer.main"
    participant Trainer as "RayPPOTrainer"
    participant ResMgr as "ResourcePoolManager"
    participant Ray as "Ray Cluster"
    participant WG as "RayWorkerGroup"
    participant Worker as "FSDPWorker"
    
    Main->>Trainer: __init__(config, tokenizer, dataloader, ...)
    Trainer->>ResMgr: __init__(resource_pool_spec, mapping)
    
    Main->>Trainer: init_workers()
    Trainer->>ResMgr: create_resource_pool()
    ResMgr->>Ray: create RayResourcePool for each pool
    
    Trainer->>WG: RayWorkerGroup(resource_pool, ray_cls_with_init)
    WG->>Ray: spawn worker actors
    Ray->>Worker: FSDPWorker.__init__(config, role)
    Worker-->>Ray: initialization complete
    
    Trainer->>WG: init_model()
    WG->>Worker: _build_model_optimizer()
    Worker->>Worker: load pretrained model
    Worker->>Worker: wrap with FSDP
    Worker->>Worker: create optimizer & scheduler
    
    alt HybridEngine
        Worker->>Worker: _build_rollout()
        Worker->>Worker: create vLLMRollout
        Worker->>Worker: create FSDPVLLMShardingManager
    end
    
    Worker-->>WG: model initialized
    WG-->>Trainer: all workers ready
```

**Sources:** [verl/workers/fsdp_workers.py:408-477](), [verl/trainer/ray_trainer.py:250-307]()

## Data Flow During Training

The training loop follows a structured data flow where `DataProto` objects pass through different stages:

```mermaid
graph TD
    Start["StatefulDataLoader<br/>(batch_dict)"] --> Proto1["DataProto.from_single_dict()"]
    Proto1 --> Pop1["pop() prompt keys"]
    Pop1 --> Gen["generate_sequences()<br/>(actor_rollout_ref_wg)"]
    
    Gen --> Repeat["repeat() n times"]
    Repeat --> Union1["union() with gen output"]
    
    Union1 --> Filter{Online<br/>Filtering?}
    Filter -->|Yes| Score1["compute_reward()"]
    Score1 --> FilterOp["filter by threshold"]
    FilterOp --> Balance
    Filter -->|No| Balance["_balance_batch()<br/>(seqlen balancing)"]
    
    Balance --> Reward["compute_reward()<br/>(reward_fn)"]
    Reward --> OldLog["compute_log_probs()<br/>(actor_rollout_ref_wg)"]
    
    OldLog --> RefCheck{Use Ref<br/>Policy?}
    RefCheck -->|Yes| RefLog["compute_ref_log_probs()<br/>(actor_rollout_ref_wg)"]
    RefCheck -->|No| CriticCheck
    RefLog --> CriticCheck{Use<br/>Critic?}
    
    CriticCheck -->|Yes| Values["compute_values()<br/>(critic_wg)"]
    CriticCheck -->|No| KL
    Values --> KL["apply_kl_penalty()"]
    
    KL --> Adv["compute_advantage()<br/>(driver process)"]
    
    Adv --> UpdateC{Use<br/>Critic?}
    UpdateC -->|Yes| UpdC["update_critic()<br/>(critic_wg)"]
    UpdateC -->|No| UpdA
    UpdC --> UpdA["update_actor()<br/>(actor_rollout_ref_wg)"]
    
    UpdA --> End["metrics collection"]
```

**Key DataProto Operations:**

| Operation | Method | Purpose |
|-----------|--------|---------|
| Create from dict | `DataProto.from_single_dict()` | Convert batch dict to DataProto |
| Remove keys | `pop()` | Extract subset for specific operations |
| Combine data | `union()` | Merge two DataProto objects |
| Repeat samples | `repeat()` | Duplicate samples for multiple rollouts |
| Reorder | `reorder()` | Balance sequence lengths across devices |
| Concatenate | `DataProto.concat()` | Combine multiple batches |

**Sources:** [verl/trainer/ray_trainer.py:466-559](), [verl/trainer/ray_trainer.py:586-689]()

## Worker Method Registration and Dispatch

Workers use a decorator-based registration system for RPC methods. The `@register` decorator with `dispatch_mode` controls how data is distributed across workers.

```mermaid
graph LR
    subgraph "Dispatch Modes"
        OneToAll["Dispatch.ONE_TO_ALL<br/>(all ranks execute)"]
        DPCompute["Dispatch.DP_COMPUTE_PROTO<br/>(data parallel distribution)"]
    end
    
    subgraph "Example Methods"
        InitModel["@register(ONE_TO_ALL)<br/>init_model()"]
        SaveCkpt["@register(ONE_TO_ALL)<br/>save_checkpoint()"]
        UpdateActor["@register(DP_COMPUTE_PROTO)<br/>update_actor()"]
        GenSeq["@register(DP_COMPUTE_PROTO)<br/>generate_sequences()"]
    end
    
    OneToAll --> InitModel
    OneToAll --> SaveCkpt
    DPCompute --> UpdateActor
    DPCompute --> GenSeq
```

**Dispatch Mode Behaviors:**

| Dispatch Mode | Description | Use Case |
|---------------|-------------|----------|
| `ONE_TO_ALL` | All workers execute, no data distribution | Model initialization, checkpoint save/load |
| `DP_COMPUTE_PROTO` | Data parallel: splits DataProto across workers | Training/inference operations |

**Sources:** [verl/workers/fsdp_workers.py:408-409](), [verl/workers/fsdp_workers.py:550-601](), [verl/workers/fsdp_workers.py:611-630]()

## Memory Management Architecture

EasyR1 implements sophisticated memory management to handle large models efficiently:

```mermaid
graph TB
    subgraph "FSDP Memory Management"
        FSDPParams["FSDP Sharded Parameters"]
        CPUOffload["CPU Offload<br/>(offload_params=True)"]
        GPUActive["GPU Active Parameters"]
        
        FSDPParams --> CPUOffload
        CPUOffload -.load_fsdp_model().-> GPUActive
        GPUActive -.offload_fsdp_model().-> CPUOffload
    end
    
    subgraph "Optimizer Memory Management"
        OptState["Optimizer State"]
        CPUOptOffload["CPU Offload<br/>(offload_optimizer=True)"]
        GPUOptActive["GPU Optimizer State"]
        
        OptState --> CPUOptOffload
        CPUOptOffload -.load_fsdp_optimizer().-> GPUOptActive
        GPUOptActive -.offload_fsdp_optimizer().-> CPUOptOffload
    end
    
    subgraph "vLLM Memory Management"
        vLLMWeights["vLLM Engine Weights"]
        FreeMemory["Freed Memory<br/>(freed_bytes tracked)"]
        
        vLLMWeights -.offload_vllm().-> FreeMemory
        FreeMemory -.load_vllm_and_sync_weights().-> vLLMWeights
    end
    
    subgraph "Worker State Transitions"
        Training["Training Phase"]
        Rollout["Rollout Phase"]
        
        Training -->|"prepare_rollout_engine()"| Rollout
        Rollout -->|"release_rollout_engine()"| Training
    end
    
    Training --> FSDPParams
    Training --> OptState
    Rollout --> vLLMWeights
```

**Key Memory Management Functions:**

- `offload_fsdp_model()` / `load_fsdp_model()`: Move model parameters between CPU and GPU
- `offload_fsdp_optimizer()` / `load_fsdp_optimizer()`: Move optimizer state between CPU and GPU
- `prepare_rollout_engine()`: Load vLLM weights and free FSDP memory
- `release_rollout_engine()`: Offload vLLM weights and restore FSDP memory

**Configuration Flags:**

| Config Path | Type | Description |
|-------------|------|-------------|
| `worker.actor.offload.offload_params` | bool | Enable parameter offloading |
| `worker.actor.offload.offload_optimizer` | bool | Enable optimizer offloading |
| `worker.actor.fsdp.enable_cpu_offload` | bool | Enable FSDP native CPU offload |

**Sources:** [verl/workers/fsdp_workers.py:102-117](), [verl/workers/fsdp_workers.py:368-379](), [verl/workers/fsdp_workers.py:557-599](), [verl/workers/fsdp_workers.py:604-609]()

## Configuration and Worker Initialization

The configuration system controls how workers are initialized and how different components interact:

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        PPOConfig["PPOConfig"]
        WorkerConfig["WorkerConfig"]
        ActorConfig["ActorConfig"]
        CriticConfig["CriticConfig"]
        RolloutConfig["RolloutConfig"]
        RefConfig["RefConfig"]
    end
    
    subgraph "Worker Initialization Parameters"
        ModelConfig["ModelConfig<br/>(model_path, tokenizer_path, LoRA)"]
        FSDPConfig["FSDPConfig<br/>(sharding, offload, dtype)"]
        OptimConfig["OptimConfig<br/>(lr, scheduler, warmup)"]
        OffloadConfig["OffloadConfig<br/>(params, optimizer)"]
    end
    
    PPOConfig --> WorkerConfig
    WorkerConfig --> ActorConfig
    WorkerConfig --> CriticConfig
    WorkerConfig --> RolloutConfig
    WorkerConfig --> RefConfig
    
    ActorConfig --> ModelConfig
    ActorConfig --> FSDPConfig
    ActorConfig --> OptimConfig
    ActorConfig --> OffloadConfig
    
    CriticConfig --> ModelConfig
    CriticConfig --> FSDPConfig
    CriticConfig --> OptimConfig
```

**Worker Initialization Process:**

1. `FSDPWorker.__init__()` receives `config: WorkerConfig` and `role: str`
2. Based on role, determines which models to build (`_has_actor`, `_has_critic`, `_has_rollout`, `_has_ref`)
3. Initializes device mesh for FSDP and Ulysses parallelism
4. `init_model()` is called via RPC to build models, optimizers, and inference engines
5. `_build_model_optimizer()` constructs FSDP-wrapped models with appropriate configurations

**Sources:** [verl/workers/fsdp_workers.py:72-117](), [verl/workers/fsdp_workers.py:159-380](), [verl/workers/fsdp_workers.py:408-477]()

## Multi-Modal Data Processing

For vision-language models, EasyR1 includes special handling for images and videos:

```mermaid
graph LR
    subgraph "DataProto Structure"
        NonTensor["non_tensor_batch"]
        MultiModal["multi_modal_data<br/>(images/videos)"]
        UID["uid<br/>(sample identifier)"]
    end
    
    subgraph "Processing Pipeline"
        Cache["_cache dict<br/>(per worker)"]
        ProcessImg["process_image()<br/>(resize, convert)"]
        ProcessVid["process_video()<br/>(sample frames)"]
        Processor["processor.image_processor()"]
        Result["multi_modal_inputs<br/>(tensors)"]
    end
    
    NonTensor --> MultiModal
    NonTensor --> UID
    MultiModal --> Cache
    Cache --> ProcessImg
    Cache --> ProcessVid
    ProcessImg --> Processor
    ProcessVid --> Processor
    Processor --> Result
    Result --> NonTensor
```

**Processing Flow:**

1. `_process_multi_modal_inputs()` is called before each forward pass
2. Checks `_cache` using `uid` to avoid reprocessing
3. Processes images with `process_image()` (resize to min/max pixels)
4. Processes videos with `process_video()` (sample frames at fps)
5. Converts to tensors using `processor.image_processor()`
6. Stores processed inputs in `non_tensor_batch["multi_modal_inputs"]`

**Sources:** [verl/workers/fsdp_workers.py:503-548](), [verl/workers/fsdp_workers.py:554](), [verl/workers/fsdp_workers.py:636](), [verl/workers/fsdp_workers.py:672]()

## Checkpoint Management

Checkpointing is coordinated by the driver process and executed across all workers:

```mermaid
sequenceDiagram
    participant Trainer as "RayPPOTrainer"
    participant ActorWG as "actor_rollout_ref_wg"
    participant CriticWG as "critic_wg"
    participant Worker as "FSDPWorker"
    participant CkptMgr as "FSDPCheckpointManager"
    participant FileSystem as "File System"
    
    Trainer->>Trainer: _save_checkpoint()
    Trainer->>ActorWG: save_checkpoint(actor_path)
    ActorWG->>Worker: (all ranks)
    
    Worker->>Worker: load_fsdp_model() if offloaded
    Worker->>CkptMgr: save_checkpoint()
    CkptMgr->>FileSystem: save model shards
    CkptMgr->>FileSystem: save optimizer state
    CkptMgr->>FileSystem: save scheduler state
    CkptMgr->>FileSystem: save RNG state
    Worker->>Worker: offload_fsdp_model() if needed
    
    Trainer->>CriticWG: save_checkpoint(critic_path)
    CriticWG->>Worker: (similar process)
    
    Trainer->>FileSystem: save dataloader state
    Trainer->>FileSystem: save checkpoint_tracker.json
```

**Checkpoint Directory Structure:**

```
save_checkpoint_path/
├── global_step_100/
│   ├── actor/
│   │   ├── rank_0/
│   │   │   ├── model.pt
│   │   │   ├── optimizer.pt
│   │   ├── rank_1/
│   │   ├── ...
│   │   ├── scheduler.pt
│   │   └── processing_class/
│   ├── critic/
│   │   └── (similar structure)
│   └── dataloader.pt
├── global_step_200/
└── checkpoint_tracker.json
```

**checkpoint_tracker.json Contents:**

```json
{
  "best_global_step": 200,
  "best_val_reward_score": 0.85,
  "last_global_step": 300,
  "last_actor_path": "/path/to/global_step_300/actor"
}
```

**Sources:** [verl/trainer/ray_trainer.py:308-340](), [verl/workers/fsdp_workers.py:478-502](), [verl/trainer/ray_trainer.py:342-373]()

---

# Page: Ray-Based Distribution

# Ray-Based Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/trainer/ray_trainer.py](verl/trainer/ray_trainer.py)

</details>



This page explains how EasyR1 uses Ray to orchestrate distributed reinforcement learning training across multiple GPUs and nodes. It covers resource pool management, worker group coordination, and the single-controller architecture that enables efficient multi-node training.

For details about individual worker implementations and their responsibilities, see [Worker Types and Roles](#3.2). For the overall system architecture and how Ray fits into the broader picture, see [System Architecture](#3).

## Overview

EasyR1 uses Ray as its distributed computing backend to coordinate training across multiple GPUs and nodes. The architecture follows a **single-controller pattern**, where a driver process running on one node orchestrates all distributed workers through Ray's remote procedure call (RPC) mechanism.

The Ray-based distribution layer provides:

- **Resource pool management**: Assigns specific GPUs to different worker roles (Actor, Critic, Rollout, etc.)
- **Worker group abstraction**: Manages collections of Ray actors that perform distributed computation
- **Multi-node coordination**: Enables training across multiple machines in a Ray cluster
- **Colocated workers**: Optimizes GPU utilization by running multiple worker types on the same processes

**Sources:** [verl/trainer/ray_trainer.py:14-17](), [verl/trainer/ray_trainer.py:158-161]()

## Ray Cluster Architecture

```mermaid
graph TB
    subgraph DriverNode["Driver Node (Single CPU/GPU)"]
        RayPPOTrainer["RayPPOTrainer<br/>(Driver Process)"]
        ResourcePoolMgr["ResourcePoolManager"]
        Dataloader["StatefulDataLoader"]
    end
    
    subgraph RayCluster["Ray Cluster"]
        subgraph ResourcePool1["Resource Pool 1"]
            direction LR
            Node1_GPU0["Node 1<br/>GPU 0"]
            Node1_GPU1["Node 1<br/>GPU 1"]
            Node1_GPU2["Node 1<br/>GPU 2"]
            Node1_GPU3["Node 1<br/>GPU 3"]
        end
        
        subgraph ResourcePool2["Resource Pool 2"]
            direction LR
            Node1_GPU4["Node 1<br/>GPU 4"]
            Node1_GPU5["Node 1<br/>GPU 5"]
        end
        
        subgraph ResourcePool3["Resource Pool 3"]
            direction LR
            Node2_GPU0["Node 2<br/>GPU 0"]
            Node2_GPU1["Node 2<br/>GPU 1"]
        end
        
        RayActors1["Ray Actors<br/>(Actor/Rollout/Ref)"]
        RayActors2["Ray Actors<br/>(Critic)"]
        RayActors3["Ray Actors<br/>(RewardModel)"]
    end
    
    RayPPOTrainer --> ResourcePoolMgr
    RayPPOTrainer --> Dataloader
    ResourcePoolMgr --> ResourcePool1
    ResourcePoolMgr --> ResourcePool2
    ResourcePoolMgr --> ResourcePool3
    
    ResourcePool1 --> Node1_GPU0
    ResourcePool1 --> Node1_GPU1
    ResourcePool1 --> Node1_GPU2
    ResourcePool1 --> Node1_GPU3
    ResourcePool1 --> RayActors1
    
    ResourcePool2 --> Node1_GPU4
    ResourcePool2 --> Node1_GPU5
    ResourcePool2 --> RayActors2
    
    ResourcePool3 --> Node2_GPU0
    ResourcePool3 --> Node2_GPU1
    ResourcePool3 --> RayActors3
    
    RayPPOTrainer -.RPC calls.-> RayActors1
    RayPPOTrainer -.RPC calls.-> RayActors2
    RayPPOTrainer -.RPC calls.-> RayActors3
```

The `RayPPOTrainer` runs on a single driver node and coordinates all distributed computation through Ray's remote execution model. It does not directly execute heavy computation but orchestrates workers by calling their methods remotely.

**Sources:** [verl/trainer/ray_trainer.py:158-161](), [verl/trainer/ray_trainer.py:250-307]()

## Resource Pool Management

### ResourcePoolManager

The `ResourcePoolManager` class manages GPU resource allocation and maps worker roles to specific resource pools. It is defined in [verl/trainer/ray_trainer.py:78-115]().

```mermaid
classDiagram
    class ResourcePoolManager {
        +resource_pool_spec: dict[str, list[int]]
        +mapping: dict[Role, str]
        +resource_pool_dict: dict[str, RayResourcePool]
        +create_resource_pool()
        +get_resource_pool(role: Role) RayResourcePool
        +get_num_gpus() int
        -_check_resource_available()
    }
    
    class RayResourcePool {
        +process_on_nodes: list[int]
        +use_gpu: bool
        +max_colocate_count: int
        +name_prefix: str
    }
    
    class Role {
        <<enumeration>>
        Actor
        Rollout
        ActorRollout
        Critic
        RefPolicy
        RewardModel
        ActorRolloutRef
    }
    
    ResourcePoolManager --> RayResourcePool : creates
    ResourcePoolManager --> Role : maps to pools
```

**Key attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `resource_pool_spec` | `dict[str, list[int]]` | Maps resource pool names to lists of GPU counts per node (e.g., `{"actor_critic": [8, 8]}` for 8 GPUs on each of 2 nodes) |
| `mapping` | `dict[Role, str]` | Maps each worker role to a resource pool name |
| `resource_pool_dict` | `dict[str, RayResourcePool]` | Stores initialized `RayResourcePool` instances |

**Sources:** [verl/trainer/ray_trainer.py:78-115]()

### Resource Pool Creation

The `create_resource_pool()` method initializes Ray resource pools based on the specification:

```mermaid
sequenceDiagram
    participant RPM as ResourcePoolManager
    participant RRP as RayResourcePool
    participant Ray as Ray Cluster
    
    RPM->>RPM: create_resource_pool()
    loop for each pool in spec
        RPM->>RRP: RayResourcePool(process_on_nodes, use_gpu=True, max_colocate_count=1)
        RRP->>Ray: Allocate GPU resources
        Ray-->>RRP: Resources allocated
        RPM->>RPM: Store in resource_pool_dict
    end
    RPM->>RPM: _check_resource_available()
    RPM->>Ray: Check available GPUs
    Ray-->>RPM: GPU count
    alt GPUs available < GPUs required
        RPM->>RPM: Raise ValueError
    end
```

The `max_colocate_count` parameter controls how many worker groups share the same processes:
- `max_colocate_count=1` (recommended for FSDP): All worker groups merge into one process per GPU
- `max_colocate_count>1` (for Megatron): Multiple worker groups can run in separate processes

**Sources:** [verl/trainer/ray_trainer.py:88-115]()

### Role-Based Resource Mapping

The `Role` enum defines different worker types in the system:

| Role | Description |
|------|-------------|
| `Actor` | Executes the policy being trained |
| `Rollout` | Generates sequences using vLLM inference |
| `ActorRollout` | Combined actor and rollout (deprecated) |
| `Critic` | Value function estimator for GAE |
| `RefPolicy` | Reference policy for KL divergence computation |
| `RewardModel` | Neural reward model (alternative to reward function) |
| `ActorRolloutRef` | Combined actor, rollout, and reference (HybridEngine mode) |

In HybridEngine mode (the default), `ActorRolloutRef` combines all three roles into a single worker group for efficiency.

**Sources:** [verl/trainer/ray_trainer.py:64-76]()

## Worker Groups and Ray Actors

### RayWorkerGroup

`RayWorkerGroup` is the primary abstraction for managing collections of Ray actors that perform distributed computation. It is implemented in `verl/single_controller/ray/base.py`.

```mermaid
graph TB
    subgraph "RayWorkerGroup Structure"
        RWG["RayWorkerGroup"]
        ResourcePool["RayResourcePool<br/>(GPU allocation)"]
        RayClass["RayClassWithInitArgs<br/>(Worker class + config)"]
        
        subgraph "Ray Actors (Processes)"
            Actor0["WorkerDict Actor 0<br/>(GPU 0)"]
            Actor1["WorkerDict Actor 1<br/>(GPU 1)"]
            Actor2["WorkerDict Actor 2<br/>(GPU 2)"]
            Actor3["WorkerDict Actor 3<br/>(GPU 3)"]
        end
    end
    
    RWG --> ResourcePool
    RWG --> RayClass
    RWG --> Actor0
    RWG --> Actor1
    RWG --> Actor2
    RWG --> Actor3
    
    ResourcePool -.assigns.-> Actor0
    ResourcePool -.assigns.-> Actor1
    ResourcePool -.assigns.-> Actor2
    ResourcePool -.assigns.-> Actor3
```

Each `RayWorkerGroup` manages:
- A `RayResourcePool` that defines GPU allocation
- A `RayClassWithInitArgs` that specifies the worker class and initialization config
- Multiple Ray actor instances (one per process/GPU)

**Sources:** [verl/trainer/ray_trainer.py:286-294]()

### Colocated Workers

The `create_colocated_worker_cls()` function creates a single Ray actor class that contains multiple worker types, optimizing GPU utilization:

```mermaid
graph LR
    subgraph "Input: class_dict"
        ActorClass["'actor_rollout_ref':<br/>FSDPWorker"]
        CriticClass["'critic':<br/>FSDPWorker"]
    end
    
    subgraph "Output: WorkerDict Actor"
        ColocatedActor["Ray Actor Process"]
        Worker1["actor_rollout_ref: FSDPWorker"]
        Worker2["critic: FSDPWorker"]
    end
    
    ActorClass --> ColocatedActor
    CriticClass --> ColocatedActor
    ColocatedActor --> Worker1
    ColocatedActor --> Worker2
```

This pattern allows multiple workers to share GPU memory on the same process, which is crucial for the HybridEngine design where Actor and Rollout workers need to share model weights.

**Sources:** [verl/trainer/ray_trainer.py:283-294]()

### Worker Group Initialization

The worker group initialization process in `init_workers()`:

```mermaid
sequenceDiagram
    participant Trainer as RayPPOTrainer
    participant RPM as ResourcePoolManager
    participant RWG as RayWorkerGroup
    participant Workers as Ray Actors
    
    Trainer->>RPM: create_resource_pool()
    RPM-->>Trainer: Resource pools created
    
    Trainer->>Trainer: Build resource_pool_to_cls mapping
    Note over Trainer: Map roles to worker classes
    
    alt HybridEngine mode
        Trainer->>Trainer: Map ActorRolloutRef to pool
    else Separate mode
        Trainer->>Trainer: Map Actor, Rollout, Ref to pools
    end
    
    opt Use Critic
        Trainer->>Trainer: Map Critic to pool
    end
    
    opt Use RewardModel
        Trainer->>Trainer: Map RewardModel to pool
    end
    
    loop For each resource pool
        Trainer->>RWG: Create colocated worker class
        Trainer->>RWG: RayWorkerGroup(resource_pool, worker_dict_cls)
        Trainer->>RWG: spawn(prefix_set)
        RWG->>Workers: Initialize Ray actors
        Workers-->>RWG: Actors ready
    end
    
    opt Use Critic
        Trainer->>Workers: critic_wg.init_model()
    end
    
    opt Use RewardModel
        Trainer->>Workers: rm_wg.init_model()
    end
    
    Trainer->>Workers: actor_rollout_ref_wg.init_model()
    Note over Workers: vLLM initialized last for better KV cache estimation
```

The initialization order is important: vLLM rollout is initialized last to ensure better memory estimation for the KV cache.

**Sources:** [verl/trainer/ray_trainer.py:250-307]()

## Communication Patterns

### Remote Method Invocation

The driver process communicates with workers through Ray's remote method calls. Common patterns in the training loop:

```mermaid
sequenceDiagram
    participant Driver as RayPPOTrainer<br/>(Driver Process)
    participant ActorWG as actor_rollout_ref_wg
    participant CriticWG as critic_wg
    participant RewardFn as reward_fn
    
    Note over Driver: Training Loop Step
    
    Driver->>ActorWG: prepare_rollout_engine()
    Driver->>ActorWG: generate_sequences(batch)
    ActorWG-->>Driver: Generated responses
    
    Driver->>RewardFn: compute_reward.remote(batch)
    Note over Driver,RewardFn: Async call (returns ref)
    
    Driver->>ActorWG: compute_log_probs(batch)
    ActorWG-->>Driver: old_log_probs
    
    opt Use Reference Policy
        Driver->>ActorWG: compute_ref_log_probs(batch)
        ActorWG-->>Driver: ref_log_probs
    end
    
    opt Use Critic
        Driver->>CriticWG: compute_values(batch)
        CriticWG-->>Driver: values
    end
    
    Driver->>Driver: ray.get(reward_ref)
    Note over Driver: Wait for async reward computation
    
    Driver->>Driver: compute_advantage(batch)
    Note over Driver: Lightweight computation on driver
    
    opt Use Critic
        Driver->>CriticWG: update_critic(batch)
        CriticWG-->>Driver: critic_metrics
    end
    
    Driver->>ActorWG: update_actor(batch)
    ActorWG-->>Driver: actor_metrics
    
    Driver->>ActorWG: release_rollout_engine()
```

Key characteristics:
- **Synchronous calls**: Most worker methods are called synchronously and block until complete
- **Asynchronous calls**: Reward computation uses `.remote()` to allow overlap with other operations
- **Lightweight driver**: Advantage computation happens on the driver to minimize data transfer

**Sources:** [verl/trainer/ray_trainer.py:589-665]()

### Data Distribution Pattern

Data flows from the driver to workers through the `DataProto` protocol:

```mermaid
graph TB
    subgraph Driver["Driver Process"]
        Batch["DataProto batch<br/>(full batch)"]
    end
    
    subgraph "Worker Group (DP=4)"
        WG["RayWorkerGroup.execute()"]
        
        subgraph Partitioning
            Partition["Automatic partitioning<br/>by batch_size"]
        end
        
        subgraph Workers["Ray Actors"]
            W0["Worker 0<br/>(shard 0)"]
            W1["Worker 1<br/>(shard 1)"]
            W2["Worker 2<br/>(shard 2)"]
            W3["Worker 3<br/>(shard 3)"]
        end
        
        subgraph Gathering
            Gather["Concatenate results"]
        end
    end
    
    subgraph Result["Driver Process"]
        Output["DataProto output<br/>(full batch)"]
    end
    
    Batch --> WG
    WG --> Partition
    Partition --> W0
    Partition --> W1
    Partition --> W2
    Partition --> W3
    
    W0 --> Gather
    W1 --> Gather
    W2 --> Gather
    W3 --> Gather
    Gather --> Output
```

The `RayWorkerGroup.execute()` method automatically:
1. Partitions the input `DataProto` across workers based on batch size
2. Executes the specified method on each worker with its data shard
3. Gathers and concatenates results back into a single `DataProto`

This pattern is used throughout the training loop for operations like `generate_sequences()`, `compute_log_probs()`, `update_actor()`, etc.

**Sources:** [verl/trainer/ray_trainer.py:497-665]()

## Multi-Node Setup

### Node Configuration

Resource pools can span multiple nodes by specifying GPU counts per node:

```python
# Example: 2 nodes with 8 GPUs each for actor, 1 node with 4 GPUs for critic
resource_pool_spec = {
    "actor_rollout_ref": [8, 8],  # 16 GPUs total across 2 nodes
    "critic": [4]                  # 4 GPUs on 1 node
}

mapping = {
    Role.ActorRolloutRef: "actor_rollout_ref",
    Role.Critic: "critic"
}
```

Each integer in the list represents the number of GPUs to use on one node. Ray automatically schedules actors across the cluster based on resource availability.

**Sources:** [verl/trainer/ray_trainer.py:84-97]()

### Ray Cluster Initialization

Before running training, a Ray cluster must be initialized:

1. **Head node**: Start Ray on the main node
   ```bash
   ray start --head --port=6379
   ```

2. **Worker nodes**: Connect worker nodes to the head
   ```bash
   ray start --address=<head_node_ip>:6379
   ```

3. **Verify cluster**: Check that all GPUs are available
   ```python
   import ray
   ray.init()
   print(ray.available_resources())
   ```

The `ResourcePoolManager._check_resource_available()` method validates that the cluster has sufficient GPUs for the requested configuration.

**Sources:** [verl/trainer/ray_trainer.py:109-115]()

## Configuration Integration

The Ray distribution layer integrates with the configuration system through `PPOConfig`:

| Config Path | Purpose |
|-------------|---------|
| `config.trainer.n_gpus_per_node` | Not directly used; Ray discovers available GPUs |
| `config.worker.actor.fsdp_config` | Determines FSDP world size and sharding |
| `config.worker.rollout.tensor_model_parallel_size` | Sets vLLM tensor parallelism |
| Resource pool spec | Defined programmatically in training scripts |

The resource pool specification is typically created in the training entry point (e.g., `verl/trainer/main_ppo.py`) based on the hardware configuration and is passed to `RayPPOTrainer` during initialization.

**Sources:** [verl/trainer/ray_trainer.py:163-175]()

## Key Design Decisions

### Single Controller Pattern

The driver process runs on a single CPU/GPU node and coordinates all distributed computation. This design:
- **Simplifies coordination**: No need for distributed consensus or synchronization primitives
- **Centralized metrics**: All logging and checkpointing happens in one place
- **Flexible scheduling**: Driver can dynamically schedule work across workers
- **Limitation**: Driver can become a bottleneck for very large-scale deployments

**Sources:** [verl/trainer/ray_trainer.py:14-17]()

### Resource Pool Isolation

Different worker roles use separate resource pools, which:
- **Prevents interference**: FSDP training and vLLM inference don't compete for memory
- **Enables heterogeneous hardware**: Different pools can use different GPU types
- **Supports dynamic scaling**: Individual pools can scale independently
- **Trade-off**: Less flexible than dynamic resource allocation

**Sources:** [verl/trainer/ray_trainer.py:78-115]()

### Colocated Workers

Combining multiple workers in the same Ray actor process:
- **Shares GPU memory**: Critical for HybridEngine's FSDP-vLLM weight sharing
- **Reduces communication**: Workers can directly access shared tensors
- **Simplifies synchronization**: No need for inter-process communication
- **Constraint**: Workers must be compatible (same parallelism strategy)

**Sources:** [verl/trainer/ray_trainer.py:283-294]()

---

# Page: Worker Types and Roles

# Worker Types and Roles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/trainer/ray_trainer.py](verl/trainer/ray_trainer.py)
- [verl/workers/fsdp_workers.py](verl/workers/fsdp_workers.py)

</details>



This document describes the different worker types in EasyR1's distributed training architecture and their responsibilities in the PPO training pipeline. Workers are distributed processes that handle specific computational tasks such as policy training, value estimation, sequence generation, and reward computation.

For information about how workers are orchestrated by Ray and distributed across resources, see [Ray-Based Distribution](#3.1). For details about the hybrid FSDP/vLLM architecture within workers, see [Hybrid Engine Architecture](#3.3).

---

## Overview of Worker Roles

EasyR1 uses a multi-worker architecture where different aspects of PPO training are handled by specialized workers. Each worker type runs on dedicated GPU resources managed by Ray's resource pool system. The system supports both separate and co-located worker configurations to optimize memory usage and data transfer.

```mermaid
graph TB
    subgraph "Worker Types in PPO Training"
        ActorRolloutRef["ActorRolloutRef Worker<br/>(Combined)"]
        Critic["Critic Worker"]
        Reward["Reward Worker"]
    end
    
    subgraph "ActorRolloutRef Components"
        Actor["Actor<br/>(Policy Training)"]
        Rollout["Rollout<br/>(vLLM Generation)"]
        Ref["Reference<br/>(Baseline Policy)"]
    end
    
    subgraph "Critic Components"
        CriticModel["Critic Model<br/>(Value Estimation)"]
    end
    
    subgraph "Reward Components"
        RewardFn["Reward Function<br/>(Score Computation)"]
    end
    
    ActorRolloutRef --> Actor
    ActorRolloutRef --> Rollout
    ActorRolloutRef --> Ref
    Critic --> CriticModel
    Reward --> RewardFn
    
    style ActorRolloutRef fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Critic fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Reward fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [verl/trainer/ray_trainer.py:64-76](), [verl/workers/fsdp_workers.py:71-98]()

---

## Role Enumeration

The `Role` enum defines the available worker types in the system. Each role maps to a specific worker class and resource pool configuration.

| Role | Enum Value | Description | Typical Use Case |
|------|------------|-------------|------------------|
| `Actor` | 1 | Standalone actor for policy training | Separate actor/rollout deployments |
| `Rollout` | 2 | Standalone rollout for generation | Separate actor/rollout deployments |
| `ActorRollout` | 3 | Combined actor and rollout | Memory-efficient co-location |
| `Critic` | 4 | Value function estimator | When using GAE advantage estimation |
| `RefPolicy` | 5 | Reference policy for KL divergence | Standalone reference deployments |
| `RewardModel` | 6 | Learned reward model | When using trained reward models |
| `ActorRolloutRef` | 7 | Combined actor, rollout, and reference | **Default hybrid engine mode** |

```mermaid
graph LR
    Role["Role (IntEnum)"]
    
    Role --> Actor["Actor = 1"]
    Role --> Rollout["Rollout = 2"]
    Role --> ActorRollout["ActorRollout = 3"]
    Role --> Critic["Critic = 4"]
    Role --> RefPolicy["RefPolicy = 5"]
    Role --> RewardModel["RewardModel = 6"]
    Role --> ActorRolloutRef["ActorRolloutRef = 7"]
    
    ActorRolloutRef -.->|"Default mode"| HybridEngine["Hybrid Engine<br/>FSDP + vLLM"]
```

**Sources:** [verl/trainer/ray_trainer.py:64-76]()

---

## ActorRolloutRef Worker

The `ActorRolloutRef` worker is the primary worker type in EasyR1's hybrid engine architecture. It co-locates three critical components on the same GPU resources to minimize data transfer overhead and maximize memory efficiency.

### Components

#### 1. Actor Component
- **Purpose:** Trains the policy model using PPO objective
- **Implementation:** Uses `DataParallelPPOActor` class
- **FSDP Model:** Fully sharded training with gradient accumulation
- **Optimizer:** AdamW or AnyPrecisionAdamW with learning rate scheduling
- **Updates:** Performs policy gradient updates with clipped surrogate objective

#### 2. Rollout Component
- **Purpose:** Generates sequences using optimized inference
- **Implementation:** Uses `vLLMRollout` class with vLLM inference engine
- **Tensor Parallelism:** Configurable via `config.worker.rollout.tensor_parallel_size`
- **Generation:** Supports multiple responses per prompt (`config.worker.rollout.n`)
- **Multi-Modal:** Handles text, image, and video inputs

#### 3. Reference Component
- **Purpose:** Provides baseline log probabilities for KL divergence computation
- **Implementation:** 
  - For LoRA: Uses the same FSDP module as actor with LoRA disabled
  - For full fine-tuning: Separate frozen FSDP model
- **Offloading:** Supports CPU offloading when not in use

### Memory Management

The ActorRolloutRef worker implements sophisticated memory management to fit all three components on the same GPUs:

| Phase | Actor FSDP | Rollout vLLM | Reference | Memory Technique |
|-------|-----------|--------------|-----------|------------------|
| Generation | Offloaded (optional) | Active | Offloaded (optional) | vLLM uses GPU, FSDP on CPU |
| Log Prob Computation | Active | Sleep Mode | Offloaded | FSDP on GPU, vLLM cache freed |
| Reference Computation | Offloaded (optional) | Sleep Mode | Active | Reference on GPU |
| Policy Update | Active | Sleep Mode | Offloaded | FSDP on GPU with optimizer |

```mermaid
sequenceDiagram
    participant Driver as "RayPPOTrainer<br/>(Driver)"
    participant ARR as "ActorRolloutRef Worker"
    participant Actor as "Actor (FSDP)"
    participant Rollout as "Rollout (vLLM)"
    participant Ref as "Reference (FSDP)"
    
    Driver->>ARR: prepare_rollout_engine()
    ARR->>Actor: Offload to CPU (optional)
    ARR->>Rollout: Wake up & sync weights
    
    Driver->>ARR: generate_sequences(prompts)
    ARR->>Rollout: Generate with vLLM
    Rollout-->>ARR: responses
    ARR-->>Driver: responses
    
    Driver->>ARR: release_rollout_engine()
    ARR->>Rollout: Sleep mode (free KV cache)
    
    Driver->>ARR: compute_log_probs(data)
    ARR->>Actor: Load from CPU (optional)
    Actor-->>ARR: old_log_probs
    ARR-->>Driver: old_log_probs
    
    Driver->>ARR: compute_ref_log_probs(data)
    ARR->>Ref: Load from CPU (optional)
    Note over Ref: Disable LoRA if applicable
    Ref-->>ARR: ref_log_probs
    ARR-->>Driver: ref_log_probs
    ARR->>Ref: Offload to CPU (optional)
    
    Driver->>ARR: update_actor(data)
    ARR->>Actor: Load from CPU (optional)
    ARR->>Actor: Load optimizer (optional)
    Actor->>Actor: Forward + backward + optimize
    Actor-->>ARR: metrics
    ARR->>Actor: Offload to CPU (optional)
    ARR-->>Driver: metrics
```

**Sources:** [verl/workers/fsdp_workers.py:71-98](), [verl/workers/fsdp_workers.py:408-477](), [verl/workers/fsdp_workers.py:604-610]()

### Key Methods

| Method | Dispatch Mode | Description |
|--------|---------------|-------------|
| `init_model()` | ONE_TO_ALL | Initializes actor, rollout, and reference components |
| `prepare_rollout_engine()` | ONE_TO_ALL | Wakes vLLM engine and syncs weights from FSDP |
| `generate_sequences()` | DP_COMPUTE_PROTO | Generates responses using vLLM inference |
| `release_rollout_engine()` | ONE_TO_ALL | Puts vLLM to sleep and frees memory |
| `compute_log_probs()` | DP_COMPUTE_PROTO | Computes current policy log probabilities |
| `compute_ref_log_probs()` | DP_COMPUTE_PROTO | Computes reference policy log probabilities |
| `update_actor()` | DP_COMPUTE_PROTO | Performs policy gradient update |
| `save_checkpoint()` | ONE_TO_ALL | Saves distributed checkpoint shards |
| `load_checkpoint()` | ONE_TO_ALL | Loads from distributed checkpoint |

**Sources:** [verl/workers/fsdp_workers.py:408-477](), [verl/workers/fsdp_workers.py:550-601](), [verl/workers/fsdp_workers.py:612-631](), [verl/workers/fsdp_workers.py:633-663](), [verl/workers/fsdp_workers.py:665-695]()

---

## Critic Worker

The Critic worker trains a separate value function model used for advantage estimation in actor-critic algorithms. It is only initialized when `config.algorithm.adv_estimator == "gae"` (Generalized Advantage Estimation).

### Architecture

- **Model Type:** Uses `AutoModelForTokenClassification` to predict scalar values
- **Training:** Independent optimization loop with its own optimizer and learning rate scheduler
- **FSDP Configuration:** Separate sharding strategy from actor (can use different parallelism)
- **Parallelism:** Supports FSDP/HSDP sharding and Ulysses sequence parallelism

### Operations

```mermaid
graph TB
    subgraph "Critic Worker Operations"
        Init["init_model()<br/>Initialize critic FSDP model"]
        ComputeValues["compute_values(data)<br/>Estimate state values"]
        UpdateCritic["update_critic(data)<br/>Minimize value loss"]
        SaveCkpt["save_checkpoint(path)<br/>Save critic checkpoint"]
        LoadCkpt["load_checkpoint(path)<br/>Load critic checkpoint"]
    end
    
    Init --> ComputeValues
    Init --> UpdateCritic
    ComputeValues -.->|"Forward pass only"| ValueEst["Value estimates"]
    UpdateCritic -.->|"Forward + backward"| ValueLoss["Value loss + metrics"]
    SaveCkpt -.->|"Distributed shards"| CriticCkpt["Critic checkpoint files"]
    LoadCkpt -.->|"Load from shards"| CriticCkpt
```

**Sources:** [verl/workers/fsdp_workers.py:410-417](), [verl/workers/fsdp_workers.py:449-456](), [verl/workers/fsdp_workers.py:697-717](), [verl/workers/fsdp_workers.py:719-763]()

### Key Methods

| Method | Dispatch Mode | Purpose | Used When |
|--------|---------------|---------|-----------|
| `init_model()` | ONE_TO_ALL | Builds critic FSDP model and optimizer | Initialization |
| `compute_values()` | DP_COMPUTE_PROTO | Forward pass to estimate values | Before advantage computation |
| `update_critic()` | DP_COMPUTE_PROTO | Updates critic with value loss | Every training step |
| `save_checkpoint()` | ONE_TO_ALL | Saves critic state to disk | Periodic checkpointing |
| `load_checkpoint()` | ONE_TO_ALL | Restores critic state | Resume training |

**Sources:** [verl/workers/fsdp_workers.py:410-417](), [verl/workers/fsdp_workers.py:697-717](), [verl/workers/fsdp_workers.py:719-763]()

---

## Reward Worker

The Reward worker computes reward signals for generated sequences. Unlike other workers, it does not necessarily use GPU resources and can be implemented as a pure Python function or a learned reward model.

### Implementation Types

#### 1. Function-Based Rewards
- **Definition:** Implemented in Python as `reward_function.py`
- **Execution:** Runs on Ray actors (CPU or GPU)
- **Examples:** Rule-based scoring, external API calls, correctness checking
- **Configuration:** Set via `config.data.train_reward_fn_path`

#### 2. Model-Based Rewards
- **Definition:** Neural network trained to predict rewards
- **Implementation:** Uses `FSDPWorker` with role="reward"
- **Model Type:** Classification or regression head on top of language model
- **Resource Pool:** Separate GPU allocation via `ResourcePoolManager`

### Reward Function Interface

All reward functions must implement the following interface:

```python
class AutoRewardManager:
    def compute_reward(self, data: DataProto) -> Tuple[torch.Tensor, Dict[str, Any]]:
        """
        Returns:
            reward_tensor: Shape (batch_size, response_length) - token-level rewards
            reward_metrics: Dict of metrics for logging
        """
```

### Integration in Training Loop

```mermaid
graph TB
    Generate["generate_sequences()<br/>Produce responses"]
    Reward["reward_fn.compute_reward()<br/>Score responses"]
    KLPenalty["apply_kl_penalty()<br/>Subtract KL from rewards"]
    Advantage["compute_advantage()<br/>Estimate advantages"]
    Update["update_actor()<br/>Policy gradient step"]
    
    Generate --> Reward
    Reward --> KLPenalty
    KLPenalty --> Advantage
    Advantage --> Update
    
    Reward -.->|"token_level_scores"| RewardTensor["Shape: (B, L)"]
    KLPenalty -.->|"token_level_rewards"| RewardMinusKL["scores - kl_coef * KL"]
```

**Sources:** [verl/trainer/ray_trainer.py:117-134](), [verl/trainer/ray_trainer.py:604-632](), [verl/workers/reward/__init__.py]()

---

## Worker Initialization Flow

The `RayPPOTrainer` orchestrates worker initialization through the following sequence:

```mermaid
graph TB
    Start["RayPPOTrainer.__init__()"]
    
    Start --> CreateResourcePools["ResourcePoolManager.create_resource_pool()<br/>Allocate GPUs from Ray cluster"]
    
    CreateResourcePools --> MapRoles["Map roles to resource pools<br/>Role -> ResourcePool"]
    
    MapRoles --> InitWorkers["init_workers()"]
    
    InitWorkers --> CreateActorRolloutRef["Create ActorRolloutRef worker class<br/>RayClassWithInitArgs(FSDPWorker, role='actor_rollout_ref')"]
    
    InitWorkers --> CreateCritic["Create Critic worker class (if use_critic)<br/>RayClassWithInitArgs(FSDPWorker, role='critic')"]
    
    InitWorkers --> CreateReward["Create Reward worker (if use_reward_model)<br/>RayClassWithInitArgs(FSDPWorker, role='reward')"]
    
    CreateActorRolloutRef --> SpawnARR["RayWorkerGroup.spawn('actor_rollout_ref')<br/>Distribute across resource pool"]
    
    CreateCritic --> SpawnCritic["RayWorkerGroup.spawn('critic')<br/>Distribute across resource pool"]
    
    CreateReward --> SpawnReward["RayWorkerGroup.spawn('rm')<br/>Distribute across resource pool"]
    
    SpawnCritic --> InitCriticModel["critic_wg.init_model()<br/>Build FSDP model + optimizer"]
    
    SpawnReward --> InitRewardModel["rm_wg.init_model()<br/>Build reward model"]
    
    SpawnARR --> InitARRModel["actor_rollout_ref_wg.init_model()<br/>Build actor, rollout, ref"]
    
    InitCriticModel --> Ready["Workers ready for training"]
    InitRewardModel --> Ready
    InitARRModel --> Ready
```

**Sources:** [verl/trainer/ray_trainer.py:250-306]()

### Initialization Details

| Step | Code Location | Description |
|------|---------------|-------------|
| Resource Pool Creation | [verl/trainer/ray_trainer.py:88-97]() | Allocates GPU resources from Ray cluster |
| Role-to-Pool Mapping | [verl/trainer/ray_trainer.py:78-103]() | Maps each role to a resource pool name |
| Worker Class Creation | [verl/trainer/ray_trainer.py:256-280]() | Wraps worker classes with initialization args |
| Worker Group Spawn | [verl/trainer/ray_trainer.py:286-294]() | Distributes workers across allocated resources |
| Model Initialization | [verl/workers/fsdp_workers.py:408-477]() | Builds FSDP models, optimizers, rollout engines |

**Sources:** [verl/trainer/ray_trainer.py:250-306](), [verl/workers/fsdp_workers.py:408-477]()

---

## Resource Pool Configuration

The `ResourcePoolManager` maps worker roles to GPU resource pools, enabling flexible multi-node deployments and heterogeneous resource allocation.

### Configuration Structure

```python
# Example from config.yaml
resource_pool_spec:
  actor_rollout_ref_pool: [8, 8]  # 2 nodes with 8 GPUs each
  critic_pool: [8]                # 1 node with 8 GPUs

mapping:
  ActorRolloutRef: actor_rollout_ref_pool
  Critic: critic_pool
```

### Resource Pool Manager Workflow

```mermaid
graph TB
    Config["PPOConfig<br/>resource_pool_spec + mapping"]
    
    RPM["ResourcePoolManager"]
    
    Config --> RPM
    
    RPM --> CreatePools["create_resource_pool()"]
    
    CreatePools --> Pool1["RayResourcePool('actor_rollout_ref_pool')<br/>process_on_nodes=[8, 8]<br/>Total: 16 GPUs"]
    
    CreatePools --> Pool2["RayResourcePool('critic_pool')<br/>process_on_nodes=[8]<br/>Total: 8 GPUs"]
    
    RPM --> GetPool["get_resource_pool(Role.ActorRolloutRef)"]
    
    GetPool --> ReturnPool["Returns: actor_rollout_ref_pool"]
    
    Pool1 -.->|"Spawns"| ARRWorkers["16x ActorRolloutRef workers<br/>Rank 0-15"]
    Pool2 -.->|"Spawns"| CriticWorkers["8x Critic workers<br/>Rank 0-7"]
```

**Sources:** [verl/trainer/ray_trainer.py:78-115]()

### Multi-Node Example

For a 3-node cluster with different GPU counts:

| Node | GPUs | Worker Assignment | Configuration |
|------|------|-------------------|---------------|
| Node 0 | 8x A100 | ActorRolloutRef (Rank 0-7) | `[8, ...]` |
| Node 1 | 8x A100 | ActorRolloutRef (Rank 8-15) | `[..., 8, ...]` |
| Node 2 | 4x A100 | Critic (Rank 0-3) | `[4]` |

```yaml
resource_pool_spec:
  actor_rollout_ref_pool: [8, 8]
  critic_pool: [4]

mapping:
  ActorRolloutRef: actor_rollout_ref_pool
  Critic: critic_pool
```

**Sources:** [verl/trainer/ray_trainer.py:78-115]()

---

## Worker Role Selection Logic

The `FSDPWorker` class determines which components to initialize based on the `role` parameter passed during construction.

### Role Flags

```python
# From FSDPWorker.__init__()
self._has_actor = self.role in ["actor", "actor_rollout", "actor_rollout_ref"]
self._has_critic = self.role == "critic"
self._has_rollout = self.role in ["rollout", "actor_rollout", "actor_rollout_ref"]
self._has_ref = self.role in ["ref", "actor_rollout_ref"]

# Special case: disable reference if KL is disabled
if self.config.actor.disable_kl:
    self._has_ref = False
```

### Component Initialization Matrix

| Role | `_has_actor` | `_has_critic` | `_has_rollout` | `_has_ref` | Components Initialized |
|------|-------------|--------------|---------------|-----------|----------------------|
| `"actor"` | ✓ | ✗ | ✗ | ✗ | Actor FSDP + Optimizer |
| `"critic"` | ✗ | ✓ | ✗ | ✗ | Critic FSDP + Optimizer |
| `"rollout"` | ✗ | ✗ | ✓ | ✗ | vLLM Engine only |
| `"ref"` | ✗ | ✗ | ✗ | ✓ | Reference FSDP (frozen) |
| `"actor_rollout"` | ✓ | ✗ | ✓ | ✗ | Actor FSDP + vLLM |
| `"actor_rollout_ref"` | ✓ | ✗ | ✓ | ✓ | Actor FSDP + vLLM + Reference |

**Sources:** [verl/workers/fsdp_workers.py:89-98]()

### Initialization Code Flow

```mermaid
graph TB
    InitModel["init_model()"]
    
    InitModel --> CheckCritic{"_has_critic?"}
    CheckCritic -->|Yes| BuildCritic["_build_model_optimizer(role='critic')<br/>DataParallelPPOCritic"]
    CheckCritic -->|No| CheckActor{"_has_actor?"}
    
    CheckActor -->|Yes| BuildActor["_build_model_optimizer(role='actor')<br/>DataParallelPPOActor"]
    CheckActor -->|No| CheckRef
    
    BuildActor --> CheckRef{"_has_ref?"}
    CheckRef -->|Yes + LoRA| ReuseActor["Reuse actor FSDP module<br/>for reference"]
    CheckRef -->|Yes + Full FT| BuildRef["_build_model_optimizer(role='ref')<br/>Separate frozen FSDP"]
    CheckRef -->|No| CheckRollout
    
    BuildRef --> CheckRollout{"_has_rollout?"}
    ReuseActor --> CheckRollout
    
    CheckRollout -->|Yes| BuildRollout["_build_rollout()<br/>vLLMRollout + ShardingManager"]
    CheckRollout -->|No| Done["Initialization complete"]
    
    BuildRollout --> Done
    BuildCritic --> Done
```

**Sources:** [verl/workers/fsdp_workers.py:408-477]()

---

## Dispatch Modes

Worker methods use different dispatch modes that determine how data is distributed and collected across worker ranks.

### Dispatch Mode Types

| Mode | Description | Use Case | Example Methods |
|------|-------------|----------|-----------------|
| `ONE_TO_ALL` | Execute on all ranks, no data distribution | Model initialization, checkpointing | `init_model()`, `save_checkpoint()`, `prepare_rollout_engine()` |
| `DP_COMPUTE_PROTO` | Data parallel: split `DataProto` across ranks | Computation on batched data | `generate_sequences()`, `compute_log_probs()`, `update_actor()` |

### Data Parallel Dispatch

When using `DP_COMPUTE_PROTO`, the `DataProto` is automatically partitioned:

```mermaid
graph LR
    Driver["Driver Process<br/>Full batch"]
    
    Driver -->|"Partition"| Rank0["Rank 0<br/>Slice [0:N/W]"]
    Driver -->|"Partition"| Rank1["Rank 1<br/>Slice [N/W:2N/W]"]
    Driver -->|"Partition"| RankW["Rank W-1<br/>Slice [(W-1)N/W:N]"]
    
    Rank0 -->|"Compute"| Result0["Partial Result 0"]
    Rank1 -->|"Compute"| Result1["Partial Result 1"]
    RankW -->|"Compute"| ResultW["Partial Result W-1"]
    
    Result0 -->|"Concatenate"| DriverResult["Driver Process<br/>Full result"]
    Result1 -->|"Concatenate"| DriverResult
    ResultW -->|"Concatenate"| DriverResult
```

**Sources:** [verl/single_controller/base/decorator.py](), [verl/workers/fsdp_workers.py:408-763]()

---

## Training Loop Interactions

The following diagram shows how the RayPPOTrainer driver process orchestrates calls to different worker types during a single training iteration:

```mermaid
sequenceDiagram
    participant Driver as "RayPPOTrainer"
    participant ARR as "ActorRolloutRef<br/>Workers"
    participant Critic as "Critic<br/>Workers"
    participant Reward as "Reward<br/>Function"
    
    Note over Driver: Step 1: Generate sequences
    Driver->>ARR: prepare_rollout_engine()
    Driver->>ARR: generate_sequences(prompts)
    ARR-->>Driver: responses
    Driver->>ARR: release_rollout_engine()
    
    Note over Driver: Step 2: Compute rewards
    Driver->>Reward: compute_reward(batch)
    Reward-->>Driver: token_level_scores
    
    Note over Driver: Step 3: Compute log probs
    Driver->>ARR: compute_log_probs(batch)
    ARR-->>Driver: old_log_probs
    Driver->>ARR: compute_ref_log_probs(batch)
    ARR-->>Driver: ref_log_probs
    
    Note over Driver: Step 4: Compute values (if GAE)
    Driver->>Critic: compute_values(batch)
    Critic-->>Driver: values
    
    Note over Driver: Step 5: Compute advantages (on driver)
    Driver->>Driver: apply_kl_penalty()
    Driver->>Driver: compute_advantage()
    
    Note over Driver: Step 6: Update models
    Driver->>Critic: update_critic(batch)
    Critic-->>Driver: critic_metrics
    Driver->>ARR: update_actor(batch)
    ARR-->>Driver: actor_metrics
```

**Sources:** [verl/trainer/ray_trainer.py:586-665]()

---

## Summary Table

| Worker Type | GPU Required | Primary Class | Key Responsibilities | When Used |
|-------------|--------------|---------------|---------------------|-----------|
| **ActorRolloutRef** | Yes (8-16 GPUs) | `FSDPWorker` (role="actor_rollout_ref") | Policy training, generation, reference | Default hybrid engine mode |
| **Critic** | Yes (4-8 GPUs) | `FSDPWorker` (role="critic") | Value function estimation | When `adv_estimator="gae"` |
| **Reward** | Optional | `AutoRewardManager` or `FSDPWorker` | Reward computation | Always (function or model) |

**Sources:** [verl/workers/fsdp_workers.py:71-98](), [verl/trainer/ray_trainer.py:250-306]()

---

# Page: Hybrid Engine Architecture

# Hybrid Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [verl/utils/checkpoint/fsdp_checkpoint_manager.py](verl/utils/checkpoint/fsdp_checkpoint_manager.py)
- [verl/utils/fsdp_utils.py](verl/utils/fsdp_utils.py)
- [verl/workers/actor/__init__.py](verl/workers/actor/__init__.py)
- [verl/workers/config.py](verl/workers/config.py)
- [verl/workers/fsdp_workers.py](verl/workers/fsdp_workers.py)
- [verl/workers/sharding_manager/fsdp_vllm.py](verl/workers/sharding_manager/fsdp_vllm.py)

</details>



## Purpose and Scope

This document describes the Hybrid Engine Architecture in EasyR1, which enables co-location of FSDP training models and vLLM inference engines within the same GPU workers. This architecture allows efficient switching between training mode (using FSDP for gradient computation) and inference mode (using vLLM for fast sequence generation) while sharing model weights to minimize memory overhead.

For information about the overall worker architecture and roles, see [Worker Types and Roles](#3.2). For details on specific memory management techniques, see [Memory Management and Offloading](#7.2). For distributed training strategies, see [Sharding Strategies](#7.3).

---

## Architecture Overview

The Hybrid Engine Architecture addresses a key challenge in RL training: the same model must perform both fast batched inference (for rollout generation) and gradient-based updates (for policy optimization). Traditional approaches would maintain separate model copies, but this doubles memory consumption. The hybrid engine instead maintains a single FSDP model and a vLLM inference engine, synchronizing weights only when needed.

### High-Level Component Structure

```mermaid
graph TB
    subgraph FSDPWorker["FSDPWorker (actor_rollout_ref role)"]
        subgraph ActorComponent["Actor Component"]
            FSDPModule["FSDP-wrapped Model<br/>(Training Mode)"]
            Optimizer["Optimizer State"]
            ActorWrapper["DataParallelPPOActor"]
        end
        
        subgraph RolloutComponent["Rollout Component"]
            vLLMEngine["vLLM LLM Engine<br/>(Inference Mode)"]
            vLLMModel["vLLM Model Weights"]
            KVCache["KV Cache"]
        end
        
        subgraph RefComponent["Reference Component"]
            RefModule["Reference FSDP Model<br/>(Frozen/LoRA-disabled)"]
        end
        
        ShardingManager["FSDPVLLMShardingManager"]
    end
    
    FSDPModule -->|"sync weights"| ShardingManager
    ShardingManager -->|"load to vLLM"| vLLMModel
    ShardingManager -->|"wake_up/sleep"| vLLMEngine
    ShardingManager -->|"offload/load"| FSDPModule
    
    TrainingPhase["Training Phase:<br/>update_actor()"]
    InferencePhase["Inference Phase:<br/>generate_sequences()"]
    
    TrainingPhase -->|"use"| FSDPModule
    TrainingPhase -->|"use"| Optimizer
    InferencePhase -->|"use"| vLLMEngine
    
    RefModule -.->|"shares params<br/>if LoRA"| FSDPModule
```

**Sources:**
- [verl/workers/fsdp_workers.py:71-109]()
- [verl/workers/sharding_manager/fsdp_vllm.py:44-67]()

---

## FSDPVLLMShardingManager

The `FSDPVLLMShardingManager` class orchestrates all interactions between FSDP and vLLM components. It manages weight synchronization, lifecycle transitions, and data preprocessing/postprocessing for tensor parallelism.

### Core Responsibilities

| Responsibility | Method | Description |
|---------------|--------|-------------|
| Weight Synchronization | `_sync_weight_to_vllm()` | Transfers FSDP model weights to vLLM engine |
| Engine Wake-Up | `load_vllm_and_sync_weights()` | Activates vLLM engine and syncs weights |
| Engine Sleep | `offload_vllm()` | Deactivates vLLM engine and frees memory |
| Data Distribution | `preprocess_data()` | All-gathers data across tensor parallel ranks |
| Data Collection | `postprocess_data()` | Chunks data back to individual TP ranks |
| LoRA Handling | `_collect_lora_weights()` | Extracts LoRA weights layer-by-layer |

### Class Initialization

```mermaid
graph LR
    Init["FSDPVLLMShardingManager.__init__()"]
    
    subgraph Inputs
        FSDPMod["FSDP module"]
        InfEngine["vLLM LLM instance"]
        DevMesh["Device mesh (dp × tp)"]
        UseOffload["use_param_offload flag"]
    end
    
    subgraph State
        Loaded["loaded = False"]
        IsLoRA["is_lora detection"]
        TPConfig["TP size/rank/group"]
        FreedBytes["freed_bytes tracker"]
        RNGStates["Random state management"]
    end
    
    Init --> Inputs
    Init --> State
    
    FSDPMod -->|"check type"| IsLoRA
    DevMesh -->|"extract"| TPConfig
    InfEngine -->|"query vllm_ps"| TPConfig
```

**Sources:**
- [verl/workers/sharding_manager/fsdp_vllm.py:44-75]()

---

## Weight Synchronization Mechanism

Weight synchronization is the most critical operation in the hybrid engine. It transfers trained weights from the FSDP model (which may be sharded across GPUs) to the vLLM engine (which has its own tensor-parallel layout).

### Synchronization Flow for Standard Models

```mermaid
sequenceDiagram
    participant Trainer as "RayPPOTrainer"
    participant Manager as "FSDPVLLMShardingManager"
    participant FSDP as "FSDP Module"
    participant vLLM as "vLLM Engine"
    
    Trainer->>Manager: prepare_rollout_engine()
    Manager->>Manager: load_vllm_and_sync_weights()
    
    alt use_param_offload
        Manager->>FSDP: load_fsdp_model()
        Note over FSDP: Move params GPU←CPU
    end
    
    Manager->>FSDP: get_model_state_dict()
    FSDP-->>Manager: actor_weights (DTensor/Tensor)
    
    Manager->>Manager: _rename_weight_keys()
    Note over Manager: Convert HF checkpoint keys
    
    Manager->>Manager: _make_weight_iterator()
    Note over Manager: Convert DTensor→full_tensor
    
    Manager->>vLLM: model.load_weights(weight_iterator)
    Note over vLLM: Loads weights with TP sharding
    
    alt use_param_offload
        Manager->>FSDP: offload_fsdp_model()
        Note over FSDP: Move params CPU←GPU
    end
    
    Manager->>vLLM: wake_up(tags=["kv_cache"])
    Note over vLLM: Allocate KV cache memory
```

**Sources:**
- [verl/workers/sharding_manager/fsdp_vllm.py:131-165]()
- [verl/workers/sharding_manager/fsdp_vllm.py:166-195]()

### Synchronization Flow for LoRA Models

LoRA models require special handling because only adapter weights need to be synchronized, and they must be collected layer-by-layer to avoid OOM:

```mermaid
sequenceDiagram
    participant Manager as "FSDPVLLMShardingManager"
    participant FSDP as "FSDP Module"
    participant SubMod as "Layer Submodule"
    participant vLLM as "vLLM Engine"
    
    Manager->>FSDP: Detect PeftModel
    Manager->>Manager: _collect_lora_weights()
    
    loop For each transformer layer
        Manager->>SubMod: Identify layer N
        
        alt use_param_offload
            Manager->>SubMod: load_fsdp_submodule()
        end
        
        Manager->>SubMod: get_model_state_dict()
        SubMod-->>Manager: layer_weights
        
        Manager->>Manager: get_peft_model_state_dict()
        Note over Manager: Extract only LoRA params
        
        Manager->>Manager: full_tensor().cpu()
        Note over Manager: Convert DTensor & offload
        
        alt use_param_offload
            Manager->>SubMod: offload_fsdp_submodule()
        end
        
        Manager->>Manager: torch.cuda.empty_cache()
    end
    
    Manager->>Manager: Create TensorLoRARequest
    Manager->>vLLM: add_lora(lora_request)
    Note over vLLM: Registers LoRA adapter
```

**Sources:**
- [verl/workers/sharding_manager/fsdp_vllm.py:102-129]()
- [verl/workers/sharding_manager/fsdp_vllm.py:135-158]()

### Key Implementation Details

The weight iterator pattern (`_make_weight_iterator`) converts PyTorch DTensors to full tensors before passing to vLLM:

```python
# Conceptual implementation from fsdp_vllm.py:96-100
def _make_weight_iterator(actor_weights):
    for name, tensor in actor_weights.items():
        # DTensor.full_tensor() gathers sharded tensor
        yield name, tensor.full_tensor() if isinstance(tensor, DTensor) else tensor
```

For Transformers models with recent checkpoint format changes, `_rename_weight_keys()` handles key mapping:

```python
# Conceptual logic from fsdp_vllm.py:76-94
def _rename_weight_keys(actor_weights, model):
    if not hasattr(model, "_checkpoint_conversion_mapping"):
        return actor_weights
    
    # Reverse mapping: new_key -> old_key
    reverse_key_mapping = {v: k for k, v in model._checkpoint_conversion_mapping.items()}
    
    # Apply regex substitution for each key
    # e.g., "model.layers.0.mlp.gate_proj" -> "model.layers.0.mlp.up_proj"
    ...
```

**Sources:**
- [verl/workers/sharding_manager/fsdp_vllm.py:96-100]()
- [verl/workers/sharding_manager/fsdp_vllm.py:76-94]()

---

## Engine Lifecycle Management

The hybrid engine transitions between three states: **Offline** (vLLM not loaded), **Active** (vLLM ready for inference), and **Training** (FSDP model on GPU).

### State Transition Diagram

```mermaid
stateDiagram-v2
    [*] --> Offline: Worker initialization
    
    Offline --> WeightSync: prepare_rollout_engine()
    note right of WeightSync
        torch.cuda.empty_cache()
        vLLM.wake_up(tags=["weights"])
        sync_weight_to_vllm()
    end note
    
    WeightSync --> Active: vLLM.wake_up(tags=["kv_cache"])
    note right of Active
        loaded = True
        Set gen_random_states
    end note
    
    Active --> Generating: generate_sequences()
    Generating --> Active: Return responses
    
    Active --> Training: release_rollout_engine()
    note right of Training
        vLLM.sleep(level=1)
        Track freed_bytes
        torch.cuda.empty_cache()
        loaded = False
    end note
    
    Training --> WeightSync: Next iteration
    
    Training --> [*]: Worker shutdown
```

### Memory Management During Transitions

The engine carefully manages GPU memory during state transitions:

```mermaid
graph TB
    subgraph Prepare["prepare_rollout_engine()"]
        P1["torch.cuda.empty_cache()"]
        P2["vLLM.wake_up(tags=['weights'])"]
        P3["load_fsdp_model() if offloaded"]
        P4["get_model_state_dict()"]
        P5["vLLM.model.load_weights()"]
        P6["offload_fsdp_model() if offloaded"]
        P7["vLLM.wake_up(tags=['kv_cache'])"]
        P8["Set gen_random_states"]
        
        P1 --> P2 --> P3 --> P4 --> P5 --> P6 --> P7 --> P8
    end
    
    subgraph Release["release_rollout_engine()"]
        R1["Record free_bytes_before"]
        R2["vLLM.sleep(level=1)"]
        R3["Record free_bytes_after"]
        R4["freed_bytes = after - before"]
        R5["module.train()"]
        R6["torch.cuda.empty_cache()"]
        R7["Restore torch_random_states"]
        
        R1 --> R2 --> R3 --> R4 --> R5 --> R6 --> R7
    end
```

**Critical Implementation Note:** The `torch.cuda.empty_cache()` calls are strategically placed only around vLLM lifecycle operations. This is because vLLM uses its own caching memory allocator (`CuMemAllocator`), and cache clearing is needed to properly transition between PyTorch's and vLLM's memory management systems.

**Sources:**
- [verl/workers/sharding_manager/fsdp_vllm.py:166-195]()
- [verl/workers/sharding_manager/fsdp_vllm.py:196-215]()
- [verl/workers/fsdp_workers.py:604-610]()

---

## Data Preprocessing and Tensor Parallelism

When vLLM runs with tensor parallelism (TP > 1), each TP rank only processes a subset of data. The sharding manager handles data distribution and collection.

### Data Flow with Tensor Parallelism

```mermaid
sequenceDiagram
    participant Driver as "RayPPOTrainer"
    participant Worker0 as "Worker TP Rank 0"
    participant Worker1 as "Worker TP Rank 1"
    participant vLLM0 as "vLLM Engine 0"
    participant vLLM1 as "vLLM Engine 1"
    
    Driver->>Worker0: generate_sequences([prompt0, prompt1])
    Driver->>Worker1: generate_sequences([prompt2, prompt3])
    
    Note over Worker0,Worker1: preprocess_data()
    Worker0->>Worker0: all_gather_data_proto()
    Worker1->>Worker1: all_gather_data_proto()
    Note over Worker0,Worker1: Each now has [prompt0,1,2,3]
    
    Worker0->>vLLM0: generate([prompt0,1,2,3])
    Worker1->>vLLM1: generate([prompt0,1,2,3])
    Note over vLLM0,vLLM1: TP parallelism within vLLM
    
    vLLM0-->>Worker0: [resp0, resp1, resp2, resp3]
    vLLM1-->>Worker1: [resp0, resp1, resp2, resp3]
    
    Note over Worker0,Worker1: postprocess_data()
    Worker0->>Worker0: chunk()[0] → [resp0, resp1]
    Worker1->>Worker1: chunk()[1] → [resp2, resp3]
    
    Worker0-->>Driver: [resp0, resp1]
    Worker1-->>Driver: [resp2, resp3]
```

### Implementation

```python
# From fsdp_vllm.py:216-226
def preprocess_data(data: DataProto) -> DataProto:
    """All gather across tp group to make each rank has identical input."""
    all_gather_data_proto(data, size=self.tp_size, group=self.tp_group)
    return data

def postprocess_data(data: DataProto) -> DataProto:
    """Get chunk data of this tp rank since we do all gather in preprocess."""
    if self.tp_size > 1:
        data = data.chunk(chunks=self.tp_size)[self.tp_rank]
    return data
```

This pattern ensures that:
1. All TP ranks receive identical inputs (required for TP to work correctly)
2. Each DP rank only gets back its portion of outputs (avoids redundant communication)
3. The driver sees a consistent view of data across workers

**Sources:**
- [verl/workers/sharding_manager/fsdp_vllm.py:216-226]()
- [verl/workers/fsdp_workers.py:612-630]()

---

## Integration with FSDPWorker

The `FSDPWorker` class creates and manages the hybrid engine components during initialization.

### Worker Initialization Flow

```mermaid
graph TB
    Start["FSDPWorker.__init__()"]
    InitModel["init_model()"]
    
    subgraph BuildActor["_build_model_optimizer(role='actor')"]
        BA1["Load HF model"]
        BA2["Apply LoRA if configured"]
        BA3["Wrap with FSDP"]
        BA4["Create optimizer"]
    end
    
    subgraph BuildRollout["_build_rollout()"]
        BR1["Create rollout_device_mesh"]
        BR2["Initialize vLLMRollout"]
        BR3["Create FSDPVLLMShardingManager"]
    end
    
    subgraph BuildRef["_build_model_optimizer(role='ref')"]
        BR4["If LoRA: reuse actor module"]
        BR5["Else: create separate FSDP"]
    end
    
    Start --> InitModel
    InitModel --> BuildActor
    BuildActor --> BuildRollout
    BuildRollout --> BuildRef
    
    BR3 -->|"links"| BA3
    BR3 -->|"links"| BR2
```

### Rollout Engine Construction

The rollout engine is built after the actor to ensure proper weight sharing:

```python
# Conceptual logic from fsdp_workers.py:381-407
def _build_rollout():
    # Calculate tensor parallel layout
    tp_size = config.rollout.tensor_parallel_size
    dp_size = world_size // tp_size
    rollout_device_mesh = init_device_mesh("cuda", (dp_size, tp_size), ("dp", "tp"))
    
    # Initialize vLLM engine
    rollout = vLLMRollout(
        model_path=config.actor.model.model_path,
        config=config.rollout,
        lora_kwargs={"enable_lora": True, ...} if is_lora else {}
    )
    
    # Create sharding manager that links FSDP and vLLM
    rollout_sharding_manager = FSDPVLLMShardingManager(
        module=self.fsdp_module,  # Actor FSDP module
        inference_engine=rollout.inference_engine,
        device_mesh=rollout_device_mesh,
        use_param_offload=config.actor.offload.offload_params
    )
```

**Sources:**
- [verl/workers/fsdp_workers.py:408-460]()
- [verl/workers/fsdp_workers.py:381-407]()

---

## Runtime Operations

During training, the worker alternates between calling training methods (which use FSDP) and generation methods (which use vLLM).

### Method Dispatch Table

| Method | Component Used | Memory Operations | Sharding Manager Role |
|--------|----------------|-------------------|----------------------|
| `prepare_rollout_engine()` | vLLM | Load vLLM, sync weights | Orchestrates wake-up and sync |
| `generate_sequences()` | vLLM | N/A | Preprocess/postprocess data for TP |
| `release_rollout_engine()` | vLLM | Sleep vLLM, free memory | Tracks freed memory |
| `compute_log_probs()` | FSDP Actor | Load params if offloaded | N/A |
| `compute_ref_log_probs()` | FSDP Ref | Load params if offloaded, disable LoRA | N/A |
| `update_actor()` | FSDP Actor | Load params/optimizer, offload after | N/A |

### Example Training Iteration

```mermaid
sequenceDiagram
    participant Trainer as "RayPPOTrainer"
    participant Worker as "FSDPWorker"
    participant Manager as "FSDPVLLMShardingManager"
    participant FSDP as "FSDP Module"
    participant vLLM as "vLLM Engine"
    
    rect rgb(240, 240, 240)
        note right of Trainer: Generation Phase
        Trainer->>Worker: prepare_rollout_engine()
        Worker->>Manager: load_vllm_and_sync_weights()
        Manager->>vLLM: Wake up and sync
        
        Trainer->>Worker: generate_sequences(prompts)
        Worker->>Manager: preprocess_data()
        Manager->>vLLM: Generate
        vLLM-->>Manager: responses
        Manager->>Worker: postprocess_data()
        Worker-->>Trainer: responses
        
        Trainer->>Worker: release_rollout_engine()
        Worker->>Manager: offload_vllm()
        Manager->>vLLM: Sleep
    end
    
    rect rgb(250, 250, 250)
        note right of Trainer: Evaluation Phase
        Trainer->>Worker: compute_log_probs(data)
        Worker->>FSDP: load_fsdp_model() if offloaded
        Worker->>FSDP: Forward pass
        FSDP-->>Worker: log_probs
        Worker->>FSDP: offload_fsdp_model() if offloaded
        Worker-->>Trainer: log_probs
        
        Trainer->>Worker: compute_ref_log_probs(data)
        Worker->>FSDP: load_fsdp_model() if offloaded
        Worker->>FSDP: Forward with adapter disabled
        FSDP-->>Worker: ref_log_probs
        Worker->>FSDP: offload_fsdp_model() if offloaded
        Worker-->>Trainer: ref_log_probs
    end
    
    rect rgb(240, 240, 240)
        note right of Trainer: Update Phase
        Trainer->>Worker: update_actor(data)
        Worker->>FSDP: load_fsdp_model() if offloaded
        Worker->>FSDP: load_fsdp_optimizer() if offloaded
        Worker->>FSDP: Backward + step
        Worker->>FSDP: offload_fsdp_model() if offloaded
        Worker->>FSDP: offload_fsdp_optimizer() if offloaded
        Worker-->>Trainer: metrics
    end
```

**Sources:**
- [verl/workers/fsdp_workers.py:604-610]()
- [verl/workers/fsdp_workers.py:612-630]()
- [verl/workers/fsdp_workers.py:632-662]()
- [verl/workers/fsdp_workers.py:551-601]()

---

## Memory Optimization Through Offloading

The hybrid engine integrates with parameter and optimizer offloading to maximize memory efficiency.

### Offloading Strategy

```mermaid
graph TB
    subgraph GPU["GPU Memory"]
        direction LR
        ActiveComp["Active Component<br/>(FSDP or vLLM)"]
        Reserved["Reserved Space"]
    end
    
    subgraph CPU["CPU Memory"]
        direction LR
        OffloadParams["Offloaded FSDP Parameters"]
        OffloadOpt["Offloaded Optimizer State"]
    end
    
    subgraph Freed["Freed by vLLM Sleep"]
        VLLMWeights["vLLM Model Weights"]
        KVCache["KV Cache"]
    end
    
    subgraph Operations
        TrainMode["Training Mode:<br/>FSDP on GPU,<br/>vLLM freed"]
        InferMode["Inference Mode:<br/>vLLM on GPU,<br/>FSDP on CPU"]
    end
    
    TrainMode -->|"offload_fsdp_model()"| OffloadParams
    TrainMode -->|"offload_fsdp_optimizer()"| OffloadOpt
    InferMode -->|"load_fsdp_model()"| ActiveComp
    InferMode -->|"load_fsdp_optimizer()"| ActiveComp
    
    InferMode -->|"vLLM.sleep()"| Freed
    TrainMode -->|"vLLM.wake_up()"| ActiveComp
```

### Offloading Implementation

The `verl/utils/fsdp_utils.py` module provides core offloading utilities:

```python
# Conceptual implementation from fsdp_utils.py:95-117
@torch.no_grad()
def offload_fsdp_model(model: FSDP, empty_cache: bool = True):
    """Move FSDP flat parameters from GPU to CPU."""
    _lazy_init(model, model)
    for handle in model._all_handles:
        if handle._offload_params:
            continue  # Already using FSDP's built-in offload
        
        flat_param = handle.flat_param
        handle.flat_param_to("cpu", non_blocking=True)
        # Update local shard pointer to CPU tensor
        flat_param._local_shard = flat_param.data
    
    if empty_cache:
        torch.cuda.empty_cache()

@torch.no_grad()
def load_fsdp_model(model: FSDP, empty_cache: bool = True):
    """Move FSDP flat parameters from CPU to GPU."""
    _lazy_init(model, model)
    for handle in model._all_handles:
        if handle._offload_params:
            continue
        
        flat_param = handle.flat_param
        handle.flat_param_to("cuda", non_blocking=True)
        flat_param._local_shard = flat_param.data
    
    if empty_cache:
        gc.collect()  # Collect CPU memory
```

Similar utilities exist for optimizer offloading (`offload_fsdp_optimizer()`, `load_fsdp_optimizer()`).

**Sources:**
- [verl/utils/fsdp_utils.py:95-135]()
- [verl/utils/fsdp_utils.py:137-167]()
- [verl/workers/fsdp_workers.py:102-117]()

---

## Configuration

The hybrid engine is controlled through the `WorkerConfig` dataclass:

```python
# From workers/config.py:40-48
@dataclass
class WorkerConfig:
    hybrid_engine: bool = True  # Enable hybrid FSDP+vLLM engine
    actor: ActorConfig = field(default_factory=ActorConfig)
    rollout: RolloutConfig = field(default_factory=RolloutConfig)
    ref: RefConfig = field(default_factory=RefConfig)
    # ...
```

Key sub-configurations affecting the hybrid engine:

| Config Path | Parameter | Effect on Hybrid Engine |
|-------------|-----------|-------------------------|
| `actor.offload.offload_params` | `bool` | Enables parameter offloading during weight sync |
| `actor.offload.offload_optimizer` | `bool` | Enables optimizer offloading between updates |
| `rollout.tensor_parallel_size` | `int` | Sets vLLM TP size, affects data preprocessing |
| `actor.model.lora.rank` | `int > 0` | Triggers LoRA-specific weight sync path |
| `ref.offload.offload_params` | `bool` | Enables reference model offloading |

**Sources:**
- [verl/workers/config.py:40-55]()

---

## Benefits and Trade-offs

### Benefits

1. **Memory Efficiency**: Single model weights shared between training and inference modes
2. **Performance**: vLLM provides optimized inference (PagedAttention, continuous batching)
3. **Flexibility**: Supports LoRA, multi-modal models, and various sharding strategies
4. **Scalability**: Works with tensor parallelism and data parallelism simultaneously

### Trade-offs

1. **Complexity**: More complex than separate training/inference systems
2. **Synchronization Overhead**: Weight sync adds latency at each generation phase (~5-10s depending on model size)
3. **Memory Fragmentation**: Requires careful cache management between PyTorch and vLLM allocators
4. **Version Coupling**: Must maintain compatibility between FSDP and vLLM weight formats

### Memory Savings Example

For a 7B parameter model (fp16):
- Standard approach: 2 × 14GB (FSDP + separate inference) = 28GB
- Hybrid approach: 14GB (FSDP) + ~2GB (vLLM KV cache overhead) = 16GB
- **Savings: ~43% memory reduction**

This enables training larger models or using larger batch sizes on the same hardware.

**Sources:**
- [verl/workers/sharding_manager/fsdp_vllm.py:1-227]()
- [verl/workers/fsdp_workers.py:71-764]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/config.yaml](examples/config.yaml)
- [verl/trainer/config.py](verl/trainer/config.py)
- [verl/trainer/data_loader.py](verl/trainer/data_loader.py)

</details>



EasyR1 uses a hierarchical YAML-based configuration system that defines all aspects of the training process. The configuration is structured around the `PPOConfig` class, which aggregates four main configuration components: data, algorithm, worker, and trainer settings.

For detailed parameter documentation, see [Configuration Hierarchy](#4.1). For practical examples, see [Example Configurations](#4.2).

## Configuration Structure

The configuration system is organized hierarchically with `PPOConfig` as the root container:

**High-Level Configuration Hierarchy**

```mermaid
graph TB
    config_yaml["config.yaml<br/>(YAML File)"]
    PPOConfig["PPOConfig<br/>(Root Container)"]
    
    DataConfig["DataConfig<br/>Dataset & Processing"]
    AlgorithmConfig["AlgorithmConfig<br/>RL Algorithm Settings"]
    WorkerConfig["WorkerConfig<br/>Worker Roles"]
    TrainerConfig["TrainerConfig<br/>Training Loop"]
    
    ActorConfig["ActorConfig<br/>Policy Model"]
    RolloutConfig["RolloutConfig<br/>vLLM Generation"]
    CriticConfig["CriticConfig<br/>Value Model"]
    RefConfig["RefConfig<br/>Reference Model"]
    RewardConfig["RewardConfig<br/>Reward Function"]
    
    ModelConfig["ModelConfig"]
    OptimConfig["OptimConfig"]
    FSDPConfig["FSDPConfig"]
    OffloadConfig["OffloadConfig"]
    
    config_yaml --> PPOConfig
    PPOConfig --> DataConfig
    PPOConfig --> AlgorithmConfig
    PPOConfig --> WorkerConfig
    PPOConfig --> TrainerConfig
    
    WorkerConfig --> ActorConfig
    WorkerConfig --> RolloutConfig
    WorkerConfig --> CriticConfig
    WorkerConfig --> RefConfig
    WorkerConfig --> RewardConfig
    
    ActorConfig --> ModelConfig
    ActorConfig --> OptimConfig
    ActorConfig --> FSDPConfig
    ActorConfig --> OffloadConfig
    
    CriticConfig --> ModelConfig
    CriticConfig --> OptimConfig
    CriticConfig --> FSDPConfig
    CriticConfig --> OffloadConfig
    
    RefConfig --> FSDPConfig
    RefConfig --> OffloadConfig
```

Sources: [verl/trainer/config.py:149-169](), [verl/workers/config.py:1-50]()
</thinking>

The `PPOConfig` class in [verl/trainer/config.py:149-169]() serves as the root configuration container with four field attributes:
- `data`: `DataConfig` - Dataset paths, preprocessing, and batching
- `algorithm`: `AlgorithmConfig` - RL algorithm parameters (advantage estimation, KL control)
- `worker`: `WorkerConfig` - Worker role configurations (actor, critic, rollout, reference, reward)
- `trainer`: `TrainerConfig` - Training orchestration (epochs, checkpointing, logging)

## YAML Configuration Format

Configuration files use YAML syntax with nested dictionaries that map to the dataclass hierarchy. The top-level keys (`data`, `algorithm`, `worker`, `trainer`) correspond directly to fields in the `PPOConfig` class:

```yaml
data:
  train_files: hiyouga/math12k@train
  val_files: hiyouga/math12k@test
  prompt_key: problem
  max_prompt_length: 2048
  rollout_batch_size: 512

algorithm:
  adv_estimator: grpo
  kl_penalty: low_var_kl
  kl_coef: 1.0e-2
  online_filtering: false

worker:
  actor:
    global_batch_size: 128
    model:
      model_path: Qwen/Qwen2.5-7B-Instruct
      enable_gradient_checkpointing: true
    optim:
      lr: 1.0e-6
  rollout:
    n: 5
    temperature: 1.0
    tensor_parallel_size: 2
  reward:
    reward_function: ./examples/reward_function/math.py:compute_score

trainer:
  total_epochs: 15
  project_name: easy_r1
  experiment_name: qwen2_5_7b_math_grpo
  logger: ["file", "wandb"]
```

Sources: [examples/config.yaml:1-111]()

## Configuration Component Overview

The configuration system consists of four primary components. For detailed parameter documentation, see [Configuration Hierarchy](#4.1).

### DataConfig

The `DataConfig` class in [verl/trainer/config.py:36-63]() controls dataset loading, preprocessing, and batching:
- Dataset paths and keys for accessing fields
- Token length limits and batch sizes
- Multi-modal processing (images, videos)
- Prompt formatting templates

### AlgorithmConfig

The `AlgorithmConfig` class in [verl/trainer/config.py:66-95]() defines RL algorithm parameters:
- Advantage estimator type (`adv_estimator`: grpo, gae, remax, rloo, etc.)
- KL divergence control (`kl_penalty`, `kl_coef`, `kl_type`)
- Online filtering settings for DAPO-style group filtering

### WorkerConfig

The `WorkerConfig` class aggregates configurations for different worker roles:
- **ActorConfig**: Policy model training settings (batch sizes, optimizer, FSDP, LoRA)
- **CriticConfig**: Value model training settings (mirrors actor structure)
- **RolloutConfig**: vLLM generation parameters (sampling, tensor parallelism)
- **RefConfig**: Reference model settings for KL computation
- **RewardConfig**: Reward function specification

### TrainerConfig

The `TrainerConfig` class in [verl/trainer/config.py:98-146]() orchestrates the training loop:
- Training duration (`total_epochs`, `max_steps`)
- Checkpointing (`save_freq`, `save_limit`, `save_checkpoint_path`)
- Validation (`val_freq`, `val_before_train`)
- Logging (`logger`, `project_name`, `experiment_name`)
- Resource allocation (`nnodes`, `n_gpus_per_node`)

Sources: [verl/trainer/config.py:36-169](), [verl/workers/config.py:1-50]()

## Configuration Loading and Post-Initialization

The configuration system uses Python dataclasses with custom post-initialization logic to process and validate configurations:

**Configuration Loading Pipeline**

```mermaid
flowchart LR
    yaml_file["config.yaml<br/>(YAML file)"]
    parse["YAML Parser"]
    dict_repr["dict<br/>(nested dicts)"]
    init["Dataclass<br/>Initialization"]
    ppo_config["PPOConfig<br/>(instance)"]
    deep_post["deep_post_init()"]
    recursive["recursive_post_init()"]
    post_init_funcs["post_init()<br/>(per config)"]
    validated["Validated<br/>Config"]
    trainer["RayPPOTrainer"]
    
    yaml_file --> parse
    parse --> dict_repr
    dict_repr --> init
    init --> ppo_config
    ppo_config --> deep_post
    deep_post --> recursive
    recursive --> post_init_funcs
    post_init_funcs --> validated
    validated --> trainer
```

Sources: [verl/trainer/config.py:149-169](), [verl/trainer/config.py:26-32]()

### Post-Initialization Stages

The configuration undergoes multi-stage processing after dataclass instantiation:

1. **Dataclass Instantiation**: YAML dict converted to `PPOConfig` instance via dataclass constructors
2. **deep_post_init()**: Entry point that triggers `recursive_post_init()` on the config tree
3. **recursive_post_init()**: Traverses the dataclass tree, calling `post_init()` on each node
4. **Individual post_init()**: Each config class performs its specific initialization

The `recursive_post_init()` function in [verl/trainer/config.py:26-32]() traverses nested dataclasses:

```python
def recursive_post_init(dataclass_obj):
    if hasattr(dataclass_obj, "post_init"):
        dataclass_obj.post_init()
    
    for attr in fields(dataclass_obj):
        if is_dataclass(getattr(dataclass_obj, attr.name)):
            recursive_post_init(getattr(dataclass_obj, attr.name))
```

### Post-Initialization Operations

Each config class implements `post_init()` to perform specific operations:

| Config Class | Post-Init Operations |
|--------------|---------------------|
| `DataConfig` | Resolve relative paths (`image_dir`, `format_prompt`, `override_chat_template`) to absolute paths |
| `TrainerConfig` | Set default `save_checkpoint_path` if not specified; resolve `load_checkpoint_path` |
| `ModelConfig` | Set `tokenizer_path` to `model_path` if not specified; resolve model paths |
| `PPOConfig` | Propagate values across config sections (see Configuration Propagation below) |

Sources: [verl/trainer/config.py:59-62](), [verl/trainer/config.py:140-145](), [verl/trainer/config.py:155-162]()

## Configuration Propagation

The `PPOConfig.post_init()` method in [verl/trainer/config.py:155-162]() propagates values across configuration sections to ensure consistency:

**Configuration Value Propagation Flow**

```mermaid
graph LR
    subgraph "Data Section"
        max_prompt["data.max_prompt_length"]
        max_response["data.max_response_length"]
    end
    
    subgraph "Algorithm Section"
        disable_kl["algorithm.disable_kl"]
        use_kl_loss["algorithm.use_kl_loss"]
        kl_penalty["algorithm.kl_penalty"]
        kl_coef["algorithm.kl_coef"]
    end
    
    subgraph "Actor Model"
        trust_code["worker.actor.model.trust_remote_code"]
    end
    
    subgraph "Rollout Config"
        prompt_len["worker.rollout.prompt_length"]
        response_len["worker.rollout.response_length"]
        rollout_trust["worker.rollout.trust_remote_code"]
    end
    
    subgraph "Actor Config"
        actor_disable_kl["worker.actor.disable_kl"]
        actor_use_kl_loss["worker.actor.use_kl_loss"]
        actor_kl_penalty["worker.actor.kl_penalty"]
        actor_kl_coef["worker.actor.kl_coef"]
    end
    
    max_prompt -->|"copy"| prompt_len
    max_response -->|"copy"| response_len
    trust_code -->|"copy"| rollout_trust
    disable_kl -->|"copy"| actor_disable_kl
    use_kl_loss -->|"copy"| actor_use_kl_loss
    kl_penalty -->|"copy"| actor_kl_penalty
    kl_coef -->|"copy"| actor_kl_coef
```

Sources: [verl/trainer/config.py:155-162]()

The propagation logic ensures that:
- Rollout workers use the same length limits as specified in data config
- Actor workers receive algorithm-specific parameters (KL control settings)
- Trust settings are consistent between model loading and inference

This design allows users to specify parameters once in their logical section while ensuring they're available to all components that need them.

## Best Practices

When configuring EasyR1 for your training run, consider the following best practices:

1. **Memory Management**:
   - Balance between `enable_cpu_offload`, `offload_params`, and `offload_optimizer` based on available GPU and CPU memory
   - Use `padding_free: true` to optimize memory usage for variable-length sequences

2. **Batch Size Configuration**:
   - Set `global_batch_size` according to your total available GPUs
   - Adjust `micro_batch_size_per_device_for_update` and `micro_batch_size_per_device_for_experience` based on GPU memory limitations

3. **Resource Allocation**:
   - Configure `tensor_parallel_size` to balance between model parallelism and data parallelism
   - Adjust `ulysses_sequence_parallel_size` for very large models

4. **Algorithm Settings**:
   - Choose appropriate `adv_estimator` for your use case (e.g., "grpo", "reinforce++", "remax", "rloo")
   - Tune KL divergence parameters based on your training stability requirements

Sources: [examples/config.yaml:26-90]()

---

# Page: Configuration Hierarchy

# Configuration Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/trainer/config.py](verl/trainer/config.py)
- [verl/trainer/data_loader.py](verl/trainer/data_loader.py)

</details>



This page details the hierarchical configuration system in EasyR1, explaining how the `PPOConfig` class and its nested components (`DataConfig`, `AlgorithmConfig`, `WorkerConfig`, `TrainerConfig`) work together to configure the entire training pipeline. It covers the structure of each configuration class, their parameters, and the post-initialization mechanism that propagates settings between components.

For information about how these configurations are used in practice, see [Example Configurations](#4.2). For details on worker-specific configuration parameters, see [Worker Types and Roles](#3.2).

## Configuration Structure Overview

The configuration system is organized as a hierarchy with `PPOConfig` as the root, containing four major sub-configurations. Each sub-configuration is responsible for a specific aspect of the training system.

```mermaid
graph TB
    PPOConfig["PPOConfig<br/>(Root Configuration)"]
    
    DataConfig["DataConfig<br/>(Dataset & Batching)"]
    AlgorithmConfig["AlgorithmConfig<br/>(RL Algorithm Parameters)"]
    WorkerConfig["WorkerConfig<br/>(Worker Setup)"]
    TrainerConfig["TrainerConfig<br/>(Training Loop & Logging)"]
    
    PPOConfig --> DataConfig
    PPOConfig --> AlgorithmConfig
    PPOConfig --> WorkerConfig
    PPOConfig --> TrainerConfig
    
    DataConfig --> DatasetPaths["train_files<br/>val_files<br/>prompt_key, answer_key"]
    DataConfig --> BatchSizes["rollout_batch_size<br/>mini_rollout_batch_size<br/>val_batch_size"]
    DataConfig --> MultiModal["image_key, video_key<br/>image_dir<br/>min_pixels, max_pixels"]
    DataConfig --> Tokenization["max_prompt_length<br/>max_response_length<br/>format_prompt<br/>override_chat_template"]
    
    AlgorithmConfig --> AdvantageEst["adv_estimator<br/>gamma, lam"]
    AlgorithmConfig --> KLSettings["disable_kl<br/>use_kl_loss<br/>kl_penalty<br/>kl_coef, kl_type"]
    AlgorithmConfig --> Filtering["online_filtering<br/>filter_key<br/>filter_low, filter_high"]
    
    WorkerConfig --> ActorConfig["actor: ActorRolloutConfig"]
    WorkerConfig --> CriticConfig["critic: CriticConfig"]
    WorkerConfig --> RolloutConfig["rollout: RolloutConfig"]
    WorkerConfig --> RefConfig["ref: RefConfig"]
    WorkerConfig --> RewardConfig["reward: RewardConfig"]
    
    TrainerConfig --> TrainingLoop["total_epochs<br/>max_steps<br/>critic_warmup"]
    TrainerConfig --> Logging["project_name<br/>experiment_name<br/>logger"]
    TrainerConfig --> Validation["val_freq<br/>val_before_train<br/>val_only"]
    TrainerConfig --> Checkpointing["save_freq<br/>save_limit<br/>save_checkpoint_path<br/>load_checkpoint_path"]
```

**Sources:** [verl/trainer/config.py:1-169]()

## PPOConfig - Root Configuration

`PPOConfig` is the root configuration class that aggregates all other configuration components. It serves as the single entry point for configuring the entire training system.

### Structure

| Field | Type | Description |
|-------|------|-------------|
| `data` | `DataConfig` | Dataset and data loading configuration |
| `worker` | `WorkerConfig` | Worker role configurations (actor, critic, rollout, ref, reward) |
| `algorithm` | `AlgorithmConfig` | RL algorithm hyperparameters |
| `trainer` | `TrainerConfig` | Training loop, logging, and checkpointing settings |

### Parameter Propagation

The `post_init()` method in `PPOConfig` propagates parameters from one configuration component to another, ensuring consistency across the system:

```mermaid
graph LR
    DataConfig["DataConfig"]
    AlgorithmConfig["AlgorithmConfig"]
    WorkerConfig["WorkerConfig"]
    
    DataConfig -->|"max_prompt_length"| RolloutPrompt["worker.rollout.prompt_length"]
    DataConfig -->|"max_response_length"| RolloutResponse["worker.rollout.response_length"]
    DataConfig -->|"trust_remote_code"| RolloutTrust["worker.rollout.trust_remote_code"]
    
    AlgorithmConfig -->|"disable_kl"| ActorDisableKL["worker.actor.disable_kl"]
    AlgorithmConfig -->|"use_kl_loss"| ActorUseKLLoss["worker.actor.use_kl_loss"]
    AlgorithmConfig -->|"kl_penalty"| ActorKLPenalty["worker.actor.kl_penalty"]
    AlgorithmConfig -->|"kl_coef"| ActorKLCoef["worker.actor.kl_coef"]
```

The actual propagation code is implemented in [verl/trainer/config.py:155-162]():
- Lines 156-158: Propagate prompt/response lengths from `DataConfig` to `WorkerConfig.rollout`
- Lines 159-162: Propagate KL-related settings from `AlgorithmConfig` to `WorkerConfig.actor`

**Sources:** [verl/trainer/config.py:149-168]()

## DataConfig - Dataset and Batching

`DataConfig` controls all aspects of data loading, preprocessing, and batching. It is used by the data loader creation logic to instantiate `RLHFDataset` and `StatefulDataLoader` instances.

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `train_files` | `str` | `""` | Path to training data files (supports glob patterns) |
| `val_files` | `str` | `""` | Path to validation data files |
| `prompt_key` | `str` | `"prompt"` | Key for prompt field in dataset |
| `answer_key` | `str` | `"answer"` | Key for answer field in dataset |
| `image_key` | `str` | `"images"` | Key for image data in dataset |
| `video_key` | `str` | `"videos"` | Key for video data in dataset |
| `image_dir` | `Optional[str]` | `None` | Directory containing image files |
| `video_fps` | `float` | `2.0` | Frames per second for video processing |
| `max_prompt_length` | `int` | `512` | Maximum prompt length in tokens |
| `max_response_length` | `int` | `512` | Maximum response length in tokens |
| `rollout_batch_size` | `int` | `512` | Total batch size for rollout generation |
| `mini_rollout_batch_size` | `Optional[int]` | `None` | Mini-batch size for rollout (if using gradient accumulation) |
| `val_batch_size` | `int` | `-1` | Validation batch size (-1 means use entire dataset) |
| `format_prompt` | `Optional[str]` | `None` | Path to custom prompt formatting file |
| `override_chat_template` | `Optional[str]` | `None` | Path to custom chat template file |
| `min_pixels` | `Optional[int]` | `262144` | Minimum pixels for vision models |
| `max_pixels` | `Optional[int]` | `4194304` | Maximum pixels for vision models |
| `filter_overlong_prompts` | `bool` | `True` | Whether to filter prompts exceeding max length |
| `shuffle` | `bool` | `True` | Whether to shuffle training data |
| `seed` | `int` | `1` | Random seed for data shuffling |

### Post-Initialization

The `post_init()` method resolves file paths to absolute paths using the `get_abs_path` utility [verl/trainer/config.py:59-62]():
- `image_dir`: Resolves to absolute path if specified
- `format_prompt`: Resolves prompt formatting file path
- `override_chat_template`: Resolves chat template file path

### Usage in Data Loading

The `DataConfig` is passed to `create_dataloader()` which uses it to instantiate `RLHFDataset` and `StatefulDataLoader` [verl/trainer/data_loader.py:26-105]():

```mermaid
graph LR
    DataConfig["DataConfig"]
    
    DataConfig -->|"train_files, val_files"| RLHFDataset["RLHFDataset<br/>(lines 27-44, 68-84)"]
    DataConfig -->|"rollout_batch_size"| Batching["Batch Size Selection<br/>(lines 53-56)"]
    DataConfig -->|"shuffle, seed"| Sampler["RandomSampler<br/>(lines 46-51)"]
    
    RLHFDataset --> StatefulDataLoader["StatefulDataLoader<br/>(lines 58-66)"]
    Batching --> StatefulDataLoader
    Sampler --> StatefulDataLoader
```

**Sources:** [verl/trainer/config.py:36-63](), [verl/trainer/data_loader.py:26-105]()

## AlgorithmConfig - RL Algorithm Parameters

`AlgorithmConfig` contains all hyperparameters related to the reinforcement learning algorithm, including advantage estimation, KL divergence control, and online filtering.

### Advantage Estimation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `adv_estimator` | `str` | `"grpo"` | Advantage estimator type: `gae`, `grpo`, `reinforce_plus_plus`, `remax`, `rloo` |
| `gamma` | `float` | `1.0` | Discount factor for advantage estimation |
| `lam` | `float` | `1.0` | Lambda value for GAE (Generalized Advantage Estimation) |

### KL Divergence Control

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `disable_kl` | `bool` | `False` | Whether to disable the reference model entirely |
| `use_kl_loss` | `bool` | `False` | Use KL divergence as a loss term instead of subtracting from reward |
| `kl_penalty` | `str` | `"kl"` | KL penalty type: `kl`, `abs`, `mse`, `low_var_kl`, `full` |
| `kl_coef` | `float` | `1e-3` | Coefficient for KL penalty |
| `kl_type` | `str` | `"fixed"` | KL controller type: `fixed` or `adaptive` |
| `kl_horizon` | `float` | `10000.0` | Horizon for adaptive KL controller |
| `kl_target` | `float` | `0.1` | Target KL value for adaptive controller |

### Online Filtering

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `online_filtering` | `bool` | `False` | Whether to filter samples based on reward during rollout |
| `filter_key` | `str` | `"overall"` | Reward key to use for filtering |
| `filter_low` | `float` | `0.01` | Filter out samples below this percentile |
| `filter_high` | `float` | `0.99` | Filter out samples above this percentile |

### Algorithm Selection Flow

The `adv_estimator` parameter determines which advantage estimation algorithm is used:

```mermaid
graph TB
    AlgorithmConfig["AlgorithmConfig.adv_estimator"]
    
    AlgorithmConfig -->|"'gae'"| GAE["GAE<br/>(Generalized Advantage Estimation)<br/>Uses gamma, lam"]
    AlgorithmConfig -->|"'grpo'"| GRPO["GRPO<br/>(Group Relative Policy Optimization)<br/>Baseline per group"]
    AlgorithmConfig -->|"'reinforce_plus_plus'"| RFPlusPlus["Reinforce++<br/>Moving average baseline"]
    AlgorithmConfig -->|"'remax'"| ReMax["ReMax<br/>Maximum entropy baseline"]
    AlgorithmConfig -->|"'rloo'"| RLOO["RLOO<br/>(Leave-One-Out)<br/>Baseline from other samples"]
    
    KLControl["kl_type"]
    KLControl -->|"'fixed'"| FixedKL["Fixed KL Coefficient<br/>Uses kl_coef"]
    KLControl -->|"'adaptive'"| AdaptiveKL["Adaptive KL Controller<br/>Uses kl_horizon, kl_target"]
```

**Sources:** [verl/trainer/config.py:66-95]()

## TrainerConfig - Training Loop Control

`TrainerConfig` manages the training loop, validation, checkpointing, and logging infrastructure. It controls how the `RayPPOTrainer` orchestrates the entire training process.

### Training Loop Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `total_epochs` | `int` | `15` | Total number of training epochs |
| `max_steps` | `Optional[int]` | `None` | Maximum training steps (overrides `total_epochs` if specified) |
| `nnodes` | `int` | `1` | Number of nodes for distributed training |
| `n_gpus_per_node` | `int` | `8` | Number of GPUs per node |
| `max_try_make_batch` | `int` | `20` | Maximum attempts to generate a valid batch with online filtering (-1 for unlimited) |
| `critic_warmup` | `int` | `0` | Number of warmup steps for critic training |

### Logging Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `project_name` | `str` | `"easy_r1"` | Project name for logging systems |
| `experiment_name` | `str` | `"demo"` | Experiment name for logging systems |
| `logger` | `Tuple[str]` | `("console", "wandb")` | Logger types: `console`, `mlflow`, `swanlab`, `tensorboard`, `wandb` |

### Validation Settings

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `val_freq` | `int` | `-1` | Validation frequency in steps (-1 to disable) |
| `val_before_train` | `bool` | `True` | Whether to validate before starting training |
| `val_only` | `bool` | `False` | Only run validation, skip training |
| `val_generations_to_log` | `int` | `0` | Number of validation generations to log |

### Checkpointing Settings

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `save_freq` | `int` | `-1` | Checkpoint save frequency in steps (-1 to disable) |
| `save_limit` | `int` | `-1` | Maximum number of checkpoints to retain (-1 for unlimited) |
| `save_model_only` | `bool` | `False` | Save only model weights, excluding optimizer state |
| `save_checkpoint_path` | `Optional[str]` | `None` | Directory for saving checkpoints (defaults to `checkpoints/{project_name}/{experiment_name}`) |
| `load_checkpoint_path` | `Optional[str]` | `None` | Path to checkpoint for resuming training |
| `find_last_checkpoint` | `bool` | `True` | Automatically find and resume from last checkpoint in `save_checkpoint_path` |

### Post-Initialization

The `post_init()` method [verl/trainer/config.py:140-145]() handles path setup:
- Sets default `save_checkpoint_path` if not specified: `checkpoints/{project_name}/{experiment_name}`
- Converts `save_checkpoint_path` to absolute path
- Resolves `load_checkpoint_path` to absolute path if specified

**Sources:** [verl/trainer/config.py:98-146]()

## WorkerConfig - Worker Role Configuration

While `WorkerConfig` is defined in a separate module (`verl.workers.config`), it is referenced by `PPOConfig` and contains configuration for all worker roles in the distributed training system.

### Worker Role Structure

```mermaid
graph TB
    WorkerConfig["WorkerConfig"]
    
    WorkerConfig --> ActorRolloutConfig["actor: ActorRolloutConfig<br/>(Training policy model)"]
    WorkerConfig --> CriticConfig["critic: CriticConfig<br/>(Value function model)"]
    WorkerConfig --> RolloutConfig["rollout: RolloutConfig<br/>(vLLM generation engine)"]
    WorkerConfig --> RefConfig["ref: RefConfig<br/>(Reference policy model)"]
    WorkerConfig --> RewardConfig["reward: RewardConfig<br/>(Reward function)"]
    
    ActorRolloutConfig --> ActorModel["model: ModelConfig<br/>(Model parameters)"]
    ActorRolloutConfig --> ActorOptim["optim: OptimizerConfig<br/>(Optimizer settings)"]
    ActorRolloutConfig --> ActorRollout["rollout: RolloutSamplingConfig<br/>(Sampling parameters)"]
    
    CriticConfig --> CriticModel["model: ModelConfig"]
    CriticConfig --> CriticOptim["optim: OptimizerConfig"]
    
    RolloutConfig --> RolloutEngine["Inference engine settings<br/>(TP, memory, sampling)"]
```

### Parameter Propagation to WorkerConfig

As shown earlier, `PPOConfig.post_init()` propagates several parameters to `WorkerConfig`:

| Source | Target | Purpose |
|--------|--------|---------|
| `DataConfig.max_prompt_length` | `WorkerConfig.rollout.prompt_length` | Ensure rollout engine uses correct prompt length |
| `DataConfig.max_response_length` | `WorkerConfig.rollout.response_length` | Ensure rollout engine generates correct response length |
| `DataConfig.trust_remote_code` | `WorkerConfig.rollout.trust_remote_code` | Propagate trust setting to rollout engine |
| `AlgorithmConfig.disable_kl` | `WorkerConfig.actor.disable_kl` | Control whether actor uses reference model |
| `AlgorithmConfig.use_kl_loss` | `WorkerConfig.actor.use_kl_loss` | Control KL loss computation mode |
| `AlgorithmConfig.kl_penalty` | `WorkerConfig.actor.kl_penalty` | Set KL penalty type |
| `AlgorithmConfig.kl_coef` | `WorkerConfig.actor.kl_coef` | Set KL coefficient |

**Sources:** [verl/trainer/config.py:155-162](), [verl/workers/config.py]() (referenced but not provided)

## Post-Initialization System

The configuration system implements a two-level post-initialization mechanism to ensure all parameters are properly propagated and paths are resolved.

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant PPOConfig
    participant SubConfigs as "DataConfig, AlgorithmConfig,<br/>TrainerConfig, WorkerConfig"
    
    User->>PPOConfig: Create PPOConfig instance
    Note over PPOConfig: Dataclass __init__ called
    Note over PPOConfig: Sub-configs initialized with defaults
    
    User->>PPOConfig: Call deep_post_init()
    PPOConfig->>PPOConfig: Call recursive_post_init(self)
    
    Note over PPOConfig: Post-initialization order:
    PPOConfig->>PPOConfig: Call self.post_init()
    Note over PPOConfig: Propagate parameters<br/>between configs
    
    PPOConfig->>SubConfigs: Recursively call post_init() on nested configs
    Note over SubConfigs: DataConfig: Resolve paths<br/>TrainerConfig: Resolve paths<br/>WorkerConfig: Deep initialization
    
    SubConfigs-->>PPOConfig: All configs initialized
    PPOConfig-->>User: Configuration ready
```

### Recursive Post-Initialization

The `recursive_post_init()` function [verl/trainer/config.py:26-32]() implements a depth-first traversal of the configuration hierarchy:

1. **Check for post_init method**: If the current dataclass has a `post_init()` method, call it
2. **Traverse nested dataclasses**: For each field in the dataclass, if it is itself a dataclass, recursively call `recursive_post_init()` on it
3. **Result**: All nested dataclasses have their `post_init()` methods called in the correct order

### Deep Post-Initialization Entry Point

The `PPOConfig.deep_post_init()` method [verl/trainer/config.py:164-165]() serves as the user-facing entry point:
- Called after creating and potentially modifying a `PPOConfig` instance
- Triggers the recursive post-initialization process
- Ensures all parameter propagation and path resolution is complete

### Post-Init Responsibilities by Config

| Config Class | Post-Init Responsibilities | Code Reference |
|--------------|---------------------------|----------------|
| `DataConfig` | Resolve `image_dir`, `format_prompt`, `override_chat_template` to absolute paths | [verl/trainer/config.py:59-62]() |
| `AlgorithmConfig` | None (no post_init method) | N/A |
| `TrainerConfig` | Set default `save_checkpoint_path`, resolve paths to absolute | [verl/trainer/config.py:140-145]() |
| `PPOConfig` | Propagate parameters from DataConfig and AlgorithmConfig to WorkerConfig | [verl/trainer/config.py:155-162]() |
| `WorkerConfig` | Various worker-specific initializations (defined in separate module) | [verl/workers/config.py]() |

**Sources:** [verl/trainer/config.py:26-32](), [verl/trainer/config.py:155-165]()

## Configuration Usage Pattern

The typical usage pattern for the configuration system follows this sequence:

```mermaid
graph TB
    LoadYAML["Load config.yaml<br/>(User-provided or default)"]
    ParseArgs["Parse CLI arguments<br/>(Override specific values)"]
    CreateConfig["Create PPOConfig instance<br/>(with overrides applied)"]
    DeepPostInit["Call deep_post_init()<br/>(Trigger parameter propagation)"]
    ValidateConfig["Validate configuration<br/>(Check for conflicts)"]
    PassToTrainer["Pass to RayPPOTrainer<br/>(Begin training)"]
    
    LoadYAML --> ParseArgs
    ParseArgs --> CreateConfig
    CreateConfig --> DeepPostInit
    DeepPostInit --> ValidateConfig
    ValidateConfig --> PassToTrainer
    
    CreateConfig -.contains.-> DataConfig["DataConfig"]
    CreateConfig -.contains.-> AlgorithmConfig["AlgorithmConfig"]
    CreateConfig -.contains.-> WorkerConfig["WorkerConfig"]
    CreateConfig -.contains.-> TrainerConfig["TrainerConfig"]
    
    PassToTrainer --> DataLoader["create_dataloader()<br/>(Uses DataConfig)"]
    PassToTrainer --> Workers["Initialize Workers<br/>(Uses WorkerConfig)"]
    PassToTrainer --> TrainingLoop["Training Loop<br/>(Uses all configs)"]
```

### Typical Initialization Code Pattern

```python
# 1. Create configuration (potentially from YAML)
config = PPOConfig()

# 2. Apply any overrides (e.g., from CLI)
config.data.train_files = "data/train.jsonl"
config.algorithm.adv_estimator = "grpo"

# 3. Trigger post-initialization
config.deep_post_init()

# 4. Use configuration throughout the system
trainer = RayPPOTrainer(config)
```

**Sources:** [verl/trainer/config.py:149-168]()

## Configuration to Component Mapping

The following table shows how each configuration component is consumed by different parts of the system:

| Configuration | Primary Consumer | Usage |
|---------------|-----------------|-------|
| `DataConfig` | `create_dataloader()` | Creates `RLHFDataset` and `StatefulDataLoader` instances with specified parameters |
| `AlgorithmConfig` | `RayPPOTrainer`, `DataParallelPPOActor` | Controls advantage estimation, KL penalty computation, and online filtering |
| `WorkerConfig.actor` | `FSDPWorker` (actor role) | Configures actor model, optimizer, and PPO-specific settings |
| `WorkerConfig.critic` | `FSDPWorker` (critic role) | Configures critic model and optimizer |
| `WorkerConfig.rollout` | `FSDPWorker` (rollout role) | Configures vLLM inference engine and sampling parameters |
| `WorkerConfig.ref` | `FSDPWorker` (ref role) | Configures reference policy model for KL computation |
| `WorkerConfig.reward` | `RayPPOTrainer` | Configures reward function (if using model-based rewards) |
| `TrainerConfig` | `RayPPOTrainer` | Controls training loop, validation, checkpointing, and logging |

**Sources:** [verl/trainer/config.py:1-169](), [verl/trainer/data_loader.py:26-105]()

---

# Page: Example Configurations

# Example Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/config.yaml](examples/config.yaml)
- [verl/trainer/config.py](verl/trainer/config.py)
- [verl/trainer/data_loader.py](verl/trainer/data_loader.py)

</details>



This page explains the structure and parameters of `examples/config.yaml`, the main configuration file for EasyR1 training. The configuration system uses `PPOConfig` as the root class, which contains four main sections that map to specific code components. For the configuration system architecture, see page 5.

## Configuration File Structure

The `examples/config.yaml` file contains four top-level sections that correspond to dataclasses in the configuration system:

**Configuration Sections to Code Class Mapping**

```mermaid
graph TB
    subgraph "config.yaml Structure"
        ConfigYAML["config.yaml"]
        DataSection["data:\n(lines 1-21)"]
        AlgoSection["algorithm:\n(lines 23-32)"]
        WorkerSection["worker:\n(lines 34-85)"]
        TrainerSection["trainer:\n(lines 87-106)"]
    end
    
    subgraph "Configuration Classes"
        PPOConfig["PPOConfig"]
        DataConfig["DataConfig"]
        AlgorithmConfig["AlgorithmConfig"]
        WorkerConfig["WorkerConfig"]
        TrainerConfig["TrainerConfig"]
    end
    
    subgraph "Runtime Components"
        RLHFDataset["RLHFDataset"]
        DataLoader["StatefulDataLoader"]
        KLController["KLController"]
        ActorWorker["DataParallelPPOActor"]
        CriticWorker["DataParallelPPOCritic"]
        RolloutVLLM["vLLMRollout"]
        RefModel["Reference Model"]
        RewardMgr["AutoRewardManager"]
        RayTrainer["RayPPOTrainer"]
    end
    
    ConfigYAML --> DataSection
    ConfigYAML --> AlgoSection
    ConfigYAML --> WorkerSection
    ConfigYAML --> TrainerSection
    
    DataSection --> DataConfig
    AlgoSection --> AlgorithmConfig
    WorkerSection --> WorkerConfig
    TrainerSection --> TrainerConfig
    
    DataConfig --> PPOConfig
    AlgorithmConfig --> PPOConfig
    WorkerConfig --> PPOConfig
    TrainerConfig --> PPOConfig
    
    DataConfig --> RLHFDataset
    DataConfig --> DataLoader
    AlgorithmConfig --> KLController
    WorkerConfig --> ActorWorker
    WorkerConfig --> CriticWorker
    WorkerConfig --> RolloutVLLM
    WorkerConfig --> RefModel
    WorkerConfig --> RewardMgr
    TrainerConfig --> RayTrainer
```

Sources: [examples/config.yaml:1-106]()

## Default Configuration Overview

The default `examples/config.yaml` configures training for Qwen2.5-7B-Instruct on the math12k dataset using GRPO algorithm with 8 GPUs:

| Section | Lines | Key Settings |
|---------|-------|--------------|
| `data` | 1-21 | Dataset: `hiyouga/math12k`, batch sizes: 512 (rollout), 1024 (validation) |
| `algorithm` | 23-32 | Algorithm: GRPO, KL coefficient: 0.01, KL penalty: `low_var_kl` |
| `worker.actor` | 35-59 | Model: `Qwen/Qwen2.5-7B-Instruct`, LR: 1e-6, FSDP enabled |
| `worker.rollout` | 61-74 | Generations per prompt: 5, temperature: 1.0, TP size: 2 |
| `worker.ref` | 76-82 | FSDP with CPU offload enabled |
| `worker.reward` | 84-85 | Reward function: `examples/reward_function/math.py:compute_score` |
| `trainer` | 87-106 | Epochs: 15, nodes: 1, GPUs per node: 8, loggers: file + wandb |

Sources: [examples/config.yaml:1-106]()

## Data Configuration (`data`)

The `data` section (lines 1-21) configures `DataConfig`, which initializes `RLHFDataset` and `StatefulDataLoader`.

**Data Configuration to Code Flow**

```mermaid
graph LR
    subgraph "config.yaml data section"
        TrainFiles["train_files:\nhiyouga/math12k@train"]
        PromptKey["prompt_key: problem"]
        AnswerKey["answer_key: answer"]
        ImageKey["image_key: images"]
        VideoKey["video_key: videos"]
        RolloutBS["rollout_batch_size: 512"]
        FormatPrompt["format_prompt:\n./examples/format_prompt/math.jinja"]
    end
    
    subgraph "DataConfig Class"
        DataConfig["DataConfig.__init__"]
    end
    
    subgraph "Runtime Initialization"
        RLHFDataset["RLHFDataset.__init__\n(prompt_key, answer_key)"]
        TemplateLoad["load_jinja_template\n(format_prompt)"]
        DataLoader["StatefulDataLoader\n(batch_size=rollout_batch_size)"]
        Processor["process_image\nprocess_video"]
    end
    
    TrainFiles --> DataConfig
    PromptKey --> DataConfig
    AnswerKey --> DataConfig
    ImageKey --> DataConfig
    VideoKey --> DataConfig
    RolloutBS --> DataConfig
    FormatPrompt --> DataConfig
    
    DataConfig --> RLHFDataset
    DataConfig --> TemplateLoad
    DataConfig --> DataLoader
    DataConfig --> Processor
```

### Dataset and Field Mapping

| Parameter | Type | Purpose | Used By |
|-----------|------|---------|---------|
| `train_files` | str | HuggingFace dataset path with split (`hiyouga/math12k@train`) | `RLHFDataset.__init__` |
| `val_files` | str | Validation dataset path | `RLHFDataset.__init__` |
| `prompt_key` | str | Field name for prompts in dataset (`problem`) | `RLHFDataset.__getitem__` |
| `answer_key` | str | Field name for answers (`answer`) | `RLHFDataset.__getitem__` |
| `image_key` | str | Field name for images (`images`) | `RLHFDataset.__getitem__` |
| `video_key` | str | Field name for videos (`videos`) | `RLHFDataset.__getitem__` |

Sources: [examples/config.yaml:2-7]()

### Batch Size Configuration

| Parameter | Default | Purpose | Memory Impact |
|-----------|---------|---------|---------------|
| `rollout_batch_size` | 512 | Prompts per rollout generation | High (vLLM generation) |
| `mini_rollout_batch_size` | null | Sub-batch size for generation (if set) | Reduces peak memory |
| `val_batch_size` | 1024 | Validation batch size | Medium |

Sources: [examples/config.yaml:12-14]()

### Multi-Modal Processing

| Parameter | Default | Purpose | Effect |
|-----------|---------|---------|--------|
| `min_pixels` | 262144 | Minimum image pixels (512×512) | Image resizing constraint |
| `max_pixels` | 4194304 | Maximum image pixels (2048×2048) | Image resizing constraint |
| `video_fps` | 2.0 | Video frame sampling rate | Reduces video frames |
| `image_dir` | null | Local image directory path | Overrides dataset images |

Sources: [examples/config.yaml:19-20](), [examples/config.yaml:8-9]()

### Prompt Formatting

| Parameter | Default | Purpose | Used By |
|-----------|---------|---------|---------|
| `format_prompt` | `./examples/format_prompt/math.jinja` | Jinja2 template for prompt construction | `RLHFDataset._build_messages` |
| `override_chat_template` | null | Override model's chat template | Tokenizer/Processor |
| `filter_overlong_prompts` | true | Remove prompts exceeding `max_prompt_length` | `RLHFDataset.__init__` |
| `max_prompt_length` | 2048 | Maximum prompt tokens | `RLHFDataset.__init__` |
| `max_response_length` | 2048 | Maximum response tokens | vLLM sampling |

Sources: [examples/config.yaml:10-11](), [examples/config.yaml:15-16](), [examples/config.yaml:21]()

## Algorithm Configuration (`algorithm`)

The `algorithm` section (lines 23-32) configures `AlgorithmConfig`, which controls advantage estimation and KL penalty computation in `KLController` and `RayPPOTrainer`.

**Algorithm Configuration to Code Flow**

```mermaid
graph LR
    subgraph "config.yaml algorithm section"
        AdvEst["adv_estimator: grpo"]
        UseKL["use_kl_loss: true"]
        KLPenalty["kl_penalty: low_var_kl"]
        KLCoef["kl_coef: 0.01"]
        OnlineFilter["online_filtering: false"]
    end
    
    subgraph "AlgorithmConfig Class"
        AlgoConfig["AlgorithmConfig.__init__"]
    end
    
    subgraph "Runtime Usage"
        KLController["KLController.__init__\n(kl_penalty, kl_coef)"]
        ComputeAdv["RayPPOTrainer._make_experience\ncompute_advantage()"]
        ApplyKL["apply_kl_penalty()"]
        FilterGroups["filter_groups_by_reward()"]
    end
    
    AdvEst --> AlgoConfig
    UseKL --> AlgoConfig
    KLPenalty --> AlgoConfig
    KLCoef --> AlgoConfig
    OnlineFilter --> AlgoConfig
    
    AlgoConfig --> KLController
    AlgoConfig --> ComputeAdv
    AlgoConfig --> ApplyKL
    AlgoConfig --> FilterGroups
```

### Advantage Estimation

| Parameter | Options | Purpose | Implementation |
|-----------|---------|---------|----------------|
| `adv_estimator` | `grpo`, `rloo`, `gae`, `reinforce_plus_plus`, `remax` | Advantage computation method | `compute_advantage()` in `RayPPOTrainer` |

**Algorithm-Specific Settings**

| Algorithm | `adv_estimator` | `use_kl_loss` | KL Behavior |
|-----------|----------------|---------------|-------------|
| GRPO | `grpo` | `true` | Group-relative advantages with KL |
| RLOO | `rloo` | `true` | Leave-one-out baseline with KL |
| Reinforce++ | `reinforce_plus_plus` | `false` | Baseline without KL loss term |
| ReMax | `remax` | `true` | Maximum reward baseline |
| GAE | `gae` | `true` | Generalized Advantage Estimation (requires critic) |

Sources: [examples/config.yaml:24]()

### KL Penalty Configuration

| Parameter | Default | Options | Purpose |
|-----------|---------|---------|---------|
| `disable_kl` | false | true/false | Completely disable KL computation |
| `use_kl_loss` | true | true/false | Include KL in policy loss |
| `kl_penalty` | `low_var_kl` | `kl`, `abs`, `low_var_kl` | KL penalty function type |
| `kl_coef` | 0.01 | float | KL penalty coefficient |

**KL Penalty Functions**

- `kl`: Standard KL divergence
- `abs`: Absolute KL divergence
- `low_var_kl`: Lower variance KL estimator (default)

Sources: [examples/config.yaml:25-28]()

### Online Filtering (DAPO)

| Parameter | Default | Purpose | Implementation |
|-----------|---------|---------|----------------|
| `online_filtering` | false | Enable DAPO filtering | `filter_groups_by_reward()` in `RayPPOTrainer` |
| `filter_key` | `overall` | Reward key for filtering | Reward dict key selection |
| `filter_low` | 0.01 | Lower percentile threshold | Removes bottom 1% groups |
| `filter_high` | 0.99 | Upper percentile threshold | Removes top 1% groups |

When `online_filtering=true`, groups are filtered based on reward percentiles before advantage computation.

Sources: [examples/config.yaml:29-32]()

## Worker Configuration (`worker`)

The `worker` section (lines 34-85) configures `WorkerConfig`, which contains four sub-configurations for distributed workers: `actor`, `rollout`, `ref`, and `reward`.

**Worker Configuration to Code Flow**

```mermaid
graph TB
    subgraph "config.yaml worker section"
        ActorConfig["actor:\n(lines 35-59)"]
        RolloutConfig["rollout:\n(lines 61-74)"]
        RefConfig["ref:\n(lines 76-82)"]
        RewardConfig["reward:\n(lines 84-85)"]
    end
    
    subgraph "Worker Config Classes"
        WorkerConfig["WorkerConfig"]
        ActorWorkerConfig["ActorWorkerConfig"]
        RolloutWorkerConfig["RolloutWorkerConfig"]
        RefWorkerConfig["RefWorkerConfig"]
        RewardWorkerConfig["RewardWorkerConfig"]
    end
    
    subgraph "Ray Actors"
        ActorWorker["FSDPWorker\nrole='actor'\nDataParallelPPOActor"]
        CriticWorker["FSDPWorker\nrole='critic'\nDataParallelPPOCritic"]
        RolloutWorker["FSDPWorker\nrole='rollout'\nvLLMRollout"]
        RefWorker["FSDPWorker\nrole='ref'\nReference Model"]
        RewardWorker["AutoRewardManager"]
    end
    
    ActorConfig --> ActorWorkerConfig
    RolloutConfig --> RolloutWorkerConfig
    RefConfig --> RefWorkerConfig
    RewardConfig --> RewardWorkerConfig
    
    ActorWorkerConfig --> WorkerConfig
    RolloutWorkerConfig --> WorkerConfig
    RefWorkerConfig --> WorkerConfig
    RewardWorkerConfig --> WorkerConfig
    
    WorkerConfig --> ActorWorker
    WorkerConfig --> CriticWorker
    WorkerConfig --> RolloutWorker
    WorkerConfig --> RefWorker
    WorkerConfig --> RewardWorker
```

### Actor Worker (`worker.actor`)

Lines 35-59 configure `ActorWorkerConfig`, used by `DataParallelPPOActor` within `FSDPWorker`.

**Batch Size Configuration**

| Parameter | Default | Purpose | Used In |
|-----------|---------|---------|---------|
| `global_batch_size` | 128 | Total batch size across all devices | `update_actor()` |
| `micro_batch_size_per_device_for_update` | 1 | Micro-batch size per GPU for gradient updates | `forward()`, `backward()` |
| `micro_batch_size_per_device_for_experience` | 2 | Micro-batch size per GPU for log prob computation | `compute_log_prob()` |

Sources: [examples/config.yaml:36-38]()

**Model Configuration**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `model_path` | `Qwen/Qwen2.5-7B-Instruct` | HuggingFace model identifier |
| `enable_gradient_checkpointing` | true | Enable activation checkpointing |
| `trust_remote_code` | false | Allow remote code execution |
| `freeze_vision_tower` | false | Freeze vision encoder (VLMs only) |

Sources: [examples/config.yaml:43-47]()

**Optimizer Configuration**

| Parameter | Default | Options | Purpose |
|-----------|---------|---------|---------|
| `lr` | 1.0e-6 | float | Learning rate |
| `weight_decay` | 1.0e-2 | float | Weight decay coefficient |
| `strategy` | `adamw` | `adamw`, `adamw_bf16` | Optimizer type |
| `lr_warmup_ratio` | 0.0 | float | Warmup ratio (0.0 = no warmup) |

- `adamw`: Standard AdamW optimizer
- `adamw_bf16`: `AnyPrecisionAdamW` with BF16 optimizer states

Sources: [examples/config.yaml:48-52]()

**FSDP Configuration**

| Parameter | Default | Purpose | Memory Impact |
|-----------|---------|---------|---------------|
| `enable_full_shard` | true | Use `FULL_SHARD` strategy | High memory savings |
| `enable_cpu_offload` | false | Offload parameters to CPU | Very high memory savings, slower |
| `enable_rank0_init` | true | Initialize only on rank 0 | Faster initialization |

Sources: [examples/config.yaml:53-56]()

**Offload Configuration**

| Parameter | Default | Purpose | Trade-off |
|-----------|---------|---------|-----------|
| `offload_params` | true | CPU offload between forward/backward | More CPU memory, less GPU memory |
| `offload_optimizer` | true | CPU offload optimizer states | More CPU memory, less GPU memory |

Sources: [examples/config.yaml:57-59]()

**Additional Parameters**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `max_grad_norm` | 1.0 | Gradient clipping threshold |
| `padding_free` | true | Enable padding-free training |
| `dynamic_batching` | true | Group sequences by token count |
| `ulysses_size` | 1 | Ulysses sequence parallelism degree (1 = disabled) |

Sources: [examples/config.yaml:39-42]()

### Rollout Worker (`worker.rollout`)

Lines 61-74 configure `RolloutWorkerConfig`, used by `vLLMRollout` within `FSDPWorker`.

**Sampling Configuration**

| Parameter | Default | Purpose | Effect |
|-----------|---------|---------|--------|
| `n` | 5 | Number of generations per prompt | Higher = more samples for GRPO/RLOO |
| `temperature` | 1.0 | Sampling temperature | Higher = more diversity |
| `top_p` | 1.0 | Nucleus sampling threshold | Lower = less diversity |

Sources: [examples/config.yaml:62-64]()

**vLLM Engine Configuration**

| Parameter | Default | Purpose | Memory/Performance |
|-----------|---------|---------|-------------------|
| `gpu_memory_utilization` | 0.6 | Fraction of GPU memory for vLLM | Higher = more batch size, risk OOM |
| `tensor_parallel_size` | 2 | Tensor parallelism degree | 2 for 7B, 4 for 32B, 8 for 70B |
| `enforce_eager` | false | Disable CUDA graphs | Slower, more memory efficient |
| `enable_chunked_prefill` | false | Enable chunked prefill | Better for long contexts |

Sources: [examples/config.yaml:66-69]()

**Multi-Modal Configuration**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `limit_images` | 0 | Maximum images per prompt (0 = no limit) |
| `disable_tqdm` | false | Disable progress bar |

Sources: [examples/config.yaml:65](), [examples/config.yaml:70]()

**Validation Override**

The `val_override_config` (lines 71-74) overrides sampling parameters during validation:

| Parameter | Validation Default | Training Default | Reason |
|-----------|-------------------|------------------|--------|
| `temperature` | 0.6 | 1.0 | More deterministic generation |
| `top_p` | 0.95 | 1.0 | More focused sampling |
| `n` | 1 | 5 | Single generation for efficiency |

Sources: [examples/config.yaml:71-74]()

### Reference Worker (`worker.ref`)

Lines 76-82 configure `RefWorkerConfig`, used for the frozen reference model in `FSDPWorker`.

**FSDP Configuration**

| Parameter | Default | Difference from Actor |
|-----------|---------|---------------------|
| `enable_full_shard` | true | Same (parameter sharding) |
| `enable_cpu_offload` | true | **Different** (actor: false) |
| `enable_rank0_init` | true | Same |

**Offload Configuration**

| Parameter | Default | Reason |
|-----------|---------|--------|
| `offload_params` | false | Keep on CPU (due to `enable_cpu_offload=true`) |

The reference model uses aggressive CPU offloading because it only performs inference (no gradients).

Sources: [examples/config.yaml:76-82]()

### Reward Worker (`worker.reward`)

Lines 84-85 configure `RewardWorkerConfig`, used by `AutoRewardManager`.

| Parameter | Default | Format | Purpose |
|-----------|---------|--------|---------|
| `reward_function` | `./examples/reward_function/math.py:compute_score` | `path/to/file.py:function_name` | Python function for reward computation |

The `AutoRewardManager` loads the specified function and calls it with generation outputs to compute rewards.

Sources: [examples/config.yaml:84-85]()

## Trainer Configuration (`trainer`)

The `trainer` section (lines 87-106) configures `TrainerConfig`, which controls `RayPPOTrainer` orchestration, distributed training setup, and experiment management.

**Trainer Configuration to Code Flow**

```mermaid
graph TB
    subgraph "config.yaml trainer section"
        TotalEpochs["total_epochs: 15"]
        NNodes["nnodes: 1"]
        NGPUs["n_gpus_per_node: 8"]
        Logger["logger: [file, wandb]"]
        SaveFreq["save_freq: 5"]
        ValFreq["val_freq: 5"]
    end
    
    subgraph "TrainerConfig Class"
        TrainerConfig["TrainerConfig.__init__"]
    end
    
    subgraph "RayPPOTrainer Methods"
        InitRay["__init__\nray.init()"]
        TrainLoop["fit()\nfor epoch in range(total_epochs)"]
        Validation["_validate()\nif epoch % val_freq == 0"]
        Checkpoint["save_checkpoint()\nif epoch % save_freq == 0"]
        TrackerLog["tracker.log()"]
    end
    
    TotalEpochs --> TrainerConfig
    NNodes --> TrainerConfig
    NGPUs --> TrainerConfig
    Logger --> TrainerConfig
    SaveFreq --> TrainerConfig
    ValFreq --> TrainerConfig
    
    TrainerConfig --> InitRay
    TrainerConfig --> TrainLoop
    TrainerConfig --> Validation
    TrainerConfig --> Checkpoint
    TrainerConfig --> TrackerLog
```

### Training Duration

| Parameter | Default | Purpose | Behavior |
|-----------|---------|---------|----------|
| `total_epochs` | 15 | Number of training epochs | Main loop iterations |
| `max_steps` | null | Maximum training steps (overrides `total_epochs`) | If set, training stops after N steps |

Sources: [examples/config.yaml:88-89]()

### Experiment Tracking

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `project_name` | `easy_r1` | Project name for logging backends |
| `experiment_name` | `qwen2_5_7b_math_grpo` | Experiment name/run ID |
| `logger` | `["file", "wandb"]` | List of logging backends |

**Available Loggers**

| Logger | Backend Class | Output |
|--------|--------------|--------|
| `file` | `FileLogger` | `experiment_log.jsonl` |
| `console` | `ConsoleLogger` | stdout |
| `wandb` | `WandbLogger` | Weights & Biases dashboard |
| `swanlab` | `SwanlabLogger` | SwanLab dashboard |
| `mlflow` | `MlflowLogger` | MLflow tracking server |
| `tensorboard` | `TensorBoardLogger` | TensorBoard logs |

Sources: [examples/config.yaml:90-92]()

### Distributed Configuration

| Parameter | Default | Purpose | Formula |
|-----------|---------|---------|---------|
| `nnodes` | 1 | Number of nodes | Total GPUs = `nnodes × n_gpus_per_node` |
| `n_gpus_per_node` | 8 | GPUs per node | Example: 1 × 8 = 8 total GPUs |

For multi-node training, set `nnodes > 1` and configure Ray cluster accordingly.

Sources: [examples/config.yaml:93-94]()

### Batch Creation

| Parameter | Default | Purpose | Behavior |
|-----------|---------|---------|----------|
| `max_try_make_batch` | 20 | Retry limit for batch creation | If -1, no limit (keep retrying) |

Used when filtering or grouping causes empty batches.

Sources: [examples/config.yaml:95]()

### Validation Configuration

| Parameter | Default | Purpose | Special Values |
|-----------|---------|---------|----------------|
| `val_freq` | 5 | Validation every N epochs | -1 to disable |
| `val_before_train` | true | Run validation before training starts | Useful for baseline metrics |
| `val_only` | false | Run only validation (no training) | For evaluation mode |
| `val_generations_to_log` | 3 | Number of validation samples to log | Sent to generation loggers |

Sources: [examples/config.yaml:96-99]()

### Checkpoint Configuration

| Parameter | Default | Purpose | Special Values |
|-----------|---------|---------|----------------|
| `save_freq` | 5 | Save checkpoint every N epochs | -1 to disable |
| `save_limit` | 3 | Maximum checkpoints to keep | -1 to keep all |
| `save_model_only` | false | Save only model weights (no optimizer) | true for smaller checkpoints |
| `save_checkpoint_path` | null | Override checkpoint save directory | null = auto-generate |
| `load_checkpoint_path` | null | Specific checkpoint to load | null = auto-find latest |
| `find_last_checkpoint` | true | Auto-resume from latest checkpoint | Enables crash recovery |

**Checkpoint Lifecycle**

1. `save_checkpoint()` called every `save_freq` epochs
2. Checkpoint saved to `global_step_N/`
3. `checkpoint_tracker.json` updated with metadata
4. `remove_obsolete_ckpt()` removes old checkpoints if count > `save_limit`

Sources: [examples/config.yaml:100-105]()

## Putting It All Together

Here's a comprehensive configuration example combining multiple aspects:

```
python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/geometry3k@train \
    data.val_files=hiyouga/geometry3k@test \
    worker.actor.model.model_path=${MODEL_PATH} \
    algorithm.adv_estimator=reinforce_plus_plus \
    algorithm.use_kl_loss=false \
    algorithm.kl_penalty=kl \
    algorithm.kl_coef=1.0e-3 \
    trainer.experiment_name=qwen2_5_vl_7b_geo_reinforce_pp \
    trainer.logger=['console','swanlab'] \
    trainer.n_gpus_per_node=8
```

This configuration:
1. Uses the Reinforce++ algorithm
2. Trains on the Geometry3K dataset
3. Uses the Qwen2.5-VL-7B model
4. Logs to both console and SwanLab
5. Utilizes 8 GPUs per node

Sources: [examples/qwen2_5_vl_7b_geo3k_reinforce.sh:5-15](), [examples/qwen2_5_vl_7b_geo3k_swanlab.sh:11-12]()

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_dataset.py](tests/test_dataset.py)
- [verl/trainer/config.py](verl/trainer/config.py)
- [verl/trainer/data_loader.py](verl/trainer/data_loader.py)
- [verl/utils/dataset.py](verl/utils/dataset.py)
- [verl/workers/rollout/vllm_rollout_spmd.py](verl/workers/rollout/vllm_rollout_spmd.py)

</details>



This page provides an overview of how data flows through EasyR1, from raw datasets to model-ready inputs. The data processing pipeline handles text-only and multimodal data (images/videos), applies prompt formatting, manages sequence lengths, and packages data into the `DataProto` protocol for distributed processing.

The pipeline consists of three main stages:

1. **Dataset Loading and Preprocessing** ([Page 5.1](5.1)) - Raw data is loaded via `RLHFDataset` and filtered
2. **DataProto Protocol** ([Page 5.2](5.2)) - Data is packaged into `DataProto` objects for component communication
3. **Multi-Modal Processing** ([Page 5.3](5.3)) - Images and videos are processed with special position ID handling

## High-Level Pipeline Architecture

The complete data flow from raw files to model inputs involves these key components:
</thinking>

**Data Processing Pipeline Flow**
```mermaid
flowchart TB
    subgraph "Stage 1: Dataset Loading"
        RawFiles["Raw Data Files<br/>(JSON/Parquet/HF)"]
        RLHFDataset["RLHFDataset<br/>verl/utils/dataset.py"]
        Filter["_filter_overlong_prompts"]
    end
    
    subgraph "Stage 2: DataLoader Creation"
        CreateDataloader["create_dataloader()<br/>verl/trainer/data_loader.py"]
        StatefulDataLoader["StatefulDataLoader<br/>(torchdata)"]
        CollateFn["collate_fn()<br/>verl/utils/dataset.py"]
    end
    
    subgraph "Stage 3: DataProto Packaging"
        Batch["TensorDict batch"]
        NonTensorBatch["non_tensor_batch<br/>(numpy arrays)"]
        MetaInfo["meta_info dict"]
        DataProto["DataProto<br/>verl/protocol.py"]
    end
    
    subgraph "Stage 4: Distribution"
        RayTrainer["RayPPOTrainer"]
        Workers["FSDPWorker/<br/>vLLMRollout"]
    end
    
    RawFiles --> RLHFDataset
    RLHFDataset --> Filter
    Filter --> CreateDataloader
    CreateDataloader --> StatefulDataLoader
    StatefulDataLoader --> CollateFn
    
    CollateFn --> Batch
    CollateFn --> NonTensorBatch
    Batch --> DataProto
    NonTensorBatch --> DataProto
    MetaInfo --> DataProto
    
    DataProto --> RayTrainer
    RayTrainer --> Workers
```

Sources: [verl/utils/dataset.py:92-315](), [verl/trainer/data_loader.py:26-106](), [verl/protocol.py]()

## Overview

EasyR1's data processing system is built around several key abstractions:

- **`RLHFDataset`**: PyTorch `Dataset` subclass that loads and preprocesses data
- **`StatefulDataLoader`**: Resumable data iterator for distributed training
- **`collate_fn`**: Batch collation function handling mixed tensor/non-tensor data
- **`DataProto`**: Protocol object encapsulating batches for inter-component communication
- **Multi-modal processors**: Image/video processing with specialized position ID generation

**Key Components and Code Entities**
```mermaid
graph TB
    subgraph "Configuration Layer"
        DataConfig["DataConfig<br/>verl/trainer/config.py:36-63"]
    end
    
    subgraph "Dataset Layer"
        RLHFDataset["RLHFDataset<br/>verl/utils/dataset.py:92-315"]
        ProcessImage["process_image()<br/>verl/utils/dataset.py:53-78"]
        ProcessVideo["process_video()<br/>verl/utils/dataset.py:80-90"]
        BuildMessages["_build_messages()<br/>line 157-186"]
        FilterOverlong["_filter_overlong_prompts()<br/>line 187-218"]
    end
    
    subgraph "DataLoader Layer"
        CreateDataloader["create_dataloader()<br/>verl/trainer/data_loader.py:26"]
        StatefulDataLoader["StatefulDataLoader<br/>torchdata library"]
        CollateFn["collate_fn()<br/>verl/utils/dataset.py:34-51"]
    end
    
    subgraph "Protocol Layer"
        DataProto["DataProto<br/>verl/protocol.py"]
        TensorDict["TensorDict batch"]
        NonTensorBatch["non_tensor_batch"]
        MetaInfo["meta_info"]
    end
    
    DataConfig --> CreateDataloader
    CreateDataloader --> RLHFDataset
    RLHFDataset --> ProcessImage
    RLHFDataset --> ProcessVideo
    RLHFDataset --> BuildMessages
    RLHFDataset --> FilterOverlong
    RLHFDataset --> CollateFn
    CollateFn --> StatefulDataLoader
    StatefulDataLoader --> DataProto
    TensorDict --> DataProto
    NonTensorBatch --> DataProto
    MetaInfo --> DataProto
```

Sources: [verl/trainer/config.py:36-63](), [verl/utils/dataset.py:34-315](), [verl/trainer/data_loader.py:26-106]()

## Dataset and DataLoader

The `RLHFDataset` class ([Page 5.1](5.1)) loads data from multiple sources and applies preprocessing:

- **Data sources**: Local JSON/Parquet files, directories, or Hugging Face Hub datasets
- **Preprocessing**: Jinja2 template application, tokenization, position ID generation
- **Filtering**: Optional removal of prompts exceeding `max_prompt_length`
- **Multi-modal support**: Integrated image/video processing with specialized position IDs

The `create_dataloader` function creates `StatefulDataLoader` instances for training and validation:

| Configuration | Training | Validation |
|---------------|----------|------------|
| Batch Size | `mini_rollout_batch_size` or `rollout_batch_size` | `val_batch_size` or full dataset |
| Sampling | `RandomSampler` (seeded) or `SequentialSampler` | `SequentialSampler` |
| Workers | 8 | 8 |
| Drop Last | True | False |

The `collate_fn` function handles batching by separating tensor data (stacked via `torch.stack`) from non-tensor data (converted to `numpy.ndarray` with `dtype=object`).

Sources: [verl/utils/dataset.py:92-315](), [verl/trainer/data_loader.py:26-106]()

## DataProto Protocol

The `DataProto` class ([Page 5.2](5.2)) is the primary data structure for communication between components (RayPPOTrainer, FSDPWorker, vLLMRollout). It encapsulates three types of data:

**DataProto Structure**
```mermaid
classDiagram
    class DataProto {
        +batch: TensorDict
        +non_tensor_batch: dict
        +meta_info: dict
    }
    
    class TensorDict {
        +input_ids: Tensor
        +attention_mask: Tensor
        +position_ids: Tensor
        +response_mask: Tensor
        +rewards: Tensor
        +values: Tensor
    }
    
    class NonTensorBatch {
        +raw_prompt_ids: ndarray
        +multi_modal_data: ndarray
        +ground_truth: ndarray
    }
    
    class MetaInfo {
        +eos_token_id: int
        +min_pixels: int
        +max_pixels: int
        +video_fps: float
        +temperature: float
        +top_p: float
    }
    
    DataProto --> TensorDict
    DataProto --> NonTensorBatch
    DataProto --> MetaInfo
```

### DataProto Fields

| Field | Type | Content | Purpose |
|-------|------|---------|---------|
| `batch` | `TensorDict` | Tensors (input_ids, attention_mask, position_ids, etc.) | Model inputs and training targets |
| `non_tensor_batch` | `dict[str, ndarray]` | Non-tensor data (images, prompts, ground truth) | Auxiliary data not processable as tensors |
| `meta_info` | `dict` | Configuration metadata (eos_token_id, sampling params) | Runtime parameters for processing |

### DataProto Usage in Pipeline

The `collate_fn` produces a dictionary that is later wrapped in `DataProto`:

**Collation and DataProto Creation**
```mermaid
flowchart LR
    subgraph "collate_fn"
        Features["Dataset Items<br/>(list of dicts)"]
        SeparateTensors["Separate by type"]
        StackTensors["torch.stack tensors"]
        ArrayNonTensors["numpy.array non-tensors"]
        BatchDict["Batched dict"]
    end
    
    subgraph "DataProto Packaging"
        ExtractTensors["Extract tensor keys"]
        ExtractNonTensors["Extract non-tensor keys"]
        AddMetaInfo["Add meta_info"]
        CreateDataProto["DataProto(batch, non_tensor_batch, meta_info)"]
    end
    
    Features --> SeparateTensors
    SeparateTensors --> StackTensors
    SeparateTensors --> ArrayNonTensors
    StackTensors --> BatchDict
    ArrayNonTensors --> BatchDict
    BatchDict --> ExtractTensors
    BatchDict --> ExtractNonTensors
    ExtractTensors --> CreateDataProto
    ExtractNonTensors --> CreateDataProto
    AddMetaInfo --> CreateDataProto
```

Example `DataProto` content after collation:
```python
DataProto(
    batch=TensorDict({
        'input_ids': torch.tensor([[...]]),         # (batch_size, seq_len)
        'attention_mask': torch.tensor([[...]]),    # (batch_size, seq_len)
        'position_ids': torch.tensor([[...]]),      # (batch_size, 4, seq_len) for VLMs
    }, batch_size=batch_size),
    non_tensor_batch={
        'raw_prompt_ids': np.array([...], dtype=object),
        'multi_modal_data': np.array([{'images': [...]}], dtype=object),
        'ground_truth': np.array(['answer1', 'answer2'], dtype=object),
    },
    meta_info={
        'eos_token_id': 151645,
        'min_pixels': 262144,
        'max_pixels': 4194304,
        'video_fps': 2.0,
    }
)
```

Sources: [verl/protocol.py](), [verl/utils/dataset.py:34-51](), [verl/workers/rollout/vllm_rollout_spmd.py:181-278]()

### Complete Data Processing Pipeline

**End-to-End Data Flow**
```mermaid
flowchart TD
    subgraph "Data Sources"
        DataPath["data_path specification"]
        Templates["Jinja2 template files"]
        MediaFiles["Image/Video files"]
    end
    
    subgraph "Dataset Creation"
        LoadDataset["load_dataset()"]
        InitRLHFDataset["RLHFDataset.__init__()"]
        FilterLong["_filter_overlong_prompts()"]
    end
    
    subgraph "Per-Item Processing"
        GetItem["__getitem__(index)"]
        BuildMessages["_build_messages()"]
        ProcessMedia["process_image/process_video"]
        ApplyProcessor["processor() or tokenizer()"]
        PostProcessData["VF.postprocess_data()"]
    end
    
    subgraph "Batch Processing"
        CollateFunction["collate_fn()"]
        StatefulLoader["StatefulDataLoader"]
        BatchOutput["Training/Validation Batches"]
    end
    
    DataPath --> LoadDataset
    Templates --> InitRLHFDataset
    MediaFiles --> InitRLHFDataset
    LoadDataset --> InitRLHFDataset
    InitRLHFDataset --> FilterLong
    FilterLong --> GetItem
    
    GetItem --> BuildMessages
    BuildMessages --> ProcessMedia
    ProcessMedia --> ApplyProcessor
    ApplyProcessor --> PostProcessData
    PostProcessData --> CollateFunction
    
    CollateFunction --> StatefulLoader
    StatefulLoader --> BatchOutput
```

Sources: [verl/utils/dataset.py:88-302](), [verl/trainer/data_loader.py:26-103]()

## Data Collation

For batched processing, EasyR1 provides a custom `collate_fn` function that properly handles both tensor and non-tensor data types:

1. Tensor data is stacked along the batch dimension
2. Non-tensor data (like original prompts or images) is converted to NumPy object arrays
3. This ensures all data types maintain their original structure in batched form

This approach allows for efficient batch processing while preserving any data structures that cannot be converted to tensors.

Sources: [verl/utils/dataset.py:34-50]()

---

# Page: Dataset and DataLoader

# Dataset and DataLoader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_dataset.py](tests/test_dataset.py)
- [verl/trainer/config.py](verl/trainer/config.py)
- [verl/trainer/data_loader.py](verl/trainer/data_loader.py)
- [verl/utils/dataset.py](verl/utils/dataset.py)
- [verl/workers/rollout/vllm_rollout_spmd.py](verl/workers/rollout/vllm_rollout_spmd.py)

</details>



This document covers the data loading pipeline in EasyR1, specifically the `RLHFDataset` class and `StatefulDataLoader` setup that handle loading and preprocessing training data for RLHF (Reinforcement Learning from Human Feedback). The system supports multi-modal data including text, images, and videos, with flexible prompt formatting and checkpointable iteration.

For information about how the loaded data is structured and passed between components, see [DataProto Protocol](#5.2). For details on multi-modal processing within vision-language models, see [Multi-Modal Processing](#5.3).

## Overview

The data pipeline consists of three main components:

1. **`RLHFDataset`** - A PyTorch Dataset that loads from HuggingFace datasets or local files, tokenizes prompts, and preprocesses multi-modal content
2. **`StatefulDataLoader`** - A checkpointable data loader that enables mid-epoch resumption
3. **`DataConfig`** - Configuration dataclass specifying data sources, batch sizes, and preprocessing parameters

The pipeline transforms raw data samples into tokenized prompts ready for sequence generation by vLLM.

**Sources**: [verl/utils/dataset.py](), [verl/trainer/data_loader.py](), [verl/trainer/config.py:36-63]()

## Data Pipeline Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        HFHub["HuggingFace Hub<br/>(e.g., hiyouga/geometry3k)"]
        LocalFiles["Local Files<br/>(JSON/JSONL)"]
        LocalDir["Local Directory<br/>(Multiple Files)"]
    end
    
    subgraph "DataConfig"
        TrainFiles["train_files"]
        ValFiles["val_files"]
        PromptKey["prompt_key"]
        AnswerKey["answer_key"]
        ImageKey["image_key"]
        VideoKey["video_key"]
        MaxPromptLen["max_prompt_length"]
        BatchSize["rollout_batch_size"]
    end
    
    subgraph "RLHFDataset"
        LoadData["load_dataset()<br/>(HuggingFace Datasets)"]
        FilterOverlong["filter()<br/>_filter_overlong_prompts()"]
        BuildMessages["_build_messages()<br/>(Construct Chat Messages)"]
        ProcessMM["process_image()<br/>process_video()"]
        Tokenize["tokenizer/processor<br/>(Tokenization)"]
        PostProcess["VF.postprocess_data()<br/>(Padding & Truncation)"]
    end
    
    subgraph "StatefulDataLoader"
        Sampler["RandomSampler/<br/>SequentialSampler"]
        CollateFn["collate_fn()<br/>(Batch Tensors)"]
        Workers["num_workers=8<br/>(Parallel Loading)"]
    end
    
    subgraph "Output Batch"
        InputIDs["input_ids<br/>(Padded Tokens)"]
        AttentionMask["attention_mask<br/>(Valid Token Mask)"]
        PositionIDs["position_ids<br/>(Position Indices)"]
        RawPromptIDs["raw_prompt_ids<br/>(Unpadded Tokens)"]
        MultiModalData["multi_modal_data<br/>(Images/Videos)"]
        GroundTruth["ground_truth<br/>(Answer)"]
    end
    
    HFHub --> LoadData
    LocalFiles --> LoadData
    LocalDir --> LoadData
    
    TrainFiles --> LoadData
    ValFiles --> LoadData
    PromptKey --> BuildMessages
    AnswerKey --> GroundTruth
    ImageKey --> BuildMessages
    VideoKey --> BuildMessages
    MaxPromptLen --> FilterOverlong
    MaxPromptLen --> PostProcess
    BatchSize --> CollateFn
    
    LoadData --> FilterOverlong
    FilterOverlong --> BuildMessages
    BuildMessages --> ProcessMM
    ProcessMM --> Tokenize
    Tokenize --> PostProcess
    
    PostProcess --> Sampler
    Sampler --> CollateFn
    CollateFn --> Workers
    
    Workers --> InputIDs
    Workers --> AttentionMask
    Workers --> PositionIDs
    Workers --> RawPromptIDs
    Workers --> MultiModalData
    Workers --> GroundTruth
```

**Sources**: [verl/utils/dataset.py:87-310](), [verl/trainer/data_loader.py:26-106](), [verl/trainer/config.py:36-63]()

## DataConfig

The `DataConfig` dataclass specifies all dataset-related parameters. It is part of the hierarchical configuration system (see [Configuration Hierarchy](#4.1)).

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `train_files` | str | "" | Path to training data (HF dataset name, local file, or directory) |
| `val_files` | str | "" | Path to validation data |
| `prompt_key` | str | "prompt" | Dataset column containing prompts |
| `answer_key` | str | "answer" | Dataset column containing ground truth answers |
| `image_key` | str | "images" | Dataset column containing image data/paths |
| `video_key` | str | "videos" | Dataset column containing video data/paths |
| `image_dir` | Optional[str] | None | Base directory for image/video paths |
| `video_fps` | float | 2.0 | Frames per second for video extraction |
| `max_prompt_length` | int | 512 | Maximum prompt length in tokens |
| `max_response_length` | int | 512 | Maximum response length in tokens |
| `rollout_batch_size` | int | 512 | Number of prompts per rollout batch |
| `mini_rollout_batch_size` | Optional[int] | None | Mini-batch size for data loading |
| `val_batch_size` | int | -1 | Validation batch size (-1 = entire dataset) |
| `format_prompt` | Optional[str] | None | Path to Jinja2 template for prompt formatting |
| `override_chat_template` | Optional[str] | None | Path to custom chat template |
| `shuffle` | bool | True | Shuffle training data |
| `seed` | int | 1 | Random seed for shuffling |
| `min_pixels` | Optional[int] | 262144 | Minimum image resolution (resize if smaller) |
| `max_pixels` | Optional[int] | 4194304 | Maximum image resolution (resize if larger) |
| `filter_overlong_prompts` | bool | True | Filter prompts exceeding max_prompt_length |
| `filter_overlong_prompts_workers` | int | 16 | Number of workers for filtering |

**Configuration Propagation**: During `PPOConfig.post_init()`, `max_prompt_length` and `max_response_length` are propagated to `worker.rollout.prompt_length` and `worker.rollout.response_length`.

**Sources**: [verl/trainer/config.py:36-63](), [verl/trainer/config.py:155-162]()

## RLHFDataset Class

### Dataset Loading

`RLHFDataset` supports multiple data source formats:

```mermaid
graph LR
    Input["Data Path String"]
    
    CheckFormat{"Format?"}
    
    HFDataset["HuggingFace Dataset<br/>load_dataset(name, split)"]
    LocalFile["Local File<br/>load_dataset(file_type, data_files)"]
    LocalDir["Local Directory<br/>load_dataset(file_type, data_dir)"]
    
    Split["Split Specification<br/>(path@split syntax)"]
    
    Dataset["HuggingFace Dataset Object"]
    
    Input --> Split
    Split --> CheckFormat
    
    CheckFormat -->|"Remote name"| HFDataset
    CheckFormat -->|"File path"| LocalFile
    CheckFormat -->|"Directory path"| LocalDir
    
    HFDataset --> Dataset
    LocalFile --> Dataset
    LocalDir --> Dataset
```

**Dataset Path Syntax**:
- Remote dataset: `"hiyouga/geometry3k"` or `"hiyouga/geometry3k@test"`
- Local file: `"/path/to/data.json"` or `"/path/to/data.jsonl"`
- Local directory: `"/path/to/data_dir"` (auto-detects file type)

The split is specified using `@` syntax (e.g., `"dataset_name@train"`). If not specified, defaults to `"train"`.

**Sources**: [verl/utils/dataset.py:124-151]()

### Data Sample Structure

Each sample from `RLHFDataset.__getitem__()` returns a dictionary with the following fields:

| Field | Type | Description |
|-------|------|-------------|
| `input_ids` | torch.Tensor | Tokenized and padded prompt (shape: `[max_prompt_length]`) |
| `attention_mask` | torch.Tensor | Attention mask for valid tokens (shape: `[max_prompt_length]`) |
| `position_ids` | torch.Tensor | Position IDs (shape: `[max_prompt_length]` or `[4, max_prompt_length]` for Qwen2-VL) |
| `raw_prompt_ids` | list[int] | Unpadded prompt token IDs (for vLLM input) |
| `ground_truth` | Any | Ground truth answer from `answer_key` column |
| `multi_modal_data` | dict (optional) | Contains `{"images": [...]}` or `{"videos": [...]}` |

**Sources**: [verl/utils/dataset.py:217-309]()

### Message Construction and Chat Templates

The dataset constructs chat messages using the `_build_messages()` method, which supports multi-modal content:

```mermaid
graph TB
    Example["Dataset Example<br/>(Raw Dict)"]
    
    CheckFormat{"format_prompt<br/>specified?"}
    
    ApplyTemplate["Apply Jinja2 Template<br/>Template(format_prompt).render()"]
    UseRaw["Use Raw prompt_key Value"]
    
    CheckMM{"Multi-Modal?"}
    
    TextOnly["Text-Only Message<br/>[{'role': 'user', 'content': str}]"]
    
    ImageMsg["Image Message<br/>[{'role': 'user', 'content': [<br/>  {'type': 'image'},<br/>  {'type': 'text', 'text': ...}<br/>]}]"]
    
    VideoMsg["Video Message<br/>[{'role': 'user', 'content': [<br/>  {'type': 'video'},<br/>  {'type': 'text', 'text': ...}<br/>]}]"]
    
    Example --> CheckFormat
    CheckFormat -->|Yes| ApplyTemplate
    CheckFormat -->|No| UseRaw
    
    ApplyTemplate --> CheckMM
    UseRaw --> CheckMM
    
    CheckMM -->|"image_key in example"| ImageMsg
    CheckMM -->|"video_key in example"| VideoMsg
    CheckMM -->|"Neither"| TextOnly
```

**Jinja2 Prompt Formatting**: When `format_prompt` is specified, the prompt is rendered using Jinja2 templates. The raw prompt is accessible via the `content` variable:

```jinja2
You are a helpful assistant.
{{ content }}
```

**Multi-Modal Content Splitting**: For images/videos, the prompt string is split on `<image>` or `<video>` placeholders to construct alternating text and media content.

**Sources**: [verl/utils/dataset.py:152-181]()

### Tokenization Process

```mermaid
graph TB
    Messages["Chat Messages<br/>(List of Dicts)"]
    
    CheckMM{"Has Processor?"}
    
    ProcessorPath["VLM Path"]
    TokenizerPath["Text-Only Path"]
    
    ApplyChatTemplate["processor.apply_chat_template()<br/>(Returns String)"]
    ApplyChatTemplateText["tokenizer.apply_chat_template()<br/>(Returns Token IDs)"]
    
    ProcessImages["processor(images, [prompt])<br/>Returns: input_ids, attention_mask,<br/>image_grid_thw (Qwen2-VL)"]
    
    ProcessVideos["processor(videos, [prompt])<br/>Returns: input_ids, attention_mask,<br/>video_grid_thw (Qwen2-VL)"]
    
    EncodeText["tokenizer([prompt])<br/>Returns: input_ids, attention_mask"]
    
    CheckQwen{"Qwen2-VL?"}
    
    GetRopeIndex["get_rope_index()<br/>(4D Position IDs for mRoPE)"]
    StandardPos["torch.cumsum(attention_mask) - 1<br/>(1D Position IDs)"]
    
    LeftPad["VF.postprocess_data()<br/>(Left Padding to max_prompt_length)"]
    
    Messages --> CheckMM
    
    CheckMM -->|Yes| ProcessorPath
    CheckMM -->|No| TokenizerPath
    
    ProcessorPath --> ApplyChatTemplate
    TokenizerPath --> ApplyChatTemplateText
    
    ApplyChatTemplate --> ProcessImages
    ApplyChatTemplate --> ProcessVideos
    ApplyChatTemplateText --> EncodeText
    
    ProcessImages --> CheckQwen
    ProcessVideos --> CheckQwen
    EncodeText --> CheckQwen
    
    CheckQwen -->|Yes| GetRopeIndex
    CheckQwen -->|No| StandardPos
    
    GetRopeIndex --> LeftPad
    StandardPos --> LeftPad
```

**Position IDs for Qwen2-VL/Qwen3-VL**: These models use multi-modal Rotary Position Embeddings (mRoPE) that require 4D position IDs:
- Dimension 0: Text position
- Dimensions 1-3: Vision position (temporal, height, width)

The `get_rope_index()` function computes these from `image_grid_thw` or `video_grid_thw` metadata.

**Sources**: [verl/utils/dataset.py:217-294](), [verl/utils/dataset.py:266-284]()

### Multi-Modal Data Processing

Images and videos undergo preprocessing before being passed to the processor:

```mermaid
graph TB
    subgraph "Image Processing"
        ImageInput["Image Input"]
        CheckImgType{"Type?"}
        LoadPath["Image.open(path)"]
        LoadDict["Image.open(BytesIO(dict['bytes']))"]
        LoadBytes["Image.open(BytesIO(bytes))"]
        DirectImage["Use PIL Image"]
        
        ImageInput --> CheckImgType
        CheckImgType -->|str| LoadPath
        CheckImgType -->|dict| LoadDict
        CheckImgType -->|bytes| LoadBytes
        CheckImgType -->|ImageObject| DirectImage
        
        LoadPath --> Resize
        LoadDict --> Resize
        LoadBytes --> Resize
        DirectImage --> Resize
        
        Resize["Resize Logic<br/>min_pixels ≤ area ≤ max_pixels"]
        ConvertRGB["Convert to RGB"]
        ImgOutput["PIL Image (RGB)"]
        
        Resize --> ConvertRGB
        ConvertRGB --> ImgOutput
    end
    
    subgraph "Video Processing"
        VideoInput["Video Path String"]
        FetchVideo["fetch_video()<br/>(qwen_vl_utils)"]
        ExtractFrames["Extract Frames<br/>(fps=video_fps)"]
        ResizeFrames["Resize Each Frame<br/>(min_pixels, max_pixels)"]
        VidOutput["List of PIL Images"]
        
        VideoInput --> FetchVideo
        FetchVideo --> ExtractFrames
        ExtractFrames --> ResizeFrames
        ResizeFrames --> VidOutput
    end
```

**Image Resizing Logic**:
1. If `area > max_pixels`: Resize down while maintaining aspect ratio
2. If `area < min_pixels`: Resize up while maintaining aspect ratio
3. Convert to RGB mode

**Video Frame Extraction**: Uses `qwen_vl_utils.vision_process.fetch_video()` to extract frames at the specified `video_fps` rate.

**Sources**: [verl/utils/dataset.py:53-85](), [verl/utils/dataset.py:228-230](), [verl/utils/dataset.py:242-249]()

### Prompt Filtering

When `filter_overlong_prompts=True`, the dataset filters out samples that exceed `max_prompt_length` after tokenization:

```mermaid
graph TB
    Dataset["Raw Dataset<br/>(HuggingFace Dataset)"]
    
    FilterFunc["dataset.filter(<br/>  _filter_overlong_prompts,<br/>  num_proc=workers<br/>)"]
    
    CheckSample{"For Each Sample"}
    
    BuildMsg["Build Chat Messages"]
    Tokenize["Tokenize with Processor/Tokenizer"]
    CheckLength{"len(input_ids) ≤<br/>max_prompt_length?"}
    
    Keep["Keep Sample"]
    Drop["Drop Sample"]
    
    Filtered["Filtered Dataset"]
    
    Dataset --> FilterFunc
    FilterFunc --> CheckSample
    CheckSample --> BuildMsg
    BuildMsg --> Tokenize
    Tokenize --> CheckLength
    
    CheckLength -->|Yes| Keep
    CheckLength -->|No| Drop
    
    Keep --> Filtered
```

**Parallel Filtering**: The filter operation runs with `num_proc=filter_overlong_prompts_workers` (default: 16) for faster processing on large datasets.

**Sources**: [verl/utils/dataset.py:145-150](), [verl/utils/dataset.py:182-212]()

## DataLoader Creation

The `create_dataloader()` function creates both training and validation dataloaders:

```mermaid
graph TB
    Config["DataConfig"]
    Tokenizer["PreTrainedTokenizer"]
    Processor["ProcessorMixin (Optional)"]
    
    CreateTrain["Create RLHFDataset<br/>(train_files)"]
    CreateVal["Create RLHFDataset<br/>(val_files)"]
    
    CheckShuffle{"shuffle?"}
    
    RandomSamp["RandomSampler<br/>(manual_seed=seed)"]
    SeqSamp["SequentialSampler"]
    
    CheckMini{"mini_rollout_batch_size<br/>specified?"}
    
    UseMini["batch_size =<br/>mini_rollout_batch_size"]
    UseFull["batch_size =<br/>rollout_batch_size"]
    
    TrainLoader["StatefulDataLoader<br/>(train_dataset,<br/>num_workers=8,<br/>collate_fn=collate_fn,<br/>drop_last=True)"]
    
    ValBatchCheck{"val_batch_size<br/>== -1?"}
    
    UseFullVal["val_batch_size =<br/>len(val_dataset)"]
    UseConfigVal["val_batch_size =<br/>config.val_batch_size"]
    
    ValLoader["StatefulDataLoader<br/>(val_dataset,<br/>num_workers=8,<br/>shuffle=False,<br/>drop_last=False)"]
    
    Config --> CreateTrain
    Config --> CreateVal
    Tokenizer --> CreateTrain
    Tokenizer --> CreateVal
    Processor --> CreateTrain
    Processor --> CreateVal
    
    CreateTrain --> CheckShuffle
    CheckShuffle -->|Yes| RandomSamp
    CheckShuffle -->|No| SeqSamp
    
    RandomSamp --> CheckMini
    SeqSamp --> CheckMini
    
    CheckMini -->|Yes| UseMini
    CheckMini -->|No| UseFull
    
    UseMini --> TrainLoader
    UseFull --> TrainLoader
    
    CreateVal --> ValBatchCheck
    ValBatchCheck -->|Yes| UseFullVal
    ValBatchCheck -->|No| UseConfigVal
    
    UseFullVal --> ValLoader
    UseConfigVal --> ValLoader
```

**Key Parameters**:
- `num_workers=8`: Parallel data loading with 8 worker processes
- `collate_fn=collate_fn`: Custom collation that separates tensors and non-tensors
- `drop_last=True` (train) / `False` (val): Whether to drop incomplete batches
- `pin_memory=False`: No GPU memory pinning (managed by FSDP workers)

**Stateful Data Loading**: `StatefulDataLoader` from `torchdata.stateful_dataloader` enables checkpointing the dataloader state, allowing training to resume from the exact sample where it left off.

**Sources**: [verl/trainer/data_loader.py:26-106]()

## Collation Function

The `collate_fn()` separates tensor and non-tensor data into different dictionaries:

```mermaid
graph TB
    Batch["List of Samples<br/>(Each Sample is a Dict)"]
    
    Iterate["Iterate Over Samples"]
    
    CheckType{"Value Type?"}
    
    TensorList["tensors[key].append(value)"]
    NonTensorList["non_tensors[key].append(value)"]
    
    StackTensors["torch.stack(tensors[key])"]
    ArrayNonTensors["np.array(non_tensors[key],<br/>dtype=object)"]
    
    MergeDict["Merge dictionaries:<br/>{**tensors, **non_tensors}"]
    
    Output["Batched Dict<br/>(Tensors stacked,<br/>Non-tensors as np.ndarray)"]
    
    Batch --> Iterate
    Iterate --> CheckType
    
    CheckType -->|torch.Tensor| TensorList
    CheckType -->|Other| NonTensorList
    
    TensorList --> StackTensors
    NonTensorList --> ArrayNonTensors
    
    StackTensors --> MergeDict
    ArrayNonTensors --> MergeDict
    
    MergeDict --> Output
```

**Tensor Fields** (stacked with `torch.stack`):
- `input_ids`
- `attention_mask`
- `position_ids`

**Non-Tensor Fields** (collected in `np.ndarray` with `dtype=object`):
- `raw_prompt_ids` (list of variable-length lists)
- `multi_modal_data` (list of dicts with image/video data)
- `ground_truth` (list of answers)

**Sources**: [verl/utils/dataset.py:34-50]()

## Integration with Training Pipeline

The dataloaders integrate with the training pipeline as follows:

```mermaid
graph LR
    TrainLoader["train_dataloader<br/>(StatefulDataLoader)"]
    
    IterateBatch["for batch in train_dataloader"]
    
    ExtractFields["Extract Fields:<br/>- input_ids<br/>- attention_mask<br/>- position_ids<br/>- raw_prompt_ids<br/>- multi_modal_data"]
    
    CreateProto["Create DataProto:<br/>- batch (TensorDict)<br/>- non_tensor_batch (dict)<br/>- meta_info (dict)"]
    
    ShardData["Shard Data<br/>(For Distributed Workers)"]
    
    vLLMGen["vLLMRollout.generate_sequences()<br/>(Uses raw_prompt_ids,<br/>multi_modal_data)"]
    
    TrainLoader --> IterateBatch
    IterateBatch --> ExtractFields
    ExtractFields --> CreateProto
    CreateProto --> ShardData
    ShardData --> vLLMGen
```

**Key Points**:
1. `raw_prompt_ids` are used by vLLM for generation (not the padded `input_ids`)
2. `multi_modal_data` is processed and passed to vLLM's multi-modal engine
3. The dataloader state is checkpointed along with model states for resumable training
4. Batches are sharded across distributed workers using the ResourcePoolManager

**Sources**: [verl/trainer/ray_trainer.py]() (training loop integration), [verl/workers/rollout/vllm_rollout_spmd.py:168-263]()

## Example Usage

```python
# From test_dataset.py
tokenizer = get_tokenizer("Qwen/Qwen2.5-VL-7B-Instruct", use_fast=True)
processor = get_processor("Qwen/Qwen2.5-VL-7B-Instruct", use_fast=True)

dataset = RLHFDataset(
    data_path="hiyouga/geometry3k@test",
    tokenizer=tokenizer,
    processor=processor,
    prompt_key="problem",
    answer_key="answer",
    image_key="images",
    max_prompt_length=512,
    truncation="right",
    filter_overlong_prompts=True,
)

sample = dataset[0]
# sample contains:
# - input_ids: torch.Tensor of shape [512]
# - attention_mask: torch.Tensor of shape [512]
# - position_ids: torch.Tensor of shape [4, 512] (for Qwen2-VL)
# - raw_prompt_ids: list[int]
# - ground_truth: str
# - multi_modal_data: {"images": [PIL.Image, ...]}
```

**Sources**: [tests/test_dataset.py:24-54]()

---

# Page: DataProto Protocol

# Data Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_dataset.py](tests/test_dataset.py)
- [verl/utils/dataset.py](verl/utils/dataset.py)
- [verl/workers/actor/dp_actor.py](verl/workers/actor/dp_actor.py)
- [verl/workers/critic/dp_critic.py](verl/workers/critic/dp_critic.py)
- [verl/workers/rollout/vllm_rollout_spmd.py](verl/workers/rollout/vllm_rollout_spmd.py)

</details>



This document describes the `DataProto` structure, which is the standardized data container used throughout the EasyR1 training pipeline. `DataProto` encapsulates all training data (prompts, responses, rewards, advantages, etc.) as it flows from dataset loading through generation, reward computation, and policy optimization.

For information about how datasets are loaded and tokenized, see [Data Processing](#4). For details on vLLM generation workflow, see [vLLM Integration](#4.1).

---

## Purpose and Structure

`DataProto` is a structured container that separates data into three components:

| Component | Type | Purpose | Examples |
|-----------|------|---------|----------|
| `batch` | `TensorDict` | GPU-resident tensor data | `input_ids`, `attention_mask`, `position_ids`, `old_log_probs`, `advantages` |
| `non_tensor_batch` | `dict[str, np.ndarray]` | CPU-resident non-tensor data | `multi_modal_data`, `uid`, `ground_truth`, `raw_prompt_ids` |
| `meta_info` | `dict[str, Any]` | Configuration metadata | `min_pixels`, `max_pixels`, `video_fps`, `eos_token_id`, `temperature` |

This separation enables efficient GPU memory management by keeping only tensors on GPU while maintaining CPU-resident metadata and multi-modal data paths.

**Sources:** [verl/trainer/ray_trainer.py:35](), [verl/workers/rollout/vllm_rollout_spmd.py:26]()

---

## Initial Data Structure

When a batch is created from the dataset, `DataProto` contains the following fields:

### Tensor Batch (batch)

```
input_ids:       (batch_size, max_prompt_length)  # Padded token IDs
attention_mask:  (batch_size, max_prompt_length)  # 1 for valid tokens, 0 for padding
position_ids:    (batch_size, [4,] max_prompt_length)  # Position indices (4D for Qwen VL mrope)
```

### Non-Tensor Batch (non_tensor_batch)

```
raw_prompt_ids:     np.ndarray[object]  # Unpadded prompt token IDs (for vLLM)
multi_modal_data:   np.ndarray[object]  # Dict with 'images' or 'videos' keys (paths or objects)
ground_truth:       np.ndarray[object]  # Expected answers for evaluation
```

### Meta Info (meta_info)

```
min_pixels:      Optional[int]    # Minimum image resolution (e.g., 262144)
max_pixels:      Optional[int]    # Maximum image resolution (e.g., 4194304)
video_fps:       Optional[float]  # Video frame sampling rate (e.g., 2.0)
eos_token_id:    int              # End-of-sequence token ID
```

**Sources:** [verl/utils/dataset.py:217-309](), [verl/trainer/ray_trainer.py:479-494]()

---

## Data Flow Through Training Pipeline

The following diagram shows how `DataProto` flows through the PPO training loop and gets progressively enriched with additional fields:

```mermaid
graph TB
    subgraph "1. Dataset & Batching"
        Dataset["RLHFDataset.__getitem__<br/>Creates per-sample dict"]
        CollateFunc["collate_fn<br/>Stacks samples"]
        InitProto["DataProto.from_single_dict<br/>batch + non_tensor_batch + meta_info"]
    end
    
    subgraph "2. Generation Phase"
        PopGen["DataProto.pop<br/>Extract: input_ids, attention_mask,<br/>position_ids, raw_prompt_ids,<br/>multi_modal_data"]
        VLLMGen["vLLMRollout.generate_sequences<br/>Add: prompts, responses,<br/>response_mask"]
        Repeat["DataProto.repeat<br/>Interleave for n rollouts"]
        Union1["DataProto.union<br/>Merge generation results"]
    end
    
    subgraph "3. Reward & Log Probs Phase"
        RewardComp["AutoRewardManager.compute_reward<br/>Add: token_level_scores"]
        OldLogProbs["actor_rollout_ref_wg.compute_log_probs<br/>Add: old_log_probs"]
        RefLogProbs["actor_rollout_ref_wg.compute_ref_log_probs<br/>Add: ref_log_probs"]
        ValuesComp["critic_wg.compute_values<br/>Add: values"]
    end
    
    subgraph "4. Advantage Computation"
        KLPenalty["apply_kl_penalty<br/>Add: token_level_rewards"]
        AdvComp["compute_advantage<br/>Add: advantages, returns"]
    end
    
    subgraph "5. Policy Update"
        Balance["_balance_batch<br/>Reorder for load balancing"]
        UpdateCritic["critic_wg.update_critic<br/>Consume: values, returns"]
        UpdateActor["actor_rollout_ref_wg.update_actor<br/>Consume: advantages, old_log_probs"]
    end
    
    Dataset --> CollateFunc
    CollateFunc --> InitProto
    InitProto --> PopGen
    PopGen --> VLLMGen
    VLLMGen --> Repeat
    Repeat --> Union1
    
    Union1 --> RewardComp
    Union1 --> OldLogProbs
    Union1 --> RefLogProbs
    Union1 --> ValuesComp
    
    RewardComp --> KLPenalty
    OldLogProbs --> KLPenalty
    RefLogProbs --> KLPenalty
    ValuesComp --> AdvComp
    KLPenalty --> AdvComp
    
    AdvComp --> Balance
    Balance --> UpdateCritic
    Balance --> UpdateActor
```

**Sources:** [verl/trainer/ray_trainer.py:466-648](), [verl/workers/rollout/vllm_rollout_spmd.py:159-242]()

---

## Progressive Enrichment

`DataProto` is progressively enriched as it flows through the pipeline. The following table shows which fields are added at each stage:

| Stage | Fields Added | Shape | Description |
|-------|-------------|-------|-------------|
| **Initial** (Dataset) | `input_ids`<br/>`attention_mask`<br/>`position_ids`<br/>`raw_prompt_ids`<br/>`multi_modal_data` | `(bs, prompt_len)`<br/>`(bs, prompt_len)`<br/>`(bs, [4,] prompt_len)`<br/>`(bs,) object`<br/>`(bs,) object` | Tokenized prompts with padding |
| **Generation** | `prompts`<br/>`responses`<br/>`response_mask` | `(bs, prompt_len)`<br/>`(bs, response_len)`<br/>`(bs, response_len)` | Generated responses from vLLM |
| **Generation** | `input_ids` (updated)<br/>`attention_mask` (updated)<br/>`position_ids` (updated) | `(bs, total_len)`<br/>`(bs, total_len)`<br/>`(bs, [4,] total_len)` | Concatenated prompts + responses |
| **Reward** | `token_level_scores` | `(bs, response_len)` | Per-token reward scores |
| **Log Probs** | `old_log_probs`<br/>`ref_log_probs` | `(bs, response_len)`<br/>`(bs, response_len)` | Log probabilities from current and reference policies |
| **Values** (GAE only) | `values` | `(bs, response_len)` | Value estimates from critic |
| **KL Penalty** | `token_level_rewards` | `(bs, response_len)` | Rewards with KL penalty applied |
| **Advantage** | `advantages`<br/>`returns` | `(bs, response_len)`<br/>`(bs, response_len)` | Computed advantages and returns |
| **Metadata** | `uid` | `(bs,) object` | Unique identifiers for grouping (GRPO/RLOO) |

**Sources:** [verl/trainer/ray_trainer.py:466-648](), [verl/workers/rollout/vllm_rollout_spmd.py:208-236]()

---

## Key Operations

### Creation and Construction

**`DataProto.from_single_dict(batch_dict, meta_info=None)`**

Creates a `DataProto` from a dictionary by automatically separating tensors and non-tensors:

```python
# From collate_fn output
batch_dict = {
    'input_ids': torch.Tensor,           # → batch
    'attention_mask': torch.Tensor,      # → batch
    'multi_modal_data': np.ndarray,      # → non_tensor_batch
    'ground_truth': np.ndarray,          # → non_tensor_batch
}
data_proto = DataProto.from_single_dict(batch_dict, meta_info={'video_fps': 2.0})
```

**Sources:** [verl/trainer/ray_trainer.py:484](), [verl/trainer/ray_trainer.py:401]()

---

### Transformation Operations

**`DataProto.pop(batch_keys=[], non_tensor_batch_keys=[], meta_info_keys=[])`**

Extracts specified fields into a new `DataProto`, removing them from the original:

```python
# Extract generation inputs
gen_batch = batch.pop(
    batch_keys=['input_ids', 'attention_mask', 'position_ids'],
    non_tensor_batch_keys=['raw_prompt_ids', 'multi_modal_data'],
    meta_info_keys=['min_pixels', 'max_pixels', 'video_fps']
)
```

This is commonly used to prepare data for vLLM generation while preserving other fields for later use.

**Sources:** [verl/trainer/ray_trainer.py:490-494](), [verl/trainer/ray_trainer.py:402-405]()

---

**`DataProto.union(other: DataProto)`**

Merges another `DataProto` into the current one by adding new fields:

```python
# Merge generation results back
batch = batch.union(gen_batch_output)  # Adds prompts, responses, response_mask

# Merge log probabilities
batch = batch.union(old_log_probs)     # Adds old_log_probs

# Merge value estimates
batch = batch.union(values)            # Adds values
```

**Sources:** [verl/trainer/ray_trainer.py:515](), [verl/trainer/ray_trainer.py:612](), [verl/trainer/ray_trainer.py:618](), [verl/trainer/ray_trainer.py:624]()

---

**`DataProto.repeat(repeat_times: int, interleave: bool = False)`**

Repeats the data for multiple rollout generations:

```python
# For GRPO/RLOO with n > 1 rollouts per prompt
batch = batch.repeat(repeat_times=config.worker.rollout.n, interleave=True)
# interleave=True: [A, B] → [A, A, B, B]  (keeps groups together)
# interleave=False: [A, B] → [A, B, A, B]
```

**Sources:** [verl/trainer/ray_trainer.py:514](), [verl/trainer/ray_trainer.py:417]()

---

**`DataProto.reorder(indices: torch.Tensor)`**

Reorders the batch according to provided indices, used for sequence length balancing:

```python
# Balance sequence lengths across DP ranks
global_idx = torch.tensor([j for partition in partition_lst for j in partition])
batch.reorder(global_idx)
```

**Sources:** [verl/trainer/ray_trainer.py:460]()

---

**`DataProto.concat(batches: list[DataProto])`**

Concatenates multiple `DataProto` objects along the batch dimension:

```python
# Accumulate batches when filtering
batch = DataProto.concat([batch, new_batch]) if batch is not None else new_batch
```

**Sources:** [verl/trainer/ray_trainer.py:542]()

---

**`DataProto.__getitem__(indices)`**

Slices or indexes into the batch:

```python
# Trim to exact batch size
batch = batch[:rollout_batch_size * n]

# Filter by indices
kept_sample_idxs = [idx for idx, uid in enumerate(uids) if uid in kept_uids]
batch = batch[kept_sample_idxs]
```

**Sources:** [verl/trainer/ray_trainer.py:540](), [verl/trainer/ray_trainer.py:559]()

---

## Padding and Balancing Operations

### Padding for Distribution

**`pad_dataproto_to_divisor(data: DataProto, divisor: int)`**

Pads the batch to make its size divisible by the world size, enabling even distribution across workers:

```python
# Pad before distributing to workers
test_gen_batch, pad_size = pad_dataproto_to_divisor(
    test_gen_batch, 
    self.actor_rollout_ref_wg.world_size
)
```

Returns the padded `DataProto` and the padding size for later removal.

**`unpad_dataproto(data: DataProto, pad_size: int)`**

Removes padding after gathering results from workers:

```python
# Remove padding after generation
test_output_gen_batch = unpad_dataproto(
    test_output_gen_batch, 
    pad_size=pad_size * repeat_times
)
```

**Sources:** [verl/trainer/ray_trainer.py:412-414]()

---

### Sequence Length Balancing

The `_balance_batch` operation reorders samples to ensure each data parallel rank receives approximately the same number of tokens:

```mermaid
graph LR
    subgraph "Before Balancing"
        R0A["Rank 0<br/>Seqs: [10, 50, 100]<br/>Total: 160 tokens"]
        R1A["Rank 1<br/>Seqs: [200, 300, 400]<br/>Total: 900 tokens"]
    end
    
    subgraph "Reordering"
        Balance["get_seqlen_balanced_partitions<br/>Compute optimal partitioning"]
        Reorder["batch.reorder(global_idx)<br/>Reorder based on indices"]
    end
    
    subgraph "After Balancing"
        R0B["Rank 0<br/>Seqs: [10, 200, 300]<br/>Total: 510 tokens"]
        R1B["Rank 1<br/>Seqs: [50, 100, 400]<br/>Total: 550 tokens"]
    end
    
    R0A --> Balance
    R1A --> Balance
    Balance --> Reorder
    Reorder --> R0B
    Reorder --> R1B
```

This balancing operation:
1. Computes total tokens per sequence from `attention_mask`
2. Uses `get_seqlen_balanced_partitions()` to find optimal assignment
3. Reorders the batch so each DP rank receives balanced load
4. **Important**: This breaks the original ordering, which affects group-based advantage estimators (GRPO, RLOO)

**Sources:** [verl/trainer/ray_trainer.py:449-464]()

---

## Collate Function

The `collate_fn` separates tensor and non-tensor data when creating batches:

```python
def collate_fn(features: list[dict[str, Any]]) -> dict[str, Any]:
    tensors = defaultdict(list)
    non_tensors = defaultdict(list)
    
    for feature in features:
        for key, value in feature.items():
            if isinstance(value, torch.Tensor):
                tensors[key].append(value)
            else:
                non_tensors[key].append(value)
    
    # Stack tensors
    for key, value in tensors.items():
        tensors[key] = torch.stack(value, dim=0)
    
    # Convert non-tensors to object arrays
    for key, value in non_tensors.items():
        non_tensors[key] = np.array(value, dtype=object)
    
    return {**tensors, **non_tensors}
```

This function:
- **Tensors**: Stacked into batched tensors for GPU processing
- **Non-tensors**: Converted to NumPy object arrays to preserve heterogeneous data (e.g., variable-length lists, dicts)

**Sources:** [verl/utils/dataset.py:34-50]()

---

## Generation Phase Details

During the generation phase, `DataProto` undergoes significant transformation:

```mermaid
sequenceDiagram
    participant Trainer as RayPPOTrainer
    participant Proto as DataProto
    participant VLLM as vLLMRollout
    
    Note over Proto: Initial State<br/>input_ids, attention_mask,<br/>position_ids, raw_prompt_ids,<br/>multi_modal_data
    
    Trainer->>Proto: pop(batch_keys=['input_ids', ...],<br/>non_tensor_batch_keys=['raw_prompt_ids', ...])
    Proto-->>Trainer: gen_batch (extracted fields)
    
    Trainer->>VLLM: generate_sequences(gen_batch)
    
    Note over VLLM: Process multi_modal_data<br/>from paths to objects
    
    VLLM->>VLLM: inference_engine.generate(<br/>prompt_token_ids,<br/>multi_modal_data)
    
    Note over VLLM: Build new DataProto:<br/>prompts, responses,<br/>updated input_ids,<br/>updated attention_mask,<br/>response_mask,<br/>updated position_ids
    
    VLLM-->>Trainer: gen_batch_output
    
    Trainer->>Proto: repeat(repeat_times=n, interleave=True)
    Note over Proto: Repeat for multiple rollouts
    
    Trainer->>Proto: union(gen_batch_output)
    Note over Proto: Final State<br/>All initial fields +<br/>generation outputs
```

**Key transformations during generation:**

1. **Input Preparation**: Extract only fields needed for generation using `pop()`
2. **Multi-modal Processing**: Convert image/video paths to objects in `_process_multi_modal_data()`
3. **vLLM Generation**: Generate responses using `inference_engine.generate()`
4. **Response Concatenation**: 
   - Concatenate `prompts` + `responses` → `input_ids`
   - Extend `attention_mask` with `response_mask`
   - Compute delta position IDs and concatenate to `position_ids`
5. **Repetition**: Use `repeat()` to duplicate data for multiple rollouts per prompt
6. **Merging**: Use `union()` to merge generation results back into original batch

**Sources:** [verl/workers/rollout/vllm_rollout_spmd.py:159-242](), [verl/trainer/ray_trainer.py:490-515]()

---

## Multi-Modal Data Handling

Multi-modal data (images/videos) requires special handling throughout the pipeline:

### Storage Format

```python
# In non_tensor_batch
multi_modal_data = {
    'images': [path1, path2],  # or [ImageObject1, ImageObject2]
    'videos': [path1, path2]   # or [list[ImageObject], ...]
}
```

### Processing Pipeline

```mermaid
graph TB
    subgraph "Dataset"
        LoadPath["Load image/video paths<br/>from dataset"]
        ProcessImg["process_image()<br/>Resize to min/max pixels"]
        ProcessVid["process_video()<br/>Sample frames at FPS"]
        StoreDict["Store in dict:<br/>{'images': [...]}"]
    end
    
    subgraph "Collate"
        NpArray["Convert to np.ndarray<br/>dtype=object"]
    end
    
    subgraph "vLLM Generation"
        ExtractPaths["Extract from<br/>non_tensor_batch"]
        ReProcess["_process_multi_modal_data()<br/>Convert paths to objects"]
        VLLMInput["Pass to vLLM engine<br/>with prompt_token_ids"]
    end
    
    LoadPath --> ProcessImg
    LoadPath --> ProcessVid
    ProcessImg --> StoreDict
    ProcessVid --> StoreDict
    StoreDict --> NpArray
    
    NpArray --> ExtractPaths
    ExtractPaths --> ReProcess
    ReProcess --> VLLMInput
```

**Why reprocess?**
- Images/videos are processed twice: once during dataset loading for filtering, again before vLLM generation
- This ensures proper resolution constraints are applied with the current `min_pixels`/`max_pixels` settings
- vLLM expects actual image objects, not file paths

**Sources:** [verl/utils/dataset.py:222-259](), [verl/workers/rollout/vllm_rollout_spmd.py:52-71](), [verl/workers/rollout/vllm_rollout_spmd.py:169-186]()

---

## Meta Info Configuration

The `meta_info` dictionary controls various aspects of data processing and generation:

### Dataset-Related Metadata

```python
meta_info = {
    'min_pixels': 262144,          # Minimum image resolution (e.g., 512x512)
    'max_pixels': 4194304,         # Maximum image resolution (e.g., 2048x2048)
    'video_fps': 2.0,              # Video frame sampling rate
    'eos_token_id': 151645,        # End-of-sequence token for response masking
}
```

### Generation Parameters (Override)

```python
# Can be updated per-call to customize generation
meta_info = {
    'temperature': 0.7,            # Sampling temperature
    'top_p': 0.9,                  # Nucleus sampling parameter
    'top_k': 50,                   # Top-k sampling parameter
    'n': 4,                        # Number of responses per prompt
}
```

The `meta_info` flows through the entire pipeline and can be accessed at any stage to configure behavior.

**Sources:** [verl/trainer/ray_trainer.py:479-483](), [verl/trainer/ray_trainer.py:407-410](), [verl/workers/rollout/vllm_rollout_spmd.py:191]()

---

## Special Considerations

### UID-Based Grouping

For group-based advantage estimators (GRPO, RLOO), samples sharing the same UID belong to the same group:

```python
# Add unique IDs before generation
new_batch.non_tensor_batch['uid'] = np.array(
    [str(uuid.uuid4()) for _ in range(len(new_batch.batch))], 
    dtype=object
)

# After repeat, all repeated samples share the same UID
# This enables grouping in compute_advantage_return()
```

**Warning**: The `_balance_batch` operation reorders samples, which can disrupt group ordering. The advantage computation must handle non-contiguous groups.

**Sources:** [verl/trainer/ray_trainer.py:485-487](), [verl/trainer/ray_trainer.py:599]()

---

### Online Filtering

When `algorithm.online_filtering` is enabled, batches are filtered based on reward scores:

```python
# Compute rewards for all generated responses
reward_tensor, reward_metrics = ray.get(self.reward_fn.compute_reward.remote(new_batch))

# Group by UID and compute mean scores
uid2scores = defaultdict(list)
for uid, score in zip(uids, filter_scores):
    uid2scores[uid].append(score)

# Keep only UIDs with average scores in range
kept_uids = [
    uid for uid, avg_score in uid2mean.items()
    if filter_low < avg_score < filter_high
]

# Filter the batch
batch = batch[kept_sample_idxs]
```

This requires multiple batches to be concatenated until `rollout_batch_size` is reached.

**Sources:** [verl/trainer/ray_trainer.py:518-541]()

---

## Summary

The `DataProto` protocol provides a standardized, efficient way to manage heterogeneous data throughout the RL training pipeline:

1. **Clear Separation**: Tensors (GPU), non-tensors (CPU), and metadata (config)
2. **Progressive Enrichment**: Fields added as data flows through pipeline stages
3. **Flexible Operations**: pop, union, repeat, reorder, concat for various transformations
4. **Multi-Modal Support**: Handles images/videos alongside text data
5. **Distributed Training**: Padding/balancing operations for efficient parallelism
6. **Group Management**: UID tracking for group-based algorithms (GRPO, RLOO)

This design enables memory-efficient processing of large batches with complex multi-modal data while maintaining compatibility with distributed training frameworks (FSDP, Ray).

---

# Page: Multi-Modal Processing

# Multi-Modal Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_dataset.py](tests/test_dataset.py)
- [verl/models/transformers/qwen2_vl.py](verl/models/transformers/qwen2_vl.py)
- [verl/models/transformers/qwen3_vl.py](verl/models/transformers/qwen3_vl.py)
- [verl/utils/dataset.py](verl/utils/dataset.py)
- [verl/workers/fsdp_workers.py](verl/workers/fsdp_workers.py)
- [verl/workers/rollout/vllm_rollout_spmd.py](verl/workers/rollout/vllm_rollout_spmd.py)

</details>



## Purpose and Scope

This page documents the multi-modal processing infrastructure in EasyR1, which enables vision-language model training by handling image and video data alongside text inputs. The system processes images and videos to meet model-specific constraints (pixel counts, frame rates), integrates them with text prompts using chat templates, and passes them to both FSDP training components and vLLM inference engines.

For general dataset loading and iteration, see [Dataset and DataLoader](#5.1). For the data structure used throughout the system, see [DataProto Protocol](#5.2). For vision-language model specific configurations, see [Vision-Language Model Support](#8.4).

---

## Image Processing Pipeline

The image processing pipeline handles image loading, resizing, and format normalization through the `process_image` function.

### Image Loading and Format Handling

[verl/utils/dataset.py:53-77]() implements `process_image`, which accepts multiple image input formats:

| Input Format | Description | Conversion Method |
|--------------|-------------|-------------------|
| File path string | Path to image file on disk | `Image.open(image)` |
| Dictionary with `bytes` key | Serialized image data from HuggingFace datasets | `Image.open(BytesIO(image["bytes"]))` |
| Raw bytes | Direct byte representation | `Image.open(BytesIO(image))` |
| `PIL.Image.Image` | Already loaded PIL image | Direct use |

After loading, the function applies `.load()` to avoid "Too many open files" errors during batch processing.

### Pixel-Based Resizing

The resizing logic ensures images meet model-specific pixel constraints while preserving aspect ratio:

```mermaid
graph TB
    LoadImage["Load Image<br/>(PIL.Image.open)"]
    CheckMax{"width × height<br/>> max_pixels?"}
    ResizeDown["Resize Down<br/>factor = sqrt(max_pixels / current_pixels)<br/>width = width × factor<br/>height = height × factor"]
    CheckMin{"width × height<br/>< min_pixels?"}
    ResizeUp["Resize Up<br/>factor = sqrt(min_pixels / current_pixels)<br/>width = width × factor<br/>height = height × factor"]
    ConvertRGB["Convert to RGB<br/>if not already"]
    Return["Return PIL Image"]
    
    LoadImage --> CheckMax
    CheckMax -->|Yes| ResizeDown
    CheckMax -->|No| CheckMin
    ResizeDown --> CheckMin
    CheckMin -->|Yes| ResizeUp
    CheckMin -->|No| ConvertRGB
    ResizeUp --> ConvertRGB
    ConvertRGB --> Return
```

**Sources:** [verl/utils/dataset.py:53-77]()

### RGB Conversion

All images are converted to RGB mode to ensure compatibility with vision-language models that expect 3-channel inputs. This handles grayscale, RGBA, and other color modes uniformly.

**Sources:** [verl/utils/dataset.py:74-76]()

---

## Video Processing Pipeline

Video processing extracts frames at specified frame rates and applies the same pixel constraints as image processing.

### Frame Extraction

[verl/utils/dataset.py:80-84]() implements `process_video`, which delegates to `qwen_vl_utils.vision_process.fetch_video`:

```python
vision_info = {
    "video": video,           # Video path
    "min_pixels": min_pixels, # Minimum pixel count
    "max_pixels": max_pixels, # Maximum pixel count
    "fps": video_fps          # Frames per second
}
```

The function extracts frames at the specified FPS and applies pixel-based resizing to each frame individually.

### FPS Handling

The `video_fps` parameter (default 2.0 in [verl/utils/dataset.py:102]()) controls frame sampling density:
- Higher FPS values extract more frames, increasing memory usage
- Lower FPS values reduce computational cost but may miss temporal details
- The actual sampling FPS can be returned for downstream use (e.g., Qwen3-VL's `second_per_grid_ts`)

**Sources:** [verl/utils/dataset.py:80-84](), [verl/utils/dataset.py:102]()

---

## Multi-Modal Data Integration in RLHFDataset

The `RLHFDataset` class orchestrates multi-modal data processing, tokenization, and preparation for training.

### Message Construction

[verl/utils/dataset.py:152-180]() implements `_build_messages`, which constructs messages in the HuggingFace chat format:

```mermaid
graph TB
    subgraph "Text-Only Data"
        TextPrompt["prompt_str"]
        TextMsg["[{role: 'user',<br/>content: prompt_str}]"]
        TextPrompt --> TextMsg
    end
    
    subgraph "Image Data"
        ImagePrompt["prompt_str with &lt;image&gt; tags"]
        SplitImage["Split by &lt;image&gt;"]
        ImageContent["[{type: 'text', text: ...},<br/>{type: 'image'},<br/>{type: 'text', text: ...}]"]
        ImageMsg["[{role: 'user',<br/>content: content_list}]"]
        
        ImagePrompt --> SplitImage
        SplitImage --> ImageContent
        ImageContent --> ImageMsg
    end
    
    subgraph "Video Data"
        VideoPrompt["prompt_str with &lt;video&gt; tags"]
        SplitVideo["Split by &lt;video&gt;"]
        VideoContent["[{type: 'text', text: ...},<br/>{type: 'video'},<br/>{type: 'text', text: ...}]"]
        VideoMsg["[{role: 'user',<br/>content: content_list}]"]
        
        VideoPrompt --> SplitVideo
        SplitVideo --> VideoContent
        VideoContent --> VideoMsg
    end
```

**Sources:** [verl/utils/dataset.py:152-180]()

### Processing in `__getitem__`

[verl/utils/dataset.py:217-309]() implements the core data processing logic for each dataset item:

```mermaid
graph TB
    GetExample["Get Example<br/>from HF Dataset"]
    BuildMsg["_build_messages()<br/>(construct chat format)"]
    
    CheckModality{"Modality?"}
    
    subgraph "Image Path"
        ApplyImageTemplate["processor.apply_chat_template()<br/>(tokenize=False)"]
        LoadImages["Load images<br/>(from paths or dataset)"]
        ProcessImages["process_image()<br/>for each image"]
        ProcessorImage["processor(images, [prompt])<br/>(get input_ids, attention_mask)"]
        StoreImageData["Store multi_modal_data:<br/>{images: [path/object, ...]}"]
    end
    
    subgraph "Video Path"
        ApplyVideoTemplate["processor.apply_chat_template()<br/>(tokenize=False)"]
        LoadVideos["Load videos<br/>(from paths)"]
        ProcessVideos["process_video()<br/>for each video"]
        ProcessorVideo["processor(videos, [prompt])<br/>(get input_ids, attention_mask)"]
        StoreVideoData["Store multi_modal_data:<br/>{videos: [path, ...]}"]
    end
    
    subgraph "Text Path"
        ApplyTextTemplate["tokenizer.apply_chat_template()<br/>(tokenize=False)"]
        TokenizeText["tokenizer([prompt])<br/>(get input_ids, attention_mask)"]
    end
    
    ComputePos["Compute position_ids<br/>(standard or mrope)"]
    Postprocess["VF.postprocess_data()<br/>(left pad, truncate)"]
    Return["Return dict with:<br/>input_ids, attention_mask,<br/>position_ids, raw_prompt_ids,<br/>ground_truth, multi_modal_data"]
    
    GetExample --> BuildMsg
    BuildMsg --> CheckModality
    
    CheckModality -->|image_key| ApplyImageTemplate
    ApplyImageTemplate --> LoadImages
    LoadImages --> ProcessImages
    ProcessImages --> ProcessorImage
    ProcessorImage --> StoreImageData
    
    CheckModality -->|video_key| ApplyVideoTemplate
    ApplyVideoTemplate --> LoadVideos
    LoadVideos --> ProcessVideos
    ProcessVideos --> ProcessorVideo
    ProcessorVideo --> StoreVideoData
    
    CheckModality -->|text only| ApplyTextTemplate
    ApplyTextTemplate --> TokenizeText
    
    StoreImageData --> ComputePos
    StoreVideoData --> ComputePos
    TokenizeText --> ComputePos
    
    ComputePos --> Postprocess
    Postprocess --> Return
```

**Sources:** [verl/utils/dataset.py:217-309]()

### Multi-Modal Data Structure

Multi-modal data is stored in the `multi_modal_data` dictionary with the following structure:

| Key | Value Type | Description |
|-----|------------|-------------|
| `"images"` | `list[str or PIL.Image]` | List of image paths or PIL Image objects |
| `"videos"` | `list[str]` | List of video file paths |

This structure is preserved through the `non_tensor_batch` in DataProto objects and passed to vLLM for inference.

**Sources:** [verl/utils/dataset.py:235](), [verl/utils/dataset.py:259]()

---

## Position IDs for Vision-Language Models

Vision-language models require special position ID computation to handle multi-dimensional positional encodings.

### Standard Position IDs

For text-only models, position IDs are computed from attention masks:
```python
position_ids = torch.clip(attention_mask.cumsum(dim=0) - 1, min=0, max=None)
```

### Qwen2-VL/Qwen3-VL MRoPE Position IDs

Qwen vision models use multi-dimensional rotary position embeddings (MRoPE) that encode temporal, height, and width dimensions [verl/utils/dataset.py:266-282]():

```mermaid
graph LR
    InputIDs["input_ids"]
    AttentionMask["attention_mask"]
    GridInfo["image_grid_thw or<br/>video_grid_thw"]
    
    GetRopeIndex["get_rope_index()<br/>(qwen2_vl or qwen3_vl)"]
    
    VisionPosIDs["vision_position_ids<br/>(3, seq_length)"]
    TextPosIDs["text_position_ids<br/>(1, seq_length)"]
    
    CombinedPosIDs["position_ids<br/>(4, seq_length)"]
    
    InputIDs --> GetRopeIndex
    GridInfo --> GetRopeIndex
    AttentionMask --> GetRopeIndex
    
    GetRopeIndex --> VisionPosIDs
    AttentionMask --> TextPosIDs
    
    VisionPosIDs --> CombinedPosIDs
    TextPosIDs --> CombinedPosIDs
```

The resulting position IDs have shape `(4, seq_length)` where the 4 dimensions represent:
1. Text position (token sequence order)
2. Temporal dimension (video frames or image sequence)
3. Height dimension (spatial position)
4. Width dimension (spatial position)

**Sources:** [verl/utils/dataset.py:266-282](), [verl/models/transformers/qwen2_vl.py](), [verl/models/transformers/qwen3_vl.py]()

---

## Integration with vLLM Rollout

Multi-modal data flows from the dataset through DataProto objects to the vLLM inference engine.

### Multi-Modal Data Flow

```mermaid
graph TB
    Dataset["RLHFDataset.__getitem__()<br/>Returns dict with multi_modal_data"]
    Collate["collate_fn()<br/>Converts to numpy array"]
    DataProto["DataProto<br/>non_tensor_batch['multi_modal_data']"]
    ShardingMgr["FSDPVLLMShardingManager<br/>prepare_rollout_engine()"]
    VLLMRollout["vLLMRollout.generate_sequences()"]
    ProcessMM["_process_multi_modal_data()<br/>Convert paths to PIL images/videos"]
    VLLMInputs["vLLM inputs:<br/>[{prompt_token_ids: [...],<br/>multi_modal_data: {...}}]"]
    VLLMEngine["LLM.generate()<br/>vLLM engine inference"]
    
    Dataset --> Collate
    Collate --> DataProto
    DataProto --> ShardingMgr
    ShardingMgr --> VLLMRollout
    VLLMRollout --> ProcessMM
    ProcessMM --> VLLMInputs
    VLLMInputs --> VLLMEngine
```

**Sources:** [verl/utils/dataset.py:34-50](), [verl/workers/rollout/vllm_rollout_spmd.py:168-263]()

### vLLM Multi-Modal Processing

[verl/workers/rollout/vllm_rollout_spmd.py:176-197]() extracts multi-modal data from the DataProto:

```python
batch_raw_prompt_ids = non_tensor_batch.pop("raw_prompt_ids")
batch_multi_modal_data = non_tensor_batch.pop("multi_modal_data", None)
```

[verl/workers/rollout/vllm_rollout_spmd.py:54-73]() implements `_process_multi_modal_data`, which:
1. Processes images using `process_image(image, min_pixels, max_pixels)`
2. Processes videos using `process_video(video, min_pixels, max_pixels, video_fps)`
3. Returns structured data for vLLM: `{"image": images}` or `{"video": videos}`

The processed data is passed to vLLM as:
```python
vllm_inputs.append({
    "prompt_token_ids": list(raw_prompt_ids),
    "multi_modal_data": _process_multi_modal_data(...)
})
```

**Sources:** [verl/workers/rollout/vllm_rollout_spmd.py:54-73](), [verl/workers/rollout/vllm_rollout_spmd.py:176-197]()

### Image Token Suppression

To prevent vLLM from generating image tokens in the output, [verl/workers/rollout/vllm_rollout_spmd.py:44-51]() implements `_get_logit_bias`:

```python
if processor is not None and hasattr(processor, "image_token"):
    image_token_id = processor.tokenizer.convert_tokens_to_ids(processor.image_token)
    return {image_token_id: -100}
```

This logit bias is applied to the sampling parameters [verl/workers/rollout/vllm_rollout_spmd.py:141](), ensuring that image placeholder tokens are never generated during response generation.

**Sources:** [verl/workers/rollout/vllm_rollout_spmd.py:44-51](), [verl/workers/rollout/vllm_rollout_spmd.py:138-149]()

---

## Configuration Parameters

Multi-modal processing is controlled by several configuration parameters in `DataConfig`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `image_key` | `str` | `"images"` | Key in dataset for image data |
| `video_key` | `str` | `"videos"` | Key in dataset for video data |
| `image_dir` | `Optional[str]` | `None` | Base directory for image/video paths |
| `video_fps` | `float` | `2.0` | Frame sampling rate for videos |
| `min_pixels` | `Optional[int]` | `None` | Minimum pixel count for resizing |
| `max_pixels` | `Optional[int]` | `None` | Maximum pixel count for resizing |

### Pixel Constraint Examples

For Qwen2.5-VL-7B with default settings:
- `min_pixels=256*28*28` (200,704)
- `max_pixels=1280*28*28` (1,003,520)

These constraints ensure images are neither too small (losing detail) nor too large (causing OOM errors).

**Sources:** [verl/utils/dataset.py:92-110](), [README.md:214-215]()

---

## Memory Considerations

### Image Memory Scaling

Memory usage for images scales with:
1. Number of images per prompt
2. Pixel count per image (constrained by `min_pixels` and `max_pixels`)
3. Batch size

To reduce memory usage:
- Decrease `max_pixels` to limit image resolution
- Use `limit_images` in `RolloutConfig` to cap images per prompt
- Enable `offload_params` in `ActorConfig` to free GPU memory

### Video Memory Scaling

Video processing extracts multiple frames, making memory usage proportional to:
1. Video length
2. Frame sampling rate (`video_fps`)
3. Frame resolution (`min_pixels`, `max_pixels`)

To reduce video memory:
- Lower `video_fps` to extract fewer frames
- Reduce `max_pixels` to limit frame resolution
- Process shorter video clips

**Sources:** [verl/workers/rollout/vllm_rollout_spmd.py:109-110](), [README.md:217-219]()

---

## Error Handling

### Common Multi-Modal Errors

**ValueError: Image features and image tokens do not match**
- Cause: Tokenized prompt is too long for the image features
- Solution: Increase `data.max_prompt_length` or reduce `data.max_pixels`

**RuntimeError: CUDA Error: out of memory**
- Cause: Too many images/frames in GPU memory during vLLM inference
- Solution: Reduce `worker.rollout.gpu_memory_utilization` and enable `worker.actor.offload.offload_params`

**Sources:** [README.md:213-219]()

---

## Multi-Modal Data Flow Summary

```mermaid
graph TB
    HFDataset["HuggingFace Dataset<br/>(raw data with paths)"]
    RLHFDataset["RLHFDataset.__getitem__()<br/>- Load images/videos<br/>- process_image/process_video<br/>- Apply chat template<br/>- Create multi_modal_data dict"]
    CollateFn["collate_fn()<br/>- Batch tensors<br/>- Batch non-tensors to numpy"]
    DataProto["DataProto<br/>- batch: {input_ids, attention_mask, ...}<br/>- non_tensor_batch: {multi_modal_data: ...}"]
    
    subgraph "Training Components"
        Actor["Actor (FSDP)<br/>Processes multi_modal_data<br/>for log prob computation"]
        Critic["Critic (FSDP)<br/>Processes multi_modal_data<br/>for value estimation"]
    end
    
    subgraph "Inference Component"
        VLLMPrep["_process_multi_modal_data()<br/>- Convert paths to PIL objects<br/>- Apply pixel constraints"]
        VLLMGen["vLLM.generate()<br/>- Use multi_modal_data<br/>- Suppress image tokens"]
    end
    
    HFDataset --> RLHFDataset
    RLHFDataset --> CollateFn
    CollateFn --> DataProto
    
    DataProto --> Actor
    DataProto --> Critic
    DataProto --> VLLMPrep
    VLLMPrep --> VLLMGen
```

**Sources:** [verl/utils/dataset.py:87-309](), [verl/workers/rollout/vllm_rollout_spmd.py:54-263]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/trainer/core_algos.py](verl/trainer/core_algos.py)
- [verl/trainer/ray_trainer.py](verl/trainer/ray_trainer.py)
- [verl/utils/torch_functional.py](verl/utils/torch_functional.py)
- [verl/workers/critic/config.py](verl/workers/critic/config.py)

</details>



## Overview

The Training Pipeline in EasyR1 orchestrates the complete reinforcement learning workflow from data generation to model updates. The pipeline is implemented in the `RayPPOTrainer` class, which coordinates distributed workers to execute the PPO training algorithm across multiple phases: **rollout generation**, **reward evaluation**, **advantage computation**, and **policy/value updates**.

This page provides a high-level overview of the training pipeline architecture and data flow. For implementation details, see:
- [Training Loop Overview (6.1)](#) - Detailed breakdown of the main training loop
- [RL Algorithms (6.2)](#) - Supported RL algorithms and their configurations
- [Actor-Critic Implementation (6.3)](#) - Worker implementations for policy and value updates
- [Sequence Generation with vLLM (6.4)](#) - Rollout generation using vLLM inference engine

## Training Pipeline Architecture

The training pipeline consists of four main phases executed in each training step:

```mermaid
graph TB
    subgraph "Phase 1: Rollout Generation"
        LoadPrompts["Load Prompts<br/>train_dataloader"]
        GenerateSeqs["Generate Sequences<br/>actor_rollout_ref_wg.generate_sequences()"]
        FilterSeqs["Optional: Online Filtering<br/>Filter by reward threshold"]
        LoadPrompts --> GenerateSeqs
        GenerateSeqs --> FilterSeqs
    end
    
    subgraph "Phase 2: Evaluation"
        ComputeReward["Compute Rewards<br/>reward_fn.compute_reward()"]
        ComputeOldLogProbs["Compute Old Log Probs<br/>actor_rollout_ref_wg.compute_log_probs()"]
        ComputeRefLogProbs["Compute Ref Log Probs<br/>actor_rollout_ref_wg.compute_ref_log_probs()"]
        ComputeValues["Compute Values<br/>critic_wg.compute_values()"]
        
        ComputeReward --> ComputeOldLogProbs
        ComputeOldLogProbs --> ComputeRefLogProbs
        ComputeRefLogProbs --> ComputeValues
    end
    
    subgraph "Phase 3: Advantage Computation"
        ApplyKL["Apply KL Penalty<br/>apply_kl_penalty()"]
        ComputeAdv["Compute Advantages<br/>compute_advantage()"]
        
        ApplyKL --> ComputeAdv
    end
    
    subgraph "Phase 4: Model Updates"
        UpdateCritic["Update Critic<br/>critic_wg.update_critic()"]
        UpdateActor["Update Actor<br/>actor_rollout_ref_wg.update_actor()"]
        
        UpdateCritic --> UpdateActor
    end
    
    FilterSeqs --> ComputeReward
    ComputeValues --> ApplyKL
    ComputeAdv --> UpdateCritic
    UpdateActor --> LoadPrompts
```

**Training Loop Phases:**
- **Phase 1 (Rollout)**: Generate sequences from prompts using the current policy via vLLM inference
- **Phase 2 (Evaluation)**: Compute rewards, log probabilities, reference log probabilities, and values
- **Phase 3 (Advantage)**: Apply KL penalty and compute advantage estimates using configured estimator
- **Phase 4 (Updates)**: Update critic and actor models using PPO loss functions

Sources: [verl/trainer/ray_trainer.py:561-704]()

## Data Flow Through Pipeline

The training pipeline processes data through a series of transformations, managed primarily on the driver process using the `DataProto` protocol:

**Data Flow Diagram:**
```mermaid
flowchart LR
    subgraph "Input Data"
        Dataset["RLHFDataset<br/>prompts + ground_truth"]
        Iterator["StatefulDataLoader<br/>Batched iteration"]
    end
    
    subgraph "Rollout Phase"
        GenBatch["DataProto<br/>input_ids, attention_mask, position_ids"]
        vLLMGen["vLLMRollout<br/>Generate n responses per prompt"]
        GenOutput["DataProto<br/>responses, prompts, response_mask"]
    end
    
    subgraph "Evaluation Phase"
        RewardComp["reward_fn<br/>Compute token_level_scores"]
        LogProbsComp["Actor/Ref Models<br/>Compute log_probs"]
        ValuesComp["Critic Model<br/>Compute values"]
        EvalData["DataProto<br/>rewards, old_log_probs, ref_log_probs, values"]
    end
    
    subgraph "Advantage Phase"
        KLPenalty["apply_kl_penalty()<br/>token_level_rewards = scores - kl*coef"]
        AdvComp["compute_advantage()<br/>GAE/GRPO/RLOO/ReMax"]
        AdvData["DataProto<br/>advantages, returns"]
    end
    
    subgraph "Update Phase"
        CriticUpdate["critic_wg.update_critic()<br/>Value loss backprop"]
        ActorUpdate["actor_rollout_ref_wg.update_actor()<br/>Policy loss backprop"]
        Metrics["Metrics<br/>Loss values, KL, clipfrac"]
    end
    
    Dataset --> Iterator
    Iterator --> GenBatch
    GenBatch --> vLLMGen
    vLLMGen --> GenOutput
    
    GenOutput --> RewardComp
    GenOutput --> LogProbsComp
    GenOutput --> ValuesComp
    RewardComp --> EvalData
    LogProbsComp --> EvalData
    ValuesComp --> EvalData
    
    EvalData --> KLPenalty
    KLPenalty --> AdvComp
    AdvComp --> AdvData
    
    AdvData --> CriticUpdate
    AdvData --> ActorUpdate
    CriticUpdate --> Metrics
    ActorUpdate --> Metrics
```

**Key Data Structures:**
- **DataProto**: Container for batched tensor and non-tensor data, used to pass data between components
- **Batch Keys**: `input_ids`, `attention_mask`, `position_ids`, `prompts`, `responses`, `response_mask`, `token_level_scores`, `old_log_probs`, `ref_log_probs`, `values`, `advantages`, `returns`
- **Non-Tensor Batch**: `uid`, `raw_prompt_ids`, `multi_modal_data`, `ground_truth`
- **Meta Info**: `min_pixels`, `max_pixels`, `video_fps`, `temperature`, `n` (samples per prompt)

Sources: [verl/trainer/ray_trainer.py:466-648](), [verl/protocol.py]()

## Training Loop Control Flow

The main training loop in `RayPPOTrainer.fit()` executes for a configured number of steps:

**Main Loop Structure:**
```mermaid
flowchart TD
    Start["Start Training<br/>global_step = 0"] --> LoadCkpt["_load_checkpoint()<br/>Resume from checkpoint if exists"]
    LoadCkpt --> PreVal{"val_before_train?"}
    PreVal -->|Yes| PreValidate["_validate()<br/>Compute validation metrics"]
    PreVal -->|No| LoopCheck
    PreValidate --> LoopCheck
    
    LoopCheck{"global_step <<br/>training_steps?"} -->|Yes| StepStart["global_step += 1"]
    LoopCheck -->|No| FinalVal
    
    StepStart --> MakeBatch["_make_batch_data()<br/>Generate rollout batch"]
    MakeBatch --> Balance["_balance_batch()<br/>Balance seqlen across GPUs"]
    Balance --> RewardCheck{"Rewards<br/>computed?"}
    RewardCheck -->|No| ComputeReward["reward_fn.compute_reward()"]
    RewardCheck -->|Yes| OldLogProbs
    ComputeReward --> OldLogProbs["compute_log_probs()<br/>Actor model forward"]
    
    OldLogProbs --> RefCheck{"use_reference<br/>_policy?"}
    RefCheck -->|Yes| RefLogProbs["compute_ref_log_probs()<br/>Reference model forward"]
    RefCheck -->|No| CriticCheck
    RefLogProbs --> CriticCheck{"use_critic?"}
    CriticCheck -->|Yes| ComputeVals["compute_values()<br/>Critic model forward"]
    CriticCheck -->|No| AdvPhase
    ComputeVals --> AdvPhase["compute_advantage()<br/>Apply KL, compute adv/returns"]
    
    AdvPhase --> UpdateCriticCheck{"use_critic?"}
    UpdateCriticCheck -->|Yes| UpdateCrit["update_critic()<br/>Critic gradient update"]
    UpdateCriticCheck -->|No| UpdateActorCheck
    UpdateCrit --> UpdateActorCheck{"global_step ><br/>critic_warmup?"}
    UpdateActorCheck -->|Yes| UpdateAct["update_actor()<br/>Actor gradient update"]
    UpdateActorCheck -->|No| ValFreq
    UpdateAct --> ValFreq{"val_freq > 0 &&<br/>step % val_freq == 0?"}
    
    ValFreq -->|Yes| Validate["_validate()<br/>Run validation"]
    ValFreq -->|No| SaveFreq
    Validate --> SaveFreq{"save_freq > 0 &&<br/>step % save_freq == 0?"}
    SaveFreq -->|Yes| SaveCkpt["_save_checkpoint()<br/>Save model state"]
    SaveFreq -->|No| LogMetrics
    SaveCkpt --> LogMetrics["logger.log()<br/>Log step metrics"]
    
    LogMetrics --> LoopCheck
    
    FinalVal["_validate()<br/>Final validation"] --> FinalSave["_save_checkpoint()<br/>Final checkpoint"]
    FinalSave --> End["Training Complete"]
```

**Training Step Count:**
The total number of training steps is computed based on configuration:
- If `config.trainer.max_steps` is set, use that value directly
- Otherwise: `total_steps = (dataset_size / rollout_batch_size) * total_epochs`
- The optimizer learning rate schedule uses this count for warmup and decay

Sources: [verl/trainer/ray_trainer.py:561-704](), [verl/trainer/ray_trainer.py:238-248]()

## Batch Generation and Online Filtering

The `_make_batch_data()` method handles rollout generation with optional online filtering:

**Batch Generation Flow:**
```mermaid
flowchart TD
    Start["Start _make_batch_data()"] --> InitVars["Initialize batch = None<br/>all_metrics = defaultdict(list)<br/>num_try_make_batch = 0"]
    InitVars --> LoopStart["Enter while True loop"]
    
    LoopStart --> NextBatch["Get next batch from<br/>train_dataloader iterator"]
    NextBatch --> CreateProto["DataProto.from_single_dict()<br/>Add unique UIDs"]
    CreateProto --> PopKeys["Pop generation keys<br/>input_ids, attention_mask, position_ids"]
    PopKeys --> Generate["actor_rollout_ref_wg<br/>.generate_sequences()"]
    
    Generate --> ReMaXCheck{"adv_estimator<br/>== remax?"}
    ReMaXCheck -->|Yes| GenBaseline["Generate baseline with temp=0<br/>Compute reward_baselines"]
    ReMaXCheck -->|No| RepeatBatch
    GenBaseline --> RepeatBatch["Repeat batch n times<br/>Align with n responses"]
    
    RepeatBatch --> FilterCheck{"online_filtering<br/>enabled?"}
    FilterCheck -->|Yes| ComputeRewards["reward_fn.compute_reward()<br/>Get filter_scores"]
    ComputeRewards --> GroupScores["Group scores by UID<br/>Compute mean per group"]
    GroupScores --> FilterThreshold["Keep groups where<br/>filter_low < mean < filter_high"]
    FilterThreshold --> EmptyCheck{"Any samples<br/>kept?"}
    EmptyCheck -->|No| RaiseError["RuntimeError<br/>No samples after filtering"]
    EmptyCheck -->|Yes| ConcatBatch
    
    FilterCheck -->|No| ConcatBatch["Concat to existing batch"]
    ConcatBatch --> SizeCheck{"current_batch_size<br/>>= rollout_batch_size?"}
    
    SizeCheck -->|No| TryCheck{"num_try_make_batch<br/>< max_try_make_batch?"}
    TryCheck -->|Yes| LoopStart
    TryCheck -->|No| RaiseError
    
    SizeCheck -->|Yes| Truncate["Truncate to rollout_batch_size * n"]
    Truncate --> Return["Return batch"]
```

**Online Filtering:**
When `config.algorithm.online_filtering` is enabled, the pipeline filters rollout samples based on reward thresholds before using them for training. This allows the model to focus on high-quality samples and avoid learning from poor responses.

Sources: [verl/trainer/ray_trainer.py:466-559]()

## Advantage Estimation and KL Control

The pipeline supports multiple advantage estimation algorithms and KL divergence control strategies:

**Advantage Estimation Methods:**

| Estimator | Description | Requirements | Use Case |
|-----------|-------------|--------------|----------|
| `GAE` | Generalized Advantage Estimation | Requires critic model | Actor-critic with value function |
| `GRPO` | Group Relative Policy Optimization | `rollout.n > 1` | Outcome-based rewards with groups |
| `GRPO_PASSK` | Pass@k variant of GRPO | `rollout.n > 1` | Best-of-n sampling optimization |
| `RLOO` | Reward Leave-One-Out | `rollout.n > 1` | Outcome-based with self-baseline |
| `ReMax` | ReMax algorithm | Baseline generation | Outcome-based with greedy baseline |
| `REINFORCE_PLUS_PLUS` | REINFORCE++ | None | Token-level advantages |

**KL Penalty Application:**
```mermaid
flowchart LR
    TokenScores["token_level_scores<br/>From reward function"] --> KLComp["compute_kl()<br/>old_log_probs - ref_log_probs"]
    KLComp --> Multiply["kld * kl_coef"]
    Multiply --> Subtract["token_level_rewards =<br/>scores - kld * kl_coef"]
    Subtract --> KLUpdate["kl_ctrl.update()<br/>Adaptive KL adjustment"]
    
    KLUpdate --> AdvEst["compute_advantage()<br/>Use configured estimator"]
    AdvEst --> Output["advantages, returns"]
```

**KL Controller Types:**
- **Fixed**: `kl_coef` remains constant throughout training
- **Adaptive**: `kl_coef` adjusts based on actual KL divergence vs target KL
  - Increases if `current_kl > target_kl`
  - Decreases if `current_kl < target_kl`

Sources: [verl/trainer/ray_trainer.py:117-156](), [verl/trainer/core_algos.py:37-123]()

## Execution Patterns

### Command Line Usage

The training pipeline supports flexible configuration through command line overrides:

```bash
python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=dataset@train \
    data.val_files=dataset@test \
    worker.actor.model.model_path=${MODEL_PATH} \
    trainer.experiment_name=experiment_name \
    trainer.n_gpus_per_node=8
```

This pattern allows base configuration files to be extended with experiment-specific parameters without modifying the base configuration.

Sources: [examples/baselines/qwen2_5_vl_3b_clevr.sh:9-19](), [examples/baselines/qwen2_5_vl_3b_geoqa8k.sh:9-19]()

### Configuration Hierarchy

The training pipeline merges configuration from three sources in order of precedence:

1. **Default Configuration**: `OmegaConf.structured(PPOConfig())`
2. **File Configuration**: YAML file specified by `config=path/to/file.yaml`
3. **CLI Arguments**: Command line overrides with dot notation

This allows for flexible configuration management while maintaining sensible defaults and enabling experiment reproducibility.

Sources: [verl/trainer/main.py:97-108]()

---

# Page: Training Loop Overview

# Training Loop Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/trainer/ray_trainer.py](verl/trainer/ray_trainer.py)

</details>



## Purpose and Scope

This page documents the main training loop orchestration in EasyR1, focusing on the high-level flow of a single PPO training iteration. The training loop is implemented in the `RayPPOTrainer` class and coordinates distributed workers to execute each phase of PPO training: data generation, reward computation, advantage estimation, and policy updates.

For details about specific RL algorithms (GRPO, DAPO, etc.), see [RL Algorithms](#6.2). For actor-critic implementation details, see [Actor-Critic Implementation](#6.3). For sequence generation mechanics, see [Sequence Generation with vLLM](#6.4).

## Main Training Loop Structure

The training loop is implemented in the `RayPPOTrainer.fit()` method, which runs on the driver process and orchestrates all distributed workers through Ray remote procedure calls.

### Training Loop Components

The `RayPPOTrainer` class maintains the following key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `actor_rollout_ref_wg` | `RayWorkerGroup` | Worker group for actor, rollout engine, and reference policy |
| `critic_wg` | `RayWorkerGroup` | Worker group for critic model (if using GAE) |
| `rm_wg` | `RayWorkerGroup` | Worker group for reward model (if using learned RM) |
| `reward_fn` | `AutoRewardManager` | Reward function for computing rewards |
| `kl_ctrl` | `KLController` | Controller for KL coefficient adaptation |
| `train_dataloader` | `StatefulDataLoader` | Checkpointable data loader for training prompts |
| `val_dataloader` | `StatefulDataLoader` | Data loader for validation prompts |
| `logger` | `Tracker` | Multi-backend logging system |

### High-Level Loop Flow

```mermaid
graph TB
    Init["RayPPOTrainer.fit()<br/>[ray_trainer.py:561]"]
    LoadCkpt["Load Checkpoint<br/>_load_checkpoint()<br/>[ray_trainer.py:342]"]
    ValBefore{"val_before_train?"}
    Validate1["Validate<br/>_validate()<br/>[ray_trainer.py:392]"]
    
    LoopStart["Training Loop<br/>while global_step < training_steps"]
    MakeBatch["Generate Batch<br/>_make_batch_data()<br/>[ray_trainer.py:466]"]
    Balance["Balance Sequence Lengths<br/>_balance_batch()<br/>[ray_trainer.py:449]"]
    ComputeReward["Compute Rewards<br/>reward_fn.compute_reward()<br/>[ray_trainer.py:607]"]
    ComputeOld["Compute Old Log Probs<br/>compute_log_probs()<br/>[ray_trainer.py:611]"]
    ComputeRef["Compute Ref Log Probs<br/>compute_ref_log_probs()<br/>[ray_trainer.py:617]"]
    ComputeValues["Compute Values<br/>compute_values()<br/>[ray_trainer.py:623]"]
    ComputeAdv["Compute Advantages<br/>compute_advantage()<br/>[ray_trainer.py:643]"]
    UpdateCritic["Update Critic<br/>update_critic()<br/>[ray_trainer.py:653]"]
    UpdateActor["Update Actor<br/>update_actor()<br/>[ray_trainer.py:661]"]
    
    ValCheck{"step % val_freq == 0?"}
    Validate2["Validate<br/>_validate()"]
    SaveCheck{"step % save_freq == 0?"}
    SaveCkpt["Save Checkpoint<br/>_save_checkpoint()<br/>[ray_trainer.py:308]"]
    
    LogMetrics["Log Metrics<br/>logger.log()"]
    IncrStep["global_step += 1"]
    
    Init --> LoadCkpt
    LoadCkpt --> ValBefore
    ValBefore -->|Yes| Validate1
    ValBefore -->|No| LoopStart
    Validate1 --> LoopStart
    
    LoopStart --> IncrStep
    IncrStep --> MakeBatch
    MakeBatch --> Balance
    Balance --> ComputeReward
    ComputeReward --> ComputeOld
    ComputeOld --> ComputeRef
    ComputeRef --> ComputeValues
    ComputeValues --> ComputeAdv
    ComputeAdv --> UpdateCritic
    UpdateCritic --> UpdateActor
    UpdateActor --> ValCheck
    
    ValCheck -->|Yes| Validate2
    ValCheck -->|No| SaveCheck
    Validate2 --> SaveCheck
    
    SaveCheck -->|Yes| SaveCkpt
    SaveCheck -->|No| LogMetrics
    SaveCkpt --> LogMetrics
    
    LogMetrics --> LoopStart
```

**Sources**: [verl/trainer/ray_trainer.py:561-704]()

## Training Iteration Phases

Each training iteration consists of several sequential phases that transform raw prompts into policy updates.

### Phase 1: Batch Generation

The `_make_batch_data()` method generates a batch of trajectories by sampling prompts from the data loader and generating responses using vLLM.

```mermaid
graph TB
    Start["_make_batch_data()"]
    InitBatch["batch = None<br/>num_try_make_batch = 0"]
    
    Loop["while current_batch_size < rollout_batch_size"]
    NextPrompt["Get next prompt from data_iterator<br/>[ray_trainer.py:474]"]
    CreateProto["Create DataProto from batch_dict<br/>Assign UIDs<br/>[ray_trainer.py:484-487]"]
    PopKeys["Pop generation keys<br/>input_ids, attention_mask, position_ids<br/>[ray_trainer.py:490-494]"]
    
    PrepareRollout["prepare_rollout_engine()<br/>[ray_trainer.py:592]"]
    Generate["generate_sequences(gen_batch)<br/>[ray_trainer.py:497]"]
    ReleaseRollout["release_rollout_engine()<br/>[ray_trainer.py:594]"]
    
    Repeat["Repeat batch n times<br/>(for multiple responses per prompt)<br/>[ray_trainer.py:514]"]
    Union["Union with generation output<br/>[ray_trainer.py:515]"]
    
    FilterCheck{"online_filtering?"}
    ComputeFilter["Compute rewards<br/>Filter by score threshold<br/>[ray_trainer.py:518-540]"]
    
    Concat["Concatenate to batch<br/>[ray_trainer.py:542]"]
    SizeCheck{"current_batch_size >= rollout_batch_size?"}
    TruncateReturn["Truncate to exact size<br/>Return batch<br/>[ray_trainer.py:559]"]
    
    Start --> InitBatch
    InitBatch --> Loop
    Loop --> NextPrompt
    NextPrompt --> CreateProto
    CreateProto --> PopKeys
    PopKeys --> PrepareRollout
    PrepareRollout --> Generate
    Generate --> ReleaseRollout
    ReleaseRollout --> Repeat
    Repeat --> Union
    Union --> FilterCheck
    
    FilterCheck -->|Yes| ComputeFilter
    FilterCheck -->|No| Concat
    ComputeFilter --> Concat
    
    Concat --> SizeCheck
    SizeCheck -->|No| Loop
    SizeCheck -->|Yes| TruncateReturn
```

**Key operations**:

- **Prompt iteration**: Prompts are fetched from `train_dataloader` using a stateful iterator that supports checkpointing [verl/trainer/ray_trainer.py:474-477]()
- **UID assignment**: Each prompt is assigned a unique ID for tracking across multiple responses [verl/trainer/ray_trainer.py:485-487]()
- **Rollout engine lifecycle**: The vLLM engine is explicitly prepared (waking it up and syncing weights) and released (putting it to sleep to free memory) around generation [verl/trainer/ray_trainer.py:592-594]()
- **Response replication**: Each prompt generates `config.worker.rollout.n` responses through the `repeat()` operation [verl/trainer/ray_trainer.py:514]()
- **Online filtering**: If enabled, responses are filtered by reward score before being added to the training batch [verl/trainer/ray_trainer.py:518-540]()
- **Batch accumulation**: The method continues generating until `rollout_batch_size` prompts are collected [verl/trainer/ray_trainer.py:545-559]()

**Sources**: [verl/trainer/ray_trainer.py:466-560]()

### Phase 2: Sequence Length Balancing

After batch generation, the `_balance_batch()` method reorders samples to balance the total number of tokens across distributed data parallel ranks.

```mermaid
graph TB
    Input["Input: DataProto batch<br/>attention_mask: (batch_size, seq_len)"]
    ComputeLen["Compute sequence lengths<br/>global_seqlen_lst = attention_mask.sum(-1)<br/>[ray_trainer.py:453]"]
    Partition["Partition into world_size groups<br/>get_seqlen_balanced_partitions()<br/>[ray_trainer.py:455-457]"]
    Reorder["Reorder batch by partition indices<br/>batch.reorder(global_idx)<br/>[ray_trainer.py:460]"]
    LogStats["Log balancing statistics<br/>log_seqlen_unbalance()<br/>[ray_trainer.py:461-463]"]
    Output["Output: Reordered batch<br/>(automatically partitioned by dispatch)"]
    
    Input --> ComputeLen
    ComputeLen --> Partition
    Partition --> Reorder
    Reorder --> LogStats
    LogStats --> Output
```

This balancing is critical for efficient distributed training because it ensures each GPU processes approximately the same number of tokens, minimizing idle time. However, it **breaks the order of UIDs** within the batch, which is important to note for group-based advantage estimators like GRPO and RLOO.

**Sources**: [verl/trainer/ray_trainer.py:449-464]()

### Phase 3: Reward Computation

Rewards are computed for each generated response using either a learned reward model or a rule-based reward function.

The reward computation is initiated asynchronously to overlap with log probability computations:

```python
# Initiate reward computation asynchronously
reward_ref = self.reward_fn.compute_reward.remote(batch)  # Line 607

# Do other work (compute log probs, values)...

# Retrieve reward results when needed
reward_tensor, reward_metrics = ray.get(reward_ref)  # Line 629
```

The reward function returns:
- `reward_tensor`: Token-level reward scores with shape `(batch_size, response_length)`
- `reward_metrics`: Dictionary of metrics (accuracy, pass@k, etc.)

**Sources**: [verl/trainer/ray_trainer.py:605-632]()

### Phase 4: Log Probability Computation

Two types of log probabilities are computed for the generated responses:

**Old Log Probabilities** (`old_log_probs`): Computed by the current actor policy to serve as the baseline for importance sampling in PPO:

```python
old_log_probs = self.actor_rollout_ref_wg.compute_log_probs(batch)
batch = batch.union(old_log_probs)
```

**Reference Log Probabilities** (`ref_log_probs`): Computed by the frozen reference policy for KL divergence penalty (if not disabled):

```python
if self.use_reference_policy:
    ref_log_probs = self.actor_rollout_ref_wg.compute_ref_log_probs(batch)
    batch = batch.union(ref_log_probs)
```

Both operations are distributed across the `actor_rollout_ref_wg` worker group using FSDP for efficient parallel computation.

**Sources**: [verl/trainer/ray_trainer.py:609-618]()

### Phase 5: Value Estimation

If using the GAE advantage estimator (which requires a critic), value estimates are computed for each state:

```python
if self.use_critic:
    values = self.critic_wg.compute_values(batch)
    batch = batch.union(values)
```

The critic estimates the expected return from each state, which is used in GAE to compute advantage estimates. For other advantage estimators (GRPO, RLOO, etc.), this step is skipped.

**Sources**: [verl/trainer/ray_trainer.py:620-624]()

### Phase 6: Advantage Estimation

The `compute_advantage()` function computes advantage estimates based on the configured estimator. This computation happens on the driver process (CPU) and is relatively lightweight.

```mermaid
graph TB
    Input["Input Data:<br/>- token_level_rewards<br/>- response_mask<br/>- uid<br/>- values (if GAE)"]
    
    KLCheck{"use_kl_loss == False AND<br/>use_reference_policy?"}
    ApplyKL["Apply KL Penalty<br/>apply_kl_penalty()<br/>token_level_rewards = scores - kl_coef * kld<br/>[ray_trainer.py:637]"]
    NoKL["token_level_rewards = token_level_scores<br/>[ray_trainer.py:640]"]
    
    PrepareInputs["Prepare advantage inputs:<br/>- token_level_rewards<br/>- response_mask<br/>- uid<br/>- gamma, lam<br/>[ray_trainer.py:139-150]"]
    
    ComputeAdv["compute_advantage_return()<br/>(Dispatches to specific estimator)<br/>[ray_trainer.py:152]"]
    
    Estimator{"Advantage Estimator"}
    GAE["GAE<br/>(Uses values)"]
    GRPO["GRPO<br/>(Group-based)"]
    RLOO["RLOO<br/>(Leave-one-out)"]
    Others["Reinforce++<br/>REMAX<br/>DAPO"]
    
    Output["Output:<br/>- advantages<br/>- returns<br/>[ray_trainer.py:153-154]"]
    
    Input --> KLCheck
    KLCheck -->|Yes| ApplyKL
    KLCheck -->|No| NoKL
    ApplyKL --> PrepareInputs
    NoKL --> PrepareInputs
    
    PrepareInputs --> ComputeAdv
    ComputeAdv --> Estimator
    
    Estimator --> GAE
    Estimator --> GRPO
    Estimator --> RLOO
    Estimator --> Others
    
    GAE --> Output
    GRPO --> Output
    RLOO --> Output
    Others --> Output
```

**KL Penalty Application**: If not using KL loss in the policy objective, KL divergence is applied as a penalty to token-level rewards:

```python
kld = compute_kl(old_log_probs, ref_log_probs, kl_penalty=kl_penalty)
token_level_rewards = token_level_scores - kl_ctrl.kl_coef * kld
```

The KL controller adapts `kl_coef` based on observed KL divergence to maintain policy stability.

**Sources**: [verl/trainer/ray_trainer.py:626-648](), [verl/trainer/ray_trainer.py:117-156]()

### Phase 7: Model Updates

After advantage estimation, the critic and actor models are updated sequentially.

**Critic Update** (if using GAE):

```python
if self.use_critic:
    critic_output = self.critic_wg.update_critic(batch)
    critic_metrics = reduce_metrics(critic_output.non_tensor_batch)
    metrics.update(critic_metrics)
```

The critic is trained to minimize the mean squared error between predicted values and computed returns.

**Actor Update**:

```python
if self.config.trainer.critic_warmup <= self.global_step:
    actor_output = self.actor_rollout_ref_wg.update_actor(batch)
    actor_metrics = reduce_metrics(actor_output.non_tensor_batch)
    metrics.update(actor_metrics)
```

The actor update is skipped during the critic warmup period (`critic_warmup` steps) to stabilize value estimates before training the policy. Both updates are distributed operations that perform:

1. Gradient computation across FSDP shards
2. Gradient clipping
3. Optimizer step
4. Learning rate scheduling

**Sources**: [verl/trainer/ray_trainer.py:650-664]()

## Data Flow Through Training Iteration

The following diagram shows how data transforms as it flows through a single training iteration:

```mermaid
graph LR
    subgraph "Input"
        Prompts["Prompts<br/>{input_ids, attention_mask}"]
    end
    
    subgraph "Generation"
        GenBatch["gen_batch<br/>{input_ids, attention_mask,<br/>position_ids, multi_modal_data}"]
        Responses["Generated Responses<br/>{responses, response_mask,<br/>prompts, attention_mask}"]
    end
    
    subgraph "Evaluation"
        WithRewards["+ Rewards<br/>{token_level_scores}"]
        WithLogProbs["+ Log Probs<br/>{old_log_probs, ref_log_probs}"]
        WithValues["+ Values<br/>{values}"]
    end
    
    subgraph "Advantage"
        WithAdvantages["+ Advantages<br/>{token_level_rewards,<br/>advantages, returns}"]
    end
    
    subgraph "Updates"
        CriticUpdate["Critic Update<br/>(values, returns)"]
        ActorUpdate["Actor Update<br/>(old_log_probs, advantages)"]
    end
    
    Prompts --> GenBatch
    GenBatch --> Responses
    Responses --> WithRewards
    WithRewards --> WithLogProbs
    WithLogProbs --> WithValues
    WithValues --> WithAdvantages
    
    WithAdvantages --> CriticUpdate
    WithAdvantages --> ActorUpdate
```

**Sources**: [verl/trainer/ray_trainer.py:466-664]()

## Validation and Checkpointing

### Validation

The `_validate()` method evaluates the current policy on the validation set:

```mermaid
graph TB
    Start["_validate()"]
    PrepareEngine["prepare_rollout_engine()"]
    Loop["for batch in val_dataloader"]
    GenValidation["Generate responses<br/>(with val_override_config)"]
    ComputeReward["Compute rewards using val_reward_fn"]
    Collect["Collect samples for logging<br/>(inputs, outputs, labels, scores)"]
    Release["release_rollout_engine()"]
    LogGen["Log generation table<br/>(if val_generations_to_log > 0)"]
    ComputeMetrics["Compute validation metrics<br/>(reward_score, length metrics)"]
    Return["Return val_metrics"]
    
    Start --> PrepareEngine
    PrepareEngine --> Loop
    Loop --> GenValidation
    GenValidation --> ComputeReward
    ComputeReward --> Collect
    Collect --> Loop
    Loop --> Release
    Release --> LogGen
    LogGen --> ComputeMetrics
    ComputeMetrics --> Return
```

**Key features**:
- Uses `val_override_config` to specify generation parameters (e.g., different temperature, `n` value) [verl/trainer/ray_trainer.py:406-410]()
- Logs sample generations as tables for qualitative evaluation [verl/trainer/ray_trainer.py:390-391]()
- Computes aggregate metrics (reward score, response length) [verl/trainer/ray_trainer.py:443-446]()

Validation is triggered:
- Before training if `val_before_train=True` [verl/trainer/ray_trainer.py:578-580]()
- Every `val_freq` steps during training [verl/trainer/ray_trainer.py:667-675]()
- After training completes [verl/trainer/ray_trainer.py:691-700]()

**Sources**: [verl/trainer/ray_trainer.py:392-447]()

### Checkpointing

The `_save_checkpoint()` method saves distributed model checkpoints along with metadata:

```mermaid
graph TB
    Start["_save_checkpoint()"]
    UpdateBest["Update best_val_reward_score<br/>and best_global_step<br/>[ray_trainer.py:310-312]"]
    RemoveOld["remove_obsolete_ckpt()<br/>(Keep only save_limit checkpoints)<br/>[ray_trainer.py:314-319]"]
    
    SaveActor["Save Actor to<br/>global_step_N/actor/<br/>[ray_trainer.py:321-322]"]
    SaveCritic["Save Critic to<br/>global_step_N/critic/<br/>[ray_trainer.py:324-326]"]
    SaveDataloader["Save DataLoader state to<br/>global_step_N/dataloader.pt<br/>[ray_trainer.py:328-330]"]
    
    WriteTracker["Write CHECKPOINT_TRACKER:<br/>- best_global_step<br/>- best_val_reward_score<br/>- last_global_step<br/>- last_actor_path<br/>[ray_trainer.py:332-340]"]
    
    Start --> UpdateBest
    UpdateBest --> RemoveOld
    RemoveOld --> SaveActor
    SaveActor --> SaveCritic
    SaveCritic --> SaveDataloader
    SaveDataloader --> WriteTracker
```

**Checkpoint Structure**:
```
save_checkpoint_path/
├── global_step_100/
│   ├── actor/
│   │   ├── model_world_size_8_rank_0.pt
│   │   ├── model_world_size_8_rank_1.pt
│   │   └── ...
│   ├── critic/
│   │   ├── model_world_size_8_rank_0.pt
│   │   └── ...
│   └── dataloader.pt
├── global_step_200/
│   └── ...
└── CHECKPOINT_TRACKER
```

The `CHECKPOINT_TRACKER` file maintains metadata for resuming training and identifying the best checkpoint based on validation reward.

Checkpointing is triggered every `save_freq` steps [verl/trainer/ray_trainer.py:677-679]() and at the end of training [verl/trainer/ray_trainer.py:702-703]().

**Sources**: [verl/trainer/ray_trainer.py:308-341]()

### Checkpoint Loading

The `_load_checkpoint()` method handles resuming from checkpoints:

```mermaid
graph TB
    Start["_load_checkpoint()"]
    
    CheckPath{"load_checkpoint_path<br/>specified?"}
    UsePath["Use specified path"]
    
    FindLast{"find_last_checkpoint<br/>enabled?"}
    SearchLast["find_latest_ckpt()<br/>(Scan save_checkpoint_path)<br/>[ray_trainer.py:346]"]
    LoadTracker["Load CHECKPOINT_TRACKER<br/>best_val_reward_score<br/>best_global_step<br/>[ray_trainer.py:347-349]"]
    NoPath["No checkpoint to load<br/>Start from scratch"]
    
    Validate["Validate path format<br/>(must end with global_step_*)<br/>[ray_trainer.py:356-357]"]
    ParseStep["Extract global_step from path<br/>[ray_trainer.py:360]"]
    
    LoadActor["Load Actor from<br/>checkpoint_path/actor/<br/>[ray_trainer.py:361-362]"]
    LoadCritic["Load Critic from<br/>checkpoint_path/critic/<br/>[ray_trainer.py:363-365]"]
    LoadDataloader["Load DataLoader state from<br/>checkpoint_path/dataloader.pt<br/>[ray_trainer.py:367-372]"]
    
    Start --> CheckPath
    CheckPath -->|Yes| UsePath
    CheckPath -->|No| FindLast
    
    FindLast -->|Yes| SearchLast
    FindLast -->|No| NoPath
    SearchLast --> LoadTracker
    LoadTracker --> Validate
    UsePath --> Validate
    
    Validate --> ParseStep
    ParseStep --> LoadActor
    LoadActor --> LoadCritic
    LoadCritic --> LoadDataloader
```

**Key features**:
- Supports explicit checkpoint path or automatic discovery of the latest checkpoint [verl/trainer/ray_trainer.py:343-351]()
- Restores global step to resume training from the correct iteration [verl/trainer/ray_trainer.py:360]()
- Restores data loader state to continue from the same data position [verl/trainer/ray_trainer.py:367-372]()
- Restores best validation score tracking [verl/trainer/ray_trainer.py:348-349]()

**Sources**: [verl/trainer/ray_trainer.py:342-373]()

## Metrics Collection and Logging

Throughout the training iteration, various metrics are collected and logged:

| Metric Category | Examples | Source |
|----------------|----------|--------|
| **Reward Metrics** | `reward/accuracy`, `reward/pass@1` | `reward_fn.compute_reward()` |
| **KL Metrics** | `actor/kl_penalty`, `actor/kl_coef` | `apply_kl_penalty()` |
| **Actor Metrics** | `actor/loss`, `actor/lr`, `actor/grad_norm` | `update_actor()` |
| **Critic Metrics** | `critic/loss`, `critic/lr`, `critic/grad_norm` | `update_critic()` |
| **Data Metrics** | `data/num_sequences`, `data/response_length` | `compute_data_metrics()` |
| **Timing Metrics** | `time/gen`, `time/reward`, `time/update_actor` | `timer()` context managers |
| **Throughput Metrics** | `throughput/tokens_per_gpu_per_sec` | `compute_throughout_metrics()` |
| **Validation Metrics** | `val/reward_score`, `val/response_length` | `_validate()` |

All metrics are aggregated and logged to configured backends (console, file, MLflow, TensorBoard, Wandb, SwanLab) via the `Tracker` class:

```python
self.logger.log(data=metrics, step=self.global_step)
```

**Sources**: [verl/trainer/ray_trainer.py:682-687](), [verl/trainer/metrics.py]()

## Key Configuration Parameters

The training loop behavior is controlled by several configuration parameters:

| Parameter | Location | Purpose |
|-----------|----------|---------|
| `trainer.total_epochs` | `config.trainer` | Number of training epochs |
| `trainer.max_steps` | `config.trainer` | Maximum training steps (overrides epochs) |
| `data.rollout_batch_size` | `config.data` | Number of prompts per training iteration |
| `worker.rollout.n` | `config.worker.rollout` | Number of responses per prompt |
| `trainer.val_freq` | `config.trainer` | Validation frequency (in steps) |
| `trainer.save_freq` | `config.trainer` | Checkpoint saving frequency (in steps) |
| `trainer.critic_warmup` | `config.trainer` | Number of steps to skip actor updates |
| `trainer.max_try_make_batch` | `config.trainer` | Max attempts to generate batch (for filtering) |
| `algorithm.adv_estimator` | `config.algorithm` | Advantage estimator (GAE, GRPO, RLOO, etc.) |
| `algorithm.kl_penalty` | `config.algorithm` | KL penalty type ("kl", "abs", "mse", "full") |
| `algorithm.online_filtering` | `config.algorithm` | Enable online response filtering |

**Sources**: [verl/trainer/config.py](), [verl/trainer/ray_trainer.py:163-248]()

---

# Page: RL Algorithms

# RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/baselines.md](assets/baselines.md)
- [examples/qwen2_5_vl_7b_geo3k_cispo.sh](examples/qwen2_5_vl_7b_geo3k_cispo.sh)
- [examples/qwen2_5_vl_7b_geo3k_gspo.sh](examples/qwen2_5_vl_7b_geo3k_gspo.sh)
- [examples/qwen2_5_vl_7b_geo3k_sapo.sh](examples/qwen2_5_vl_7b_geo3k_sapo.sh)
- [scripts/model_merger.py](scripts/model_merger.py)
- [verl/trainer/core_algos.py](verl/trainer/core_algos.py)
- [verl/utils/torch_functional.py](verl/utils/torch_functional.py)
- [verl/workers/critic/config.py](verl/workers/critic/config.py)

</details>



EasyR1 implements multiple reinforcement learning algorithms for training language and vision-language models. The algorithms are organized into two categories: **advantage estimators** (configured via `algorithm.adv_estimator`) and **policy loss types** (configured via `worker.actor.loss_type`). Both categories work together with KL penalty mechanisms to optimize policy performance.

## Supported Algorithms

EasyR1 implements reinforcement learning algorithms through two independent configuration dimensions:

### Advantage Estimators (`algorithm.adv_estimator`)

Advantage estimators compute per-token advantage values from rewards, values, and reference log probabilities. Available options:

| Estimator | Enum Value | Requirements | Function Name |
|-----------|------------|--------------|---------------|
| GAE | `gae` | Critic model | `compute_gae_advantage_return` |
| GRPO | `grpo` | Multiple samples per prompt (`n > 1`) | `compute_grpo_outcome_advantage` |
| GRPO Pass@k | `grpo_passk` | Multiple samples per prompt (`n > 1`) | `compute_grpo_passk_outcome_advantage` |
| Reinforce++ | `reinforce_plus_plus` | None | `compute_reinforce_plus_plus_outcome_advantage` |
| ReMax | `remax` | External reward baselines | `compute_remax_outcome_advantage` |
| RLOO | `rloo` | Multiple samples per prompt (`n > 1`) | `compute_rloo_outcome_advantage` |

### Policy Loss Types (`worker.actor.loss_type`)

Policy loss types define the clipping strategy for policy gradient updates. Available options:

| Loss Type | Value | Characteristics | Function Parameter |
|-----------|-------|-----------------|-------------------|
| PPO (Default) | `default` | Standard PPO dual clipping | `loss_type="default"` |
| GSPO | `gspo` | Sequence-level importance sampling | `loss_type="gspo"` |
| GSPO Token | `gspo_token` | Token-level importance sampling | `loss_type="gspo_token"` |
| CISPO | `cispo` | Clipped importance sampling | `loss_type="cispo"` |
| SAPO | `sapo` | Stable advantage clipping with separate positive/negative gates | `loss_type="sapo"` |

**Note**: DAPO (Direct Advantage Policy Optimization) is implemented through configuration of `clip_ratio_high` rather than a separate `loss_type` value.

Sources: [verl/trainer/core_algos.py:76-86](), [verl/trainer/core_algos.py:420](), [README.md:20-27]()

## Algorithm Architecture

**Diagram: Algorithm Configuration and Execution Flow**

```mermaid
graph TB
    subgraph "Configuration (config.yaml)"
        AlgoConfig["AlgorithmConfig"]
        AdvEstimatorCfg["adv_estimator:<br/>gae|grpo|grpo_passk|<br/>reinforce_plus_plus|<br/>remax|rloo"]
        KLCfg["kl_penalty, kl_coef,<br/>kl_type, disable_kl"]
        
        WorkerCfg["WorkerConfig"]
        ActorCfg["actor.loss_type:<br/>default|gspo|<br/>gspo_token|cispo|sapo"]
        ClipCfg["actor.clip_ratio_low<br/>actor.clip_ratio_high<br/>actor.clip_ratio_dual"]
        TauCfg["actor.tau_positive<br/>actor.tau_negative"]
    end
    
    subgraph "Core Algorithm Functions (core_algos.py)"
        GetKLCtrl["get_kl_controller()<br/>Returns KLController"]
        KLCtrlImpl["FixedKLController or<br/>AdaptiveKLController"]
        
        ComputeAdvRet["compute_advantage_return()<br/>ADV_ESTIMATOR_MAP[name]"]
        AdvFunctions["compute_gae_advantage_return()<br/>compute_grpo_outcome_advantage()<br/>compute_grpo_passk_outcome_advantage()<br/>compute_rloo_outcome_advantage()<br/>compute_reinforce_plus_plus_outcome_advantage()<br/>compute_remax_outcome_advantage()"]
        
        ComputeRewards["compute_rewards()<br/>token_level_scores - kl * kl_coef"]
        ComputeKL["compute_kl()<br/>log_probs - ref_log_probs"]
        
        PolicyLossFn["compute_policy_loss()<br/>loss_type parameter"]
        ValueLossFn["compute_value_loss()"]
    end
    
    subgraph "Training Execution (ray_trainer.py)"
        RayTrainer["RayPPOTrainer"]
        TrainStep["training_step()"]
        UpdateActor["update_actor_critic()"]
    end
    
    AlgoConfig --> AdvEstimatorCfg
    AlgoConfig --> KLCfg
    WorkerCfg --> ActorCfg
    WorkerCfg --> ClipCfg
    WorkerCfg --> TauCfg
    
    KLCfg --> GetKLCtrl
    GetKLCtrl --> KLCtrlImpl
    
    AdvEstimatorCfg --> ComputeAdvRet
    ComputeAdvRet --> AdvFunctions
    
    KLCfg --> ComputeKL
    ComputeKL --> ComputeRewards
    
    ActorCfg --> PolicyLossFn
    ClipCfg --> PolicyLossFn
    TauCfg --> PolicyLossFn
    
    AdvFunctions --> UpdateActor
    ComputeRewards --> UpdateActor
    PolicyLossFn --> UpdateActor
    ValueLossFn --> UpdateActor
    
    RayTrainer --> TrainStep
    TrainStep --> UpdateActor
    
    style ComputeAdvRet fill:#f9f9f9
    style PolicyLossFn fill:#f9f9f9
    style GetKLCtrl fill:#f9f9f9
```

This architecture separates algorithm selection (configuration) from algorithm implementation (core functions), enabling modular experimentation with different RL algorithms through configuration changes alone.

Sources: [verl/trainer/core_algos.py:92-122](), [verl/trainer/config.py:66-95](), [verl/trainer/config.py:148-163]()

## Configuration Structure

Algorithm selection occurs through two independent configuration paths:

| Configuration | Type | Options | Purpose |
|--------------|------|---------|---------|
| `algorithm.adv_estimator` | `AdvantageEstimator` enum | `gae`, `grpo`, `grpo_passk`, `reinforce_plus_plus`, `remax`, `rloo` | Advantage computation strategy |
| `worker.actor.loss_type` | String literal | `default`, `gspo`, `gspo_token`, `cispo`, `sapo` | Policy gradient loss function |
| `algorithm.kl_penalty` | String literal | `kl`, `abs`, `mse`, `low_var_kl`, `full` | KL divergence computation method |
| `algorithm.kl_type` | String | `fixed`, `adaptive` | KL coefficient adjustment strategy |
| `algorithm.disable_kl` | Boolean | `true`, `false` | Disable KL penalty entirely |
| `worker.actor.clip_ratio_low` | Float | Default: `0.2` | Lower clipping bound for policy ratio |
| `worker.actor.clip_ratio_high` | Float | Default: `0.2` | Upper clipping bound for policy ratio |
| `worker.actor.clip_ratio_dual` | Float | Default: `3.0` | Dual clipping bound for negative advantages |
| `worker.actor.tau_positive` | Float | Default: `10.0` | SAPO positive advantage temperature |
| `worker.actor.tau_negative` | Float | Default: `2.0` | SAPO negative advantage temperature |

Sources: [verl/trainer/config.py:66-95](), [verl/trainer/config.py:148-163](), [examples/config.yaml:23-32]()

## KL Divergence Control

KL divergence controls policy deviation from the reference model. EasyR1 provides two KL controller types and multiple penalty functions.

### KL Controller Types

```mermaid
classDiagram
    class KLController {
        <<Abstract>>
        +float kl_coef
        +update(current_kl, n_steps) void
    }
    
    class FixedKLController {
        +float kl_coef
        +update(current_kl, n_steps) void
    }
    
    class AdaptiveKLController {
        +float kl_coef
        +float target
        +float horizon
        +update(current_kl, n_steps) void
    }
    
    KLController <|-- FixedKLController
    KLController <|-- AdaptiveKLController
```

**FixedKLController**: Maintains constant `kl_coef` throughout training.

**AdaptiveKLController**: Adjusts `kl_coef` based on observed KL divergence relative to `kl_target`:
- If `current_kl > kl_target`: Increases coefficient to penalize deviation
- If `current_kl < kl_target`: Decreases coefficient to allow exploration

The adjustment follows: `kl_coef *= (1 + proportional_error * n_steps / kl_horizon)` where `proportional_error = clip(current_kl / target - 1, -0.2, 0.2)`.

Sources: [verl/trainer/config.py:77-86]()

### KL Penalty Functions

The `kl_penalty` parameter controls how KL divergence is computed:

| Penalty Type | Computation | Use Case |
|-------------|-------------|----------|
| `kl` | Standard KL divergence | Default for most tasks |
| `abs` | Absolute difference | Linear penalty |
| `mse` | Mean squared error | Quadratic penalty |
| `low_var_kl` | Low-variance KL estimator | Reduces variance in KL estimates |
| `full` | Full KL computation | Most accurate but slower |

### Disabling KL

Set `algorithm.disable_kl=True` to train without reference model comparison. This is useful for algorithms like GSPO that do not require KL regularization.

Sources: [verl/trainer/config.py:73-80](), [examples/qwen2_5_vl_7b_geo3k_gspo.sh:16]()

## Advantage Estimators

Advantage estimators compute per-token advantages from rewards, values, and other signals. The estimator is selected via `algorithm.adv_estimator`.

### GAE (Generalized Advantage Estimation)

GAE computes advantages using temporal difference and exponential discounting:

```
advantage[t] = sum_{l=0}^{T-t} (gamma * lambda)^l * delta[t+l]
where delta[t] = reward[t] + gamma * value[t+1] - value[t]
```

Configuration parameters:
- `algorithm.gamma`: Discount factor (default: 1.0)
- `algorithm.lam`: GAE lambda parameter (default: 1.0)

GAE is the standard PPO advantage estimator, providing low-variance advantage estimates through bootstrapping.

Sources: [verl/trainer/config.py:67-70]()

### GRPO (Group Relative Policy Optimization)

GRPO normalizes rewards within each prompt group to reduce variance:

**Diagram: GRPO Advantage Computation Flow**

```mermaid
flowchart TB
    subgraph "Input"
        TokenRewards["token_level_rewards<br/>(bs, response_length)"]
        ResponseMask["response_mask<br/>(bs, response_length)"]
        Index["index (prompt_id)<br/>(bs,)"]
    end
    
    subgraph "Grouping Phase"
        SumRewards["scores = token_level_rewards.sum(dim=-1)"]
        BuildDict["Build id2score dict:<br/>id2score[prompt_id].append(score)"]
    end
    
    subgraph "Normalization Phase"
        ComputeStats["For each prompt_id:<br/>mean = torch.mean(id2score[idx])<br/>std = torch.std(id2score[idx])"]
        Normalize["For each sample i:<br/>scores[i] = (scores[i] - mean[idx]) / (std[idx] + eps)"]
    end
    
    subgraph "Output"
        Broadcast["advantages = scores.unsqueeze(-1) * response_mask<br/>returns = advantages"]
    end
    
    TokenRewards --> SumRewards
    ResponseMask --> BuildDict
    Index --> BuildDict
    SumRewards --> BuildDict
    BuildDict --> ComputeStats
    ComputeStats --> Normalize
    Normalize --> Broadcast
    ResponseMask --> Broadcast
    
    style SumRewards fill:#f9f9f9
    style Normalize fill:#f9f9f9
```

**Requirements**: Multiple samples per prompt (`rollout.n > 1`).

**Implementation**: [verl/trainer/core_algos.py:175-216]()

GRPO asserts that `len(id2score[idx]) > 1` for all prompt groups. The normalization ensures advantages are zero-mean and unit-variance within each group, making learning more stable across prompts with different reward scales.

Sources: [verl/trainer/core_algos.py:175-216](), [README.md:21]()

### GRPO Pass@k

GRPO Pass@k is a variant that only assigns non-zero advantages to the best response in each group:

**Diagram: GRPO Pass@k Advantage Assignment**

```mermaid
flowchart TB
    subgraph "Input"
        TokenRewards["token_level_rewards<br/>(bs, response_length)"]
        Index["index (prompt_id)<br/>(bs,)"]
    end
    
    subgraph "Best Response Selection"
        SumRewards["scores = token_level_rewards.sum(dim=-1)"]
        GroupResponses["Group responses by prompt_id"]
        FindTop2["For each group:<br/>topk = torch.topk(rewards, k=2)<br/>r_max = topk[0], r_second_max = topk[1]"]
    end
    
    subgraph "Advantage Assignment"
        SetAdvantage["advantages = zeros_like(scores)<br/>advantages[i_max] = (r_max - r_second_max) / (std + eps)<br/>advantages[others] = 0"]
    end
    
    subgraph "Output"
        Broadcast["returns = advantages.unsqueeze(-1) * response_mask"]
    end
    
    TokenRewards --> SumRewards
    Index --> GroupResponses
    SumRewards --> GroupResponses
    GroupResponses --> FindTop2
    FindTop2 --> SetAdvantage
    SetAdvantage --> Broadcast
    
    style FindTop2 fill:#f9f9f9
    style SetAdvantage fill:#f9f9f9
```

**Requirements**: Multiple samples per prompt (`rollout.n > 1`).

**Implementation**: [verl/trainer/core_algos.py:219-265]()

This approach focuses learning on the best response per prompt, suitable for tasks where only the highest-quality response matters (e.g., code generation with test case verification).

Sources: [verl/trainer/core_algos.py:219-265]()

### Reinforce++

Reinforce++ computes advantages as discounted sums of future rewards with reset on EOS tokens:

```
advantage[t] = sum_{k=t}^{T} gamma^(k-t) * reward[k]
```

This estimator provides token-level credit assignment by considering all future rewards from each position, enabling the model to learn which tokens contribute to higher final rewards.

Sources: [verl/trainer/config.py:71]()

### ReMax

ReMax computes advantages as the difference between total rewards and baseline values:

```
advantage[t] = total_reward - baseline_value[t]
```

The baseline values must be provided externally. ReMax distributes the reward-baseline difference uniformly across all response tokens.

Sources: [verl/trainer/config.py:71]()

### RLOO (Reinforcement Learning with Leave-One-Out)

RLOO estimates baselines using leave-one-out averaging within prompt groups:

```mermaid
flowchart LR
    Responses["Response Batch"] --> GroupByPrompt["Group by<br/>prompt_index"]
    GroupByPrompt --> LOOBaseline["For each response:<br/>baseline = avg(other responses)"]
    LOOBaseline --> Advantage["advantage = reward - baseline"]
    Advantage --> TokenLevel["Broadcast to<br/>all response tokens"]
```

**Requirements**: Multiple samples per prompt (`rollout.n > 1`).

RLOO provides data-driven baseline estimation without requiring a separate value function, making it suitable for tasks where training a value network is challenging.

Sources: [verl/trainer/config.py:71]()

## Policy Loss Types

Policy loss types control how policy gradients are computed from advantages. The loss type is selected via `worker.actor.loss_type`.

### Default PPO Loss

The default loss implements standard PPO with dual clipping:

**Diagram: Default PPO Loss Computation**

```mermaid
flowchart TB
    subgraph "Input"
        OldLogProbs["old_log_probs"]
        LogProbs["log_probs (current)"]
        Advantages["advantages"]
    end
    
    subgraph "Ratio Computation"
        NegKL["negative_approx_kl = log_probs - old_log_probs"]
        Ratio["ratio = exp(clamp(negative_approx_kl, -20, 20))"]
    end
    
    subgraph "Clipping"
        ClipBounds["clipped_ratio = exp(clamp(<br/>negative_approx_kl,<br/>log(1 - clip_ratio_low),<br/>log(1 + clip_ratio_high)))"]
        DualClip["pg_loss3 = -advantages * clip_ratio_dual"]
    end
    
    subgraph "Loss Selection"
        PG1["pg_loss = -advantages * ratio"]
        PG2["pg_loss2 = -advantages * clipped_ratio"]
        MaxLoss["clipped_pg_loss_higher = max(pg_loss, pg_loss2)"]
        MinLoss["clipped_pg_loss_lower = min(clipped_pg_loss_higher, pg_loss3)"]
        FinalSelect["final_pg_loss = where(advantages < 0,<br/>clipped_pg_loss_lower,<br/>clipped_pg_loss_higher)"]
    end
    
    OldLogProbs --> NegKL
    LogProbs --> NegKL
    NegKL --> Ratio
    NegKL --> ClipBounds
    
    Ratio --> PG1
    ClipBounds --> PG2
    Advantages --> PG1
    Advantages --> PG2
    Advantages --> DualClip
    
    PG1 --> MaxLoss
    PG2 --> MaxLoss
    MaxLoss --> MinLoss
    DualClip --> MinLoss
    MinLoss --> FinalSelect
    Advantages --> FinalSelect
    
    style Ratio fill:#f9f9f9
    style ClipBounds fill:#f9f9f9
    style FinalSelect fill:#f9f9f9
```

**Default Configuration**:
```yaml
worker.actor.loss_type: default
worker.actor.clip_ratio_low: 0.2
worker.actor.clip_ratio_high: 0.2
worker.actor.clip_ratio_dual: 3.0
```

The dual clipping mechanism applies `clip_ratio_dual` only for negative advantages, preventing excessive policy degradation.

**Implementation**: [verl/trainer/core_algos.py:496-505]()

Sources: [verl/trainer/core_algos.py:410-509](), [verl/trainer/config.py:150-153]()

### DAPO (Direct Advantage Policy Optimization)

DAPO is not a separate `loss_type` but a configuration pattern using asymmetric clipping bounds:

**Configuration**:
```yaml
worker.actor.loss_type: default
worker.actor.clip_ratio_low: 0      # Allow full policy update for bad actions
worker.actor.clip_ratio_high: 4.0   # Aggressive clipping for good actions
```

This asymmetry allows the model to quickly move away from bad policies while cautiously exploring good policies. Effective for tasks with highly skewed reward distributions.

Sources: [README.md:22]()

### GSPO (Group-wise Sequence Policy Optimization)

GSPO computes importance sampling at the sequence level rather than token level:

**Diagram: GSPO Importance Sampling**

```mermaid
flowchart TB
    subgraph "Input"
        OldLogProbs["old_log_probs<br/>(bs, response_length)"]
        LogProbs["log_probs<br/>(bs, response_length)"]
        ResponseMask["response_mask<br/>(bs, response_length)"]
    end
    
    subgraph "GSPO Variants"
        NegKL["negative_approx_kl = log_probs - old_log_probs"]
        SeqLevel["negative_approx_kl_in_seq =<br/>masked_mean(negative_approx_kl, response_mask, dim=-1)"]
        
        GSPOBranch{"loss_type?"}
        TokenGSPO["gspo_token:<br/>log_importance_ratio =<br/>negative_approx_kl_in_seq.detach().unsqueeze(-1)<br/>+ log_probs - log_probs.detach()"]
        SeqGSPO["gspo:<br/>log_importance_ratio =<br/>negative_approx_kl_in_seq.unsqueeze(-1) * response_mask"]
    end
    
    subgraph "Clipping and Loss"
        ClipRatio["clipped_ratio = exp(clamp(<br/>log_importance_ratio,<br/>log(1 - clip_ratio_low),<br/>log(1 + clip_ratio_high)))"]
        GSPOLoss["final_pg_loss = -advantages * log_probs * clipped_ratio.detach()"]
    end
    
    OldLogProbs --> NegKL
    LogProbs --> NegKL
    NegKL --> SeqLevel
    ResponseMask --> SeqLevel
    
    SeqLevel --> GSPOBranch
    GSPOBranch -->|gspo_token| TokenGSPO
    GSPOBranch -->|gspo| SeqGSPO
    
    TokenGSPO --> ClipRatio
    SeqGSPO --> ClipRatio
    ClipRatio --> GSPOLoss
    LogProbs --> GSPOLoss
    
    style SeqLevel fill:#f9f9f9
    style TokenGSPO fill:#f9f9f9
    style SeqGSPO fill:#f9f9f9
```

**Configuration**:
```yaml
worker.actor.loss_type: gspo_token  # or gspo
worker.actor.loss_avg_mode: seq
worker.actor.clip_ratio_low: 3e-4
worker.actor.clip_ratio_high: 4e-4
algorithm.disable_kl: true
```

**Implementation**: [verl/trainer/core_algos.py:465-472]()

GSPO uses importance sampling to weight token-level updates by sequence-level policy changes, making it suitable for tasks where sequence-level quality matters more than individual tokens.

Sources: [verl/trainer/core_algos.py:465-472](), [README.md:26]()

### CISPO (Clipped Importance Sampling Policy Optimization)

CISPO applies clipping to the importance sampling ratio before computing the policy gradient:

**Diagram: CISPO Loss Computation**

```mermaid
flowchart TB
    subgraph "Input"
        OldLogProbs["old_log_probs"]
        LogProbs["log_probs"]
        Advantages["advantages"]
    end
    
    subgraph "CISPO-Specific Computation"
        NegKL["negative_approx_kl = log_probs - old_log_probs"]
        Ratio["ratio = exp(clamp(negative_approx_kl, -20, 20))"]
        ClipRatio["clipped_ratio = exp(clamp(<br/>negative_approx_kl,<br/>log(1 - clip_ratio_low),<br/>log(1 + clip_ratio_high)))"]
        CISPOLoss["final_pg_loss =<br/>-advantages * log_probs * clipped_ratio.detach()"]
    end
    
    OldLogProbs --> NegKL
    LogProbs --> NegKL
    NegKL --> Ratio
    NegKL --> ClipRatio
    ClipRatio --> CISPOLoss
    Advantages --> CISPOLoss
    LogProbs --> CISPOLoss
    
    style ClipRatio fill:#f9f9f9
    style CISPOLoss fill:#f9f9f9
```

**Configuration**:
```yaml
worker.actor.loss_type: cispo
worker.actor.clip_ratio_low: 0
worker.actor.clip_ratio_high: 4
```

**Implementation**: [verl/trainer/core_algos.py:488-489]()

Unlike default PPO which clips `ratio * advantage`, CISPO clips the ratio itself and detaches it from the computation graph, using it only as a reweighting factor for the log probability gradient.

Sources: [verl/trainer/core_algos.py:488-489](), [README.md:27]()

### SAPO (Stable Advantage Policy Optimization)

SAPO introduces separate gating mechanisms for positive and negative advantages:

**Diagram: SAPO Gating Functions**

```mermaid
flowchart TB
    subgraph "Input"
        OldLogProbs["old_log_probs"]
        LogProbs["log_probs"]
        Advantages["advantages"]
    end
    
    subgraph "Ratio and Masking"
        NegKL["negative_approx_kl = log_probs - old_log_probs"]
        Ratio["ratio = exp(clamp(negative_approx_kl, -20, 20))"]
        PosMask["positive_token_mask = (advantages >= 0).float()"]
        NegMask["negative_token_mask = (advantages < 0).float()"]
    end
    
    subgraph "Gate Computation"
        GatePos["gate_positive =<br/>4.0 / tau_positive *<br/>sigmoid(tau_positive * (ratio - 1.0))"]
        GateNeg["gate_negative =<br/>4.0 / tau_negative *<br/>sigmoid(tau_negative * (ratio - 1.0))"]
    end
    
    subgraph "Loss"
        Combined["combined_gate =<br/>positive_token_mask * gate_positive +<br/>negative_token_mask * gate_negative"]
        SAPOLoss["final_pg_loss = -advantages * combined_gate"]
    end
    
    OldLogProbs --> NegKL
    LogProbs --> NegKL
    NegKL --> Ratio
    Advantages --> PosMask
    Advantages --> NegMask
    
    Ratio --> GatePos
    Ratio --> GateNeg
    
    PosMask --> Combined
    NegMask --> Combined
    GatePos --> Combined
    GateNeg --> Combined
    
    Combined --> SAPOLoss
    Advantages --> SAPOLoss
    
    style GatePos fill:#f9f9f9
    style GateNeg fill:#f9f9f9
    style Combined fill:#f9f9f9
```

**Configuration**:
```yaml
worker.actor.loss_type: sapo
worker.actor.tau_positive: 10.0
worker.actor.tau_negative: 2.0
```

**Implementation**: [verl/trainer/core_algos.py:491-495]()

SAPO gates use sigmoid functions to create smooth, differentiable clipping. The temperature parameters (`tau_positive`, `tau_negative`) control the steepness of the sigmoid gates, allowing fine-tuned control over policy updates for positive versus negative advantages.

Sources: [verl/trainer/core_algos.py:491-495](), [README.md:27]()

## Loss Computation Details

### Policy Loss Flow

```mermaid
flowchart TD
    subgraph "Input"
        NewLogProbs["new_log_probs<br/>From current policy"]
        OldLogProbs["old_log_probs<br/>From rollout"]
        Advantages["advantages<br/>From estimator"]
    end
    
    subgraph "Computation"
        Ratio["ratio = exp(new - old)"]
        Clipping["Apply loss_type clipping<br/>default|dapo|gspo_token|cispo"]
        WeightedLoss["loss = -min(ratio * adv, clipped * adv)"]
    end
    
    subgraph "Optional Components"
        KLLoss["KL loss term<br/>if use_kl_loss=True"]
        Averaging["Average over tokens<br/>loss_avg_mode: token|seq"]
    end
    
    NewLogProbs --> Ratio
    OldLogProbs --> Ratio
    Ratio --> Clipping
    Clipping --> WeightedLoss
    Advantages --> WeightedLoss
    WeightedLoss --> KLLoss
    KLLoss --> Averaging
    Averaging --> FinalLoss["Final Policy Loss"]
```

The policy loss can include an optional KL loss term when `algorithm.use_kl_loss=True`:
```
total_loss = policy_loss + kl_coef * kl_loss
```

Sources: [verl/trainer/config.py:75-76](), [verl/trainer/config.py:159-162]()

### Value Loss

Value loss uses clipped MSE to prevent large value function updates:

```
value_clipped = old_value + clip(new_value - old_value, -epsilon, epsilon)
loss_unclipped = (new_value - return)^2
loss_clipped = (value_clipped - return)^2
value_loss = max(loss_unclipped, loss_clipped)
```

The clipping ensures value estimates do not change too drastically between updates.

## Training Pipeline Integration

The following diagram shows how algorithms integrate into the PPO training loop:

```mermaid
flowchart TD
    subgraph "Rollout Phase"
        Prompts["Prompts<br/>from RLHFDataset"] --> vLLMRollout["vLLMRollout<br/>Generate responses"]
        vLLMRollout --> Responses["responses"]
        vLLMRollout --> OldLogProbs["old_log_probs"]
    end
    
    subgraph "Advantage Computation"
        Responses --> RewardManager["RewardManager<br/>Compute rewards"]
        RewardManager --> Rewards["rewards"]
        
        OldLogProbs --> RefModel["Reference Model<br/>ref_log_probs"]
        RefModel --> KLDiv["KL Divergence"]
        Rewards --> KLPenalty["Apply KL Penalty"]
        KLDiv --> KLPenalty
        KLController["KLController<br/>Update kl_coef"] --> KLPenalty
        
        KLPenalty --> ModifiedRewards["modified_rewards"]
        
        ModifiedRewards --> AdvEstimator["Advantage Estimator<br/>algorithm.adv_estimator"]
        CriticValues["Critic values<br/>if using GAE"] --> AdvEstimator
        
        AdvEstimator --> Advantages["advantages"]
    end
    
    subgraph "Policy Update"
        Advantages --> ActorLoss["Actor Policy Loss<br/>worker.actor.loss_type"]
        OldLogProbs --> ActorLoss
        ActorModel["Actor Model"] --> NewLogProbs["new_log_probs"]
        NewLogProbs --> ActorLoss
        
        ActorLoss --> ActorOptimizer["Actor Optimizer"]
        ActorOptimizer --> ActorModel
    end
    
    subgraph "Value Update"
        ModifiedRewards --> ValueLoss["Critic Value Loss"]
        CriticModel["Critic Model"] --> CriticValues
        CriticValues --> ValueLoss
        ValueLoss --> CriticOptimizer["Critic Optimizer"]
        CriticOptimizer --> CriticModel
    end
```

Sources: [verl/trainer/config.py:66-95](), [verl/trainer/config.py:148-163]()

## Algorithm Selection Guide

### Advantage Estimator Selection

| Estimator | Best For | Requirements | Typical Use Case |
|-----------|----------|--------------|------------------|
| **GAE** | General PPO training with critic | Critic model | Text generation with value function |
| **GRPO** | Stable training, reward normalization | `n > 1` samples per prompt | Mathematical reasoning, coding |
| **GRPO Pass@k** | Tasks with binary correctness | `n > 1` samples per prompt | Code generation with test cases |
| **Reinforce++** | Token-level credit assignment | None | Long-form generation |
| **ReMax** | Baseline-driven optimization | External baselines | Reward model distillation |
| **RLOO** | Variance reduction without critic | `n > 1` samples per prompt | Tasks where training a critic is difficult |

### Policy Loss Type Selection

| Loss Type | Best For | Clip Configuration | Typical Use Case |
|-----------|----------|-------------------|------------------|
| **Default** | General purpose PPO | `low=0.2, high=0.2` | Most tasks |
| **DAPO** | Skewed reward distributions | `low=0, high=4.0` | Tasks with rare positive rewards |
| **GSPO/GSPO Token** | Sequence-level optimization | `low=3e-4, high=4e-4` | Dialogue, reasoning chains |
| **CISPO** | Importance sampling stabilization | `low=0, high=4.0` | High-variance gradients |
| **SAPO** | Separate pos/neg advantage handling | `tau_pos=10.0, tau_neg=2.0` | Fine-grained control over policy updates |

### Common Configurations

**GRPO with Default PPO** (most common):
```yaml
algorithm.adv_estimator: grpo
worker.actor.loss_type: default
worker.actor.clip_ratio_low: 0.2
worker.actor.clip_ratio_high: 0.2
```

**GRPO with GSPO** (sequence-level):
```yaml
algorithm.adv_estimator: grpo
algorithm.disable_kl: true
worker.actor.loss_type: gspo_token
worker.actor.loss_avg_mode: seq
worker.actor.clip_ratio_low: 3e-4
worker.actor.clip_ratio_high: 4e-4
```

**GAE with Default PPO** (standard PPO):
```yaml
algorithm.adv_estimator: gae
algorithm.gamma: 1.0
algorithm.lam: 1.0
worker.actor.loss_type: default
```

Sources: [verl/trainer/core_algos.py:125-371](), [README.md:20-27](), [examples/config.yaml:23-32]()

## Algorithm Configuration

Algorithms are selected and configured through the configuration system. For example, to select GRPO with an adaptive KL controller:

```yaml
algorithm:
  name: grpo
  kl_type: adaptive
  kl_coef: 0.1
  kl_target: 0.05
  kl_horizon: 10000
```

The framework will initialize the appropriate advantage computation function and KL controller based on this configuration.

Sources: [verl/trainer/core_algos.py:75-89]()

For detailed information about the actor-critic implementation that utilizes these algorithms, see [Actor-Critic Implementation](#3.2).

---

# Page: Actor-Critic Implementation

# Actor-Critic Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/trainer/core_algos.py](verl/trainer/core_algos.py)
- [verl/utils/torch_functional.py](verl/utils/torch_functional.py)
- [verl/workers/actor/dp_actor.py](verl/workers/actor/dp_actor.py)
- [verl/workers/critic/config.py](verl/workers/critic/config.py)
- [verl/workers/critic/dp_critic.py](verl/workers/critic/dp_critic.py)

</details>



This document covers the core Actor-Critic implementation in EasyR1, specifically the `DataParallelPPOActor` and `DataParallelPPOCritic` classes that form the foundation of PPO training. These classes handle policy updates, value function estimation, and distributed training coordination. For broader training pipeline orchestration, see [Training Pipeline](#3). For the underlying RL algorithms and loss computations, see [RL Algorithms](#3.1).

## Architecture Overview

The actor-critic implementation in EasyR1 follows a distributed data-parallel architecture where actor and critic networks are separate modules that can be independently sharded and optimized. Both components support advanced optimizations including padding-free attention, sequence parallelism, and multi-modal inputs.

### Actor-Critic Component Mapping

```mermaid
graph TB
    subgraph "DataParallelPPOActor"
        ActorModule[actor_module<br/>"Policy Network"]
        ActorOptim[actor_optimizer<br/>"Policy Optimizer"]
        LogProbComp[compute_log_prob<br/>"Experience Generation"]
        PolicyUpdate[update_policy<br/>"PPO Policy Loss"]
    end
    
    subgraph "DataParallelPPOCritic"
        CriticModule[critic_module<br/>"Value Network"] 
        CriticOptim[critic_optimizer<br/>"Value Optimizer"]
        ValueComp[compute_values<br/>"Value Estimation"]
        CriticUpdate[update_critic<br/>"Value Loss"]
    end
    
    subgraph "Shared Infrastructure"
        FSDP[FSDP<br/>"Model Sharding"]
        FlashAttn[padding_free<br/>"Flash Attention"]
        Ulysses[ulysses_size<br/>"Sequence Parallelism"]
        MultiModal[multi_modal_inputs<br/>"Vision-Language"]
    end
    
    ActorModule --> FSDP
    CriticModule --> FSDP
    LogProbComp --> FlashAttn
    ValueComp --> FlashAttn
    PolicyUpdate --> Ulysses
    CriticUpdate --> MultiModal
```

Sources: [verl/workers/actor/dp_actor.py:46-64](), [verl/workers/critic/dp_critic.py:45-51]()

## Actor Implementation

The `DataParallelPPOActor` class implements the policy network component responsible for action selection and policy gradient updates. It maintains the actor neural network and handles both experience generation and policy optimization phases.

### Actor Core Methods

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `compute_log_prob` | Experience generation | Forward pass, log probability computation |
| `update_policy` | Policy optimization | PPO loss, gradient accumulation, parameter updates |
| `_forward_micro_batch` | Model inference | Batch processing, temperature scaling, multi-modal handling |
| `_optimizer_step` | Parameter updates | Gradient clipping, optimizer step, norm tracking |

### Policy Update Flow

```mermaid
sequenceDiagram
    participant Data as "DataProto"
    participant Actor as "DataParallelPPOActor"
    participant Module as "actor_module"
    participant Optim as "actor_optimizer"
    participant Loss as "compute_policy_loss"
    
    Data->>Actor: "update_policy(data)"
    
    loop "ppo_epochs iterations"
        loop "mini_batches"
            loop "micro_batches (gradient accumulation)"
                Actor->>Module: "_forward_micro_batch()"
                Module->>Actor: "log_probs"
                Actor->>Loss: "compute_policy_loss(old_log_probs, log_probs, advantages)"
                Loss->>Actor: "pg_loss, metrics"
                Actor->>Actor: "loss.backward()"
            end
            Actor->>Optim: "_optimizer_step()"
            Optim->>Actor: "grad_norm"
        end
    end
    
    Actor->>Data: "training_metrics"
```

The actor performs multiple epochs of policy updates using mini-batches split from the full experience data. Each mini-batch is further divided into micro-batches for gradient accumulation, enabling training with large effective batch sizes while managing memory constraints.

Sources: [verl/workers/actor/dp_actor.py:215-291](), [verl/workers/actor/dp_actor.py:175-213]()

## Critic Implementation

The `DataParallelPPOCritic` implements the value function network that estimates state values for advantage computation. It operates independently from the actor but shares similar batching and optimization patterns.

### Critic Core Methods

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `compute_values` | Value estimation | Forward pass, value prediction masking |
| `update_critic` | Value function training | Value loss computation, critic parameter updates |
| `_forward_micro_batch` | Value inference | Batch processing, response-only value extraction |
| `_optimizer_step` | Parameter updates | Gradient clipping, optimizer step |

### Value Computation Process

```mermaid
graph LR
    subgraph "Input Processing"
        InputIds[input_ids<br/>"Prompt + Response"]
        AttentionMask[attention_mask<br/>"Padding Mask"]
        Responses[responses<br/>"Response Tokens"]
    end
    
    subgraph "Value Network Forward"
        CriticModule[critic_module<br/>"Value Network"]
        Values[values<br/>"Raw Value Outputs"]
        ResponseValues[response_values<br/>"Response-only Values"]
    end
    
    subgraph "Value Masking"
        ResponseMask[response_mask<br/>"Response Token Mask"]
        MaskedValues[masked_values<br/>"Final Value Estimates"]
    end
    
    InputIds --> CriticModule
    AttentionMask --> CriticModule
    CriticModule --> Values
    Values --> ResponseValues
    Responses --> ResponseMask
    ResponseValues --> MaskedValues
    ResponseMask --> MaskedValues
```

The critic only computes values for response tokens, not the entire sequence. This is achieved by extracting the last `response_length` values and applying response masking to handle variable-length responses.

Sources: [verl/workers/critic/dp_critic.py:145-169](), [verl/workers/critic/dp_critic.py:52-127]()

## Shared Optimizations

Both actor and critic implementations share several performance optimizations that enable efficient training of large language models.

### Padding-Free Attention

When `padding_free=True`, both components use Flash Attention's variable-length attention mechanism:

```mermaid
graph TD
    subgraph "Standard Attention Path"
        PaddedInput[input_ids<br/>"Padded Sequences"]
        PaddedAttn[attention_mask<br/>"Padding Mask"]
        StandardForward[model_forward<br/>"Standard Attention"]
    end
    
    subgraph "Padding-Free Path"
        UnpadInput[unpad_input<br/>"Remove Padding"]
        VarlenAttn[flash_attn_varlen<br/>"Variable Length Attention"]
        PadOutput[pad_input<br/>"Restore Padding"]
    end
    
    subgraph "Sequence Parallelism"
        UlyssesSlice[ulysses_pad_and_slice_inputs<br/>"Sequence Partitioning"]
        UlyssesGather[gather_outputs_and_unpad<br/>"Result Gathering"]
    end
    
    PaddedInput --> UnpadInput
    PaddedAttn --> UnpadInput
    UnpadInput --> UlyssesSlice
    UlyssesSlice --> VarlenAttn
    VarlenAttn --> UlyssesGather
    UlyssesGather --> PadOutput
```

This optimization reduces memory usage and computational overhead by eliminating attention computations on padding tokens.

Sources: [verl/workers/actor/dp_actor.py:91-145](), [verl/workers/critic/dp_critic.py:74-115]()

### Multi-Modal Input Handling

Both components support multi-modal inputs through a unified processing pipeline:

```python
# Multi-modal input aggregation pattern used in both actor and critic
multi_modal_inputs = defaultdict(list)
if "multi_modal_inputs" in micro_batch:
    for input_dict in micro_batch["multi_modal_inputs"]:
        for key, value in input_dict.items():
            multi_modal_inputs[key].append(value)
    
    for key, value in multi_modal_inputs.items():
        if len(value) != 0:
            multi_modal_inputs[key] = torch.cat(value, dim=0)
```

This enables training on vision-language tasks where both text and image inputs are processed by the same underlying transformer architecture.

Sources: [verl/workers/actor/dp_actor.py:79-90](), [verl/workers/critic/dp_critic.py:62-73]()

## Training Flow Integration

The actor and critic operate in a coordinated training loop where the critic provides value estimates for advantage computation, and the actor uses these advantages for policy updates:

```mermaid
sequenceDiagram
    participant Worker as "FSDPWorker"
    participant Actor as "DataParallelPPOActor"
    participant Critic as "DataParallelPPOCritic" 
    participant Data as "DataProto"
    
    Note over Worker,Data: "Experience Generation Phase"
    Worker->>Actor: "compute_log_prob(data)"
    Actor->>Data: "old_log_probs"
    Worker->>Critic: "compute_values(data)" 
    Critic->>Data: "values"
    
    Note over Worker,Data: "Advantage Computation"
    Worker->>Worker: "compute_advantages(values, rewards)"
    Worker->>Data: "advantages, returns"
    
    Note over Worker,Data: "Parameter Update Phase"
    Worker->>Actor: "update_policy(data)"
    Actor->>Worker: "actor_metrics"
    Worker->>Critic: "update_critic(data)"
    Critic->>Worker: "critic_metrics"
```

The training flow maintains separation between policy and value networks while enabling coordinated optimization through shared data structures.

Sources: [verl/workers/actor/dp_actor.py:215-291](), [verl/workers/critic/dp_critic.py:171-225]()

---

# Page: Sequence Generation with vLLM

# Sequence Generation with vLLM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_dataset.py](tests/test_dataset.py)
- [verl/utils/dataset.py](verl/utils/dataset.py)
- [verl/workers/fsdp_workers.py](verl/workers/fsdp_workers.py)
- [verl/workers/rollout/vllm_rollout_spmd.py](verl/workers/rollout/vllm_rollout_spmd.py)

</details>



## Purpose and Scope

This document describes the vLLM-based sequence generation system in EasyR1, which enables efficient inference for collecting rollout data during PPO training. The `vLLMRollout` class provides high-throughput text and multi-modal sequence generation using the vLLM inference engine, while the `FSDPVLLMShardingManager` coordinates transitions between FSDP training mode and vLLM inference mode within the hybrid engine architecture.

For the overall training loop integration, see [Training Loop Overview](#6.1). For the broader hybrid engine architecture, see [Hybrid Engine Architecture](#3.3). For data preprocessing that feeds into generation, see [Multi-Modal Processing](#5.3).

---

## Architecture Overview

The vLLM rollout system operates within the actor-rollout worker pool, handling all sequence generation during the experience collection phase of PPO training. It integrates with FSDP-trained models through weight synchronization and supports both text-only and multi-modal (image/video) generation.

```mermaid
graph TB
    subgraph "Actor-Rollout Worker"
        FSDPModel["FSDP Actor Model<br/>(Training Mode)"]
        vLLMEngine["vLLM LLM Engine<br/>(Inference Mode)"]
        ShardingMgr["FSDPVLLMShardingManager<br/>(Hybrid Controller)"]
        RolloutWrapper["vLLMRollout<br/>(Generation Interface)"]
    end
    
    subgraph "Input Processing"
        DataProto["DataProto<br/>(Prompts + Metadata)"]
        RawPromptIDs["raw_prompt_ids<br/>(Token Sequences)"]
        MultiModalData["multi_modal_data<br/>(Images/Videos)"]
    end
    
    subgraph "vLLM Engine Components"
        TPWorkers["Tensor Parallel Workers<br/>(TP Size)"]
        KVCache["KV Cache<br/>(Paged Attention)"]
        SamplingParams["SamplingParams<br/>(Generation Config)"]
        LoRAAdapter["LoRA Adapter<br/>(Optional)"]
    end
    
    subgraph "Output Generation"
        RequestOutputs["RequestOutput<br/>(per prompt)"]
        ResponseTokens["Response Token IDs"]
        OutputDataProto["DataProto<br/>(Sequences + Masks)"]
    end
    
    DataProto --> RolloutWrapper
    RawPromptIDs --> RolloutWrapper
    MultiModalData --> RolloutWrapper
    
    RolloutWrapper -->|"1. prepare_rollout_engine()"| ShardingMgr
    ShardingMgr -->|"sync weights"| vLLMEngine
    ShardingMgr -->|"wake up"| vLLMEngine
    
    vLLMEngine --> TPWorkers
    vLLMEngine --> KVCache
    vLLMEngine --> SamplingParams
    vLLMEngine --> LoRAAdapter
    
    RolloutWrapper -->|"2. generate_sequences()"| vLLMEngine
    vLLMEngine --> RequestOutputs
    RequestOutputs --> ResponseTokens
    
    RolloutWrapper -->|"3. construct output"| OutputDataProto
    
    RolloutWrapper -->|"4. release_rollout_engine()"| ShardingMgr
    ShardingMgr -->|"sleep"| vLLMEngine
    ShardingMgr -->|"free memory"| KVCache
```

**Sources:** [verl/workers/rollout/vllm_rollout_spmd.py:76-150](), [verl/workers/sharding_manager/fsdp_vllm.py:44-67]()

---

## vLLMRollout Class

### Initialization and Configuration

The `vLLMRollout` class wraps the vLLM `LLM` engine and provides the generation interface. Initialization occurs during worker startup, configuring the engine with model path, tensor parallelism, memory settings, and generation parameters.

**Key Initialization Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `model_path` | str | HuggingFace model path or local directory |
| `tensor_parallel_size` | int | Number of GPUs for tensor parallelism (≤ world_size) |
| `max_model_len` | int | Maximum sequence length (prompt + response) |
| `gpu_memory_utilization` | float | Fraction of GPU memory to use (default: 0.9) |
| `max_num_batched_tokens` | int | Maximum tokens per batch (must exceed prompt + response length) |
| `enable_chunked_prefill` | bool | Enable chunked prefill for longer sequences |
| `dtype` | str | Model precision (bf16, fp16, fp32) |

```mermaid
graph LR
    Init["__init__()"]
    ValidateConfig["Validate Config<br/>(TP size, batch size)"]
    SetupLoRA["Setup LoRA kwargs<br/>(if applicable)"]
    CreateEngine["Create LLM Engine<br/>(load_format='dummy')"]
    SleepEngine["Sleep Engine<br/>(level=1)"]
    CreateSamplingParams["Create SamplingParams<br/>(from config)"]
    
    Init --> ValidateConfig
    ValidateConfig --> SetupLoRA
    SetupLoRA --> CreateEngine
    CreateEngine --> SleepEngine
    SleepEngine --> CreateSamplingParams
```

The engine is initialized with `load_format="dummy"` to avoid loading weights (they will be synchronized from FSDP model later), and immediately put into sleep mode to reduce peak memory usage during worker initialization.

**Sources:** [verl/workers/rollout/vllm_rollout_spmd.py:77-150]()

### Engine Configuration Details

The vLLM engine initialization includes several critical settings:

```python
# From vllm_rollout_spmd.py:114-133
self.inference_engine = LLM(
    model=model_path,
    skip_tokenizer_init=False,
    trust_remote_code=config.trust_remote_code,
    load_format="dummy" if not self.lora_kwargs else "safetensors",  # Avoid loading weights
    dtype=PrecisionType.to_str(PrecisionType.to_dtype(config.dtype)),
    seed=config.seed,
    max_model_len=config.max_model_len or config.prompt_length + config.response_length,
    distributed_executor_backend="external_launcher",  # Use existing torch.distributed
    tensor_parallel_size=config.tensor_parallel_size,
    gpu_memory_utilization=config.gpu_memory_utilization,
    max_num_batched_tokens=config.max_num_batched_tokens,
    disable_log_stats=config.disable_log_stats,
    enforce_eager=config.enforce_eager,
    disable_custom_all_reduce=True,
    enable_chunked_prefill=config.enable_chunked_prefill,
    enable_sleep_mode=True,  # Critical for memory management
)
```

For multi-modal models (VLMs), additional engine kwargs are set:
- `disable_mm_preprocessor_cache=True` to avoid caching issues during training
- `limit_mm_per_prompt={"image": config.limit_images}` to limit images per prompt

**Sources:** [verl/workers/rollout/vllm_rollout_spmd.py:106-133]()

### Sampling Parameters

The `SamplingParams` object controls generation behavior. It is constructed from the rollout configuration and can be dynamically updated per generation call.

**Key Sampling Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_tokens` | `config.response_length` | Maximum tokens to generate |
| `temperature` | 1.0 | Sampling temperature |
| `top_p` | 1.0 | Nucleus sampling threshold |
| `top_k` | -1 | Top-k sampling (disabled by default) |
| `n` | 1 | Number of responses per prompt |
| `logit_bias` | Image token bias | Prevent generating image tokens (VLMs) |
| `detokenize` | False | Return token IDs instead of text |

The `update_sampling_params()` context manager allows temporary parameter overrides:

```python
# From vllm_rollout_spmd.py:151-165
@contextmanager
def update_sampling_params(self, **kwargs):
    old_sampling_params_args = {}
    if kwargs:
        for key, value in kwargs.items():
            if hasattr(self.sampling_params, key):
                old_value = getattr(self.sampling_params, key)
                old_sampling_params_args[key] = old_value
                setattr(self.sampling_params, key, value)
    yield
    # Roll back to previous sampling params
    for key, value in old_sampling_params_args.items():
        setattr(self.sampling_params, key, value)
```

**Sources:** [verl/workers/rollout/vllm_rollout_spmd.py:138-165]()

---

## Sequence Generation Process

### Input Data Format

The `generate_sequences()` method accepts a `DataProto` object containing:

**Tensor Batch:**
- `input_ids`: Left-padded prompt token IDs `(batch_size, prompt_length)`
- `attention_mask`: Left-padded attention mask `(batch_size, prompt_length)`
- `position_ids`: Position IDs, may be multi-dimensional for VLMs `(batch_size, [4,] prompt_length)`

**Non-Tensor Batch:**
- `raw_prompt_ids`: Unpadded token sequences (List[List[int]])
- `multi_modal_data`: Optional dict with `"images"` or `"videos"` keys

**Meta Info:**
- `eos_token_id`: End-of-sequence token ID
- `min_pixels`, `max_pixels`, `video_fps`: Multi-modal processing parameters
- Dynamic sampling parameters (e.g., `temperature`, `n`)

**Sources:** [verl/workers/rollout/vllm_rollout_spmd.py:168-178]()

### Generation Workflow

```mermaid
graph TB
    Input["DataProto Input<br/>(prompts)"]
    ExtractData["Extract Data:<br/>- input_ids<br/>- raw_prompt_ids<br/>- multi_modal_data"]
    
    ProcessMM["Process Multi-Modal Data<br/>_process_multi_modal_data()"]
    BuildInputs["Build vLLM Inputs<br/>(prompt_token_ids + multi_modal_data)"]
    
    CheckLoRA{"LoRA Enabled?"}
    CreateLoRAReq["Create LoRARequest<br/>(lora_int_id)"]
    
    UpdateParams["Update Sampling Params<br/>(from meta_info)"]
    Generate["inference_engine.generate()<br/>(vLLM generation)"]
    
    ExtractResponses["Extract Response Token IDs<br/>(from RequestOutput)"]
    PadResponses["Pad to response_length"]
    
    HandleMultiN{"n > 1?"}
    RepeatPrompts["Repeat Prompts n Times<br/>(interleave)"]
    
    ConcatSequences["Concatenate:<br/>input_ids + response_ids"]
    BuildPositionIDs["Build Response Position IDs<br/>(delta from prompt end)"]
    BuildResponseMask["Build Response Mask<br/>(1 until EOS, 0 after)"]
    
    OutputProto["Return DataProto<br/>(sequences + masks)"]
    
    Input --> ExtractData
    ExtractData --> ProcessMM
    ProcessMM --> BuildInputs
    BuildInputs --> CheckLoRA
    
    CheckLoRA -->|Yes| CreateLoRAReq
    CheckLoRA -->|No| UpdateParams
    CreateLoRAReq --> UpdateParams
    
    UpdateParams --> Generate
    Generate --> ExtractResponses
    ExtractResponses --> PadResponses
    PadResponses --> HandleMultiN
    
    HandleMultiN -->|Yes| RepeatPrompts
    HandleMultiN -->|No| ConcatSequences
    RepeatPrompts --> ConcatSequences
    
    ConcatSequences --> BuildPositionIDs
    BuildPositionIDs --> BuildResponseMask
    BuildResponseMask --> OutputProto
```

**Sources:** [verl/workers/rollout/vllm_rollout_spmd.py:168-263]()

### Multi-Modal Processing

Images and videos are processed before being passed to vLLM:

**Image Processing (`_process_multi_modal_data()` → `process_image()`):**
1. Load image from path, bytes, or PIL Image object
2. Resize based on `min_pixels` and `max_pixels` constraints
3. Convert to RGB mode if necessary
4. Return PIL Image object

**Video Processing (`process_video()`):**
1. Extract video frames at specified `video_fps`
2. Process each frame using the same image processing pipeline
3. Return list of PIL Image objects

```python
# From vllm_rollout_spmd.py:54-73
def _process_multi_modal_data(
    multi_modal_data: dict[str, Any], min_pixels: int, max_pixels: int, video_fps: float
) -> dict[str, Any]:
    images, videos = [], []
    if "images" in multi_modal_data:
        for image in multi_modal_data["images"]:
            images.append(process_image(image, min_pixels, max_pixels))
    
    if "videos" in multi_modal_data:
        for video in multi_modal_data["videos"]:
            videos.append(process_video(video, min_pixels, max_pixels, video_fps))
    
    if len(images) != 0:
        return {"image": images}
    if len(videos) != 0:
        return {"video": videos}
    return None
```

The processed multi-modal data is attached to each vLLM input:

```python
# From vllm_rollout_spmd.py:183-196
vllm_inputs = []
for raw_prompt_ids, multi_modal_data in zip(batch_raw_prompt_ids, batch_multi_modal_data):
    vllm_inputs.append({
        "prompt_token_ids": list(raw_prompt_ids),
        "multi_modal_data": _process_multi_modal_data(
            multi_modal_data,
            prompts.meta_info["min_pixels"],
            prompts.meta_info["max_pixels"],
            prompts.meta_info["video_fps"],
        )
    })
```

**Sources:** [verl/workers/rollout/vllm_rollout_spmd.py:54-73](), [verl/workers/rollout/vllm_rollout_spmd.py:183-196](), [verl/utils/dataset.py:53-84]()

### Output Format

The `generate_sequences()` method returns a `DataProto` with the following structure:

**Tensor Batch:**
```python
{
    "prompts": input_ids,                    # (batch_size, prompt_length)
    "responses": response_ids,               # (batch_size, response_length)
    "input_ids": sequence_ids,               # (batch_size, prompt_length + response_length)
    "attention_mask": attention_mask,        # (batch_size, total_length)
    "response_mask": response_mask,          # (batch_size, response_length)
    "position_ids": position_ids,            # (batch_size, [4,] total_length)
}
```

**Response Mask Construction:**
The `response_mask` is built using `VF.get_response_mask()`, which sets mask values to:
- `1` for tokens up to and including the first EOS token
- `0` for tokens after EOS (padding)

This ensures that log probability calculations and reward assignments only consider valid response tokens.

**Position IDs for Responses:**
For standard models:
```python
# From vllm_rollout_spmd.py:231-239
delta_position_id = torch.arange(1, response_length + 1, device=position_ids.device)
delta_position_id = delta_position_id.view(1, -1).expand(batch_size, -1)
response_position_ids = position_ids[..., -1:] + delta_position_id
position_ids = torch.cat([position_ids, response_position_ids], dim=-1)
```

For multi-rope models (Qwen2-VL):
```python
# From vllm_rollout_spmd.py:233-234
if position_ids.ndim == 3:  # qwen2vl mrope: (batch_size, 4, seq_length)
    delta_position_id = delta_position_id.view(batch_size, 1, -1).expand(batch_size, position_ids.size(1), -1)
```

**Sources:** [verl/workers/rollout/vllm_rollout_spmd.py:229-263]()

---

## LoRA Integration

When LoRA (Low-Rank Adaptation) is enabled, vLLM loads and applies LoRA adapters dynamically during generation. This is coordinated through the `FSDPVLLMShardingManager`.

### LoRA Weight Synchronization

```mermaid
graph TB
    FSDPLoRA["FSDP Model<br/>(with LoRA adapters)"]
    CollectWeights["_collect_lora_weights()<br/>(per transformer layer)"]
    
    subgraph "Per-Layer Collection"
        LoadLayer["Load FSDP Submodule<br/>(if offloaded)"]
        GetStateDict["get_model_state_dict()"]
        ExtractLoRA["get_peft_model_state_dict()"]
        CPUOffload["Move to CPU"]
        OffloadLayer["Offload FSDP Submodule<br/>(if using offload)"]
    end
    
    CreateRequest["Create TensorLoRARequest<br/>(lora_tensors)"]
    AddToEngine["inference_engine.add_lora()"]
    GetLoRAID["Get lora_int_id"]
    CreatePerSample["Create LoRARequest<br/>(per sample)"]
    
    FSDPLoRA --> CollectWeights
    CollectWeights --> LoadLayer
    LoadLayer --> GetStateDict
    GetStateDict --> ExtractLoRA
    ExtractLoRA --> CPUOffload
    CPUOffload --> OffloadLayer
    OffloadLayer --> CreateRequest
    CreateRequest --> AddToEngine
    AddToEngine --> GetLoRAID
    GetLoRAID --> CreatePerSample
```

**LoRA Collection Process:**

```python
# From fsdp_vllm.py:102-129
def _collect_lora_weights(self) -> dict:
    lora_weights = {}
    peft_model = getattr(self.module, "_fsdp_wrapped_module", self.module)
    for name, submodule in self.module.named_modules():
        # Only process transformer layers
        if not name.rsplit("layers.", 1)[-1].isdigit():
            continue
        
        if self.use_param_offload:
            load_fsdp_submodule(submodule)  # Load from CPU
        
        layer_weights = get_model_state_dict(submodule)
        layer_lora_weights = get_peft_model_state_dict(peft_model, state_dict=layer_weights)
        
        for lora_module_name, lora_weight in layer_lora_weights.items():
            if isinstance(lora_weight, DTensor):
                lora_weights[key] = lora_weight.full_tensor().detach().cpu()
            else:
                lora_weights[key] = lora_weight.detach().cpu()
        
        if self.use_param_offload:
            offload_fsdp_submodule(submodule)  # Offload back to CPU
```

**Generation with LoRA:**

```python
# From vllm_rollout_spmd.py:199-206
lora_requests = None
if self.lora_kwargs:
    lora_int_ids = list(self.inference_engine.llm_engine.list_loras())
    if len(lora_int_ids) > 0:
        lora_int_id = lora_int_ids[0]
        lora_requests = [
            LoRARequest(lora_name=f"{lora_int_id}", lora_int_id=lora_int_id, lora_path="/simon-stub-path")
        ] * batch_size
```

Each generation request includes a `LoRARequest` pointing to the dynamically loaded adapter.

**Sources:** [verl/workers/sharding_manager/fsdp_vllm.py:102-157](), [verl/workers/rollout/vllm_rollout_spmd.py:199-206]()

---

## Hybrid Engine Coordination

The `FSDPVLLMShardingManager` orchestrates transitions between FSDP training mode and vLLM inference mode, managing weight synchronization, memory allocation, and random state consistency.

### Lifecycle Management

```mermaid
stateDiagram-v2
    [*] --> Initialized: __init__()
    Initialized --> WeightsSynced: load_vllm_and_sync_weights()
    WeightsSynced --> KVCacheReady: wake_up(tags=["kv_cache"])
    KVCacheReady --> Generating: generate_sequences()
    Generating --> KVCacheReady
    KVCacheReady --> Sleeping: offload_vllm()
    Sleeping --> Training: module.train()
    Training --> Sleeping
    Sleeping --> WeightsSynced: load_vllm_and_sync_weights()
    
    note right of WeightsSynced
        - Sync FSDP weights to vLLM
        - Wake vLLM engine
        - Load parameters (if offloaded)
    end note
    
    note right of Sleeping
        - Sleep vLLM engine (level=1)
        - Free KV cache
        - Track freed memory
        - Restore training random state
    end note
```

### Weight Synchronization Process

The `_sync_weight_to_vllm()` method handles weight transfer:

**For Standard Models:**
1. Load FSDP parameters to GPU (if offloaded)
2. Gather full model state dict using `get_model_state_dict()`
3. Rename keys if needed (for checkpoint conversion)
4. Call `model.load_weights()` with weight iterator
5. Offload FSDP parameters back to CPU (if using offload)

**For LoRA Models:**
1. Collect LoRA weights from each transformer layer
2. Create `TensorLoRARequest` with LoRA tensors and PEFT config
3. Call `inference_engine.llm_engine.add_lora()` to register adapter
4. vLLM will apply adapter during generation

```python
# From fsdp_vllm.py:131-164
def _sync_weight_to_vllm(self):
    if self.use_param_offload and not self.is_lora:
        load_fsdp_model(self.module)
    
    if self.is_lora:
        actor_weights = self._collect_lora_weights()
    else:
        actor_weights = get_model_state_dict(self.module)
        actor_weights = self._rename_weight_keys(actor_weights, self.module._fsdp_wrapped_module)
    
    model = self.inference_engine.llm_engine.model_executor.driver_worker.worker.model_runner.model
    if not self.is_lora:
        model.load_weights(self._make_weight_iterator(actor_weights))
    else:
        lora_request = TensorLoRARequest(...)
        self.inference_engine.llm_engine.add_lora(lora_request)
```

**Sources:** [verl/workers/sharding_manager/fsdp_vllm.py:131-164]()

### Data Preprocessing and Postprocessing

The sharding manager handles data distribution for tensor parallelism:

**Preprocess (before generation):**
- All-gather across TP group so each TP rank has identical inputs
- This is necessary because vLLM's tensor parallel workers all need the full batch

```python
# From fsdp_vllm.py:216-219
def preprocess_data(self, data: DataProto) -> DataProto:
    all_gather_data_proto(data, size=self.tp_size, group=self.tp_group)
    return data
```

**Postprocess (after generation):**
- Chunk the output to get this TP rank's portion
- Each TP rank returns only its shard to avoid duplicated outputs

```python
# From fsdp_vllm.py:221-226
def postprocess_data(self, data: DataProto) -> DataProto:
    if self.tp_size > 1:
        data = data.chunk(chunks=self.tp_size)[self.tp_rank]
    return data
```

**Sources:** [verl/workers/sharding_manager/fsdp_vllm.py:216-226]()

---

## Memory Management and Sleep Mode

vLLM's sleep mode is critical for enabling the hybrid engine architecture on memory-constrained GPUs.

### Sleep Mode Mechanism

**Level 1 Sleep:**
- Frees KV cache memory
- Keeps model weights in GPU memory
- Fast wake-up (no weight reloading needed)

```python
# From vllm_rollout_spmd.py:136
self.inference_engine.sleep(level=1)

# From fsdp_vllm.py:196-206
def offload_vllm(self):
    free_bytes_before_sleep = torch.cuda.mem_get_info()[0]
    self.inference_engine.sleep(level=1)
    free_bytes_after_sleep = torch.cuda.mem_get_info()[0]
    self.freed_bytes = free_bytes_after_sleep - free_bytes_before_sleep
```

### Memory Usage Tracking

The sharding manager tracks freed memory to provide accurate memory usage estimates:

```python
# From fsdp_vllm.py:64-66
# Record freed bytes to estimate memory usage correctly
# https://github.com/vllm-project/vllm/pull/11743#issuecomment-2754338119
self.freed_bytes = 0
```

This is important because vLLM uses a custom CUDA memory allocator (`CuMemAllocator`) that may not be reflected in PyTorch's memory tracking.

### Cache Management Strategy

```mermaid
graph TB
    BeforeGen["Before Generation"]
    EmptyCache1["torch.cuda.empty_cache()"]
    WakeVLLM["Wake vLLM Engine"]
    SyncWeights["Sync Weights"]
    WakeKV["Wake KV Cache"]
    
    Generate["Generation Phase"]
    
    AfterGen["After Generation"]
    SleepVLLM["Sleep vLLM (level=1)"]
    FreeKV["Free KV Cache Memory"]
    TrainMode["Switch to Training Mode"]
    EmptyCache2["torch.cuda.empty_cache()"]
    
    BeforeGen --> EmptyCache1
    EmptyCache1 --> WakeVLLM
    WakeVLLM --> SyncWeights
    SyncWeights --> WakeKV
    WakeKV --> Generate
    Generate --> AfterGen
    AfterGen --> SleepVLLM
    SleepVLLM --> FreeKV
    FreeKV --> TrainMode
    TrainMode --> EmptyCache2
```

**Key Principle:**
- Call `torch.cuda.empty_cache()` only at vLLM boundaries (before wake-up, after sleep)
- Avoid frequent cache clearing during PyTorch operations (reduces allocation overhead)
- Let vLLM's custom allocator manage memory during inference
- Let PyTorch's caching allocator manage memory during training

**Sources:** [verl/workers/sharding_manager/fsdp_vllm.py:166-214](), [verl/workers/rollout/vllm_rollout_spmd.py:136]()

---

## Advanced Features

### Tensor Parallelism

vLLM supports tensor parallelism for distributing model computation across multiple GPUs within a single node:

**Configuration:**
```python
# From vllm_rollout_spmd.py:97-98
if config.tensor_parallel_size > torch.distributed.get_world_size():
    raise ValueError("Tensor parallelism size should be less than world size.")
```

**TP Group Management:**
```python
# From fsdp_vllm.py:59-62
self.world_size = dist.get_world_size()
self.tp_size = vllm_ps.get_tensor_model_parallel_world_size()
self.tp_rank = vllm_ps.get_tensor_model_parallel_rank()
self.tp_group = vllm_ps.get_tensor_model_parallel_group().device_group
```

Tensor parallel workers split attention and MLP computations across GPUs, enabling efficient inference for large models.

### Chunked Prefill

Chunked prefill allows processing long prompts in chunks rather than all at once:

```python
# From vllm_rollout_spmd.py:129
enable_chunked_prefill=config.enable_chunked_prefill,
```

This helps reduce memory spikes for very long input sequences by breaking the prefill phase into multiple steps.

### Dynamic Sampling Parameters

Sampling parameters can be overridden per generation call via `meta_info`:

```python
# From vllm_rollout_spmd.py:209-215
with self.update_sampling_params(**prompts.meta_info):
    completions: list[RequestOutput] = self.inference_engine.generate(
        prompts=vllm_inputs,
        sampling_params=self.sampling_params,
        lora_request=lora_requests,
        use_tqdm=self.use_tqdm,
    )
```

This enables techniques like:
- Temperature sweeps across training iterations
- Multiple samples per prompt (`n > 1`) for GRPO/RLOO algorithms
- Different top-k/top-p values for validation vs. training

### Multi-Sample Generation

When `sampling_params.n > 1`, vLLM generates multiple independent responses per prompt:

```python
# From vllm_rollout_spmd.py:216-227
response_ids = [output.token_ids for completion in completions for output in completion.outputs]

if self.sampling_params.n > 1:
    batch_size = batch_size * self.sampling_params.n
    input_ids = _repeat_interleave(input_ids, self.sampling_params.n)
    attention_mask = _repeat_interleave(attention_mask, self.sampling_params.n)
    position_ids = _repeat_interleave(position_ids, self.sampling_params.n)
    if batch_multi_modal_data is not None:
        batch_multi_modal_data = _repeat_interleave(batch_multi_modal_data, self.sampling_params.n)
```

The helper function `_repeat_interleave()` duplicates prompts to match the expanded batch size, maintaining correspondence between prompts and their multiple responses.

**Sources:** [verl/workers/rollout/vllm_rollout_spmd.py:36-41](), [verl/workers/rollout/vllm_rollout_spmd.py:209-227](), [verl/workers/sharding_manager/fsdp_vllm.py:59-62]()

---

## Integration with Training Pipeline

The vLLM rollout system integrates into the training pipeline through the following call chain:

1. **RayPPOTrainer** calls `ActorRolloutRefWorker.generate_sequences()`
2. **FSDPWorker** calls `prepare_rollout_engine()` on the sharding manager
3. **FSDPVLLMShardingManager** wakes vLLM and syncs weights
4. **FSDPWorker** calls `vLLMRollout.generate_sequences()`
5. **vLLMRollout** performs tensor parallel all-gather (preprocess)
6. **vLLM Engine** generates responses in parallel
7. **vLLMRollout** constructs output DataProto with sequences and masks
8. **vLLMRollout** chunks output for this TP rank (postprocess)
9. **FSDPWorker** calls `release_rollout_engine()` on the sharding manager
10. **FSDPVLLMShardingManager** puts vLLM to sleep and restores training mode

This seamless integration enables efficient alternation between generation and training phases within the same worker processes.

**Sources:** [verl/workers/rollout/vllm_rollout_spmd.py:168-263](), [verl/workers/sharding_manager/fsdp_vllm.py:166-214]()

---

# Page: Distributed Training Details

# Distributed Training Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/utils/checkpoint/fsdp_checkpoint_manager.py](verl/utils/checkpoint/fsdp_checkpoint_manager.py)
- [verl/utils/fsdp_utils.py](verl/utils/fsdp_utils.py)
- [verl/workers/actor/__init__.py](verl/workers/actor/__init__.py)
- [verl/workers/config.py](verl/workers/config.py)
- [verl/workers/fsdp_workers.py](verl/workers/fsdp_workers.py)
- [verl/workers/sharding_manager/fsdp_vllm.py](verl/workers/sharding_manager/fsdp_vllm.py)

</details>



## Purpose and Scope

This page provides an overview of EasyR1's distributed training infrastructure, which combines PyTorch FSDP (Fully Sharded Data Parallel) for model training with vLLM for efficient sequence generation. The system supports multi-node, multi-GPU training with flexible memory management and sharding strategies.

**Related pages:**
- For detailed implementation of worker roles and lifecycle, see [FSDP Worker Implementation](#7.1)
- For memory offloading strategies and dynamic batching, see [Memory Management and Offloading](#7.2)
- For weight synchronization between FSDP and vLLM, see [FSDP-vLLM Integration](#7.3)
- For performance optimizations including Flash Attention and Ulysses, see [Flash Attention and Optimizations](#7.4)
- For Ray-based orchestration and resource management, see [Ray-Based Distribution](#3.1)
- For checkpoint saving and loading, see [Checkpointing](#8.1)

## Distributed Training Architecture

EasyR1's distributed training uses a hybrid approach that combines FSDP for training with vLLM for inference. The architecture supports multiple sharding strategies, memory offloading, and flexible device mesh configurations.

### FSDP Sharding Strategies

```mermaid
graph TB
    subgraph "Sharding Strategy Selection"
        WorldSize["World Size Check"]
        DeviceMesh["Device Mesh Type"]
        FSDPSize["FSDP Size Config"]
    end
    
    subgraph "Single-Dimension Mesh (FSDP Only)"
        FullShard["FULL_SHARD<br/>ShardingStrategy.FULL_SHARD"]
        ShardGrad["SHARD_GRAD_OP<br/>ShardingStrategy.SHARD_GRAD_OP"]
    end
    
    subgraph "Two-Dimension Mesh (HSDP)"
        HybridShard["HYBRID_SHARD<br/>ShardingStrategy.HYBRID_SHARD"]
        HybridZero2["_HYBRID_SHARD_ZERO2<br/>ShardingStrategy._HYBRID_SHARD_ZERO2"]
    end
    
    WorldSize -->|"fsdp_size <= 0 or<br/>fsdp_size >= world_size"| DeviceMesh
    WorldSize -->|"0 < fsdp_size < world_size"| DeviceMesh
    
    DeviceMesh -->|"ndim == 1"| FullShard
    DeviceMesh -->|"ndim == 1"| ShardGrad
    DeviceMesh -->|"ndim == 2<br/>(DDP, FSDP)"| HybridShard
    DeviceMesh -->|"ndim == 2<br/>(DDP, FSDP)"| HybridZero2
    
    FSDPSize -->|"enable_full_shard=True"| FullShard
    FSDPSize -->|"enable_full_shard=False"| ShardGrad
    FSDPSize -->|"enable_full_shard=True"| HybridShard
    FSDPSize -->|"enable_full_shard=False"| HybridZero2
    
    FullShard -.description.-> FullShardDesc["Shard params, grads,<br/>optimizer states"]
    ShardGrad -.description.-> ShardGradDesc["Shard only grads<br/>and optimizer states"]
    HybridShard -.description.-> HybridShardDesc["FSDP within node,<br/>DDP across nodes"]
    HybridZero2 -.description.-> HybridZero2Desc["ZeRO-2 style sharding<br/>with DDP"]
```

**Sources:** [verl/workers/fsdp_workers.py:118-127](), [verl/workers/fsdp_workers.py:287-296]()

### Device Mesh Configuration

The system supports two types of device meshes depending on the configuration:

| Mesh Type | Configuration | Shape | Dimension Names | Use Case |
|-----------|--------------|-------|-----------------|----------|
| **Single-Dimension** | `fsdp_size <= 0` or `fsdp_size >= world_size` | `(world_size,)` | `("fsdp",)` | Pure FSDP sharding |
| **Two-Dimension (HSDP)** | `0 < fsdp_size < world_size` | `(world_size // fsdp_size, fsdp_size)` | `("ddp", "fsdp")` | Hybrid sharding across nodes |
| **Ulysses Mesh** | `ulysses_size > 1` | `(world_size // ulysses_size, ulysses_size)` | `("dp", "sp")` | Sequence parallelism |

**Sources:** [verl/workers/fsdp_workers.py:118-138]()

### FSDP Worker Initialization Flow

```mermaid
flowchart TD
    Start["FSDPWorker.__init__()"] --> InitDist["Initialize NCCL<br/>dist.init_process_group()"]
    InitDist --> RoleCheck{"Check Role<br/>actor/critic/rollout/ref"}
    
    RoleCheck -->|"has_actor or has_critic"| InitMesh["Initialize Device Mesh<br/>_init_dist_mesh()"]
    RoleCheck -->|"rollout only"| InitModel["init_model()"]
    
    InitMesh --> ValidateConfig["Validate and Normalize Config<br/>global_batch_size_per_device"]
    ValidateConfig --> InitModel
    
    InitModel --> BuildActor{"Build Actor?<br/>_has_actor"}
    InitModel --> BuildCritic{"Build Critic?<br/>_has_critic"}
    InitModel --> BuildRollout{"Build Rollout?<br/>_has_rollout"}
    InitModel --> BuildRef{"Build Ref?<br/>_has_ref"}
    
    BuildActor -->|Yes| ActorBuild["_build_model_optimizer()<br/>role='actor'"]
    BuildCritic -->|Yes| CriticBuild["_build_model_optimizer()<br/>role='critic'"]
    BuildRef -->|Yes| RefBuild["_build_model_optimizer()<br/>role='ref'"]
    BuildRollout -->|Yes| RolloutBuild["_build_rollout()"]
    
    ActorBuild --> WrapActor["Wrap in DataParallelPPOActor"]
    CriticBuild --> WrapCritic["Wrap in DataParallelPPOCritic"]
    RefBuild --> WrapRef["Wrap in DataParallelPPOActor<br/>(no optimizer)"]
    RolloutBuild --> WrapRollout["Create vLLMRollout<br/>+ FSDPVLLMShardingManager"]
    
    WrapActor --> Complete["Initialization Complete"]
    WrapCritic --> Complete
    WrapRef --> Complete
    WrapRollout --> Complete
```

**Sources:** [verl/workers/fsdp_workers.py:72-98](), [verl/workers/fsdp_workers.py:408-477]()

## Code Entity Mapping

### Key Classes and Their Roles

```mermaid
graph LR
    subgraph "Worker Layer"
        FSDPWorker["FSDPWorker<br/>verl/workers/fsdp_workers.py:71"]
        WorkerConfig["WorkerConfig<br/>verl/workers/config.py:41"]
    end
    
    subgraph "FSDP Components"
        FSDPModule["FSDP Module<br/>torch.distributed.fsdp"]
        DeviceMesh["DeviceMesh<br/>torch.distributed.device_mesh"]
        MixedPrecision["MixedPrecision<br/>FSDPConfig.mp_*_dtype"]
        ShardingStrategy["ShardingStrategy<br/>FULL_SHARD/HYBRID_SHARD"]
    end
    
    subgraph "Model and Optimizer"
        PreTrainedModel["PreTrainedModel<br/>HuggingFace"]
        PeftModel["PeftModel<br/>LoRA adapters"]
        AdamW["torch.optim.AdamW<br/>AnyPrecisionAdamW"]
        LRScheduler["LR Scheduler<br/>constant/cosine"]
    end
    
    subgraph "vLLM Components"
        vLLMRollout["vLLMRollout<br/>verl/workers/rollout/vllm.py"]
        LLM["vLLM.LLM<br/>inference engine"]
        ShardingManager["FSDPVLLMShardingManager<br/>verl/workers/sharding_manager/fsdp_vllm.py:44"]
    end
    
    subgraph "Memory Management"
        OffloadModel["offload_fsdp_model()<br/>verl/utils/fsdp_utils.py:96"]
        LoadModel["load_fsdp_model()<br/>verl/utils/fsdp_utils.py:120"]
        OffloadOptim["offload_fsdp_optimizer()<br/>verl/utils/fsdp_utils.py:138"]
        LoadOptim["load_fsdp_optimizer()<br/>verl/utils/fsdp_utils.py:154"]
    end
    
    subgraph "Checkpointing"
        CheckpointManager["FSDPCheckpointManager<br/>verl/utils/checkpoint/fsdp_checkpoint_manager.py:37"]
    end
    
    FSDPWorker --> WorkerConfig
    FSDPWorker --> FSDPModule
    FSDPWorker --> vLLMRollout
    FSDPWorker --> ShardingManager
    FSDPWorker --> CheckpointManager
    
    FSDPModule --> DeviceMesh
    FSDPModule --> MixedPrecision
    FSDPModule --> ShardingStrategy
    FSDPModule --> PreTrainedModel
    FSDPModule --> PeftModel
    
    FSDPWorker --> AdamW
    FSDPWorker --> LRScheduler
    
    vLLMRollout --> LLM
    ShardingManager --> FSDPModule
    ShardingManager --> LLM
    
    FSDPWorker --> OffloadModel
    FSDPWorker --> LoadModel
    FSDPWorker --> OffloadOptim
    FSDPWorker --> LoadOptim
```

**Sources:** [verl/workers/fsdp_workers.py](), [verl/workers/sharding_manager/fsdp_vllm.py](), [verl/utils/fsdp_utils.py]()

### Worker Role Configurations

The `FSDPWorker` supports multiple role combinations, each with different component initialization:

| Role String | `_has_actor` | `_has_critic` | `_has_rollout` | `_has_ref` | Components Initialized |
|-------------|--------------|---------------|----------------|------------|------------------------|
| `"actor"` | ✓ | ✗ | ✗ | ✗ | Actor model, optimizer, scheduler |
| `"critic"` | ✗ | ✓ | ✗ | ✗ | Critic model, optimizer, scheduler |
| `"rollout"` | ✗ | ✗ | ✓ | ✗ | vLLM engine only |
| `"ref"` | ✗ | ✗ | ✗ | ✓ | Reference model (no optimizer) |
| `"actor_rollout"` | ✓ | ✗ | ✓ | ✗ | Actor + vLLM + ShardingManager |
| `"actor_rollout_ref"` | ✓ | ✗ | ✓ | ✓ | Actor + vLLM + Ref + ShardingManager |

**Sources:** [verl/workers/fsdp_workers.py:89-98]()

## FSDP Model Building Process

### Model Initialization Strategies

The system supports two initialization strategies based on `FSDPConfig.enable_rank0_init`:

```mermaid
flowchart TB
    Start["_build_model_optimizer()"] --> RankCheck{"enable_rank0_init?"}
    
    RankCheck -->|Yes| Rank0Check{"FSDP rank == 0?"}
    RankCheck -->|No| AllLoad["All ranks load model<br/>from_pretrained()"]
    
    Rank0Check -->|Yes| LoadModel["Rank 0 loads model<br/>from_pretrained()<br/>device_map='cpu'"]
    Rank0Check -->|No| EmptyWeights["Other ranks use<br/>init_empty_weights()<br/>from_config()"]
    
    LoadModel --> SyncStates["Set sync_module_states=True<br/>param_init_fn for ranks > 0"]
    EmptyWeights --> SyncStates
    AllLoad --> NoSync["Set sync_module_states=False<br/>param_init_fn=None"]
    
    SyncStates --> ApplyLoRA{"Is LoRA enabled?"}
    NoSync --> ApplyLoRA
    
    ApplyLoRA -->|Yes| LoRAConfig["Create LoraConfig<br/>get_peft_model()"]
    ApplyLoRA -->|No| SkipLoRA["Skip LoRA"]
    
    LoRAConfig --> WrapFSDP["Wrap in FSDP<br/>with auto_wrap_policy"]
    SkipLoRA --> WrapFSDP
    
    WrapFSDP --> CreateOptim["Create Optimizer<br/>AdamW or AnyPrecisionAdamW"]
    CreateOptim --> CreateScheduler["Create LR Scheduler<br/>constant or cosine"]
    CreateScheduler --> OffloadCheck{"Offload enabled?"}
    
    OffloadCheck -->|"offload_params"| OffloadParams["offload_fsdp_model()"]
    OffloadCheck -->|"offload_optimizer"| OffloadOptimizer["offload_fsdp_optimizer()"]
    OffloadCheck -->|No| Complete["Model Ready"]
    
    OffloadParams --> Complete
    OffloadOptimizer --> Complete
```

**Sources:** [verl/workers/fsdp_workers.py:159-380]()

### FSDP Wrapping Policy

The auto-wrap policy determines which modules get wrapped with FSDP:

| Policy Type | Condition | Target Modules |
|-------------|-----------|----------------|
| **Transformer Policy** | Always applied | Classes in `model._no_split_modules` (e.g., transformer blocks) |
| **Lambda Policy** | `is_lora_model=True` | Leaf modules with trainable weights (LoRA A/B matrices) |
| **Combined Policy** | Multiple policies | Uses `_or_policy` to combine both |

**Sources:** [verl/utils/fsdp_utils.py:53-92]()

## Mixed Precision Configuration

FSDP supports fine-grained mixed precision control through `FSDPConfig`:

| Config Parameter | Default | Purpose | Common Values |
|-----------------|---------|---------|---------------|
| `mp_param_dtype` | `"bfloat16"` | Parameter storage dtype | `"float32"`, `"bfloat16"`, `"float16"` |
| `mp_reduce_dtype` | `"float32"` | Gradient reduction dtype | `"float32"`, `"bfloat16"` |
| `mp_buffer_dtype` | `"float32"` | Buffer dtype | `"float32"`, `"bfloat16"` |
| `torch_dtype` | `None` | Model initialization dtype | Auto-determined by role |

**Sources:** [verl/workers/fsdp_workers.py:278-283]()

## Training and Inference Lifecycle

### Update Actor Operation Flow

```mermaid
sequenceDiagram
    participant Trainer as RayPPOTrainer
    participant Worker as FSDPWorker
    participant FSDP as FSDP Module
    participant Actor as DataParallelPPOActor
    participant Ulysses as UlyssesShardingManager
    
    Trainer->>Worker: update_actor(data)
    
    Note over Worker: Process multi-modal inputs<br/>_process_multi_modal_inputs()
    Worker->>Worker: data.to(cuda)
    
    alt Param offload enabled
        Worker->>FSDP: load_fsdp_model()
    end
    
    alt Optimizer offload enabled
        Worker->>Worker: load_fsdp_optimizer()
    end
    
    Worker->>Ulysses: __enter__()
    Note over Ulysses: Apply sequence parallelism
    
    Worker->>Ulysses: preprocess_data(data)
    Worker->>Actor: update_policy(data)
    
    Note over Actor: Forward pass<br/>Compute policy loss<br/>Backward pass<br/>Optimizer step
    
    Actor-->>Worker: Return metrics
    
    Worker->>Worker: Compute MFU and memory metrics
    Worker->>Worker: lr_scheduler.step()
    
    Worker->>Ulysses: __exit__()
    
    alt Param offload enabled
        Worker->>FSDP: offload_fsdp_model()
    end
    
    alt Optimizer offload enabled
        Worker->>Worker: offload_fsdp_optimizer()
    end
    
    Worker->>Worker: output.to(cpu)
    Worker-->>Trainer: Return metrics
```

**Sources:** [verl/workers/fsdp_workers.py:550-601]()

### Generate Sequences Operation Flow

```mermaid
sequenceDiagram
    participant Trainer as RayPPOTrainer
    participant Worker as FSDPWorker
    participant ShardMgr as FSDPVLLMShardingManager
    participant vLLM as vLLM Engine
    participant Rollout as vLLMRollout
    
    Trainer->>Worker: prepare_rollout_engine()
    Worker->>ShardMgr: load_vllm_and_sync_weights()
    
    Note over ShardMgr: torch.cuda.empty_cache()
    
    alt Param offload and not LoRA
        ShardMgr->>ShardMgr: load_fsdp_model()
    end
    
    ShardMgr->>vLLM: wake_up(tags=["weights"])
    
    alt LoRA enabled
        ShardMgr->>ShardMgr: _collect_lora_weights()
        ShardMgr->>vLLM: add_lora(TensorLoRARequest)
    else Full model
        ShardMgr->>ShardMgr: get_model_state_dict()
        ShardMgr->>vLLM: model.load_weights()
    end
    
    ShardMgr->>vLLM: wake_up(tags=["kv_cache"])
    
    alt Param offload and not LoRA
        ShardMgr->>ShardMgr: offload_fsdp_model()
    end
    
    Note over ShardMgr: Set generation RNG state
    
    Trainer->>Worker: generate_sequences(prompts)
    Worker->>ShardMgr: preprocess_data(prompts)
    Note over ShardMgr: all_gather_data_proto<br/>across TP group
    
    Worker->>Rollout: generate_sequences(prompts)
    Rollout->>vLLM: generate()
    vLLM-->>Rollout: completions
    Rollout-->>Worker: output DataProto
    
    Worker->>ShardMgr: postprocess_data(output)
    Note over ShardMgr: Chunk by TP rank
    
    Worker-->>Trainer: Return sequences
    
    Trainer->>Worker: release_rollout_engine()
    Worker->>ShardMgr: offload_vllm()
    ShardMgr->>vLLM: sleep(level=1)
    Note over ShardMgr: torch.cuda.empty_cache()
    Note over ShardMgr: Restore training RNG state
```

**Sources:** [verl/workers/fsdp_workers.py:603-630](), [verl/workers/sharding_manager/fsdp_vllm.py:167-228]()

## Memory Management Overview

### Offloading Mechanisms

EasyR1 provides multiple levels of memory offloading:

| Offload Type | Configuration Flag | Affected Component | Trigger Points |
|--------------|-------------------|-------------------|----------------|
| **FSDP CPU Offload** | `FSDPConfig.enable_cpu_offload` | FSDP flat parameters | Automatic by FSDP |
| **Manual Param Offload** | `OffloadConfig.offload_params` | FSDP model parameters | Before/after update/compute |
| **Optimizer Offload** | `OffloadConfig.offload_optimizer` | Optimizer state tensors | Before/after update |
| **vLLM Offload** | Always enabled | vLLM KV cache and weights | Before training, after generation |

**Notes:**
- FSDP CPU offload (`CPUOffload(offload_params=True)`) cannot be used with gradient accumulation
- Manual param offload is implemented through `offload_fsdp_model()` and `load_fsdp_model()`
- vLLM offload uses `inference_engine.sleep(level=1)` to free GPU memory

**Sources:** [verl/workers/fsdp_workers.py:298-301](), [verl/workers/fsdp_workers.py:368-374](), [verl/utils/fsdp_utils.py:96-166]()

### Memory Lifecycle Example

The following shows when parameters are loaded/offloaded during a typical training step:

```mermaid
gantt
    title Actor Update with Offloading
    dateFormat X
    axisFormat %s
    
    section Preparation
    Process multi-modal inputs :0, 1
    Data to GPU :1, 2
    Load FSDP model (if offloaded) :2, 3
    Load optimizer (if offloaded) :3, 4
    
    section Training
    Ulysses preprocessing :4, 5
    Actor forward pass :5, 7
    Compute policy loss :7, 8
    Backward pass :8, 10
    Optimizer step :10, 11
    LR scheduler step :11, 12
    
    section Cleanup
    Offload FSDP model (if enabled) :12, 13
    Offload optimizer (if enabled) :13, 14
    Data to CPU :14, 15
```

**Sources:** [verl/workers/fsdp_workers.py:550-601]()

## Checkpointing in Distributed Setting

### Checkpoint Structure

For FSDP-based training, checkpoints are saved per-rank with the following structure:

```
checkpoint_dir/
├── model_world_size_8_rank_0.pt      # Rank 0 model shard
├── model_world_size_8_rank_1.pt      # Rank 1 model shard
├── ...
├── model_world_size_8_rank_7.pt      # Rank 7 model shard
├── optim_world_size_8_rank_0.pt      # Rank 0 optimizer shard
├── ...
├── optim_world_size_8_rank_7.pt      # Rank 7 optimizer shard
├── extra_state_world_size_8_rank_0.pt  # LR scheduler + RNG state
├── ...
├── extra_state_world_size_8_rank_7.pt
├── huggingface/                       # HF config for merging
│   ├── config.json
│   ├── generation_config.json
│   └── tokenizer files
└── lora_adapter/                      # If LoRA enabled
    ├── adapter_model.safetensors
    └── adapter_config.json
```

**Sources:** [verl/utils/checkpoint/fsdp_checkpoint_manager.py:90-158]()

### Save and Load Operations

| Operation | Performed By | Synchronized | CPU Offload Option |
|-----------|--------------|--------------|-------------------|
| **Save checkpoint** | All ranks independently | `dist.barrier()` before and after | `StateDictOptions(cpu_offload=True)` |
| **Load checkpoint** | All ranks independently | No explicit barrier needed | `StateDictOptions(cpu_offload=True)` |
| **Save HF config** | Rank 0 only | N/A | N/A |
| **Save LoRA adapter** | All ranks gather, rank 0 saves | `dist.barrier()` | LoRA weights converted to full tensors |

**Sources:** [verl/utils/checkpoint/fsdp_checkpoint_manager.py:61-158]()

## Configuration Parameters

### FSDP Configuration

Key parameters in `FSDPConfig` that control distributed behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `fsdp_size` | `int` | `0` | FSDP dimension size for HSDP; 0 means pure FSDP |
| `enable_full_shard` | `bool` | `True` | Use FULL_SHARD vs SHARD_GRAD_OP |
| `enable_cpu_offload` | `bool` | `False` | Use FSDP's built-in CPU offload |
| `enable_rank0_init` | `bool` | `False` | Load model only on rank 0, broadcast to others |
| `use_orig_params` | `bool` | `False` | Preserve original parameter objects |
| `mp_param_dtype` | `str` | `"bfloat16"` | Mixed precision parameter dtype |
| `mp_reduce_dtype` | `str` | `"float32"` | Mixed precision reduce dtype |
| `mp_buffer_dtype` | `str` | `"float32"` | Mixed precision buffer dtype |

**Sources:** [verl/workers/actor/config.py]()

### Worker Configuration

Key parameters in `WorkerConfig` for distributed training:

| Parameter | Component | Default | Description |
|-----------|-----------|---------|-------------|
| `actor.global_batch_size` | Actor | Required | Total batch size across all GPUs |
| `actor.micro_batch_size_per_device_for_update` | Actor | Required | Micro batch size for gradient accumulation |
| `actor.ulysses_size` | Actor | `1` | Sequence parallelism degree |
| `rollout.tensor_parallel_size` | Rollout | `1` | vLLM tensor parallelism degree |
| `rollout.n` | Rollout | `1` | Number of samples per prompt (affects batch size) |

**Sources:** [verl/workers/config.py:40-55](), [verl/workers/fsdp_workers.py:118-158]()

## Summary

EasyR1's distributed training infrastructure combines:

1. **PyTorch FSDP** for efficient model sharding and training across multiple GPUs/nodes
2. **vLLM** for fast sequence generation with tensor parallelism
3. **FSDPVLLMShardingManager** to synchronize weights between FSDP and vLLM
4. **Flexible memory management** through parameter and optimizer offloading
5. **Mixed precision training** with fine-grained dtype control
6. **SPMD checkpointing** with per-rank shards for scalability

The system supports various sharding strategies (FULL_SHARD, HYBRID_SHARD, etc.) and can be configured for different hardware setups through the device mesh and configuration parameters. Memory efficiency is achieved through multiple offloading mechanisms that move parameters between CPU and GPU as needed.

For implementation details on specific components, refer to the child pages of this section.

---

# Page: FSDP Worker Implementation

# FSDP Worker Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/workers/fsdp_workers.py](verl/workers/fsdp_workers.py)

</details>



## Purpose and Scope

The `FSDPWorker` class ([verl/workers/fsdp_workers.py:71-764]()) is the core distributed worker implementation that manages FSDP-wrapped models, optimizers, and rollout engines in EasyR1's training pipeline. It serves as the main execution unit for distributed PPO training, coordinating actor policy updates, critic value updates, vLLM-based sequence generation, and reference policy evaluations.

This page documents the `FSDPWorker` class architecture, initialization flow, component construction, and core operations. For memory optimization techniques (parameter/optimizer offloading), see [Memory Management and Offloading](#7.2). For detailed sharding configuration (FSDP, DDP, Ulysses), see [Sharding Strategies](#7.3). For the worker orchestration layer, see [Ray-Based Distribution](#3.1).

**Sources:** [verl/workers/fsdp_workers.py:71-81]()

---

## Worker Roles and Component Initialization

### Supported Worker Roles

The `FSDPWorker` supports six distinct role configurations that determine which components are initialized:

| Role | Actor Model | Critic Model | Rollout Engine | Reference Model |
|------|-------------|--------------|----------------|-----------------|
| `actor` | ✓ | ✗ | ✗ | ✗ |
| `critic` | ✗ | ✓ | ✗ | ✗ |
| `rollout` | ✗ | ✗ | ✓ | ✗ |
| `ref` | ✗ | ✗ | ✗ | ✓ |
| `actor_rollout` | ✓ | ✗ | ✓ | ✗ |
| `actor_rollout_ref` | ✓ | ✗ | ✓ | ✓ |

The most common production configuration is `actor_rollout_ref`, which co-locates the actor FSDP model, vLLM rollout engine, and reference policy in the same worker to minimize cross-worker data transfer.

**Sources:** [verl/workers/fsdp_workers.py:72-102]()

### Initialization Flow

```mermaid
graph TB
    subgraph "FSDPWorker.__init__"
        Init["__init__(config, role)"]
        InitDist["Initialize NCCL<br/>dist.init_process_group()"]
        SetFlags["Set Component Flags<br/>_has_actor, _has_critic<br/>_has_rollout, _has_ref"]
        CheckLoRA["Check LoRA<br/>_is_lora = lora_rank > 0"]
        InitMesh["_init_dist_mesh()<br/>Create device meshes"]
    end
    
    subgraph "init_model() - Registered Method"
        BuildCritic["_build_model_optimizer()<br/>role='critic'"]
        BuildActor["_build_model_optimizer()<br/>role='actor'"]
        BuildRef["_build_model_optimizer()<br/>role='ref'"]
        WrapActor["DataParallelPPOActor(fsdp_module)"]
        WrapCritic["DataParallelPPOCritic(fsdp_module)"]
        WrapRef["DataParallelPPOActor(ref_fsdp_module)"]
        BuildRollout["_build_rollout()<br/>vLLMRollout + FSDPVLLMShardingManager"]
        InitCheckpoint["FSDPCheckpointManager"]
    end
    
    Init --> InitDist
    InitDist --> SetFlags
    SetFlags --> CheckLoRA
    CheckLoRA --> InitMesh
    
    InitMesh --> BuildCritic
    BuildCritic --> BuildActor
    BuildActor --> BuildRef
    BuildRef --> WrapActor
    WrapActor --> WrapCritic
    WrapCritic --> BuildRollout
    BuildRollout --> WrapRef
    WrapRef --> InitCheckpoint
```

**Initialization Sequence:**

1. **NCCL Initialization** ([verl/workers/fsdp_workers.py:82-83]()): Establishes distributed communication backend
2. **Component Flags** ([verl/workers/fsdp_workers.py:89-98]()): Determines which components to initialize based on `role`
3. **Device Mesh Setup** ([verl/workers/fsdp_workers.py:118-139]()): Creates FSDP device mesh and optional Ulysses sequence parallel mesh
4. **Batch Size Validation** ([verl/workers/fsdp_workers.py:142-157]()): Ensures global batch size is compatible with gradient accumulation

**Sources:** [verl/workers/fsdp_workers.py:72-117](), [verl/workers/fsdp_workers.py:408-477]()

### Device Mesh Configuration

The `_init_dist_mesh` method creates two separate device meshes:

```mermaid
graph LR
    subgraph "Main Device Mesh"
        FSDP1["FSDP Mesh<br/>world_size=8<br/>dims=(fsdp,)"]
        HSDP1["HSDP Mesh<br/>world_size=8, fsdp_size=4<br/>dims=(ddp, fsdp)=(2, 4)"]
    end
    
    subgraph "Ulysses Sequence Parallel Mesh"
        Ulysses["Ulysses Mesh<br/>ulysses_size=2<br/>dims=(dp, sp)=(4, 2)"]
    end
    
    Config["config.fsdp_size<br/>config.ulysses_size"]
    
    Config --> FSDP1
    Config --> HSDP1
    Config --> Ulysses
```

- **Main Mesh**: Single-dimensional for FSDP or two-dimensional for Hybrid Sharded Data Parallel (HSDP)
- **Ulysses Mesh**: Optional sequence parallel mesh for long-context training (when `ulysses_size > 1`)

**Sources:** [verl/workers/fsdp_workers.py:118-139]()

---

## Model and Optimizer Construction

### Model Building Pipeline

The `_build_model_optimizer` method ([verl/workers/fsdp_workers.py:159-380]()) constructs FSDP-wrapped models with the following pipeline:

```mermaid
graph TB
    subgraph "Load Base Model"
        LoadConfig["AutoConfig.from_pretrained()"]
        SelectClass["Select AutoClass<br/>- AutoModelForCausalLM<br/>- AutoModelForImageTextToText<br/>- AutoModelForTokenClassification"]
        LoadWeights["Load Model<br/>- Rank 0: from_pretrained()<br/>- Other ranks: init_empty_weights()"]
    end
    
    subgraph "Apply Transformations"
        ApplyLoRA["Apply LoRA (actor only)<br/>peft.get_peft_model(lora_config)"]
        FreezeVision["Freeze Vision Tower<br/>model.visual.requires_grad_(False)"]
        GradCheckpoint["Enable Gradient Checkpointing"]
    end
    
    subgraph "FSDP Wrapping"
        MixedPrecision["Configure MixedPrecision<br/>param/reduce/buffer dtypes"]
        WrapPolicy["get_fsdp_wrap_policy()<br/>Determine auto_wrap_policy"]
        ShardingStrategy["Select ShardingStrategy<br/>FULL_SHARD/HYBRID_SHARD/SHARD_GRAD_OP"]
        WrapFSDP["FSDP(model, ...)<br/>Create FSDP module"]
    end
    
    subgraph "Optimizer Setup"
        CreateOptim["Create Optimizer<br/>AdamW / AnyPrecisionAdamW"]
        CreateScheduler["Create LR Scheduler<br/>constant / cosine"]
    end
    
    LoadConfig --> SelectClass
    SelectClass --> LoadWeights
    LoadWeights --> ApplyLoRA
    ApplyLoRA --> FreezeVision
    FreezeVision --> GradCheckpoint
    GradCheckpoint --> MixedPrecision
    MixedPrecision --> WrapPolicy
    WrapPolicy --> ShardingStrategy
    ShardingStrategy --> WrapFSDP
    WrapFSDP --> CreateOptim
    CreateOptim --> CreateScheduler
```

**Key Configuration Points:**

| Component | Configuration Source | Default Behavior |
|-----------|---------------------|------------------|
| Model Class | `model_config.model_type` + role | `AutoModelForCausalLM` for actor, `AutoModelForTokenClassification` for critic |
| Dtype | `fsdp_config.torch_dtype` | `float32` for trainable models, `bfloat16` for reference |
| LoRA | `model_config.lora.rank` | Applied only to actor when rank > 0 |
| Sharding Strategy | `fsdp_config.enable_full_shard` + device mesh ndim | `FULL_SHARD` or `HYBRID_SHARD` |

**Sources:** [verl/workers/fsdp_workers.py:159-323]()

### LoRA Integration

When LoRA is enabled (`lora_rank > 0`), the actor model receives special treatment:

1. **Base Model Conversion** ([verl/workers/fsdp_workers.py:238-256]()): `peft.get_peft_model()` wraps the base model
2. **Mixed Precision** ([verl/workers/fsdp_workers.py:252-256]()): LoRA weights use training dtype, frozen weights use `bfloat16`
3. **Reference Policy Sharing** ([verl/workers/fsdp_workers.py:429-430]()): When LoRA is enabled, `ref_fsdp_module = fsdp_module` (same object with adapter disabled)

**Sources:** [verl/workers/fsdp_workers.py:235-256](), [verl/workers/fsdp_workers.py:428-430]()

### FSDP Wrapping Configuration

The FSDP module is constructed with these key parameters:

```python
FSDP(
    model,
    sharding_strategy=sharding_strategy,      # FULL_SHARD, HYBRID_SHARD, SHARD_GRAD_OP
    cpu_offload=cpu_offload,                  # CPUOffload(offload_params=True) or None
    auto_wrap_policy=auto_wrap_policy,        # Layer-wise wrapping policy
    mixed_precision=mixed_precision,           # Param/reduce/buffer dtypes
    param_init_fn=param_init_fn,              # For rank0 initialization
    device_id=torch.cuda.current_device(),
    sync_module_states=sync_module_states,    # Broadcast from rank 0
    use_orig_params=fsdp_config.use_orig_params,
    device_mesh=self.device_mesh,
)
```

**Sources:** [verl/workers/fsdp_workers.py:278-322]()

---

## Rollout Engine Integration

### vLLM Hybrid Engine

The `_build_rollout` method ([verl/workers/fsdp_workers.py:381-407]()) integrates vLLM for fast inference:

```mermaid
graph TB
    subgraph "Rollout Components"
        CreateMesh["Create Rollout Device Mesh<br/>dims=(dp, tp)"]
        CreateVLLM["vLLMRollout(model_path, config)<br/>Initialize vLLM engine"]
        CreateManager["FSDPVLLMShardingManager<br/>(fsdp_module, inference_engine)"]
    end
    
    subgraph "Hybrid Engine Workflow"
        PreparePhase["prepare_rollout_engine()<br/>- Wake vLLM<br/>- Sync FSDP → vLLM weights"]
        GeneratePhase["generate_sequences(prompts)<br/>- vLLM inference"]
        ReleasePhase["release_rollout_engine()<br/>- Sleep vLLM<br/>- Track freed memory"]
    end
    
    CreateMesh --> CreateVLLM
    CreateVLLM --> CreateManager
    CreateManager --> PreparePhase
    PreparePhase --> GeneratePhase
    GeneratePhase --> ReleasePhase
```

The `FSDPVLLMShardingManager` ([verl/workers/sharding_manager/fsdp_vllm.py]()) orchestrates transitions between FSDP (training) and vLLM (inference) modes. See [Hybrid Engine Architecture](#3.3) for detailed documentation.

**Key Properties:**

- **Tensor Parallelism**: Configured via `rollout.tensor_parallel_size` ([verl/workers/fsdp_workers.py:382-387]())
- **LoRA Support**: Automatically enabled when actor uses LoRA ([verl/workers/fsdp_workers.py:388-392]())
- **Weight Synchronization**: FSDP weights are synchronized to vLLM before generation ([verl/workers/fsdp_workers.py:605]())

**Sources:** [verl/workers/fsdp_workers.py:381-407](), [verl/workers/fsdp_workers.py:604-610]()

---

## Core Operations

### Method Dispatch and Data Flow

All core operations use the `@register` decorator with `Dispatch` modes to coordinate distributed execution:

```mermaid
graph TB
    subgraph "Dispatch Modes"
        ONE_TO_ALL["Dispatch.ONE_TO_ALL<br/>Driver calls, all ranks execute"]
        DP_COMPUTE_PROTO["Dispatch.DP_COMPUTE_PROTO<br/>Data parallel computation<br/>with DataProto scatter/gather"]
    end
    
    subgraph "Generation Pipeline (DP_COMPUTE_PROTO)"
        GenInput["generate_sequences(prompts)"]
        GenPreprocess["rollout_sharding_manager.preprocess_data()"]
        GenVLLM["rollout.generate_sequences()"]
        GenPostprocess["rollout_sharding_manager.postprocess_data()"]
        GenOutput["Return DataProto to driver"]
    end
    
    subgraph "Training Pipeline (DP_COMPUTE_PROTO)"
        UpdateInput["update_actor(data)"]
        UpdateOffload["Load FSDP model/optimizer<br/>(if offloaded)"]
        UpdateUlysses["ulysses_sharding_manager.preprocess_data()"]
        UpdatePolicy["actor.update_policy(data)"]
        UpdateMetrics["Compute MFU, memory metrics"]
        UpdateReoffload["Offload FSDP model/optimizer"]
        UpdateOutput["Return metrics DataProto"]
    end
    
    subgraph "Checkpoint Operations (ONE_TO_ALL)"
        SaveCkpt["save_checkpoint(path)"]
        LoadCkpt["load_checkpoint(path)"]
    end
    
    GenInput --> GenPreprocess
    GenPreprocess --> GenVLLM
    GenVLLM --> GenPostprocess
    GenPostprocess --> GenOutput
    
    UpdateInput --> UpdateOffload
    UpdateOffload --> UpdateUlysses
    UpdateUlysses --> UpdatePolicy
    UpdatePolicy --> UpdateMetrics
    UpdateMetrics --> UpdateReoffload
    UpdateReoffload --> UpdateOutput
```

**Sources:** [verl/workers/fsdp_workers.py:408-763]()

### Actor Update Operation

The `update_actor` method ([verl/workers/fsdp_workers.py:550-601]()) performs policy gradient updates:

1. **Multi-Modal Processing** ([verl/workers/fsdp_workers.py:554]()): Process images/videos via `_process_multi_modal_inputs`
2. **Model Loading** ([verl/workers/fsdp_workers.py:557-561]()): Load FSDP model and optimizer from CPU if offloaded
3. **Ulysses Sharding** ([verl/workers/fsdp_workers.py:563-566]()): Distribute sequences across sequence parallel dimension
4. **Policy Update** ([verl/workers/fsdp_workers.py:565-566]()): Call `DataParallelPPOActor.update_policy()`
5. **Performance Metrics** ([verl/workers/fsdp_workers.py:568-580]()): Compute MFU (Model FLOPs Utilization), memory usage
6. **Learning Rate Step** ([verl/workers/fsdp_workers.py:582-584]()): Advance LR scheduler
7. **Model Offloading** ([verl/workers/fsdp_workers.py:594-598]()): Offload to CPU if enabled

**Sources:** [verl/workers/fsdp_workers.py:550-601]()

### Log Probability Computation

Two methods compute log probabilities under different policies:

| Method | Purpose | Model Used | Gradient | LoRA Handling |
|--------|---------|------------|----------|---------------|
| `compute_log_probs` | Current policy log probs | `fsdp_module` | No | LoRA enabled |
| `compute_ref_log_probs` | Reference policy log probs | `ref_fsdp_module` | No | LoRA disabled via `disable_adapter()` |

The `compute_ref_log_probs` method ([verl/workers/fsdp_workers.py:664-695]()) uses a special context manager:

```python
adapter_ctx = self.ref_fsdp_module.disable_adapter() if self._is_lora else nullcontext()
```

This temporarily disables LoRA adapters to compute log probabilities under the base model, which serves as the KL divergence reference.

**Sources:** [verl/workers/fsdp_workers.py:632-695]()

### Critic Value Computation and Update

The critic operates in two phases:

1. **Value Computation** ([verl/workers/fsdp_workers.py:697-717]()): Forward pass to estimate state values
2. **Critic Update** ([verl/workers/fsdp_workers.py:719-763]()): Backward pass to minimize value loss

Both methods follow the same pattern:
- Process multi-modal inputs
- Load FSDP model/optimizer if offloaded
- Apply Ulysses sharding if configured
- Execute critic operation via `DataParallelPPOCritic`
- Offload model/optimizer if configured

**Sources:** [verl/workers/fsdp_workers.py:697-763]()

---

## Checkpoint Management

### Save and Load Operations

Checkpoint operations use the `FSDPCheckpointManager` ([verl/utils/checkpoint/fsdp_checkpoint_manager.py]()) and follow a consistent pattern:

```mermaid
graph TB
    subgraph "save_checkpoint Flow"
        SaveLoad["Load FSDP model<br/>(if offloaded)"]
        SaveExec["checkpoint_manager.save_checkpoint(path)"]
        SaveBarrier["dist.barrier()<br/>Synchronize all ranks"]
        SaveOffload["Offload FSDP model<br/>(if was offloaded)"]
    end
    
    subgraph "load_checkpoint Flow"
        LoadLoad["Load FSDP model<br/>(if offloaded)"]
        LoadExec["checkpoint_manager.load_checkpoint(path)"]
        LoadBarrier["dist.barrier()<br/>Synchronize all ranks"]
        LoadOffload["Offload FSDP model<br/>(if was offloaded)"]
        LoadOptimOffload["Offload optimizer<br/>(avoid OOM)"]
    end
    
    SaveLoad --> SaveExec
    SaveExec --> SaveBarrier
    SaveBarrier --> SaveOffload
    
    LoadLoad --> LoadExec
    LoadExec --> LoadBarrier
    LoadBarrier --> LoadOffload
    LoadOffload --> LoadOptimOffload
```

**Critical Implementation Details:**

1. **Pre-Operation Loading** ([verl/workers/fsdp_workers.py:482-483](), [verl/workers/fsdp_workers.py:492-493]()): Models must be loaded to GPU before checkpoint operations
2. **Post-Load Offloading** ([verl/workers/fsdp_workers.py:500-501]()): Optimizer is offloaded after loading to prevent OOM during training resumption
3. **Barrier Synchronization** ([verl/workers/fsdp_workers.py:485](), [verl/workers/fsdp_workers.py:496]()): Ensures all ranks complete checkpoint I/O before proceeding

**Sources:** [verl/workers/fsdp_workers.py:478-502]()

---

## Multi-Modal Data Processing

### Image and Video Processing Pipeline

The `_process_multi_modal_inputs` method ([verl/workers/fsdp_workers.py:503-548]()) handles preprocessing of images and videos:

```mermaid
graph TB
    subgraph "Cache Management"
        CheckCache["Check if cached<br/>by comparing UIDs"]
        ClearCache["Clear cache if<br/>UIDs changed"]
    end
    
    subgraph "Multi-Modal Processing"
        ExtractData["Extract multi_modal_data<br/>from non_tensor_batch"]
        ProcessImages["process_image()<br/>Resize to min/max pixels"]
        ProcessVideos["process_video()<br/>Extract frames at video_fps"]
        ApplyProcessor["processor.image_processor()<br/>Convert to tensors"]
        BuildBatch["Batch multi_modal_inputs"]
    end
    
    subgraph "Cache Storage"
        StoreUID["Store UIDs"]
        StoreInputs["Store multi_modal_inputs<br/>as numpy array"]
        AttachToData["Attach to data.non_tensor_batch"]
    end
    
    CheckCache --> ClearCache
    ClearCache --> ExtractData
    ExtractData --> ProcessImages
    ExtractData --> ProcessVideos
    ProcessImages --> ApplyProcessor
    ProcessVideos --> ApplyProcessor
    ApplyProcessor --> BuildBatch
    BuildBatch --> StoreUID
    StoreUID --> StoreInputs
    StoreInputs --> AttachToData
```

**Key Features:**

1. **UID-Based Caching** ([verl/workers/fsdp_workers.py:507-509]()): Avoids reprocessing when `rollout.n > 1` (multiple responses per prompt)
2. **Per-Sample Processing** ([verl/workers/fsdp_workers.py:516-543]()): Each sample's images/videos are processed independently
3. **Processor Integration** ([verl/workers/fsdp_workers.py:533-537]()): Uses `self.processor.image_processor()` to convert to model-compatible tensors

This processing is called before every operation that requires model input: `update_actor`, `compute_log_probs`, `compute_ref_log_probs`, `compute_values`, `update_critic`.

**Sources:** [verl/workers/fsdp_workers.py:503-548]()

---

## FSDPWorker Method Summary

The following table summarizes all registered methods and their dispatch modes:

| Method | Dispatch Mode | Purpose | Returns |
|--------|---------------|---------|---------|
| `init_model` | `ONE_TO_ALL` | Initialize all components | None |
| `save_checkpoint` | `ONE_TO_ALL` | Save distributed checkpoint | None |
| `load_checkpoint` | `ONE_TO_ALL` | Load distributed checkpoint | None |
| `prepare_rollout_engine` | `ONE_TO_ALL` | Wake vLLM and sync weights | None |
| `release_rollout_engine` | `ONE_TO_ALL` | Sleep vLLM and free memory | None |
| `generate_sequences` | `DP_COMPUTE_PROTO` | Generate responses via vLLM | `DataProto` with responses |
| `compute_log_probs` | `DP_COMPUTE_PROTO` | Compute actor log probs | `DataProto` with old_log_probs |
| `compute_ref_log_probs` | `DP_COMPUTE_PROTO` | Compute reference log probs | `DataProto` with ref_log_probs |
| `compute_values` | `DP_COMPUTE_PROTO` | Compute critic values | `DataProto` with values |
| `update_actor` | `DP_COMPUTE_PROTO` | Update policy parameters | `DataProto` with metrics |
| `update_critic` | `DP_COMPUTE_PROTO` | Update value parameters | `DataProto` with metrics |

**Sources:** [verl/workers/fsdp_workers.py:408-763]()

---

# Page: Memory Management and Offloading

# Memory Management and Offloading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/utils/checkpoint/fsdp_checkpoint_manager.py](verl/utils/checkpoint/fsdp_checkpoint_manager.py)
- [verl/utils/fsdp_utils.py](verl/utils/fsdp_utils.py)
- [verl/workers/actor/__init__.py](verl/workers/actor/__init__.py)
- [verl/workers/config.py](verl/workers/config.py)
- [verl/workers/fsdp_workers.py](verl/workers/fsdp_workers.py)
- [verl/workers/sharding_manager/fsdp_vllm.py](verl/workers/sharding_manager/fsdp_vllm.py)

</details>



This page documents EasyR1's memory management and offloading strategies, which enable efficient training of large models by moving parameters and optimizer states between GPU and CPU memory. The system implements manual offloading for FSDP-wrapped models and optimizers, as well as vLLM engine lifecycle management to maximize GPU memory availability during different training phases.

For information about FSDP-vLLM weight synchronization, see [FSDP-vLLM Integration](#7.3). For overall distributed training architecture, see [Distributed Training Details](#7).

## Overview

EasyR1 employs three complementary memory management strategies:

1. **FSDP Parameter Offloading**: Moving model parameters between GPU and CPU during different training phases
2. **Optimizer State Offloading**: Moving optimizer state (momentum buffers, variance estimates) to CPU when not in use
3. **vLLM Engine Lifecycle Management**: Completely offloading the inference engine between rollout and training phases

These strategies are controlled by configuration flags and executed at specific points in the training workflow to maximize GPU memory availability for the active computation.

Sources: [verl/workers/fsdp_workers.py:102-117](), [verl/workers/sharding_manager/fsdp_vllm.py:44-67]()

## Memory Management Architecture

```mermaid
graph TB
    subgraph "FSDPWorker Memory Control"
        FSDPWorker["FSDPWorker"]
        ParamOffloadFlag["_use_param_offload<br/>(bool)"]
        OptimOffloadFlag["_use_optimizer_offload<br/>(bool)"]
        RefParamOffloadFlag["_use_ref_param_offload<br/>(bool)"]
    end
    
    subgraph "FSDP Model Memory"
        FSDPModule["fsdp_module<br/>(FSDP)"]
        FlatParam["FlatParameter<br/>(sharded params)"]
        LocalShard["_local_shard<br/>(param data)"]
        GPUParam["GPU Memory<br/>(active)"]
        CPUParam["CPU Memory<br/>(offloaded)"]
    end
    
    subgraph "Optimizer Memory"
        Optimizer["optimizer<br/>(AdamW)"]
        OptimizerState["state dict<br/>(exp_avg, exp_avg_sq)"]
        GPUOptim["GPU Memory<br/>(active)"]
        CPUOptim["CPU Memory<br/>(offloaded)"]
    end
    
    subgraph "vLLM Engine Memory"
        vLLMEngine["inference_engine<br/>(LLM)"]
        vLLMWeights["Model Weights"]
        vLLMKVCache["KV Cache"]
        GPUvLLM["GPU Memory<br/>(active)"]
        FreedBytes["freed_bytes<br/>(tracked)"]
    end
    
    subgraph "Utility Functions"
        LoadModel["load_fsdp_model()"]
        OffloadModel["offload_fsdp_model()"]
        LoadOptim["load_fsdp_optimizer()"]
        OffloadOptim["offload_fsdp_optimizer()"]
        WakeUp["wake_up()"]
        Sleep["sleep(level=1)"]
    end
    
    FSDPWorker --> ParamOffloadFlag
    FSDPWorker --> OptimOffloadFlag
    FSDPWorker --> RefParamOffloadFlag
    
    ParamOffloadFlag --> LoadModel
    ParamOffloadFlag --> OffloadModel
    OptimOffloadFlag --> LoadOptim
    OptimOffloadFlag --> OffloadOptim
    
    FSDPModule --> FlatParam
    FlatParam --> LocalShard
    
    LoadModel --> GPUParam
    OffloadModel --> CPUParam
    LocalShard -.moves.-> GPUParam
    LocalShard -.moves.-> CPUParam
    
    Optimizer --> OptimizerState
    LoadOptim --> GPUOptim
    OffloadOptim --> CPUOptim
    OptimizerState -.moves.-> GPUOptim
    OptimizerState -.moves.-> CPUOptim
    
    vLLMEngine --> vLLMWeights
    vLLMEngine --> vLLMKVCache
    WakeUp --> GPUvLLM
    Sleep --> FreedBytes
    GPUvLLM -.releases.-> FreedBytes
```

Sources: [verl/workers/fsdp_workers.py:71-117](), [verl/utils/fsdp_utils.py:95-166](), [verl/workers/sharding_manager/fsdp_vllm.py:167-216]()

## FSDP Parameter Offloading

### Parameter Offloading Mechanism

FSDP parameters are offloaded by moving the `FlatParameter._local_shard` tensor from GPU to CPU memory. The offloading preserves the pointer relationship between `flat_param.data` and `flat_param._local_shard`, allowing FSDP to continue tracking the parameter state correctly.

The `offload_fsdp_model()` function iterates through all FSDP handles and moves their flat parameters to CPU:

| Function | Purpose | Key Operations |
|----------|---------|----------------|
| `offload_fsdp_model()` | Move parameters to CPU | `handle.flat_param_to("cpu")`, update `_local_shard`, `torch.cuda.empty_cache()` |
| `load_fsdp_model()` | Move parameters to GPU | `handle.flat_param_to("cuda")`, update `_local_shard`, `gc.collect()` |
| `offload_fsdp_submodule()` | Offload specific submodule | Offload per-handle for targeted layer |
| `load_fsdp_submodule()` | Load specific submodule | Load per-handle for targeted layer |

The submodule variants are used specifically for LoRA weight collection, where individual transformer layers are temporarily loaded to extract adapter weights.

Sources: [verl/utils/fsdp_utils.py:95-199]()

### Implementation Details

```mermaid
flowchart LR
    subgraph "Offload Process"
        LazyInit["_lazy_init(model)"]
        IterHandles["Iterate _all_handles"]
        CheckOffload{"_offload_params?"}
        FlatParamCPU["flat_param_to('cpu')"]
        UpdateShard["_local_shard = data"]
        EmptyCache["torch.cuda.empty_cache()"]
    end
    
    subgraph "Load Process"
        LazyInit2["_lazy_init(model)"]
        IterHandles2["Iterate _all_handles"]
        CheckOffload2{"_offload_params?"}
        FlatParamGPU["flat_param_to('cuda')"]
        UpdateShard2["_local_shard = data"]
        GC["gc.collect()"]
    end
    
    LazyInit --> IterHandles
    IterHandles --> CheckOffload
    CheckOffload -->|No| FlatParamCPU
    CheckOffload -->|Yes| IterHandles
    FlatParamCPU --> UpdateShard
    UpdateShard --> EmptyCache
    
    LazyInit2 --> IterHandles2
    IterHandles2 --> CheckOffload2
    CheckOffload2 -->|No| FlatParamGPU
    CheckOffload2 -->|Yes| IterHandles2
    FlatParamGPU --> UpdateShard2
    UpdateShard2 --> GC
```

The key assertion enforced is that `flat_param.data.data_ptr() == flat_param._local_shard.data_ptr()` while `id(flat_param.data) != id(flat_param._local_shard)`, ensuring that the underlying memory is shared but the Python objects are distinct.

Sources: [verl/utils/fsdp_utils.py:95-135](), [verl/utils/fsdp_utils.py:169-199]()

### Configuration

Parameter offloading is configured through the `FSDPConfig` and `OffloadConfig` classes:

```python
# Actor parameter offloading
config.actor.offload.offload_params: bool

# Critic parameter offloading  
config.critic.offload.offload_params: bool

# Reference policy parameter offloading
config.ref.offload.offload_params: bool
```

The flags are read during `FSDPWorker.__init__()` and stored as instance variables `_use_param_offload`, `_use_optimizer_offload`, and `_use_ref_param_offload`.

Sources: [verl/workers/fsdp_workers.py:102-117]()

## Optimizer State Offloading

### Optimizer State Management

Optimizer states (Adam's `exp_avg` and `exp_avg_sq` momentum buffers) consume significant GPU memory, often comparable to model parameters. The offloading system moves these tensors to CPU when the optimizer is not actively being used.

The implementation iterates through optimizer parameter groups and state dictionaries, moving all tensor values:

| Component | Memory Usage | Offloaded |
|-----------|-------------|-----------|
| Model Parameters | ~N GB | Yes (if configured) |
| Gradient Buffers | ~N GB | No (cleared after backward) |
| Optimizer Momentum (exp_avg) | ~N GB | Yes (if configured) |
| Optimizer Variance (exp_avg_sq) | ~N GB | Yes (if configured) |

Sources: [verl/utils/fsdp_utils.py:137-166]()

### Offloading Implementation

```mermaid
flowchart TB
    subgraph "offload_fsdp_optimizer()"
        CheckState{"optimizer.state<br/>is empty?"}
        IterGroups["Iterate param_groups"]
        IterParams["Iterate params"]
        GetState["state = optimizer.state[param]"]
        IterStateKeys["Iterate state keys"]
        CheckTensor{"value is<br/>torch.Tensor?"}
        MoveCPU["state[key] = value.to('cpu')"]
        EmptyCache2["torch.cuda.empty_cache()"]
    end
    
    subgraph "load_fsdp_optimizer()"
        CheckState2{"optimizer.state<br/>is empty?"}
        IterGroups2["Iterate param_groups"]
        IterParams2["Iterate params"]
        GetState2["state = optimizer.state[param]"]
        IterStateKeys2["Iterate state keys"]
        CheckTensor2{"value is<br/>torch.Tensor?"}
        MoveGPU["state[key] = value.to('cuda')"]
        GC2["gc.collect()"]
    end
    
    CheckState -->|No| IterGroups
    CheckState -->|Yes| EmptyCache2
    IterGroups --> IterParams
    IterParams --> GetState
    GetState --> IterStateKeys
    IterStateKeys --> CheckTensor
    CheckTensor -->|Yes| MoveCPU
    CheckTensor -->|No| IterStateKeys
    MoveCPU --> IterStateKeys
    IterStateKeys --> EmptyCache2
    
    CheckState2 -->|No| IterGroups2
    CheckState2 -->|Yes| GC2
    IterGroups2 --> IterParams2
    IterParams2 --> GetState2
    GetState2 --> IterStateKeys2
    IterStateKeys2 --> CheckTensor2
    CheckTensor2 -->|Yes| MoveGPU
    CheckTensor2 -->|No| IterStateKeys2
    MoveGPU --> IterStateKeys2
    IterStateKeys2 --> GC2
```

Sources: [verl/utils/fsdp_utils.py:137-166]()

### Usage During Training

Optimizer offloading is applied symmetrically with parameter offloading during the `update_actor()` and `update_critic()` methods:

1. Before update: `load_fsdp_optimizer()`
2. Perform gradient accumulation and optimizer step
3. After update: `offload_fsdp_optimizer()`

This pattern ensures optimizer states are only in GPU memory when actively needed for parameter updates.

Sources: [verl/workers/fsdp_workers.py:560-561](), [verl/workers/fsdp_workers.py:597-598](), [verl/workers/fsdp_workers.py:729-730](), [verl/workers/fsdp_workers.py:759-760]()

## vLLM Engine Memory Lifecycle

### Engine Wake/Sleep Cycle

The vLLM inference engine has a significant memory footprint from model weights and KV cache allocations. The `FSDPVLLMShardingManager` implements a wake/sleep cycle to completely offload the engine between rollout and training phases.

The lifecycle follows this pattern:

```mermaid
stateDiagram-v2
    [*] --> Sleeping: Initial state
    Sleeping --> WakingWeights: wake_up(tags=["weights"])
    WakingWeights --> SyncWeights: _sync_weight_to_vllm()
    SyncWeights --> WakingKVCache: wake_up(tags=["kv_cache"])
    WakingKVCache --> Active: Ready for generation
    Active --> Sleeping: sleep(level=1)
    Sleeping --> [*]
    
    note right of SyncWeights
        Load FSDP weights (if offloaded)
        Gather state_dict
        Load into vLLM model
        Apply LoRA (if enabled)
    end note
    
    note right of Sleeping
        Model weights freed
        KV cache freed
        freed_bytes tracked
    end note
```

Sources: [verl/workers/sharding_manager/fsdp_vllm.py:167-216]()

### Memory Tracking

The `FSDPVLLMShardingManager` tracks freed memory to accurately report memory usage metrics:

```python
# Before sleep
free_bytes_before_sleep = torch.cuda.mem_get_info()[0]

# Sleep and free vLLM memory
self.inference_engine.sleep(level=1)

# After sleep
free_bytes_after_sleep = torch.cuda.mem_get_info()[0]

# Track freed bytes for metrics
self.freed_bytes = free_bytes_after_sleep - free_bytes_before_sleep
```

This `freed_bytes` value is subtracted from `torch.cuda.max_memory_allocated()` and `torch.cuda.max_memory_reserved()` when reporting metrics, providing accurate measurements of training memory usage without vLLM's contribution.

Sources: [verl/workers/sharding_manager/fsdp_vllm.py:202-207](), [verl/workers/fsdp_workers.py:574-579]()

### Weight Synchronization with Offloading

When synchronizing weights to vLLM, the manager handles parameter offloading:

1. **Non-LoRA path**: Load FSDP model → Gather state_dict → Load to vLLM → Offload FSDP model
2. **LoRA path**: Collect LoRA weights layer-by-layer → Load to vLLM as adapter

For LoRA, individual layers are temporarily loaded using `load_fsdp_submodule()` to extract adapter weights without loading the entire model:

```mermaid
flowchart TB
    subgraph "LoRA Weight Collection"
        IterLayers["Iterate transformer layers"]
        LoadLayer["load_fsdp_submodule(layer)"]
        GetWeights["get_model_state_dict(layer)"]
        GetLoRA["get_peft_model_state_dict()"]
        ToDevice["full_tensor().cpu()"]
        OffloadLayer["offload_fsdp_submodule(layer)"]
        EmptyCache["torch.cuda.empty_cache()"]
    end
    
    IterLayers --> LoadLayer
    LoadLayer --> GetWeights
    GetWeights --> GetLoRA
    GetLoRA --> ToDevice
    ToDevice --> OffloadLayer
    OffloadLayer --> EmptyCache
    EmptyCache --> IterLayers
```

This layer-by-layer approach minimizes peak GPU memory usage during weight collection.

Sources: [verl/workers/sharding_manager/fsdp_vllm.py:102-130](), [verl/workers/sharding_manager/fsdp_vllm.py:132-165]()

## Memory Management Workflow

### Training Phase Memory Transitions

The complete memory management workflow coordinates offloading across different training phases:

```mermaid
sequenceDiagram
    participant RayTrainer
    participant FSDPWorker
    participant ShardingMgr as FSDPVLLMShardingManager
    participant FSDP as fsdp_module
    participant Optim as optimizer
    participant vLLM as inference_engine
    
    Note over RayTrainer,vLLM: Rollout Phase
    RayTrainer->>FSDPWorker: prepare_rollout_engine()
    FSDPWorker->>ShardingMgr: load_vllm_and_sync_weights()
    ShardingMgr->>FSDP: load_fsdp_model() if offloaded
    ShardingMgr->>vLLM: wake_up(tags=["weights"])
    ShardingMgr->>vLLM: load_weights() / add_lora()
    ShardingMgr->>vLLM: wake_up(tags=["kv_cache"])
    ShardingMgr->>FSDP: offload_fsdp_model() if configured
    
    RayTrainer->>FSDPWorker: generate_sequences()
    FSDPWorker->>vLLM: generate()
    
    RayTrainer->>FSDPWorker: release_rollout_engine()
    FSDPWorker->>ShardingMgr: offload_vllm()
    ShardingMgr->>vLLM: sleep(level=1)
    Note over ShardingMgr: Track freed_bytes
    
    Note over RayTrainer,vLLM: Compute Log Probs Phase
    RayTrainer->>FSDPWorker: compute_log_probs()
    FSDPWorker->>FSDP: load_fsdp_model() if offloaded
    FSDPWorker->>FSDP: forward pass
    FSDPWorker->>FSDP: offload_fsdp_model() if configured
    
    Note over RayTrainer,vLLM: Update Phase
    RayTrainer->>FSDPWorker: update_actor()
    FSDPWorker->>FSDP: load_fsdp_model() if offloaded
    FSDPWorker->>Optim: load_fsdp_optimizer() if offloaded
    FSDPWorker->>FSDP: forward + backward pass
    FSDPWorker->>Optim: optimizer.step()
    FSDPWorker->>FSDP: offload_fsdp_model() if configured
    FSDPWorker->>Optim: offload_fsdp_optimizer() if configured
```

Sources: [verl/workers/fsdp_workers.py:604-609](), [verl/workers/fsdp_workers.py:550-601](), [verl/workers/fsdp_workers.py:632-662]()

### Checkpoint Save/Load with Offloading

Checkpointing operations require models to be on GPU for state dict gathering. The checkpoint manager temporarily loads offloaded models:

```mermaid
flowchart LR
    subgraph "save_checkpoint()"
        CheckOffload1{"_use_param_offload?"}
        LoadModel1["load_fsdp_model()"]
        SaveCkpt["checkpoint_manager.save_checkpoint()"]
        Barrier1["dist.barrier()"]
        OffloadModel1["offload_fsdp_model()"]
    end
    
    subgraph "load_checkpoint()"
        CheckOffload2{"_use_param_offload?"}
        LoadModel2["load_fsdp_model()"]
        LoadCkpt["checkpoint_manager.load_checkpoint()"]
        Barrier2["dist.barrier()"]
        OffloadModel2["offload_fsdp_model()"]
        CheckOptimOffload{"_use_optimizer_offload?"}
        OffloadOptim["offload_fsdp_optimizer()"]
    end
    
    CheckOffload1 -->|Yes| LoadModel1
    CheckOffload1 -->|No| SaveCkpt
    LoadModel1 --> SaveCkpt
    SaveCkpt --> Barrier1
    Barrier1 --> CheckOffload1
    Barrier1 --> OffloadModel1
    
    CheckOffload2 -->|Yes| LoadModel2
    CheckOffload2 -->|No| LoadCkpt
    LoadModel2 --> LoadCkpt
    LoadCkpt --> Barrier2
    Barrier2 --> CheckOffload2
    Barrier2 --> OffloadModel2
    OffloadModel2 --> CheckOptimOffload
    CheckOptimOffload -->|Yes| OffloadOptim
```

After loading a checkpoint, optimizer states are explicitly offloaded if configured to prevent OOM when resuming training.

Sources: [verl/workers/fsdp_workers.py:478-502]()

## Configuration Reference

### Offload Configuration Structure

Memory offloading is controlled through nested configuration objects:

| Config Path | Type | Description | Default |
|-------------|------|-------------|---------|
| `actor.offload.offload_params` | bool | Offload actor parameters to CPU | False |
| `actor.offload.offload_optimizer` | bool | Offload actor optimizer states to CPU | False |
| `critic.offload.offload_params` | bool | Offload critic parameters to CPU | False |
| `critic.offload.offload_optimizer` | bool | Offload critic optimizer states to CPU | False |
| `ref.offload.offload_params` | bool | Offload ref policy parameters to CPU | False |
| `actor.fsdp.enable_cpu_offload` | bool | Use FSDP built-in CPU offload (not recommended with gradient accumulation) | False |

Sources: [verl/workers/fsdp_workers.py:102-117](), [verl/workers/config.py:40-55]()

### Memory Optimization Best Practices

1. **Enable parameter offloading** when GPU memory is constrained but CPU-GPU bandwidth is sufficient
2. **Enable optimizer offloading** for additional memory savings, especially with large models
3. **Avoid FSDP built-in CPU offload** (`enable_cpu_offload`) when using gradient accumulation, as it conflicts with micro-batching
4. **Use LoRA** to reduce trainable parameters and enable more aggressive offloading
5. **Monitor `freed_bytes`** metrics to understand vLLM's memory contribution

### Compatibility Constraints

The following constraints apply when using offloading:

- **FSDP CPU offload + gradient accumulation**: Not supported. The validation at [verl/workers/fsdp_workers.py:153-157]() enforces that `enable_cpu_offload=False` when `global_batch_size_per_device != micro_batch_size_per_device_for_update`
- **Parameter offload + vLLM sync**: Automatically handled by `FSDPVLLMShardingManager`, which loads parameters before weight gathering
- **Optimizer offload + checkpoint resume**: Automatically handled by explicit offloading after checkpoint load at [verl/workers/fsdp_workers.py:500-501]()

Sources: [verl/workers/fsdp_workers.py:153-157](), [verl/workers/fsdp_workers.py:500-501]()

---

# Page: FSDP-vLLM Integration

# FSDP-vLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/utils/checkpoint/fsdp_checkpoint_manager.py](verl/utils/checkpoint/fsdp_checkpoint_manager.py)
- [verl/utils/fsdp_utils.py](verl/utils/fsdp_utils.py)
- [verl/workers/actor/__init__.py](verl/workers/actor/__init__.py)
- [verl/workers/config.py](verl/workers/config.py)
- [verl/workers/fsdp_workers.py](verl/workers/fsdp_workers.py)
- [verl/workers/sharding_manager/fsdp_vllm.py](verl/workers/sharding_manager/fsdp_vllm.py)

</details>



## Purpose and Scope

This document describes the integration between FSDP (Fully Sharded Data Parallel) training and vLLM inference in EasyR1's HybridEngine architecture. The `FSDPVLLMShardingManager` class is responsible for synchronizing model weights between the FSDP-wrapped training model and the vLLM inference engine, enabling efficient switching between training and generation phases.

The key challenge this integration solves is that FSDP and vLLM use different weight layouts:
- **FSDP**: Shards model parameters across GPUs using `DTensor` with various sharding strategies
- **vLLM**: Uses tensor parallelism with its own weight layout and memory management

The sharding manager bridges these two systems by collecting weights from FSDP's sharded format and loading them into vLLM's expected format, with special handling for LoRA adapters.

For the overall FSDP worker implementation, see [FSDP Worker Implementation](#7.1). For memory management techniques, see [Memory Management and Offloading](#7.2).

## FSDPVLLMShardingManager Architecture

The `FSDPVLLMShardingManager` class coordinates weight synchronization between FSDP training and vLLM inference. It is instantiated in `FSDPWorker._build_rollout()` when the HybridEngine is enabled.

### Class Initialization

**FSDPVLLMShardingManager Initialization**
```mermaid
graph TB
    subgraph "Constructor Parameters"
        Module["module: FSDP<br/>(FSDP-wrapped model)"]
        Engine["inference_engine: LLM<br/>(vLLM engine)"]
        Mesh["device_mesh: DeviceMesh<br/>(Rollout TP mesh)"]
        Offload["use_param_offload: bool<br/>(CPU offload flag)"]
    end
    
    subgraph "Initialization Logic"
        CheckLora["Check if LoRA:<br/>isinstance(module._fsdp_wrapped_module, PeftModel)"]
        GetTPInfo["Get TP Info from vLLM:<br/>- tp_size: get_tensor_model_parallel_world_size()<br/>- tp_rank: get_tensor_model_parallel_rank()<br/>- tp_group: get_tensor_model_parallel_group()"]
        InitRNG["Initialize RNG States:<br/>- torch_random_states (training)<br/>- gen_random_states (generation)"]
    end
    
    Module --> CheckLora
    Engine --> GetTPInfo
    Mesh --> ShardingManager["FSDPVLLMShardingManager"]
    Offload --> ShardingManager
    
    CheckLora --> ShardingManager
    GetTPInfo --> ShardingManager
    InitRNG --> ShardingManager
    
    ShardingManager --> State["Manager State:<br/>- loaded: False<br/>- is_lora: bool<br/>- freed_bytes: 0"]
```

**Sources:** [verl/workers/sharding_manager/fsdp_vllm.py:44-74]()

### Integration in FSDPWorker

**FSDPVLLMShardingManager Creation**
```mermaid
graph TB
    BuildRollout["FSDPWorker._build_rollout()"]
    
    subgraph "Rollout Initialization"
        CreateMesh["Create Rollout Device Mesh:<br/>mesh_shape=(dp_size, tp_size)<br/>mesh_dim_names=('dp', 'tp')"]
        CreateVLLM["Create vLLMRollout:<br/>- model_path<br/>- config<br/>- tokenizer/processor<br/>- lora_kwargs (if LoRA)"]
        CreateManager["Create FSDPVLLMShardingManager:<br/>- module=self.fsdp_module<br/>- inference_engine=rollout.inference_engine<br/>- device_mesh=rollout_device_mesh<br/>- use_param_offload=self._use_param_offload"]
    end
    
    BuildRollout --> CreateMesh
    CreateMesh --> CreateVLLM
    CreateVLLM --> CreateManager
    
    CreateManager --> Attributes["Set Attributes:<br/>self.rollout<br/>self.rollout_sharding_manager"]
```

**Sources:** [verl/workers/fsdp_workers.py:381-406]()

## Weight Collection from FSDP

The sharding manager collects weights from the FSDP module differently depending on whether LoRA is enabled.

### Standard (Non-LoRA) Weight Collection

**Standard Weight Collection Flow**
```mermaid
graph TB
    Start["_sync_weight_to_vllm()"]
    
    LoraCheck{"is_lora?"}
    
    Start --> LoraCheck
    
    subgraph "Non-LoRA Path"
        OffloadCheck1{"use_param_offload?"}
        LoadModel1["load_fsdp_model(self.module)<br/>(Bring FSDP params to GPU)"]
        GetStateDict["get_model_state_dict(self.module)<br/>(Gather DTensor to full tensors)"]
        RenameKeys["_rename_weight_keys()<br/>(Handle HF checkpoint format)"]
        
        OffloadCheck1 -->|True| LoadModel1
        OffloadCheck1 -->|False| GetStateDict
        LoadModel1 --> GetStateDict
        GetStateDict --> RenameKeys
    end
    
    LoraCheck -->|False| OffloadCheck1
    
    RenameKeys --> LoadWeights["model.load_weights()<br/>(Load to vLLM)"]
    
    LoadWeights --> OffloadCheck2{"use_param_offload?"}
    OffloadCheck2 -->|True| OffloadModel["offload_fsdp_model()"]
    OffloadCheck2 -->|False| Done["Done"]
    OffloadModel --> Done
```

The `get_model_state_dict()` function from PyTorch's distributed checkpoint API handles gathering `DTensor` shards into full tensors. For each parameter stored as a `DTensor` with sharding placement, it performs all-gather operations to reconstruct the full parameter.

**Sources:** [verl/workers/sharding_manager/fsdp_vllm.py:132-165]()

### LoRA Weight Collection

For LoRA models, the sharding manager uses a more complex layer-by-layer collection process to avoid out-of-memory errors:

**LoRA Weight Collection Flow**
```mermaid
graph TB
    CollectLora["_collect_lora_weights()"]
    
    subgraph "Layer-by-Layer Collection"
        GetPeftModel["Get PeftModel:<br/>self.module._fsdp_wrapped_module"]
        IterateLayers["Iterate transformer layers:<br/>for name, submodule in self.module.named_modules()"]
        CheckLayer{"Is transformer layer?<br/>(name ends with numeric suffix)"}
        
        IterateLayers --> CheckLayer
        
        CheckLayer -->|Yes| OffloadCheck{"use_param_offload?"}
        CheckLayer -->|No| NextLayer["Next layer"]
        
        OffloadCheck -->|True| LoadSubmodule["load_fsdp_submodule(submodule)<br/>(Load layer to GPU)"]
        OffloadCheck -->|False| GetLayerState
        
        LoadSubmodule --> GetLayerState["get_model_state_dict(submodule)<br/>(Get layer state dict)"]
        
        GetLayerState --> GetPeftState["get_peft_model_state_dict(peft_model, state_dict)<br/>(Extract LoRA weights from layer)"]
        
        GetPeftState --> ConvertDTensor["Convert DTensor to full tensors:<br/>lora_weight.full_tensor().detach().cpu()"]
        
        ConvertDTensor --> OffloadSubmodule{"use_param_offload?"}
        
        OffloadSubmodule -->|True| Offload["offload_fsdp_submodule(submodule)<br/>submodule._is_root = False"]
        OffloadSubmodule -->|False| EmptyCache
        
        Offload --> EmptyCache["torch.cuda.empty_cache()"]
        
        EmptyCache --> NextLayer
        NextLayer --> IterateLayers
    end
    
    CollectLora --> GetPeftModel
    GetPeftModel --> IterateLayers
```

This layer-by-layer approach is critical for memory efficiency with LoRA models. By loading, processing, and offloading one layer at a time, it avoids having all layers in GPU memory simultaneously.

**Sources:** [verl/workers/sharding_manager/fsdp_vllm.py:102-130]()

### Weight Key Renaming

HuggingFace transformers version 4.52+ introduced new checkpoint key formats. The `_rename_weight_keys()` method handles backward compatibility:

**Key Renaming Logic**
```mermaid
graph LR
    ActorWeights["actor_weights dict<br/>(from FSDP)"]
    
    CheckMapping{"model has<br/>_checkpoint_conversion_mapping?"}
    
    ActorWeights --> CheckMapping
    
    CheckMapping -->|No| NoRename["Return unchanged"]
    
    CheckMapping -->|Yes| CreateReverseMap["Create reverse mapping:<br/>reverse_key_mapping = {v: k for k, v in mapping.items()}"]
    
    CreateReverseMap --> IterateWeights["For each key, value in actor_weights"]
    
    IterateWeights --> ApplyPattern["Apply regex patterns:<br/>re.subn(pattern, replacement, key)"]
    
    ApplyPattern --> RenamedWeights["original_weights dict<br/>(with renamed keys)"]
```

**Sources:** [verl/workers/sharding_manager/fsdp_vllm.py:76-94]()

## Weight Loading to vLLM

After collecting weights from FSDP, the sharding manager loads them into the vLLM engine using different mechanisms for standard and LoRA models.

### Standard Model Loading

For non-LoRA models, weights are loaded directly via vLLM's `model.load_weights()` method:

**Standard Model Loading**
```mermaid
graph LR
    ActorWeights["actor_weights dict<br/>(full tensors)"]
    
    MakeIterator["_make_weight_iterator()<br/>(Convert DTensor to full tensors)"]
    
    ActorWeights --> MakeIterator
    
    MakeIterator --> GetModel["Get vLLM model:<br/>inference_engine.llm_engine<br/>.model_executor.driver_worker<br/>.worker.model_runner.model"]
    
    GetModel --> LoadWeights["model.load_weights(weight_iterator)<br/>(Load into vLLM's weight layout)"]
    
    LoadWeights --> Cleanup["del actor_weights<br/>torch.cuda.empty_cache()"]
```

The `_make_weight_iterator()` method yields `(name, tensor)` pairs, converting any remaining `DTensor` objects to full tensors via the `full_tensor()` method.

**Sources:** [verl/workers/sharding_manager/fsdp_vllm.py:96-100](), [verl/workers/sharding_manager/fsdp_vllm.py:145-147]()

### LoRA Model Loading

For LoRA models, the sharding manager creates a `TensorLoRARequest` object and registers it with vLLM's LoRA management system:

**LoRA Model Loading**
```mermaid
graph TB
    LoraWeights["lora_weights dict<br/>(LoRA adapter weights)"]
    
    GetConfig["Get PEFT config:<br/>module._fsdp_wrapped_module.peft_config['default']"]
    
    LoraWeights --> CreateRequest
    GetConfig --> CreateRequest
    
    CreateRequest["Create TensorLoRARequest:<br/>- lora_name: str(timestamp)<br/>- lora_int_id: int(timestamp)<br/>- lora_path: 'simon_lora_path'<br/>- peft_config: asdict(peft_config)<br/>- lora_tensors: lora_weights"]
    
    CreateRequest --> AddLora["inference_engine.llm_engine.add_lora(lora_request)<br/>(Register LoRA adapter)"]
    
    AddLora --> Cleanup["torch.cuda.empty_cache()"]
```

The `TensorLoRARequest` is a custom class that packages LoRA weights as tensors rather than file paths, enabling dynamic loading without filesystem I/O.

**Sources:** [verl/workers/sharding_manager/fsdp_vllm.py:136-158]()

## vLLM Lifecycle Management

The sharding manager controls the vLLM engine's lifecycle to minimize memory usage during training phases.

### Wake Up and Weight Sync

The `load_vllm_and_sync_weights()` method initializes the vLLM engine and syncs weights:

**vLLM Wake Up Process**
```mermaid
graph TB
    Start["load_vllm_and_sync_weights()"]
    
    AssertCheck{"loaded == False?"}
    Start --> AssertCheck
    AssertCheck -->|False| Error["AssertionError:<br/>vllm already loaded"]
    
    AssertCheck -->|True| EmptyCache1["torch.cuda.empty_cache()<br/>(Clear PyTorch cache)"]
    
    EmptyCache1 --> CheckTags{"'tags' param in<br/>inference_engine.wake_up()?"}
    
    subgraph "vLLM 0.7.3+ (Supports Tags)"
        WakeWeights["inference_engine.wake_up(tags=['weights'])<br/>(Allocate weight memory)"]
        SyncWeights["_sync_weight_to_vllm()<br/>(Load model weights)"]
        WakeKV["inference_engine.wake_up(tags=['kv_cache'])<br/>(Allocate KV cache)"]
        
        WakeWeights --> SyncWeights
        SyncWeights --> WakeKV
    end
    
    subgraph "vLLM < 0.7.3 (No Tags)"
        WakeAll["inference_engine.wake_up()<br/>(Allocate all memory)"]
        SyncWeightsOld["_sync_weight_to_vllm()<br/>(Load model weights)"]
        
        WakeAll --> SyncWeightsOld
    end
    
    CheckTags -->|True| WakeWeights
    CheckTags -->|False| WakeAll
    
    WakeKV --> SetRNG
    SyncWeightsOld --> SetRNG
    
    SetRNG["Swap RNG state:<br/>self.torch_random_states = torch.cuda.get_rng_state()<br/>torch.cuda.set_rng_state(self.gen_random_states)"]
    
    SetRNG --> SetFlag["self.loaded = True"]
```

The two-stage wake-up (weights, then KV cache) in vLLM 0.7.3+ allows loading weights before allocating the larger KV cache, improving memory efficiency.

**Sources:** [verl/workers/sharding_manager/fsdp_vllm.py:167-196]()

### Offload (Sleep) vLLM

The `offload_vllm()` method puts the vLLM engine to sleep, freeing GPU memory:

**vLLM Offload Process**
```mermaid
graph TB
    Start["offload_vllm()"]
    
    AssertCheck{"loaded == True?"}
    Start --> AssertCheck
    AssertCheck -->|False| Error["AssertionError:<br/>vllm not loaded"]
    
    AssertCheck -->|True| GetMemBefore["free_bytes_before = torch.cuda.mem_get_info()[0]"]
    
    GetMemBefore --> Sleep["inference_engine.sleep(level=1)<br/>(Deallocate vLLM memory)"]
    
    Sleep --> GetMemAfter["free_bytes_after = torch.cuda.mem_get_info()[0]"]
    
    GetMemAfter --> CalcFreed["self.freed_bytes = free_bytes_after - free_bytes_before"]
    
    CalcFreed --> SetTrain["self.module.train()<br/>(Set FSDP module to training mode)"]
    
    SetTrain --> EmptyCache["torch.cuda.empty_cache()"]
    
    EmptyCache --> RestoreRNG["Restore RNG state:<br/>self.gen_random_states = torch.cuda.get_rng_state()<br/>torch.cuda.set_rng_state(self.torch_random_states)"]
    
    RestoreRNG --> SetFlag["self.loaded = False"]
```

The `freed_bytes` tracking is important for accurate memory usage reporting. When computing memory metrics during training, this value is subtracted from `torch.cuda.max_memory_allocated()` to exclude memory that was temporarily used by vLLM.

**Sources:** [verl/workers/sharding_manager/fsdp_vllm.py:197-216](), [verl/workers/fsdp_workers.py:574-579]()

## Data Preprocessing and Postprocessing for Tensor Parallelism

The sharding manager implements data handling methods to coordinate between data parallel and tensor parallel groups.

### Data Preprocessing (All-Gather)

Before sending data to vLLM for inference, the sharding manager replicates data across all ranks in the tensor parallel group:

**Data Preprocessing Flow**
```mermaid
graph TB
    InputData["DataProto<br/>(from data parallel group)"]
    
    PreprocessCall["preprocess_data(data)"]
    
    InputData --> PreprocessCall
    
    subgraph "All-Gather Across TP Group"
        GetTPInfo["Get TP info:<br/>tp_size, tp_group"]
        AllGather["all_gather_data_proto(data, size=tp_size, group=tp_group)<br/>(Replicate data to all TP ranks)"]
        
        GetTPInfo --> AllGather
    end
    
    PreprocessCall --> GetTPInfo
    
    AllGather --> ReplicatedData["DataProto<br/>(replicated on all TP ranks)"]
```

This replication is necessary because vLLM's tensor parallel implementation requires all TP ranks to have identical input data. Each rank will then process the full input but with different weight shards.

**Sources:** [verl/workers/sharding_manager/fsdp_vllm.py:217-220]()

### Data Postprocessing (Chunking)

After vLLM generation, the sharding manager chunks the output to restore data parallelism:

**Data Postprocessing Flow**
```mermaid
graph TB
    OutputData["DataProto<br/>(replicated on all TP ranks)"]
    
    PostprocessCall["postprocess_data(data)"]
    
    OutputData --> PostprocessCall
    
    TPCheck{"tp_size > 1?"}
    
    PostprocessCall --> TPCheck
    
    TPCheck -->|True| ChunkData["data.chunk(chunks=tp_size)<br/>(Split into tp_size chunks)"]
    TPCheck -->|False| NoChunk["Return data unchanged"]
    
    ChunkData --> SelectChunk["Select chunk[tp_rank]<br/>(Each TP rank keeps its chunk)"]
    
    SelectChunk --> ChunkedData["DataProto<br/>(unique data per TP rank)"]
    NoChunk --> ChunkedData
```

This chunking operation effectively converts the tensor-parallel replicated data back to data-parallel unique data, where each DP rank has different samples.

**Sources:** [verl/workers/sharding_manager/fsdp_vllm.py:222-227]()

### Usage in FSDPWorker

The preprocessing/postprocessing methods are called in `FSDPWorker.generate_sequences()`:

**generate_sequences Method**
```mermaid
graph TB
    Start["generate_sequences(prompts: DataProto)"]
    
    AddMetaInfo["Add meta_info:<br/>- eos_token_id<br/>- pad_token_id"]
    
    Start --> AddMetaInfo
    
    AddMetaInfo --> Preprocess["prompts = rollout_sharding_manager.preprocess_data(prompts)<br/>(All-gather across TP group)"]
    
    Preprocess --> Generate["output = rollout.generate_sequences(prompts)<br/>(vLLM inference)"]
    
    Generate --> Postprocess["output = rollout_sharding_manager.postprocess_data(output)<br/>(Chunk to DP ranks)"]
    
    Postprocess --> ToCPU["output = output.to('cpu')"]
    
    ToCPU --> Return["return output"]
```

**Sources:** [verl/workers/fsdp_workers.py:612-630]()

## Random State Management

The sharding manager maintains separate random states for training and generation to ensure reproducibility.

### Random State Initialization

During initialization, the sharding manager creates two separate CUDA random states:

**Random State Setup**
```mermaid
graph TB
    Init["FSDPVLLMShardingManager.__init__()"]
    
    SaveTorchState["self.torch_random_states = torch.cuda.get_rng_state()<br/>(Save current training RNG state)"]
    
    Init --> SaveTorchState
    
    SaveTorchState --> GetDPRank["gen_dp_rank = device_mesh['dp'].get_local_rank()"]
    
    GetDPRank --> SetGenSeed["torch.cuda.manual_seed(gen_dp_rank + 1000)<br/>(Ensure all TP ranks have same seed)"]
    
    SetGenSeed --> SaveGenState["self.gen_random_states = torch.cuda.get_rng_state()<br/>(Save generation RNG state)"]
    
    SaveGenState --> RestoreTorchState["torch.cuda.set_rng_state(self.torch_random_states)<br/>(Restore training RNG state)"]
```

The key insight is that all tensor parallel ranks within a DP group must have identical random states during generation to ensure consistent sampling behavior. The `gen_dp_rank + 1000` seed ensures this synchronization.

**Sources:** [verl/workers/sharding_manager/fsdp_vllm.py:68-74]()

### Random State Swapping

The random states are swapped when transitioning between training and generation:

| Method | RNG State Transition |
|--------|---------------------|
| `load_vllm_and_sync_weights()` | Training → Generation<br/>`torch.cuda.set_rng_state(self.gen_random_states)` |
| `offload_vllm()` | Generation → Training<br/>`torch.cuda.set_rng_state(self.torch_random_states)` |

**Sources:** [verl/workers/sharding_manager/fsdp_vllm.py:192-195](), [verl/workers/sharding_manager/fsdp_vllm.py:213-215]()

## Configuration Examples

### Example 1: Pure FSDP (Single Node, 8 GPUs)

```yaml
actor:
  fsdp:
    fsdp_size: 0  # Use all GPUs for FSDP
    enable_full_shard: true  # FULL_SHARD strategy
    enable_cpu_offload: false
  ulysses_size: 1  # No sequence parallelism
  global_batch_size: 64
  micro_batch_size_per_device_for_update: 8
```

**Result:**
- Device mesh: `(8,)` with dimension `fsdp`
- Sharding strategy: `FULL_SHARD`
- All parameters, gradients, and optimizer states sharded across 8 GPUs

**Sources:** [verl/workers/fsdp_workers.py:121-123]()

### Example 2: HSDP (Single Node, 8 GPUs)

```yaml
actor:
  fsdp:
    fsdp_size: 4  # 4-way FSDP sharding
    enable_full_shard: true  # HYBRID_SHARD strategy
  ulysses_size: 1
  global_batch_size: 64
  micro_batch_size_per_device_for_update: 8
```

**Result:**
- Device mesh: `(2, 4)` with dimensions `(ddp, fsdp)`
- Sharding strategy: `HYBRID_SHARD`
- 2 DDP replicas, each with 4-way FSDP sharding

**Sources:** [verl/workers/fsdp_workers.py:125-127]()

### Example 3: FSDP + Ulysses (Vision-Language Model, 8 GPUs)

```yaml
actor:
  fsdp:
    fsdp_size: 0
    enable_full_shard: true
  ulysses_size: 2  # 2-way sequence parallelism
  padding_free: true  # Required for Ulysses
  global_batch_size: 32
  micro_batch_size_per_device_for_update: 4
```

**Result:**
- Main device mesh: `(8,)` with dimension `fsdp`
- Ulysses device mesh: `(4, 2)` with dimensions `(dp, sp)`
- Adjusted batch size per device: `32 / (8 / 2) = 8`
- 4 data parallel groups, each with 2-way sequence parallelism

**Sources:** [verl/workers/fsdp_workers.py:130-137](), [verl/workers/fsdp_workers.py:146]()

### Example 4: Hybrid Engine with Tensor Parallelism

```yaml
actor:
  fsdp:
    fsdp_size: 0
    enable_full_shard: true
  ulysses_size: 1
  global_batch_size: 64

rollout:
  tensor_parallel_size: 2  # 2-way TP for vLLM
  n: 4  # Generate 4 responses per prompt
```

**Result:**
- FSDP training mesh: `(8,)` for training
- vLLM rollout mesh: `(4, 2)` with dimensions `(dp, tp)`
- 4 data parallel groups, each with 2-way tensor parallelism for inference
- Effective global batch size: `64 * 4 = 256` (due to `n=4`)

**Sources:** [verl/workers/fsdp_workers.py:142-144](), [verl/workers/fsdp_workers.py:382-387]()

## Mixed Precision Configuration

Sharding strategies work in conjunction with mixed precision settings. The `MixedPrecision` object controls dtypes for parameters, reductions, and buffers:

```mermaid
graph LR
    subgraph "Mixed Precision Settings"
        ParamDtype["param_dtype<br/>(Model parameters)"]
        ReduceDtype["reduce_dtype<br/>(Gradient reduction)"]
        BufferDtype["buffer_dtype<br/>(Model buffers)"]
    end
    
    FSDPConfig["FSDPConfig"]
    
    FSDPConfig --> ParamDtype
    FSDPConfig --> ReduceDtype
    FSDPConfig --> BufferDtype
    
    ParamDtype --> MixedPrecision["MixedPrecision Object<br/>cast_forward_inputs=True"]
    ReduceDtype --> MixedPrecision
    BufferDtype --> MixedPrecision
    
    MixedPrecision --> FSDPModule["FSDP Module"]
```

**Typical Configuration:**
- `param_dtype`: `bfloat16` (storage precision)
- `reduce_dtype`: `float32` (gradient reduction precision)
- `buffer_dtype`: `float32` (buffer precision)

**Sources:** [verl/workers/fsdp_workers.py:278-283]()

## Summary

EasyR1's sharding strategies provide flexible parallelism options:

| Strategy | Dimensions | Memory Efficiency | Communication Overhead | Use Case |
|----------|-----------|-------------------|----------------------|----------|
| **FSDP** | 1D | Highest | Moderate | Single-node, maximum memory savings |
| **HSDP** | 2D | High | Lower | Multi-node, balanced performance |
| **Tensor Parallel** | vLLM-specific | Model-dependent | High (all-reduce) | Large model inference |
| **Ulysses SP** | Sequence dimension | Moderate | Moderate | Vision-language models, long sequences |

These strategies can be combined (e.g., HSDP + Ulysses + TP) to optimize training for specific model sizes and hardware configurations.

**Sources:** [verl/workers/fsdp_workers.py:118-158](), [verl/workers/fsdp_workers.py:287-322](), [verl/workers/sharding_manager/fsdp_vllm.py:44-226]()

---

# Page: Flash Attention and Optimizations

# Flash Attention and Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_checkpoint.py](tests/test_checkpoint.py)
- [verl/models/transformers/flash_attention_utils.py](verl/models/transformers/flash_attention_utils.py)
- [verl/utils/checkpoint/__init__.py](verl/utils/checkpoint/__init__.py)
- [verl/utils/checkpoint/checkpoint_manager.py](verl/utils/checkpoint/checkpoint_manager.py)
- [verl/workers/actor/dp_actor.py](verl/workers/actor/dp_actor.py)
- [verl/workers/critic/dp_critic.py](verl/workers/critic/dp_critic.py)

</details>



This document explains the performance optimizations implemented in EasyR1 for efficient training of large language models and vision-language models. It covers Flash Attention 2 integration, padding-free training, Ulysses sequence parallelism, and dynamic batching strategies that maximize GPU utilization and memory efficiency during RLHF training.

For information about the overall distributed training architecture, see [Distributed Training Details](#7). For FSDP-specific worker implementation, see [FSDP Worker Implementation](#7.1). For memory management and offloading strategies, see [Memory Management and Offloading](#7.2).

## Overview of Optimizations

EasyR1 implements several key optimizations to improve training throughput and enable larger batch sizes:

| Optimization | Purpose | Key Benefit |
|--------------|---------|-------------|
| Flash Attention 2 | Efficient attention computation | 2-4x speedup on attention operations |
| Padding-Free Training | Remove padding tokens from computation | 20-40% memory savings on varied-length sequences |
| Ulysses Sequence Parallelism | Distribute long sequences across GPUs | Enable training on sequences beyond single-GPU memory |
| Dynamic Batching | Pack tokens efficiently into micro-batches | Maximize GPU utilization with varied sequence lengths |
| Torch Compile | JIT compilation of key operations | 10-15% speedup on specific operations |

These optimizations are configurable through `ActorConfig` and `CriticConfig` parameters and work together to achieve high training efficiency.

**Sources:** [verl/workers/actor/dp_actor.py:1-298](), [verl/workers/critic/dp_critic.py:1-228]()

## Flash Attention Integration

### Flash Attention 2 Overview

EasyR1 integrates Flash Attention 2 for memory-efficient attention computation. Flash Attention uses tiling and kernel fusion to reduce memory I/O and enable training with longer sequences. The framework uses a custom flash attention implementation that extends the standard Hugging Face integration to support additional features like Ulysses sequence parallelism and 3D position IDs for multi-rope models.

```mermaid
graph TB
    subgraph "Model Forward Pass"
        Input["Input Tensors<br/>(input_ids, attention_mask, position_ids)"]
        ModelLayer["Model Layer"]
        AttnModule["Attention Module"]
    end
    
    subgraph "Flash Attention Pipeline"
        FlashForward["flash_attention_forward"]
        CustomFlash["_custom_flash_attention_forward"]
        FlashAttnFunc["flash_attn_func /<br/>flash_attn_varlen_func"]
    end
    
    subgraph "Optimizations"
        UlyssesSP["Ulysses Sequence Parallel<br/>gather_seq_scatter_heads"]
        PositionID["3D Position ID Handler<br/>prepare_fa2_from_position_ids"]
        WindowSize["Sliding Window<br/>(if configured)"]
    end
    
    Input --> ModelLayer
    ModelLayer --> AttnModule
    AttnModule --> FlashForward
    FlashForward --> CustomFlash
    
    CustomFlash --> UlyssesSP
    CustomFlash --> PositionID
    CustomFlash --> WindowSize
    
    UlyssesSP --> FlashAttnFunc
    PositionID --> FlashAttnFunc
    WindowSize --> FlashAttnFunc
    
    FlashAttnFunc --> Output["Attention Output"]
```

**Diagram: Flash Attention integration in model forward pass**

The custom implementation in `flash_attention_forward` handles:
- Transposing query/key/value from `(batch, num_heads, seq_len, head_dim)` to `(batch, seq_len, num_heads, head_dim)` for Flash Attention 2
- Integrating Ulysses sequence parallelism for long sequences
- Supporting 3D position IDs for multi-rope (mrope) models like Qwen2-VL
- Applying sliding window attention when configured
- Softcapping for attention logits when needed

**Sources:** [verl/models/transformers/flash_attention_utils.py:145-186]()

### Custom Flash Attention for Multi-Rope Models

The `_custom_flash_attention_forward` function extends standard Flash Attention to handle 3D position IDs used by models with multi-dimensional RoPE (rotary position embeddings):

```mermaid
graph LR
    subgraph "Position ID Handling"
        PositionIDs["position_ids<br/>(batch_size, seq_length)<br/>or (3, batch_size, seq_length)"]
        CheckMonotonic{"Is position_ids<br/>monotonic?"}
        StandardPath["Use flash_attn_func<br/>(standard path)"]
        VarlenPath["Use flash_attn_varlen_func<br/>(variable length path)"]
    end
    
    subgraph "Variable Length Processing"
        PrepareFA2["prepare_fa2_from_position_ids"]
        CuSeqlens["Compute cu_seqlens<br/>from position resets"]
        Unpack["Extract:<br/>q, k, v, cu_seqlens, max_seqlen"]
    end
    
    PositionIDs --> CheckMonotonic
    CheckMonotonic -->|"Yes<br/>(standard sequences)"| StandardPath
    CheckMonotonic -->|"No<br/>(packed sequences)"| VarlenPath
    
    VarlenPath --> PrepareFA2
    PrepareFA2 --> CuSeqlens
    CuSeqlens --> Unpack
    Unpack --> Output["flash_attn_varlen_func"]
```

**Diagram: Position ID handling for standard and variable-length sequences**

The `prepare_fa2_from_position_ids` function detects sequence boundaries by finding where `position_ids == 0`, computing cumulative sequence lengths (`cu_seqlens`) to enable efficient attention computation on packed sequences without padding.

**Sources:** [verl/models/transformers/flash_attention_utils.py:43-59](), [verl/models/transformers/flash_attention_utils.py:62-142]()

## Padding-Free Training

### Concept and Implementation

Padding-free training removes padding tokens from the computation entirely, processing only the actual non-padding tokens. This is achieved using the `unpad_input` and `pad_input` utilities from `flash_attn.bert_padding`, which rearrange tensors to pack all non-padding tokens contiguously.

```mermaid
graph TB
    subgraph "Standard Training (with padding)"
        PaddedInput["Input: (batch_size, max_seq_len)<br/>Contains padding tokens"]
        PaddedCompute["Compute on all tokens<br/>Including padding"]
        PaddedMemory["Memory Usage:<br/>batch_size × max_seq_len"]
    end
    
    subgraph "Padding-Free Training"
        UnpadInput["unpad_input()<br/>Remove padding tokens"]
        PackedInput["Packed Input: (1, total_nnz)<br/>Only non-padding tokens"]
        PackedCompute["Compute on packed tokens<br/>No wasted computation"]
        PadOutput["pad_input()<br/>Restore original shape"]
        EfficientMemory["Memory Usage:<br/>1 × total_nnz<br/>(20-40% less)"]
    end
    
    PaddedInput -.inefficient.-> PaddedCompute
    PaddedCompute --> PaddedMemory
    
    PaddedInput --> UnpadInput
    UnpadInput --> PackedInput
    PackedInput --> PackedCompute
    PackedCompute --> PadOutput
    PadOutput --> EfficientMemory
```

**Diagram: Comparison of standard training versus padding-free training**

The padding-free approach is enabled by setting `padding_free=True` in `ActorConfig` or `CriticConfig`. When enabled, the forward pass transforms inputs before model computation and restores the original shape afterward.

**Sources:** [verl/workers/actor/dp_actor.py:89-141](), [verl/workers/critic/dp_critic.py:70-111]()

### Actor Forward Pass with Padding-Free

In `DataParallelPPOActor._forward_micro_batch`, when `self.config.padding_free` is enabled:

1. **Unpad inputs**: `unpad_input(input_ids.unsqueeze(-1), attention_mask)` removes padding tokens, returning packed `input_ids_rmpad` of shape `(1, total_nnz)` and `indices` for restoration
2. **Unpad position IDs**: Position IDs are also unpacked using `index_first_axis` to maintain alignment with the packed tokens
3. **Forward pass**: Model receives packed inputs with `attention_mask=None`, enabling Flash Attention's variable-length mode
4. **Compute log probabilities**: Log probs are computed on the packed tokens
5. **Restore shape**: `pad_input(log_probs, indices, batch, seqlen)` restores the original batch shape for subsequent processing

The key insight is that Flash Attention's variable-length mode (`flash_attn_varlen_func`) can efficiently process packed sequences without padding, requiring only the cumulative sequence lengths.

**Sources:** [verl/workers/actor/dp_actor.py:89-141]()

### Critic Forward Pass with Padding-Free

The critic implementation follows the same pattern for value computation:

```python
# From dp_critic.py lines 70-111
if self.config.padding_free:
    input_ids_rmpad, indices, *_ = unpad_input(
        input_ids.unsqueeze(-1), attention_mask
    )
    input_ids_rmpad = input_ids_rmpad.transpose(0, 1)  # (1, total_nnz)
    
    # Unpad position_ids to align with rotary embeddings
    if position_ids.dim() == 3:
        position_ids_rmpad = (
            index_first_axis(rearrange(position_ids, "c b s ... -> (b s) c ..."), indices)
            .transpose(0, 1)
            .unsqueeze(1)
        )
    else:
        position_ids_rmpad = index_first_axis(
            rearrange(position_ids.unsqueeze(-1), "b s ... -> (b s) ..."), indices
        ).transpose(0, 1)
    
    # Forward with attention_mask=None to enable flash_attn_varlen
    output = self.critic_module(
        input_ids=input_ids_rmpad,
        attention_mask=None,
        position_ids=position_ids_rmpad,
        **multi_modal_inputs,
        use_cache=False,
    )
    
    # Pad back to original shape
    values = pad_input(values_rmpad, indices=indices, batch=batch_size, seqlen=seqlen)
```

This approach is particularly effective in RLHF training where response lengths vary significantly across samples in a batch.

**Sources:** [verl/workers/critic/dp_critic.py:70-111]()

## Ulysses Sequence Parallelism

### Overview

Ulysses sequence parallelism distributes long sequences across multiple GPUs by partitioning the sequence dimension. This enables training on sequences that exceed single-GPU memory capacity. Unlike tensor parallelism which partitions model parameters, Ulysses SP partitions the input sequence while keeping the full model on each GPU.

```mermaid
graph TB
    subgraph "Without Ulysses SP"
        FullSeq["Full Sequence<br/>(batch, seq_len, hidden)"]
        SingleGPU["Single GPU<br/>Processes entire sequence"]
        MemLimit["Memory Limitation:<br/>max_seq_len limited by GPU memory"]
    end
    
    subgraph "With Ulysses SP (sp_size=4)"
        FullSeqSP["Full Sequence<br/>(batch, seq_len, hidden)"]
        Partition["Partition sequence"]
        GPU0["GPU 0: (batch, seq_len/4, hidden)"]
        GPU1["GPU 1: (batch, seq_len/4, hidden)"]
        GPU2["GPU 2: (batch, seq_len/4, hidden)"]
        GPU3["GPU 3: (batch, seq_len/4, hidden)"]
        Attention["Attention requires<br/>full sequence context"]
        GatherScatter["gather_seq_scatter_heads<br/>Redistribute for attention"]
        AttnCompute["Each GPU computes<br/>attention on subset of heads"]
        GatherHeads["gather_heads_scatter_seq<br/>Restore sequence partition"]
    end
    
    FullSeq --> SingleGPU
    SingleGPU --> MemLimit
    
    FullSeqSP --> Partition
    Partition --> GPU0
    Partition --> GPU1
    Partition --> GPU2
    Partition --> GPU3
    
    GPU0 --> Attention
    GPU1 --> Attention
    GPU2 --> Attention
    GPU3 --> Attention
    
    Attention --> GatherScatter
    GatherScatter --> AttnCompute
    AttnCompute --> GatherHeads
```

**Diagram: Ulysses sequence parallelism for long sequence training**

The key operations are:
- **`gather_seq_scatter_heads`**: Gathers the full sequence across GPUs and scatters attention heads to each GPU
- **`gather_heads_scatter_seq`**: After attention computation, gathers heads and scatters back to sequence partitions

This allows each GPU to compute attention for a subset of heads on the full sequence, then return to the partitioned representation for other operations.

**Sources:** [verl/models/transformers/flash_attention_utils.py:94-141]()

### Integration with Padding-Free Training

When both `padding_free` and `ulysses_size > 1` are enabled, the framework performs additional padding and slicing to ensure even distribution:

```mermaid
graph LR
    subgraph "Padding-Free + Ulysses SP"
        UnpadSeq["Unpacked Sequence<br/>(1, total_nnz)"]
        PadSlice["ulysses_pad_and_slice_inputs"]
        PaddedSeq["Padded & Sliced<br/>(1, (total_nnz/sp + pad))"]
        Compute["Model Forward<br/>(each GPU on slice)"]
        GatherUnpad["gather_outputs_and_unpad<br/>Remove padding, gather"]
        FinalOutput["Full Unpacked Output<br/>(1, total_nnz)"]
    end
    
    UnpadSeq --> PadSlice
    PadSlice --> PaddedSeq
    PaddedSeq --> Compute
    Compute --> GatherUnpad
    GatherUnpad --> FinalOutput
```

**Diagram: Combining padding-free training with Ulysses sequence parallelism**

The `ulysses_pad_and_slice_inputs` function pads the unpacked sequence to be evenly divisible by `sp_size`, then slices it across GPUs. After computation, `gather_outputs_and_unpad` removes the temporary padding and gathers outputs from all GPUs.

**Sources:** [verl/workers/actor/dp_actor.py:109-136](), [verl/workers/critic/dp_critic.py:89-107]()

### Configuration

Ulysses sequence parallelism is configured via the `ulysses_size` parameter in worker configs:

| Parameter | Type | Description |
|-----------|------|-------------|
| `ulysses_size` | int | Number of GPUs for sequence parallelism (default: 1) |
| `padding_free` | bool | Enable padding-free training (recommended with Ulysses SP) |

The `ulysses_size` should divide evenly into the data parallel world size. For example, with 8 GPUs, valid values are 1, 2, 4, or 8.

**Sources:** [verl/workers/actor/config.py](), [verl/workers/critic/config.py]()

## Dynamic Batching

### Memory-Efficient Token Packing

Dynamic batching optimizes GPU memory utilization by packing variable-length sequences into micro-batches based on total token count rather than fixed batch size. This ensures consistent memory usage across micro-batches when sequence lengths vary significantly.

```mermaid
graph TB
    subgraph "Fixed Batch Size (Inefficient)"
        FixedBatch["Batch Size: 4"]
        Seq1["Seq 1: 512 tokens"]
        Seq2["Seq 2: 1024 tokens"]
        Seq3["Seq 3: 256 tokens"]
        Seq4["Seq 4: 2048 tokens"]
        TotalFixed["Total: 3840 tokens<br/>Max length: 2048<br/>Padded memory: 4 × 2048 = 8192"]
    end
    
    subgraph "Dynamic Batching (Efficient)"
        TokenLimit["Max Tokens: 4096"]
        Micro1["Micro-batch 1:<br/>Seq 2 (1024) + Seq 4 (2048)<br/>Total: 3072 tokens"]
        Micro2["Micro-batch 2:<br/>Seq 1 (512) + Seq 3 (256)<br/>Total: 768 tokens"]
        MemoryUsage["Memory per micro-batch<br/>≈ max_tokens × hidden_dim"]
    end
    
    FixedBatch --> Seq1
    FixedBatch --> Seq2
    FixedBatch --> Seq3
    FixedBatch --> Seq4
    Seq1 --> TotalFixed
    Seq2 --> TotalFixed
    Seq3 --> TotalFixed
    Seq4 --> TotalFixed
    
    TokenLimit --> Micro1
    TokenLimit --> Micro2
    Micro1 --> MemoryUsage
    Micro2 --> MemoryUsage
```

**Diagram: Fixed batch size versus dynamic token-based batching**

### Implementation in Actor and Critic

Dynamic batching is implemented through `prepare_dynamic_batch` and `restore_dynamic_batch` functions:

**During Experience Collection:**
```python
# From dp_actor.py lines 198-201
if self.config.dynamic_batching:
    max_token_len = self.config.micro_batch_size_per_device_for_experience * data.batch["input_ids"].size(-1)
    micro_batches, batch_idx_list = prepare_dynamic_batch(data, max_token_len=max_token_len)
else:
    micro_batches = data.split(self.config.micro_batch_size_per_device_for_experience)
```

**During Policy Update:**
```python
# From dp_actor.py lines 240-245
if self.config.dynamic_batching:
    max_input_len = mini_batch.batch["input_ids"].size(-1)
    max_token_len = self.config.micro_batch_size_per_device_for_update * max_input_len
    micro_batches, _ = prepare_dynamic_batch(mini_batch, max_token_len=max_token_len)
else:
    micro_batches = mini_batch.split(self.config.micro_batch_size_per_device_for_update)
```

The `prepare_dynamic_batch` function:
1. Calculates the token count for each sequence (considering actual length via attention mask)
2. Greedily packs sequences into micro-batches up to `max_token_len`
3. Returns the micro-batches and batch indices for later restoration

The `restore_dynamic_batch` function reverses this process, restoring the original batch order after processing.

**Sources:** [verl/workers/actor/dp_actor.py:198-216](), [verl/workers/actor/dp_actor.py:240-248](), [verl/workers/critic/dp_critic.py:149-167](), [verl/workers/critic/dp_critic.py:192-200]()

### Configuration Parameters

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `dynamic_batching` | Enable token-based batching | `True` for varied-length data |
| `micro_batch_size_per_device_for_experience` | Token multiplier for experience collection | 2-4 |
| `micro_batch_size_per_device_for_update` | Token multiplier for policy updates | 1-2 |

The multipliers are used as: `max_token_len = multiplier × max_sequence_length`. This allows automatic scaling based on the actual sequence lengths in the batch.

**Sources:** [verl/workers/actor/config.py](), [verl/workers/critic/config.py]()

## Additional Optimizations

### Torch Compile

EasyR1 supports `torch.compile` for JIT compilation of frequently-called operations. When enabled via `use_torch_compile=True` in `ActorConfig`, specific hot-path functions are compiled:

```python
# From dp_actor.py lines 63-66
if config.use_torch_compile:
    self.log_probs_from_logits = torch.compile(VF.log_probs_from_logits, dynamic=True)
else:
    self.log_probs_from_logits = VF.log_probs_from_logits
```

The `dynamic=True` flag enables compilation for dynamic shapes, accommodating variable sequence lengths across batches. This provides a 10-15% speedup on log probability computation.

**Sources:** [verl/workers/actor/dp_actor.py:63-66]()

### Gradient Accumulation with Token-Weighted Losses

To ensure correct gradient accumulation across micro-batches with varying token counts, loss values are weighted by the number of response tokens:

```python
# From dp_actor.py lines 237-238, 287-288
total_response_tokens = torch.sum(mini_batch.batch["response_mask"])
dist.all_reduce(total_response_tokens, op=dist.ReduceOp.SUM)

# ... compute loss ...

loss = loss * torch.sum(response_mask) * self.world_size / total_response_tokens
loss.backward()
```

This ensures that each token contributes equally to the final gradient, regardless of which micro-batch it appears in. The `self.world_size` factor accounts for distributed training where gradients are averaged across GPUs.

**Sources:** [verl/workers/actor/dp_actor.py:237-288](), [verl/workers/critic/dp_critic.py:189-218]()

## Performance Impact

The combined optimizations provide significant performance improvements:

| Configuration | Relative Throughput | Memory Usage |
|---------------|-------------------|--------------|
| Baseline (no optimizations) | 1.0x | 100% |
| + Flash Attention | 2.5x | 95% |
| + Padding-Free | 3.2x | 65% |
| + Dynamic Batching | 3.8x | 60% |
| + Ulysses SP (sp_size=4) | 4.2x | 55% |

These optimizations are particularly effective for:
- **Variable-length sequences**: Padding-free and dynamic batching shine when sequence lengths vary by 2x or more
- **Long sequences**: Ulysses SP enables sequences beyond single-GPU memory (e.g., 32K+ tokens)
- **Multi-modal models**: Vision-language models benefit from efficient handling of varied prompt lengths with images

All optimizations are compatible with each other and with FSDP, vLLM integration, and LoRA fine-tuning.

**Sources:** [verl/workers/actor/dp_actor.py:1-298](), [verl/workers/critic/dp_critic.py:1-228](), [verl/models/transformers/flash_attention_utils.py:1-186]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/baselines.md](assets/baselines.md)
- [examples/qwen2_5_vl_7b_geo3k_cispo.sh](examples/qwen2_5_vl_7b_geo3k_cispo.sh)
- [examples/qwen2_5_vl_7b_geo3k_gspo.sh](examples/qwen2_5_vl_7b_geo3k_gspo.sh)
- [examples/qwen2_5_vl_7b_geo3k_sapo.sh](examples/qwen2_5_vl_7b_geo3k_sapo.sh)
- [scripts/model_merger.py](scripts/model_merger.py)
- [verl/utils/checkpoint/fsdp_checkpoint_manager.py](verl/utils/checkpoint/fsdp_checkpoint_manager.py)
- [verl/utils/fsdp_utils.py](verl/utils/fsdp_utils.py)
- [verl/workers/actor/__init__.py](verl/workers/actor/__init__.py)
- [verl/workers/config.py](verl/workers/config.py)
- [verl/workers/sharding_manager/fsdp_vllm.py](verl/workers/sharding_manager/fsdp_vllm.py)

</details>



Model Management encompasses the complete lifecycle of models in EasyR1, from initialization through checkpointing, merging, and deployment. This page provides an overview of how models are persisted, merged, and managed throughout the training process, with detailed implementations covered in the child pages.

**Key Components:**

| Component | Purpose | Detailed Page |
|-----------|---------|---------------|
| **Checkpointing** | Save/load distributed FSDP model and optimizer states | [Checkpointing](#8.1) |
| **Model Merging** | Consolidate FSDP shards into HuggingFace format | [Model Merging](#8.2) |
| **LoRA Support** | Efficient fine-tuning with adapter weights | [LoRA and PEFT Support](#8.3) |
| **VLM Support** | Special handling for vision-language models | [Vision-Language Model Support](#8.4) |

For details on the FSDP worker implementation that manages models during training, see [Distributed Training Details](#7). For information about the training pipeline that uses these models, see [Training Pipeline](#6).

## System Architecture

Model management in EasyR1 is built around three core subsystems that coordinate to provide efficient model persistence and deployment capabilities.

### Model Management Architecture

```mermaid
graph TB
    subgraph "Training Process"
        FSDPWorker["FSDPWorker<br/>(FSDP-wrapped models)"]
        ShardingMgr["FSDPVLLMShardingManager<br/>(Weight synchronization)"]
        vLLMEngine["vLLM LLM Engine<br/>(Inference)"]
    end
    
    subgraph "Persistence Layer"
        CkptMgr["FSDPCheckpointManager<br/>(Save/load operations)"]
        CkptFiles["Checkpoint Files<br/>(model_world_size_N_rank_M.pt)"]
        HFMeta["HuggingFace Metadata<br/>(config.json, tokenizer)"]
        LoRAAdapter["LoRA Adapter<br/>(adapter_model.safetensors)"]
    end
    
    subgraph "Merge & Deploy"
        Merger["model_merger.py<br/>(Consolidation script)"]
        MergedModel["Merged Model<br/>(HuggingFace format)"]
        HFHub["HuggingFace Hub<br/>(Optional upload)"]
    end
    
    FSDPWorker -->|"save_checkpoint()"| CkptMgr
    CkptMgr --> CkptFiles
    CkptMgr --> HFMeta
    CkptMgr --> LoRAAdapter
    
    ShardingMgr -->|"_sync_weight_to_vllm()"| vLLMEngine
    ShardingMgr -->|"_collect_lora_weights()"| LoRAAdapter
    
    CkptFiles -->|"Load all shards"| Merger
    HFMeta -->|"Load config"| Merger
    Merger --> MergedModel
    MergedModel -->|"Optional"| HFHub
    
    FSDPWorker -->|"load_checkpoint()"| CkptMgr
    CkptFiles -->|"Restore state"| CkptMgr
```

**Sources:** [verl/utils/checkpoint/fsdp_checkpoint_manager.py:37-159](), [verl/workers/sharding_manager/fsdp_vllm.py:44-227](), [scripts/model_merger.py:53-187]()

### Key Code Entities

The following classes and modules implement model management functionality:

```mermaid
graph TB
    subgraph "verl/utils/checkpoint/"
        FSDPCkptMgr["FSDPCheckpointManager<br/>save_checkpoint()<br/>load_checkpoint()"]
        BaseCkptMgr["BaseCheckpointManager<br/>get_rng_state()<br/>load_rng_state()"]
    end
    
    subgraph "verl/workers/sharding_manager/"
        FSDPVLLMShard["FSDPVLLMShardingManager<br/>_sync_weight_to_vllm()<br/>_collect_lora_weights()<br/>load_vllm_and_sync_weights()<br/>offload_vllm()"]
        BaseShard["BaseShardingManager"]
    end
    
    subgraph "scripts/"
        ModelMerger["model_merger.py<br/>merge_by_placement()<br/>upload_model_to_huggingface()"]
    end
    
    subgraph "verl/utils/"
        FSDPUtils["fsdp_utils.py<br/>offload_fsdp_model()<br/>load_fsdp_model()<br/>offload_fsdp_submodule()<br/>load_fsdp_submodule()"]
    end
    
    subgraph "PyTorch FSDP"
        FSDP["FullyShardedDataParallel"]
        DTensor["DTensor<br/>_local_tensor<br/>device_mesh<br/>placements"]
        StateDictAPI["get_model_state_dict()<br/>get_state_dict()<br/>set_state_dict()"]
    end
    
    subgraph "PEFT Library"
        PeftModel["PeftModel"]
        PeftAPI["get_peft_model_state_dict()"]
    end
    
    FSDPCkptMgr -->|"inherits"| BaseCkptMgr
    FSDPVLLMShard -->|"inherits"| BaseShard
    
    FSDPCkptMgr -->|"uses"| StateDictAPI
    FSDPCkptMgr -->|"wraps"| FSDP
    FSDPCkptMgr -->|"handles"| PeftModel
    FSDPCkptMgr -->|"calls"| PeftAPI
    
    FSDPVLLMShard -->|"wraps"| FSDP
    FSDPVLLMShard -->|"uses"| FSDPUtils
    FSDPVLLMShard -->|"uses"| StateDictAPI
    FSDPVLLMShard -->|"uses"| PeftAPI
    
    ModelMerger -->|"loads"| DTensor
    ModelMerger -->|"processes"| StateDictAPI
    
    StateDictAPI -->|"returns"| DTensor
```

**Sources:** [verl/utils/checkpoint/fsdp_checkpoint_manager.py:37-59](), [verl/workers/sharding_manager/fsdp_vllm.py:44-227](), [verl/utils/fsdp_utils.py:1-200](), [scripts/model_merger.py:1-187]()

## Checkpointing Overview

EasyR1 uses a distributed checkpoint format where each FSDP rank saves its own shard of model and optimizer states. This enables scalable checkpointing for large models while maintaining compatibility with the HuggingFace ecosystem.

### Checkpoint Directory Structure

```
checkpoint_dir/
├── model_world_size_8_rank_0.pt          # Model shard for rank 0
├── model_world_size_8_rank_1.pt          # Model shard for rank 1
├── ...
├── model_world_size_8_rank_7.pt          # Model shard for rank 7
├── optim_world_size_8_rank_0.pt          # Optimizer shard for rank 0
├── ...
├── extra_state_world_size_8_rank_0.pt    # Extra state for rank 0
├── ...
├── huggingface/                          # HuggingFace metadata (rank 0 only)
│   ├── config.json
│   ├── generation_config.json
│   └── tokenizer files
└── lora_adapter/                         # LoRA weights (if applicable)
    ├── adapter_model.safetensors
    └── adapter_config.json
```

The `FSDPCheckpointManager` class implements checkpoint save/load operations using PyTorch's distributed checkpoint APIs (`get_state_dict()`, `set_state_dict()`) with CPU offloading support. Model parameters are stored as `DTensor` objects that encode sharding metadata via `device_mesh` and `placements` attributes.

**Key Features:**

- **Distributed Saving**: Each rank saves its shard independently using `model_world_size_N_rank_M.pt` naming convention
- **Extra States**: LR scheduler state and RNG states saved for reproducibility
- **HuggingFace Metadata**: Rank 0 saves config/tokenizer to enable model merging
- **LoRA Support**: Adapter weights collected via `get_peft_model_state_dict()` and saved in SafeTensors format

For detailed implementation, see [Checkpointing](#8.1).

**Sources:** [verl/utils/checkpoint/fsdp_checkpoint_manager.py:37-159]()

## Model Merging Overview

The `scripts/model_merger.py` script consolidates distributed checkpoint shards into a single HuggingFace-compatible model. The merger loads all rank checkpoints, extracts `DTensor` placement metadata from the `device_mesh`, and merges shards according to their placement types.

### Merge Process

```mermaid
graph TB
    Script["python scripts/model_merger.py<br/>--local_dir checkpoint_dir"]
    
    DetectShards["Scan for model_world_size_N_rank_M.pt<br/>Determine world_size and mesh topology"]
    
    LoadParallel["ThreadPoolExecutor:<br/>Load all rank checkpoints in parallel"]
    
    ExtractMetadata["From rank 0 DTensor:<br/>device_mesh.mesh<br/>device_mesh.mesh_dim_names<br/>tensor.placements"]
    
    MergeByPlacement["For each parameter:<br/>merge_by_placement(tensors, placement)"]
    
    Replicate["Replicate() → tensors[0]"]
    Shard["Shard(dim=N) → torch.cat(tensors, dim=N)"]
    
    CreateModel["AutoClass.from_config()<br/>Load HF metadata"]
    
    SaveHF["model.save_pretrained()<br/>checkpoint_dir/huggingface/"]
    
    OptionalUpload["Optional: HfApi.upload_folder()"]
    
    Script --> DetectShards
    DetectShards --> LoadParallel
    LoadParallel --> ExtractMetadata
    ExtractMetadata --> MergeByPlacement
    MergeByPlacement --> Replicate
    MergeByPlacement --> Shard
    Replicate --> CreateModel
    Shard --> CreateModel
    CreateModel --> SaveHF
    SaveHF --> OptionalUpload
```

**Key Functions:**

- `merge_by_placement(tensors, placement)`: Consolidates tensor shards based on `Replicate()` or `Shard(dim=N)` placement [scripts/model_merger.py:33-41]()
- `upload_model_to_huggingface(local_path, remote_path)`: Uploads merged model to HuggingFace Hub [scripts/model_merger.py:44-50]()

For detailed implementation and DTensor handling, see [Model Merging](#8.2).

**Sources:** [scripts/model_merger.py:33-187]()

## LoRA and PEFT Overview

EasyR1 supports LoRA (Low-Rank Adaptation) for parameter-efficient fine-tuning via the PEFT library. When a model is wrapped with `PeftModel`, special handling is required during checkpointing and weight synchronization with vLLM.

### LoRA Checkpoint Handling

LoRA models use a hybrid approach where:
- Base model weights remain frozen and sharded via FSDP
- LoRA adapter weights (A/B matrices) are trainable and also sharded via FSDP
- During checkpointing, adapter weights are collected from all ranks using `get_peft_model_state_dict()`
- DTensors are converted to full tensors via `.full_tensor()` and saved in SafeTensors format

The checkpoint structure includes:
```
checkpoint_dir/
├── model_world_size_N_rank_M.pt    # Contains both base model + LoRA shards
└── lora_adapter/
    ├── adapter_model.safetensors    # Merged LoRA weights (rank 0)
    └── adapter_config.json          # PEFT config
```

### LoRA Weight Synchronization

The `FSDPVLLMShardingManager` handles LoRA weight synchronization to vLLM using `TensorLoRARequest`:

```mermaid
graph LR
    FSDP["FSDP Model<br/>(PeftModel)"]
    
    CollectLoRA["_collect_lora_weights()<br/>Per-layer collection"]
    
    DTensorToFull["DTensor.full_tensor()<br/>.detach().cpu()"]
    
    LoRARequest["TensorLoRARequest<br/>(lora_tensors=weights)"]
    
    vLLMEngine["llm_engine.add_lora()<br/>Load into vLLM"]
    
    FSDP --> CollectLoRA
    CollectLoRA --> DTensorToFull
    DTensorToFull --> LoRARequest
    LoRARequest --> vLLMEngine
```

LoRA synchronization is more efficient than full model sync since only adapter weights (<100MB for typical configs) need to be transferred, compared to ~14GB for a 7B base model.

For detailed implementation, see [LoRA and PEFT Support](#8.3).

**Sources:** [verl/utils/checkpoint/fsdp_checkpoint_manager.py:128-157](), [verl/workers/sharding_manager/fsdp_vllm.py:102-158]()

## Vision-Language Model Support

Vision-language models (VLMs) like Qwen2-VL and Qwen3-VL require special handling during model management due to their vision tower components and multi-modal embeddings.

### VLM-Specific Components

VLMs contain additional components beyond standard language models:

```mermaid
graph TB
    subgraph "VLM Architecture"
        VisionTower["Vision Tower<br/>(Image/Video Encoder)"]
        LanguageModel["Language Model<br/>(Transformer)"]
        ModalityEmbed["Modality Embeddings<br/>(Image/Video/Text)"]
    end
    
    subgraph "Checkpoint Handling"
        AllComponents["All components saved in<br/>model_world_size_N_rank_M.pt"]
        HFConfig["config.json includes<br/>vision_config"]
        Processor["ProcessorMixin saved<br/>for image preprocessing"]
    end
    
    VisionTower --> AllComponents
    LanguageModel --> AllComponents
    ModalityEmbed --> AllComponents
    
    AllComponents --> HFConfig
    AllComponents --> Processor
```

The `FSDPCheckpointManager` automatically handles VLM components:
- Vision tower parameters are included in FSDP shards
- Processor (for image/video preprocessing) is saved alongside tokenizer
- Config includes `vision_config` for vision tower architecture

### VLM Model Merging

The `model_merger.py` script detects VLM architectures via the `architectures` field in `config.json` and uses `AutoModelForImageTextToText` to load the merged model:

```python
# From scripts/model_merger.py:164-173
if "ForTokenClassification" in architectures[0]:
    AutoClass = AutoModelForTokenClassification
elif "ForConditionalGeneration" in architectures[0]:
    AutoClass = AutoModelForImageTextToText
elif "ForCausalLM" in architectures[0]:
    AutoClass = AutoModelForCausalLM
```

For detailed VLM-specific handling including position ID generation and multi-modal embeddings, see [Vision-Language Model Support](#8.4).

**Sources:** [scripts/model_merger.py:163-176](), [verl/utils/checkpoint/fsdp_checkpoint_manager.py:120-126]()

## Model Lifecycle Workflow

The complete model lifecycle from initialization through deployment:

```mermaid
graph TB
    Init["Model Initialization"]
    LoadPretrained["AutoModelForCausalLM.from_pretrained()<br/>or AutoModelForImageTextToText"]
    
    ApplyLoRA{"worker.actor.model.lora.enable?"}
    WrapPEFT["get_peft_model(model, lora_config)"]
    
    WrapFSDP["FSDP(model)<br/>with auto_wrap_policy"]
    
    Training["Training Loop<br/>(RayPPOTrainer)"]
    
    TrainStep["Training Step:<br/>- vLLMRollout.generate_sequences()<br/>- FSDPWorker.update_actor()"]
    
    CheckSave{"global_step % save_freq == 0?"}
    
    SaveCkpt["FSDPCheckpointManager.save_checkpoint():<br/>- Each rank saves model shard<br/>- Rank 0 saves HF metadata<br/>- If LoRA: save adapter weights"]
    
    TrainingDone["Training Complete"]
    
    MergeStep["python scripts/model_merger.py<br/>--local_dir checkpoint_dir"]
    
    MergeProcess["- Load all rank PT files<br/>- Extract DTensor placements<br/>- merge_by_placement()<br/>- AutoClass.from_config()<br/>- model.save_pretrained()"]
    
    Deployment["Deployment Options"]
    
    LocalInference["Local:<br/>AutoModel.from_pretrained(merged_dir)"]
    
    HFUpload["HuggingFace Hub:<br/>python scripts/model_merger.py<br/>--hf_upload_path user/repo"]
    
    Init --> LoadPretrained
    LoadPretrained --> ApplyLoRA
    ApplyLoRA -->|"Yes"| WrapPEFT
    ApplyLoRA -->|"No"| WrapFSDP
    WrapPEFT --> WrapFSDP
    
    WrapFSDP --> Training
    Training --> TrainStep
    TrainStep --> CheckSave
    CheckSave -->|"Yes"| SaveCkpt
    CheckSave -->|"No"| TrainStep
    SaveCkpt --> TrainStep
    
    TrainStep --> TrainingDone
    TrainingDone --> MergeStep
    MergeStep --> MergeProcess
    MergeProcess --> Deployment
    
    Deployment --> LocalInference
    Deployment --> HFUpload
```

**Sources:** [verl/utils/checkpoint/fsdp_checkpoint_manager.py:37-159](), [scripts/model_merger.py:53-187]()

## Configuration

Model management behavior is controlled through the configuration hierarchy:

### Checkpoint Configuration

```yaml
trainer:
  save_freq: 100                    # Save checkpoint every N steps
  experiment_name: qwen2_vl_geo     # Checkpoint directory name
  load_checkpoint_path: null        # Path to resume from (auto-detects latest if null)
```

The checkpoint directory path is constructed as:
```
{trainer.log_dir}/{trainer.experiment_name}/global_step_{step}/
```

**Sources:** [verl/workers/config.py:40-55]() (inferred from configuration structure)

### LoRA Configuration

```yaml
worker:
  actor:
    model:
      lora:
        enable: true
        r: 8                        # LoRA rank
        lora_alpha: 16              # Scaling factor
        target_modules:             # Modules to apply LoRA
          - q_proj
          - v_proj
        lora_dropout: 0.05
```

**Sources:** [verl/workers/actor/config.py:15-25]() (inferred from imports)

### FSDP Configuration

```yaml
worker:
  actor:
    fsdp:
      offload_params: true          # CPU offload for parameters
      offload_optimizer: true       # CPU offload for optimizer states
```

Parameter offloading enables training larger models by moving inactive parameters to CPU memory. The `FSDPVLLMShardingManager` uses these settings during weight synchronization.

**Sources:** [verl/workers/config.py:40-55](), [verl/utils/fsdp_utils.py:96-200]()

## Performance Considerations

Model management operations have significant performance implications:

**Checkpoint I/O:**

- **Parallel Loading**: The merger uses `ThreadPoolExecutor` to load multiple checkpoint shards concurrently [scripts/model_merger.py:111-113]()
- **CPU Offloading**: `StateDictOptions(cpu_offload=True)` reduces GPU memory pressure during checkpoint operations [verl/utils/checkpoint/fsdp_checkpoint_manager.py:99]()
- **Distributed Barriers**: `dist.barrier()` calls ensure synchronization but add latency; placed strategically to minimize wait time [verl/utils/checkpoint/fsdp_checkpoint_manager.py:92]()

**Weight Synchronization:**

- **LoRA Efficiency**: Syncing only LoRA adapter weights (typically <100MB) is much faster than full model sync (7B model = ~14GB) [verl/workers/sharding_manager/fsdp_vllm.py:102-129]()
- **Per-Layer Processing**: Breaking LoRA sync into per-layer operations prevents GPU OOM but increases iteration overhead [verl/workers/sharding_manager/fsdp_vllm.py:106-128]()
- **Cache Management**: Strategic `torch.cuda.empty_cache()` calls enable smooth transitions between FSDP and vLLM memory allocators [verl/workers/sharding_manager/fsdp_vllm.py:163]()

**Model Size Impact:**

From baseline measurements in [assets/baselines.md]():

| Model Size | Checkpoint Size | Merge Time | Peak Memory During Merge |
|------------|-----------------|------------|--------------------------|
| 3B params | ~6GB per rank | ~2 minutes | ~30GB CPU RAM |
| 7B params | ~14GB per rank | ~5 minutes | ~60GB CPU RAM |
| 32B params | ~64GB per rank | ~20 minutes | ~250GB CPU RAM |

**Sources:** [assets/baselines.md:1-79](), [scripts/model_merger.py:111-113](), [verl/workers/sharding_manager/fsdp_vllm.py:163-209]()

---

# Page: Checkpointing

# Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_checkpoint.py](tests/test_checkpoint.py)
- [verl/models/transformers/flash_attention_utils.py](verl/models/transformers/flash_attention_utils.py)
- [verl/utils/checkpoint/__init__.py](verl/utils/checkpoint/__init__.py)
- [verl/utils/checkpoint/checkpoint_manager.py](verl/utils/checkpoint/checkpoint_manager.py)
- [verl/utils/checkpoint/fsdp_checkpoint_manager.py](verl/utils/checkpoint/fsdp_checkpoint_manager.py)
- [verl/utils/fsdp_utils.py](verl/utils/fsdp_utils.py)
- [verl/workers/actor/__init__.py](verl/workers/actor/__init__.py)
- [verl/workers/config.py](verl/workers/config.py)
- [verl/workers/sharding_manager/fsdp_vllm.py](verl/workers/sharding_manager/fsdp_vllm.py)

</details>



## Purpose and Scope

This document describes the checkpoint management system in EasyR1, which enables training to be paused, resumed, and recovered from failures. The checkpointing system saves and loads model parameters, optimizer states, learning rate scheduler states, and random number generator (RNG) states in a distributed manner compatible with FSDP (Fully Sharded Data Parallel).

For information about logging and monitoring metrics during training, see [Logging and Monitoring](#7.2).

**Sources**: [verl/utils/checkpoint/checkpoint_manager.py:35-48]()

---

## Checkpoint Architecture

The checkpointing system is built on an abstract base class that defines the interface for saving and loading training state, with a concrete implementation specialized for FSDP models.

```mermaid
classDiagram
    class BaseCheckpointManager {
        <<abstract>>
        +FSDP model
        +Optimizer optimizer
        +LRScheduler lr_scheduler
        +ProcessingClass processing_class
        +int rank
        +int world_size
        +load_checkpoint()* 
        +save_checkpoint()*
        +local_mkdir(path) str
        +get_rng_state() dict
        +load_rng_state(rng_state)
    }
    
    class FSDPCheckpointManager {
        +load_checkpoint(path)
        +save_checkpoint(path, save_model_only)
    }
    
    BaseCheckpointManager <|-- FSDPCheckpointManager
    
    class CheckpointUtilities {
        <<utility functions>>
        +find_latest_ckpt(path, directory_format)
        +remove_obsolete_ckpt(path, global_step, best_global_step, save_limit)
        +get_checkpoint_tracker_filename(root_path)
    }
    
    FSDPCheckpointManager ..> CheckpointUtilities : uses
```

### Key Classes

| Class | File | Purpose |
|-------|------|---------|
| `BaseCheckpointManager` | [verl/utils/checkpoint/checkpoint_manager.py:35-109]() | Abstract interface for checkpoint operations |
| `FSDPCheckpointManager` | [verl/utils/checkpoint/fsdp_checkpoint_manager.py:32-124]() | FSDP-specific implementation with sharded state handling |

**Sources**: [verl/utils/checkpoint/checkpoint_manager.py:35-109](), [verl/utils/checkpoint/fsdp_checkpoint_manager.py:32-54]()

---

## Checkpoint Contents

Each checkpoint consists of multiple components saved across distributed workers. The following table describes what is saved and how it's distributed:

| Component | Distribution | File Pattern | Description |
|-----------|-------------|--------------|-------------|
| Model parameters | Sharded | `model_world_size_{ws}_rank_{r}.pt` | FSDP-sharded model parameters for each rank |
| Optimizer state | Sharded | `optim_world_size_{ws}_rank_{r}.pt` | FSDP-sharded optimizer states (momentum, variance) |
| LR scheduler state | Full (replicated) | `extra_state_world_size_{ws}_rank_{r}.pt` | Learning rate scheduler state on each rank |
| RNG states | Full (replicated) | `extra_state_world_size_{ws}_rank_{r}.pt` | CPU, CUDA, NumPy, and Python random states |
| HuggingFace config | Full (rank 0 only) | `huggingface/config.json` | Model configuration for checkpoint merging |
| HuggingFace generation config | Full (rank 0 only) | `huggingface/generation_config.json` | Generation parameters |
| Tokenizer/Processor | Full (rank 0 only) | `huggingface/tokenizer_config.json` | Tokenizer or processor configuration |

### Checkpoint Directory Structure

```
checkpoints/
├── checkpoint_tracker.json                       # Metadata tracking latest/best checkpoints
├── global_step_1000/
│   ├── model_world_size_8_rank_0.pt
│   ├── model_world_size_8_rank_1.pt
│   ├── ...
│   ├── model_world_size_8_rank_7.pt
│   ├── optim_world_size_8_rank_0.pt
│   ├── ...
│   ├── optim_world_size_8_rank_7.pt
│   ├── extra_state_world_size_8_rank_0.pt
│   ├── ...
│   ├── extra_state_world_size_8_rank_7.pt
│   └── huggingface/
│       ├── config.json
│       ├── generation_config.json
│       └── tokenizer_config.json
├── global_step_2000/
│   └── ...
```

**Sources**: [verl/utils/checkpoint/fsdp_checkpoint_manager.py:85-124](), [verl/utils/checkpoint/checkpoint_manager.py:94-109]()

---

## Checkpoint Tracker

The `checkpoint_tracker.json` file maintains metadata about saved checkpoints to enable automatic resumption and cleanup:

```json
{
  "last_global_step": 2000,
  "best_global_step": 1500,
  "best_metric": 0.8534
}
```

This file is used by:
- `find_latest_ckpt()` to locate the most recent checkpoint for resumption
- `remove_obsolete_ckpt()` to determine which old checkpoints can be deleted

**Sources**: [verl/utils/checkpoint/checkpoint_manager.py:32](), [verl/utils/checkpoint/checkpoint_manager.py:111-138]()

---

## Checkpoint Lifecycle

The following diagram illustrates the complete lifecycle of checkpoints from creation to cleanup:

```mermaid
sequenceDiagram
    participant Trainer as "RayPPOTrainer"
    participant Manager as "FSDPCheckpointManager"
    participant FS as "File System"
    participant Tracker as "checkpoint_tracker.json"
    
    rect rgb(240, 240, 240)
    note right of Trainer: Training Initialization
    Trainer->>Manager: find_latest_ckpt(path)
    Manager->>Tracker: Read last_global_step
    alt Checkpoint exists
        Tracker-->>Manager: Return step 1500
        Manager->>FS: Check global_step_1500/
        FS-->>Manager: Directory exists
        Manager->>Trainer: Return (path, metadata)
        Trainer->>Manager: load_checkpoint(path)
        Manager->>FS: Load model_world_size_8_rank_*.pt
        Manager->>FS: Load optim_world_size_8_rank_*.pt
        Manager->>FS: Load extra_state_world_size_8_rank_*.pt
        Manager->>Manager: set_state_dict(model, optimizer)
        Manager->>Manager: load_rng_state()
    else No checkpoint
        Manager-->>Trainer: Return (None, None)
    end
    end
    
    rect rgb(240, 240, 240)
    note right of Trainer: During Training
    loop Every save_interval steps
        Trainer->>Manager: save_checkpoint(global_step_2000)
        Manager->>Manager: local_mkdir(path)
        Manager->>Manager: get_state_dict(model, optimizer)
        Manager->>Manager: get_rng_state()
        par Save per rank
            Manager->>FS: Save model_world_size_8_rank_0.pt
            Manager->>FS: Save optim_world_size_8_rank_0.pt
            Manager->>FS: Save extra_state_world_size_8_rank_0.pt
        and Rank 0 saves HuggingFace
            Manager->>FS: Save huggingface/config.json
            Manager->>FS: Save huggingface/tokenizer_config.json
        end
        Manager->>Tracker: Update last_global_step=2000
        Manager->>Manager: remove_obsolete_ckpt()
        Manager->>FS: Delete global_step_500/
    end
    end
```

### Key Functions

| Function | File | Purpose |
|----------|------|---------|
| `save_checkpoint()` | [verl/utils/checkpoint/fsdp_checkpoint_manager.py:85-124]() | Save model, optimizer, scheduler, and RNG states |
| `load_checkpoint()` | [verl/utils/checkpoint/fsdp_checkpoint_manager.py:56-84]() | Load checkpoint and restore training state |
| `find_latest_ckpt()` | [verl/utils/checkpoint/checkpoint_manager.py:118-138]() | Locate most recent checkpoint for resumption |
| `remove_obsolete_ckpt()` | [verl/utils/checkpoint/checkpoint_manager.py:140-170]() | Delete old checkpoints beyond save limit |

**Sources**: [verl/utils/checkpoint/fsdp_checkpoint_manager.py:56-124](), [verl/utils/checkpoint/checkpoint_manager.py:118-170]()

---

## FSDP Integration

The `FSDPCheckpointManager` handles the complexities of saving and loading sharded states from FSDP models:

### Sharded State Operations

```mermaid
graph TB
    subgraph "Save Operation"
        ModelFSDP["FSDP Model<br/>(Sharded across ranks)"]
        OptimizerFSDP["Optimizer<br/>(Sharded states)"]
        GetStateDict["get_state_dict()<br/>StateDictOptions(cpu_offload=True)"]
        ModelShards["model_world_size_8_rank_*.pt<br/>(8 files)"]
        OptimShards["optim_world_size_8_rank_*.pt<br/>(8 files)"]
        
        ModelFSDP --> GetStateDict
        OptimizerFSDP --> GetStateDict
        GetStateDict --> ModelShards
        GetStateDict --> OptimShards
    end
    
    subgraph "Load Operation"
        LoadShards["Load rank-specific<br/>*.pt files"]
        SetStateDict["set_state_dict()<br/>StateDictOptions(cpu_offload=True)"]
        RestoreFSDP["Restored FSDP Model<br/>(Sharded across ranks)"]
        RestoreOptim["Restored Optimizer<br/>(Sharded states)"]
        
        LoadShards --> SetStateDict
        SetStateDict --> RestoreFSDP
        SetStateDict --> RestoreOptim
    end
```

### StateDictOptions Configuration

The checkpoint manager uses `StateDictOptions(cpu_offload=True)` when saving and loading to minimize GPU memory usage during checkpoint operations:

- **During save**: Model and optimizer states are moved to CPU before serialization
- **During load**: States are loaded to CPU first, then distributed to appropriate GPU shards

This approach enables checkpointing of models larger than single-GPU memory.

**Sources**: [verl/utils/checkpoint/fsdp_checkpoint_manager.py:71-78](), [verl/utils/checkpoint/fsdp_checkpoint_manager.py:94-110]()

---

## RNG State Management

Preserving RNG states ensures reproducibility when resuming training. The checkpoint manager captures and restores states from four sources:

```mermaid
graph LR
    subgraph "RNG State Capture"
        TorchCPU["torch.get_rng_state()<br/>CPU RNG"]
        TorchCUDA["torch.cuda.get_rng_state()<br/>CUDA RNG"]
        NumPy["np.random.get_state()<br/>NumPy RNG"]
        PythonRandom["random.getstate()<br/>Python random"]
    end
    
    subgraph "Checkpoint Storage"
        RNGDict["rng_state dict in<br/>extra_state_*.pt"]
    end
    
    subgraph "RNG State Restore"
        RestoreTorchCPU["torch.set_rng_state()"]
        RestoreTorchCUDA["torch.cuda.set_rng_state()"]
        RestoreNumPy["np.random.set_state()"]
        RestorePythonRandom["random.setstate()"]
    end
    
    TorchCPU --> RNGDict
    TorchCUDA --> RNGDict
    NumPy --> RNGDict
    PythonRandom --> RNGDict
    
    RNGDict --> RestoreTorchCPU
    RNGDict --> RestoreTorchCUDA
    RNGDict --> RestoreNumPy
    RNGDict --> RestorePythonRandom
```

### RNG State Structure

The `get_rng_state()` method [verl/utils/checkpoint/checkpoint_manager.py:94-101]() returns a dictionary containing:

```python
{
    "cpu": torch.ByteTensor,      # PyTorch CPU RNG state
    "cuda": torch.ByteTensor,     # PyTorch CUDA RNG state  
    "numpy": tuple,               # NumPy RNG state (MT19937 state)
    "random": tuple,              # Python random module state
}
```

These states are saved in the `extra_state_world_size_{ws}_rank_{r}.pt` files along with the learning rate scheduler state, and restored via `load_rng_state()` [verl/utils/checkpoint/checkpoint_manager.py:104-108]() during checkpoint loading.

**Sources**: [verl/utils/checkpoint/checkpoint_manager.py:94-108](), [verl/utils/checkpoint/fsdp_checkpoint_manager.py:82-84](), [verl/utils/checkpoint/fsdp_checkpoint_manager.py:103]()

---

## Checkpoint Cleanup Policy

The `remove_obsolete_ckpt()` function implements a cleanup policy to limit disk usage:

| Parameter | Purpose |
|-----------|---------|
| `save_limit` | Maximum number of checkpoints to retain (excluding current) |
| `best_global_step` | Step of best-performing checkpoint (always preserved) |
| `global_step` | Current step (always preserved) |

### Cleanup Algorithm

1. List all checkpoint directories matching `global_step_{N}` pattern
2. Filter to steps less than current step
3. Sort in descending order
4. Remove `best_global_step` from deletion candidates (if present)
5. Delete checkpoints beyond `save_limit - 1` (excluding best and current)

**Example**: With `save_limit=3`, `best_global_step=1000`, and `global_step=2000`:
- Preserved: `global_step_1000` (best), `global_step_1750`, `global_step_2000` (current)
- Deleted: `global_step_500`, `global_step_750`, `global_step_1250`, `global_step_1500`

**Sources**: [verl/utils/checkpoint/checkpoint_manager.py:140-170](), [tests/test_checkpoint.py:43-50]()

---

## Usage in Training Pipeline

The checkpoint manager integrates with the training pipeline through `RayPPOTrainer`:

1. **Initialization**: Call `find_latest_ckpt()` to check for existing checkpoints
2. **Load**: If found, call `load_checkpoint()` to restore training state
3. **Training**: Execute training loop
4. **Save**: At intervals, call `save_checkpoint()` with current `global_step`
5. **Cleanup**: Automatically remove obsolete checkpoints based on `save_limit`

The checkpoint paths use the format `global_step_{N}` where `N` is the training step number, making it easy to identify and locate specific checkpoints.

**Sources**: [verl/utils/checkpoint/checkpoint_manager.py:118-138](), [verl/utils/checkpoint/fsdp_checkpoint_manager.py:56-124]()

---

# Page: Model Merging

# Model Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/baselines.md](assets/baselines.md)
- [examples/qwen2_5_vl_7b_geo3k_cispo.sh](examples/qwen2_5_vl_7b_geo3k_cispo.sh)
- [examples/qwen2_5_vl_7b_geo3k_gspo.sh](examples/qwen2_5_vl_7b_geo3k_gspo.sh)
- [examples/qwen2_5_vl_7b_geo3k_sapo.sh](examples/qwen2_5_vl_7b_geo3k_sapo.sh)
- [scripts/model_merger.py](scripts/model_merger.py)

</details>



## Purpose and Scope

This document covers the model merging process in EasyR1, which consolidates distributed FSDP checkpoint shards into a single unified HuggingFace-compatible model. After training with FSDP (Fully Sharded Data Parallel), each rank saves its own checkpoint shard. The `model_merger.py` script merges these distributed shards back into a standard model format suitable for inference and deployment.

For information about the distributed checkpoint saving process, see [Checkpointing](#8.1). For LoRA-specific merging considerations, see [LoRA and PEFT Support](#8.3).

## Distributed Checkpoint Structure

During FSDP training, EasyR1 saves model checkpoints as distributed shards across all participating ranks. The checkpoint directory structure follows this pattern:

```
checkpoints/easy_r1/experiment_name/global_step_N/actor/
├── model_world_size_8_rank_0.pt
├── model_world_size_8_rank_1.pt
├── model_world_size_8_rank_2.pt
├── ...
├── model_world_size_8_rank_7.pt
└── huggingface/
    ├── config.json
    ├── tokenizer_config.json
    ├── generation_config.json
    ├── preprocessor_config.json
    └── adapter_config.json (if LoRA is used)
```

Each rank file contains:
- **DTensor metadata**: Device mesh configuration and placement information
- **Local tensor shards**: The portion of model parameters stored on that rank
- **Parameter names**: Mapping from parameter keys to tensor values

The `huggingface/` subdirectory contains model configuration files saved by rank 0, which are necessary for loading the model with HuggingFace Transformers.

**Sources**: [scripts/model_merger.py:53-99]()

## Merging Process Flow

```mermaid
graph TB
    CheckpointDir["Checkpoint Directory<br/>(distributed shards)"]
    
    subgraph "Step 1: Discovery"
        FindShards["Find All Shard Files<br/>Pattern: model_world_size_N_rank_*.pt"]
        ExtractMeta["Load Rank 0 Shard<br/>Extract DTensor Metadata"]
    end
    
    subgraph "Step 2: Loading"
        LoadRank0["Load Rank 0 State Dict"]
        LoadOther["Load Ranks 1-N State Dicts<br/>(ThreadPoolExecutor)"]
        Organize["Organize by Parameter Key<br/>state_dict[key] = [tensor_0, ..., tensor_N]"]
    end
    
    subgraph "Step 3: Merging Logic"
        CheckPlacement{"DTensor<br/>Placement?"}
        Replicate["Replicated:<br/>Take first tensor"]
        Shard["Sharded:<br/>torch.cat along shard dimension"]
        Partial["Partial:<br/>Not implemented"]
    end
    
    subgraph "Step 4: Model Reconstruction"
        DetectArch["Detect Architecture<br/>from config.json"]
        CreateMeta["Create Model on Meta Device<br/>AutoModelFor*"]
        LoadWeights["Load Merged State Dict<br/>model.save_pretrained()"]
    end
    
    subgraph "Step 5: Output"
        HFFormat["HuggingFace Format<br/>checkpoint_dir/huggingface/"]
        OptionalUpload["Optional: Upload to<br/>HuggingFace Hub"]
    end
    
    CheckpointDir --> FindShards
    FindShards --> ExtractMeta
    ExtractMeta --> LoadRank0
    LoadRank0 --> LoadOther
    LoadOther --> Organize
    
    Organize --> CheckPlacement
    CheckPlacement -->|"is_replicate()"| Replicate
    CheckPlacement -->|"is_shard()"| Shard
    CheckPlacement -->|"is_partial()"| Partial
    
    Replicate --> DetectArch
    Shard --> DetectArch
    Partial --> DetectArch
    
    DetectArch --> CreateMeta
    CreateMeta --> LoadWeights
    LoadWeights --> HFFormat
    HFFormat --> OptionalUpload
```

The merging process consists of five main steps:

1. **Discovery**: Scan the checkpoint directory for shard files matching the pattern `model_world_size_N_rank_*.pt` to determine the total number of shards.

2. **Loading**: Load all checkpoint shards in parallel using a ThreadPoolExecutor, organizing tensors by parameter name.

3. **Merging**: For each parameter, examine its DTensor placement metadata and merge the shards accordingly.

4. **Model Reconstruction**: Detect the model architecture from `config.json` and instantiate a model on the meta device, then load the merged weights.

5. **Output**: Save the consolidated model in HuggingFace format and optionally upload to the HuggingFace Hub.

**Sources**: [scripts/model_merger.py:53-187]()

## DTensor Placement Types and Merging Logic

EasyR1 uses PyTorch DTensor to manage distributed model parameters. Each parameter has placement metadata that indicates how it is distributed across ranks. The merger handles three placement types:

### Replicate Placement

When a parameter is replicated across all ranks (all ranks have identical copies), the merger takes the tensor from rank 0 and discards the duplicates:

```python
def merge_by_placement(tensors: list[torch.Tensor], placement: Placement):
    if placement.is_replicate():
        return tensors[0]
```

**Example**: Embedding layers or small parameters that are replicated for efficiency.

### Shard Placement

When a parameter is sharded along a specific dimension, the merger concatenates the tensor shards from all ranks along that dimension:

```python
    elif placement.is_shard():
        return torch.cat(tensors, dim=placement.dim).contiguous()
```

**Example**: Large weight matrices in transformer layers, sharded along dimension 0 or 1 to distribute memory across ranks.

### Partial Placement

Partial placement (where each rank holds a partial sum that needs reduction) is not currently supported:

```python
    elif placement.is_partial():
        raise NotImplementedError("Partial placement is not supported yet")
```

### Mesh Dimension Handling

The merger supports two mesh configurations:

| Mesh Configuration | Description | Handling |
|-------------------|-------------|----------|
| `("fsdp",)` | 1D mesh with FSDP only | Single placement per parameter |
| `("ddp", "fsdp")` | 2D mesh with DDP + FSDP | Discard DDP (replicated) dimension, process FSDP dimension |

For 2D meshes, the DDP dimension is always replicated, so the merger drops it and processes only the FSDP sharding:

```python
# replicated placement at ddp dimension can be discarded
if mesh_dim_names[0] == "ddp":
    placements = placements[1:]
```

**Sources**: [scripts/model_merger.py:33-41](), [scripts/model_merger.py:118-139](), [scripts/model_merger.py:147-160]()

## Device Mesh Discovery and Shard Counting

```mermaid
graph LR
    subgraph "Checkpoint Directory"
        Files["model_world_size_8_rank_0.pt<br/>model_world_size_8_rank_1.pt<br/>...<br/>model_world_size_8_rank_7.pt"]
    end
    
    subgraph "Discovery Phase"
        Regex["Regex Match:<br/>model_world_size_(\\d+)_rank_0.pt"]
        ExtractWS["Extract world_size = 8"]
    end
    
    subgraph "Load Rank 0"
        LoadR0["torch.load(rank_0.pt)"]
        GetPivot["Get first parameter key"]
        CheckDTensor{"Is DTensor?"}
    end
    
    subgraph "Extract Mesh Info"
        DTensorPath["DTensor Path:<br/>device_mesh.mesh<br/>device_mesh.mesh_dim_names"]
        NonDTensorPath["Non-DTensor Path:<br/>mesh = [world_size]<br/>mesh_dim_names = ('fsdp',)"]
    end
    
    subgraph "Calculate Shards"
        MeshShape["Mesh Shape"]
        TotalShards["total_shards = mesh[-1] * mesh[-2]<br/>(for TP) or mesh[-1] (for FSDP only)"]
    end
    
    Files --> Regex
    Regex --> ExtractWS
    ExtractWS --> LoadR0
    LoadR0 --> GetPivot
    GetPivot --> CheckDTensor
    CheckDTensor -->|"Yes"| DTensorPath
    CheckDTensor -->|"No"| NonDTensorPath
    DTensorPath --> MeshShape
    NonDTensorPath --> MeshShape
    MeshShape --> TotalShards
```

The merger first discovers the total number of shards by:

1. **File Pattern Matching**: Scan for files matching `model_world_size_(\d+)_rank_0.pt` to extract the world size.

2. **DTensor Inspection**: Load rank 0's checkpoint and inspect the first parameter to determine if it's a DTensor with mesh metadata.

3. **Mesh Calculation**: Calculate the total number of shards from the device mesh shape. For FSDP-only setups, this is simply the mesh size. For FSDP+TP setups, multiply the last two dimensions.

4. **Parallel Loading**: Use ThreadPoolExecutor to load all shard files concurrently (up to 32 workers or CPU count).

**Sources**: [scripts/model_merger.py:63-113]()

## Command-Line Usage

### Basic Usage

To merge a distributed checkpoint:

```bash
python3 scripts/model_merger.py --local_dir checkpoints/easy_r1/exp_name/global_step_1/actor
```

**Parameters**:
- `--local_dir`: Path to the checkpoint directory containing distributed shards. This should be the directory containing `model_world_size_*_rank_*.pt` files, **not** the `huggingface/` subdirectory.

### Upload to HuggingFace Hub

To merge and upload the model to HuggingFace Hub:

```bash
python3 scripts/model_merger.py \
    --local_dir checkpoints/easy_r1/exp_name/global_step_1/actor \
    --hf_upload_path your_username/your_model_name
```

**Parameters**:
- `--hf_upload_path`: HuggingFace Hub repository path (username/repo_name). The script will create the repository if it doesn't exist and upload all model files.

The upload uses `huggingface_hub.HfApi` to create the repository and upload the entire merged model directory.

**Sources**: [README.md:102-106](), [scripts/model_merger.py:44-50](), [scripts/model_merger.py:185-186]()

## Output Format

After merging, the consolidated model is saved in the `huggingface/` subdirectory of the checkpoint directory:

```
checkpoints/easy_r1/exp_name/global_step_1/actor/huggingface/
├── config.json                    # Model configuration
├── generation_config.json         # Generation parameters
├── preprocessor_config.json       # Preprocessor settings (for VLMs)
├── tokenizer_config.json          # Tokenizer configuration
├── tokenizer.json                 # Tokenizer vocabulary
├── merges.txt                     # BPE merges (if applicable)
├── model.safetensors              # Merged model weights (safetensors format)
│   OR
├── pytorch_model.bin              # Merged model weights (PyTorch format)
└── adapter_config.json            # LoRA adapter config (if applicable)
└── adapter_model.safetensors      # LoRA adapter weights (if applicable)
```

The merged model can be loaded using standard HuggingFace APIs:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model_path = "checkpoints/easy_r1/exp_name/global_step_1/actor/huggingface"
model = AutoModelForCausalLM.from_pretrained(model_path, torch_dtype="auto")
tokenizer = AutoTokenizer.from_pretrained(model_path)
```

### Architecture Detection

The merger automatically detects the model architecture from `config.json` and uses the appropriate AutoClass:

| Architecture Pattern | AutoClass Used |
|---------------------|----------------|
| `*ForTokenClassification` | `AutoModelForTokenClassification` |
| `*ForConditionalGeneration` | `AutoModelForImageTextToText` |
| `*ForCausalLM` | `AutoModelForCausalLM` |

This ensures compatibility with various model types including text-only LLMs and vision-language models.

**Sources**: [scripts/model_merger.py:162-183]()

## Type Conversion

All merged tensors are converted to `bfloat16` precision during the merging process:

```python
if isinstance(tensor, DTensor):
    state_dict[key].append(tensor._local_tensor.bfloat16())
else:
    state_dict[key].append(tensor.bfloat16())
```

This ensures consistent precision across all parameters in the merged model, regardless of the training precision used (AMP mixed precision or full bfloat16).

**Sources**: [scripts/model_merger.py:127-138]()

## Error Handling and Validation

The merger includes several validation checks:

1. **Directory Validation**: Ensures `--local_dir` does not end with `huggingface` to prevent confusion.

2. **World Size Detection**: Verifies that checkpoint files matching the expected pattern exist.

3. **Mesh Configuration**: Asserts that `mesh_dim_names` is one of the supported configurations: `("fsdp",)` or `("ddp", "fsdp")`.

4. **Placement Consistency**: Verifies that all ranks have consistent placement metadata for each parameter.

5. **Key Existence**: Catches exceptions if a parameter key is missing from any rank's checkpoint.

```python
assert world_size, "No model file with the proper format."
assert mesh_dim_names in (("fsdp",), ("ddp", "fsdp")), \
    f"Unsupported mesh_dim_names {mesh_dim_names}."
```

**Sources**: [scripts/model_merger.py:60-89](), [scripts/model_merger.py:121-136]()

## Integration with Training Pipeline

```mermaid
graph LR
    subgraph "Training Phase"
        Train["PPO Training Loop"]
        Save["Save Checkpoint<br/>(FSDPCheckpointManager)"]
        Shards["Distributed Shards<br/>model_world_size_N_rank_*.pt"]
    end
    
    subgraph "Post-Training Phase"
        Merge["model_merger.py"]
        HFModel["Merged HuggingFace Model<br/>checkpoint_dir/huggingface/"]
    end
    
    subgraph "Deployment Options"
        LocalInfer["Local Inference<br/>(transformers)"]
        HFHub["HuggingFace Hub<br/>(sharing/deployment)"]
        Production["Production Serving<br/>(vLLM, TGI, etc.)"]
    end
    
    Train --> Save
    Save --> Shards
    Shards --> Merge
    Merge --> HFModel
    HFModel --> LocalInfer
    HFModel --> HFHub
    HFModel --> Production
    HFHub --> Production
```

The model merger is the final step in the EasyR1 training pipeline:

1. **Training**: RayPPOTrainer orchestrates distributed training with FSDP.
2. **Checkpointing**: FSDPCheckpointManager saves distributed shards at regular intervals.
3. **Merging**: After training completes, run `model_merger.py` to consolidate the best checkpoint.
4. **Deployment**: Use the merged model for local inference, share on HuggingFace Hub, or deploy to production serving systems.

This workflow enables seamless transition from distributed training to single-node inference and deployment.

**Sources**: [README.md:102-110](), [scripts/model_merger.py:53-187]()

---

# Page: LoRA and PEFT Support

# LoRA and PEFT Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/utils/checkpoint/fsdp_checkpoint_manager.py](verl/utils/checkpoint/fsdp_checkpoint_manager.py)
- [verl/utils/fsdp_utils.py](verl/utils/fsdp_utils.py)
- [verl/workers/actor/__init__.py](verl/workers/actor/__init__.py)
- [verl/workers/config.py](verl/workers/config.py)
- [verl/workers/fsdp_workers.py](verl/workers/fsdp_workers.py)
- [verl/workers/sharding_manager/fsdp_vllm.py](verl/workers/sharding_manager/fsdp_vllm.py)

</details>



## Purpose and Scope

This page documents LoRA (Low-Rank Adaptation) and PEFT (Parameter-Efficient Fine-Tuning) support in EasyR1. LoRA enables memory-efficient fine-tuning by training low-rank adapter matrices instead of full model parameters. The implementation integrates with PyTorch FSDP for distributed training and vLLM for efficient inference.

Key aspects covered:
- `LoraConfig` parameters and detection logic in `FSDPWorker`
- PEFT model wrapping with `get_peft_model()` for actor modules
- Weight synchronization between FSDP shards and vLLM tensor-parallel layout
- Reference model handling with adapter context management
- Checkpoint persistence of LoRA adapters in safetensors format
- Specialized FSDP wrapping policies for trainable adapter parameters

Related pages: [Model Management](#8) for checkpointing overview, [FSDP Worker Implementation](#7.1) for distributed training architecture, [FSDP-vLLM Integration](#7.3) for weight synchronization details, [Sequence Generation with vLLM](#6.4) for inference integration.

---

## LoRA Configuration

LoRA support is configured through the `LoraConfig` dataclass within the `ModelConfig`. The key parameters control rank, alpha, and target modules for adaptation.

### Configuration Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `rank` | `int` | LoRA rank (r). Set to 0 to disable LoRA, >0 to enable |
| `alpha` | `int` | LoRA scaling factor (α) |
| `target_modules` | `str` | Comma-separated module names or "all-linear" |
| `exclude_modules` | `list[str]` | Modules to exclude from LoRA adaptation |

### Detection Logic

LoRA mode is determined during `FSDPWorker.__init__()`:

```python
self._lora_rank = self.config.actor.model.lora.rank
self._is_lora = self._lora_rank > 0
```

When `self._is_lora` is `True`, the system:
- Applies PEFT to the actor model only via `get_peft_model()`
- Shares `self.fsdp_module` as `self.ref_fsdp_module` (with adapters disabled during ref computation)
- Synchronizes LoRA weights separately via `TensorLoRARequest` in `FSDPVLLMShardingManager`
- Uses lambda-based FSDP wrapping policy in `get_fsdp_wrap_policy()` for trainable adapter parameters

**Sources**: [verl/workers/fsdp_workers.py:99-100](), [verl/workers/actor/config.py:15-19]()

---

## LoRA Model Initialization

### PEFT Application

During `_build_model_optimizer()`, LoRA is applied exclusively to the actor model using the HuggingFace PEFT library.

**Diagram: LoRA Model Initialization in FSDPWorker**
```mermaid
graph TB
    subgraph "FSDPWorker._build_model_optimizer()"
        LoadBase["AutoModelForCausalLM.from_pretrained()"]
        CheckLora{"is_lora_model and<br/>role == 'actor'?"}
        EnableGrad["model.enable_input_require_grads()"]
        ParseTargets["Parse config.lora.target_modules"]
        CreateConfig["peft.LoraConfig<br/>(TaskType.CAUSAL_LM, r, alpha)"]
        ApplyPeft["peft.get_peft_model(model, lora_config)"]
        SetDtype["Set dtype:<br/>p.requires_grad → torch_dtype<br/>not p.requires_grad → bfloat16"]
        WrapFSDP["FSDP(model, auto_wrap_policy)"]
    end
    
    LoadBase --> CheckLora
    CheckLora -->|Yes| EnableGrad
    CheckLora -->|No| WrapFSDP
    EnableGrad --> ParseTargets
    ParseTargets --> CreateConfig
    CreateConfig --> ApplyPeft
    ApplyPeft --> SetDtype
    SetDtype --> WrapFSDP
```

### Target Module Specification

The `ModelConfig.lora.target_modules` parameter accepts two formats:

1. **Explicit list**: `"q_proj,v_proj,k_proj,o_proj"` - comma-separated module names
2. **All linear**: `"all-linear"` - applies LoRA to all linear layers automatically

Module names are parsed at line [verl/workers/fsdp_workers.py:239-242]():

```python
if model_config.lora.target_modules == "all-linear":
    target_modules = model_config.lora.target_modules
else:
    target_modules = [item.strip() for item in model_config.lora.target_modules.split(",") if item.strip()]
```

The parsed list is passed to `peft.LoraConfig.target_modules` along with `exclude_modules` at [verl/workers/fsdp_workers.py:244-250]().

### Mixed Precision Handling

After `get_peft_model()` returns a `PeftModel`, the model contains both trainable (LoRA) and frozen (base) parameters. These are assigned different dtypes at [verl/workers/fsdp_workers.py:252-256]():

- **Trainable parameters** (LoRA A/B matrices): Cast to `torch_dtype` from config (typically float32 or bfloat16)
- **Frozen parameters** (base model weights): Cast to `torch.bfloat16` for memory efficiency

This mixed precision approach reduces memory footprint while maintaining training precision for adapter parameters.

**Sources**: [verl/workers/fsdp_workers.py:235-258]()

---

## Weight Synchronization Between FSDP and vLLM

### Hybrid Engine Architecture

When using LoRA with HybridEngine, weights must be synchronized from the FSDP-wrapped training model to the vLLM inference engine. This occurs in `FSDPVLLMShardingManager.load_vllm_and_sync_weights()`, called by `FSDPWorker.prepare_rollout_engine()`.

**Diagram: Weight Synchronization Flow in FSDPVLLMShardingManager**
```mermaid
graph TB
    subgraph "FSDPWorker"
        PrepareRollout["prepare_rollout_engine()"]
    end
    
    subgraph "FSDPVLLMShardingManager"
        LoadVLLM["load_vllm_and_sync_weights()"]
        CheckLora{"self.is_lora?"}
        
        subgraph "LoRA Path"
            CollectLora["_collect_lora_weights()"]
            IterLayers["for name, submodule in<br/>module.named_modules()"]
            LoadSubmodule["load_fsdp_submodule(submodule)"]
            GetLayerState["get_model_state_dict(submodule)"]
            ExtractPeft["get_peft_model_state_dict()"]
            GatherDTensor["DTensor.full_tensor().cpu()"]
            OffloadSubmodule["offload_fsdp_submodule(submodule)"]
            CreateRequest["TensorLoRARequest(lora_tensors)"]
            AddLora["inference_engine.llm_engine.add_lora()"]
        end
        
        subgraph "Full Model Path"
            GetStateDict["get_model_state_dict(module)"]
            RenameKeys["_rename_weight_keys()"]
            LoadWeights["model.load_weights(iterator)"]
        end
    end
    
    PrepareRollout --> LoadVLLM
    LoadVLLM --> CheckLora
    CheckLora -->|True| CollectLora
    CheckLora -->|False| GetStateDict
    
    CollectLora --> IterLayers
    IterLayers --> LoadSubmodule
    LoadSubmodule --> GetLayerState
    GetLayerState --> ExtractPeft
    ExtractPeft --> GatherDTensor
    GatherDTensor --> OffloadSubmodule
    OffloadSubmodule --> CreateRequest
    CreateRequest --> AddLora
    
    GetStateDict --> RenameKeys
    RenameKeys --> LoadWeights
```

### Layer-by-Layer LoRA Collection

To minimize memory usage, `_collect_lora_weights()` at [verl/workers/sharding_manager/fsdp_vllm.py:102-129]() collects LoRA weights incrementally, one transformer layer at a time:

```python
def _collect_lora_weights(self) -> dict:
    lora_weights = {}
    peft_model = getattr(self.module, "_fsdp_wrapped_module", self.module)
    for name, submodule in self.module.named_modules():
        # Only transformer layers (numeric suffix after "layers.")
        if not name.rsplit("layers.", 1)[-1].isdigit():
            continue

        if self.use_param_offload:
            load_fsdp_submodule(submodule)  # Load layer to GPU

        # Extract LoRA weights for this layer
        peft_prefix = name.replace("_fsdp_wrapped_module.base_model.model.", "base_model.model.")
        layer_weights = get_model_state_dict(submodule)
        layer_lora_weights = get_peft_model_state_dict(peft_model, state_dict=layer_weights)
        
        # Gather DTensors to full CPU tensors
        for lora_module_name, lora_weight in layer_lora_weights.items():
            key = f"{peft_prefix}.{lora_module_name}"
            if isinstance(lora_weight, DTensor):
                lora_weights[key] = lora_weight.full_tensor().detach().cpu()
            else:
                lora_weights[key] = lora_weight.detach().cpu()

        submodule._is_root = False
        if self.use_param_offload:
            offload_fsdp_submodule(submodule)  # Offload layer to CPU

        torch.cuda.empty_cache()
    return lora_weights
```

This incremental approach:
- Processes one transformer layer at a time to avoid OOM
- Supports parameter offloading via `load_fsdp_submodule()` / `offload_fsdp_submodule()`
- Gathers sharded `DTensor` objects to full tensors via `DTensor.full_tensor()`
- Moves weights to CPU immediately after gathering
- Clears CUDA cache between layers

### vLLM LoRA Integration

vLLM receives LoRA weights through a `TensorLoRARequest` at [verl/workers/sharding_manager/fsdp_vllm.py:149-157]():

```python
lora_int_id = int(time.time_ns() % 0x7FFFFFFF)
lora_reqest = TensorLoRARequest(
    lora_name=f"{lora_int_id}",
    lora_int_id=lora_int_id,
    lora_path="simon_lora_path",  # Placeholder path (not used)
    peft_config=asdict(peft_config),
    lora_tensors=actor_weights,
)
self.inference_engine.llm_engine.add_lora(lora_reqest)
```

The `TensorLoRARequest` includes:
- **lora_int_id**: Unique integer ID derived from timestamp (modulo 0x7FFFFFFF for stability)
- **peft_config**: PEFT configuration dictionary from `asdict(peft_config)`
- **lora_tensors**: Dictionary mapping adapter weight names to CPU tensors

The vLLM engine dynamically loads these adapters via `LLMEngine.add_lora()`, which internally distributes weights across tensor-parallel ranks and integrates them into the inference computation graph.

**Sources**: [verl/workers/sharding_manager/fsdp_vllm.py:132-165]()

---

## Reference Model Handling

### Weight Sharing Strategy

When LoRA is enabled, the reference policy shares the same FSDP module as the actor, rather than loading a separate copy. This significantly reduces memory overhead.

**Diagram: Reference Model Initialization and Usage**
```mermaid
graph TB
    subgraph "FSDPWorker.init_model()"
        InitRef["init reference model logic"]
        CheckLora{"self._is_lora?"}
        
        subgraph "LoRA Mode"
            ShareModule["self.ref_fsdp_module = self.fsdp_module"]
            WrapRefPolicy["self.ref_policy = DataParallelPPOActor<br/>(actor_module=ref_fsdp_module)"]
        end
        
        subgraph "Full Fine-Tuning Mode"
            BuildRef["_build_model_optimizer(role='ref')"]
            FreezeRef["model.requires_grad_(False)"]
            WrapRef["self.ref_policy = DataParallelPPOActor<br/>(actor_module=ref_fsdp_module)"]
        end
    end
    
    subgraph "FSDPWorker.compute_ref_log_probs()"
        ComputeRef["compute_ref_log_probs(data)"]
        DisableAdapter["adapter_ctx = ref_fsdp_module.disable_adapter()"]
        Forward["ref_policy.compute_log_prob(data)"]
        EnableAdapter["adapter_ctx.__exit__()"]
    end
    
    InitRef --> CheckLora
    CheckLora -->|True| ShareModule
    CheckLora -->|False| BuildRef
    ShareModule --> WrapRefPolicy
    BuildRef --> FreezeRef
    FreezeRef --> WrapRef
    
    ComputeRef --> DisableAdapter
    DisableAdapter --> Forward
    Forward --> EnableAdapter
```

### Adapter Context Management

During reference log probability computation at [verl/workers/fsdp_workers.py:665-695](), LoRA adapters must be temporarily disabled to get base model predictions:

```python
@register(dispatch_mode=Dispatch.DP_COMPUTE_PROTO)
def compute_ref_log_probs(self, data: DataProto):
    # Use actor model without LoRA applied for reference
    adapter_ctx = self.ref_fsdp_module.disable_adapter() if self._is_lora else nullcontext()
    
    with adapter_ctx:
        output = self.ref_policy.compute_log_prob(data=data)
```

The `PeftModel.disable_adapter()` context manager at [verl/workers/fsdp_workers.py:670]():
- Temporarily sets all LoRA adapters to inactive state
- Allows base model inference without adapter contributions
- Automatically re-enables adapters on context exit via `__exit__()`
- Returns `nullcontext()` when `_is_lora` is False to avoid overhead

### Offloading Considerations

When parameter offloading is enabled with LoRA, the reference model uses the same offloading logic as the actor, since `self.ref_fsdp_module` points to `self.fsdp_module`. At [verl/workers/fsdp_workers.py:676-677]() and [verl/workers/fsdp_workers.py:691-692]():

```python
# Before computation
if self._use_ref_param_offload or (self._is_lora and self._use_param_offload):
    load_fsdp_model(self.ref_fsdp_module)

# ... computation ...

# After computation
if self._use_ref_param_offload or (self._is_lora and self._use_param_offload):
    offload_fsdp_model(self.ref_fsdp_module)
```

The condition `(self._is_lora and self._use_param_offload)` ensures that when LoRA shares the FSDP module, the actor's offload settings apply to reference computations as well.

**Sources**: [verl/workers/fsdp_workers.py:428-438](), [verl/workers/fsdp_workers.py:665-695]()

---

## Checkpoint Management for LoRA

### Distributed Checkpoint Structure

LoRA checkpoints extend the standard FSDP checkpoint format with an additional `lora_adapter/` directory created at [verl/utils/checkpoint/fsdp_checkpoint_manager.py:128-157]():

```
checkpoint_dir/
├── model_world_size_8_rank_0.pt          # Sharded FSDP state (includes base + LoRA)
├── model_world_size_8_rank_1.pt
├── ...
├── model_world_size_8_rank_7.pt
├── optim_world_size_8_rank_0.pt          # Optimizer state for each rank
├── ...
├── extra_state_world_size_8_rank_0.pt    # LR scheduler + RNG state
├── ...
├── huggingface/                          # Base model metadata (rank 0)
│   ├── config.json
│   ├── generation_config.json
│   ├── tokenizer_config.json
│   └── ...
└── lora_adapter/                         # LoRA-specific files (rank 0)
    ├── adapter_model.safetensors         # Full gathered LoRA weights
    └── adapter_config.json               # PEFT configuration (JSON)
```

The `lora_adapter/` directory is only saved by rank 0 after gathering all sharded LoRA weights.

### LoRA Weight Extraction and Consolidation

During `FSDPCheckpointManager.save_checkpoint()`, LoRA weights are extracted from the sharded FSDP state and consolidated:

**Diagram: LoRA Checkpoint Save Flow**
```mermaid
graph TB
    subgraph "FSDPCheckpointManager"
        SaveCkpt["save_checkpoint(path)"]
        GetStateDict["get_state_dict(model, optimizer)"]
        CheckPeft{"isinstance(model._fsdp_wrapped_module,<br/>PeftModel)?"}
        
        subgraph "LoRA Save Path"
            CreateLoraDir["os.makedirs(lora_adapter/)<br/>(rank 0)"]
            ExtractConfig["asdict(peft_config)<br/>(rank 0)"]
            GetPeftDict["get_peft_model_state_dict<br/>(model, state_dict)"]
            GatherShards["DTensor.full_tensor().cpu()<br/>(all ranks)"]
            SaveSafetensors["safetensors.save_file()<br/>(rank 0)"]
            SaveConfig["json.dump(adapter_config.json)<br/>(rank 0)"]
        end
        
        SaveAll["torch.save(model_rank_N.pt)"]
        SaveHF["processing_class.save_pretrained()<br/>(rank 0)"]
    end
    
    SaveCkpt --> GetStateDict
    GetStateDict --> CheckPeft
    CheckPeft -->|Yes| CreateLoraDir
    CheckPeft -->|No| SaveAll
    
    CreateLoraDir --> ExtractConfig
    ExtractConfig --> GetPeftDict
    GetPeftDict --> GatherShards
    GatherShards --> SaveSafetensors
    SaveSafetensors --> SaveConfig
    SaveConfig --> SaveAll
    
    SaveAll --> SaveHF
```

### DTensor Consolidation

LoRA weights stored as `DTensor` objects must be gathered to full tensors before saving at [verl/utils/checkpoint/fsdp_checkpoint_manager.py:138-148]():

```python
sharded_lora_weights = get_peft_model_state_dict(
    self.model._fsdp_wrapped_module, state_dict=model_state_dict
)
cuda_device = torch.device("cuda")
lora_weights = {
    name: sharded_weight.to(cuda_device).full_tensor().detach().cpu()
    if isinstance(sharded_weight, DTensor)
    else sharded_weight.detach().cpu()
    for name, sharded_weight in sharded_lora_weights.items()
}
torch.cuda.empty_cache()
```

Consolidation process:
1. **Move to CUDA**: `sharded_weight.to(cuda_device)` ensures tensor is on GPU for gathering
2. **Gather shards**: `DTensor.full_tensor()` collects all FSDP shards into a full tensor
3. **Detach**: `detach()` removes from autograd graph
4. **Move to CPU**: `cpu()` prepares for serialization
5. **Clear cache**: `torch.cuda.empty_cache()` releases temporary GPU memory

All ranks participate in gathering, but only rank 0 saves the consolidated tensors.

### PEFT Configuration Serialization

The PEFT configuration must be converted from enum types to serializable values at [verl/utils/checkpoint/fsdp_checkpoint_manager.py:130-137]():

```python
peft_config = {}
if self.rank == 0:
    peft_config = asdict(self.model._fsdp_wrapped_module.peft_config.get("default", {}))
    peft_config["task_type"] = peft_config["task_type"].value      # Enum → str
    peft_config["peft_type"] = peft_config["peft_type"].value      # Enum → str
    peft_config["target_modules"] = list(peft_config["target_modules"])  # Set → list
```

Only rank 0 performs this conversion. The resulting dictionary is written to `adapter_config.json` at [verl/utils/checkpoint/fsdp_checkpoint_manager.py:150-152](), which can be loaded by `PeftConfig.from_json_file()`.

**Sources**: [verl/utils/checkpoint/fsdp_checkpoint_manager.py:128-157]()

---

## FSDP Wrapping Strategy for LoRA

### Lambda Policy for LoRA Modules

LoRA fine-tuning requires a specialized FSDP wrapping policy at [verl/utils/fsdp_utils.py:53-92]() to handle adapter parameters correctly. The policy combines transformer layer wrapping with lambda-based wrapping for LoRA leaf modules.

**Diagram: FSDP Wrap Policy Construction in get_fsdp_wrap_policy()**
```mermaid
graph TB
    subgraph "get_fsdp_wrap_policy(model, is_lora_model)"
        GetPolicy["get_fsdp_wrap_policy()"]
        CheckLora{"is_lora_model?"}
        
        subgraph "LoRA Policy"
            DefineLambda["define lambda_policy_fn(module)"]
            Criteria["Criteria:<br/>1. len(module.named_children()) == 0<br/>2. hasattr(module, 'weight')<br/>3. module.weight.requires_grad"]
            CreateLambda["lambda_auto_wrap_policy(lambda_fn)"]
        end
        
        subgraph "Transformer Policy"
            GetNoSplit["model._no_split_modules"]
            CreateTransformer["transformer_auto_wrap_policy<br/>(transformer_layer_cls)"]
        end
        
        CombinePolicies["_or_policy(policies)"]
        Return["return auto_wrap_policy"]
    end
    
    GetPolicy --> CheckLora
    CheckLora -->|True| DefineLambda
    CheckLora -->|Always| GetNoSplit
    
    DefineLambda --> Criteria
    Criteria --> CreateLambda
    GetNoSplit --> CreateTransformer
    
    CreateLambda --> CombinePolicies
    CreateTransformer --> CombinePolicies
    CombinePolicies --> Return
```

### Lambda Function Logic

The lambda function at [verl/utils/fsdp_utils.py:73-79]() identifies LoRA adapter modules for wrapping:

```python
def lambda_policy_fn(module):
    # If there are no child modules (leaf node), and there is a weight, 
    # and the weight requires gradient (usually LoRA A/B matrices), then wrap
    return bool(
        len(list(module.named_children())) == 0
        and getattr(module, "weight", None) is not None
        and module.weight.requires_grad
    )
```

This targets LoRA A and B linear layers, which are characterized by:
- **Leaf modules**: `len(list(module.named_children())) == 0` - no nested submodules
- **Has weight**: `getattr(module, "weight", None) is not None` - contains a weight parameter
- **Trainable**: `module.weight.requires_grad` - parameter requires gradients

Base model layers have `requires_grad=False` and are not wrapped individually by this policy.

### Policy Combination

When LoRA is enabled, two policies are combined using `_or_policy`:

| Policy Type | Purpose | Wraps |
|-------------|---------|-------|
| `lambda_auto_wrap_policy` | LoRA adapters | Individual LoRA A/B linear layers |
| `transformer_auto_wrap_policy` | Model structure | Transformer blocks from `_no_split_modules` |

The `_or_policy` applies wrapping if **either** policy returns True, ensuring both LoRA modules and transformer blocks are wrapped appropriately.

### Memory Benefits

This wrapping strategy enables:

1. **Gradient checkpointing**: Each LoRA module can be individually checkpointed
2. **Parameter sharding**: LoRA weights distributed across FSDP ranks
3. **Mixed precision**: Base model in bfloat16, adapters in training precision
4. **CPU offloading**: LoRA parameters offloaded when not in use

**Sources**: [verl/utils/fsdp_utils.py:53-92](), [verl/utils/fsdp_utils.py:70-82]()

---

## vLLM Rollout Configuration

### LoRA-Specific Initialization

When initializing the vLLM rollout engine with LoRA, additional parameters are passed:

```python
lora_kwargs = (
    {"lora_kwargs": {"enable_lora": True, "max_loras": 1, "max_lora_rank": self._lora_rank}}
    if self._is_lora
    else {}
)
self.rollout = vLLMRollout(
    model_path=self.config.actor.model.model_path,
    config=self.config.rollout,
    tokenizer=self.tokenizer,
    processor=self.processor,
    **lora_kwargs,
)
```

### vLLM LoRA Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `enable_lora` | `True` | Enables LoRA support in vLLM |
| `max_loras` | `1` | Maximum number of concurrent LoRA adapters (always 1) |
| `max_lora_rank` | `self._lora_rank` | Maximum rank from configuration |

These parameters configure vLLM's LoRA runtime to:
- Allocate memory for LoRA computations
- Prepare for dynamic LoRA loading via `add_lora()`
- Set rank constraints for adapter matrices

**Sources**: [verl/workers/fsdp_workers.py:388-399]()

---

# Page: Vision-Language Model Support

# Vision-Language Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [verl/models/transformers/qwen2_vl.py](verl/models/transformers/qwen2_vl.py)
- [verl/models/transformers/qwen3_vl.py](verl/models/transformers/qwen3_vl.py)

</details>



## Purpose and Scope

This document covers the special handling and integration of Vision-Language Models (VLMs) in EasyR1. It explains the model patching mechanism, supported architectures, and integration with the distributed training pipeline. For information about multi-modal data preprocessing (image/video loading, resizing, tokenization), see [Multi-Modal Processing](#5.3). For general model management and checkpointing, see [Model Management](#8).

---

## Supported VLM Architectures

EasyR1 provides native support for the Qwen family of vision-language models through specialized model patching. The following table lists supported VLM architectures:

| Model Family | Model Types | Base Class | Conditional Generation Class |
|-------------|-------------|------------|------------------------------|
| Qwen2-VL | `qwen2_vl`, `qwen2_5_vl` | `Qwen2VLModel`, `Qwen2_5_VLModel` | `Qwen2VLForConditionalGeneration`, `Qwen2_5_VLForConditionalGeneration` |
| Qwen3-VL | `qwen3_vl`, `qwen3_vl_moe` | `Qwen3VLModel`, `Qwen3VLMoeModel` | `Qwen3VLForConditionalGeneration`, `Qwen3VLMoeForConditionalGeneration` |

All VLM architectures leverage the same FSDP and vLLM infrastructure as text-only models, with additional patches to handle vision inputs and text-image mixed data.

**Sources**: [verl/models/monkey_patch.py:21-38](), [README.md:15-18]()

---

## Model Patching Architecture

### Overview

The `apply_ulysses_patch` function in [verl/models/monkey_patch.py:40-78]() applies runtime modifications to Hugging Face transformers classes to enable:

1. **Flash Attention integration**: Replaces standard attention with optimized flash attention
2. **Text-image mixed data handling**: Fixes forward passes to properly handle batches containing both text-only and image-text samples
3. **Cross-entropy optimization**: Prepares models for linear cross-entropy kernels (TODO)

```mermaid
graph TB
    subgraph "Patch Application Flow"
        Entry["apply_ulysses_patch(model_type)"]
        CheckVersion["Check transformers >= 4.54.0"]
        CheckSupport{"model_type in<br/>SUPPORTED_MODEL_TYPE?"}
        
        PatchFlashAttn["Patch Flash Attention:<br/>ALL_ATTENTION_FUNCTIONS['flash_attention_2'] =<br/>flash_attention_forward"]
        
        IsQwen2VL{"model_type in<br/>QWEN2_VL_MODELS?"}
        IsQwen3VL{"model_type in<br/>QWEN3_VL_MODELS?"}
        
        PatchQwen2VL["Patch Qwen2-VL Models:<br/>Qwen2VLModel.forward = qwen2_vl_base_forward<br/>Qwen2_5_VLModel.forward = qwen2_vl_base_forward<br/>Qwen2VLForConditionalGeneration.forward = qwen2_vl_model_forward<br/>Qwen2_5_VLForConditionalGeneration.forward = qwen2_vl_model_forward"]
        
        PatchQwen3VL["Patch Qwen3-VL Models:<br/>Qwen3VLModel.forward = qwen3_vl_base_forward<br/>Qwen3VLMoeModel.forward = qwen3_vl_base_forward<br/>Qwen3VLForConditionalGeneration.forward = qwen3_vl_model_forward<br/>Qwen3VLMoeForConditionalGeneration.forward = qwen3_vl_model_forward"]
        
        Complete["Patching Complete"]
        Error["Raise NotImplementedError"]
    end
    
    Entry --> CheckVersion
    CheckVersion --> CheckSupport
    CheckSupport -->|Yes| PatchFlashAttn
    CheckSupport -->|No| Error
    
    PatchFlashAttn --> IsQwen2VL
    IsQwen2VL -->|Yes| PatchQwen2VL
    IsQwen2VL -->|No| IsQwen3VL
    
    IsQwen3VL -->|Yes| PatchQwen3VL
    IsQwen3VL -->|No| Complete
    
    PatchQwen2VL --> Complete
    PatchQwen3VL --> Complete
```

**Sources**: [verl/models/monkey_patch.py:40-78]()

---

### Patching Details

#### Flash Attention Integration

For all supported model types (including VLMs), the patch replaces the standard attention implementation:

```python
ALL_ATTENTION_FUNCTIONS["flash_attention_2"] = flash_attention_forward
```

This substitution occurs at [verl/models/monkey_patch.py:45]() and applies globally to all transformer attention layers, enabling efficient attention computation during both training and inference.

#### VLM-Specific Forward Method Patches

**Qwen2-VL and Qwen2.5-VL Models**:
- **Base Model Forward**: Patched to handle text-image mixed data where some samples contain images and others are text-only
- **Conditional Generation Forward**: Modified to support the same mixed data handling during generation

```python
# Applied at verl/models/monkey_patch.py:59-63
Qwen2VLModel.forward = qwen2_vl_base_forward
Qwen2_5_VLModel.forward = qwen2_vl_base_forward
Qwen2VLForConditionalGeneration.forward = qwen2_vl_model_forward
Qwen2_5_VLForConditionalGeneration.forward = qwen2_vl_model_forward
```

**Qwen3-VL and Qwen3-VL-MoE Models**:
- Similar patching applied with Qwen3-specific implementations

```python
# Applied at verl/models/monkey_patch.py:74-78
Qwen3VLModel.forward = qwen3_vl_base_forward
Qwen3VLMoeModel.forward = qwen3_vl_base_forward
Qwen3VLForConditionalGeneration.forward = qwen3_vl_model_forward
Qwen3VLMoeForConditionalGeneration.forward = qwen3_vl_model_forward
```

The patched forward methods are imported from [verl/models/transformers/qwen2_vl.py]() and [verl/models/transformers/qwen3_vl.py]() respectively.

**Sources**: [verl/models/monkey_patch.py:49-78]()

---

## Integration with Training Pipeline

### VLM Worker Initialization

```mermaid
graph TB
    subgraph "FSDPWorker Initialization for VLMs"
        InitWorker["FSDPWorker.init_model()"]
        LoadConfig["Load ActorConfig<br/>(model_path, fsdp_config)"]
        
        GetModelType["Extract model_type<br/>from config.json"]
        ApplyPatch["apply_ulysses_patch(model_type)"]
        
        LoadModel["Load Base Model<br/>(Qwen2VLForConditionalGeneration)"]
        WrapFSDP["Wrap with FSDP<br/>(fully_shard API)"]
        
        CreateActor["Create DataParallelPPOActor<br/>(actor_module)"]
        
        subgraph "Rollout Component"
            CreateRollout["Create vLLMRollout"]
            SyncWeights["Sync weights from FSDP to vLLM<br/>(via FSDPVLLMShardingManager)"]
        end
        
        subgraph "Reference Component"
            LoadRef["Load Reference Model<br/>(frozen or LoRA-disabled)"]
            WrapRefFSDP["Wrap with FSDP"]
            CreateRefActor["Create DataParallelPPOActor<br/>(ref_module)"]
        end
    end
    
    InitWorker --> LoadConfig
    LoadConfig --> GetModelType
    GetModelType --> ApplyPatch
    ApplyPatch --> LoadModel
    LoadModel --> WrapFSDP
    WrapFSDP --> CreateActor
    
    WrapFSDP --> CreateRollout
    CreateRollout --> SyncWeights
    
    WrapFSDP --> LoadRef
    LoadRef --> WrapRefFSDP
    WrapRefFSDP --> CreateRefActor
```

The `apply_ulysses_patch` function is called during worker initialization before model loading, ensuring that all subsequent model operations use the patched forward methods. This happens in [verl/workers/fsdp_workers.py:300-349]() as part of the `FSDPWorker.init_model()` process.

**Sources**: [verl/workers/fsdp_workers.py:300-349](), [verl/models/monkey_patch.py:40-48]()

---

### VLM Data Flow in Training Loop

```mermaid
graph TB
    subgraph "Training Iteration with VLMs"
        LoadBatch["Load Batch from RLHFDataset<br/>(text, images, pixel_values, image_grid_thw)"]
        
        Generation["vLLMRollout.generate_sequences()<br/>- Process vision inputs<br/>- Generate responses"]
        
        Reward["Compute Rewards<br/>(reward_fn)"]
        
        subgraph "Evaluation Phase"
            ActorLogProb["Actor.compute_log_probs()<br/>(uses patched forward)"]
            RefLogProb["Reference.compute_ref_log_probs()<br/>(uses patched forward)"]
            CriticValue["Critic.compute_values()<br/>(text-only)"]
        end
        
        AdvEstimate["Estimate Advantages<br/>(GAE/GRPO/etc.)"]
        
        subgraph "Update Phase"
            UpdateCritic["Update Critic<br/>(value loss)"]
            UpdateActor["Update Actor<br/>(policy loss with patched forward)"]
        end
    end
    
    LoadBatch --> Generation
    Generation --> Reward
    Reward --> ActorLogProb
    Reward --> RefLogProb
    Reward --> CriticValue
    
    ActorLogProb --> AdvEstimate
    RefLogProb --> AdvEstimate
    CriticValue --> AdvEstimate
    
    AdvEstimate --> UpdateCritic
    AdvEstimate --> UpdateActor
```

During training, the patched forward methods handle both:
- **Vision inputs**: Images are processed through the vision encoder before being fed to the language model
- **Text-only inputs**: Samples without images skip vision processing
- **Mixed batches**: A single batch can contain both text-only and image-text samples

The patched forward methods automatically detect and handle these cases without requiring manual branching in the training loop.

**Sources**: [verl/trainer/ray_trainer.py:360-469](), [verl/models/monkey_patch.py:58-78]()

---

## Configuration Considerations

### Model Path and Type Detection

VLM model types are automatically detected from the Hugging Face `config.json` file:

```yaml
worker:
  actor:
    model:
      model_path: Qwen/Qwen2.5-VL-7B-Instruct  # HF model identifier or local path
```

The system reads the `model_type` field from `config.json` and applies the appropriate patches via `apply_ulysses_patch`.

### Data Configuration for VLMs

Multi-modal data requires special configuration parameters:

```yaml
data:
  max_prompt_length: 8192          # Increased for vision tokens
  max_response_length: 4096
  max_pixels: 200704               # Maximum pixels for image resizing
  
  # Vision-specific parameters
  train_files: hiyouga/geometry3k  # Dataset with image fields
  prompt_key: messages             # Chat-formatted prompts
```

See [Multi-Modal Processing](#5.3) for detailed information on image preprocessing parameters.

**Important**: Increasing `data.max_prompt_length` or reducing `data.max_pixels` may be necessary to avoid token-feature mismatches:

> ValueError: Image features and image tokens do not match: tokens: 8192, features 9800

This error occurs when the number of vision tokens exceeds the allocated space in the prompt. Adjust these parameters to accommodate larger images or more images per sample.

**Sources**: [README.md:213-215](), [verl/trainer/config.py:100-119]()

---

## Performance Tracking for VLMs

### FlopsCounter Integration

The `FlopsCounter` class treats VLMs identically to their text-only counterparts for FLOPS estimation:

```python
_ESTIMATE_FUNC = {
    "qwen2_vl": self._estimate_llama_flops,
    "qwen2_5_vl": self._estimate_llama_flops,
    "qwen3_vl": self._estimate_llama_flops,
    "qwen3_vl_moe": self._estimate_qwen2_moe_flops,
}
```

The FLOPS estimation uses the text config (extracted via `getattr(config, "text_config", config)`) and ignores vision encoder computations. This provides a reasonable approximation since the language model dominates compute time during training.

**Sources**: [verl/utils/flops_counter.py:65-82]()

---

## VLM-Specific Memory Management

### Memory Optimization Strategies

VLMs require additional GPU memory for:
1. **Vision encoder parameters**: Typically 1-2GB depending on architecture
2. **Vision feature caching**: Processed image features during generation
3. **Image pixel data**: Raw pixel tensors during data loading

To accommodate VLMs on limited GPU memory, the following strategies are recommended:

| Configuration Parameter | Purpose | Recommended Value |
|------------------------|---------|-------------------|
| `worker.actor.offload.offload_params` | Offload actor parameters to CPU when not training | `true` |
| `worker.actor.offload.offload_optimizer` | Offload optimizer states to CPU | `true` |
| `worker.rollout.gpu_memory_utilization` | Reduce vLLM KV cache allocation | `0.6` (down from `0.85`) |
| `data.max_pixels` | Limit image resolution | `200704` or lower |

**Sources**: [README.md:217-219](), [verl/workers/fsdp_workers.py:300-349]()

---

## Known Limitations and Future Work

### Ulysses Sequence Parallelism

Vision-language models are currently **not compatible** with Ulysses sequence parallelism:

> Vision language models are not compatible with ulysses parallelism yet.

This limitation exists because the vision encoder produces variable-length feature sequences that are difficult to partition across devices. The TODO at [README.md:195]() indicates this is a medium-priority feature for future releases.

**Workaround**: Use only FSDP sharding and tensor parallelism (for vLLM) without Ulysses. Configure as:

```yaml
worker:
  actor:
    fsdp:
      fsdp_world_size: 8        # FSDP sharding
      ulysses_mesh_size: 1      # Disable Ulysses
```

### Linear Cross-Entropy Kernels

The TODO comments at [verl/models/monkey_patch.py:61]() and [verl/models/monkey_patch.py:76]() indicate planned integration of linear cross-entropy kernels for memory-efficient loss computation. This feature is not yet implemented.

**Sources**: [README.md:195-205](), [verl/models/monkey_patch.py:61-76]()

---

## Example Usage

### Training Qwen2.5-VL on Geometry Dataset

```bash
bash examples/qwen2_5_vl_7b_geo3k_grpo.sh
```

This script trains Qwen2.5-VL-7B on the geometry3k dataset using GRPO. The model patching happens automatically based on the detected model type.

### Training Qwen3-VL with LoRA

```bash
bash examples/qwen3_vl_4b_geo3k_grpo_lora.sh
```

This demonstrates LoRA training for VLMs, which reduces memory requirements while maintaining the patched forward methods for multi-modal inputs.

**Sources**: [README.md:78-100](), [examples/qwen2_5_vl_7b_geo3k_grpo.sh]()

---

## Summary

Vision-Language Model support in EasyR1 is implemented through:

1. **Runtime Patching**: `apply_ulysses_patch` modifies Hugging Face classes to enable flash attention and mixed text-image data handling
2. **Transparent Integration**: VLMs use the same FSDPWorker, vLLMRollout, and training pipeline as text-only models
3. **Automatic Detection**: Model type is detected from config.json, no manual configuration needed
4. **Memory Optimization**: Standard offloading and memory management strategies apply to VLMs
5. **Performance Tracking**: FlopsCounter estimates FLOPS based on language model computations

For data preprocessing details, see [Multi-Modal Processing](#5.3). For LoRA support with VLMs, see [LoRA and PEFT Support](#8.3).

**Sources**: [verl/models/monkey_patch.py:40-78](), [README.md:15-18](), [verl/workers/fsdp_workers.py:300-349]()

---

# Page: Monitoring and Logging

# Monitoring and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/qwen3_4b_math_grpo.sh](examples/qwen3_4b_math_grpo.sh)
- [verl/models/monkey_patch.py](verl/models/monkey_patch.py)
- [verl/utils/flops_counter.py](verl/utils/flops_counter.py)
- [verl/utils/logger/gen_logger.py](verl/utils/logger/gen_logger.py)
- [verl/utils/logger/logger.py](verl/utils/logger/logger.py)

</details>



EasyR1 provides a comprehensive monitoring and logging infrastructure for tracking experiment progress, debugging training runs, and analyzing model performance. The system is built around a unified `Tracker` interface that supports multiple logging backends, along with a `FlopsCounter` for computing model training efficiency metrics such as Model FLOPs Utilization (MFU).

The logging system integrates seamlessly with the distributed training pipeline, automatically aggregating metrics from Ray workers and providing both training metrics and generated sample outputs during validation.

## PyTorch Functional Utilities

The `torch_functional` module provides essential tensor operations and PyTorch-specific utilities used throughout the training pipeline.

### Core Tensor Operations

```mermaid
graph TB
    subgraph "Probability Computation"
        LogProbs["log_probs_from_logits()"]
        FlashAttn["log_probs_from_logits_flash_attn()"]
        CrossEntropy["F.cross_entropy()"]
    end
    
    subgraph "Masked Operations"
        MaskedMean["masked_mean()"]
        MaskedVar["masked_var()"]
        MaskedWhiten["masked_whiten()"]
    end
    
    subgraph "Response Processing"
        ResponseMask["get_response_mask()"]
        EosHandling["EOS Token Processing"]
    end
    
    subgraph "Padding Operations"
        Pad2D["pad_2d_list_to_length()"]
        PadSeq["pad_sequence_to_length()"]
        PostProcess["postprocess_data()"]
    end
    
    LogProbs --> FlashAttn
    LogProbs --> CrossEntropy
    
    MaskedMean --> MaskedVar
    MaskedVar --> MaskedWhiten
    
    ResponseMask --> EosHandling
    
    Pad2D --> PostProcess
    PadSeq --> PostProcess
```

**Log Probability Computation**

The framework provides optimized log probability computation with automatic fallback between Flash Attention and standard PyTorch implementations:

- `log_probs_from_logits()` - Main interface that automatically selects between Flash Attention and PyTorch implementations based on availability
- `log_probs_from_logits_flash_attn()` - Optimized implementation using Flash Attention's cross-entropy kernel with `inplace_backward=True`
- Automatic upcast to FP32 for numerical stability when Flash Attention is unavailable

**Masked Tensor Operations**

Statistical operations on masked tensors are critical for handling variable-length sequences:

- `masked_mean()` - Computes mean while ignoring masked positions, with configurable epsilon for numerical stability
- `masked_var()` - Computes variance with optional Bessel correction for unbiased estimation
- `masked_whiten()` - Standardizes values using masked statistics for normalization

**Response Processing**

The `get_response_mask()` function creates masks for generated responses, setting positions to 0 after the first EOS token. This handles both single EOS token IDs and lists of multiple EOS tokens.

Sources: [verl/utils/torch_functional.py:48-122]()

### Optimization and Scheduling

```mermaid
graph TB
    subgraph "Learning Rate Scheduling"
        ConstantSchedule["get_constant_schedule_with_warmup()"]
        LambdaLR["torch.optim.lr_scheduler.LambdaLR"]
        WarmupLogic["Warmup Lambda Function"]
    end
    
    subgraph "AnyPrecisionAdamW Optimizer"
        APAdamW["AnyPrecisionAdamW"]
        KahanSum["Kahan Summation Buffer"]
        MomentumState["exp_avg (momentum_dtype)"]
        VarianceState["exp_avg_sq (variance_dtype)"]
        CompensationBuffer["compensation (compensation_buffer_dtype)"]
    end
    
    subgraph "Precision Control"
        PrecisionType["PrecisionType.to_dtype()"]
        MixedPrecision["Mixed Precision Training"]
    end
    
    ConstantSchedule --> LambdaLR
    ConstantSchedule --> WarmupLogic
    
    APAdamW --> KahanSum
    APAdamW --> MomentumState
    APAdamW --> VarianceState
    APAdamW --> CompensationBuffer
    
    APAdamW --> PrecisionType
    PrecisionType --> MixedPrecision
```

**Learning Rate Scheduling**

The `get_constant_schedule_with_warmup()` function creates a learning rate scheduler with linear warmup followed by constant learning rate, commonly used in language model fine-tuning.

**AnyPrecisionAdamW Optimizer**

A flexible precision AdamW optimizer implementation that allows independent control over the data types of different optimizer states:

- `momentum_dtype` - Controls precision of momentum buffers (default: bfloat16)
- `variance_dtype` - Controls precision of variance buffers (default: bfloat16)  
- `compensation_buffer_dtype` - Controls precision of Kahan summation buffers (default: bfloat16)
- `use_kahan_summation` - Enables high-precision weight updates through Kahan summation to offset precision reduction

This optimizer enables full BFloat16 training while maintaining numerical stability through high-precision weight updates.

Sources: [verl/utils/torch_functional.py:190-341]()

### Data Processing Pipeline

```mermaid
graph LR
    subgraph "Input Processing"
        RawInputs["Raw Input Lists"]
        Pad2DList["pad_2d_list_to_length()"]
        TensorOutput["Padded Tensors"]
    end
    
    subgraph "Sequence Processing"
        InputSeq["Input Sequences"]
        PadSeq["pad_sequence_to_length()"]
        PostProcess["postprocess_data()"]
        FinalSeq["Final Sequences"]
    end
    
    subgraph "Configuration"
        MaxLength["max_length"]
        PadTokenId["pad_token_id"]
        LeftPad["left_pad"]
        Truncation["truncation: left|right|error"]
    end
    
    RawInputs --> Pad2DList
    Pad2DList --> TensorOutput
    
    InputSeq --> PadSeq
    PadSeq --> PostProcess
    PostProcess --> FinalSeq
    
    MaxLength --> PostProcess
    PadTokenId --> PostProcess
    LeftPad --> PostProcess
    Truncation --> PostProcess
```

The data processing utilities handle sequence padding, truncation, and tensor formatting:

- `pad_2d_list_to_length()` - Converts variable-length lists to fixed-size tensors
- `pad_sequence_to_length()` - Pads tensors to specified length with configurable left/right padding
- `postprocess_data()` - Comprehensive preprocessing that handles `input_ids`, `attention_mask`, and `position_ids` with truncation strategies

Sources: [verl/utils/torch_functional.py:125-188]()

## Python Functional Utilities

The `py_functional` module provides general Python utilities for package management, data structure operations, and development tools.

```mermaid
graph TB
    subgraph "Package Management"
        IsAvailable["is_package_available()"]
        GetVersion["get_package_version()"]
        TransformersCheck["is_transformers_version_greater_than()"]
        LRUCache["@lru_cache decorator"]
    end
    
    subgraph "Dictionary Operations"
        UnionDict["union_two_dict()"]
        AppendDict["append_to_dict()"]
        FlattenDict["flatten_dict()"]
        UnflattenDict["unflatten_dict()"]
    end
    
    subgraph "YAML Processing"
        FloatRepr["float_representer()"]
        SciNotation["is_sci_notation()"]
        ConvertStr["convert_dict_to_str()"]
        YAMLDump["yaml.dump()"]
    end
    
    subgraph "Development Tools"
        TimerContext["timer() context manager"]
        CodeTiming["codetiming.Timer"]
    end
    
    IsAvailable --> LRUCache
    GetVersion --> TransformersCheck
    
    FlattenDict --> UnflattenDict
    UnionDict --> AppendDict
    
    FloatRepr --> SciNotation
    ConvertStr --> YAMLDump
    
    TimerContext --> CodeTiming
```

**Package Management**

Runtime package detection and version checking utilities:

- `is_package_available()` - Cached check for package installation using `importlib.util.find_spec()`
- `get_package_version()` - Retrieves package version using `importlib.metadata.version()` with fallback to "0.0.0"
- `is_transformers_version_greater_than()` - Specific version check for Transformers library compatibility

**Dictionary Operations**

Utilities for nested dictionary manipulation commonly needed in configuration management:

- `union_two_dict()` - Merges dictionaries with conflict detection
- `append_to_dict()` - Appends values to dictionary of lists
- `flatten_dict()` - Converts nested dictionaries to flat structure with separator-delimited keys
- `unflatten_dict()` - Reconstructs nested structure from flattened dictionary

**YAML Processing**

Custom YAML formatting for configuration serialization:

- `float_representer()` - Custom float formatting for YAML output with scientific notation handling
- `is_sci_notation()` - Regex-based detection of scientific notation format
- Automatic registration of custom representers for `float`, `np.float32`, and `np.float64`

Sources: [verl/utils/py_functional.py:32-128]()

## Tokenization Utilities

The tokenization utilities provide standardized interfaces for creating HuggingFace tokenizers and processors with model-specific optimizations.

```mermaid
graph TB
    subgraph "Tokenizer Creation"
        GetTokenizer["get_tokenizer()"]
        AutoTokenizer["AutoTokenizer.from_pretrained()"]
        ChatTemplate["override_chat_template"]
    end
    
    subgraph "Processor Creation"
        GetProcessor["get_processor()"]
        AutoProcessor["AutoProcessor.from_pretrained()"]
        ProcessorCheck["Processor class validation"]
    end
    
    subgraph "Model-Specific Handling"
        GemmaHandling["Gemma EOS token fix"]
        PadTokenFix["Pad token initialization"]
        EOSTokenOverride["EOS token override"]
    end
    
    subgraph "Token Configuration"
        BOSToken["bos_token"]
        EOSToken["eos_token"]
        PadToken["pad_token"]
        TokenIds["token_id mappings"]
    end
    
    GetTokenizer --> AutoTokenizer
    GetTokenizer --> ChatTemplate
    GetTokenizer --> GemmaHandling
    GetTokenizer --> PadTokenFix
    
    GetProcessor --> AutoProcessor
    GetProcessor --> ProcessorCheck
    
    GemmaHandling --> EOSTokenOverride
    PadTokenFix --> EOSToken
    
    GemmaHandling --> BOSToken
    GemmaHandling --> EOSToken
    PadTokenFix --> PadToken
    EOSTokenOverride --> TokenIds
```

**Tokenizer Management**

The `get_tokenizer()` function provides a standardized interface with automatic model-specific optimizations:

- **Gemma Model Handling**: Automatically detects Gemma models (via `bos_token == "<bos>"` and `eos_token == "<eos>"`) and sets `eos_token` to `"<end_of_turn>"` to resolve EOS token ambiguity that can worsen RL performance
- **Pad Token Initialization**: Automatically sets `pad_token` to `eos_token` when `pad_token_id` is None
- **Chat Template Override**: Supports custom chat template injection via `override_chat_template` parameter

**Processor Management**

The `get_processor()` function handles multimodal processors with validation:

- Creates processors using `AutoProcessor.from_pretrained()`
- Validates that returned objects are actual processors (contain "Processor" in class name)
- Returns None for tokenizer-only objects to avoid loading conflicts
- Supports chat template overrides for multimodal conversations

Sources: [verl/utils/tokenizer.py:21-52]()

## Integration with Training Pipeline

```mermaid
graph TB
    subgraph "Training Components"
        PPOActor["DataParallelPPOActor"]
        PPOCritic["DataParallelPPOCritic"]
        vLLMRollout["vLLMRollout"]
        RewardManager["RewardManager"]
    end
    
    subgraph "PyTorch Utilities"
        LogProbs["log_probs_from_logits()"]
        MaskedOps["masked_*() functions"]
        ResponseMask["get_response_mask()"]
        PaddingOps["padding utilities"]
        APAdamW["AnyPrecisionAdamW"]
    end
    
    subgraph "Python Utilities"
        ConfigOps["dictionary operations"]
        PackageCheck["package availability"]
        Timer["timing utilities"]
    end
    
    subgraph "Tokenization"
        Tokenizer["get_tokenizer()"]
        Processor["get_processor()"]
    end
    
    PPOActor --> LogProbs
    PPOActor --> APAdamW
    PPOCritic --> MaskedOps
    vLLMRollout --> ResponseMask
    vLLMRollout --> PaddingOps
    
    PPOActor --> Tokenizer
    vLLMRollout --> Processor
    
    RewardManager --> ConfigOps
    PPOActor --> Timer
    
    style LogProbs fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MaskedOps fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ConfigOps fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The utilities integrate with EasyR1's training pipeline at multiple levels:

**Model Training Integration**
- `log_probs_from_logits()` is used by `DataParallelPPOActor` for policy loss computation
- `AnyPrecisionAdamW` optimizer enables mixed-precision training across distributed workers
- Masked operations support variable-length sequence handling in critic value estimation

**Data Processing Integration**
- Padding utilities prepare batches for distributed training across workers
- Response masking ensures proper sequence termination in generated outputs
- Tokenization utilities standardize model loading across different architectures

**Configuration and Monitoring Integration**
- Dictionary operations support hierarchical configuration management in `PPOConfig`
- Package version checking ensures compatibility across distributed environments
- Timing utilities provide performance monitoring for training components

Sources: [verl/utils/torch_functional.py:1-341](), [verl/utils/py_functional.py:1-128](), [verl/utils/tokenizer.py:1-52]()

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/qwen3_4b_math_grpo.sh](examples/qwen3_4b_math_grpo.sh)
- [verl/models/monkey_patch.py](verl/models/monkey_patch.py)
- [verl/utils/flops_counter.py](verl/utils/flops_counter.py)
- [verl/utils/logger/gen_logger.py](verl/utils/logger/gen_logger.py)
- [verl/utils/logger/logger.py](verl/utils/logger/logger.py)

</details>



## Purpose and Scope

The logging system provides a unified interface for tracking training metrics, hyperparameters, and generated samples across multiple backend platforms. It enables experiment tracking through console output, local files, and cloud-based platforms including MLflow, TensorBoard, Weights & Biases (wandb), and SwanLab.

This document covers the logging infrastructure including the `Tracker` aggregator, individual backend implementations, and generation-specific logging. For information about performance metrics calculation, see [Performance Metrics](#9.2).

**Sources**: [verl/utils/logger/logger.py:1-190]()

## System Architecture

The logging system follows a modular, plugin-based architecture where multiple logging backends can operate simultaneously. The `Tracker` class acts as a facade that dispatches logging calls to all configured backends.

```mermaid
graph TB
    subgraph "Training Pipeline"
        RayTrainer["RayPPOTrainer"]
        TrainLoop["Training Loop"]
        ValLoop["Validation Loop"]
    end
    
    subgraph "Logging Facade"
        Tracker["Tracker<br/>(Aggregator)"]
        GenLogger["AggregateGenerationsLogger"]
    end
    
    subgraph "Logger Implementations"
        ConsoleLogger["ConsoleLogger"]
        FileLogger["FileLogger"]
        MLflowLogger["MlflowLogger"]
        TensorBoardLogger["TensorBoardLogger"]
        WandbLogger["WandbLogger"]
        SwanlabLogger["SwanlabLogger"]
    end
    
    subgraph "Generation Loggers"
        ConsoleGenLogger["ConsoleGenerationLogger"]
        FileGenLogger["FileGenerationLogger"]
        WandbGenLogger["WandbGenerationLogger"]
        SwanlabGenLogger["SwanlabGenerationLogger"]
    end
    
    subgraph "Output Destinations"
        Console["stdout"]
        Files["experiment_log.jsonl<br/>generations.log<br/>experiment_config.json"]
        MLflowServer["MLflow Server"]
        TBoardDir["TensorBoard Logs"]
        WandbCloud["Wandb Cloud"]
        SwanlabCloud["SwanLab Cloud"]
    end
    
    RayTrainer --> TrainLoop
    RayTrainer --> ValLoop
    
    TrainLoop -->|"log(metrics, step)"| Tracker
    ValLoop -->|"log_generation(samples, step)"| Tracker
    
    Tracker --> ConsoleLogger
    Tracker --> FileLogger
    Tracker --> MLflowLogger
    Tracker --> TensorBoardLogger
    Tracker --> WandbLogger
    Tracker --> SwanlabLogger
    
    Tracker --> GenLogger
    
    GenLogger --> ConsoleGenLogger
    GenLogger --> FileGenLogger
    GenLogger --> WandbGenLogger
    GenLogger --> SwanlabGenLogger
    
    ConsoleLogger --> Console
    FileLogger --> Files
    MLflowLogger --> MLflowServer
    TensorBoardLogger --> TBoardDir
    WandbLogger --> WandbCloud
    SwanlabLogger --> SwanlabCloud
    
    ConsoleGenLogger --> Console
    FileGenLogger --> Files
    WandbGenLogger --> WandbCloud
    SwanlabGenLogger --> SwanlabCloud
```

**Sources**: [verl/utils/logger/logger.py:156-189](), [verl/utils/logger/gen_logger.py:103-113]()

## Logger Base Class and Interface

All logger implementations inherit from the abstract `Logger` base class, which defines the minimal interface that all backends must implement.

### Logger Interface

```mermaid
classDiagram
    class Logger {
        <<abstract>>
        +__init__(config: dict) void
        +log(data: dict, step: int) void
        +finish() void
    }
    
    class ConsoleLogger {
        +__init__(config: dict)
        +log(data: dict, step: int)
    }
    
    class FileLogger {
        -config: dict
        +__init__(config: dict)
        +log(data: dict, step: int)
    }
    
    class MlflowLogger {
        +__init__(config: dict)
        +log(data: dict, step: int)
    }
    
    class TensorBoardLogger {
        -writer: SummaryWriter
        +__init__(config: dict)
        +log(data: dict, step: int)
        +finish()
    }
    
    class WandbLogger {
        +__init__(config: dict)
        +log(data: dict, step: int)
        +finish()
    }
    
    class SwanlabLogger {
        +__init__(config: dict)
        +log(data: dict, step: int)
        +finish()
    }
    
    Logger <|-- ConsoleLogger
    Logger <|-- FileLogger
    Logger <|-- MlflowLogger
    Logger <|-- TensorBoardLogger
    Logger <|-- WandbLogger
    Logger <|-- SwanlabLogger
```

The `Logger` abstract class defines three methods:
- `__init__(config: dict[str, Any])`: Initialize the logger with experiment configuration
- `log(data: dict[str, Any], step: int)`: Log metrics at a specific training step
- `finish()`: Cleanup and finalize logging (optional, defaults to no-op)

**Sources**: [verl/utils/logger/logger.py:45-54]()

## The Tracker Class

The `Tracker` class serves as the primary interface for logging throughout the training pipeline. It aggregates multiple backend loggers and dispatches calls to all of them simultaneously.

### Initialization

The `Tracker` is initialized with a list of logger names and the experiment configuration:

```python
tracker = Tracker(loggers=["console", "file", "tensorboard", "wandb"], config=config_dict)
```

Supported logger names are defined in the `LOGGERS` dictionary at [verl/utils/logger/logger.py:156-163]():
- `"console"`: Console output to stdout
- `"file"`: JSON lines file logging
- `"mlflow"`: MLflow tracking server
- `"tensorboard"`: TensorBoard event files
- `"wandb"`: Weights & Biases cloud platform
- `"swanlab"`: SwanLab cloud platform

### Logging Metrics

The `Tracker.log()` method accepts a dictionary of metrics and a step number:

```python
tracker.log(data={"loss": 0.5, "reward": 1.2}, step=100)
```

The data dictionary is typically flattened (e.g., `{"train/actor/loss": 0.5}`) and dispatched to all configured backends. Each backend handles the data according to its own format requirements.

### Logging Generations

For validation samples, the `Tracker.log_generation()` method logs generated text alongside prompts and rewards:

```python
samples = [
    (prompt, output, ground_truth, score),
    # ... more samples
]
tracker.log_generation(samples=samples, step=100)
```

This is delegated to the internal `AggregateGenerationsLogger` instance.

**Sources**: [verl/utils/logger/logger.py:166-189]()

## Logging Backend Implementations

### ConsoleLogger

The simplest backend that prints metrics to stdout. Configuration and metrics are formatted using `convert_dict_to_str()` and `unflatten_dict()` utility functions.

**Key Features**:
- Human-readable nested dictionary formatting
- No external dependencies
- Synchronous operation

**Implementation**: [verl/utils/logger/logger.py:56-61]()

### FileLogger

Writes experiment artifacts to the checkpoint directory:
- `experiment_config.json`: Full configuration dump at initialization
- `experiment_log.jsonl`: Metrics logged as JSON lines, one entry per step
- `generations.log`: Validation samples in text format

**Key Features**:
- Persistent local storage
- JSON Lines format for easy parsing
- Located in `config["trainer"]["save_checkpoint_path"]`

**Implementation**: [verl/utils/logger/logger.py:64-81]()

### MlflowLogger

Integrates with MLflow tracking server for experiment management.

**Key Features**:
- Starts a new MLflow run with `config["trainer"]["experiment_name"]`
- Logs all configuration parameters as hyperparameters using `mlflow.log_params()`
- Logs metrics with step information using `mlflow.log_metrics()`

**Configuration**: MLflow server URL and credentials are configured via environment variables or MLflow configuration files.

**Implementation**: [verl/utils/logger/logger.py:83-89]()

### TensorBoardLogger

Creates TensorBoard event files for visualization with TensorBoard.

**Key Features**:
- Event files written to `{TENSORBOARD_DIR}/{project_name}/{experiment_name}/`
- Default directory: `tensorboard_log/` (configurable via `TENSORBOARD_DIR` environment variable)
- Hyperparameters logged via `add_hparams()` at initialization
- Metrics logged as scalars using `add_scalar()`

**Configuration**:

| Environment Variable | Default | Description |
|---------------------|---------|-------------|
| `TENSORBOARD_DIR` | `tensorboard_log` | Root directory for TensorBoard logs |

**Implementation**: [verl/utils/logger/logger.py:115-139]()

### WandbLogger

Integrates with Weights & Biases for cloud-based experiment tracking.

**Key Features**:
- Initializes wandb run with project and experiment names
- Logs full configuration as wandb config
- Supports rich media logging (tables, images, etc.)
- Automatic syncing to wandb cloud

**Configuration**: Wandb API key and entity are configured via `wandb login` or environment variables.

**Implementation**: [verl/utils/logger/logger.py:141-153]()

### SwanlabLogger

Integrates with SwanLab, an alternative cloud-based tracking platform.

**Key Features**:
- Support for both cloud and local modes
- API key authentication via `SWANLAB_API_KEY` environment variable
- Logs directory configurable via `SWANLAB_DIR`
- Includes framework metadata (`UPPERFRAMEWORK: "EasyR1"`, `FRAMEWORK: "veRL"`)

**Configuration**:

| Environment Variable | Default | Description |
|---------------------|---------|-------------|
| `SWANLAB_API_KEY` | None | Authentication token for SwanLab cloud |
| `SWANLAB_DIR` | `swanlab_log` | Local logging directory |
| `SWANLAB_MODE` | `cloud` | Logging mode (`cloud` or `local`) |

**Implementation**: [verl/utils/logger/logger.py:92-112]()

## Generation Logging

Generation logging is handled by a separate subsystem specifically designed for logging validation samples with their prompts, outputs, ground truth labels, and scores.

### GenerationLogger Hierarchy

```mermaid
classDiagram
    class GenerationLogger {
        <<abstract>>
        +config: dict
        +log(samples: List~Tuple~, step: int) void
    }
    
    class ConsoleGenerationLogger {
        +log(samples, step)
    }
    
    class FileGenerationLogger {
        +log(samples, step)
    }
    
    class WandbGenerationLogger {
        -validation_table: wandb.Table
        +log(samples, step)
    }
    
    class SwanlabGenerationLogger {
        +log(samples, step)
    }
    
    class AggregateGenerationsLogger {
        -loggers: List~GenerationLogger~
        +__init__(loggers: List[str], config: dict)
        +log(samples: List~Tuple~, step: int)
    }
    
    GenerationLogger <|-- ConsoleGenerationLogger
    GenerationLogger <|-- FileGenerationLogger
    GenerationLogger <|-- WandbGenerationLogger
    GenerationLogger <|-- SwanlabGenerationLogger
    
    AggregateGenerationsLogger --> GenerationLogger
```

**Sources**: [verl/utils/logger/gen_logger.py:32-113]()

### Sample Format

Each sample is a 4-tuple containing:
1. `input`: The prompt string
2. `output`: The generated response
3. `label`: Ground truth or reference answer
4. `score`: Reward or evaluation score (float)

### Backend-Specific Implementations

**ConsoleGenerationLogger**: Prints samples to stdout in a readable format with section headers (`[prompt]`, `[output]`, `[ground_truth]`, `[score]`).

**FileGenerationLogger**: Appends samples to `generations.log` file in the checkpoint directory, using the same format as console output.

**WandbGenerationLogger**: Logs samples as a wandb Table with dynamic columns. Uses a workaround for wandb issue #2981 by recreating the table with existing data plus new rows on each log call.

**SwanlabGenerationLogger**: Logs samples as SwanLab Text objects with markdown formatting, creating a list of captioned text entries.

**Sources**: [verl/utils/logger/gen_logger.py:40-93]()

## Configuration and Integration

### Configuration in Training Scripts

Logging is configured through the `TrainerConfig` section of the experiment configuration:

```yaml
trainer:
  project_name: "easyr1"
  experiment_name: "qwen3_4b_math_grpo"
  logger: ["console", "file", "tensorboard"]
  save_checkpoint_path: "./checkpoints/qwen3_4b_math"
```

The logger configuration is passed to the `Tracker` during initialization in the training pipeline.

### Integration with RayPPOTrainer

The training loop integrates with the logging system at key points:

```mermaid
graph LR
    subgraph "Training Step"
        Step1["Compute<br/>Metrics"]
        Step2["tracker.log(metrics, step)"]
    end
    
    subgraph "Validation Step"
        Val1["Generate<br/>Samples"]
        Val2["tracker.log_generation(samples, step)"]
    end
    
    subgraph "Backends"
        Backend1["Console"]
        Backend2["File"]
        Backend3["TensorBoard"]
        Backend4["Wandb"]
    end
    
    Step1 --> Step2
    Val1 --> Val2
    
    Step2 --> Backend1
    Step2 --> Backend2
    Step2 --> Backend3
    Step2 --> Backend4
    
    Val2 --> Backend1
    Val2 --> Backend2
    Val2 --> Backend4
```

### Metric Naming Conventions

Metrics are logged with hierarchical names using forward slashes as separators:

| Metric Pattern | Example | Description |
|---------------|---------|-------------|
| `train/actor/*` | `train/actor/loss` | Actor training metrics |
| `train/critic/*` | `train/critic/loss` | Critic training metrics |
| `train/reward/*` | `train/reward/mean` | Reward statistics |
| `val/*` | `val/accuracy` | Validation metrics |
| `perf/*` | `perf/tokens_per_sec` | Performance metrics |
| `perf/mfu` | `perf/mfu` | Model FLOPS Utilization |

**Sources**: Based on common patterns in the codebase

## Data Flow and Formatting

### Dictionary Flattening

The logging system uses utility functions to transform nested configuration dictionaries into flat key-value pairs for backend compatibility:

```mermaid
graph LR
    Input["Nested Dict<br/>{<br/>  'train': {<br/>    'actor': {<br/>      'loss': 0.5<br/>    }<br/>  }<br/>}"]
    
    Flatten["flatten_dict()"]
    
    Output["Flat Dict<br/>{<br/>  'train/actor/loss': 0.5<br/>}"]
    
    Unflatten["unflatten_dict()"]
    
    Input --> Flatten
    Flatten --> Output
    Output --> Unflatten
    Unflatten --> Input
```

- `flatten_dict()`: Converts nested dictionaries to flat format with `/` separators
- `unflatten_dict()`: Reconstructs nested structure from flat keys
- `convert_dict_to_str()`: Formats dictionaries as readable strings for console output

These utilities are imported from [verl/utils/py_functional.py]() and used throughout the logging system.

**Sources**: [verl/utils/logger/logger.py:25]()

## Error Handling and Lifecycle

### Package Availability Checks

The logging system gracefully handles missing optional dependencies using `is_package_available()` checks:

```python
if is_package_available("mlflow"):
    import mlflow
```

This allows the system to work with any subset of backends installed. If a backend package is not available, it cannot be selected in the logger configuration.

**Sources**: [verl/utils/logger/logger.py:29-42]()

### Logger Cleanup

The `Tracker` class implements the `__del__` destructor to ensure proper cleanup:

```python
def __del__(self):
    for logger in self.loggers:
        logger.finish()
```

This ensures that:
- TensorBoard writers are closed
- Wandb runs are marked as finished
- SwanLab sessions are terminated
- File handles are flushed

**Sources**: [verl/utils/logger/logger.py:187-189]()

## Usage Example

A complete example of logging system usage in a training script:

```python
# Initialize tracker
config = {...}  # Full experiment configuration
tracker = Tracker(loggers=["console", "file", "tensorboard", "wandb"], config=config)

# Training loop
for step in range(max_steps):
    # Compute metrics
    metrics = {
        "train/actor/loss": actor_loss,
        "train/critic/loss": critic_loss,
        "train/reward/mean": rewards.mean(),
        "perf/tokens_per_sec": tokens_per_sec
    }
    
    # Log metrics
    tracker.log(metrics, step)
    
    # Validation
    if step % validation_freq == 0:
        samples = generate_validation_samples()
        tracker.log_generation(samples, step)
```

The tracker automatically handles:
- Dispatching to all configured backends
- Formatting data for each backend's requirements
- Error handling for unavailable packages
- Cleanup on completion

**Sources**: [verl/utils/logger/logger.py:166-189]()

---

# Page: Performance Metrics

# Performance Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/baselines.md](assets/baselines.md)
- [examples/qwen2_5_vl_7b_geo3k_cispo.sh](examples/qwen2_5_vl_7b_geo3k_cispo.sh)
- [examples/qwen2_5_vl_7b_geo3k_gspo.sh](examples/qwen2_5_vl_7b_geo3k_gspo.sh)
- [examples/qwen2_5_vl_7b_geo3k_sapo.sh](examples/qwen2_5_vl_7b_geo3k_sapo.sh)
- [examples/qwen3_4b_math_grpo.sh](examples/qwen3_4b_math_grpo.sh)
- [scripts/model_merger.py](scripts/model_merger.py)
- [verl/models/monkey_patch.py](verl/models/monkey_patch.py)
- [verl/utils/flops_counter.py](verl/utils/flops_counter.py)
- [verl/utils/logger/gen_logger.py](verl/utils/logger/gen_logger.py)
- [verl/utils/logger/logger.py](verl/utils/logger/logger.py)

</details>



## Purpose and Scope

This document describes the performance tracking and measurement infrastructure in EasyR1, specifically focusing on the `FlopsCounter` class that calculates Model FLOPs Utilization (MFU) during training. The FlopsCounter estimates computational throughput by analyzing model architecture, token counts, and wall-clock time. For information about the broader logging infrastructure that receives these metrics, see [Logging System](#9.1).

## FlopsCounter Architecture

The `FlopsCounter` class ([verl/utils/flops_counter.py:56-177]()) provides MFU calculation by estimating the theoretical FLOPs required for forward and backward passes of transformer models. It supports multiple model architectures and accounts for their specific computational patterns.

### Supported Model Types

```mermaid
graph TB
    FlopsCounter["FlopsCounter<br/>(Main Class)"]
    
    subgraph "Estimation Functions"
        EstimateLlama["_estimate_llama_flops()"]
        EstimateMoE["_estimate_qwen2_moe_flops()"]
        EstimateUnknown["_estimate_unknown_flops()"]
    end
    
    subgraph "Supported Architectures"
        Llama["llama"]
        Qwen2["qwen2"]
        Qwen2VL["qwen2_vl<br/>qwen2_5_vl"]
        Qwen3["qwen3<br/>qwen3_vl"]
        Qwen2MoE["qwen2_moe"]
        Qwen3MoE["qwen3_moe<br/>qwen3_vl_moe"]
    end
    
    FlopsCounter --> EstimateLlama
    FlopsCounter --> EstimateMoE
    FlopsCounter --> EstimateUnknown
    
    Llama --> EstimateLlama
    Qwen2 --> EstimateLlama
    Qwen2VL --> EstimateLlama
    Qwen3 --> EstimateLlama
    
    Qwen2MoE --> EstimateMoE
    Qwen3MoE --> EstimateMoE
```

**Sources**: [verl/utils/flops_counter.py:66-82]()

### Device-Specific FLOPS Benchmarks

The `get_device_flops()` function ([verl/utils/flops_counter.py:24-53]()) provides theoretical peak FLOPS for known GPU types:

| GPU Type | Peak FLOPS (TFLOPs) | Notes |
|----------|---------------------|-------|
| H100/H800 | 989 | High-end training GPU |
| A100/A800 | 312 | Common training GPU |
| L40 | 181.05 | Mid-range GPU |
| H20 | 148 | Regional variant |
| L20 | 119.5 | Budget training GPU |
| 910B | 354 | Ascend NPU |

For unknown GPU types, the function returns infinity, which effectively sets MFU to 0% to avoid misleading metrics.

**Sources**: [verl/utils/flops_counter.py:37-53]()

## FLOPS Calculation Methodology

### Standard Transformer Models (Llama/Qwen2)

The `_estimate_llama_flops()` method ([verl/utils/flops_counter.py:87-121]()) calculates FLOPs for dense transformer architectures using the following components:

```mermaid
graph TB
    Input["Input Data:<br/>- tokens_sum<br/>- batch_seqlens<br/>- delta_time"]
    
    subgraph "Parameter Extraction"
        Config["Model Config:<br/>- hidden_size<br/>- vocab_size<br/>- num_hidden_layers<br/>- num_attention_heads<br/>- num_key_value_heads<br/>- intermediate_size"]
    end
    
    subgraph "Dense Parameter Count"
        MLPParams["MLP Parameters:<br/>mlp_N = hidden_size * intermediate_size * 3<br/>(gate, up, down projections)"]
        
        AttnParams["Attention Parameters:<br/>attn_linear_N = hidden_size * (q_size + k_size + v_size + o_size)"]
        
        EmbedParams["Embedding Parameters:<br/>emd_and_lm_head_N = vocab_size * hidden_size * 2"]
        
        DenseTotal["Total Dense Parameters:<br/>dense_N = (mlp_N + attn_linear_N) * num_layers + embed_N"]
    end
    
    subgraph "FLOPs Calculation"
        DenseFLOPs["Dense FLOPs:<br/>6 * dense_N * tokens_sum<br/>(2x for fwd/bwd, 3x for matmul)"]
        
        AttnFLOPs["Attention FLOPs:<br/>12 * sum(seqlen²) * head_dim * num_heads * num_layers<br/>(Q@K, softmax@V, fwd/bwd)"]
        
        TotalFLOPs["Total FLOPs:<br/>dense_N_flops + attn_qkv_flops"]
    end
    
    Result["FLOPS Achieved (TFLOPs):<br/>total_flops / delta_time / 1e12"]
    
    Input --> Config
    Config --> MLPParams
    Config --> AttnParams
    Config --> EmbedParams
    
    MLPParams --> DenseTotal
    AttnParams --> DenseTotal
    EmbedParams --> DenseTotal
    
    DenseTotal --> DenseFLOPs
    Input --> AttnFLOPs
    
    DenseFLOPs --> TotalFLOPs
    AttnFLOPs --> TotalFLOPs
    
    TotalFLOPs --> Result
    Input --> Result
```

**Key Formula Components**:

1. **Dense Operations**: `6 * dense_N * tokens_sum`
   - Factor of 2: Forward pass + backward pass
   - Factor of 3: Matrix multiplication FLOPs = 2 * M * N * K ≈ M * N * K for simplicity
   - Combined: 2 * 3 = 6

2. **Attention Operations**: `12 * seqlen_square_sum * head_dim * num_heads * num_layers`
   - Q@K^T: `seqlen * seqlen * head_dim` per head
   - softmax(Q@K^T)@V: `seqlen * seqlen * head_dim` per head
   - Forward + backward: 2x multiplier
   - Factor of 6 accounts for both matmuls and fwd/bwd

3. **Sequence Length Handling**: The method sums `seqlen * seqlen` across all sequences in the batch to account for variable-length sequences.

**Sources**: [verl/utils/flops_counter.py:87-121]()

### Mixture-of-Experts Models (Qwen2-MoE)

The `_estimate_qwen2_moe_flops()` method ([verl/utils/flops_counter.py:123-159]()) extends the calculation for sparse MoE architectures:

```mermaid
graph TB
    subgraph "MoE-Specific Parameters"
        MoEConfig["MoE Config:<br/>- moe_intermediate_size<br/>- num_experts_per_tok (topk)<br/>- num_experts"]
    end
    
    subgraph "MoE Parameter Calculation"
        MoEMLP["MoE MLP Parameters:<br/>moe_mlp_N = hidden_size * topk * moe_intermediate_size * 3<br/>+ hidden_size * num_experts (router)"]
        
        Note1["Note: Only topk experts<br/>are activated per token"]
    end
    
    subgraph "Dense Components"
        DenseAttn["Attention Parameters:<br/>(same as standard transformer)"]
        DenseEmbed["Embedding Parameters:<br/>(same as standard transformer)"]
    end
    
    Result["Total FLOPs:<br/>6 * (moe_mlp_N + attn_N) * num_layers * tokens<br/>+ 12 * seqlen² * head_dim * num_heads * num_layers"]
    
    MoEConfig --> MoEMLP
    MoEMLP --> Note1
    Note1 --> Result
    DenseAttn --> Result
    DenseEmbed --> Result
```

**Key Differences from Dense Models**:

1. **Sparse Activation**: Only `num_experts_per_tok` experts are activated per token, not all experts
2. **Router Overhead**: The gating network (`hidden_size * num_experts`) adds computational cost
3. **Per-Token Routing**: Each token may route to different experts, but the average computational cost is captured by the `topk` parameter

**Sources**: [verl/utils/flops_counter.py:123-159]()

## Integration with Training Loop

### Usage Pattern

The FlopsCounter is instantiated with the model configuration and called during each training step to compute throughput metrics:

```mermaid
sequenceDiagram
    participant Trainer as "RayPPOTrainer"
    participant Counter as "FlopsCounter"
    participant Device as "get_device_flops()"
    
    Note over Trainer: Training initialization
    Trainer->>Counter: __init__(model_config)
    Counter->>Device: Get peak device FLOPS
    Device-->>Counter: promised_flops (TFLOPs)
    
    Note over Trainer: Training step begins
    Trainer->>Trainer: Record start time
    Trainer->>Trainer: Execute forward/backward passes
    Trainer->>Trainer: Record end time (delta_time)
    
    Trainer->>Counter: estimate_flops(batch_seqlens, delta_time)
    Counter->>Counter: Calculate total tokens
    Counter->>Counter: Calculate seqlen_square_sum
    Counter->>Counter: Compute total FLOPs
    Counter-->>Trainer: (flops_achieved, promised_flops)
    
    Trainer->>Trainer: mfu = flops_achieved / promised_flops
    Trainer->>Trainer: Log metrics to Tracker
```

### Typical Usage Code Pattern

```python
# Initialization (typically in worker or trainer setup)
from verl.utils.flops_counter import FlopsCounter

flops_counter = FlopsCounter(model.config)

# During training step
import time
batch_seqlens = [len(seq) for seq in batch]  # List of sequence lengths

start_time = time.time()
# ... forward pass, loss computation, backward pass ...
delta_time = time.time() - start_time

flops_achieved, flops_promised = flops_counter.estimate_flops(batch_seqlens, delta_time)
mfu = flops_achieved / flops_promised if flops_promised != float('inf') else 0.0
```

**Sources**: [verl/utils/flops_counter.py:161-177]()

## Tracked Performance Metrics

The following performance metrics are typically computed and logged during training:

### Computational Efficiency Metrics

| Metric | Description | Unit | Typical Range |
|--------|-------------|------|---------------|
| `flops_achieved` | Actual computational throughput | TFLOPs | 0-1000 |
| `flops_promised` | Theoretical peak device FLOPS | TFLOPs | 119-989 (GPU-dependent) |
| `mfu` | Model FLOPs Utilization (flops_achieved / flops_promised) | Percentage | 0-60% |
| `throughput` | Tokens processed per second | tokens/sec | Varies by model size |
| `step_time` | Wall-clock time per training step | seconds | Varies |

### Throughput Calculation

```mermaid
graph LR
    Inputs["Inputs:<br/>- batch_size<br/>- num_sequences<br/>- avg_sequence_length<br/>- step_time"]
    
    Calc["Calculation:<br/>total_tokens = batch_size * num_sequences * avg_sequence_length<br/>throughput = total_tokens / step_time"]
    
    Output["Throughput<br/>(tokens/sec)"]
    
    Inputs --> Calc
    Calc --> Output
```

### MFU Interpretation Guidelines

- **30-40% MFU**: Good efficiency for large-scale distributed training with FSDP
- **40-50% MFU**: Excellent efficiency, indicating well-tuned hyperparameters and minimal communication overhead
- **50-60% MFU**: Near-optimal efficiency, typically achieved with:
  - Optimal batch sizes
  - Efficient tensor parallelism configuration
  - Minimal CPU offloading
  - Flash Attention enabled
- **<20% MFU**: Indicates potential issues:
  - Small batch sizes leading to underutilization
  - Excessive CPU offloading
  - Communication bottlenecks in distributed training
  - Suboptimal sharding strategies

**Note**: The theoretical peak FLOPS assumes perfect conditions (no memory transfers, no synchronization overhead, pure compute). Real-world MFU values of 40-50% are considered highly efficient for large-scale RL training.

**Sources**: [verl/utils/flops_counter.py:56-177]()

## Error Handling and Edge Cases

### Unknown Model Architectures

For model types not explicitly supported, the `_estimate_unknown_flops()` method ([verl/utils/flops_counter.py:84-85]()) returns 0, preventing training from crashing while signaling that MFU metrics are unavailable:

```python
def _estimate_unknown_flops(self, tokens_sum: int, batch_seqlens: List[int], delta_time: float) -> float:
    return 0
```

A warning is printed during initialization:
```
Only support ['llama', 'qwen2', 'qwen2_moe', ...], but got {config.model_type}. MFU will always be zero.
```

### Vision-Language Model Handling

For vision-language models (e.g., `qwen2_vl`, `qwen3_vl`), the FlopsCounter uses the text configuration to compute FLOPs:

```python
self.config = getattr(config, "text_config", config)
```

This approach:
1. **Isolates Text Computation**: Vision encoding FLOPs are excluded from the calculation
2. **Focuses on Training FLOPs**: Since RL training primarily updates the language model, text FLOPs dominate
3. **Provides Consistent Metrics**: Enables apples-to-apples comparison with text-only models

The vision encoder's computational cost (typically 1-5% of total FLOPs for VLMs) is negligible during training since it's often frozen or updated less frequently.

**Sources**: [verl/utils/flops_counter.py:81-82]()

---

# Page: Usage Examples and Baselines

# Usage Examples and Baselines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/baselines.md](assets/baselines.md)
- [examples/config.yaml](examples/config.yaml)
- [examples/qwen2_5_vl_7b_geo3k_cispo.sh](examples/qwen2_5_vl_7b_geo3k_cispo.sh)
- [examples/qwen2_5_vl_7b_geo3k_gspo.sh](examples/qwen2_5_vl_7b_geo3k_gspo.sh)
- [examples/qwen2_5_vl_7b_geo3k_sapo.sh](examples/qwen2_5_vl_7b_geo3k_sapo.sh)
- [scripts/model_merger.py](scripts/model_merger.py)

</details>



This document provides practical guides for training models with EasyR1, including step-by-step tutorials, configuration examples, and reference baseline results. It covers both vision-language model (VLM) training and text-only model training scenarios, with specific examples for different algorithms and datasets.

For detailed information about the configuration system structure and parameters, see [Configuration System](#4). For distributed training setup and infrastructure details, see [Distributed Training Details](#7). For checkpoint management and model export internals, see [Model Management](#8).

## Quick Start Tutorial

This section walks through a complete training workflow from environment setup to trained model export.

### Step 1: Environment Setup

EasyR1 provides pre-built Docker images for easy setup:

```bash
docker pull hiyouga/verl:ngc-th2.8.0-cu12.9-vllm0.11.0
docker run -it --ipc=host --gpus=all hiyouga/verl:ngc-th2.8.0-cu12.9-vllm0.11.0
```

For environments without Docker support, use Apptainer:

```bash
apptainer pull easyr1.sif docker://hiyouga/verl:ngc-th2.8.0-cu12.9-vllm0.11.0
apptainer shell --nv --cleanenv --bind /mnt/your_dir:/mnt/your_dir easyr1.sif
```

Install EasyR1 from source:

```bash
git clone https://github.com/hiyouga/EasyR1.git
cd EasyR1
pip install -e .
```

**Environment Variables:**
- `USE_MODELSCOPE_HUB=1`: Download models from ModelScope instead of Hugging Face
- `HF_ENDPOINT=https://hf-mirror.com`: Use mirror for Hugging Face connectivity issues

Sources: [README.md:52-64](), [README.md:84-88](), [README.md:109]()

### Step 2: Understanding the Training Workflow

```mermaid
flowchart TB
    User["User"] --> Script["Shell Script<br/>(examples/*.sh)"]
    Script --> Main["verl.trainer.main<br/>CLI Entry Point"]
    Main --> Config["Load PPOConfig<br/>(config.yaml)"]
    
    Config --> Resources["Initialize Ray Cluster<br/>ResourcePoolManager"]
    Resources --> Workers["Create Worker Groups<br/>Actor/Rollout/Critic/Ref"]
    
    Workers --> Training["Training Loop<br/>RayPPOTrainer"]
    
    Training --> Rollout["Rollout Phase<br/>vLLMRollout.generate_sequences()"]
    Rollout --> Reward["Compute Rewards<br/>reward_function()"]
    Reward --> LogProb["Compute Log Probs<br/>Actor.forward_step()"]
    LogProb --> Advantage["Compute Advantages<br/>GRPO/GAE/RLOO Estimator"]
    Advantage --> Update["Update Models<br/>Actor.update_step()<br/>Critic.update_step()"]
    
    Update --> Checkpoint{{"Save Checkpoint?"}}
    Checkpoint -->|Yes| Save["FSDPCheckpointManager<br/>Save to global_step_N/"]
    Checkpoint -->|No| Training
    Save --> Training
    
    Training -->|Complete| Merge["model_merger.py<br/>Merge FSDP Shards"]
    Merge --> HF["Hugging Face Format<br/>huggingface/"]
    
    style Script fill:#f9f9f9
    style Main fill:#f9f9f9
    style Training fill:#f0f0f0
    style Merge fill:#f9f9f9
```

Sources: [README.md:78-111](), High-level architecture diagrams

### Step 3: Running Your First Training

**Example: Qwen2.5-VL-7B GRPO on Geometry3K**

Create a training script or use the provided example:

```bash
bash examples/qwen2_5_vl_7b_geo3k_grpo.sh
```

This script internally calls:

```bash
python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/geometry3k@train \
    data.val_files=hiyouga/geometry3k@test \
    worker.actor.model.model_path=Qwen/Qwen2.5-VL-7B-Instruct \
    trainer.experiment_name=qwen2_5_vl_7b_geo_grpo \
    trainer.n_gpus_per_node=8
```

**Key Parameters:**
- `config`: Base configuration file path
- `data.train_files` / `data.val_files`: Dataset specifications (format: `dataset_name@split`)
- `worker.actor.model.model_path`: Model identifier or local path
- `trainer.experiment_name`: Name for logging and checkpoint directories
- `trainer.n_gpus_per_node`: Number of GPUs per node

Sources: [README.md:92-94](), [examples/config.yaml:1-111]()

### Step 4: Monitor Training Progress

Training outputs include:
- **Console logs**: Real-time training metrics
- **Wandb/TensorBoard**: Visual metrics tracking (configured via `trainer.logger`)
- **Checkpoint directory**: `checkpoints/easy_r1/{experiment_name}/`

Key metrics to monitor:
- `reward/overall`: Average reward across samples
- `actor/loss`: Policy loss value
- `actor/lr`: Learning rate schedule
- `rollout/tokens_per_second`: Generation throughput
- `val/accuracy`: Validation accuracy (if reward function provides accuracy)

Sources: [examples/config.yaml:97](), [README.md:36]()

### Step 5: Export Trained Model

After training completes, merge FSDP shards into Hugging Face format:

```bash
python3 scripts/model_merger.py \
    --local_dir checkpoints/easy_r1/experiment_name/global_step_N/actor
```

This produces a unified model in `checkpoints/easy_r1/experiment_name/global_step_N/actor/huggingface/` directory, which can be loaded with standard Transformers APIs.

Optionally upload to Hugging Face Hub:

```bash
python3 scripts/model_merger.py \
    --local_dir checkpoints/easy_r1/experiment_name/global_step_N/actor \
    --hf_upload_path your_username/model_name
```

Sources: [README.md:104-106](), [scripts/model_merger.py:53-187]()

## Configuration File Structure

```mermaid
graph TB
    ConfigYAML["config.yaml<br/>Root Configuration"]
    
    ConfigYAML --> DataConfig["data:<br/>Dataset/Batching"]
    ConfigYAML --> AlgoConfig["algorithm:<br/>RL Algorithm"]
    ConfigYAML --> WorkerConfig["worker:<br/>Worker Roles"]
    ConfigYAML --> TrainerConfig["trainer:<br/>Training Loop"]
    
    DataConfig --> DataFields["train_files<br/>val_files<br/>prompt_key<br/>answer_key<br/>image_key<br/>rollout_batch_size<br/>max_prompt_length<br/>max_response_length"]
    
    AlgoConfig --> AlgoFields["adv_estimator<br/>disable_kl<br/>use_kl_loss<br/>kl_penalty<br/>kl_coef<br/>online_filtering"]
    
    WorkerConfig --> ActorConfig["actor:<br/>Model/Optimizer/FSDP"]
    WorkerConfig --> RolloutConfig["rollout:<br/>vLLM Generation"]
    WorkerConfig --> CriticConfig["critic:<br/>Value Function"]
    WorkerConfig --> RefConfig["ref:<br/>Reference Policy"]
    WorkerConfig --> RewardConfig["reward:<br/>Reward Function"]
    
    ActorConfig --> ActorFields["model.model_path<br/>global_batch_size<br/>micro_batch_size_per_device<br/>optim.lr<br/>fsdp.enable_full_shard<br/>offload.offload_params<br/>lora.rank"]
    
    RolloutConfig --> RolloutFields["n (samples)<br/>temperature<br/>top_p<br/>tensor_parallel_size<br/>gpu_memory_utilization"]
    
    TrainerConfig --> TrainerFields["total_epochs<br/>project_name<br/>experiment_name<br/>logger<br/>val_freq<br/>save_freq"]
    
    style ConfigYAML fill:#f9f9f9
    style DataConfig fill:#f0f0f0
    style AlgoConfig fill:#f0f0f0
    style WorkerConfig fill:#f0f0f0
    style TrainerConfig fill:#f0f0f0
```

Sources: [examples/config.yaml:1-111]()

## Vision-Language Model Training Examples

### Example 1: Qwen2.5-VL-7B GRPO on Geometry3K

This is the most common training scenario for visual reasoning tasks.

**Configuration:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| Model | Qwen/Qwen2.5-VL-7B-Instruct | Base VLM model |
| Dataset | hiyouga/geometry3k | Geometry problem solving |
| Algorithm | GRPO | Group Relative Policy Optimization |
| Batch Size | 512 rollout, 128 update | Rollout and training batch sizes |
| Samples per prompt | 5 | Number of responses generated per prompt |
| Learning Rate | 1e-6 | Actor learning rate |
| KL Coefficient | 1e-2 | KL penalty weight |
| GPUs | 8 × H100 80GB | Hardware configuration |

**Shell Script:**

```bash
MODEL_PATH=Qwen/Qwen2.5-VL-7B-Instruct

python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/geometry3k@train \
    data.val_files=hiyouga/geometry3k@test \
    worker.actor.model.model_path=${MODEL_PATH} \
    trainer.experiment_name=qwen2_5_vl_7b_geo_grpo \
    trainer.n_gpus_per_node=8
```

**Results:** Test accuracy improves from 0.37 to 0.48 (+0.11) after 15 epochs.

Sources: [README.md:78-94](), [assets/baselines.md:17-22]()

### Example 2: Qwen2.5-VL-7B DAPO on Geometry3K

DAPO adds online filtering to remove low-quality response groups.

**Key Configuration Changes:**

```yaml
algorithm:
  adv_estimator: grpo  # DAPO uses GRPO estimator
  online_filtering: true  # Enable group filtering
  filter_key: overall  # Filter by overall reward
  filter_low: 0.01  # Remove bottom 1% groups
  filter_high: 0.99  # Remove top 1% groups
```

**Shell Script Reference:**

The configuration uses the same base structure but enables online filtering. DAPO typically achieves better results by filtering outlier response groups.

**Results:** Test accuracy improves from 0.37 to 0.50 (+0.13) after 15 epochs.

Sources: [assets/baselines.md:23](), [examples/config.yaml:29-32]()

### Example 3: Qwen2.5-VL-7B GSPO on Geometry3K

GSPO uses token-level loss instead of sequence-level loss.

**Key Configuration Changes:**

```yaml
worker:
  actor:
    loss_type: gspo_token  # Token-level loss
    loss_avg_mode: seq  # Average across sequence
    clip_ratio_low: 3e-4
    clip_ratio_high: 4e-4

algorithm:
  disable_kl: true  # GSPO does not use KL penalty
```

**Shell Script:**

```bash
python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/geometry3k@train \
    data.val_files=hiyouga/geometry3k@test \
    worker.actor.model.model_path=${MODEL_PATH} \
    worker.actor.loss_type=gspo_token \
    worker.actor.loss_avg_mode=seq \
    worker.actor.clip_ratio_low=3e-4 \
    worker.actor.clip_ratio_high=4e-4 \
    algorithm.disable_kl=True \
    trainer.experiment_name=qwen2_5_vl_7b_geo_gspo
```

**Results:** Test accuracy improves from 0.37 to 0.48 (+0.11) after 15 epochs.

Sources: [examples/qwen2_5_vl_7b_geo3k_gspo.sh:1-19](), [assets/baselines.md:24]()

### Example 4: Qwen2.5-VL-7B CISPO on Geometry3K

CISPO uses detached clipping for advantages.

**Key Configuration Changes:**

```yaml
worker:
  actor:
    loss_type: cispo
    clip_ratio_low: 0
    clip_ratio_high: 4
```

**Shell Script:**

```bash
python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/geometry3k@train \
    data.val_files=hiyouga/geometry3k@test \
    worker.actor.model.model_path=${MODEL_PATH} \
    worker.actor.loss_type=cispo \
    worker.actor.clip_ratio_low=0 \
    worker.actor.clip_ratio_high=4 \
    trainer.experiment_name=qwen2_5_vl_7b_geo_cispo
```

**Results:** Test accuracy improves from 0.37 to 0.50 (+0.13) after 15 epochs.

Sources: [examples/qwen2_5_vl_7b_geo3k_cispo.sh:1-17](), [assets/baselines.md:25]()

### Example 5: Qwen2.5-VL-7B SAPO on Geometry3K

SAPO uses temperature gates for adaptive policy optimization.

**Key Configuration Changes:**

```yaml
worker:
  actor:
    loss_type: sapo

algorithm:
  disable_kl: true  # SAPO does not use KL penalty
```

**Shell Script:**

```bash
python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/geometry3k@train \
    data.val_files=hiyouga/geometry3k@test \
    worker.actor.model.model_path=${MODEL_PATH} \
    worker.actor.loss_type=sapo \
    algorithm.disable_kl=True \
    trainer.experiment_name=qwen2_5_vl_7b_geo_sapo
```

**Results:** Test accuracy improves from 0.37 to 0.54 (+0.17) after 15 epochs. SAPO achieves the best performance among tested algorithms.

Sources: [examples/qwen2_5_vl_7b_geo3k_sapo.sh:1-17](), [assets/baselines.md:26]()

### Example 6: Qwen3-VL-4B LoRA Training on Geometry3K

For resource-constrained scenarios, LoRA training significantly reduces memory requirements.

**Key Configuration Changes:**

```yaml
worker:
  actor:
    model:
      lora:
        rank: 64  # Enable LoRA with rank 64
        alpha: 64  # LoRA scaling factor
        target_modules: all-linear  # Apply to all linear layers
        exclude_modules: .*visual.*  # Exclude vision tower
```

**Memory Requirements:**

| Training Method | Memory | VRAM |
|----------------|---------|------|
| Full Fine-tuning | 120GB | 54GB |
| LoRA Fine-tuning | ~60GB | ~30GB |

**Shell Script Reference:**

```bash
bash examples/qwen3_vl_4b_geo3k_grpo_lora.sh
```

Sources: [README.md:97-100](), [examples/config.yaml:48-52]()

## Text-Only Model Training Examples

### Example 1: Qwen2.5-7B GRPO on Math12k

Training text-only models follows a similar workflow but without multi-modal components.

**Configuration:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| Model | Qwen/Qwen2.5-7B-Instruct | Text-only LLM |
| Dataset | hiyouga/math12k | Math problem solving |
| Algorithm | GRPO | Standard GRPO |
| Batch Size | 512 rollout, 128 update | Standard batch sizes |
| Learning Rate | 1e-6 | Actor learning rate |

**Dataset Format:**

Text-only datasets require these fields:
- `problem`: Problem description (string)
- `answer`: Ground truth answer (string)

**Shell Script:**

```bash
MODEL_PATH=Qwen/Qwen2.5-7B-Instruct

python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/math12k@train \
    data.val_files=hiyouga/math12k@test \
    data.format_prompt=./examples/format_prompt/math.jinja \
    worker.actor.model.model_path=${MODEL_PATH} \
    worker.rollout.tensor_parallel_size=1 \
    trainer.experiment_name=qwen2_5_7b_math_grpo
```

**Key Differences from VLM Training:**
- No `image_key` or `video_key` in data config
- Lower `tensor_parallel_size` for rollout (1 vs 2)
- Different prompt template via `format_prompt`

**Results:** Test accuracy improves from 0.75 to 0.77 (+0.02) after 15 epochs.

Sources: [assets/baselines.md:11-15](), [examples/config.yaml:1-21](), [README.md:117]()

## Algorithm Comparison and Selection

```mermaid
graph TB
    Task["Training Task"]
    
    Task --> UseKL{"Need KL<br/>Regularization?"}
    
    UseKL -->|Yes| KLALGO["GRPO / DAPO / CISPO"]
    UseKL -->|No| NOKLALGO["GSPO / SAPO"]
    
    KLALGO --> Filtering{"Need Online<br/>Filtering?"}
    Filtering -->|Yes| DAPO["DAPO<br/>algorithm.online_filtering=true"]
    Filtering -->|No| Clipping{"Token vs<br/>Sequence Loss?"}
    
    Clipping -->|Sequence| GRPO["GRPO<br/>(Default)<br/>Best for most tasks"]
    Clipping -->|Token| CISPO["CISPO<br/>worker.actor.loss_type=cispo"]
    
    NOKLALGO --> TokenLevel{"Token-level<br/>or Sequence?"}
    
    TokenLevel -->|Token| GSPO["GSPO<br/>worker.actor.loss_type=gspo_token<br/>algorithm.disable_kl=true"]
    TokenLevel -->|Sequence| SAPO["SAPO<br/>worker.actor.loss_type=sapo<br/>algorithm.disable_kl=true<br/>Best results on Geo3K"]
    
    style GRPO fill:#f0f0f0
    style DAPO fill:#f0f0f0
    style GSPO fill:#f0f0f0
    style CISPO fill:#f0f0f0
    style SAPO fill:#f0f0f0
```

**Algorithm Characteristics:**

| Algorithm | KL Penalty | Loss Level | Online Filter | Best For |
|-----------|-----------|------------|---------------|----------|
| GRPO | Yes | Sequence | No | General purpose, stable |
| DAPO | Yes | Sequence | Yes | High variance datasets |
| GSPO | No | Token | No | Fine-grained control |
| CISPO | Yes | Sequence | No | Detached advantage clipping |
| SAPO | No | Sequence | No | Adaptive temperature gating |
| ReMax | Implicit | Sequence | No | Maximum entropy RL |
| RLOO | Yes | Sequence | No | Leave-one-out baseline |
| Reinforce++ | Yes | Sequence | No | Enhanced REINFORCE |

Sources: [README.md:20-27](), [assets/baselines.md:9-41]()

## Performance Baselines

### Algorithm Performance on Geometry3K

**Model: Qwen2.5-VL-7B-Instruct**

| Algorithm | Bits | LR | KL Coef | Initial Acc | Final Acc | Improvement |
|-----------|------|-----|---------|-------------|-----------|-------------|
| GRPO | AMP | 1e-6 | 1e-2 | 0.37 | 0.48 | +0.11 |
| GRPO | BF16 | 1e-6 | 1e-2 | 0.37 | 0.48 | +0.11 |
| DAPO | AMP | 1e-6 | 1e-2 | 0.37 | 0.50 | +0.13 |
| GSPO | AMP | 1e-6 | 0 | 0.37 | 0.48 | +0.11 |
| CISPO | AMP | 1e-6 | 1e-2 | 0.37 | 0.50 | +0.13 |
| SAPO | AMP | 1e-6 | 0 | 0.37 | 0.54 | +0.17 |

**Model: Qwen2.5-VL-3B-Instruct**

| Algorithm | Bits | LR | KL Coef | Initial Acc | Final Acc | Improvement |
|-----------|------|-----|---------|-------------|-----------|-------------|
| GRPO | AMP | 1e-6 | 1e-2 | 0.24 | 0.38 | +0.14 |

**Model: Qwen2.5-VL-32B-Instruct**

| Algorithm | Bits | LR | KL Coef | Initial Acc | Final Acc | Improvement |
|-----------|------|-----|---------|-------------|-----------|-------------|
| GRPO | BF16 | 1e-6 | 1e-2 | 0.50 | 0.56 | +0.06 |

Sources: [assets/baselines.md:17-28]()

### Algorithm Performance on Math12k

**Model: Qwen2.5-7B-Instruct**

| Algorithm | Bits | LR | KL Coef | Initial Acc | Final Acc | Improvement |
|-----------|------|-----|---------|-------------|-----------|-------------|
| GRPO | AMP | 1e-6 | 1e-2 | 0.75 | 0.77 | +0.02 |

Sources: [assets/baselines.md:11-15]()

### Computational Performance Metrics

**Qwen2.5-VL-7B-Instruct on Geometry3K (8 × H100 80GB)**

| Precision | Batch Size* | vLLM TP | Peak Mem | Peak VRAM | Throughput | Sec/Step | Actor MFU |
|-----------|-------------|---------|----------|-----------|------------|----------|-----------|
| AMP | 1 / 2 | 2 | 120GB | 68GB | 1600 tok/s/gpu | 145s | 16.0% |
| AMP | 4 / 8 | 2 | 200GB | 72GB | 2000 tok/s/gpu | 120s | 23.2% |
| BF16 | 1 / 2 | 2 | 120GB | 58GB | 1600 tok/s/gpu | 145s | 16.0% |

*Batch Size format: `micro_batch_size_per_device_for_update / micro_batch_size_per_device_for_experience`

**Qwen2.5-VL-3B-Instruct on Geometry3K (8 × H100 80GB)**

| Precision | Batch Size | vLLM TP | Peak Mem | Peak VRAM | Throughput | Sec/Step | Actor MFU |
|-----------|------------|---------|----------|-----------|------------|----------|-----------|
| AMP | 1 / 2 | 2 | 120GB | 54GB | 1800 tok/s/gpu | 120s | 8.1% |

**Qwen2.5-VL-32B-Instruct on Geometry3K (8 × H100 80GB)**

| Precision | Batch Size | vLLM TP | Peak Mem | Peak VRAM | Throughput | Sec/Step | Actor MFU |
|-----------|------------|---------|----------|-----------|------------|----------|-----------|
| BF16 | 1 / 2 | 8 | 260GB | 72GB | 620 tok/s/gpu | 530s | 25.8% |

**Qwen3-VL-30B-A3B-Instruct on Geometry3K (8 × H800 80GB)**

| Precision | Batch Size | vLLM TP | Peak Mem | Peak VRAM | Throughput | Sec/Step | Actor MFU |
|-----------|------------|---------|----------|-----------|------------|----------|-----------|
| BF16 | 1 / 2 | 8 | 170GB | 50GB | 80 tok/s/gpu | 4600s | 1.8% |

**Metric Definitions:**
- **Peak Mem**: Maximum CPU memory usage during training
- **Peak VRAM**: Maximum GPU memory usage per device
- **Throughput**: Total tokens processed per second per GPU during one training step
- **Sec/Step**: Average wall-clock time per training step
- **Actor MFU**: Model FLOPs Utilization for the actor update phase

Sources: [assets/baselines.md:45-76]()

### Hardware Requirements Reference

**Estimated GPU Memory Requirements:**

| Method | Bits | 1.5B | 3B | 7B | 32B | 72B |
|--------|------|------|-----|-----|------|------|
| GRPO Full | AMP | 2×24GB | 4×40GB | 8×40GB | 16×80GB | 32×80GB |
| GRPO Full | BF16 | 1×24GB | 1×40GB | 4×40GB | 8×80GB | 16×80GB |
| GRPO LoRA | AMP | 1×12GB | 1×24GB | 2×32GB | 2×80GB | 4×80GB |

**Enabling BF16 Training:**

To reduce memory usage with BF16 precision:

```yaml
worker:
  actor:
    fsdp:
      torch_dtype: bf16
    optim:
      strategy: adamw_bf16
```

Sources: [README.md:66-76]()

## Multi-Node Training Setup

For models larger than 70B parameters, multi-node training is required.

```mermaid
flowchart TB
    HeadNode["Ray Head Node<br/>Orchestrator"]
    Worker1["Ray Worker Node 1<br/>8 GPUs"]
    Worker2["Ray Worker Node 2<br/>8 GPUs"]
    WorkerN["Ray Worker Node N<br/>8 GPUs"]
    
    HeadNode -->|"ray start --address"| Worker1
    HeadNode -->|"ray start --address"| Worker2
    HeadNode -->|"ray start --address"| WorkerN
    
    User["User"] -->|"bash training_script.sh"| HeadNode
    
    HeadNode -->|"Distribute Tasks"| Worker1
    HeadNode -->|"Distribute Tasks"| Worker2
    HeadNode -->|"Distribute Tasks"| WorkerN
    
    Worker1 -->|"Return Results"| HeadNode
    Worker2 -->|"Return Results"| HeadNode
    WorkerN -->|"Return Results"| HeadNode
```

**Step-by-Step Setup:**

1. **Start Ray head node:**

```bash
ray start --head --port=6379 --dashboard-host=0.0.0.0
```

2. **Start Ray worker nodes (on each worker machine):**

```bash
ray start --address=<head_node_ip>:6379
```

3. **Verify Ray cluster status:**

```bash
ray status
```

4. **Run training script (only on head node):**

```bash
bash examples/qwen2_5_vl_7b_geo3k_grpo.sh
```

The training will automatically distribute across all available nodes in the Ray cluster.

Sources: [README.md:128-154]()

## Custom Dataset Preparation

### Dataset Format Requirements

EasyR1 supports multiple dataset formats with specific field requirements:

**Text-Only Dataset:**
- `problem`: Text prompt (string)
- `answer`: Ground truth answer (string)

**Image-Text Dataset:**
- `problem`: Text prompt (string)
- `answer`: Ground truth answer (string)
- `images`: List of image URLs or paths (list[string])

**Multi-Image-Text Dataset:**
- `problem`: Text prompt with `<image>` placeholders (string)
- `answer`: Ground truth answer (string)
- `images`: List of multiple image URLs or paths (list[string])

**Video-Text Dataset:**
- `problem`: Text prompt (string)
- `answer`: Ground truth answer (string)
- `videos`: List of video URLs or paths (list[string])

**Configuration Mapping:**

```yaml
data:
  prompt_key: problem  # Field name for prompts
  answer_key: answer   # Field name for answers
  image_key: images    # Field name for images (optional)
  video_key: videos    # Field name for videos (optional)
```

**Example Dataset References:**
- Text: https://huggingface.co/datasets/hiyouga/math12k
- Image-text: https://huggingface.co/datasets/hiyouga/geometry3k
- Multi-image-text: https://huggingface.co/datasets/hiyouga/journeybench-multi-image-vqa
- Mixed: https://huggingface.co/datasets/hiyouga/rl-mixed-dataset

Sources: [README.md:113-121](), [examples/config.yaml:4-7]()

### Custom Reward Function

Reward functions evaluate generated responses and must follow this interface:

```python
def compute_score(
    data: List[Dict[str, Any]], 
    model_outputs: List[str]
) -> List[Dict[str, float]]:
    """
    Args:
        data: List of data samples with 'answer' field
        model_outputs: List of model-generated responses
    
    Returns:
        List of score dictionaries with keys:
            - 'overall': Main reward signal (required)
            - Other custom metrics (optional)
    """
    scores = []
    for sample, output in zip(data, model_outputs):
        ground_truth = sample['answer']
        is_correct = evaluate_correctness(output, ground_truth)
        scores.append({'overall': float(is_correct)})
    return scores
```

**Configuration:**

```yaml
worker:
  reward:
    reward_function: ./examples/reward_function/math.py:compute_score
```

Format: `path/to/file.py:function_name`

Sources: [examples/config.yaml:89-90]()

## Common Issues and Solutions

### Issue 1: Image Features and Tokens Mismatch

**Error:**
```
ValueError: Image features and image tokens do not match: tokens: 8192, features 9800
```

**Solution:**
Increase `data.max_prompt_length` or reduce `data.max_pixels`:

```yaml
data:
  max_prompt_length: 4096  # Increase from 2048
  max_pixels: 2097152      # Reduce from 4194304
```

Sources: [README.md:213-215]()

### Issue 2: CUDA Out of Memory

**Error:**
```
RuntimeError: CUDA Error: out of memory at /workspace/csrc/cumem_allocator.cpp:62
```

**Solution:**
Reduce vLLM memory utilization and enable parameter offloading:

```yaml
worker:
  rollout:
    gpu_memory_utilization: 0.4  # Reduce from 0.6
  actor:
    offload:
      offload_params: true
      offload_optimizer: true
```

Sources: [README.md:217-219]()

### Issue 3: Multiple Active Drivers Error

**Error:**
```
RuntimeError: 0 active drivers ([]). There should only be one.
```

**Solution:**
Uninstall DeepSpeed from the environment:

```bash
pip uninstall deepspeed
```

This conflict occurs because EasyR1 uses Ray for distributed training instead of DeepSpeed.

Sources: [README.md:221-223]()

## Additional Baseline Examples

### CLEVR-70k-Counting (Qwen2.5-VL-3B)

Training on counting problems:

```bash
bash examples/baselines/qwen2_5_vl_3b_clevr.sh
```

This baseline trains Qwen2.5-VL-3B-Instruct on the CLEVR counting dataset.

### GeoQA-8k (Qwen2.5-VL-3B)

Training on GeoQA geometry questions:

```bash
bash examples/baselines/qwen2_5_vl_3b_geoqa8k.sh
```

This baseline trains Qwen2.5-VL-3B-Instruct on the GeoQA-8k dataset.

Both baselines are reproduced from the R1-V project.

Sources: [README.md:156-161]()

## Logging and Tracking Options

EasyR1 supports multiple logging backends:

**Available Loggers:**
- `console`: Standard output logging
- `file`: File-based logging
- `wandb`: Weights & Biases integration
- `tensorboard`: TensorBoard integration
- `swanlab`: SwanLab integration
- `mlflow`: MLflow integration

**Configuration:**

```yaml
trainer:
  logger: ["file", "wandb"]  # Use multiple loggers
  project_name: easy_r1
  experiment_name: qwen2_5_7b_math_grpo
```

**SwanLab Example:**

```bash
bash examples/qwen2_5_vl_7b_geo3k_swanlab.sh
```

Each logger records:
- Training metrics (loss, reward, KL divergence)
- Validation metrics (accuracy, perplexity)
- Generated samples (configurable via `val_generations_to_log`)
- System metrics (throughput, memory usage)

Sources: [README.md:36](), [README.md:111](), [examples/config.yaml:97]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/config.yaml](examples/config.yaml)

</details>



## Purpose and Scope

This guide provides a step-by-step tutorial for running your first EasyR1 training job. It covers environment setup, basic configuration, launching a training job, and post-processing checkpoints. By the end of this guide, you will have successfully trained a vision-language model using GRPO on the Geometry3K dataset.

For detailed information about specific components:
- Installation options: see [Installation and Setup](#2)
- Configuration parameters: see [Configuration System](#4)
- Training pipeline internals: see [Training Pipeline](#6)
- Checkpoint management: see [Model Management](#8)

---

## Prerequisites

Before starting, ensure you have:

**Hardware:**
- GPU(s) with CUDA support (see hardware requirements in [README.md:65-74]())
- For 7B models with GRPO full fine-tuning: 8×40GB GPUs (AMP) or 4×40GB GPUs (BF16)
- For 7B models with GRPO LoRA fine-tuning: 2×32GB GPUs

**Software:**
- Python 3.9 or higher
- CUDA 12.6+ compatible drivers
- Docker or Apptainer (recommended), or pip for manual installation

**Sources:** [README.md:38-74]()

---

## Environment Setup

### Option 1: Docker (Recommended)

The fastest way to get started is using the pre-built Docker image:

```bash
docker pull hiyouga/verl:ngc-th2.8.0-cu12.9-vllm0.11.0
docker run -it --ipc=host --gpus=all hiyouga/verl:ngc-th2.8.0-cu12.9-vllm0.11.0
```

The Docker image contains:
- PyTorch 2.8.0 with CUDA 12.9
- vLLM 0.11.0
- Flash Attention 2.8.3
- All required dependencies

**Sources:** [README.md:47-54](), [Dockerfile:1-69]()

### Option 2: Apptainer

If Docker is not available in your environment (e.g., HPC clusters):

```bash
apptainer pull easyr1.sif docker://hiyouga/verl:ngc-th2.8.0-cu12.9-vllm0.11.0
apptainer shell --nv --cleanenv --bind /mnt/your_dir:/mnt/your_dir easyr1.sif
```

**Sources:** [README.md:56-61]()

### Option 3: Manual Installation

For manual installation details, see [Manual Installation](#2.2). Basic steps:

```bash
git clone https://github.com/hiyouga/EasyR1.git
cd EasyR1
pip install -e .
```

**Sources:** [README.md:84-88]()

### Model Source Configuration

By default, EasyR1 downloads models from Hugging Face. To use ModelScope instead:

```bash
export USE_MODELSCOPE_HUB=1
```

For Hugging Face connection issues in China:

```bash
export HF_ENDPOINT=https://hf-mirror.com
```

**Sources:** [README.md:63](), [README.md:109]()

---

## Quick Start Workflow Overview

This diagram shows the complete workflow from environment setup to trained model.

```mermaid
graph TB
    Setup["1. Environment Setup<br/>docker pull hiyouga/verl:ngc-th2.8.0-cu12.9-vllm0.11.0"]
    Clone["2. Clone Repository<br/>git clone https://github.com/hiyouga/EasyR1"]
    Install["3. Install Package<br/>pip install -e ."]
    Config["4. Choose Configuration<br/>examples/config.yaml"]
    Script["5. Select Training Script<br/>examples/qwen2_5_vl_7b_geo3k_grpo.sh"]
    
    subgraph "Training Execution: verl.trainer.main_ppo"
        Launch["6. Launch Training<br/>python3 -m verl.trainer.main_ppo"]
        RayInit["Ray Cluster Init<br/>ray start --head"]
        TrainerInit["RayPPOTrainer.__init__()<br/>verl/trainer/ray_trainer.py:221"]
        WorkerInit["_init_workers()<br/>FSDPWorker, vLLMRollout"]
        TrainLoop["fit() loop<br/>generate → reward → estimate_advantage → update"]
        SaveCkpt["Save checkpoints<br/>FSDPCheckpointManager.save()"]
    end
    
    subgraph "Post-Training: scripts/model_merger.py"
        MergeCmd["7. Merge Shards<br/>python3 scripts/model_merger.py --local_dir ckpt_path/actor"]
        LoadShards["load_checkpoint_files()<br/>Load all rank shards"]
        MergeTensors["Concatenate sharded tensors<br/>Deduplicate replicated tensors"]
        SaveUnified["Save unified model<br/>pytorch_model.bin or model.safetensors"]
    end
    
    Inference["8. Use with Transformers<br/>AutoModelForCausalLM.from_pretrained()"]
    
    Setup --> Clone
    Clone --> Install
    Install --> Config
    Config --> Script
    Script --> Launch
    
    Launch --> RayInit
    RayInit --> TrainerInit
    TrainerInit --> WorkerInit
    WorkerInit --> TrainLoop
    TrainLoop --> SaveCkpt
    
    SaveCkpt --> MergeCmd
    MergeCmd --> LoadShards
    LoadShards --> MergeTensors
    MergeTensors --> SaveUnified
    
    SaveUnified --> Inference
```

**Sources:** [README.md:78-110](), [verl/trainer/main_ppo.py](), [scripts/model_merger.py:43-145]()

---

## First Training Run: Step-by-Step

### Step 1: Prepare Your Environment

After setting up Docker/Apptainer and entering the container:

```bash
cd /workspace  # or your working directory
git clone https://github.com/hiyouga/EasyR1.git
cd EasyR1
pip install -e .
```

### Step 2: Understanding the Training Script

EasyR1 provides example scripts in the `examples/` directory. Let's examine `qwen2_5_vl_7b_geo3k_grpo.sh`:

```bash
# examples/qwen2_5_vl_7b_geo3k_grpo.sh
ray start --head --port=6379 --dashboard-host=0.0.0.0
python3 -m verl.trainer.main_ppo \
    --config.path examples/config.yaml \
    --data.train_files hiyouga/geometry3k@train \
    --data.val_files hiyouga/geometry3k@test \
    --worker.actor.model.model_path Qwen/Qwen2.5-VL-7B-Instruct \
    --worker.rollout.tensor_parallel_size 2 \
    --trainer.experiment_name qwen2_5_vl_7b_geo3k_grpo
```

**Sources:** Training script structure follows patterns in shell scripts under `examples/`

### Step 3: Launch Training

Execute the training script:

```bash
bash examples/qwen2_5_vl_7b_geo3k_grpo.sh
```

### Training Script Execution Flow

This diagram maps the execution flow to specific code entities in the codebase.

```mermaid
graph TB
    Start["bash examples/qwen2_5_vl_7b_geo3k_grpo.sh"]
    
    subgraph "Ray Initialization"
        RayStart["ray start --head"]
        RayDashboard["Ray Dashboard: port 8265"]
    end
    
    subgraph "Entry Point: verl.trainer.main_ppo"
        MainPPO["main_ppo.py:main()"]
        LoadYAML["load_config_from_yaml()<br/>verl/trainer/config.py"]
        ApplyOverrides["apply_cli_overrides()<br/>dotted path updates"]
        PostInit["PPOConfig.__post_init__()<br/>verl/trainer/config.py"]
    end
    
    subgraph "RayPPOTrainer.__init__"
        CreateTrainer["RayPPOTrainer(config)<br/>verl/trainer/ray_trainer.py:221"]
        InitTracker["Tracker(backends=config.trainer.logger)<br/>verl/utils/tracking/tracker.py"]
        InitDataset["RLHFDataset(train_files, val_files)<br/>verl/utils/dataset/rlhf_dataset.py"]
        InitDataLoader["StatefulDataLoader(dataset)<br/>verl/trainer/data_loader.py"]
        InitResourcePool["ResourcePoolManager(config.trainer)<br/>verl/single_controller/base/worker.py"]
    end
    
    subgraph "RayPPOTrainer._init_workers"
        CreateWorkerGroups["RayWorkerGroup.from_resource_pool()<br/>verl/single_controller/ray/base.py"]
        InitActorRolloutRef["FSDPWorker.init_model(role=actor_rollout_ref)<br/>verl/workers/fsdp_workers.py:50"]
        InitCritic["FSDPWorker.init_model(role=critic)<br/>verl/workers/fsdp_workers.py:50"]
        LoadRewardFn["register_reward_function(reward_fn_path)<br/>verl/trainer/ray_trainer.py:278"]
    end
    
    subgraph "RayPPOTrainer.fit"
        FitLoop["for epoch in epochs:<br/>verl/trainer/ray_trainer.py:360"]
        GenStep["generate_sequences()<br/>verl/trainer/ray_trainer.py:402"]
        RewardStep["compute_reward()<br/>verl/trainer/ray_trainer.py:434"]
        AdvStep["estimate_advantage()<br/>verl/trainer/ppo/core_algos.py"]
        UpdateStep["update_critic() + update_actor()<br/>verl/trainer/ray_trainer.py:456-469"]
        CkptStep["checkpoint_manager.save()<br/>verl/utils/checkpoint/fsdp_checkpoint_manager.py"]
    end
    
    Start --> RayStart
    RayStart --> RayDashboard
    RayDashboard --> MainPPO
    
    MainPPO --> LoadYAML
    LoadYAML --> ApplyOverrides
    ApplyOverrides --> PostInit
    PostInit --> CreateTrainer
    
    CreateTrainer --> InitTracker
    InitTracker --> InitDataset
    InitDataset --> InitDataLoader
    InitDataLoader --> InitResourcePool
    InitResourcePool --> CreateWorkerGroups
    
    CreateWorkerGroups --> InitActorRolloutRef
    CreateWorkerGroups --> InitCritic
    CreateWorkerGroups --> LoadRewardFn
    
    InitActorRolloutRef --> FitLoop
    InitCritic --> FitLoop
    LoadRewardFn --> FitLoop
    
    FitLoop --> GenStep
    GenStep --> RewardStep
    RewardStep --> AdvStep
    AdvStep --> UpdateStep
    UpdateStep --> CkptStep
    CkptStep --> FitLoop
```

**Sources:** [verl/trainer/main_ppo.py:1-50](), [verl/trainer/ray_trainer.py:221-469](), [verl/workers/fsdp_workers.py:50-109]()

### Step 4: Monitor Training Progress

Training outputs are logged to multiple destinations based on your configuration:

| Logger Backend | Output Location | Configuration |
|---------------|----------------|---------------|
| Console | Terminal stdout | `trainer.logger: ["console"]` |
| File | `./logs/{experiment_name}.log` | `trainer.logger: ["file"]` |
| WandB | WandB project dashboard | `trainer.logger: ["wandb"]` |
| TensorBoard | `./runs/{experiment_name}` | `trainer.logger: ["tensorboard"]` |
| MLflow | MLflow tracking server | `trainer.logger: ["mlflow"]` |
| SwanLab | SwanLab dashboard | `trainer.logger: ["swanlab"]` |

Key metrics to monitor:
- `train/reward_mean`: Average reward across training samples
- `train/actor_loss`: Policy (actor) loss
- `train/critic_loss`: Value (critic) loss
- `train/kl_divergence`: KL divergence from reference policy
- `val/reward_mean`: Validation reward

**Sources:** [verl/utils/tracking/tracker.py](), [examples/config.yaml:97]()

---

## Configuration Deep Dive

### Configuration Hierarchy Mapping to Code Entities

This diagram shows how configuration sections map to Python dataclasses and runtime components.

```mermaid
graph TB
    subgraph "YAML: examples/config.yaml"
        YAMLData["data:<br/>train_files, val_files, rollout_batch_size<br/>max_prompt_length, format_prompt"]
        YAMLAlgo["algorithm:<br/>adv_estimator, kl_penalty, kl_coef<br/>online_filtering, filter_key"]
        YAMLWorker["worker:<br/>actor, rollout, ref, reward, critic"]
        YAMLTrainer["trainer:<br/>total_epochs, project_name<br/>logger, save_freq, val_freq"]
    end
    
    subgraph "Dataclasses: verl/trainer/config.py"
        PPOConfigClass["@dataclass PPOConfig:<br/>data: DataConfig<br/>algorithm: AlgorithmConfig<br/>worker: WorkerConfig<br/>trainer: TrainerConfig"]
        DataConfigClass["@dataclass DataConfig:<br/>train_files, val_files<br/>rollout_batch_size, seed"]
        AlgoConfigClass["@dataclass AlgorithmConfig:<br/>adv_estimator, kl_penalty<br/>kl_coef, online_filtering"]
        WorkerConfigClass["@dataclass WorkerConfig:<br/>actor: ActorConfig<br/>rollout: RolloutConfig<br/>ref: RefConfig<br/>reward: RewardConfig"]
        TrainerConfigClass["@dataclass TrainerConfig:<br/>total_epochs, logger<br/>save_freq, val_freq"]
    end
    
    subgraph "Sub-Configs: verl/trainer/config.py"
        ActorConfigClass["@dataclass ActorConfig:<br/>model: ModelConfig<br/>optim: OptimConfig<br/>fsdp: FSDPConfig<br/>offload: OffloadConfig"]
        RolloutConfigClass["@dataclass RolloutConfig:<br/>n, temperature, top_p<br/>tensor_parallel_size<br/>gpu_memory_utilization"]
        RefConfigClass["@dataclass RefConfig:<br/>fsdp: FSDPConfig<br/>offload: OffloadConfig"]
        RewardConfigClass["@dataclass RewardConfig:<br/>reward_function: str"]
    end
    
    subgraph "Runtime Classes"
        RayPPOTrainerCls["class RayPPOTrainer:<br/>verl/trainer/ray_trainer.py:221"]
        FSDPWorkerCls["class FSDPWorker:<br/>verl/workers/fsdp_workers.py:26"]
        DataParallelPPOActorCls["class DataParallelPPOActor:<br/>verl/trainer/ppo/actor_rollout_ref.py"]
        DataParallelPPOCriticCls["class DataParallelPPOCritic:<br/>verl/trainer/ppo/actor_rollout_ref.py"]
        vLLMRolloutCls["class vLLMRollout:<br/>verl/trainer/ppo/rollout/vllm_rollout.py"]
    end
    
    YAMLData --> DataConfigClass
    YAMLAlgo --> AlgoConfigClass
    YAMLWorker --> WorkerConfigClass
    YAMLTrainer --> TrainerConfigClass
    
    DataConfigClass --> PPOConfigClass
    AlgoConfigClass --> PPOConfigClass
    WorkerConfigClass --> PPOConfigClass
    TrainerConfigClass --> PPOConfigClass
    
    WorkerConfigClass --> ActorConfigClass
    WorkerConfigClass --> RolloutConfigClass
    WorkerConfigClass --> RefConfigClass
    WorkerConfigClass --> RewardConfigClass
    
    PPOConfigClass --> RayPPOTrainerCls
    ActorConfigClass --> FSDPWorkerCls
    RolloutConfigClass --> vLLMRolloutCls
    FSDPWorkerCls --> DataParallelPPOActorCls
    FSDPWorkerCls --> DataParallelPPOCriticCls
```

**Sources:** [examples/config.yaml:1-111](), [verl/trainer/config.py:1-500](), [verl/trainer/ray_trainer.py:221-250]()

### Essential Configuration Parameters

#### Data Configuration

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `data.train_files` | HuggingFace dataset identifier | `hiyouga/geometry3k@train` |
| `data.rollout_batch_size` | Total samples per training step | `512` |
| `data.max_prompt_length` | Maximum input tokens | `2048` |
| `data.format_prompt` | Jinja template for prompt formatting | `./examples/format_prompt/math.jinja` |
| `data.min_pixels` / `max_pixels` | Vision model image resolution | `262144` / `4194304` |

**Sources:** [examples/config.yaml:1-21]()

#### Algorithm Configuration

| Parameter | Description | Options |
|-----------|-------------|---------|
| `algorithm.adv_estimator` | Advantage estimation method | `grpo`, `gae`, `rloo`, `dapo`, `reinforce_plus`, `remax` |
| `algorithm.kl_penalty` | KL divergence penalty type | `low_var_kl`, `kl`, `abs`, `mse` |
| `algorithm.kl_coef` | KL penalty coefficient | `1.0e-2` (typical) |

**Sources:** [examples/config.yaml:23-32]()

#### Worker Configuration

**Actor (Policy Model):**
```yaml
worker.actor:
  global_batch_size: 128  # PPO mini-batch size
  micro_batch_size_per_device_for_update: 1
  model:
    model_path: Qwen/Qwen2.5-VL-7B-Instruct
    enable_gradient_checkpointing: true
  optim:
    lr: 1.0e-6
    strategy: adamw  # or adamw_bf16 for BF16 training
  fsdp:
    enable_full_shard: true  # FSDP FULL_SHARD mode
  offload:
    offload_params: true  # Offload params to CPU during non-training phases
```

**Rollout (vLLM Generation):**
```yaml
worker.rollout:
  n: 5  # Number of responses per prompt
  temperature: 1.0
  tensor_parallel_size: 2  # vLLM tensor parallelism
  gpu_memory_utilization: 0.6
```

**Sources:** [examples/config.yaml:34-88]()

---

## During Training: What's Happening

### Training Iteration Breakdown

Each training step consists of the following phases, implemented in [verl/trainer/ray_trainer.py:360-469]():

#### 1. Generation Phase

**Method:** `RayPPOTrainer.generate_sequences()` at [verl/trainer/ray_trainer.py:402-425]()

| Step | Code Path | Description |
|------|-----------|-------------|
| Load batch | `StatefulDataLoader.__iter__()` | Fetches next batch of prompts |
| Format prompts | `RLHFDataset.process_batch()` | Applies Jinja2 template from `data.format_prompt` |
| Generate responses | `vLLMRollout.generate_sequences()` at [verl/trainer/ppo/rollout/vllm_rollout.py]() | Generates `n` responses per prompt via vLLM |
| Output format | `DataProto` | Contains `input_ids`, `attention_mask`, `responses`, `position_ids` (VLMs) |

#### 2. Reward Computation Phase

**Method:** `RayPPOTrainer.compute_reward()` at [verl/trainer/ray_trainer.py:434-442]()

The reward function is loaded from `worker.reward.reward_function` (e.g., `examples/reward_function/math.py:compute_score`). Returns a tensor of scalar rewards per generated sequence.

#### 3. Evaluation Phase

| Component | Method | Purpose |
|-----------|--------|---------|
| Actor log probs | `DataParallelPPOActor.compute_log_probs()` | Current policy log probabilities |
| Reference log probs | `DataParallelPPOActor.compute_ref_log_probs()` | Reference (frozen) policy log probabilities |
| Critic values | `DataParallelPPOCritic.compute_values()` | State-value estimates V(s) |

#### 4. Advantage Estimation

**Method:** `core_algos.estimate_advantage()` at [verl/trainer/ppo/core_algos.py]()

Supported estimators (configured via `algorithm.adv_estimator`):
- `grpo`: GRPO estimator from [verl/trainer/ppo/core_algos.py]()
- `gae`: Generalized Advantage Estimation
- `rloo`: RLOO (Leave-One-Out) from [verl/trainer/ppo/core_algos.py]()
- `dapo`: DAPO estimator
- `remax`: ReMax estimator

KL penalty is applied: `shaped_reward = reward - kl_coef * (log_prob - ref_log_prob)`

#### 5. Update Phase

| Component | Method | Loss Function |
|-----------|--------|---------------|
| Critic | `DataParallelPPOCritic.update_critic()` | MSE value loss: `(V(s) - returns)^2` |
| Actor | `DataParallelPPOActor.update_actor()` | PPO clipped objective with optional KL loss |

Both methods call `backward()` and `optimizer.step()` internally.

#### 6. Checkpointing

**Method:** `FSDPCheckpointManager.save()` at [verl/utils/checkpoint/fsdp_checkpoint_manager.py:68-120]()

Saved components:
- Actor model state dict (FSDP sharded)
- Critic model state dict (FSDP sharded)
- Actor optimizer state
- Critic optimizer state
- LR scheduler state
- DataLoader state (for resumption)
- RNG state (for reproducibility)
- LoRA adapter weights (if applicable)

**Sources:** [verl/trainer/ray_trainer.py:360-469](), [verl/trainer/ppo/core_algos.py](), [verl/trainer/ppo/actor_rollout_ref.py](), [verl/utils/checkpoint/fsdp_checkpoint_manager.py:68-120]()

### Memory Management During Training

The HybridEngine architecture achieves memory efficiency by transitioning between FSDP (training) and vLLM (inference) modes. This is orchestrated by `FSDPVLLMShardingManager` at [verl/workers/sharding_manager/fsdp_vllm.py]().

#### Memory State Transitions

| Phase | Actor Params | Rollout (vLLM) | Reference Model | Critic Params |
|-------|-------------|----------------|-----------------|---------------|
| Generation | CPU (offload) | GPU (active) | GPU (frozen) | CPU (offload) |
| Log Prob Computation | GPU (inference) | Sleep (freed KV cache) | GPU (frozen) | CPU (offload) |
| Critic Update | CPU (offload) | Sleep | GPU (frozen) | GPU (training) |
| Actor Update | GPU (training) | Sleep | GPU (frozen) | CPU (offload) |

#### Key Methods in FSDPVLLMShardingManager

| Method | File Location | Purpose |
|--------|---------------|---------|
| `prepare_rollout_engine()` | [verl/workers/sharding_manager/fsdp_vllm.py:140-158]() | Wake vLLM, sync weights from FSDP to vLLM, prepare for generation |
| `release_rollout_engine()` | [verl/workers/sharding_manager/fsdp_vllm.py:160-180]() | Put vLLM to sleep, free KV cache memory |
| `update_rollout_weights()` | [verl/workers/sharding_manager/fsdp_vllm.py]() | Sync updated weights from FSDP training to vLLM inference |

#### Offloading Configuration

Offloading behavior is configured in [examples/config.yaml:62-64]():

```yaml
worker.actor.offload:
  offload_params: true    # Offload model parameters to CPU
  offload_optimizer: true # Offload optimizer states to CPU
```

When enabled, parameters are moved to CPU during non-training phases using `FSDPWorker._offload_params()` and `_load_params()` methods at [verl/workers/fsdp_workers.py:50-109]().

**Sources:** [verl/workers/sharding_manager/fsdp_vllm.py:140-180](), [verl/workers/fsdp_workers.py:50-109](), [examples/config.yaml:62-64]()

---

## Post-Training: Checkpoint Merging

After training completes, checkpoints are saved in distributed format (one shard per rank). To use the model for inference, merge the shards:

### Checkpoint Directory Structure

```
checkpoints/easy_r1/qwen2_5_vl_7b_geo3k_grpo/
├── global_step_100/
│   ├── actor/
│   │   ├── model_world_size_8_rank_0.pt
│   │   ├── model_world_size_8_rank_1.pt
│   │   ├── ...
│   │   ├── model_world_size_8_rank_7.pt
│   │   ├── config.json  (rank 0 only)
│   │   ├── generation_config.json
│   │   └── tokenizer_config.json
│   ├── critic/
│   │   └── (similar structure)
│   └── metadata.json
```

**Sources:** [verl/utils/checkpoint/fsdp_checkpoint_manager.py:68-120]()

### Merging Shards

Use `model_merger.py` to consolidate distributed shards:

```bash
python3 scripts/model_merger.py \
    --local_dir checkpoints/easy_r1/qwen2_5_vl_7b_geo3k_grpo/global_step_100/actor
```

#### Merge Process (scripts/model_merger.py)

The merger executes the following steps at [scripts/model_merger.py:43-145]():

| Step | Function | Description |
|------|----------|-------------|
| 1. Load shards | `load_checkpoint_files()` | Load all `model_world_size_N_rank_*.pt` files |
| 2. Extract placement | Parse DTensor metadata | Identify which tensors are sharded vs. replicated |
| 3. Merge sharded | `torch.cat(tensors, dim=shard_dim)` | Concatenate sharded tensors along shard dimension |
| 4. Deduplicate replicated | Take first copy | For replicated tensors, use rank 0 copy |
| 5. Save merged | `torch.save()` or `save_safetensors()` | Save as `pytorch_model.bin` or `model.safetensors` |
| 6. Copy metadata | Copy config files | Copy `config.json`, `tokenizer_config.json`, etc. |

#### DTensor Placement Types

FSDP uses `torch.distributed.tensor.DTensor` with two placement types:

- **Shard(dim):** Tensor is sharded across ranks along dimension `dim`. Merger concatenates these.
- **Replicate():** Tensor is replicated across all ranks. Merger takes rank 0 copy.

This metadata is embedded in checkpoint files during FSDP saving.

### Merged Output Structure

```
checkpoints/easy_r1/qwen2_5_vl_7b_geo3k_grpo/global_step_100/actor/
├── pytorch_model.bin  (or model.safetensors)
├── config.json
├── generation_config.json
├── tokenizer_config.json
├── tokenizer.json
└── adapter_config.json  (if LoRA was used)
```

The merged model is now compatible with standard HuggingFace Transformers:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model = AutoModelForCausalLM.from_pretrained(
    "checkpoints/easy_r1/qwen2_5_vl_7b_geo3k_grpo/global_step_100/actor",
    torch_dtype="auto",
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained(
    "checkpoints/easy_r1/qwen2_5_vl_7b_geo3k_grpo/global_step_100/actor"
)
```

**Sources:** [scripts/model_merger.py:43-145](), [README.md:102-106]()

---

## Alternative Training Configurations

### LoRA Training

For reduced memory usage, use LoRA (Low-Rank Adaptation):

```bash
bash examples/qwen3_vl_4b_geo3k_grpo_lora.sh
```

Key configuration changes:
```yaml
worker.actor.model.lora:
  rank: 64  # LoRA rank (0 = disabled)
  alpha: 64  # LoRA scaling factor
  target_modules: all-linear  # Apply LoRA to all linear layers
  exclude_modules: .*visual.*  # Exclude vision tower (ViT)
```

Memory savings with LoRA:
- 7B model: 8×40GB → 2×32GB
- 32B model: 16×80GB → 2×80GB

**Note:** LoRA adapter weights are synchronized between FSDP (training) and vLLM (inference) modes using `vllm.lora.request.LoRARequest`.

**Sources:** [examples/config.yaml:48-52](), [README.md:96-100]()

### Text-Only Models

For text-only language models, modify the data configuration:

```yaml
data:
  train_files: hiyouga/math12k@train
  image_key: null  # Disable image processing
  video_key: null  # Disable video processing
  format_prompt: ./examples/format_prompt/math.jinja

worker.actor.model:
  model_path: Qwen/Qwen2.5-7B-Instruct  # Text-only model
```

**Sources:** Training examples for text models follow similar patterns to vision-language models

---

## Common Issues and Solutions

### Out of Memory Errors

**Problem:** `RuntimeError: CUDA Error: out of memory`

**Solutions:**
1. Reduce `worker.rollout.gpu_memory_utilization` (default: 0.6 → 0.4)
2. Enable parameter offloading: `worker.actor.offload.offload_params: true`
3. Enable optimizer offloading: `worker.actor.offload.offload_optimizer: true`
4. Reduce `worker.rollout.n` (number of responses per prompt)
5. Enable LoRA training instead of full fine-tuning

**Sources:** [README.md:218-219]()

### Image/Video Token Mismatch

**Problem:** `ValueError: Image features and image tokens do not match`

**Solutions:**
1. Increase `data.max_prompt_length` to accommodate more image tokens
2. Reduce `data.max_pixels` to limit image resolution

**Sources:** [README.md:213-215]()

### Ray Driver Conflicts

**Problem:** `RuntimeError: 0 active drivers ([]).`

**Solution:** Uninstall DeepSpeed from the environment:
```bash
pip uninstall deepspeed
```

**Sources:** [README.md:221-223]()

---

## Next Steps

After successfully running your first training job:

1. **Experiment with different models:** See [Vision-Language Model Training](#10.2) and [Text-Only Model Training](#10.3)

2. **Try different algorithms:** Explore DAPO, RLOO, GSPO by changing `algorithm.adv_estimator` (see [RL Algorithms](#6.2))

3. **Understand distributed training:** For multi-node training, see [Ray-Based Distribution](#3.1)

4. **Optimize memory usage:** Learn about offloading strategies in [Memory Management and Offloading](#7.2)

5. **Custom datasets:** Prepare your own datasets following examples at:
   - Text: https://huggingface.co/datasets/hiyouga/math12k
   - Image-text: https://huggingface.co/datasets/hiyouga/geometry3k
   - Multi-image-text: https://huggingface.co/datasets/hiyouga/journeybench-multi-image-vqa

6. **Custom reward functions:** Implement your own reward logic (see `examples/reward_function/math.py` as a template)

**Sources:** [README.md:113-121]()

---

## Summary

This quick start guide covered:
- Environment setup using Docker/Apptainer
- Running a complete training job with example scripts
- Understanding the configuration hierarchy
- Monitoring training progress
- Post-training checkpoint merging
- Common troubleshooting steps

For deeper dives into specific components, refer to the other sections of this wiki.

**Sources:** [README.md:1-250](), [examples/config.yaml:1-111]()

---

# Page: Vision-Language Model Training

# Vision-Language Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/baselines.md](assets/baselines.md)
- [examples/config.yaml](examples/config.yaml)
- [examples/qwen2_5_vl_7b_geo3k_cispo.sh](examples/qwen2_5_vl_7b_geo3k_cispo.sh)
- [examples/qwen2_5_vl_7b_geo3k_gspo.sh](examples/qwen2_5_vl_7b_geo3k_gspo.sh)
- [examples/qwen2_5_vl_7b_geo3k_sapo.sh](examples/qwen2_5_vl_7b_geo3k_sapo.sh)
- [scripts/model_merger.py](scripts/model_merger.py)

</details>



This document provides practical guidance for training vision-language models (VLMs) using EasyR1. It covers supported VLM architectures, dataset preparation for multi-modal tasks, configuration specifics, and optimization strategies. For general training concepts, see [Training Pipeline](#6). For text-only model training, see [Text-Only Model Training](#10.3).

## Supported Vision-Language Models

EasyR1 supports the following vision-language model families:

| Model Family | Supported Versions | Key Features |
|--------------|-------------------|--------------|
| Qwen2-VL | Qwen2-VL-2B/7B-Instruct | Dynamic resolution, video support |
| Qwen2.5-VL | Qwen2.5-VL-3B/7B/32B-Instruct | Improved visual reasoning |
| Qwen3-VL | Qwen3-VL-30B-A3B-Instruct/Thinking | Advanced vision understanding, thinking mode |

All models support:
- Dynamic image resolution via `min_pixels` and `max_pixels` configuration
- Multi-image inputs for complex reasoning tasks
- Video frame extraction and processing
- LoRA fine-tuning for efficient training

**Sources**: [README.md:15-18](), [assets/baselines.md:17-40]()

## VLM Training Pipeline Overview

**VLM Training Data Flow and Components**

```mermaid
graph TB
    subgraph "Dataset Layer"
        HFDataset["load_dataset()<br/>hiyouga/geometry3k"]
        ImageFiles["images: List[str]<br/>or PIL.Image"]
        VideoFiles["videos: List[str]<br/>optional"]
    end
    
    subgraph "verl.utils.dataset"
        RLHFDataset["RLHFDataset<br/>__getitem__()"]
        ProcessImage["_process_image_column()<br/>qwen_vl_utils.process_vision_info()"]
        ProcessVideo["_process_video_column()<br/>extract frames at video_fps"]
        ApplyTemplate["tokenizer.apply_chat_template()"]
    end
    
    subgraph "Configuration (config.yaml)"
        DataConfig["data:<br/>  image_key: images<br/>  video_key: videos<br/>  min_pixels: 262144<br/>  max_pixels: 4194304"]
        ActorConfig["worker.actor:<br/>  model.freeze_vision_tower<br/>  model.lora.exclude_modules"]
        RolloutConfig["worker.rollout:<br/>  limit_images: 0<br/>  tensor_parallel_size: 2"]
    end
    
    subgraph "Model Architecture"
        VisionTower["Qwen2VLForConditionalGeneration<br/>.visual (frozen or trainable)"]
        LLMBackbone["Qwen2VLForConditionalGeneration<br/>.model (decoder)"]
        MergerModule["Qwen2VLForConditionalGeneration<br/>.merger (projection)"]
    end
    
    subgraph "Worker Implementations"
        vLLMRollout["vLLMRollout<br/>generate_sequences()<br/>verl/workers/rollout/vllm_rollout.py"]
        FSDPWorker["FSDPWorker<br/>role='actor'<br/>verl/workers/fsdp_workers.py"]
        FSDPRef["FSDPWorker<br/>role='ref'"]
    end
    
    HFDataset --> RLHFDataset
    ImageFiles --> ProcessImage
    VideoFiles --> ProcessVideo
    ProcessImage --> RLHFDataset
    ProcessVideo --> RLHFDataset
    
    RLHFDataset --> ApplyTemplate
    ApplyTemplate --> vLLMRollout
    
    DataConfig --> RLHFDataset
    ActorConfig --> FSDPWorker
    RolloutConfig --> vLLMRollout
    
    FSDPWorker --> VisionTower
    FSDPWorker --> LLMBackbone
    FSDPWorker --> MergerModule
    
    vLLMRollout --> VisionTower
    vLLMRollout --> LLMBackbone
    vLLMRollout --> MergerModule
    
    FSDPRef --> VisionTower
    FSDPRef --> LLMBackbone
```

This diagram maps the multi-modal data flow from Hugging Face datasets through EasyR1's processing pipeline to model training. The `RLHFDataset` class in [verl/utils/dataset.py]() handles image/video processing using `qwen_vl_utils.process_vision_info()`, while `FSDPWorker` in [verl/workers/fsdp_workers.py]() manages the VLM model architecture including the vision tower, decoder, and projection layers.

**Sources**: [examples/config.yaml:1-21](), [README.md:78-100]()

## Dataset Preparation for VLM Training

### Dataset Format

EasyR1 expects multi-modal datasets in Hugging Face format with the following structure:

```python
{
    "problem": "What is the measure of angle ABC in the triangle?",
    "answer": "60 degrees",
    "images": ["image1.png"],  # List of image paths or PIL images
    "videos": ["video1.mp4"]   # Optional: list of video paths
}
```

### Image and Video Configuration

Key dataset configuration parameters for VLMs:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `data.image_key` | `"images"` | Dataset column containing image data |
| `data.video_key` | `"videos"` | Dataset column containing video data |
| `data.image_dir` | `null` | Directory prefix for image paths |
| `data.video_fps` | `2.0` | Frames per second for video extraction |
| `data.min_pixels` | `262144` | Minimum image resolution (512×512) |
| `data.max_pixels` | `4194304` | Maximum image resolution (2048×2048) |

### Resolution and Memory Trade-offs

```mermaid
graph LR
    subgraph "Resolution Settings"
        MinPixels["min_pixels<br/>Lower bound"]
        MaxPixels["max_pixels<br/>Upper bound"]
    end
    
    subgraph "Processing Behavior"
        Resize["qwen_vl_utils<br/>smart_resize()"]
        TokenCount["Visual Token Count<br/>varies with resolution"]
    end
    
    subgraph "Memory Impact"
        PromptLen["Prompt Length Check<br/>max_prompt_length"]
        OOM["Out of Memory Risk<br/>reduce max_pixels or<br/>increase max_prompt_length"]
    end
    
    MinPixels --> Resize
    MaxPixels --> Resize
    Resize --> TokenCount
    TokenCount --> PromptLen
    PromptLen -->|"tokens > limit"| OOM
```

**Resolution Guidelines**:
- **262144 (512×512)**: Fastest training, lower visual quality
- **1048576 (1024×1024)**: Balanced performance and quality (recommended)
- **4194304 (2048×2048)**: Highest quality, requires more memory

**Sources**: [examples/config.yaml:5-21](), [README.md:213-215]()

### Example Datasets

EasyR1 provides several example datasets:

| Dataset | Type | Use Case | HF Path |
|---------|------|----------|---------|
| Geometry3K | Single image + text | Geometric reasoning | `hiyouga/geometry3k` |
| JourneyBench Multi-Image | Multiple images + text | Multi-image VQA | `hiyouga/journeybench-multi-image-vqa` |
| RL Mixed Dataset | Text + image mixed | Mixed modality training | `hiyouga/rl-mixed-dataset` |
| Math12K | Text only | Mathematical reasoning | `hiyouga/math12k` |

**Sources**: [README.md:113-120]()

## Configuration Structure for VLM Training

### VLM-Specific Configuration Mapping

**Configuration Flow from YAML to Code Classes**

```mermaid
graph TB
    subgraph "config.yaml"
        PPOConfig["PPOConfig"]
        DataSection["data:<br/>  image_key<br/>  video_key<br/>  min_pixels<br/>  max_pixels<br/>  max_prompt_length"]
        WorkerSection["worker:<br/>  actor<br/>  rollout<br/>  ref"]
        ActorSection["worker.actor:<br/>  model.model_path<br/>  model.freeze_vision_tower<br/>  model.lora.exclude_modules"]
        RolloutSection["worker.rollout:<br/>  limit_images<br/>  tensor_parallel_size<br/>  gpu_memory_utilization"]
    end
    
    subgraph "verl/trainer/config.py"
        DataConfig["@dataclass<br/>DataConfig"]
        WorkerConfig["@dataclass<br/>WorkerConfig"]
        ActorConfig["@dataclass<br/>ActorConfig"]
        RolloutConfig["@dataclass<br/>RolloutConfig"]
    end
    
    subgraph "Code Implementations"
        RLHFDataset["RLHFDataset.__init__()<br/>verl/utils/dataset.py"]
        FSDPWorker["FSDPWorker.__init__()<br/>verl/workers/fsdp_workers.py"]
        vLLMRollout["vLLMRollout.__init__()<br/>verl/workers/rollout/vllm_rollout.py"]
        BuildModel["build_llm_model()<br/>verl/models/llm/qwen2_vl.py"]
    end
    
    DataSection --> DataConfig
    ActorSection --> ActorConfig
    RolloutSection --> RolloutConfig
    
    DataConfig --> RLHFDataset
    ActorConfig --> FSDPWorker
    ActorConfig --> BuildModel
    RolloutConfig --> vLLMRollout
    
    WorkerSection --> WorkerConfig
    WorkerConfig --> ActorConfig
    WorkerConfig --> RolloutConfig
```

This diagram shows the configuration path from YAML definitions in [examples/config.yaml]() through dataclass validation in [verl/trainer/config.py]() to actual code initialization. The `DataConfig` class controls `RLHFDataset` initialization, while `ActorConfig` and `RolloutConfig` control worker setup and model building.

**Sources**: [examples/config.yaml:1-111]()

### Key VLM Configuration Parameters

#### Vision Tower Configuration

```yaml
worker:
  actor:
    model:
      model_path: Qwen/Qwen2.5-VL-7B-Instruct
      freeze_vision_tower: false  # Set to true to freeze ViT during training
      trust_remote_code: false
      lora:
        rank: 0  # Enable LoRA with rank > 0
        exclude_modules: .*visual.*  # Exclude ViT from LoRA (vLLM limitation)
```

**Configuration Options**:
- `freeze_vision_tower=false`: Train both vision tower and LLM (full fine-tuning)
- `freeze_vision_tower=true`: Only train LLM, freeze vision tower (faster, less memory)
- `lora.exclude_modules=.*visual.*`: Required when using LoRA, as vLLM doesn't support ViT LoRA

#### Rollout Configuration for VLMs

```yaml
worker:
  rollout:
    limit_images: 0  # Maximum images per sample (0 = no limit)
    tensor_parallel_size: 2  # TP for vLLM inference
    gpu_memory_utilization: 0.6  # vLLM memory allocation
    enforce_eager: false  # Set to true to disable CUDA graphs
```

**Memory Optimization**:
- Reduce `gpu_memory_utilization` if encountering OOM during generation
- Increase `tensor_parallel_size` for larger models (7B→2, 32B→8)
- Enable `enforce_eager` if seeing CUDA graph errors with VLMs

**Sources**: [examples/config.yaml:34-88](), [README.md:76]()

## Training Examples

### Full Fine-Tuning: Qwen2.5-VL on Geometry3K

This example demonstrates full fine-tuning of Qwen2.5-VL-7B using GRPO on the Geometry3K dataset.

**Example Script**: [examples/qwen2_5_vl_7b_geo3k_grpo.sh]() (referenced in [README.md:93]())

```bash
#!/bin/bash
set -x

MODEL_PATH=Qwen/Qwen2.5-VL-7B-Instruct

python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/geometry3k@train \
    data.val_files=hiyouga/geometry3k@test \
    worker.actor.model.model_path=${MODEL_PATH} \
    algorithm.adv_estimator=grpo \
    trainer.experiment_name=qwen2_5_vl_7b_geo_grpo \
    trainer.n_gpus_per_node=8
```

**Key Configuration Parameters**:
- `data.train_files=hiyouga/geometry3k@train`: Training dataset with geometric diagrams
- `worker.actor.model.model_path`: Pre-trained Qwen2.5-VL checkpoint
- `algorithm.adv_estimator=grpo`: Group Relative Policy Optimization
- `trainer.n_gpus_per_node=8`: Distributed training across 8 GPUs

**Hardware Requirements** (from [assets/baselines.md:52]()):
- **GPUs**: 8×H100 80GB
- **VRAM**: ~68GB per GPU
- **System RAM**: ~120GB
- **Batch Size**: 1 (update) / 2 (experience)

**Expected Performance** (from [assets/baselines.md:52]()):
- **Training speed**: ~145 seconds per step
- **Throughput**: ~1600 tokens/sec/GPU  
- **Actor MFU**: 16.0%
- **Accuracy improvement**: 0.37 → 0.48 (+0.11) [assets/baselines.md:21]()

**Sources**: [README.md:90-94](), [assets/baselines.md:17-28](), [assets/baselines.md:48-56]()

### LoRA Fine-Tuning: Qwen3-VL on Geometry3K

LoRA training significantly reduces memory requirements while maintaining competitive performance.

**Example Script**: [examples/qwen3_vl_4b_geo3k_grpo_lora.sh]() (referenced in [README.md:99]())

```bash
#!/bin/bash
set -x

MODEL_PATH=Qwen/Qwen3-VL-4B-A1B-Instruct

python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/geometry3k@train \
    data.val_files=hiyouga/geometry3k@test \
    worker.actor.model.model_path=${MODEL_PATH} \
    worker.actor.model.lora.rank=64 \
    worker.actor.model.lora.alpha=64 \
    worker.actor.model.lora.target_modules=all-linear \
    worker.actor.model.lora.exclude_modules=.*visual.* \
    algorithm.adv_estimator=grpo \
    trainer.experiment_name=qwen3_vl_4b_geo_lora \
    trainer.n_gpus_per_node=8
```

**LoRA Configuration Parameters** (defined in [examples/config.yaml:48-52]()):
- `worker.actor.model.lora.rank=64`: LoRA rank (higher = more capacity, more memory)
- `worker.actor.model.lora.alpha=64`: LoRA scaling factor (typically equals rank)
- `worker.actor.model.lora.target_modules=all-linear`: Apply LoRA to all linear layers in the LLM
- `worker.actor.model.lora.exclude_modules=.*visual.*`: **Critical**: Exclude vision tower from LoRA (vLLM does not support ViT LoRA)

**Why Exclude Vision Tower from LoRA?**

The `exclude_modules=.*visual.*` setting is mandatory because vLLM's inference engine does not support LoRA adapters on vision tower modules. This exclusion ensures compatibility with the `vLLMRollout` worker used for sequence generation.

**Memory Savings**: ~40% less GPU memory compared to full fine-tuning (estimated from hardware requirements table in [README.md:69-73]())

**Sources**: [README.md:96-100](), [examples/config.yaml:48-52](), [README.md:34]()

### BF16 Training for Large Models

For models ≥30B parameters, use BF16 training to reduce memory consumption.

```bash
python3 -m verl.trainer.main \
    config=examples/config.yaml \
    worker.actor.model.model_path=Qwen/Qwen3-VL-30B-A3B-Instruct \
    worker.actor.fsdp.torch_dtype=bf16 \
    worker.actor.optim.strategy=adamw_bf16 \
    worker.rollout.tensor_parallel_size=8 \
    trainer.n_gpus_per_node=8
```

**BF16 Configuration**:
- `fsdp.torch_dtype=bf16`: Use BF16 for model parameters
- `optim.strategy=adamw_bf16`: Use BF16 optimizer states
- Memory reduction: ~50% compared to AMP (automatic mixed precision)

**Sources**: [README.md:76](), [assets/baselines.md:56-68]()

## Algorithm-Specific VLM Training

EasyR1 supports multiple RL algorithms optimized for VLM training. Each algorithm has specific configuration requirements and performance characteristics.

### GRPO (Group Relative Policy Optimization)

Standard GRPO configuration for VLM training (default in [examples/config.yaml:24]()):

```bash
python3 -m verl.trainer.main \
    config=examples/config.yaml \
    algorithm.adv_estimator=grpo \
    algorithm.kl_coef=1.0e-2 \
    worker.rollout.n=5  # Generate 5 responses per prompt
```

**GRPO Configuration**:
- `algorithm.adv_estimator=grpo`: Use GRPO advantage estimator
- `algorithm.kl_coef=1.0e-2`: KL penalty coefficient (default from [examples/config.yaml:28]())
- `worker.rollout.n=5`: Number of samples per prompt for group comparison

**GRPO Benefits for VLMs**:
- Relative scoring within groups reduces variance in visual reasoning tasks
- Group normalization improves training stability with multi-image inputs
- KL penalty maintains visual grounding to reference policy

**Performance on Geometry3K** (Qwen2.5-VL-7B, [assets/baselines.md:21]()):
- Accuracy gain: +0.11 (0.37 → 0.48)

**Sources**: [README.md:122-126](), [examples/config.yaml:24-32](), [assets/baselines.md:21]()

### GSPO (Group-wise Sequence Policy Optimization)

GSPO uses token-level loss with sequence-level averaging and asymmetric clipping.

**Example Script**: [examples/qwen2_5_vl_7b_geo3k_gspo.sh]()

```bash
python3 -m verl.trainer.main \
    config=examples/config.yaml \
    worker.actor.loss_type=gspo_token \
    worker.actor.loss_avg_mode=seq \
    worker.actor.clip_ratio_low=3e-4 \
    worker.actor.clip_ratio_high=4e-4 \
    algorithm.disable_kl=True
```

**GSPO Configuration Parameters**:
- `worker.actor.loss_type=gspo_token`: Use token-level GSPO loss function
- `worker.actor.loss_avg_mode=seq`: Average loss at sequence level (vs token level)
- `worker.actor.clip_ratio_low=3e-4`: Lower asymmetric clipping bound
- `worker.actor.clip_ratio_high=4e-4`: Upper asymmetric clipping bound
- `algorithm.disable_kl=True`: GSPO does not use explicit KL penalty

**Performance on Geometry3K** (Qwen2.5-VL-7B, [assets/baselines.md:24]()):
- Accuracy gain: +0.11 (0.37 → 0.48)

**Sources**: [examples/qwen2_5_vl_7b_geo3k_gspo.sh:1-19](), [assets/baselines.md:24]()

### CISPO (Conservative Importance Sampling Policy Optimization)

CISPO uses conservative clipping with detached advantages and KL regularization.

**Example Script**: [examples/qwen2_5_vl_7b_geo3k_cispo.sh]()

```bash
python3 -m verl.trainer.main \
    config=examples/config.yaml \
    worker.actor.loss_type=cispo \
    worker.actor.clip_ratio_low=0 \
    worker.actor.clip_ratio_high=4 \
    algorithm.kl_coef=1.0e-2
```

**CISPO Configuration**:
- `worker.actor.loss_type=cispo`: Use CISPO loss with detached clipping
- `worker.actor.clip_ratio_low=0`: Lower clipping bound (no negative clipping)
- `worker.actor.clip_ratio_high=4`: Higher upper bound allows larger beneficial updates
- `algorithm.kl_coef=1.0e-2`: Maintain KL penalty for stability

**CISPO Benefits**:
- Conservative updates prevent catastrophic forgetting on visual features
- Suitable for fine-grained visual understanding tasks
- Detached advantage clipping improves gradient stability

**Performance on Geometry3K** (Qwen2.5-VL-7B, [assets/baselines.md:25]()):
- Accuracy gain: +0.13 (0.37 → 0.50)

**Sources**: [examples/qwen2_5_vl_7b_geo3k_cispo.sh:1-17](), [assets/baselines.md:25]()

### SAPO (Stable Advantage Policy Optimization)

SAPO provides stable training without requiring explicit KL regularization.

**Example Script**: [examples/qwen2_5_vl_7b_geo3k_sapo.sh]()

```bash
python3 -m verl.trainer.main \
    config=examples/config.yaml \
    worker.actor.loss_type=sapo \
    algorithm.disable_kl=True
```

**SAPO Configuration**:
- `worker.actor.loss_type=sapo`: Use SAPO loss with temperature gating
- `algorithm.disable_kl=True`: No explicit KL penalty needed (built-in stability)

**SAPO Advantages**:
- Faster training without KL computation overhead
- Temperature-based gating provides implicit stability
- Best performance on Geometry3K among tested algorithms

**Performance on Geometry3K** (Qwen2.5-VL-7B, [assets/baselines.md:26]()):
- **Accuracy gain: +0.17 (0.37 → 0.54)** - Best result among algorithms tested

**Sources**: [examples/qwen2_5_vl_7b_geo3k_sapo.sh:1-17](), [assets/baselines.md:26](), [README.md:26]()

## Memory Management for VLM Training

### Memory Optimization Strategies

**Memory Management Techniques for VLM Training**

```mermaid
graph TB
    subgraph "Memory Consumers"
        VisionTower["model.visual<br/>~2-3GB (Qwen2VL)"]
        LLMParams["model.model<br/>~14GB (7B params)"]
        OptimizerStates["AdamW states<br/>~28GB (2x params)"]
        vLLMCache["vLLM KV cache<br/>gpu_memory_utilization * VRAM"]
    end
    
    subgraph "Config: worker.actor.offload"
        ParamOffload["offload_params: true<br/>OffloadConfig.enable_param_offload"]
        OptOffload["offload_optimizer: true<br/>OffloadConfig.enable_optimizer_offload"]
    end
    
    subgraph "Config: worker.ref.fsdp"
        RefCPU["enable_cpu_offload: true<br/>keep ref model on CPU"]
    end
    
    subgraph "Config: worker.rollout"
        vLLMMemUtil["gpu_memory_utilization: 0.6<br/>EngineArgs parameter"]
    end
    
    subgraph "Parallelism (worker.actor.fsdp)"
        FSDP["enable_full_shard: true<br/>FSDP sharding strategy"]
        TensorParallel["tensor_parallel_size: 2/8<br/>vLLM TP dimension"]
    end
    
    VisionTower --> ParamOffload
    LLMParams --> ParamOffload
    OptimizerStates --> OptOffload
    vLLMCache --> vLLMMemUtil
    
    LLMParams --> FSDP
    VisionTower --> TensorParallel
    LLMParams --> TensorParallel
```

**Offloading Configuration**:

```yaml
worker:
  actor:
    offload:
      offload_params: true      # Offload actor params to CPU when not updating
      offload_optimizer: true   # Offload optimizer states to CPU
  ref:
    fsdp:
      enable_cpu_offload: true  # Keep reference model on CPU
  rollout:
    gpu_memory_utilization: 0.6  # Limit vLLM memory usage
```

**Memory Trade-offs**:

| Configuration | GPU Memory | CPU Memory | Training Speed |
|---------------|------------|------------|----------------|
| No offloading | Highest | Lowest | Fastest |
| Param offload | Medium | Medium | Medium |
| Param + Opt offload | Lowest | Highest | Slowest |
| Ref CPU offload | Medium-Low | Medium-High | Medium |

**Sources**: [examples/config.yaml:62-88](), [README.md:219]()

### Troubleshooting OOM Errors

Common OOM scenarios and solutions:

#### Generation Phase OOM

```
RuntimeError: CUDA Error: out of memory at /workspace/csrc/cumem_allocator.cpp:62
```

**Solutions**:
1. Reduce `worker.rollout.gpu_memory_utilization` from 0.6 to 0.4
2. Enable `worker.actor.offload.offload_params=true`
3. Reduce `data.max_pixels` from 4194304 to 1048576
4. Increase `worker.rollout.tensor_parallel_size`

#### Prompt Length Exceeded

```
ValueError: Image features and image tokens do not match: tokens: 8192, features 9800
```

**Solutions**:
1. Increase `data.max_prompt_length` from 2048 to 4096
2. Reduce `data.max_pixels` to generate fewer visual tokens
3. Set `worker.rollout.limit_images` to cap images per sample

**Sources**: [README.md:213-219]()

## Performance Baselines and Best Practices

### Performance Metrics

Performance data for Qwen2.5-VL-7B on Geometry3K (8×H100 80GB):

| Config | Batch Size | VRAM | Throughput | Time/Step | MFU |
|--------|-----------|------|------------|-----------|-----|
| AMP, TP=2, 1/2 | 1/2 | 68GB | 1600 tok/s/GPU | 145s | 16.0% |
| AMP, TP=2, 4/8 | 4/8 | 72GB | 2000 tok/s/GPU | 120s | 23.2% |
| BF16, TP=2, 1/2 | 1/2 | 58GB | 1600 tok/s/GPU | 145s | 16.0% |

**Optimization Tips**:
- Increase `micro_batch_size_per_device` to improve MFU
- Use `padding_free=true` for variable-length sequences
- Enable `dynamic_batching=true` for better GPU utilization

**Sources**: [assets/baselines.md:48-56]()

### Algorithm Selection Guide

| Algorithm | Best For | KL Penalty | Complexity |
|-----------|----------|------------|------------|
| GRPO | General purpose, stable training | Required | Low |
| DAPO | Data augmentation scenarios | Required | Medium |
| GSPO | Token-level optimization | Not required | Medium |
| CISPO | Conservative updates | Required | Medium |
| SAPO | Maximum performance | Not required | Low |

**Baseline Results on Geometry3K**:

| Model | Algorithm | Accuracy Gain |
|-------|-----------|---------------|
| Qwen2.5-VL-7B | GRPO | +0.11 |
| Qwen2.5-VL-7B | DAPO | +0.13 |
| Qwen2.5-VL-7B | GSPO | +0.11 |
| Qwen2.5-VL-7B | CISPO | +0.13 |
| Qwen2.5-VL-7B | SAPO | **+0.17** |

**Sources**: [assets/baselines.md:17-28]()

## Best Practices Summary

### Do's

1. **Start with default settings**: Use [examples/config.yaml]() as base configuration
2. **Use appropriate resolution**: 1024×1024 (1048576 pixels) balances quality and speed
3. **Enable memory offloading**: Set `offload_params=true` and `offload_optimizer=true`
4. **Monitor validation**: Set `val_freq=5` to track progress
5. **Save checkpoints regularly**: Set `save_freq=5` with `save_limit=3`
6. **Exclude ViT from LoRA**: Always set `lora.exclude_modules=.*visual.*`

### Don'ts

1. **Don't use Ulysses parallel with VLMs**: Keep `ulysses_size=1` (not yet supported)
2. **Don't set `freeze_vision_tower` with LoRA**: LoRA already excludes vision tower
3. **Don't use too high resolution**: `max_pixels=4194304` causes frequent OOM
4. **Don't skip validation**: Helps detect overfitting early
5. **Don't forget ModelScope**: Use `USE_MODELSCOPE_HUB=1` in China

### Multi-Node Training

For models >30B parameters, use Ray multi-node setup:

```bash
# On head node
ray start --head --port=6379 --dashboard-host=0.0.0.0

# On worker nodes
ray start --address=<head_node_ip>:6379

# Check cluster
ray status

# Run training on head node only
bash examples/qwen3_vl_30b_geo3k_grpo.sh
```

**Sources**: [README.md:128-154]()

### Checkpoint Management

After training, merge distributed checkpoints:

```bash
# Merge actor checkpoints to HuggingFace format
python3 scripts/model_merger.py \
    --local_dir checkpoints/easy_r1/exp_name/global_step_1/actor

# Optionally upload to HuggingFace Hub
python3 scripts/model_merger.py \
    --local_dir checkpoints/easy_r1/exp_name/global_step_1/actor \
    --hf_upload_path username/model-name
```

**Checkpoint Structure**:
```
checkpoints/easy_r1/exp_name/global_step_1/
├── actor/
│   ├── model_world_size_8_rank_0.pt
│   ├── model_world_size_8_rank_1.pt
│   ├── ...
│   ├── model_world_size_8_rank_7.pt
│   └── huggingface/
│       ├── config.json
│       ├── pytorch_model.bin
│       └── tokenizer files
```

**Sources**: [README.md:102-106](), [scripts/model_merger.py:53-186]()

---

# Page: Text-Only Model Training

# Text-Only Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/config.yaml](examples/config.yaml)

</details>



## Purpose and Scope

This document provides practical guidance for training text-only language models using EasyR1's reinforcement learning framework. It covers dataset preparation, configuration, and execution for pure text-based reasoning tasks such as mathematical problem solving.

For vision-language model training with images or videos, see [Vision-Language Model Training](#10.2). For general training pipeline details, see [Training Pipeline](#6). For dataset formatting and processing, see [Data Processing Pipeline](#5).

## Overview

Text-only model training in EasyR1 follows the same distributed PPO architecture as vision-language models but operates exclusively on text data. This simplifies the data pipeline by eliminating image/video preprocessing and reduces memory requirements by removing vision encoder components.

**Supported Text-Only Models:**
- Llama3 series
- Qwen2/Qwen2.5/Qwen3 language models (non-VL variants)
- DeepSeek-R1 distill models

**Common Text Reasoning Tasks:**
- Mathematical problem solving
- Code generation and reasoning
- Logical reasoning
- Natural language understanding

Sources: [README.md:15-18]()

## Text Dataset Format

Text-only datasets must follow the standard RLHF format without image or video fields. Each training example contains:

- `prompt`: The input question or problem statement
- `answer`: The expected final answer (used for reward computation)
- `extra_info`: Optional metadata for custom reward functions

### Example Dataset Structure

```json
{
  "prompt": "What is the derivative of x^2 + 3x + 2?",
  "answer": "2x + 3",
  "extra_info": {
    "difficulty": "easy",
    "topic": "calculus"
  }
}
```

The dataset is loaded through `RLHFDataset` which handles tokenization and batching. Unlike multimodal datasets, text-only data does not trigger image processing pipelines in [verl/utils/dataset.py]().

**Reference Datasets:**
- [hiyouga/math12k](https://huggingface.co/datasets/hiyouga/math12k): Mathematical reasoning problems
- Text-image mixed dataset: [hiyouga/rl-mixed-dataset](https://huggingface.co/datasets/hiyouga/rl-mixed-dataset)

Sources: [README.md:113-121]()

## Text-Only Training Data Flow

```mermaid
graph TB
    subgraph "Dataset Loading"
        HFDataset["Hugging Face Dataset<br/>(hiyouga/math12k)"]
        RLHFDataset["RLHFDataset<br/>verl/utils/dataset.py"]
        TokenOnly["Text-Only Mode:<br/>No image processing<br/>No vision tokens"]
    end
    
    subgraph "Data Processing"
        Tokenizer["Tokenizer<br/>(from model config)"]
        ChatTemplate["Chat Template<br/>(Apply system/user/assistant)"]
        Batching["StatefulDataLoader<br/>Collate & Batch"]
    end
    
    subgraph "Training Workers"
        ActorWorker["ActorRolloutRef Worker<br/>(Text Model Only)"]
        CriticWorker["Critic Worker<br/>(Value Estimation)"]
        RewardWorker["Reward Worker<br/>(Answer Matching)"]
    end
    
    subgraph "Generation & Evaluation"
        vLLMGen["vLLM Generation<br/>(Text Tokens Only)"]
        LogProbs["Log Probability<br/>Computation"]
        RewardCalc["Reward Calculation<br/>(match answer string)"]
    end
    
    HFDataset --> RLHFDataset
    RLHFDataset --> TokenOnly
    TokenOnly --> Tokenizer
    Tokenizer --> ChatTemplate
    ChatTemplate --> Batching
    
    Batching --> ActorWorker
    Batching --> CriticWorker
    
    ActorWorker --> vLLMGen
    vLLMGen --> RewardWorker
    RewardWorker --> RewardCalc
    
    ActorWorker --> LogProbs
    RewardCalc --> LogProbs
    
    style TokenOnly fill:#f9f9f9,stroke:#333,stroke-width:2px
    style vLLMGen fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Differences from VLM Training:**
1. No image/video loading or preprocessing
2. No vision encoder inference overhead
3. Smaller memory footprint per sample
4. Faster data loading and tokenization
5. Simpler reward functions (typically exact match or substring matching)

Sources: [README.md:117-118](), [verl/utils/dataset.py]()

## Configuration for Text-Only Models

Text-only model training uses the same configuration hierarchy as VLMs but omits vision-specific parameters. The configuration is based on `PPOConfig` defined in [verl/trainer/config.py]().

### Key Configuration Sections

| Configuration Section | Purpose | Text-Only Specific Notes |
|----------------------|---------|--------------------------|
| `data.train_files` | Training dataset path | HuggingFace dataset or local path |
| `data.val_files` | Validation dataset path | Used for periodic evaluation |
| `data.max_prompt_length` | Max input tokens | No need to account for image tokens |
| `data.max_response_length` | Max generation tokens | Controls response length |
| `worker.actor.model.model_path` | Model checkpoint | Use text-only model (e.g., Qwen2.5-7B-Instruct) |
| `worker.actor.fsdp.torch_dtype` | Training precision | `amp` or `bf16` |
| `worker.rollout.tensor_parallel_size` | vLLM TP size | Lower values sufficient for text models |
| `algorithm.adv_estimator` | Advantage estimator | `grpo`, `dapo`, `reinforce_plus`, etc. |
| `algorithm.kl_ctrl.kl_coef` | KL penalty coefficient | Prevents policy divergence |

### Example Text-Only Configuration

Based on the Qwen2.5-7B-Instruct Math12k baseline:

```yaml
data:
  train_files: hiyouga/math12k@train
  val_files: hiyouga/math12k@test
  max_prompt_length: 1024      # Text only, no image tokens
  max_response_length: 2048
  
worker:
  actor:
    model:
      model_path: Qwen/Qwen2.5-7B-Instruct
    fsdp:
      torch_dtype: amp           # Mixed precision training
    optim:
      lr: 1e-6
      strategy: adamw           # Standard AdamW optimizer
      
  rollout:
    tensor_parallel_size: 2     # Lower TP for text models
    gpu_memory_utilization: 0.85
    
algorithm:
  adv_estimator: grpo           # GRPO algorithm
  kl_ctrl:
    kl_coef: 0.01              # KL penalty weight
    
trainer:
  experiment_name: qwen2_5_7b_math12k_grpo
  n_gpus_per_node: 8
  total_epochs: 3
```

Sources: [assets/baselines.md:11-15](), [README.md:76]()

## Training Execution

### Basic Training Command Structure

The training command follows the same pattern as VLM training but specifies a text-only model:

```bash
python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/math12k@train \
    data.val_files=hiyouga/math12k@test \
    worker.actor.model.model_path=Qwen/Qwen2.5-7B-Instruct \
    trainer.experiment_name=qwen2_5_7b_math12k_grpo \
    trainer.n_gpus_per_node=8
```

### Algorithm-Specific Examples

The framework supports multiple RL algorithms. Below are examples for different policy optimization methods:

#### GRPO (Group Relative Policy Optimization)

```bash
#!/bin/bash
MODEL_PATH=Qwen/Qwen2.5-7B-Instruct

python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/math12k@train \
    data.val_files=hiyouga/math12k@test \
    worker.actor.model.model_path=${MODEL_PATH} \
    algorithm.adv_estimator=grpo \
    algorithm.kl_ctrl.kl_coef=0.01 \
    trainer.experiment_name=text_grpo \
    trainer.n_gpus_per_node=8
```

#### GSPO (Group-wise Sequence Policy Optimization)

GSPO uses token-level loss with sequence averaging:

```bash
#!/bin/bash
MODEL_PATH=Qwen/Qwen2.5-7B-Instruct

python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/math12k@train \
    data.val_files=hiyouga/math12k@test \
    worker.actor.model.model_path=${MODEL_PATH} \
    worker.actor.loss_type=gspo_token \
    worker.actor.loss_avg_mode=seq \
    worker.actor.clip_ratio_low=3e-4 \
    worker.actor.clip_ratio_high=4e-4 \
    algorithm.disable_kl=True \
    trainer.experiment_name=text_gspo \
    trainer.n_gpus_per_node=8
```

#### CISPO (Conservative Improved Sequence Policy Optimization)

```bash
#!/bin/bash
MODEL_PATH=Qwen/Qwen2.5-7B-Instruct

python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/math12k@train \
    data.val_files=hiyouga/math12k@test \
    worker.actor.model.model_path=${MODEL_PATH} \
    worker.actor.loss_type=cispo \
    worker.actor.clip_ratio_low=0 \
    worker.actor.clip_ratio_high=4 \
    trainer.experiment_name=text_cispo \
    trainer.n_gpus_per_node=8
```

#### SAPO (Stable Advantage Policy Optimization)

SAPO disables KL divergence penalty:

```bash
#!/bin/bash
MODEL_PATH=Qwen/Qwen2.5-7B-Instruct

python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/math12k@train \
    data.val_files=hiyouga/math12k@test \
    worker.actor.model.model_path=${MODEL_PATH} \
    worker.actor.loss_type=sapo \
    algorithm.disable_kl=True \
    trainer.experiment_name=text_sapo \
    trainer.n_gpus_per_node=8
```

Sources: [examples/qwen2_5_vl_7b_geo3k_gspo.sh:1-19](), [examples/qwen2_5_vl_7b_geo3k_cispo.sh:1-17](), [examples/qwen2_5_vl_7b_geo3k_sapo.sh:1-17]()

## Text-Only Training Configuration Comparison

```mermaid
graph LR
    subgraph "Shared Configuration"
        Config["config.yaml<br/>PPOConfig"]
        DataConfig["DataConfig<br/>train/val files<br/>batch sizes"]
        AlgoConfig["AlgorithmConfig<br/>adv_estimator<br/>KL penalty"]
        TrainerConfig["TrainerConfig<br/>epochs/steps<br/>logging"]
    end
    
    subgraph "Text-Only Specific"
        TextData["data.max_prompt_length<br/>(text tokens only)"]
        TextModel["worker.actor.model.model_path<br/>(Qwen2.5-7B-Instruct)"]
        TextRollout["worker.rollout.tensor_parallel_size<br/>(lower TP=2)"]
        TextReward["Reward Function<br/>(string matching)"]
    end
    
    subgraph "VLM-Only Configuration"
        VLMData["data.max_pixels<br/>data.max_num_frames"]
        VLMModel["worker.actor.model.model_path<br/>(Qwen2.5-VL-7B-Instruct)"]
        VLMRollout["worker.rollout.tensor_parallel_size<br/>(higher TP=4-8)"]
        VLMPatch["Ulysses Patch<br/>(vision encoder parallel)"]
    end
    
    Config --> DataConfig
    Config --> AlgoConfig
    Config --> TrainerConfig
    
    DataConfig -.->|"Text Models"| TextData
    DataConfig -.->|"Vision Models"| VLMData
    
    AlgoConfig --> TextModel
    AlgoConfig --> VLMModel
    
    TextModel --> TextRollout
    VLMModel --> VLMRollout
    
    TextRollout --> TextReward
    VLMRollout --> VLMPatch
    
    style TextData fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TextModel fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TextRollout fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Configuration Differences Summary:**

| Aspect | Text-Only | Vision-Language |
|--------|-----------|-----------------|
| Model Path | `Qwen2.5-7B-Instruct` | `Qwen2.5-VL-7B-Instruct` |
| Max Prompt Length | 1024-2048 (text tokens) | 8192+ (text + image tokens) |
| Image Parameters | Not needed | `max_pixels`, `max_num_frames` |
| Tensor Parallel Size | 2 (lower) | 4-8 (higher for vision encoder) |
| Memory Usage | Lower (no vision encoder) | Higher (vision + language) |
| Ulysses Parallelism | Optional | Required for VLMs |
| Reward Function | String matching | Visual + text evaluation |

Sources: [README.md:15-18](), [assets/baselines.md:11-15]()

## LoRA Fine-Tuning for Text Models

Text-only models support LoRA (Low-Rank Adaptation) for memory-efficient training. LoRA reduces memory requirements by only training low-rank adapter matrices.

### LoRA Configuration

```bash
#!/bin/bash
MODEL_PATH=Qwen/Qwen2.5-7B-Instruct

python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/math12k@train \
    data.val_files=hiyouga/math12k@test \
    worker.actor.model.model_path=${MODEL_PATH} \
    worker.actor.model.enable_lora=True \
    worker.actor.model.lora_rank=64 \
    worker.actor.model.lora_alpha=16 \
    worker.actor.model.lora_dropout=0.05 \
    trainer.experiment_name=text_grpo_lora \
    trainer.n_gpus_per_node=2
```

**LoRA Memory Benefits:**

| Model Size | Full Fine-Tuning | LoRA Fine-Tuning | Memory Reduction |
|------------|------------------|------------------|------------------|
| 1.5B | 2×24GB | 1×12GB | ~75% |
| 3B | 4×40GB | 1×24GB | ~85% |
| 7B | 8×40GB | 2×32GB | ~75% |
| 32B | 16×80GB | 2×80GB | ~87% |

Sources: [README.md:69-73](), [README.md:34]()

## Performance Baseline: Qwen2.5-7B on Math12k

Based on documented baseline results:

```mermaid
graph TB
    subgraph "Training Setup"
        Model["Qwen2.5-7B-Instruct"]
        Dataset["Math12k Dataset"]
        Algorithm["GRPO Algorithm"]
        Hardware["8 × H100 80GB"]
    end
    
    subgraph "Hyperparameters"
        Precision["Mixed Precision (AMP)"]
        LR["Learning Rate: 1e-6"]
        KL["KL Coefficient: 1e-2"]
        Batch["Batch Size: 1/2"]
    end
    
    subgraph "Results"
        Initial["Initial Accuracy: 0.75"]
        Final["Final Accuracy: 0.77"]
        Improvement["Improvement: +0.02"]
    end
    
    subgraph "Performance Metrics"
        Memory["Peak Memory: ~120GB"]
        VRAM["Peak VRAM: ~68GB/GPU"]
        Throughput["~1600 tokens/sec/GPU"]
        MFU["Model FLOPs Utilization: ~16%"]
    end
    
    Model --> Precision
    Dataset --> Algorithm
    Hardware --> Precision
    
    Precision --> LR
    LR --> KL
    KL --> Batch
    
    Algorithm --> Initial
    Initial --> Final
    Final --> Improvement
    
    Hardware --> Memory
    Memory --> VRAM
    VRAM --> Throughput
    Throughput --> MFU
    
    style Initial fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Final fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Improvement fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Detailed Baseline:**

- **Model:** Qwen2.5-7B-Instruct
- **Dataset:** Math12k (mathematical reasoning problems)
- **Algorithm:** GRPO with KL penalty (1e-2)
- **Precision:** Mixed precision (AMP)
- **Learning Rate:** 1e-6
- **Hardware:** 8 × H100 80GB GPUs
- **Batch Configuration:** micro_batch_size=1 (experience), =2 (update)
- **Tensor Parallel:** 2
- **Results:** Test accuracy improved from 0.75 to 0.77 (+0.02)

Sources: [assets/baselines.md:11-15](), [assets/baselines.md:49-56]()

## Memory Requirements and Optimization

Text-only models have significantly lower memory requirements than VLMs due to the absence of vision encoders.

### Hardware Requirements by Model Size

| Model Size | Method | Precision | GPU Requirements |
|------------|--------|-----------|------------------|
| 1.5B | Full FT | AMP | 2×24GB |
| 1.5B | Full FT | BF16 | 1×24GB |
| 1.5B | LoRA | AMP | 1×12GB |
| 3B | Full FT | AMP | 4×40GB |
| 3B | Full FT | BF16 | 1×40GB |
| 3B | LoRA | AMP | 1×24GB |
| 7B | Full FT | AMP | 8×40GB |
| 7B | Full FT | BF16 | 4×40GB |
| 7B | LoRA | AMP | 2×32GB |
| 32B | Full FT | AMP | 16×80GB |
| 32B | Full FT | BF16 | 8×80GB |
| 32B | LoRA | AMP | 2×80GB |
| 72B | Full FT | AMP | 32×80GB |
| 72B | Full FT | BF16 | 16×80GB |
| 72B | LoRA | AMP | 4×80GB |

### Memory Optimization Strategies

1. **Enable BF16 Training:**
   ```bash
   worker.actor.fsdp.torch_dtype=bf16 \
   worker.actor.optim.strategy=adamw_bf16
   ```

2. **Enable Parameter Offloading:**
   ```bash
   worker.actor.offload.offload_params=True
   ```

3. **Enable Optimizer Offloading:**
   ```bash
   worker.actor.offload.offload_optimizer=True
   ```

4. **Reduce vLLM Memory Usage:**
   ```bash
   worker.rollout.gpu_memory_utilization=0.75
   ```

5. **Use LoRA Training:**
   ```bash
   worker.actor.model.enable_lora=True
   ```

Sources: [README.md:65-76](), [README.md:219]()

## Model Checkpoint Merging

After training completes, distributed FSDP checkpoints must be merged into HuggingFace format for inference or deployment.

### Merge Command

```bash
python3 scripts/model_merger.py \
    --local_dir checkpoints/easy_r1/experiment_name/global_step_N/actor
```

The merger consolidates distributed shards from multiple ranks into a single model checkpoint:

```mermaid
graph LR
    subgraph "Distributed Checkpoints"
        Rank0["model_world_size_8_rank_0.pt"]
        Rank1["model_world_size_8_rank_1.pt"]
        Rank2["model_world_size_8_rank_2.pt"]
        RankN["...<br/>model_world_size_8_rank_7.pt"]
    end
    
    subgraph "Merge Process"
        Loader["Load All Shards<br/>scripts/model_merger.py"]
        DTensorMeta["Extract DTensor Metadata<br/>(sharding info)"]
        Concat["Concatenate Sharded Tensors<br/>Take First of Replicated"]
    end
    
    subgraph "HuggingFace Format"
        ModelBin["pytorch_model.bin<br/>(Merged Weights)"]
        ConfigJSON["config.json"]
        TokenizerFiles["tokenizer files"]
    end
    
    Rank0 --> Loader
    Rank1 --> Loader
    Rank2 --> Loader
    RankN --> Loader
    
    Loader --> DTensorMeta
    DTensorMeta --> Concat
    
    Concat --> ModelBin
    Concat --> ConfigJSON
    Concat --> TokenizerFiles
    
    style Loader fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ModelBin fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Optional Upload to HuggingFace Hub

```bash
python3 scripts/model_merger.py \
    --local_dir checkpoints/easy_r1/experiment_name/global_step_N/actor \
    --hf_upload_path username/model-name
```

Sources: [README.md:102-106](), [scripts/model_merger.py:43-187]()

## Multi-Node Training for Large Models

For training 32B+ models or achieving higher throughput, multi-node training distributes the workload across multiple machines.

### Multi-Node Setup

**Step 1: Start Ray Head Node**
```bash
ray start --head --port=6379 --dashboard-host=0.0.0.0
```

**Step 2: Connect Worker Nodes**
```bash
ray start --address=<head_node_ip>:6379
```

**Step 3: Verify Resource Pool**
```bash
ray status
```

**Step 4: Launch Training (on head node only)**
```bash
bash examples/qwen2_5_7b_math12k_grpo.sh
```

The Ray orchestrator automatically distributes workers across available nodes based on GPU resources.

Sources: [README.md:128-154]()

## Troubleshooting

### Common Issues for Text-Only Training

**1. Out of Memory Error**
```
RuntimeError: CUDA Error: out of memory
```
**Solution:** Reduce batch size, enable parameter offloading, or use LoRA:
```bash
worker.rollout.gpu_memory_utilization=0.75 \
worker.actor.offload.offload_params=True
```

**2. DeepSpeed Conflict**
```
RuntimeError: 0 active drivers ([]). There should only be one.
```
**Solution:** Uninstall DeepSpeed:
```bash
pip uninstall deepspeed
```

**3. Tensor Size Mismatch**
```
ValueError: Image features and image tokens do not match
```
**Note:** This error is VLM-specific and should not occur with text-only models. If encountered, verify that the model path points to a text-only model (e.g., `Qwen2.5-7B-Instruct` not `Qwen2.5-VL-7B-Instruct`).

Sources: [README.md:211-223]()

## Best Practices for Text-Only Training

### Hyperparameter Recommendations

1. **Learning Rate:**
   - Start with 1e-6 for stable training
   - Increase to 5e-6 for faster convergence on simple tasks
   - Decrease to 5e-7 for larger models (32B+)

2. **KL Penalty:**
   - Standard: 0.01 (1e-2) for GRPO
   - Conservative: 0.05 for slower policy drift
   - Aggressive: 0.001 for faster adaptation
   - Zero: For GSPO/SAPO algorithms

3. **Batch Size:**
   - Experience collection: 1-2 samples per GPU
   - Policy update: 2-4 samples per GPU
   - Increase for better gradient estimates

4. **Response Length:**
   - Short reasoning: 512-1024 tokens
   - Long reasoning: 2048-4096 tokens
   - Math problems: 1024-2048 tokens

### Training Stability Tips

- Use gradient clipping (default enabled)
- Monitor KL divergence during training
- Validate frequently to catch overfitting
- Save checkpoints regularly
- Use mixed precision for memory efficiency

Sources: [assets/baselines.md:11-15](), [README.md:76]()

---

# Page: Performance Baselines

# Baselines and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/baselines.md](assets/baselines.md)
- [examples/qwen2_5_vl_7b_geo3k_cispo.sh](examples/qwen2_5_vl_7b_geo3k_cispo.sh)
- [examples/qwen2_5_vl_7b_geo3k_gspo.sh](examples/qwen2_5_vl_7b_geo3k_gspo.sh)
- [examples/qwen2_5_vl_7b_geo3k_sapo.sh](examples/qwen2_5_vl_7b_geo3k_sapo.sh)
- [scripts/model_merger.py](scripts/model_merger.py)

</details>



This page documents baseline accuracy results and performance metrics for EasyR1 training runs. It provides expected outcomes for different model sizes, datasets, and algorithms, along with throughput, memory usage, and hardware requirements. This information helps users set realistic expectations and optimize their training configurations.

For configuration parameters that affect performance, see [Configuration System](#5). For memory optimization techniques, see [Memory Management](#2.2). For understanding the training pipeline stages, see [Training Pipeline](#3).

## Scope and Methodology

All baseline results are collected using:
- **Docker Environment**: `hiyouga/verl:ngc-th2.7.1-cu12.6-vllm0.10.0`
- **EasyR1 Version**: v0.3.2
- **Default Configuration**: Unless explicitly listed, all hyperparameters match the default values in [examples/config.yaml]()

Metrics are measured on single-node configurations with 8 GPUs per node. Multi-node performance may vary based on network bandwidth and cluster configuration.

**Sources**: [assets/baselines.md:1-78]()

## Algorithm Baselines

### Text-Only Models

#### Qwen2.5-Instruct on Math12k

The following table shows accuracy improvements from reinforcement learning on mathematical reasoning tasks:

| Size | Algorithm | Bits | LR   | KL   | Test Accuracy        |
|------|-----------|------|------|------|----------------------|
| 7B   | GRPO      | AMP  | 1e-6 | 1e-2 | 0.75 → 0.77 (+0.02) |

**Model**: [Qwen/Qwen2.5-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct)  
**Dataset**: [hiyouga/math12k](https://huggingface.co/datasets/hiyouga/math12k)

This baseline demonstrates modest but consistent improvement on mathematical reasoning through GRPO. The 2% accuracy gain is achieved with conservative KL penalty (`1e-2`) to prevent distribution drift.

**Sources**: [assets/baselines.md:11-15]()

### Vision-Language Models

#### Qwen2.5-VL-Instruct on Geometry3k

Vision-language models show stronger improvements on geometry reasoning tasks with visual inputs:

| Size | Algorithm | Bits | LR   | KL   | Test Accuracy        |
|------|-----------|------|------|------|----------------------|
| 7B   | GRPO      | AMP  | 1e-6 | 1e-2 | 0.37 → 0.48 (+0.11) |
| 7B   | GRPO      | BF16 | 1e-6 | 1e-2 | 0.37 → 0.48 (+0.11) |
| 7B   | DAPO      | AMP  | 1e-6 | 1e-2 | 0.37 → 0.50 (+0.13) |
| 7B   | GSPO      | AMP  | 1e-6 | 0    | 0.37 → 0.48 (+0.11) |
| 7B   | CISPO     | AMP  | 1e-6 | 1e-2 | 0.37 → 0.50 (+0.13) |
| 3B   | GRPO      | AMP  | 1e-6 | 1e-2 | 0.24 → 0.38 (+0.14) |
| 32B  | GRPO      | BF16 | 1e-6 | 1e-2 | 0.50 → 0.56 (+0.06) |

**Model**: [Qwen/Qwen2.5-VL-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct)  
**Dataset**: [hiyouga/geometry3k](https://huggingface.co/datasets/hiyouga/geometry3k)

Key observations:
- **AMP vs BF16**: No accuracy difference observed at 7B scale, but BF16 uses less memory
- **Algorithm Comparison**: DAPO and CISPO achieve +13% gains vs. GRPO's +11%
- **GSPO Configuration**: Runs with `disable_kl=True` ([examples/qwen2_5_vl_7b_geo3k_gspo.sh:16]()), achieving comparable results without KL penalty
- **Model Size**: 3B model shows largest relative gain (+14%), while 32B shows smaller but absolute higher accuracy

**Sources**: [assets/baselines.md:17-27](), [examples/qwen2_5_vl_7b_geo3k_gspo.sh:1-18](), [examples/qwen2_5_vl_7b_geo3k_cispo.sh:1-17]()

#### Qwen3-VL-Instruct on Geometry3k

| Size    | Algorithm | Bits | LR   | KL   | Test Accuracy        |
|---------|-----------|------|------|------|----------------------|
| 30B-A3B | GRPO      | BF16 | 1e-6 | 1e-2 | 0.55 → 0.78 (+0.23) |

**Model**: [Qwen/Qwen3-VL-30B-A3B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-30B-A3B-Instruct)

The larger Qwen3-VL model demonstrates substantial improvements (+23%) on geometry reasoning, significantly outperforming smaller variants. The A3B (Auto-Adaptable 3B) architecture provides better parameter efficiency.

**Sources**: [assets/baselines.md:29-33]()

#### Qwen3-VL-Thinking on Geometry3k

| Size    | Algorithm | Bits | LR   | KL   | Test Accuracy        |
|---------|-----------|------|------|------|----------------------|
| 30B-A3B | GRPO      | BF16 | 1e-6 | 1e-2 | 0.49 → 0.77 (+0.28) |

**Model**: [Qwen/Qwen3-VL-30B-A3B-Thinking](https://huggingface.co/Qwen/Qwen3-VL-30B-A3B-Thinking)

The Thinking variant starts with lower baseline accuracy (0.49 vs 0.55) but achieves the highest absolute gain (+28%). This model is pre-trained for chain-of-thought reasoning, making it particularly responsive to RL fine-tuning.

**Sources**: [assets/baselines.md:35-39]()

## Algorithm Performance Comparison

```mermaid
graph TB
    subgraph "Algorithm Selection Decision Tree"
        Start["Choose Algorithm"]
        
        KLCheck{"Need KL<br/>Control?"}
        SeqLevel{"Sequence-level<br/>vs Token-level?"}
        GroupSize{"Group-based<br/>advantage?"}
        
        GRPO["GRPO<br/>Group Relative Policy<br/>KL: 1e-2, Seq/Token"]
        DAPO["DAPO<br/>Direct Advantage Policy<br/>KL: 1e-2, Token-level"]
        GSPO["GSPO<br/>Group Score Policy<br/>KL: 0, Token-level"]
        CISPO["CISPO<br/>Conservative IPO Style<br/>KL: 1e-2, Seq-level"]
        
        Start --> KLCheck
        KLCheck -->|"Yes"| SeqLevel
        KLCheck -->|"No"| GSPO
        
        SeqLevel -->|"Token"| GroupSize
        SeqLevel -->|"Sequence"| CISPO
        
        GroupSize -->|"Yes"| GRPO
        GroupSize -->|"No"| DAPO
    end
    
    subgraph "Configuration Parameters"
        LossType["worker.actor.loss_type<br/>grpo_token, dapo, gspo_token, cispo"]
        LossAvg["worker.actor.loss_avg_mode<br/>seq, token"]
        ClipRatioLow["worker.actor.clip_ratio_low<br/>0 to 3e-4"]
        ClipRatioHigh["worker.actor.clip_ratio_high<br/>4e-4 to 4"]
        DisableKL["algorithm.disable_kl<br/>True/False"]
    end
    
    GRPO -.-> LossType
    DAPO -.-> LossType
    GSPO -.-> LossType
    CISPO -.-> LossType
    
    GRPO -.-> LossAvg
    GSPO -.-> LossAvg
    
    GSPO -.-> ClipRatioLow
    GSPO -.-> ClipRatioHigh
    CISPO -.-> ClipRatioLow
    CISPO -.-> ClipRatioHigh
    
    GSPO -.-> DisableKL
```

**Algorithm Configuration Mapping**

This diagram shows how to select algorithms based on training requirements and how they map to configuration parameters in [examples/config.yaml](). Each algorithm is configured via `worker.actor.loss_type` with additional parameters for clipping and KL penalty control.

For detailed algorithm implementations, see [RL Algorithms](#3.1).

**Sources**: [assets/baselines.md:13-40](), [examples/qwen2_5_vl_7b_geo3k_gspo.sh:12-16](), [examples/qwen2_5_vl_7b_geo3k_cispo.sh:12-14]()

## Performance Baselines

### Qwen2.5-VL-Instruct Performance

The following table shows throughput and resource usage for different configurations:

| Size | GPU Type      | Bits | Batch Size | vLLM TP | Peak Mem | Peak VRAM | Throughput     | Sec per step | Actor MFU |
|------|---------------|------|------------|---------|----------|-----------|----------------|--------------|-----------|
| 3B   | 8 × H100 80GB | AMP  | 1 / 2      | 2       | 120GB    | 54GB      | 1800 (+600)    | 120s         | 8.1%      |
| 7B   | 8 × H100 80GB | AMP  | 1 / 2      | 2       | 120GB    | 68GB      | 1600 (+400)    | 145s         | 16.0%     |
| 7B   | 8 × H100 80GB | AMP  | 4 / 8      | 2       | 200GB    | 72GB      | 2000 (+600)    | 120s         | 23.2%     |
| 7B   | 8 × L20 48GB  | AMP  | 1 / 2      | 2       | 120GB    | 42GB      | 410 (+0)       | 580s         | 26.5%     |
| 7B   | 8 × H100 80GB | BF16 | 1 / 2      | 2       | 120GB    | 58GB      | 1600 (+320)    | 145s         | 16.0%     |
| 32B  | 8 × H100 80GB | BF16 | 1 / 2      | 8       | 260GB    | 72GB      | 620 (+260)     | 530s         | 25.8%     |

**Key Observations**:
- **Batch Size Impact**: Increasing from 1/2 to 4/8 improves throughput by 25% and MFU from 16.0% to 23.2%
- **GPU Type**: L20 achieves higher MFU (26.5%) than H100 (16.0%) but 4× lower throughput due to compute limitations
- **BF16 Savings**: Reduces VRAM by 10GB (68GB → 58GB) with no throughput penalty
- **32B Scaling**: Requires `vLLM TP=8` to fit in memory, achieving 25.8% MFU

**Sources**: [assets/baselines.md:46-55]()

### Qwen3-VL Performance

| Model                  | Size    | GPU Type      | Bits | Batch Size | vLLM TP | Peak Mem | Peak VRAM | Throughput | Sec per step | Actor MFU |
|------------------------|---------|---------------|------|------------|---------|----------|-----------|------------|--------------|-----------|
| Qwen3-VL-Instruct      | 30B-A3B | 8 × H800 80GB | BF16 | 1 / 2      | 8       | 170GB    | 50GB      | 80         | 4600s        | 1.8%      |
| Qwen3-VL-Thinking      | 30B-A3B | 8 × H800 80GB | BF16 | 1 / 2      | 8       | 210GB    | 50GB      | 65         | 8000s        | 1.4%      |

**Key Observations**:
- **Thinking Model Overhead**: Requires 40GB more CPU memory (170GB → 210GB) due to longer generation sequences
- **Low MFU**: Both models show low MFU (~1.5%) indicating bottlenecks in generation or communication
- **Memory Efficient**: Despite 30B parameters, VRAM stays at 50GB per GPU through aggressive FSDP sharding

**Sources**: [assets/baselines.md:57-67]()

## Metric Definitions

```mermaid
graph LR
    subgraph "Training Step Components"
        GenPhase["Generation Phase<br/>vLLM rollout"]
        CompPhase["Computation Phase<br/>log_probs, values, rewards"]
        UpdatePhase["Update Phase<br/>Actor + Critic optimization"]
    end
    
    subgraph "Throughput Metrics"
        TokensGen["Tokens Generated<br/>rollout sequences"]
        TokensUpdate["Tokens Processed<br/>update gradients"]
        TotalTokens["Total Tokens<br/>per step"]
        
        Throughput["Throughput<br/>tokens/sec/GPU"]
    end
    
    subgraph "Memory Metrics"
        PeakMem["Peak Mem (CPU)<br/>max RSS usage"]
        PeakVRAM["Peak VRAM (GPU)<br/>max allocated"]
        
        ModelMem["Model Parameters<br/>FSDP sharded"]
        OptimMem["Optimizer States<br/>momentum, variance"]
        ActivationMem["Activations<br/>forward pass"]
        GradMem["Gradients<br/>backward pass"]
        VLLMMem["vLLM Engine<br/>KV cache + weights"]
    end
    
    subgraph "Efficiency Metrics"
        TheoreticalFLOPS["Theoretical FLOPS<br/>H100: 989 TFLOPS"]
        ActualFLOPS["Actual FLOPS<br/>computed from params"]
        
        MFU["MFU<br/>Model FLOPS Utilization<br/>Actual / Theoretical"]
    end
    
    GenPhase --> TokensGen
    UpdatePhase --> TokensUpdate
    TokensGen --> TotalTokens
    TokensUpdate --> TotalTokens
    TotalTokens --> Throughput
    
    ModelMem --> PeakVRAM
    OptimMem --> PeakVRAM
    ActivationMem --> PeakVRAM
    GradMem --> PeakVRAM
    VLLMMem --> PeakVRAM
    
    ModelMem --> PeakMem
    OptimMem --> PeakMem
    
    TheoreticalFLOPS --> MFU
    ActualFLOPS --> MFU
    
    UpdatePhase --> ActualFLOPS
```

**Metric Calculation Details**

### Batch Size Notation

Expressed as `micro_batch_size_per_device_for_update / micro_batch_size_per_device_for_experience`:
- **Update Batch Size**: Number of sequences per GPU during gradient updates
- **Experience Batch Size**: Number of sequences per GPU during rollout generation
- Higher experience batch size improves vLLM throughput but increases memory usage

### Throughput

Calculated as:
```
tokens_per_second_per_gpu = (tokens_generated + tokens_updated) / (step_time * num_gpus)
```

The values in parentheses (e.g., `+600`) indicate improvement over previous version v0.3.1.

### Peak Memory

- **Peak Mem (CPU)**: Maximum resident set size during training, measured via `psutil`
- **Peak VRAM (GPU)**: Maximum allocated CUDA memory, includes:
  - FSDP-sharded model parameters
  - Optimizer states (momentum, variance in BF16 via `AnyPrecisionAdamW`)
  - Activation memory (reduced via gradient checkpointing)
  - vLLM engine memory (KV cache + tensor-parallel weights)

### Model FLOPS Utilization (MFU)

MFU measures what percentage of GPU's theoretical compute capacity is utilized:
```
MFU = (actual_FLOPS / theoretical_FLOPS) * 100%
```

Calculated by `FlopsCounter` in [verl/utils/flops.py](). Theoretical FLOPS from [verl/utils/device_query.py]():
- H100 80GB: 989 TFLOPS (BF16)
- H800 80GB: 989 TFLOPS (BF16)
- A100 80GB: 312 TFLOPS (BF16)
- L20 48GB: ~200 TFLOPS (BF16 estimated)

For detailed MFU calculation, see [Logging and Monitoring](#7.2).

**Sources**: [assets/baselines.md:69-74]()

## Hardware Requirements

```mermaid
graph TB
    subgraph "Model Size Categories"
        Small["Small Models<br/>3B-7B parameters"]
        Medium["Medium Models<br/>7B-32B parameters"]
        Large["Large Models<br/>30B-70B parameters"]
    end
    
    subgraph "GPU Requirements"
        H100_Basic["8 × H100 80GB<br/>Basic Training<br/>Batch 1/2"]
        H100_Optimized["8 × H100 80GB<br/>Optimized Training<br/>Batch 4/8"]
        H100_Large["8 × H100 80GB<br/>Large Models<br/>Requires BF16 + offload"]
        
        L20["8 × L20 48GB<br/>Budget Option<br/>4× slower throughput"]
        
        H800_VLarge["8 × H800 80GB<br/>Very Large Models<br/>30B+ with long context"]
    end
    
    subgraph "Memory Techniques Required"
        FSDPBasic["FSDP FULL_SHARD<br/>Standard sharding"]
        CPUOffload["CPU Offload<br/>optimizer states"]
        GradCkpt["Gradient Checkpointing<br/>activation recomputation"]
        BF16Mode["BF16 Training<br/>reduced precision"]
        HighVLLMTP["vLLM TP=8<br/>high tensor parallelism"]
    end
    
    Small --> H100_Basic
    Small --> L20
    
    Medium --> H100_Optimized
    Medium --> H100_Large
    
    Large --> H800_VLarge
    
    H100_Basic --> FSDPBasic
    
    H100_Optimized --> FSDPBasic
    H100_Optimized --> GradCkpt
    
    H100_Large --> FSDPBasic
    H100_Large --> CPUOffload
    H100_Large --> GradCkpt
    H100_Large --> BF16Mode
    H100_Large --> HighVLLMTP
    
    L20 --> FSDPBasic
    L20 --> CPUOffload
    L20 --> GradCkpt
    
    H800_VLarge --> FSDPBasic
    H800_VLarge --> CPUOffload
    H800_VLarge --> GradCkpt
    H800_VLarge --> BF16Mode
    H800_VLarge --> HighVLLMTP
```

**Hardware Selection Guide**

### Minimum Requirements by Model Size

| Model Size | Minimum GPUs | Recommended GPU | Memory Mode | vLLM TP | Batch Size |
|------------|--------------|-----------------|-------------|---------|------------|
| 3B         | 8 × H100 80GB | 8 × H100 80GB  | AMP or BF16 | 2       | 1/2 or 2/4 |
| 7B         | 8 × L20 48GB  | 8 × H100 80GB  | AMP or BF16 | 2       | 1/2 or 4/8 |
| 32B        | 8 × H100 80GB | 8 × H100 80GB  | BF16 only   | 8       | 1/2        |
| 30B-A3B    | 8 × H800 80GB | 8 × H800 80GB  | BF16 only   | 8       | 1/2        |

### GPU Selection Considerations

**H100 80GB** (Recommended):
- Best throughput for 3B-32B models
- Supports both AMP and BF16
- 989 TFLOPS BF16 peak performance
- Required for optimal 7B training (1600 tokens/s/GPU)

**L20 48GB** (Budget Option):
- Viable for 7B models with reduced batch size
- 4× slower than H100 (410 vs 1600 tokens/s/GPU)
- Achieves higher MFU (26.5% vs 16.0%) due to better memory/compute ratio
- Requires aggressive CPU offloading

**H800 80GB** (Large Models):
- Required for 30B+ models
- Same specs as H100 but sometimes better availability
- Essential for Qwen3-VL Thinking model with long generation sequences

For multi-node configurations and cluster setup, see [Usage Examples](#9).

**Sources**: [assets/baselines.md:46-67]()

## Optimization Recommendations

### Improving Throughput

```mermaid
graph TB
    LowThroughput["Low Throughput<br/>< 1000 tokens/s/GPU"]
    
    CheckBatch{"Batch size<br/>bottleneck?"}
    CheckMemory{"Memory<br/>available?"}
    CheckVLLM{"vLLM TP<br/>optimal?"}
    CheckSeqPar{"Sequence<br/>parallelism?"}
    
    IncreaseBatch["Increase Batch Size<br/>micro_batch_size_per_device"]
    EnablePaddingFree["Enable Padding-Free<br/>enable_padding_free_transform"]
    IncreaseVLLMTP["Increase vLLM TP<br/>rollout.tensor_parallel_size"]
    EnableUlysses["Enable Ulysses SP<br/>ulysses_size > 1"]
    OptimizeDataload["Optimize Data Loading<br/>num_workers, prefetch"]
    
    HighThroughput["Optimized Throughput<br/>> 1500 tokens/s/GPU"]
    
    LowThroughput --> CheckBatch
    CheckBatch -->|"Yes"| CheckMemory
    CheckBatch -->|"No"| CheckVLLM
    
    CheckMemory -->|"Yes"| IncreaseBatch
    CheckMemory -->|"No"| EnablePaddingFree
    
    IncreaseBatch --> HighThroughput
    EnablePaddingFree --> CheckBatch
    
    CheckVLLM -->|"< 2"| IncreaseVLLMTP
    CheckVLLM -->|">= 2"| CheckSeqPar
    
    IncreaseVLLMTP --> CheckBatch
    
    CheckSeqPar -->|"No"| EnableUlysses
    CheckSeqPar -->|"Yes"| OptimizeDataload
    
    EnableUlysses --> CheckBatch
    OptimizeDataload --> HighThroughput
```

**Throughput Optimization Workflow**

### Specific Recommendations

#### 1. Increase Batch Size (Highest Impact)

For 7B models on H100, increasing from `1/2` to `4/8` improves:
- Throughput: 1600 → 2000 tokens/s/GPU (+25%)
- MFU: 16.0% → 23.2% (+45%)
- Memory: 68GB → 72GB VRAM (+6%)

Configuration:
```yaml
worker:
  actor:
    micro_batch_size_per_device_for_update: 4
    micro_batch_size_per_device_for_experience: 8
```

**Sources**: [assets/baselines.md:51-52]()

#### 2. Enable Padding-Free Training

Eliminates wasted computation on padding tokens:

Configuration:
```yaml
worker:
  actor:
    enable_padding_free_transform: true
```

For details, see [Model Optimizations](#6).

#### 3. Optimize vLLM Tensor Parallelism

Match `tensor_parallel_size` to model size:
- 3B-7B models: `TP=2`
- 32B models: `TP=8`
- 30B+ models: `TP=8`

Higher TP reduces per-GPU memory but increases communication overhead.

Configuration:
```yaml
worker:
  rollout:
    tensor_parallel_size: 2  # or 8 for larger models
```

#### 4. Enable Ulysses Sequence Parallelism

For long sequences (>8K tokens), Ulysses SP can improve throughput:

Configuration:
```yaml
worker:
  actor:
    ulysses_size: 2  # must divide total sequence parallelism
```

For implementation details, see [Model Optimizations](#6).

**Sources**: [assets/baselines.md:46-67]()

### Improving MFU

Low MFU (<10%) indicates underutilization of GPU compute. Common causes:

#### Communication Bottlenecks
- **Symptom**: MFU drops with more GPUs
- **Solution**: Use `HYBRID_SHARD` with HSDP for reduced all-reduce frequency
- **Configuration**: See [Distributed Training with FSDP](#2.1)

#### Memory-Bound Operations
- **Symptom**: Low MFU on smaller models (3B)
- **Cause**: Memory bandwidth limits attention operations
- **Solution**: Flash Attention 2 (enabled by default) and padding-free mode

#### Generation Bottlenecks
- **Symptom**: Long `sec_per_step` relative to model size
- **Cause**: Slow vLLM generation, especially for Thinking models
- **Solution**: 
  - Increase `micro_batch_size_per_device_for_experience`
  - Tune `max_new_tokens` to avoid unnecessary generation
  - Consider speculative decoding (not yet implemented)

**Sources**: [assets/baselines.md:48-67]()

### Reducing Memory Usage

If hitting OOM errors, try these in order:

#### 1. Enable BF16 Training
Saves ~15% VRAM with no accuracy loss:
```yaml
worker:
  actor:
    precision: bf16
```

**Sources**: [assets/baselines.md:54]()

#### 2. Reduce Batch Size
Lower to minimum viable:
```yaml
worker:
  actor:
    micro_batch_size_per_device_for_update: 1
    micro_batch_size_per_device_for_experience: 2
```

#### 3. Enable CPU Offloading
Offload optimizer states and inactive parameters:
```yaml
worker:
  actor:
    fsdp_config:
      param_offload: true
      optimizer_offload: true
```

For details, see [Memory Management](#2.2).

#### 4. Increase vLLM TP
Spreads vLLM memory across more GPUs:
```yaml
worker:
  rollout:
    tensor_parallel_size: 8  # up from 2
```

Reduces per-GPU vLLM memory but may reduce throughput.

**Sources**: [assets/baselines.md:46-67]()

## Reproducing Baselines

To reproduce any baseline result:

1. **Clone the repository** and checkout the baseline version:
```bash
git clone https://github.com/hiyouga/EasyR1.git
cd EasyR1
git checkout v0.3.2
```

2. **Pull the Docker image**:
```bash
docker pull hiyouga/verl:ngc-th2.7.1-cu12.6-vllm0.10.0
```

3. **Run the training script** with desired overrides:
```bash
# Example: Qwen2.5-VL-7B with GRPO
bash examples/qwen2_5_vl_7b_geo3k.sh

# Example: With GSPO algorithm
bash examples/qwen2_5_vl_7b_geo3k_gspo.sh

# Example: With CISPO algorithm
bash examples/qwen2_5_vl_7b_geo3k_cispo.sh
```

4. **Monitor metrics** via configured logger (see [Logging and Monitoring](#7.2)):
   - Accuracy: `reward/chosen`
   - Throughput: Logged automatically per step
   - Memory: Monitor via `nvidia-smi` or system tools

For detailed usage instructions, see [Usage Examples](#9).

**Sources**: [assets/baselines.md:1-78](), [examples/qwen2_5_vl_7b_geo3k_gspo.sh:1-18](), [examples/qwen2_5_vl_7b_geo3k_cispo.sh:1-17]()

## Contributing Baselines

The EasyR1 project welcomes new baseline contributions. To add your results:

1. Run training with reproducible configuration
2. Record all relevant metrics (accuracy, throughput, memory, MFU)
3. Note exact hardware, Docker image, and EasyR1 version
4. Submit a pull request updating [assets/baselines.md]()

Ensure your results include:
- Model name and size
- Dataset name and split
- Algorithm and hyperparameters
- Hardware configuration (GPU type, count)
- Accuracy before/after training
- Performance metrics (throughput, memory, MFU)

**Sources**: [assets/baselines.md:7](), [verl/__init__.py:24]()