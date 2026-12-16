# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OLD_README.md](OLD_README.md)
- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/start/install.rst](docs/start/install.rst)
- [docs/start/quickstart.rst](docs/start/quickstart.rst)
- [docs/workers/ray_trainer.rst](docs/workers/ray_trainer.rst)
- [examples/data_preprocess/countdown.py](examples/data_preprocess/countdown.py)
- [scripts/train_tiny_zero.sh](scripts/train_tiny_zero.sh)
- [verl/utils/reward_score/countdown.py](verl/utils/reward_score/countdown.py)

</details>



## Purpose and Scope

TinyZero is a reproduction of DeepSeek R1 Zero capabilities using the veRL framework for countdown and mathematical reasoning tasks. The project demonstrates how language models can develop self-verification and search abilities through reinforcement learning, with base models as small as 3B parameters developing sophisticated reasoning skills. TinyZero provides a complete end-to-end implementation including data preprocessing, distributed PPO training, and reward scoring systems.

The system is built on the veRL (Volcano Engine Reinforcement Learning) framework and supports multiple training strategies including FSDP and Megatron-LM backends. Through RL training, models learn to solve arithmetic problems by generating valid equations using available numbers to reach target values.

For installation and setup instructions, see [Getting Started](#2). For detailed explanations of the training framework, see [Core Training System](#3).

Sources: [README.md:1-14]()

## System Architecture

TinyZero implements a multi-layered distributed training architecture built on the veRL framework. The system consists of a demo layer, core training framework, distributed computing infrastructure, and backend model integrations.

### Overall System Architecture

```mermaid
graph TB
    subgraph "TinyZero Demo Layer"
        TZ["TinyZero Countdown Task Demo"]
        TZ_Data["Data Preprocessing<br/>examples/data_preprocess/countdown.py"]
        TZ_Reward["Countdown Reward Scoring<br/>verl/utils/reward_score/countdown.py"]
    end
    
    subgraph "Core Training Framework"
        PPO["PPO Training Engine"]
        MainPPO["main_ppo Entry Point<br/>verl.trainer.main_ppo"]
        RayTrainer["RayPPOTrainer"]
        RewardManager["RewardManager"]
    end
    
    subgraph "Distributed Computing Layer"
        Ray["Ray Framework"]
        WorkerGroups["Worker Groups"]
        ResourceMgmt["Resource Management"]
    end
    
    subgraph "Worker System"
        ActorWorker["ActorRolloutRefWorker"]
        CriticWorker["CriticWorker"] 
        RewardWorker["RewardModelWorker"]
    end
    
    subgraph "Model Integration"
        FSDP["FSDP Backend"]
        Megatron["Megatron Backend"]
        vLLM["vLLM Inference"]
    end
    
    subgraph "Data & Logging"
        DataPipeline["Data Processing Pipeline"]
        Tracking["Experiment Tracking"]
        Config["Configuration System"]
    end
    
    TZ --> PPO
    TZ_Data --> DataPipeline
    TZ_Reward --> RewardManager
    
    MainPPO --> RayTrainer
    PPO --> RayTrainer
    RayTrainer --> Ray
    Ray --> WorkerGroups
    WorkerGroups --> ActorWorker
    WorkerGroups --> CriticWorker
    WorkerGroups --> RewardWorker
    
    ActorWorker --> FSDP
    ActorWorker --> Megatron
    ActorWorker --> vLLM
    CriticWorker --> FSDP
    CriticWorker --> Megatron
    
    RayTrainer --> RewardManager
    RayTrainer --> Tracking
    RayTrainer --> Config
    
    DataPipeline --> Config
```

Sources: [README.md:1-14](), [docs/index.rst:1-91](), [examples/data_preprocess/countdown.py:1-132](), [verl/utils/reward_score/countdown.py:1-111]()

## Core Components

TinyZero implements a distributed PPO training pipeline with the following key components:

### 1. Data Preprocessing Pipeline

The data preprocessing system generates countdown task data and formats it for training using the `gen_dataset()` and `make_prefix()` functions in [examples/data_preprocess/countdown.py:15-66]().

```mermaid
graph LR
    subgraph "Data Preprocessing"
        RawData["Raw Datasets<br/>GSM8K, MATH, Countdown"]
        DataPrep["Data Preprocessing<br/>examples/data_preprocess/countdown.py"]
        ParquetFiles["Parquet Files<br/>train.parquet, test.parquet"]
    end
    
    subgraph "Key Functions"
        GenDataset["gen_dataset()<br/>Generate random problems"]
        MakePrefix["make_prefix()<br/>Format prompts"]
        ProcessFn["process_fn()<br/>Create training data"]
    end
    
    RawData --> DataPrep
    DataPrep --> GenDataset
    GenDataset --> MakePrefix
    MakePrefix --> ProcessFn
    ProcessFn --> ParquetFiles
```

Sources: [examples/data_preprocess/countdown.py:15-132]()

### 2. PPO Training Flow

The PPO training system orchestrates distributed training through `verl.trainer.main_ppo` and `RayPPOTrainer`, coordinating between actor, critic, and reward components.

```mermaid
graph LR
    subgraph "Training Orchestration"
        MainPPO["verl.trainer.main_ppo<br/>Entry Point"]
        RayPPOTrainer["RayPPOTrainer<br/>Distributed Coordinator"]
        Config["Hydra Configuration<br/>ppo_trainer.yaml"]
    end
    
    subgraph "PPO Components"
        Actor["Actor Model<br/>Policy Generation"]
        Critic["Critic Model<br/>Value Estimation"]
        Ref["Reference Model<br/>KL Baseline"]
        Rollout["Rollout Engine<br/>vLLM/HF"]
    end
    
    subgraph "Distributed Workers"
        ActorWorker["ActorRolloutRefWorker<br/>FSDP/Megatron"]
        CriticWorker["CriticWorker<br/>FSDP/Megatron"]
        RMWorker["RewardModelWorker<br/>FSDP/Megatron"]
    end
    
    MainPPO --> RayPPOTrainer
    Config --> RayPPOTrainer
    
    RayPPOTrainer --> ActorWorker
    RayPPOTrainer --> CriticWorker
    RayPPOTrainer --> RMWorker
    
    ActorWorker --> Actor
    ActorWorker --> Ref
    ActorWorker --> Rollout
    CriticWorker --> Critic
    RMWorker --> Actor
```

Sources: [scripts/train_tiny_zero.sh:1-32](), [docs/workers/ray_trainer.rst:1-244]()

### 3. Reward Scoring System

The reward scoring system evaluates model outputs using rule-based functions. For countdown tasks, it uses `compute_score()`, `extract_solution()`, `validate_equation()`, and `evaluate_equation()` functions.

```mermaid
graph TD
    subgraph "Reward System"
        RewardMgr["RewardManager<br/>Score Dispatcher"]
        RuleBased["Rule-based Rewards<br/>gsm8k, countdown, math"]
        RewardModel["Reward Model<br/>Optional"]
    end
    
    subgraph "Countdown Reward Functions"
        ComputeScore["compute_score()<br/>Main scoring function"]
        ExtractSol["extract_solution()<br/>Parse answer tags"]
        ValidateEq["validate_equation()<br/>Check number usage"]
        EvalEq["evaluate_equation()<br/>Safe arithmetic eval"]
    end
    
    RewardMgr --> RuleBased
    RewardMgr --> RewardModel
    RuleBased --> ComputeScore
    ComputeScore --> ExtractSol
    ExtractSol --> ValidateEq
    ValidateEq --> EvalEq
```

Sources: [verl/utils/reward_score/countdown.py:59-111]()

### 4. Distributed Worker Architecture

The system uses Ray for distributed coordination with specialized worker roles for different aspects of PPO training.

```mermaid
graph TD
    subgraph "Ray Cluster Management"
        RayCluster["Ray Cluster"]
        ResourcePool["RayResourcePool<br/>GPU Allocation"]
        WorkerGroup["RayWorkerGroup<br/>Worker Orchestration"]
    end
    
    subgraph "Worker Roles"
        ActorRole["Actor Role<br/>Policy Training"]
        RolloutRole["Rollout Role<br/>Sequence Generation"]
        RefRole["Reference Role<br/>KL Computation"]
        CriticRole["Critic Role<br/>Value Estimation"]
        RMRole["Reward Model Role<br/>Score Computation"]
    end
    
    subgraph "Compute Backends"
        FSDPBackend["FSDP Backend<br/>FullyShardedDataParallel"]
        MegatronBackend["Megatron-LM Backend<br/>Pipeline/Tensor Parallel"]
        vLLMBackend["vLLM Backend<br/>Optimized Inference"]
    end
    
    RayCluster --> ResourcePool
    ResourcePool --> WorkerGroup
    
    WorkerGroup --> ActorRole
    WorkerGroup --> RolloutRole
    WorkerGroup --> RefRole
    WorkerGroup --> CriticRole
    WorkerGroup --> RMRole
    
    ActorRole --> FSDPBackend
    ActorRole --> MegatronBackend
    CriticRole --> FSDPBackend
    CriticRole --> MegatronBackend
    RolloutRole --> vLLMBackend
```

Sources: [docs/workers/ray_trainer.rst:34-98](), [docs/start/install.rst:10-21]()

## Task Implementation: Countdown

The primary task implemented in TinyZero is the "Countdown" task, which challenges language models to develop arithmetic reasoning abilities. The task works as follows:

1. **Challenge**: Given a target number and a set of numbers, create an equation that equals the target using basic arithmetic operations (+, -, *, /) where each number can only be used once.

2. **Data Generation**: Random target numbers and sets of operands are generated for training.

3. **Prompt Format**: The model receives a structured prompt that encourages it to show its reasoning process.

4. **Reward Mechanism**: The model receives a reward based on whether it produces a valid equation that correctly reaches the target value.

### Example Prompt Structure

```
User: Using the numbers [5, 10, 25, 3, 7, 2], create an equation that equals 42. You can use basic arithmetic operations (+, -, *, /) and each number can only be used once. Show your work in  tags. And return the final answer in <answer> </answer> tags.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.rst](docs/index.rst)
- [docs/start/install.rst](docs/start/install.rst)
- [docs/start/quickstart.rst](docs/start/quickstart.rst)
- [docs/workers/ray_trainer.rst](docs/workers/ray_trainer.rst)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [verl/version/version](verl/version/version)
- [verl/workers/critic/megatron_critic.py](verl/workers/critic/megatron_critic.py)

</details>



This page provides an overview of setting up and running TinyZero, a reproduction of DeepSeek R1 Zero capabilities using the veRL framework for countdown and mathematical reasoning tasks. For a general overview of TinyZero, see [Overview](#1).

## System Architecture Overview

TinyZero leverages the veRL framework's distributed PPO training system. The architecture consists of three main components that work together through Ray's distributed computing framework:

**Core Training Components and Code Entities**
```mermaid
graph TB
    subgraph "verl.trainer.main_ppo Entry Point"
        MainPPO["main_ppo.py"] --> RayPPOTrainer["RayPPOTrainer"]
        RayPPOTrainer --> RewardManager["RewardManager"]
    end
    
    subgraph "Distributed Worker System"
        ActorRolloutRefWorker["ActorRolloutRefWorker<br/>verl.workers.fsdp_workers"] 
        CriticWorker["CriticWorker<br/>verl.workers.critic"]
        RewardModelWorker["RewardModelWorker<br/>verl.workers.reward_model"]
    end
    
    subgraph "TinyZero Demo Implementation"
        CountdownReward["countdown.py<br/>reward scoring"]
        DataPreprocess["data_preprocess/<br/>countdown.py"]
        TrainScript["scripts/<br/>train_tiny_zero.sh"]
    end
    
    RayPPOTrainer --> ActorRolloutRefWorker
    RayPPOTrainer --> CriticWorker
    RayPPOTrainer --> RewardModelWorker
    
    RewardManager --> CountdownReward
    DataPreprocess --> RayPPOTrainer
    TrainScript --> MainPPO
```

Sources: [verl/trainer/main_ppo.py](), [verl/workers/fsdp_workers.py](), [verl/workers/critic/megatron_critic.py:1-230](), [examples/data_preprocess/countdown.py](), [scripts/train_tiny_zero.sh]()

## Prerequisites

TinyZero requires the following system components:

- Python ≥ 3.9 
- CUDA ≥ 12.1
- GPU memory: 24GB+ for 1.5B models, 40GB+ for 3B models
- Dependencies: PyTorch 2.4.0, vLLM ≤ 0.6.3, Ray, transformers < 4.48

Sources: [requirements.txt:1-15](), [pyproject.toml:24-44](), [docs/start/install.rst:4-10]()

## High-Level Workflow

The TinyZero training workflow follows a standard reinforcement learning pattern with distributed execution:

**PPO Training Flow with Code Components**
```mermaid
sequenceDiagram
    participant MainPPO as "main_ppo.py"
    participant RayPPOTrainer as "RayPPOTrainer"
    participant ActorWorker as "ActorRolloutRefWorker"
    participant CriticWorker as "CriticWorker"
    participant RewardManager as "RewardManager"
    
    MainPPO->>RayPPOTrainer: Initialize with config
    RayPPOTrainer->>ActorWorker: generate_sequences(batch)
    ActorWorker->>RayPPOTrainer: Return generated responses
    RayPPOTrainer->>CriticWorker: compute_values(batch)
    CriticWorker->>RayPPOTrainer: Return value predictions
    RayPPOTrainer->>RewardManager: compute rewards
    RewardManager->>RayPPOTrainer: Return reward scores
    RayPPOTrainer->>CriticWorker: update_critic(batch)
    RayPPOTrainer->>ActorWorker: update_actor(batch)
```

Sources: [verl/trainer/main_ppo.py](), [docs/workers/ray_trainer.rst:100-244]()

## Getting Started Steps

1. **Installation and Setup**: Install dependencies and configure environment
   - See [Installation and Setup](#2.1) for detailed instructions

2. **Quick Start Guide**: Run your first TinyZero training
   - See [Quick Start Guide](#2.2) for step-by-step tutorial

## Key Configuration Components

TinyZero uses Hydra configuration management with several key configuration files:

| Configuration File | Purpose | Key Settings |
|-------------------|---------|--------------|
| `ppo_trainer.yaml` | Core PPO training parameters | Batch sizes, learning rates, epochs |
| `countdown` reward config | Countdown task reward function | Target validation, equation scoring |
| Environment variables | Runtime configuration | Model paths, GPU allocation |

The main entry point `verl.trainer.main_ppo` accepts configuration overrides for all training parameters.

Sources: [verl/trainer/config/ppo_trainer.yaml](), [verl/trainer/main_ppo.py]()

## Understanding the Training Flow

The PPO training flow in TinyZero consists of several key steps that form a reinforcement learning cycle:

```mermaid
sequenceDiagram
    participant Driver as Driver Process
    participant ActorWG as Actor/Rollout Worker Group
    participant CriticWG as Critic Worker Group
    participant RefWG as Reference Policy Worker Group
    
    Driver->>Driver: Load batch from dataloader
    Driver->>ActorWG: Send batch for generation
    ActorWG->>ActorWG: Generate sequences
    ActorWG->>Driver: Return generation results
    
    Driver->>RefWG: Compute reference log probabilities
    RefWG->>Driver: Return reference log probs
    
    Driver->>CriticWG: Compute values
    CriticWG->>Driver: Return values
    
    Driver->>Driver: Compute rewards
    Driver->>Driver: Apply KL penalty
    Driver->>Driver: Compute advantages
    
    Driver->>CriticWG: Update critic model
    CriticWG->>Driver: Return critic metrics
    
    Driver->>ActorWG: Update actor model
    ActorWG->>Driver: Return actor metrics
    
    Driver->>Driver: Log metrics
    Driver->>Driver: Periodically save checkpoints
```

Sources: [docs/workers/ray_trainer.rst:100-244]()

## Key Training Parameters

The training process can be customized through various parameters in the training script:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `data.train_files` | Path to training dataset | `$DATA_DIR/train.parquet` |
| `data.val_files` | Path to validation dataset | `$DATA_DIR/test.parquet` |
| `data.train_batch_size` | Training batch size | 256 |
| `data.val_batch_size` | Validation batch size | 1312 |
| `data.max_prompt_length` | Maximum prompt length | 256 |
| `data.max_response_length` | Maximum response length | 1024 |
| `actor_rollout_ref.model.path` | Path to base model | `$BASE_MODEL` |
| `actor_rollout_ref.actor.optim.lr` | Actor learning rate | 1e-6 |
| `critic.optim.lr` | Critic learning rate | 1e-5 |
| `algorithm.kl_ctrl.kl_coef` | KL penalty coefficient | 0.001 |
| `trainer.n_gpus_per_node` | GPUs per node | `$N_GPUS` |
| `trainer.total_epochs` | Total training epochs | 15 |

Sources: [scripts/train_tiny_zero.sh:1-32]()

## Reward System

The reward system is a critical component of reinforcement learning in TinyZero. For the countdown task, the reward function:

1. Extracts the solution equation from the model's output
2. Validates that the equation only uses available numbers once
3. Evaluates the equation to check if it equals the target number
4. Assigns a score based on correctness

```mermaid
flowchart TD
    subgraph "Countdown Task Reward System"
        ModelOutput["Model Output"] --> ExtractSolution["extract_solution()"]
        ExtractSolution --> ValidateEquation["validate_equation()"]
        ValidateEquation --> EvaluateEquation["evaluate_equation()"]
        EvaluateEquation --> ComputeScore["compute_score()"]
        
        TargetNumber["Target Number"] --> ComputeScore
        AvailableNumbers["Available Numbers"] --> ComputeScore
        
        ComputeScore --> RewardScore["Final Reward Score"]
    end
```

Sources: [verl/utils/reward_score/countdown.py:1-111]()

## Experiment Tracking

TinyZero integrates with Weights & Biases (wandb) for experiment tracking. Training progress, metrics, and results are automatically logged when configured:

```bash
# Add to your training script or command
trainer.logger=['wandb']
trainer.project_name=TinyZero
trainer.experiment_name=$EXPERIMENT_NAME
```

You can view the experiment logs at: https://wandb.ai/jiayipan/TinyZero

Sources: [README.md:11-12](), [scripts/train_tiny_zero.sh:22-30]()

## Troubleshooting

### Out-of-Memory Issues

If you encounter out-of-memory errors, try these solutions:

1. Enable gradient checkpointing:
   ```bash
   critic.model.enable_gradient_checkpointing=True
   ```
   
2. Reduce batch sizes:
   ```bash
   actor_rollout_ref.actor.ppo_mini_batch_size=32  # Default is 64
   actor_rollout_ref.actor.ppo_micro_batch_size=4  # Default is 8
   ```

3. Increase GPU count or use a model with fewer parameters

Sources: [README.md:47-47](), [docs/start/quickstart.rst:132-138]()

## Next Steps

After successfully setting up and running TinyZero, you might want to:

1. Explore the [Core Training System](#3) to understand the PPO training architecture in more depth
2. Learn about the [Reward System](#5) to customize rewards for your specific tasks
3. Experiment with different models and tasks by modifying the configuration
4. Contribute to the TinyZero project by adding new features or fixing issues

Sources: [README.md:1-113]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile.ngc.vllm](docker/Dockerfile.ngc.vllm)
- [docker/Dockerfile.vemlp.vllm.te](docker/Dockerfile.vemlp.vllm.te)
- [examples/ppo_trainer/run_deepseek_megatron.sh](examples/ppo_trainer/run_deepseek_megatron.sh)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [verl/version/version](verl/version/version)
- [verl/workers/critic/megatron_critic.py](verl/workers/critic/megatron_critic.py)

</details>



This document provides comprehensive instructions for installing and setting up the TinyZero environment, including all required dependencies and configurations needed to run PPO training on countdown and mathematical reasoning tasks.

For information about running your first training session, see [Quick Start Guide](#2.2). For details about configuring training parameters, see [PPO Configuration](#6.1).

## System Requirements

TinyZero requires a Linux environment with NVIDIA GPUs and specific software dependencies. The system is built on the veRL framework and requires distributed computing capabilities through Ray.

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| GPUs | 1x NVIDIA GPU (8GB+ VRAM) | 8x NVIDIA A100/H100 |
| CPU | 16 cores | 32+ cores |
| RAM | 32GB | 128GB+ |
| Storage | 100GB | 500GB+ |
| Network | 1Gbps | 10Gbps+ (for multi-node) |

### Software Requirements

- **OS**: Ubuntu 20.04+ or CentOS 8+
- **Python**: 3.8+
- **CUDA**: 11.8+ or 12.1+
- **Driver**: NVIDIA 525.60.13+

## Installation Methods

### Method 1: pip Installation (Recommended)

Install TinyZero directly from the repository using pip:

```bash
git clone https://github.com/Jiayi-Pan/TinyZero.git
cd TinyZero
pip install -e .
```

This method uses the configuration in [pyproject.toml:1-78]() and installs all dependencies listed in [requirements.txt:1-15]().

### Method 2: Docker Installation

TinyZero provides pre-built Docker images with all dependencies configured:

#### NGC-based Image (Recommended for A100/H100)
```bash
# Build the NGC-based image
docker build -f docker/Dockerfile.ngc.vllm -t tinyzero:ngc .

# Run with GPU support
docker run --gpus all -it tinyzero:ngc bash
```

#### VEMLP-based Image
```bash
# Build the VEMLP-based image
docker build -f docker/Dockerfile.vemlp.vllm.te -t tinyzero:vemlp .

# Run with GPU support
docker run --gpus all -it tinyzero:vemlp bash
```

### Method 3: Manual Installation

For custom environments, install dependencies manually:

```bash
# Install PyTorch with CUDA support
pip install torch==2.4.0 torchvision==0.19.0 torchaudio==2.4.0 --index-url https://download.pytorch.org/whl/cu124

# Install core dependencies
pip install accelerate codetiming datasets dill hydra-core numpy pybind11 tensordict transformers

# Install vLLM and Ray
pip install vllm==0.6.3 ray

# Install flash-attn (requires compilation)
pip install flash-attn==2.7.0.post2 --no-build-isolation

# Optional: Install Apex for optimized training
MAX_JOBS=4 pip install -v --disable-pip-version-check --no-cache-dir --no-build-isolation \
    --config-settings "--build-option=--cpp_ext" --config-settings "--build-option=--cuda_ext" \
    git+https://github.com/NVIDIA/apex
```

## Installation Architecture

The following diagram shows the dependency structure and installation components:

```mermaid
graph TB
    subgraph "Core Framework"
        verl["verl package<br/>Version 0.1"]
        pyproject["pyproject.toml<br/>PEP 621 metadata"]
        setup["setup.py<br/>Fallback installer"]
    end
    
    subgraph "Python Dependencies"
        torch["torch==2.4.0<br/>Deep learning framework"]
        transformers["transformers<4.48<br/>Model loading"]
        accelerate["accelerate<br/>Training utilities"]
        ray["ray<br/>Distributed computing"]
        vllm["vllm<=0.6.3<br/>Inference engine"]
        tensordict["tensordict<0.6<br/>Data structures"]
        hydra["hydra-core<br/>Configuration"]
        flashattn["flash-attn<br/>Attention optimization"]
    end
    
    subgraph "Optional Components"
        apex["apex<br/>NVIDIA optimizations"]
        wandb["wandb<br/>Experiment tracking"]
        te["TransformerEngine<br/>FP8 training"]
    end
    
    subgraph "Docker Images"
        ngc["Dockerfile.ngc.vllm<br/>NGC base image"]
        vemlp["Dockerfile.vemlp.vllm.te<br/>VEMLP base image"]
    end
    
    pyproject --> verl
    setup --> verl
    verl --> torch
    verl --> transformers
    verl --> accelerate
    verl --> ray
    verl --> vllm
    verl --> tensordict
    verl --> hydra
    verl --> flashattn
    
    torch --> apex
    transformers --> wandb
    flashattn --> te
    
    ngc --> apex
    ngc --> te
    vemlp --> apex
    vemlp --> te
```

Sources: [pyproject.toml:1-78](), [requirements.txt:1-15](), [setup.py:1-54](), [docker/Dockerfile.ngc.vllm:1-44](), [docker/Dockerfile.vemlp.vllm.te:1-42]()

## Environment Configuration

### Python Environment Setup

Create and activate a virtual environment:

```bash
# Create virtual environment
python -m venv tinyzero-env
source tinyzero-env/bin/activate

# Upgrade pip
pip install --upgrade pip setuptools wheel
```

### CUDA Environment Variables

Set required environment variables for CUDA and distributed training:

```bash
export CUDA_HOME=/usr/local/cuda
export PATH=$CUDA_HOME/bin:$PATH
export LD_LIBRARY_PATH=$CUDA_HOME/lib64:$LD_LIBRARY_PATH

# For multi-node training
export NCCL_SOCKET_IFNAME=eth0
export NCCL_IB_DISABLE=1
```

### Ray Configuration

Configure Ray for distributed training:

```bash
# Set Ray temporary directory
export RAY_TMPDIR=/tmp/ray

# Configure Ray object store
export RAY_OBJECT_STORE_ALLOW_SLOW_STORAGE=1
```

## Docker Setup Details

### NGC Container Configuration

The NGC-based container provides a complete environment with pre-installed dependencies:

```mermaid
graph LR
    subgraph "NGC Base Image"
        nvidia["nvcr.io/nvidia/pytorch:24.05-py3<br/>NVIDIA PyTorch container"]
    end
    
    subgraph "Dependency Installation"
        uninstall["Uninstall conflicting packages<br/>pytorch-quantization, etc."]
        torch_install["Install torch==2.4.0<br/>with CUDA 12.4 support"]
        verl_deps["Install veRL dependencies<br/>accelerate, datasets, etc."]
        vllm_install["Install vLLM==0.6.3<br/>includes Ray dependency"]
        flashattn_install["Install flash-attn==2.7.0.post2<br/>pre-built wheel"]
        apex_install["Install NVIDIA Apex<br/>MAX_JOBS=4 compilation"]
        te_install["Install TransformerEngine<br/>v1.7 with flash-attn 2.5.8"]
    end
    
    subgraph "Final Environment"
        wandb["wandb==0.18.7<br/>Experiment tracking"]
        pyspy["py-spy<br/>Profiling tool"]
    end
    
    nvidia --> uninstall
    uninstall --> torch_install
    torch_install --> verl_deps
    verl_deps --> vllm_install
    vllm_install --> flashattn_install
    flashattn_install --> apex_install
    apex_install --> te_install
    te_install --> wandb
    wandb --> pyspy
```

Sources: [docker/Dockerfile.ngc.vllm:1-44]()

### VEMLP Container Configuration

The VEMLP container provides an alternative base image with similar capabilities:

```mermaid
graph LR
    subgraph "VEMLP Base"
        vemlp["haibinlin/verl:v0.0.5-th2.4.0-cu124-base<br/>Pre-configured PyTorch 2.4.0"]
    end
    
    subgraph "Package Installation"
        config["Unset pip index configuration<br/>Use default PyPI"]
        core["Install core dependencies<br/>torch, transformers, etc."]
        flash["Install flash-attn==2.7.0.post2<br/>Optimized attention"]
        vllm["Install vLLM==0.6.3, Ray==2.10<br/>Inference and distributed"]
        apex["Install NVIDIA Apex<br/>MAX_JOBS=4 compilation"]
        te["Install TransformerEngine v1.7<br/>with flash-attn 2.5.3"]
    end
    
    vemlp --> config
    config --> core
    core --> flash
    flash --> vllm
    vllm --> apex
    apex --> te
```

Sources: [docker/Dockerfile.vemlp.vllm.te:1-42]()

## Installation Verification

### Basic Installation Check

Verify the installation by importing key modules:

```python
import verl
import torch
import transformers
import vllm
import ray
import flash_attn

print(f"veRL version: {verl.__version__}")
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"GPU count: {torch.cuda.device_count()}")
```

### Distributed Training Check

Test Ray cluster initialization:

```python
import ray
ray.init()
print(f"Ray cluster resources: {ray.cluster_resources()}")
ray.shutdown()
```

### Training Script Verification

Test the training entry point:

```bash
python -m verl.trainer.main_ppo --help
```

This should display the Hydra configuration options without errors.

## Common Installation Issues

### Flash Attention Compilation Errors

**Problem**: Flash attention fails to compile with insufficient memory.

**Solution**: 
```bash
# Limit compilation jobs
MAX_JOBS=2 pip install flash-attn==2.7.0.post2 --no-build-isolation
```

### CUDA Version Mismatch

**Problem**: PyTorch CUDA version doesn't match system CUDA.

**Solution**:
```bash
# Check CUDA version
nvcc --version
nvidia-smi

# Install matching PyTorch version
pip install torch==2.4.0 --index-url https://download.pytorch.org/whl/cu124
```

### Ray Initialization Failures

**Problem**: Ray fails to start with resource allocation errors.

**Solution**:
```bash
# Clear Ray temporary files
rm -rf /tmp/ray

# Set environment variables
export RAY_TMPDIR=/tmp/ray
export RAY_OBJECT_STORE_ALLOW_SLOW_STORAGE=1
```

### Megatron Import Errors

**Problem**: Megatron modules fail to import in distributed workers.

**Solution**: Ensure proper CUDA environment and check [verl/workers/critic/megatron_critic.py:36-38]() for required imports.

## Next Steps

After successful installation, proceed to:
1. [Quick Start Guide](#2.2) for running your first training
2. [PPO Configuration](#6.1) for customizing training parameters
3. [TinyZero Countdown Demo](#7.1) for the complete workflow example

Sources: [requirements.txt:1-15](), [pyproject.toml:1-78](), [setup.py:1-54](), [docker/Dockerfile.ngc.vllm:1-44](), [docker/Dockerfile.vemlp.vllm.te:1-42](), [verl/version/version:1](), [examples/ppo_trainer/run_deepseek_megatron.sh:1-33]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OLD_README.md](OLD_README.md)
- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/start/install.rst](docs/start/install.rst)
- [docs/start/quickstart.rst](docs/start/quickstart.rst)
- [docs/workers/ray_trainer.rst](docs/workers/ray_trainer.rst)
- [examples/data_preprocess/countdown.py](examples/data_preprocess/countdown.py)
- [scripts/train_tiny_zero.sh](scripts/train_tiny_zero.sh)
- [verl/utils/reward_score/countdown.py](verl/utils/reward_score/countdown.py)

</details>



This guide walks you through running the TinyZero countdown task demo and understanding the basic training workflow. It provides a hands-on introduction to training a language model using PPO to solve arithmetic reasoning tasks.

For detailed installation instructions, see [Installation and Setup](#2.1). For comprehensive training configuration options, see [PPO Configuration](#6.1).

## Prerequisites

Before starting, ensure you have:
- TinyZero installed with all dependencies
- At least 1 GPU with 8GB+ memory for small models (0.5B-1.5B parameters)
- At least 2 GPUs with 16GB+ memory for 3B+ models
- Access to a base language model (e.g., Qwen2.5-0.5B, Qwen2.5-3B)

## Countdown Task Overview

The countdown task challenges a language model to create arithmetic equations using given numbers to reach a target value. For example, given numbers `[2, 3, 5, 7, 11, 13]` and target `42`, the model must generate a valid equation like `(2 + 5) * 7 - 7 = 42`.

```mermaid
graph TD
    Input["Input: Target=42, Numbers=[2,3,5,7,11,13]"]
    Process["Model generates reasoning in <think> tags"]
    Output["Output: <answer>(2+5)*7-7</answer>"]
    Reward["Reward: 1.0 if correct, 0.1 if wrong format, 0 if invalid"]
    
    Input --> Process
    Process --> Output
    Output --> Reward
```

**TinyZero Countdown Task Flow**

Sources: [examples/data_preprocess/countdown.py:1-132](), [verl/utils/reward_score/countdown.py:1-111]()

## Step 1: Data Preparation

The first step is generating and preprocessing the countdown task dataset. The preprocessing script creates training and test datasets with proper formatting for the PPO trainer.

```bash
conda activate zero
python ./examples/data_preprocess/countdown.py --local_dir {path_to_your_dataset}
```

### Data Generation Process

```mermaid
graph LR
    GenDataset["gen_dataset()"] --> RandomSample["Generate random target & numbers"]
    RandomSample --> MakePrefix["make_prefix()"]
    MakePrefix --> BaseTemplate["Base model template"]
    MakePrefix --> QwenTemplate["Qwen-instruct template"]
    BaseTemplate --> ParquetTrain["train.parquet"]
    QwenTemplate --> ParquetTest["test.parquet"]
    
    ParquetTrain --> DataFields["Fields: prompt, data_source, ability, reward_model, extra_info"]
    ParquetTest --> DataFields
```

**Data Preprocessing Pipeline**

The `gen_dataset` function creates random countdown problems, while `make_prefix` formats them according to the model template. The output contains structured data ready for PPO training.

Sources: [examples/data_preprocess/countdown.py:15-51](), [examples/data_preprocess/countdown.py:53-66](), [examples/data_preprocess/countdown.py:94-121]()

## Step 2: Training Configuration

Set up the necessary environment variables before training. These control model paths, GPU allocation, and experiment settings.

```bash
export N_GPUS=1                                    # Number of GPUs
export BASE_MODEL={path_to_your_model}            # Base model path
export DATA_DIR={path_to_your_dataset}            # Dataset directory
export ROLLOUT_TP_SIZE=1                          # Tensor parallelism size
export EXPERIMENT_NAME=countdown-qwen2.5-0.5b     # Experiment identifier
export VLLM_ATTENTION_BACKEND=XFORMERS            # Attention backend
```

For 3B+ models, increase GPU allocation and tensor parallelism:

```bash
export N_GPUS=2
export ROLLOUT_TP_SIZE=2
export EXPERIMENT_NAME=countdown-qwen2.5-3b
```

Sources: [README.md:51-78](), [scripts/train_tiny_zero.sh:1-32]()

## Step 3: Launch Training

Execute the training script which invokes the main PPO trainer with countdown-specific configurations.

```bash
conda activate zero
bash ./scripts/train_tiny_zero.sh
```

### Training Architecture

```mermaid
graph TB
    subgraph "Training Script"
        TrainScript["scripts/train_tiny_zero.sh"]
        EnvVars["Environment Variables"]
        MainPPO["verl.trainer.main_ppo"]
    end
    
    subgraph "PPO Components"
        Actor["Actor Model (Policy)"]
        Critic["Critic Model (Value)"]
        Rollout["Rollout Engine (vLLM)"]
        Ref["Reference Model"]
    end
    
    subgraph "Reward System"
        CountdownReward["countdown.compute_score()"]
        ExtractSol["extract_solution()"]
        ValidateEq["validate_equation()"]
        EvaluateEq["evaluate_equation()"]
    end
    
    TrainScript --> EnvVars
    EnvVars --> MainPPO
    MainPPO --> Actor
    MainPPO --> Critic
    MainPPO --> Rollout
    MainPPO --> Ref
    
    Actor --> CountdownReward
    CountdownReward --> ExtractSol
    ExtractSol --> ValidateEq
    ValidateEq --> EvaluateEq
```

**PPO Training Architecture for Countdown Task**

The training script configures the PPO components and connects them to the countdown reward function for scoring generated solutions.

Sources: [scripts/train_tiny_zero.sh:1-32](), [verl/utils/reward_score/countdown.py:59-111]()

## Step 4: Understanding the Reward System

The countdown reward system evaluates model outputs through a multi-stage process that checks both format correctness and mathematical validity.

### Reward Scoring Pipeline

```mermaid
graph TD
    SolutionStr["Model Output String"]
    ExtractSol["extract_solution()"]
    ParseAnswer["Parse <answer> tags"]
    ValidateEq["validate_equation()"]
    CheckNumbers["Check number usage"]
    EvaluateEq["evaluate_equation()"]
    SafeEval["Safe arithmetic evaluation"]
    ComputeScore["compute_score()"]
    
    SolutionStr --> ExtractSol
    ExtractSol --> ParseAnswer
    ParseAnswer --> ValidateEq
    ValidateEq --> CheckNumbers
    CheckNumbers --> EvaluateEq
    EvaluateEq --> SafeEval
    SafeEval --> ComputeScore
    
    ComputeScore --> Correct["Score: 1.0 (Correct)"]
    ComputeScore --> Wrong["Score: 0.1 (Wrong format)"]
    ComputeScore --> Invalid["Score: 0.0 (Invalid)"]
```

**Countdown Reward Scoring Process**

The reward function assigns scores based on three criteria:
- **1.0**: Correct equation that equals the target
- **0.1**: Valid format but incorrect result
- **0.0**: Invalid format or parsing error

Sources: [verl/utils/reward_score/countdown.py:7-26](), [verl/utils/reward_score/countdown.py:28-42](), [verl/utils/reward_score/countdown.py:44-57](), [verl/utils/reward_score/countdown.py:59-111]()

## Training Configuration Details

The training script uses specific hyperparameters optimized for the countdown task:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `data.train_batch_size` | 256 | Training batch size |
| `data.max_prompt_length` | 256 | Maximum prompt tokens |
| `data.max_response_length` | 1024 | Maximum response tokens |
| `actor_rollout_ref.actor.optim.lr` | 1e-6 | Actor learning rate |
| `critic.optim.lr` | 1e-5 | Critic learning rate |
| `algorithm.kl_ctrl.kl_coef` | 0.001 | KL divergence coefficient |
| `trainer.total_epochs` | 15 | Total training epochs |

The configuration balances exploration and exploitation while maintaining training stability for reasoning tasks.

Sources: [scripts/train_tiny_zero.sh:2-31]()

## Monitoring Training Progress

During training, monitor key metrics to track learning progress:

- **`critic/score/mean`**: Average reward scores
- **`actor/entropy_loss`**: Model exploration level  
- **`critic/vf_loss`**: Value function accuracy
- **`response_length/mean`**: Average response length
- **`timing/gen`**: Generation time per batch

The model should gradually improve its ability to generate correct arithmetic equations as training progresses.

Sources: [docs/start/quickstart.rst:113-119]()

## Next Steps

After completing the countdown task demo:

1. **Experiment with different models**: Try larger models (3B+) for more sophisticated reasoning
2. **Customize reward functions**: Modify the scoring logic for different task requirements
3. **Scale training**: Use multi-GPU setups for larger models and datasets
4. **Explore other tasks**: Apply the same framework to GSM8k mathematical reasoning

For advanced configuration options, see [PPO Configuration](#6.1). For other training workflows, see [GSM8k Training](#7.2).

Sources: [README.md:67-78](), [README.md:80-99]()

---

# Page: Core Training System

# Core Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/data_preprocess/arth.py](examples/data_preprocess/arth.py)
- [examples/data_preprocess/multiply.py](examples/data_preprocess/multiply.py)
- [verl/trainer/config/ppo_trainer.yaml](verl/trainer/config/ppo_trainer.yaml)
- [verl/trainer/main_ppo.py](verl/trainer/main_ppo.py)
- [verl/trainer/ppo/ray_trainer.py](verl/trainer/ppo/ray_trainer.py)
- [verl/utils/dataset/rl_dataset.py](verl/utils/dataset/rl_dataset.py)
- [verl/utils/reward_score/multiply.py](verl/utils/reward_score/multiply.py)

</details>



## Purpose and Scope

The Core Training System implements the fundamental PPO (Proximal Policy Optimization) training framework for reinforcement learning from human feedback (RLHF). It orchestrates the distributed training of actor and critic models using Ray for scalability and supports both rule-based and model-based reward functions.

This page covers the central training orchestration and PPO algorithm implementation. For specific worker implementations, see [Worker Architecture](#3.3). For reward system details, see [Reward System](#5). For distributed training strategies, see [Distributed Training Strategies](#4).

## Architecture Overview

The core training system is built around the `RayPPOTrainer` class, which coordinates distributed PPO training through Ray worker groups. The `RewardManager` handles reward computation from various sources, while the training loop orchestrates the entire RLHF process.

### Core Training Components

```mermaid
graph TB
    subgraph "Entry Point"
        main_ppo["main_ppo.py<br/>@hydra.main"]
        main_task["main_task<br/>@ray.remote"]
    end
    
    subgraph "Training Orchestration"
        RayPPOTrainer["RayPPOTrainer<br/>Core Training Loop"]
        ResourcePoolManager["ResourcePoolManager<br/>GPU Resource Management"]
        RayWorkerGroup["RayWorkerGroup<br/>Distributed Worker Management"]
    end
    
    subgraph "Reward Management"
        RewardManager["RewardManager<br/>Reward Computation"]
        reward_score_fn["reward_score functions<br/>gsm8k, countdown, math"]
    end
    
    subgraph "Data Pipeline"
        RLHFDataset["RLHFDataset<br/>Parquet Data Loading"]
        DataLoader["DataLoader<br/>Batch Processing"]
        DataProto["DataProto<br/>Unified Data Protocol"]
    end
    
    subgraph "Training Algorithm"
        apply_kl_penalty["apply_kl_penalty<br/>KL Divergence Control"]
        compute_advantage["compute_advantage<br/>GAE/GRPO Advantage"]
        AdaptiveKLController["AdaptiveKLController<br/>KL Coefficient Adaptation"]
    end
    
    main_ppo --> main_task
    main_task --> RayPPOTrainer
    main_task --> RewardManager
    main_task --> ResourcePoolManager
    
    RayPPOTrainer --> RayWorkerGroup
    RayPPOTrainer --> RLHFDataset
    RayPPOTrainer --> DataLoader
    RayPPOTrainer --> apply_kl_penalty
    RayPPOTrainer --> compute_advantage
    RayPPOTrainer --> AdaptiveKLController
    
    RewardManager --> reward_score_fn
    
    RLHFDataset --> DataProto
    DataLoader --> DataProto
```

**Sources:** [verl/trainer/main_ppo.py:1-194](), [verl/trainer/ppo/ray_trainer.py:1-690]()

## PPO Training Flow

The PPO training follows a structured pipeline from data preparation through policy updates. The `RayPPOTrainer.fit()` method coordinates the entire process across distributed workers.

### Training Pipeline Flow

```mermaid
graph LR
    subgraph "Data Preparation"
        batch_dict["batch_dict<br/>from DataLoader"]
        DataProto_from_single_dict["DataProto.from_single_dict<br/>Data Conversion"]
        gen_batch["gen_batch<br/>pop input_ids, attention_mask"]
    end
    
    subgraph "Generation Phase"
        generate_sequences["actor_rollout_wg<br/>.generate_sequences"]
        batch_repeat["batch.repeat<br/>n rollouts per prompt"]
        balance_batch["_balance_batch<br/>Token Distribution"]
    end
    
    subgraph "Score Computation"
        compute_ref_log_prob["ref_policy_wg<br/>.compute_ref_log_prob"]
        compute_values["critic_wg<br/>.compute_values"]
        reward_fn["reward_fn<br/>RewardManager.__call__"]
        compute_rm_score["rm_wg<br/>.compute_rm_score"]
    end
    
    subgraph "Advantage Computation"
        apply_kl_penalty_fn["apply_kl_penalty<br/>KL Penalty Application"]
        compute_advantage_fn["compute_advantage<br/>GAE/GRPO Computation"]
    end
    
    subgraph "Model Updates"
        update_critic["critic_wg<br/>.update_critic"]
        update_actor["actor_rollout_wg<br/>.update_actor"]
    end
    
    batch_dict --> DataProto_from_single_dict
    DataProto_from_single_dict --> gen_batch
    gen_batch --> generate_sequences
    generate_sequences --> batch_repeat
    batch_repeat --> balance_batch
    
    balance_batch --> compute_ref_log_prob
    compute_ref_log_prob --> compute_values
    compute_values --> compute_rm_score
    compute_rm_score --> reward_fn
    
    reward_fn --> apply_kl_penalty_fn
    apply_kl_penalty_fn --> compute_advantage_fn
    
    compute_advantage_fn --> update_critic
    update_critic --> update_actor
```

**Sources:** [verl/trainer/ppo/ray_trainer.py:547-689]()

## Key Components

### RayPPOTrainer

The `RayPPOTrainer` class serves as the central coordinator for distributed PPO training. It manages worker groups, orchestrates the training loop, and handles checkpointing.

| Method | Purpose |
|--------|---------|
| `__init__` | Initialize trainer with config, tokenizer, and worker mappings |
| `init_workers` | Create resource pools and spawn distributed workers |
| `fit` | Main training loop with generation, scoring, and updates |
| `_validate` | Validation using rule-based reward functions |
| `_save_checkpoint` | Save actor and critic model checkpoints |
| `_balance_batch` | Balance token distribution across workers |

**Sources:** [verl/trainer/ppo/ray_trainer.py:291-690]()

### RewardManager

The `RewardManager` handles reward computation from multiple sources, supporting both rule-based and model-based scoring.

```python
class RewardManager:
    def __init__(self, tokenizer, num_examine):
        self.tokenizer = tokenizer
        self.num_examine = num_examine
    
    def __call__(self, data: DataProto):
        # Compute rewards using appropriate scoring function
        # based on data_source field
```

The reward manager selects appropriate scoring functions using `_select_rm_score_fn()` based on the data source:

| Data Source | Scoring Function |
|-------------|------------------|
| `openai/gsm8k` | `gsm8k.compute_score` |
| `lighteval/MATH` | `math.compute_score` |
| `countdown` | `countdown.compute_score` |
| `multiply/arithmetic` | `multiply.compute_score` |

**Sources:** [verl/trainer/main_ppo.py:37-91]()

### Resource Pool Management

The `ResourcePoolManager` handles GPU resource allocation and worker placement across the Ray cluster.

```python
@dataclass
class ResourcePoolManager:
    resource_pool_spec: dict[str, list[int]]
    mapping: dict[Role, str]
    resource_pool_dict: dict[str, RayResourcePool]
```

**Sources:** [verl/trainer/ppo/ray_trainer.py:54-78]()

## Training Loop Implementation

The core training loop in `RayPPOTrainer.fit()` implements the PPO algorithm with the following key phases:

### Generation Phase
1. **Sequence Generation**: `actor_rollout_wg.generate_sequences(gen_batch)`
2. **Batch Repetition**: `batch.repeat(repeat_times=n, interleave=True)`
3. **Load Balancing**: `_balance_batch()` redistributes sequences for optimal token distribution

### Scoring Phase
1. **Reference Policy**: `ref_policy_wg.compute_ref_log_prob(batch)` (if enabled)
2. **Value Computation**: `critic_wg.compute_values(batch)` (for GAE)
3. **Reward Model**: `rm_wg.compute_rm_score(batch)` (if enabled)
4. **Rule-based Rewards**: `reward_fn(batch)` via `RewardManager`

### Advantage Computation
1. **KL Penalty**: `apply_kl_penalty()` with `AdaptiveKLController`
2. **Advantage Estimation**: `compute_advantage()` using GAE or GRPO

### Model Updates
1. **Critic Update**: `critic_wg.update_critic(batch)`
2. **Actor Update**: `actor_rollout_wg.update_actor(batch)` (after warmup)

**Sources:** [verl/trainer/ppo/ray_trainer.py:575-689]()

## Algorithm Implementation Details

### KL Penalty Control

The system implements adaptive KL penalty control through `AdaptiveKLController`:

```python
def apply_kl_penalty(data: DataProto, kl_ctrl: AdaptiveKLController):
    kld = core_algos.kl_penalty(old_log_probs, ref_log_prob)
    beta = kl_ctrl.value
    token_level_rewards = token_level_scores - beta * kld
    kl_ctrl.update(current_kl=current_kl, n_steps=batch_size)
```

**Sources:** [verl/trainer/ppo/ray_trainer.py:84-113]()

### Advantage Estimation

The framework supports multiple advantage estimation methods:

| Method | Implementation |
|--------|---------------|
| GAE | `core_algos.compute_gae_advantage_return()` |
| GRPO | `core_algos.compute_grpo_outcome_advantage()` |

**Sources:** [verl/trainer/ppo/ray_trainer.py:116-147]()

## Configuration System

The training system uses Hydra for configuration management with the main config file at `verl/trainer/config/ppo_trainer.yaml`. Key configuration sections include:

| Section | Purpose |
|---------|---------|
| `data` | Dataset paths, batch sizes, sequence lengths |
| `actor_rollout_ref` | Actor model, rollout engine, reference policy |
| `critic` | Critic model configuration and training parameters |
| `reward_model` | Reward model settings (optional) |
| `algorithm` | PPO algorithm parameters (gamma, lambda, KL control) |
| `trainer` | Training loop settings, logging, checkpointing |

**Sources:** [verl/trainer/config/ppo_trainer.yaml:1-160]()

---

# Page: Main PPO Entry Point

# Main PPO Entry Point

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/data_preprocess/arth.py](examples/data_preprocess/arth.py)
- [examples/data_preprocess/multiply.py](examples/data_preprocess/multiply.py)
- [verl/trainer/main_ppo.py](verl/trainer/main_ppo.py)
- [verl/utils/dataset/rl_dataset.py](verl/utils/dataset/rl_dataset.py)
- [verl/utils/reward_score/multiply.py](verl/utils/reward_score/multiply.py)

</details>



This document covers the main entry point for PPO training in TinyZero, specifically the `verl.trainer.main_ppo` module. This module serves as the primary orchestrator for distributed PPO training, handling reward management, worker configuration, and training initialization. For details about the distributed training coordination itself, see [RayPPOTrainer](#3.2). For information about individual worker implementations, see [Worker Architecture](#3.3).

## System Overview

The main PPO entry point consists of two primary components: the `RewardManager` class for handling reward scoring across different datasets, and the training orchestration functions that configure and launch distributed PPO training using Ray.

```mermaid
graph TB
    subgraph "Main PPO Entry Point"
        main["main()<br/>Hydra Entry Point"]
        main_task["main_task()<br/>Training Orchestration"]
        RewardManager["RewardManager<br/>Reward Scoring"]
        reward_select["_select_rm_score_fn()<br/>Reward Function Selection"]
    end
    
    subgraph "External Dependencies"
        HydraConfig["Hydra Config<br/>ppo_trainer.yaml"]
        RayPPOTrainer["RayPPOTrainer<br/>Distributed Coordinator"]
        Workers["Worker Classes<br/>ActorRolloutRefWorker, CriticWorker"]
    end
    
    subgraph "Reward Functions"
        gsm8k_reward["gsm8k.compute_score"]
        math_reward["math.compute_score"]
        multiply_reward["multiply.compute_score"]
        countdown_reward["countdown.compute_score"]
    end
    
    main --> main_task
    main_task --> RewardManager
    main_task --> reward_select
    main_task --> RayPPOTrainer
    
    HydraConfig --> main
    reward_select --> gsm8k_reward
    reward_select --> math_reward
    reward_select --> multiply_reward
    reward_select --> countdown_reward
    
    main_task --> Workers
```

**Sources:** [verl/trainer/main_ppo.py:97-103](), [verl/trainer/main_ppo.py:106-189](), [verl/trainer/main_ppo.py:37-90](), [verl/trainer/main_ppo.py:24-34]()

## Training Orchestration Flow

The training orchestration follows a specific sequence from configuration loading to worker initialization and training execution:

```mermaid
flowchart TD
    start["main()"] --> ray_init["Ray Initialization<br/>ray.init()"]
    ray_init --> remote_task["main_task.remote(config)"]
    
    remote_task --> config_resolve["Config Resolution<br/>OmegaConf.resolve()"]
    config_resolve --> hdfs_copy["Model Download<br/>copy_local_path_from_hdfs()"]
    hdfs_copy --> tokenizer_init["Tokenizer Creation<br/>hf_tokenizer()"]
    
    tokenizer_init --> strategy_check{"Strategy Check<br/>FSDP vs Megatron"}
    strategy_check -->|FSDP| fsdp_workers["Import FSDP Workers<br/>ActorRolloutRefWorker, CriticWorker"]
    strategy_check -->|Megatron| megatron_workers["Import Megatron Workers<br/>ActorRolloutRefWorker, CriticWorker"]
    
    fsdp_workers --> role_mapping["Role Worker Mapping<br/>Role.ActorRollout: ActorRolloutRefWorker"]
    megatron_workers --> role_mapping
    
    role_mapping --> resource_pool["Resource Pool Setup<br/>ResourcePoolManager"]
    resource_pool --> reward_manager["RewardManager Creation<br/>reward_fn, val_reward_fn"]
    reward_manager --> trainer_init["RayPPOTrainer Initialization"]
    trainer_init --> worker_init["trainer.init_workers()"]
    worker_init --> training["trainer.fit()"]
```

**Sources:** [verl/trainer/main_ppo.py:97-103](), [verl/trainer/main_ppo.py:106-189](), [verl/trainer/main_ppo.py:125-138](), [verl/trainer/main_ppo.py:142-146]()

## RewardManager System

The `RewardManager` class handles reward scoring for different datasets and provides debugging capabilities through response examination:

```mermaid
classDiagram
    class RewardManager {
        +tokenizer: PreTrainedTokenizer
        +num_examine: int
        +__init__(tokenizer, num_examine)
        +__call__(data: DataProto) torch.Tensor
        -_process_data_item(data_item) float
        -_decode_sequences(prompt_ids, response_ids) str
    }
    
    class DataProto {
        +batch: dict
        +__len__() int
        +__getitem__(idx) DataProtoItem
    }
    
    class DataProtoItem {
        +batch: dict
        +non_tensor_batch: dict
    }
    
    RewardManager --> DataProto: "processes"
    DataProto --> DataProtoItem: "contains"
    
    note for RewardManager "Handles reward scoring\nfor multiple datasets\nwith debugging output"
```

The `RewardManager.__call__` method processes data in the following sequence:

1. **Pre-computed Rewards Check**: Returns `rm_scores` if already present in batch
2. **Per-item Processing**: Iterates through each data item in the batch
3. **Sequence Decoding**: Combines prompt and response tokens for scoring
4. **Reward Function Selection**: Uses `_select_rm_score_fn()` based on data source
5. **Score Computation**: Applies the selected reward function
6. **Debug Output**: Prints decoded sequences for examination

**Sources:** [verl/trainer/main_ppo.py:37-90](), [verl/trainer/main_ppo.py:45-82]()

## Reward Function Selection

The reward function selection system supports multiple datasets through the `_select_rm_score_fn()` function:

| Data Source | Reward Function | Module |
|-------------|----------------|---------|
| `openai/gsm8k` | `gsm8k.compute_score` | `verl.utils.reward_score.gsm8k` |
| `lighteval/MATH` | `math.compute_score` | `verl.utils.reward_score.math` |
| `multiply`/`arithmetic` | `multiply.compute_score` | `verl.utils.reward_score.multiply` |
| `countdown` | `countdown.compute_score` | `verl.utils.reward_score.countdown` |

The selection process:
1. Extracts `data_source` from `non_tensor_batch`
2. Matches data source string to reward function
3. Calls appropriate `compute_score` function with solution string and ground truth
4. Returns numerical score (typically 0.0 for incorrect, 0.1 for format, 1.0 for correct)

**Sources:** [verl/trainer/main_ppo.py:24-34](), [verl/trainer/main_ppo.py:76-81]()

## Worker Configuration and Resource Management

The system configures workers based on the selected training strategy (FSDP or Megatron):

```mermaid
graph TB
    subgraph "Strategy Selection"
        strategy_check{"config.actor_rollout_ref.actor.strategy"}
        strategy_check -->|"fsdp"| fsdp_path["verl.workers.fsdp_workers"]
        strategy_check -->|"megatron"| megatron_path["verl.workers.megatron_workers"]
    end
    
    subgraph "Worker Classes"
        fsdp_path --> fsdp_actor["ActorRolloutRefWorker"]
        fsdp_path --> fsdp_critic["CriticWorker"]
        megatron_path --> megatron_actor["ActorRolloutRefWorker"]
        megatron_path --> megatron_critic["CriticWorker"]
    end
    
    subgraph "Role Mapping"
        fsdp_actor --> role_actor["Role.ActorRollout: ray.remote(ActorRolloutRefWorker)"]
        fsdp_critic --> role_critic["Role.Critic: ray.remote(CriticWorker)"]
        megatron_actor --> role_actor
        megatron_critic --> role_critic
        role_actor --> role_ref["Role.RefPolicy: ray.remote(ActorRolloutRefWorker)"]
    end
    
    subgraph "Resource Pool"
        resource_spec["resource_pool_spec<br/>global_pool: [n_gpus_per_node] * nnodes"]
        resource_mapping["mapping<br/>Role -> global_pool"]
        resource_manager["ResourcePoolManager"]
    end
    
    role_mapping --> resource_spec
    resource_spec --> resource_manager
    resource_mapping --> resource_manager
```

Optional reward model worker configuration:
- Enabled via `config.reward_model.enable`
- Supports both FSDP and Megatron strategies
- Adds `Role.RewardModel` to the role mapping

**Sources:** [verl/trainer/main_ppo.py:125-138](), [verl/trainer/main_ppo.py:142-156](), [verl/trainer/main_ppo.py:164-172]()

## Training Initialization

The final training initialization creates the `RayPPOTrainer` with all configured components:

```mermaid
graph LR
    subgraph "Trainer Components"
        config["config<br/>Hydra Configuration"]
        tokenizer["tokenizer<br/>HF Tokenizer"]
        role_mapping["role_worker_mapping<br/>Role -> Worker Class"]
        resource_manager["resource_pool_manager<br/>GPU Resource Management"]
        worker_group["ray_worker_group_cls<br/>RayWorkerGroup/NVMegatronRayWorkerGroup"]
        reward_fn["reward_fn<br/>RewardManager(num_examine=0)"]
        val_reward_fn["val_reward_fn<br/>RewardManager(num_examine=1)"]
    end
    
    subgraph "Trainer Initialization"
        trainer_init["RayPPOTrainer()"]
        init_workers["trainer.init_workers()"]
        fit["trainer.fit()"]
    end
    
    config --> trainer_init
    tokenizer --> trainer_init
    role_mapping --> trainer_init
    resource_manager --> trainer_init
    worker_group --> trainer_init
    reward_fn --> trainer_init
    val_reward_fn --> trainer_init
    
    trainer_init --> init_workers
    init_workers --> fit
```

The training reward functions are configured with different examination levels:
- `reward_fn`: `num_examine=0` (no debug output during training)
- `val_reward_fn`: `num_examine=1` (prints one example per data source during validation)

**Sources:** [verl/trainer/main_ppo.py:174-189](), [verl/trainer/main_ppo.py:181-189]()

---

# Page: RayPPOTrainer

# RayPPOTrainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/trainer/config/ppo_trainer.yaml](verl/trainer/config/ppo_trainer.yaml)
- [verl/trainer/ppo/ray_trainer.py](verl/trainer/ppo/ray_trainer.py)

</details>



This document covers the `RayPPOTrainer` class, which serves as the distributed PPO training coordinator in the TinyZero system. The `RayPPOTrainer` orchestrates the entire PPO training workflow using Ray framework for distributed computing, managing multiple worker groups that handle different aspects of the training process including policy generation, value estimation, and model updates.

For information about the overall PPO training system and entry points, see [Main PPO Entry Point](#3.1). For details about individual worker implementations, see [Worker Architecture](#3.3).

## Architecture Overview

The `RayPPOTrainer` implements a single-controller architecture where the driver process coordinates distributed workers through Ray RPC calls. The trainer manages resource allocation, data flow, and synchronization between different worker roles during PPO training.

### Core Components Diagram

```mermaid
graph TB
    subgraph "RayPPOTrainer Class"
        RPT["RayPPOTrainer"]
        RPM["ResourcePoolManager"]
        Config["config"]
        Tokenizer["tokenizer"]
        KLCtrl["kl_ctrl"]
    end
    
    subgraph "Worker Groups"
        ActorRolloutWG["actor_rollout_wg"]
        CriticWG["critic_wg"]  
        RefPolicyWG["ref_policy_wg"]
        RMWG["rm_wg"]
    end
    
    subgraph "Training Loop Methods"
        Fit["fit()"]
        Validate["_validate()"]
        SaveCheckpoint["_save_checkpoint()"]
        BalanceBatch["_balance_batch()"]
    end
    
    subgraph "Data Processing"
        DataLoader["train_dataloader"]
        ValDataLoader["val_dataloader"]
        DataProto["DataProto"]
    end
    
    RPT --> RPM
    RPT --> Config
    RPT --> Tokenizer
    RPT --> KLCtrl
    
    RPT --> ActorRolloutWG
    RPT --> CriticWG
    RPT --> RefPolicyWG
    RPT --> RMWG
    
    RPT --> Fit
    RPT --> Validate
    RPT --> SaveCheckpoint
    RPT --> BalanceBatch
    
    RPT --> DataLoader
    RPT --> ValDataLoader
    
    Fit --> DataProto
```

Sources: [verl/trainer/ppo/ray_trainer.py:291-690]()

### Role-based Worker Architecture

```mermaid
graph LR
    subgraph "Role Enum"
        ActorRole["Role.Actor"]
        RolloutRole["Role.Rollout"] 
        ActorRolloutRole["Role.ActorRollout"]
        CriticRole["Role.Critic"]
        RefPolicyRole["Role.RefPolicy"]
        RewardModelRole["Role.RewardModel"]
        ActorRolloutRefRole["Role.ActorRolloutRef"]
    end
    
    subgraph "Worker Mapping"
        RoleWorkerMapping["role_worker_mapping"]
        WorkerType["WorkerType"]
    end
    
    subgraph "Resource Management"
        ResourcePoolSpec["resource_pool_spec"]
        ResourcePoolDict["resource_pool_dict"]
        Mapping["mapping"]
    end
    
    subgraph "Ray Integration"
        RayResourcePool["RayResourcePool"]
        RayWorkerGroup["RayWorkerGroup"]
        RayClassWithInitArgs["RayClassWithInitArgs"]
    end
    
    ActorRolloutRole --> RoleWorkerMapping
    CriticRole --> RoleWorkerMapping
    RefPolicyRole --> RoleWorkerMapping
    RewardModelRole --> RoleWorkerMapping
    
    RoleWorkerMapping --> WorkerType
    
    ResourcePoolSpec --> ResourcePoolDict
    Mapping --> ResourcePoolDict
    
    ResourcePoolDict --> RayResourcePool
    RayResourcePool --> RayWorkerGroup
    WorkerType --> RayClassWithInitArgs
```

Sources: [verl/trainer/ppo/ray_trainer.py:41-78](), [verl/trainer/ppo/ray_trainer.py:298-304]()

## Key Components

### ResourcePoolManager

The `ResourcePoolManager` handles GPU resource allocation and worker group assignments across the Ray cluster.

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `resource_pool_spec` | Defines GPU nodes per resource pool | `dict[str, list[int]]` |
| `mapping` | Maps worker roles to resource pools | `dict[Role, str]` |
| `resource_pool_dict` | Initialized Ray resource pools | `dict[str, RayResourcePool]` |

The `create_resource_pool()` method initializes `RayResourcePool` instances with GPU allocation and colocation settings.

Sources: [verl/trainer/ppo/ray_trainer.py:54-78]()

### Training Configuration

The trainer accepts configuration through YAML files with the following key sections:

| Section | Purpose | Key Parameters |
|---------|---------|----------------|
| `data` | Dataset and tokenization settings | `train_files`, `val_files`, `train_batch_size` |
| `actor_rollout_ref` | Actor and rollout configuration | `hybrid_engine`, `model.path`, `rollout.name` |
| `critic` | Critic model configuration | `strategy`, `optim.lr`, `ppo_mini_batch_size` |
| `reward_model` | Reward model settings | `enable`, `model.path`, `micro_batch_size` |
| `algorithm` | PPO algorithm parameters | `gamma`, `lam`, `adv_estimator`, `kl_ctrl` |
| `trainer` | Training loop settings | `total_epochs`, `save_freq`, `test_freq` |

Sources: [verl/trainer/config/ppo_trainer.yaml:1-160]()

### KL Control

The trainer implements adaptive KL divergence control through `AdaptiveKLController` or `FixedKLController` classes:

```python
# Fixed KL coefficient
kl_ctrl = FixedKLController(kl_coef=0.001)

# Adaptive KL coefficient  
kl_ctrl = AdaptiveKLController(
    init_kl_coef=0.001,
    target_kl=0.1, 
    horizon=10000
)
```

Sources: [verl/trainer/ppo/ray_trainer.py:326-339]()

## Training Workflow

The main training loop in the `fit()` method orchestrates the following sequence:

### Training Step Flow

```mermaid
graph TD
    subgraph "Data Preparation"
        LoadBatch["DataLoader batch"]
        CreateDataProto["DataProto.from_single_dict()"]
        PopGenBatch["batch.pop() for generation"]
    end
    
    subgraph "Generation Phase"
        GenerateSeq["actor_rollout_wg.generate_sequences()"]
        RepeatBatch["batch.repeat() for n responses"]
        UnionOutput["batch.union() with generation"]
    end
    
    subgraph "Balancing & Scoring"
        BalanceBatch["_balance_batch()"]
        ComputeRef["ref_policy_wg.compute_ref_log_prob()"]
        ComputeValues["critic_wg.compute_values()"]
        ComputeRM["rm_wg.compute_rm_score()"]
        ApplyReward["reward_fn()"]
    end
    
    subgraph "Advantage Computation"
        ApplyKLPenalty["apply_kl_penalty()"]
        ComputeAdv["compute_advantage()"]
    end
    
    subgraph "Model Updates"
        UpdateCritic["critic_wg.update_critic()"]
        UpdateActor["actor_rollout_wg.update_actor()"]
    end
    
    subgraph "Logging & Checkpointing"
        ComputeMetrics["compute_data_metrics()"]
        LogMetrics["logger.log()"]
        SaveCheckpoint["_save_checkpoint()"]
    end
    
    LoadBatch --> CreateDataProto
    CreateDataProto --> PopGenBatch
    PopGenBatch --> GenerateSeq
    GenerateSeq --> RepeatBatch
    RepeatBatch --> UnionOutput
    UnionOutput --> BalanceBatch
    BalanceBatch --> ComputeRef
    ComputeRef --> ComputeValues
    ComputeValues --> ComputeRM
    ComputeRM --> ApplyReward
    ApplyReward --> ApplyKLPenalty
    ApplyKLPenalty --> ComputeAdv
    ComputeAdv --> UpdateCritic
    UpdateCritic --> UpdateActor
    UpdateActor --> ComputeMetrics
    ComputeMetrics --> LogMetrics
    LogMetrics --> SaveCheckpoint
```

Sources: [verl/trainer/ppo/ray_trainer.py:547-690]()

### Sequence Generation and Processing

The generation phase includes several key steps:

1. **Sequence Generation**: `actor_rollout_wg.generate_sequences()` produces responses using vLLM or HuggingFace backends
2. **Batch Repetition**: `batch.repeat()` expands data to align with multiple response sampling
3. **Sequence Balancing**: `_balance_batch()` redistributes data for load balancing across workers

Sources: [verl/trainer/ppo/ray_trainer.py:588-600]()

### Advantage Computation

The trainer supports two advantage estimation methods:

| Method | Implementation | Use Case |
|--------|---------------|----------|
| GAE | `compute_gae_advantage_return()` | Standard PPO with value function |
| GRPO | `compute_grpo_outcome_advantage()` | Group-based advantage estimation |

The `apply_kl_penalty()` function computes KL divergence between current and reference policies:

```python
kld = core_algos.kl_penalty(old_log_probs, ref_log_prob, kl_penalty='kl')
token_level_rewards = token_level_scores - beta * kld
```

Sources: [verl/trainer/ppo/ray_trainer.py:84-147]()

## Worker Initialization and Management

The `init_workers()` method sets up distributed worker groups based on configuration:

### Worker Group Creation Flow

```mermaid
graph TB
    subgraph "Worker Initialization"
        CreateResourcePool["resource_pool_manager.create_resource_pool()"]
        CreateWorkerMapping["role_worker_mapping setup"]
        CreateClassDict["RayClassWithInitArgs creation"]
        CreateWorkerGroup["RayWorkerGroup creation"]
        SpawnWorkers["spawn workers"]
    end
    
    subgraph "Worker Types"
        ActorRolloutCls["actor_rollout_cls"]
        CriticCls["critic_cls"] 
        RefPolicyCls["ref_policy_cls"]
        RMCls["rm_cls"]
    end
    
    subgraph "Worker Groups"
        ActorRolloutWG["actor_rollout_wg"]
        CriticWG["critic_wg"]
        RefPolicyWG["ref_policy_wg"]
        RMWG["rm_wg"]
    end
    
    CreateResourcePool --> CreateWorkerMapping
    CreateWorkerMapping --> CreateClassDict
    CreateClassDict --> ActorRolloutCls
    CreateClassDict --> CriticCls
    CreateClassDict --> RefPolicyCls
    CreateClassDict --> RMCls
    CreateClassDict --> CreateWorkerGroup
    CreateWorkerGroup --> SpawnWorkers
    SpawnWorkers --> ActorRolloutWG
    SpawnWorkers --> CriticWG
    SpawnWorkers --> RefPolicyWG
    SpawnWorkers --> RMWG
```

Sources: [verl/trainer/ppo/ray_trainer.py:444-515]()

### Resource Pool Configuration

Worker groups are assigned to resource pools based on the `mapping` configuration:

```python
# Example resource pool specification
resource_pool_spec = {
    "actor_critic_pool": [0, 1, 2, 3],  # GPU nodes 0-3
    "rollout_pool": [4, 5, 6, 7]        # GPU nodes 4-7  
}

mapping = {
    Role.ActorRollout: "actor_critic_pool",
    Role.Critic: "actor_critic_pool",
    Role.RefPolicy: "rollout_pool"
}
```

Sources: [verl/trainer/ppo/ray_trainer.py:64-77]()

## Validation and Checkpointing

### Validation Process

The `_validate()` method evaluates model performance on validation data:

1. **Generation**: Generate responses using `actor_rollout_wg.generate_sequences()`
2. **Reward Computation**: Apply `val_reward_fn` to compute validation scores
3. **Metric Aggregation**: Group results by data source and compute average rewards

Sources: [verl/trainer/ppo/ray_trainer.py:392-442]()

### Checkpoint Management

The `_save_checkpoint()` method saves model states to local and remote storage:

```python
# Actor model checkpoint
actor_local_path = os.path.join(config.trainer.default_local_dir, 'actor', f'global_step_{global_steps}')
actor_remote_path = os.path.join(config.trainer.default_hdfs_dir, 'actor')
actor_rollout_wg.save_checkpoint(actor_local_path, actor_remote_path)

# Critic model checkpoint  
critic_local_path = os.path.join(config.trainer.default_local_dir, 'critic', f'global_step_{global_steps}')
critic_remote_path = os.path.join(config.trainer.default_hdfs_dir, 'critic')
critic_wg.save_checkpoint(critic_local_path, critic_remote_path)
```

Sources: [verl/trainer/ppo/ray_trainer.py:516-529]()

## Metrics and Logging

The trainer computes comprehensive metrics through several functions:

| Function | Purpose | Metrics |
|----------|---------|---------|
| `compute_data_metrics()` | Data quality metrics | Score, reward, advantage, return statistics |
| `compute_timing_metrics()` | Performance metrics | Timing per section and per token |
| `reduce_metrics()` | Metric aggregation | Mean reduction across workers |

The logging system supports multiple backends configured through `config.trainer.logger`:

```python
logger = Tracking(
    project_name=config.trainer.project_name,
    experiment_name=config.trainer.experiment_name,
    default_backend=config.trainer.logger,  # ['console', 'wandb']
    config=OmegaConf.to_container(config)
)
```

Sources: [verl/trainer/ppo/ray_trainer.py:150-282](), [verl/trainer/ppo/ray_trainer.py:556-559]()

---

# Page: Worker Architecture

# Worker Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/ray/check_worker_alive/main.py](tests/ray/check_worker_alive/main.py)
- [tests/ray/test_data_transfer.py](tests/ray/test_data_transfer.py)
- [tests/ray/test_driverfunc_to_worker.py](tests/ray/test_driverfunc_to_worker.py)
- [tests/ray/test_rvdz.py](tests/ray/test_rvdz.py)
- [verl/utils/flops_counter.py](verl/utils/flops_counter.py)
- [verl/workers/fsdp_workers.py](verl/workers/fsdp_workers.py)

</details>



This document covers the distributed worker system that forms the foundation of TinyZero's PPO training infrastructure. The worker architecture implements the core computational components that execute policy updates, sequence generation, value estimation, and reward scoring across multiple GPUs and nodes.

For information about the overall training orchestration, see [RayPPOTrainer](#3.2). For details about the actor and critic model implementations, see [Actor and Critic Components](#3.4).

## Overview

The worker architecture consists of specialized worker classes that handle different aspects of the PPO training loop in a distributed environment. Each worker type encapsulates specific computational responsibilities and communicates through the Ray distributed computing framework.

### Worker Types and Roles

```mermaid
graph TB
    subgraph "Worker Architecture"
        ARR["ActorRolloutRefWorker<br/>hybrid worker"]
        CW["CriticWorker<br/>value estimation"]
        RMW["RewardModelWorker<br/>reward scoring"]
    end
    
    subgraph "ActorRolloutRefWorker Roles"
        Actor["actor<br/>policy training"]
        Rollout["rollout<br/>sequence generation"]
        Ref["ref<br/>KL computation"]
        Hybrid1["actor_rollout<br/>combined"]
        Hybrid2["actor_rollout_ref<br/>full hybrid"]
    end
    
    subgraph "Backend Integration"
        FSDP["FSDP<br/>FullyShardedDataParallel"]
        Megatron["Megatron-LM<br/>pipeline/tensor parallel"]
        vLLM["vLLM<br/>optimized inference"]
    end
    
    subgraph "Ray Framework"
        RayWorkerGroup["RayWorkerGroup<br/>worker orchestration"]
        RayResourcePool["RayResourcePool<br/>GPU allocation"]
    end
    
    ARR --> Actor
    ARR --> Rollout
    ARR --> Ref
    ARR --> Hybrid1
    ARR --> Hybrid2
    
    ARR --> FSDP
    CW --> FSDP
    RMW --> FSDP
    ARR --> Megatron
    CW --> Megatron
    Rollout --> vLLM
    
    RayWorkerGroup --> ARR
    RayWorkerGroup --> CW
    RayWorkerGroup --> RMW
    RayResourcePool --> RayWorkerGroup
```

Sources: [verl/workers/fsdp_workers.py:47-505](), [verl/workers/fsdp_workers.py:507-746]()

## ActorRolloutRefWorker

The `ActorRolloutRefWorker` is the primary worker class that implements a hybrid design pattern, capable of functioning as an actor, rollout engine, reference policy, or any combination thereof based on the `role` parameter.

### Role Configuration

```mermaid
graph LR
    subgraph "Role Types"
        SingleActor["actor<br/>policy training only"]
        SingleRollout["rollout<br/>generation only"]
        SingleRef["ref<br/>KL computation only"]
        HybridAR["actor_rollout<br/>training + generation"]
        HybridARR["actor_rollout_ref<br/>full hybrid"]
    end
    
    subgraph "Worker Capabilities"
        PolicyUpdate["update_actor()<br/>DataParallelPPOActor"]
        SeqGeneration["generate_sequences()<br/>HFRollout/vLLMRollout"]
        RefLogProb["compute_ref_log_prob()<br/>reference policy"]
        ModelSaving["save_checkpoint()<br/>model persistence"]
    end
    
    SingleActor --> PolicyUpdate
    SingleRollout --> SeqGeneration
    SingleRef --> RefLogProb
    HybridAR --> PolicyUpdate
    HybridAR --> SeqGeneration
    HybridARR --> PolicyUpdate
    HybridARR --> SeqGeneration
    HybridARR --> RefLogProb
    
    PolicyUpdate --> ModelSaving
```

Sources: [verl/workers/fsdp_workers.py:77-83](), [verl/workers/fsdp_workers.py:284-354]()

### Model and Optimizer Construction

The worker builds models and optimizers using FSDP (Fully Sharded Data Parallel) for efficient distributed training:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `actor_module_fsdp` | FSDP-wrapped model | Policy model with gradient sharding |
| `actor_optimizer` | AdamW optimizer | Policy parameter updates |
| `actor_lr_scheduler` | Warmup + constant LR | Learning rate scheduling |
| `rollout` | HFRollout or vLLMRollout | Sequence generation engine |
| `ref_module_fsdp` | FSDP-wrapped reference | KL divergence computation |

The model construction process includes:
- Model loading from HuggingFace with configurable precision
- FSDP wrapping with mixed precision support
- Optimizer creation with configurable hyperparameters
- Device mesh setup for distributed training

Sources: [verl/workers/fsdp_workers.py:111-248](), [verl/workers/fsdp_workers.py:250-282]()

### Key Methods

#### `update_actor(data: DataProto)`
Performs policy gradient updates using the PPO algorithm:

```mermaid
flowchart TD
    Input["DataProto input<br/>batch data on CPU"]
    GPU["data.to('cuda')<br/>move to GPU"]
    LoadParams["load_fsdp_param_and_grad()<br/>if offloaded"]
    Ulysses["ulysses_sharding_manager<br/>sequence parallel preprocessing"]
    Update["actor.update_policy(data)<br/>PPO gradient update"]
    LRStep["actor_lr_scheduler.step()<br/>learning rate update"]
    Metrics["collect metrics<br/>MFU computation"]
    OffloadParams["offload_fsdp_param_and_grad()<br/>if configured"]
    Output["DataProto output<br/>metrics to CPU"]
    
    Input --> GPU
    GPU --> LoadParams
    LoadParams --> Ulysses
    Ulysses --> Update
    Update --> LRStep
    LRStep --> Metrics
    Metrics --> OffloadParams
    OffloadParams --> Output
```

Sources: [verl/workers/fsdp_workers.py:355-398]()

#### `generate_sequences(prompts: DataProto)`
Generates sequences using the rollout engine and optionally recomputes log probabilities:

```mermaid
flowchart TD
    Prompts["DataProto prompts<br/>input sequences"]
    RolloutSharding["rollout_sharding_manager<br/>tensor parallel preprocessing"]
    Generation["rollout.generate_sequences()<br/>sequence generation"]
    RecomputeCheck{"recompute_log_prob<br/>flag check"}
    LogProbCompute["actor.compute_log_prob()<br/>old log probabilities"]
    Output["DataProto output<br/>sequences + log probs"]
    
    Prompts --> RolloutSharding
    RolloutSharding --> Generation
    Generation --> RecomputeCheck
    RecomputeCheck -->|true| LogProbCompute
    RecomputeCheck -->|false| Output
    LogProbCompute --> Output
```

Sources: [verl/workers/fsdp_workers.py:400-446]()

## CriticWorker

The `CriticWorker` handles value function estimation for the PPO algorithm, implementing a separate model for critic training to enable independent learning rates and model architectures.

### Critic Model Architecture

```mermaid
graph TB
    subgraph "Critic Model Construction"
        TokenClassification["AutoModelForTokenClassification<br/>HuggingFace base"]
        FSDPWrap["FSDP wrapper<br/>distributed training"]
        AdamWOpt["AdamW optimizer<br/>independent learning rate"]
        LRScheduler["constant_schedule_with_warmup<br/>learning rate scheduling"]
    end
    
    subgraph "Configuration"
        ModelPath["config.model.path<br/>model checkpoint"]
        TokenizerPath["config.model.tokenizer_path<br/>tokenizer config"]
        FSDPConfig["config.model.fsdp_config<br/>sharding strategy"]
        OptimConfig["config.optim<br/>optimizer settings"]
    end
    
    ModelPath --> TokenClassification
    TokenizerPath --> TokenClassification
    FSDPConfig --> FSDPWrap
    OptimConfig --> AdamWOpt
    OptimConfig --> LRScheduler
    
    TokenClassification --> FSDPWrap
    FSDPWrap --> AdamWOpt
    AdamWOpt --> LRScheduler
```

Sources: [verl/workers/fsdp_workers.py:540-649]()

### Key Methods

#### `compute_values(data: DataProto)`
Computes value estimates for sequences without gradient computation:

| Parameter | Purpose |
|-----------|---------|
| `forward_micro_batch_size` | Batch size for value computation |
| `forward_max_token_len_per_gpu` | Memory management for long sequences |
| `use_dynamic_bsz` | Dynamic batching for efficiency |

#### `update_critic(data: DataProto)`
Performs critic model updates with gradient computation and MFU tracking:

```mermaid
flowchart TD
    Input["DataProto input<br/>value targets"]
    LoadModel["load_fsdp_param_and_grad()<br/>restore from offload"]
    UlyssesPreprocess["ulysses_sharding_manager<br/>sequence parallel"]
    CriticUpdate["critic.update_critic(data)<br/>value function loss"]
    FLOPSCounter["flops_counter.estimate_flops()<br/>MFU computation"]
    LRStep["critic_lr_scheduler.step()<br/>learning rate update"]
    OffloadModel["offload_fsdp_param_and_grad()<br/>memory management"]
    Output["DataProto output<br/>training metrics"]
    
    Input --> LoadModel
    LoadModel --> UlyssesPreprocess
    UlyssesPreprocess --> CriticUpdate
    CriticUpdate --> FLOPSCounter
    FLOPSCounter --> LRStep
    LRStep --> OffloadModel
    OffloadModel --> Output
```

Sources: [verl/workers/fsdp_workers.py:698-733]()

## Worker Lifecycle and Coordination

### Initialization Process

```mermaid
sequenceDiagram
    participant Ray as "Ray Framework"
    participant WG as "RayWorkerGroup"
    participant Worker as "ActorRolloutRefWorker"
    participant FSDP as "FSDP Module"
    
    Ray->>WG: Create worker group
    WG->>Worker: Instantiate with config
    Worker->>Worker: init_process_group()
    Worker->>Worker: build device mesh
    Worker->>FSDP: Initialize models
    FSDP->>Worker: Return wrapped modules
    Worker->>Worker: Create optimizers
    Worker->>Worker: Setup sharding managers
    Worker->>WG: Ready for training
```

Sources: [verl/workers/fsdp_workers.py:53-75](), [verl/workers/fsdp_workers.py:284-354]()

### Memory Management

The worker architecture implements sophisticated memory management through parameter offloading:

| Offload Type | Configuration | Purpose |
|--------------|---------------|---------|
| `param_offload` | `fsdp_config.param_offload` | Move parameters to CPU when idle |
| `grad_offload` | `fsdp_config.grad_offload` | Move gradients to CPU during computation |
| `optimizer_offload` | `fsdp_config.optimizer_offload` | Move optimizer states to CPU |

Sources: [verl/workers/fsdp_workers.py:84-94](), [verl/workers/fsdp_workers.py:315-321]()

### Data Transfer Protocol

Workers communicate using the `DataProto` class with automatic CPU/GPU transfers:

```mermaid
flowchart LR
    subgraph "Input Processing"
        CPUInput["DataProto on CPU<br/>from Ray"]
        GPUTransfer["data.to('cuda')<br/>GPU transfer"]
        Processing["Worker computation<br/>FSDP operations"]
    end
    
    subgraph "Output Processing"
        CPUOutput["data.to('cpu')<br/>CPU transfer"]
        RayReturn["Return to Ray<br/>distributed collection"]
    end
    
    CPUInput --> GPUTransfer
    GPUTransfer --> Processing
    Processing --> CPUOutput
    CPUOutput --> RayReturn
```

Sources: [verl/workers/fsdp_workers.py:357-391](), [verl/workers/fsdp_workers.py:675-696]()

## Integration with Ray Framework

The worker architecture integrates seamlessly with Ray's distributed computing capabilities through the `RayWorkerGroup` coordination layer:

### Resource Management

```mermaid
graph TB
    subgraph "Ray Integration"
        RayResourcePool["RayResourcePool<br/>GPU allocation"]
        RayClassWithInitArgs["RayClassWithInitArgs<br/>worker factory"]
        RayWorkerGroup["RayWorkerGroup<br/>distributed coordination"]
    end
    
    subgraph "Worker Distribution"
        Node1["Node 1<br/>ActorRolloutRefWorker"]
        Node2["Node 2<br/>CriticWorker"]
        Node3["Node 3<br/>RewardModelWorker"]
    end
    
    RayResourcePool --> RayWorkerGroup
    RayClassWithInitArgs --> RayWorkerGroup
    RayWorkerGroup --> Node1
    RayWorkerGroup --> Node2
    RayWorkerGroup --> Node3
```

Sources: [tests/ray/test_data_transfer.py:54-58](), [tests/ray/test_driverfunc_to_worker.py:60-63]()

The worker architecture provides the computational foundation for TinyZero's distributed PPO training, enabling efficient utilization of multi-GPU clusters while maintaining clean separation of concerns between different training components.

---

# Page: Actor and Critic Components

# Actor and Critic Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/models/registry.py](verl/models/registry.py)
- [verl/workers/actor/dp_actor.py](verl/workers/actor/dp_actor.py)
- [verl/workers/critic/dp_critic.py](verl/workers/critic/dp_critic.py)

</details>



This page documents the implementation of PPO actor and critic components for data-parallel training in the TinyZero framework. These components handle policy generation, value estimation, and parameter updates within the distributed PPO training system.

For information about the distributed worker architecture that contains these components, see [Worker Architecture](#3.3). For details on the overall PPO training orchestration, see [Main PPO Entry Point](#3.1).

## PPO Actor and Critic Architecture

The actor and critic components implement the core PPO algorithm components using data-parallel strategies. The actor generates policy probabilities and updates the policy network, while the critic estimates state values and updates the value network.

**PPO Components Data Flow**
```mermaid
graph TB
    subgraph "DataParallelPPOActor"
        ActorModule["actor_module<br/>(nn.Module)"]
        ActorOptim["actor_optimizer<br/>(torch.optim.Optimizer)"]
        ComputeLogProb["compute_log_prob()<br/>Policy Inference"]
        UpdatePolicy["update_policy()<br/>Policy Training"]
    end
    
    subgraph "DataParallelPPOCritic"
        CriticModule["critic_module<br/>(nn.Module)"]
        CriticOptim["critic_optimizer<br/>(torch.optim.Optimizer)"]
        ComputeValues["compute_values()<br/>Value Inference"]
        UpdateCritic["update_critic()<br/>Value Training"]
    end
    
    subgraph "Data Processing"
        DataProto["DataProto<br/>input_ids, attention_mask, position_ids"]
        MicroBatch["_forward_micro_batch()<br/>Batched Processing"]
        RemovePadding["use_remove_padding<br/>Flash Attention Optimization"]
    end
    
    subgraph "Training Optimizations"
        FSDP["FSDP Support<br/>Gradient Clipping"]
        UlyssesSP["Ulysses Sequence Parallel<br/>ulysses_sequence_parallel_size"]
        DynamicBsz["Dynamic Batch Size<br/>Token-based Batching"]
    end
    
    DataProto --> ComputeLogProb
    DataProto --> ComputeValues
    DataProto --> UpdatePolicy
    DataProto --> UpdateCritic
    
    ComputeLogProb --> MicroBatch
    ComputeValues --> MicroBatch
    UpdatePolicy --> MicroBatch
    UpdateCritic --> MicroBatch
    
    MicroBatch --> RemovePadding
    MicroBatch --> FSDP
    MicroBatch --> UlyssesSP
    MicroBatch --> DynamicBsz
    
    ActorModule --> ComputeLogProb
    ActorModule --> UpdatePolicy
    ActorOptim --> UpdatePolicy
    
    CriticModule --> ComputeValues
    CriticModule --> UpdateCritic
    CriticOptim --> UpdateCritic
```

Sources: [verl/workers/actor/dp_actor.py:39-287](), [verl/workers/critic/dp_critic.py:39-205]()

## DataParallelPPOActor

The `DataParallelPPOActor` class implements the policy component of PPO training with data-parallel distribution strategies.

### Core Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `compute_log_prob()` | Compute log probabilities during rollout | `torch.Tensor` |
| `update_policy()` | Update policy parameters using PPO loss | `dict` (metrics) |
| `_forward_micro_batch()` | Process micro-batches for forward pass | `Tuple[torch.Tensor, torch.Tensor]` |

### Key Features

**Policy Loss Computation**
```mermaid
graph LR
    subgraph "PPO Policy Update"
        OldLogProb["old_log_probs<br/>Previous Policy"]
        NewLogProb["log_prob<br/>Current Policy"]
        Advantages["advantages<br/>Advantage Estimates"]
        
        PolicyLoss["core_algos.compute_policy_loss()<br/>PPO Clipped Loss"]
        EntropyLoss["entropy_loss<br/>Exploration Bonus"]
        KLLoss["kl_loss<br/>KL Penalty (optional)"]
        
        FinalLoss["policy_loss<br/>Combined Loss"]
    end
    
    OldLogProb --> PolicyLoss
    NewLogProb --> PolicyLoss
    Advantages --> PolicyLoss
    
    NewLogProb --> EntropyLoss
    NewLogProb --> KLLoss
    
    PolicyLoss --> FinalLoss
    EntropyLoss --> FinalLoss
    KLLoss --> FinalLoss
```

Sources: [verl/workers/actor/dp_actor.py:248-268]()

The actor supports several optimization techniques:

- **Remove Padding**: Uses `unpad_input` and `pad_input` for efficient attention computation [verl/workers/actor/dp_actor.py:71-128]()
- **Ulysses Sequence Parallel**: Distributes sequence processing across multiple GPUs [verl/workers/actor/dp_actor.py:84-115]()
- **Dynamic Batching**: Adjusts batch sizes based on token count limits [verl/workers/actor/dp_actor.py:224-229]()

### Configuration Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `use_remove_padding` | `bool` | Enable flash attention optimization |
| `ulysses_sequence_parallel_size` | `int` | Sequence parallelism degree |
| `clip_ratio` | `float` | PPO clipping ratio |
| `entropy_coeff` | `float` | Entropy regularization coefficient |
| `use_kl_loss` | `bool` | Enable KL penalty loss |

Sources: [verl/workers/actor/dp_actor.py:51-54](), [verl/workers/actor/dp_actor.py:242-268]()

## DataParallelPPOCritic

The `DataParallelPPOCritic` class implements the value function component of PPO training with matching data-parallel strategies.

### Core Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `compute_values()` | Compute value estimates during rollout | `torch.Tensor` |
| `update_critic()` | Update value function parameters | `dict` (metrics) |
| `_forward_micro_batch()` | Process micro-batches for value computation | `torch.Tensor` |

### Value Function Training

**Critic Loss Computation**
```mermaid
graph LR
    subgraph "Value Function Update"
        Vpreds["vpreds<br/>Predicted Values"]
        Values["values<br/>Baseline Values"]
        Returns["returns<br/>Target Returns"]
        
        ValueLoss["core_algos.compute_value_loss()<br/>Clipped Value Loss"]
        ClipFrac["vf_clipfrac<br/>Clipping Fraction"]
        
        GradNorm["grad_norm<br/>Gradient Clipping"]
    end
    
    Vpreds --> ValueLoss
    Values --> ValueLoss
    Returns --> ValueLoss
    
    ValueLoss --> ClipFrac
    ValueLoss --> GradNorm
```

Sources: [verl/workers/critic/dp_critic.py:184-202]()

The critic shares the same optimization techniques as the actor:

- **Remove Padding**: Identical flash attention optimization [verl/workers/critic/dp_critic.py:61-93]()
- **Ulysses Sequence Parallel**: Same sequence distribution strategy [verl/workers/critic/dp_critic.py:71-89]()
- **Dynamic Batching**: Token-based batch size adjustment [verl/workers/critic/dp_critic.py:160-164]()

### Configuration Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `use_remove_padding` | `bool` | Enable flash attention optimization |
| `ulysses_sequence_parallel_size` | `int` | Sequence parallelism degree |
| `cliprange_value` | `float` | Value function clipping range |
| `ppo_mini_batch_size` | `int` | Mini-batch size for updates |
| `ppo_micro_batch_size` | `int` | Micro-batch size for processing |

Sources: [verl/workers/critic/dp_critic.py:45-51](), [verl/workers/critic/dp_critic.py:188]()

## Model Architecture Support

The actor and critic components support multiple model architectures through the model registry system.

**Supported Model Architectures**
```mermaid
graph TB
    subgraph "Model Registry"
        Registry["ModelRegistry<br/>verl.models.registry"]
        SupportedArchs["get_supported_archs()<br/>LlamaForCausalLM, MistralForCausalLM"]
        LoadModelCls["load_model_cls()<br/>Actor/Critic Model Loading"]
    end
    
    subgraph "Remove Padding Support"
        RmpadModels["_REOVEPAD_MODELS<br/>llama, mistral, gemma, qwen2"]
        CheckSupport["check_model_support_rmpad()<br/>Validation"]
    end
    
    subgraph "Megatron Integration"
        MegatronModels["_MODELS<br/>Megatron-LM Classes"]
        ParallelClasses["ParallelLlamaForCausalLMRmPadPP<br/>ParallelLlamaForValueRmPadPP"]
    end
    
    Registry --> SupportedArchs
    Registry --> LoadModelCls
    RmpadModels --> CheckSupport
    MegatronModels --> ParallelClasses
    
    LoadModelCls --> ParallelClasses
    CheckSupport --> LoadModelCls
```

Sources: [verl/models/registry.py:24-66]()

### Architecture Configuration

| Architecture | Remove Padding | Megatron Support | Value Head |
|-------------|---------------|------------------|------------|
| `llama` | ✓ | ✓ | ✓ |
| `mistral` | ✓ | ✓ | ✓ |
| `gemma` | ✓ | ✗ | ✗ |
| `qwen2` | ✓ | ✗ | ✗ |

Sources: [verl/models/registry.py:24](), [verl/models/registry.py:37-42]()

## Performance Optimizations

Both actor and critic components implement several performance optimizations for efficient training:

### Flash Attention with Remove Padding

When `use_remove_padding=True`, the components use flash attention with variable-length sequences:

1. **Unpad Input**: Remove padding tokens using `unpad_input` [verl/workers/actor/dp_actor.py:72-73]()
2. **Process Sequences**: Compute attention on packed sequences [verl/workers/actor/dp_actor.py:94-98]()
3. **Pad Output**: Restore original batch structure using `pad_input` [verl/workers/actor/dp_actor.py:117-124]()

### Ulysses Sequence Parallelism

For long sequences, the components distribute computation across multiple GPUs:

1. **Pad and Slice**: Distribute sequence chunks across workers [verl/workers/actor/dp_actor.py:85-89]()
2. **Parallel Processing**: Each worker processes its sequence chunk [verl/workers/actor/dp_actor.py:94-98]()
3. **Gather and Unpad**: Collect results and restore sequence order [verl/workers/actor/dp_actor.py:111-115]()

### Dynamic Batch Sizing

The components adjust batch sizes based on token counts to maintain consistent memory usage:

- **Token-based Batching**: Use `rearrange_micro_batches` with `max_token_len` [verl/workers/actor/dp_actor.py:184]()
- **Index Tracking**: Maintain original order through batch rearrangement [verl/workers/actor/dp_actor.py:196-199]()

Sources: [verl/workers/actor/dp_actor.py:181-199](), [verl/workers/critic/dp_critic.py:120-142]()

---

# Page: Data Handling

# Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/e2e/run_qwen_gsm8k_model_rm_seq_balance.sh](tests/e2e/run_qwen_gsm8k_model_rm_seq_balance.sh)
- [tests/utility/test_tensor_dict_utilities.py](tests/utility/test_tensor_dict_utilities.py)
- [verl/protocol.py](verl/protocol.py)
- [verl/utils/seqlen_balancing.py](verl/utils/seqlen_balancing.py)

</details>



This document covers the data handling and transfer protocols used throughout the TinyZero distributed training system. The data handling system provides a unified interface for managing tensors, non-tensor data, and metadata across distributed workers through the `DataProto` class and related utilities.

For information about the specific worker implementations that use these data protocols, see [Worker Architecture](#3.3). For details on the distributed training strategies that leverage this data handling, see [Distributed Training Strategies](#4).

## Data Protocol Architecture

The core of TinyZero's data handling is built around the `DataProto` class, which provides a standardized protocol for data exchange between functions and distributed workers. This system integrates with PyTorch's `TensorDict` for efficient tensor operations and includes utilities for sequence balancing and distributed data transfer.

```mermaid
graph TD
    subgraph "DataProto Structure"
        DP[DataProto] --> TD[TensorDict batch]
        DP --> NTB[non_tensor_batch Dict]
        DP --> MI[meta_info Dict]
    end
    
    subgraph "TensorDict Operations"
        TD --> TDOps["select(), chunk(), concat()"]
        TD --> TDManip["reorder(), repeat(), union()"]
    end
    
    subgraph "Non-Tensor Data"
        NTB --> NPArr[numpy arrays with dtype=object]
        NTB --> Labels["labels, text data"]
    end
    
    subgraph "Distributed Extensions"
        DP --> DPF[DataProtoFuture]
        DPF --> RayRefs[ray.ObjectRef futures]
        DPF --> CollectFn[collect_fn]
        DPF --> DispatchFn[dispatch_fn]
    end
    
    subgraph "Data Operations"
        DP --> Iter[make_iterator]
        DP --> Chunk[chunk operations]
        DP --> Pad[pad_dataproto_to_divisor]
        DP --> SeqBal[sequence balancing]
    end
```

Sources: [verl/protocol.py:164-590](), [verl/protocol.py:595-640]()

## Core DataProto Class

The `DataProto` class serves as the fundamental data container for all data transfers in the system. It consists of three main components:

| Component | Type | Purpose |
|-----------|------|---------|
| `batch` | `TensorDict` | Stores tensors with consistent batch dimensions |
| `non_tensor_batch` | `Dict[str, np.ndarray]` | Stores non-tensor data like labels and text |
| `meta_info` | `Dict` | Stores metadata that doesn't change with batch operations |

The class provides extensive operations for data manipulation:

```mermaid
graph LR
    subgraph "DataProto Creation"
        FD[from_dict] --> DP[DataProto]
        FSD[from_single_dict] --> DP
        LoadDisk[load_from_disk] --> DP
    end
    
    subgraph "Data Operations"
        DP --> Select[select keys]
        DP --> Pop[pop keys]
        DP --> Chunk[chunk by size]
        DP --> Concat[concat multiple]
        DP --> Repeat[repeat data]
        DP --> Reorder[reorder indices]
    end
    
    subgraph "Distributed Operations"
        DP --> MakeIter[make_iterator]
        DP --> Union[union with other]
        DP --> Fold[fold_batch_dim]
        DP --> Unfold[unfold_batch_dim]
    end
    
    subgraph "Persistence"
        DP --> SaveDisk[save_to_disk]
        DP --> Serialize[__getstate__]
        DP --> Deserialize[__setstate__]
    end
```

Sources: [verl/protocol.py:164-590](), [verl/protocol.py:265-314]()

## Sequence Balancing System

The sequence balancing system addresses the challenge of distributing variable-length sequences across multiple workers and micro-batches to achieve optimal load balancing. This is critical for efficient training with sequences of different lengths.

### Balancing Algorithms

The system implements two main algorithms for sequence balancing:

1. **Karmarkar-Karp Algorithm**: Uses a differencing method to minimize the maximum difference between partition sums
2. **Greedy Partition Algorithm**: Assigns each sequence to the partition with the current smallest sum

```mermaid
graph TD
    subgraph "Sequence Balancing Workflow"
        SL[seqlen_list] --> GSB[get_seqlen_balanced_partitions]
        GSB --> KK[karmarkar_karp algorithm]
        GSB --> GP[greedy_partition algorithm]
        
        KK --> Parts[List of partitions]
        GP --> Parts
        
        Parts --> RMB[rearrange_micro_batches]
        RMB --> MB[micro_batches]
        RMB --> Indices[micro_bsz_idx_lst]
    end
    
    subgraph "Partition Parameters"
        KP[k_partitions] --> GSB
        ES[equal_size bool] --> GSB
        MTL[max_token_len] --> RMB
    end
    
    subgraph "Reverse Mapping"
        Indices --> GRI[get_reverse_idx]
        GRI --> ReverseMap[reverse_idx_map]
    end
```

Sources: [verl/utils/seqlen_balancing.py:25-131](), [verl/utils/seqlen_balancing.py:133-150](), [verl/utils/seqlen_balancing.py:152-184]()

### Micro-batch Rearrangement

The `rearrange_micro_batches` function is the key entry point for balancing sequences during training:

```mermaid
graph LR
    subgraph "Input Processing"
        Batch[TensorDict batch] --> AM[attention_mask]
        AM --> SEL[seq_len_effective]
        SEL --> TSL[total_seqlen]
    end
    
    subgraph "Micro-batch Calculation"
        TSL --> MTL[max_token_len]
        MTL --> NMB[num_micro_batches]
        NMB --> AllReduce[dist.all_reduce MAX]
    end
    
    subgraph "Partitioning"
        SEL --> GSBP[get_seqlen_balanced_partitions]
        NMB --> GSBP
        GSBP --> Partitions[micro_bsz_idx partitions]
    end
    
    subgraph "Batch Creation"
        Partitions --> MB[micro_batches]
        Partitions --> Indices[micro_bsz_idx_lst]
    end
```

Sources: [verl/utils/seqlen_balancing.py:224-256](), [verl/utils/seqlen_balancing.py:259-265]()

## Data Transfer Operations

The system provides comprehensive data manipulation operations that maintain consistency across tensor and non-tensor data:

### Basic Operations

| Operation | Description | Key Methods |
|-----------|-------------|-------------|
| Chunking | Split data into equal parts | `chunk()`, `DataProto.concat()` |
| Padding | Pad to divisible sizes | `pad_dataproto_to_divisor()`, `unpad_dataproto()` |
| Reordering | Rearrange by indices | `reorder()` |
| Repetition | Duplicate data with options | `repeat()` with interleave |
| Folding | Reshape batch dimensions | `fold_batch_dim()`, `unfold_batch_dim()` |

### Iterator Interface

The `make_iterator` method provides a PyTorch-compatible data loading interface:

```python
# Creates an iterator with mini-batches
iterator = dataset.make_iterator(
    mini_batch_size=32,
    epochs=3,
    seed=42,
    dataloader_kwargs={'shuffle': True}
)
```

Sources: [verl/protocol.py:441-480](), [verl/protocol.py:482-512]()

## Distributed Data Handling

For distributed training, the system extends `DataProto` with `DataProtoFuture` to enable asynchronous data operations across Ray workers.

### DataProtoFuture Architecture

```mermaid
graph TD
    subgraph "DataProtoFuture Components"
        DPF[DataProtoFuture] --> CF[collect_fn]
        DPF --> Futures[List of ray.ObjectRef]
        DPF --> DF[dispatch_fn optional]
    end
    
    subgraph "Operations"
        DPF --> Chunk[chunk into futures]
        DPF --> Get[get concrete data]
        DPF --> Concat[concat static method]
    end
    
    subgraph "Execution Flow"
        Futures --> RayGet[ray.get]
        RayGet --> CF
        CF --> DF
        DF --> FinalData[DataProto result]
    end
```

Sources: [verl/protocol.py:595-640]()

### Utility Functions

The system provides several utility functions for advanced data operations:

- `union_tensor_dict()`: Combines two TensorDict objects with consistency checks
- `union_numpy_dict()`: Combines numpy dictionaries with validation
- `list_of_dict_to_dict_of_list()`: Converts data structure formats
- `collate_fn()`: Custom collation function for DataLoader compatibility

Sources: [verl/protocol.py:66-89](), [verl/protocol.py:92-101](), [verl/protocol.py:143-153]()

## Integration with Training Pipeline

The data handling system integrates seamlessly with the training pipeline through consistent interfaces:

```mermaid
graph LR
    subgraph "Data Sources"
        Parquet[parquet files] --> Load[data loading]
        Load --> DP[DataProto creation]
    end
    
    subgraph "Processing Pipeline"
        DP --> Balance[sequence balancing]
        Balance --> Chunk[chunk for workers]
        Chunk --> Distribute[distribute to workers]
    end
    
    subgraph "Worker Processing"
        Distribute --> ActorWorker[ActorRolloutRefWorker]
        Distribute --> CriticWorker[CriticWorker]
        Distribute --> RMWorker[RewardModelWorker]
    end
    
    subgraph "Result Collection"
        ActorWorker --> Collect[collect results]
        CriticWorker --> Collect
        RMWorker --> Collect
        Collect --> Aggregate[aggregate via DataProto]
    end
```

Sources: [verl/protocol.py:1-32](), [verl/utils/seqlen_balancing.py:1-23]()

The data handling system ensures efficient, consistent, and fault-tolerant data operations across the entire distributed training infrastructure, providing the foundation for scalable PPO training in TinyZero.

---

# Page: Distributed Training Strategies

# Distributed Training Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advance/fsdp_extension.rst](docs/advance/fsdp_extension.rst)
- [docs/advance/megatron_extension.rst](docs/advance/megatron_extension.rst)
- [docs/experiment/ppo.rst](docs/experiment/ppo.rst)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [verl/utils/flops_counter.py](verl/utils/flops_counter.py)
- [verl/workers/critic/megatron_critic.py](verl/workers/critic/megatron_critic.py)
- [verl/workers/fsdp_workers.py](verl/workers/fsdp_workers.py)

</details>



TinyZero implements multiple distributed training strategies to enable efficient scaling of large language model training across multiple GPUs and nodes. The system supports two primary approaches:

1. **FSDP Strategy** - Fully Sharded Data Parallelism using PyTorch's native FSDP implementation
2. **Megatron Strategy** - Multi-dimensional parallelism including tensor, pipeline, and sequence parallelism

These strategies are implemented within the Ray-based distributed training framework and integrated with the PPO training pipeline. Each strategy provides different trade-offs between memory efficiency, computational performance, and implementation complexity.

For detailed implementation of each strategy, see [FSDP Strategy](#4.1) and [Megatron Strategy](#4.2).

## Overview of Distributed Training in TinyZero

TinyZero's distributed training infrastructure is built on top of PyTorch's distributed libraries and is designed to efficiently train large language models using reinforcement learning with PPO. The system uses Ray for coordinating workers and manages different parallelism strategies for actors, critics, and reward models.

```mermaid
flowchart TD
    subgraph "TinyZero Distributed Architecture"
        Driver["Driver Process"] --> ResourcePool["Resource Pool Manager"]
        ResourcePool --> RayPool["Ray Resource Pool"]
        
        Driver --> WorkerGroups["Ray Worker Groups"]
        
        WorkerGroups --> ActorWorkers["Actor/Rollout Workers"]
        WorkerGroups --> CriticWorkers["Critic Workers"]
        WorkerGroups --> RewardWorkers["Reward Model Workers"]
        
        ActorWorkers --> ParallelismStrategy["Parallelism Strategy"]
        CriticWorkers --> ParallelismStrategy
        RewardWorkers --> ParallelismStrategy
        
        ParallelismStrategy --> FSDP["FSDP Strategy"]
        ParallelismStrategy --> Megatron["Megatron Strategy"]
        
        FSDP --> FS["Full Model Sharding"]
        FSDP --> PS["Parameter Offloading"]
        FSDP --> GS["Gradient Offloading"]
        FSDP --> OS["Optimizer Offloading"]
        
        Megatron --> TP["Tensor Parallelism"]
        Megatron --> PP["Pipeline Parallelism"]
        Megatron --> SP["Sequence Parallelism"]
    end
```

Sources:
- [verl/workers/fsdp_workers.py:41-46]()
- [verl/workers/fsdp_workers.py:60-76]()
- [verl/workers/fsdp_workers.py:250-282]()

## FSDP Strategy Overview

The FSDP (Fully Sharded Data Parallelism) strategy uses PyTorch's native FSDP implementation to shard model parameters, gradients, and optimizer states across multiple GPUs. This approach provides memory efficiency by distributing the model state while maintaining simplicity in deployment.

### Key Implementation Classes

TinyZero implements FSDP through two main worker classes:

| Worker Class | Purpose | Key Methods |
|--------------|---------|-------------|
| `ActorRolloutRefWorker` | Handles actor policy, rollout generation, and reference policy | `init_model()`, `update_actor()`, `generate_sequences()` |
| `CriticWorker` | Manages critic model training and value computation | `init_model()`, `compute_values()`, `update_critic()` |

### FSDP Worker Architecture

```mermaid
graph TB
    subgraph "FSDP Implementation"
        ARRF["ActorRolloutRefWorker"] --> DevMesh["device_mesh"]
        ARRF --> USM["ulysses_sharding_manager"]
        ARRF --> ActorFSDP["actor_module_fsdp"]
        
        CW["CriticWorker"] --> DevMesh2["device_mesh"]
        CW --> USM2["ulysses_sharding_manager"]
        CW --> CriticFSDP["critic_module_fsdp"]
        
        ActorFSDP --> FSDPWrap["FSDP Wrapper"]
        CriticFSDP --> FSDPWrap
        
        FSDPWrap --> ShardStrat["ShardingStrategy.FULL_SHARD"]
        FSDPWrap --> MixedPrec["MixedPrecision"]
        FSDPWrap --> AutoWrap["auto_wrap_policy"]
        
        USM --> FSDPUlysses["FSDPUlyssesShardingManager"]
        USM2 --> FSDPUlysses
    end
```

### Memory Optimization Features

FSDP supports several memory optimization techniques:

- **Parameter Offloading**: CPU offloading for parameters when not in use
- **Gradient Offloading**: CPU offloading for gradients between backward passes  
- **Optimizer Offloading**: CPU offloading for optimizer states
- **Mixed Precision**: Different precision types for parameters, gradients, and buffers

For detailed FSDP configuration and implementation, see [FSDP Strategy](#4.1).

Sources:
- [verl/workers/fsdp_workers.py:47-110]()
- [verl/workers/fsdp_workers.py:507-540]()
- [verl/workers/fsdp_workers.py:84-94]()

## Megatron Strategy Overview

The Megatron strategy provides multi-dimensional parallelism for training very large language models that exceed single-GPU memory limits. This approach supports tensor parallelism, pipeline parallelism, and sequence parallelism in combination with data parallelism.

### Key Implementation Classes

TinyZero implements Megatron-based distributed training through specialized worker classes:

| Component | Purpose | Key Features |
|-----------|---------|-------------|
| `MegatronPPOCritic` | Critic model with Megatron parallelism | Pipeline parallel forward/backward, distributed optimizer |
| `DistributedOptimizer` | Megatron optimizer | Gradient synchronization across parallel ranks |
| `get_forward_backward_func` | Pipeline execution | Handles micro-batch scheduling and gradient accumulation |

### Megatron Parallelism Dimensions

```mermaid
graph TB
    subgraph "Megatron Parallelism Strategy"
        MegatronModel["Megatron Model"] --> ParallelDims["Parallelism Dimensions"]
        
        ParallelDims --> TP["Tensor Parallelism<br/>split attention & MLP"]
        ParallelDims --> PP["Pipeline Parallelism<br/>split across layers"]
        ParallelDims --> SP["Sequence Parallelism<br/>split sequence dimension"]
        ParallelDims --> DP["Data Parallelism<br/>replicate model"]
        
        TP --> TPConfig["tensor_model_parallel_size"]
        PP --> PPConfig["pipeline_parallel_size"]
        SP --> SPConfig["sequence_parallel"]
        DP --> DPConfig["data_parallel_size"]
        
        MegatronCritic["MegatronPPOCritic"] --> ForwardBackward["forward_backward_func"]
        MegatronCritic --> DistOpt["DistributedOptimizer"]
        MegatronCritic --> MicroBatch["Micro-batch Processing"]
        
        ForwardBackward --> PPStages["Pipeline Stages"]
        PPStages --> FirstStage["First Stage"]
        PPStages --> MiddleStage["Middle Stages"]
        PPStages --> LastStage["Last Stage"]
    end
```

### Model Requirements

To use Megatron strategy, models must implement:

1. **Megatron-compatible architecture** with proper parallelism support
2. **Checkpoint utilities** for loading full checkpoints into partitioned models
3. **Weight loaders** for synchronizing between Megatron and rollout models

Currently supported: Llama model with all parallelism dimensions and sequence packing optimization.

For detailed Megatron configuration and implementation, see [Megatron Strategy](#4.2).

Sources:
- [verl/workers/critic/megatron_critic.py:41-76]()
- [verl/workers/critic/megatron_critic.py:113-202]()
- [docs/advance/megatron_extension.rst:7-25]()

## Distributed Worker Architecture

TinyZero distributes training across multiple worker types, each responsible for specific aspects of the PPO training process. Workers can be deployed across multiple GPUs and nodes using Ray's distributed computing framework.

### Worker Role Distribution

```mermaid
graph TB
    subgraph "Ray Distributed Training"
        RayTrainer["RayPPOTrainer<br/>(Driver Process)"] --> ResourcePool["Ray Resource Pool"]
        RayTrainer --> WorkerGroups["Ray Worker Groups"]
        
        WorkerGroups --> ActorWorkers["Actor Workers"]
        WorkerGroups --> CriticWorkers["Critic Workers"] 
        WorkerGroups --> RewardWorkers["Reward Model Workers"]
        
        ActorWorkers --> ActorRole["Actor Role<br/>Policy Updates"]
        ActorWorkers --> RolloutRole["Rollout Role<br/>Sequence Generation"]
        ActorWorkers --> RefRole["Reference Role<br/>KL Computation"]
        
        CriticWorkers --> CriticRole["Critic Role<br/>Value Estimation"]
        RewardWorkers --> RewardRole["Reward Role<br/>Score Computation"]
    end
```

### Worker Communication Protocol

```mermaid
sequenceDiagram
    participant Driver as "RayPPOTrainer"
    participant ActorWorker as "ActorRolloutRefWorker"
    participant CriticWorker as "CriticWorker"
    participant RewardWorker as "RewardModelWorker"
    
    Driver->>ActorWorker: init_model()
    Driver->>CriticWorker: init_model()
    Driver->>RewardWorker: init_model()
    
    loop "Training Iteration"
        Driver->>ActorWorker: generate_sequences(prompts)
        ActorWorker-->>Driver: "DataProto with sequences"
        
        Driver->>RewardWorker: compute_rewards(sequences)
        RewardWorker-->>Driver: "DataProto with rewards"
        
        Driver->>CriticWorker: compute_values(sequences)
        CriticWorker-->>Driver: "DataProto with values"
        
        Driver->>CriticWorker: update_critic(data)
        CriticWorker-->>Driver: "DataProto with metrics"
        
        Driver->>ActorWorker: update_actor(data)
        ActorWorker-->>Driver: "DataProto with metrics"
    end
```

### Worker Method Mapping

| Worker Class | Role | Key Methods | Data Protocol |
|-------------|------|-------------|---------------|
| `ActorRolloutRefWorker` | Actor/Rollout/Ref | `generate_sequences()`, `update_actor()`, `compute_ref_log_prob()` | `DataProto` with sequences, log probs |
| `CriticWorker` | Critic | `compute_values()`, `update_critic()` | `DataProto` with values, advantages |
| `RewardModelWorker` | Reward Model | `compute_rewards()` | `DataProto` with reward scores |

Sources:
- [verl/workers/fsdp_workers.py:47-83]()
- [verl/workers/fsdp_workers.py:355-398]()
- [verl/workers/fsdp_workers.py:400-446]()
- [verl/workers/fsdp_workers.py:507-540]()

## Performance Monitoring and Optimization

TinyZero provides built-in performance monitoring tools to help optimize distributed training configurations and track training efficiency.

### FlopsCounter Integration

The `FlopsCounter` class measures model efficiency by estimating FLOPs and calculating MFU (Model FLOPs Utilization):

```mermaid
graph LR
    subgraph "Performance Monitoring"
        FlopsCounter["FlopsCounter"] --> EstimateFlops["estimate_flops()"]
        EstimateFlops --> EstimatedFlops["estimated_flops"]
        EstimateFlops --> PromisedFlops["promised_flops"]
        
        BatchSeqLens["batch_seqlens"] --> EstimateFlops
        DeltaTime["delta_time"] --> EstimateFlops
        
        EstimatedFlops --> MFU["MFU Calculation"]
        PromisedFlops --> MFU
        WorldSize["world_size"] --> MFU
        Epochs["epochs"] --> MFU
    end
```

### Performance Metrics Integration

| Metric | Implementation | Location | Purpose |
|--------|---------------|----------|---------|
| MFU | `estimated_flops * epochs / promised_flops / world_size` | Actor/Critic workers | Hardware utilization efficiency |
| Throughput | `global_token_num / delta_time` | Timer-based measurement | Tokens processed per second |
| GPU Memory | `log_gpu_memory_usage()` | Memory checkpoints | Peak memory usage tracking |
| Learning Rate | `lr_scheduler.get_last_lr()` | Optimizer step | Training progress monitoring |

### Performance Optimization Features

1. **Memory Usage Tracking**: GPU memory monitoring at key training stages
2. **Throughput Measurement**: Token processing rates across distributed workers
3. **MFU Calculation**: Hardware utilization efficiency for different GPU types
4. **Timer Integration**: Precise timing measurements for training iterations

Sources:
- [verl/utils/flops_counter.py:51-123]()
- [verl/workers/fsdp_workers.py:374-383]()
- [verl/workers/fsdp_workers.py:712-724]()

## Model Support and Extensibility

TinyZero supports multiple model architectures for distributed training, with different levels of support for each parallelism strategy.

### Supported Model Architectures

#### FSDP Strategy Support
Models with dtensor weight loader support (recommended for memory efficiency):

| Model Family | Specific Models | Weight Loader Status |
|-------------|-----------------|---------------------|
| GPT | GPT2, GPTBigCode | dtensor loader available |
| LLaMA | LLaMA, LLaMAForCausalLM | dtensor loader available |
| Mistral | MistralForCausalLM | dtensor loader available |
| Qwen | Qwen2ForCausalLM | dtensor loader available |
| Gemma | GemmaForCausalLM, Gemma2ForCausalLM | dtensor loader available |
| Others | InternLM, Aquila, Phi3, Starcoder2, DeepseekV2 | dtensor loader available |

#### Megatron Strategy Support
Currently supported: Llama model with full parallelism support including:
- Tensor parallelism (attention heads and MLP blocks)
- Pipeline parallelism (layer-wise model splitting)
- Sequence parallelism (sequence dimension splitting)
- Remove padding optimization (sequence packing)

### Extension Requirements

To add new model support:

1. **FSDP Extension**: Implement dtensor weight loader in `dtensor_weight_loaders.py`
2. **Megatron Extension**: Implement model in Megatron-compatible format with checkpoint utilities

See [FSDP Strategy](#4.1) and [Megatron Strategy](#4.2) for detailed extension procedures.

Sources:
- [docs/advance/fsdp_extension.rst:14-30]()
- [docs/advance/megatron_extension.rst:7-25]()

## Best Practices and Recommendations

Based on TinyZero's implementation, here are some best practices for distributed training:

1. **Memory Optimization**: Use parameter, gradient, and optimizer offloading for very large models
2. **Mixed Precision**: Enable mixed precision training with appropriate precision types
3. **Parallelism Strategy Selection**:
   - Use FSDP for simpler deployment and memory efficiency
   - Use Megatron for very large models requiring multiple parallelism dimensions
4. **Batch Size Adaptation**: Adjust batch sizes based on the distributed strategy and number of GPUs
5. **Performance Monitoring**: Use FlopsCounter to monitor efficiency and optimize configurations

Sources:
- [verl/workers/fsdp_workers.py:85-94]()
- [verl/workers/fsdp_workers.py:182-192]()
- [docs/experiment/ppo.rst:10-32]()

---

# Page: FSDP Strategy

# FSDP Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advance/fsdp_extension.rst](docs/advance/fsdp_extension.rst)
- [docs/advance/megatron_extension.rst](docs/advance/megatron_extension.rst)
- [docs/experiment/ppo.rst](docs/experiment/ppo.rst)
- [verl/utils/flops_counter.py](verl/utils/flops_counter.py)
- [verl/workers/fsdp_workers.py](verl/workers/fsdp_workers.py)

</details>



This document covers the Fully Sharded Data Parallel (FSDP) implementation in TinyZero, which provides distributed training capabilities for both actor and critic models across multiple GPUs. The FSDP strategy enables efficient memory usage and scaling through parameter sharding and gradient synchronization.

For information about the alternative Megatron-LM distributed training approach, see [Megatron Strategy](#4.2). For details about the overall training system architecture, see [Core Training System](#3).

## Architecture Overview

The FSDP strategy is implemented through specialized worker classes that handle different aspects of the PPO training pipeline. The system supports hybrid workers that can serve multiple roles simultaneously.

```mermaid
graph TB
    subgraph "FSDP Worker Architecture"
        ARR[ActorRolloutRefWorker]
        CW[CriticWorker]
        
        subgraph "Device Mesh Setup"
            DM[device_mesh]
            UDM[ulysses_device_mesh]
            FSDP_DM["FSDP Device Mesh<br/>mesh_shape=(world_size,)"]
            UL_DM["Ulysses Device Mesh<br/>mesh_shape=(dp, sp)"]
        end
        
        subgraph "Model Components"
            AM[actor_module_fsdp]
            CM[critic_module]
            RM[ref_module_fsdp]
            
            subgraph "FSDP Wrapping"
                FSDP_WRAP[FSDP Wrapper]
                MP[MixedPrecision]
                WP[auto_wrap_policy]
                SS[ShardingStrategy]
            end
        end
        
        subgraph "Training Operations"
            UA[update_actor]
            GS[generate_sequences]
            CRL[compute_ref_log_prob]
            CV[compute_values]
            UC[update_critic]
        end
        
        subgraph "Memory Management"
            PO[param_offload]
            GO[grad_offload]
            OO[optimizer_offload]
            LOAD[load_fsdp_param_and_grad]
            OFFLOAD[offload_fsdp_param_and_grad]
        end
    end
    
    ARR --> DM
    ARR --> UDM
    CW --> DM
    
    DM --> FSDP_DM
    UDM --> UL_DM
    
    ARR --> AM
    ARR --> RM
    CW --> CM
    
    AM --> FSDP_WRAP
    CM --> FSDP_WRAP
    RM --> FSDP_WRAP
    
    FSDP_WRAP --> MP
    FSDP_WRAP --> WP
    FSDP_WRAP --> SS
    
    ARR --> UA
    ARR --> GS
    ARR --> CRL
    CW --> CV
    CW --> UC
    
    UA --> PO
    GS --> GO
    CRL --> OO
    CV --> LOAD
    UC --> OFFLOAD
```

Sources: [verl/workers/fsdp_workers.py:47-82](), [verl/workers/fsdp_workers.py:507-538]()

## Worker Implementation

### ActorRolloutRefWorker

The `ActorRolloutRefWorker` is a hybrid worker that can serve as an actor, rollout engine, or reference policy based on configuration. It supports multiple operational modes through role-based initialization.

```mermaid
graph LR
    subgraph "ActorRolloutRefWorker Roles"
        ACTOR["Actor Role<br/>_is_actor=True"]
        ROLLOUT["Rollout Role<br/>_is_rollout=True"]
        REF["Reference Role<br/>_is_ref=True"]
        
        subgraph "Hybrid Modes"
            AR["actor_rollout"]
            ARR["actor_rollout_ref"]
        end
        
        subgraph "Model Instances"
            AM[actor_module_fsdp]
            RM[ref_module_fsdp]
            RO[rollout]
        end
        
        subgraph "Operations"
            UA[update_actor]
            GS[generate_sequences]
            CRL[compute_ref_log_prob]
        end
    end
    
    ACTOR --> AM
    ROLLOUT --> RO
    REF --> RM
    
    AR --> ACTOR
    AR --> ROLLOUT
    ARR --> ACTOR
    ARR --> ROLLOUT
    ARR --> REF
    
    AM --> UA
    RO --> GS
    RM --> CRL
```

Sources: [verl/workers/fsdp_workers.py:47-82](), [verl/workers/fsdp_workers.py:355-398]()

### CriticWorker

The `CriticWorker` handles value function estimation and critic model training with dedicated FSDP configuration and memory management.

| Component | Description | Configuration |
|-----------|-------------|---------------|
| `critic_module` | FSDP-wrapped critic model | `AutoModelForTokenClassification` |
| `critic_optimizer` | AdamW optimizer | Learning rate, weight decay, betas |
| `critic_lr_scheduler` | Learning rate scheduler | Warmup steps, constant schedule |
| `ulysses_sharding_manager` | Sequence parallelism manager | Ulysses device mesh |

Sources: [verl/workers/fsdp_workers.py:507-671]()

## FSDP Configuration and Setup

### Device Mesh Initialization

The FSDP strategy initializes device meshes for both standard data parallelism and Ulysses sequence parallelism.

```mermaid
graph TB
    subgraph "Device Mesh Configuration"
        WS[world_size]
        USP[ulysses_sequence_parallel_size]
        
        subgraph "FSDP Device Mesh"
            FDM["device_mesh<br/>mesh_shape=(world_size,)<br/>mesh_dim_names=['fsdp']"]
        end
        
        subgraph "Ulysses Device Mesh"
            DP[dp = world_size // ulysses_sequence_parallel_size]
            UDM["ulysses_device_mesh<br/>mesh_shape=(dp, sp)<br/>mesh_dim_names=['dp', 'sp']"]
        end
        
        subgraph "Sharding Manager"
            USM[FSDPUlyssesShardingManager]
        end
    end
    
    WS --> FDM
    WS --> DP
    USP --> DP
    DP --> UDM
    UDM --> USM
```

Sources: [verl/workers/fsdp_workers.py:60-75](), [verl/workers/fsdp_workers.py:516-527]()

### FSDP Model Wrapping

Models are wrapped with FSDP using specific policies and mixed precision configurations.

| Configuration | Purpose | Options |
|---------------|---------|---------|
| `auto_wrap_policy` | Determines module wrapping strategy | `get_fsdp_wrap_policy()` |
| `sharding_strategy` | Parameter sharding approach | `FULL_SHARD`, `SHARD_GRAD_OP` |
| `mixed_precision` | Training precision configuration | param_dtype, reduce_dtype, buffer_dtype |
| `device_mesh` | Device placement strategy | FSDP device mesh |

Sources: [verl/workers/fsdp_workers.py:197-222](), [verl/workers/fsdp_workers.py:622-630]()

## Model Initialization and Wrapping

### Actor Model Setup

The actor model initialization process involves several stages including model loading, FSDP wrapping, and optimizer creation.

```mermaid
graph TB
    subgraph "Actor Model Initialization"
        subgraph "Model Loading"
            MP[model_path]
            LP[copy_local_path_from_hdfs]
            HF[AutoModelForCausalLM.from_pretrained]
        end
        
        subgraph "FSDP Wrapping"
            AWP[auto_wrap_policy]
            MP_CONFIG[MixedPrecision]
            SS[ShardingStrategy]
            FSDP_WRAP[FSDP Wrapper]
        end
        
        subgraph "Optimizer Setup"
            ADAMW[AdamW Optimizer]
            LR_SCHED[Learning Rate Scheduler]
            WARMUP[Warmup Steps]
        end
        
        subgraph "Memory Management"
            PARAM_OFF[param_offload]
            GRAD_OFF[grad_offload]
            OPT_OFF[optimizer_offload]
        end
    end
    
    MP --> LP
    LP --> HF
    HF --> AWP
    AWP --> MP_CONFIG
    MP_CONFIG --> SS
    SS --> FSDP_WRAP
    
    FSDP_WRAP --> ADAMW
    ADAMW --> LR_SCHED
    LR_SCHED --> WARMUP
    
    FSDP_WRAP --> PARAM_OFF
    PARAM_OFF --> GRAD_OFF
    GRAD_OFF --> OPT_OFF
```

Sources: [verl/workers/fsdp_workers.py:111-248](), [verl/workers/fsdp_workers.py:540-649]()

### Precision Configuration

Mixed precision training is configured through the `MixedPrecision` class with separate data types for different operations.

```python
# Example configuration structure
mixed_precision = MixedPrecision(
    param_dtype=torch.bfloat16,      # Parameter storage type
    reduce_dtype=torch.float32,      # Gradient reduction type  
    buffer_dtype=torch.float32       # Buffer storage type
)
```

Sources: [verl/workers/fsdp_workers.py:182-192](), [verl/workers/fsdp_workers.py:607-616]()

## Training Workflow

### Actor Training Loop

The actor training process involves parameter loading, gradient computation, and memory management across distributed workers.

```mermaid
sequenceDiagram
    participant Client
    participant Worker as ActorRolloutRefWorker
    participant FSDP as FSDP Module
    participant Optimizer
    participant Memory as Memory Manager
    
    Client->>Worker: update_actor(data)
    Worker->>Memory: load_fsdp_param_and_grad()
    Memory->>FSDP: Load parameters to GPU
    Worker->>Memory: load_fsdp_optimizer()
    Memory->>Optimizer: Load optimizer state
    
    Worker->>FSDP: actor.update_policy(data)
    FSDP->>FSDP: Forward pass
    FSDP->>FSDP: Backward pass
    FSDP->>Optimizer: Parameter update
    
    Worker->>Memory: offload_fsdp_param_and_grad()
    Memory->>FSDP: Offload parameters to CPU
    Worker->>Memory: offload_fsdp_optimizer()
    Memory->>Optimizer: Offload optimizer state
    
    Worker->>Client: Return metrics
```

Sources: [verl/workers/fsdp_workers.py:355-398](), [verl/workers/fsdp_workers.py:698-733]()

### Sequence Generation

The rollout process generates sequences using the actor model while managing memory efficiently.

| Phase | Operation | Memory Management |
|-------|-----------|-------------------|
| Pre-generation | Load parameters if offloaded | `load_fsdp_param_and_grad()` |
| Generation | Execute rollout engine | Sharding manager context |
| Log prob computation | Recompute probabilities | Ulysses sharding context |
| Post-generation | Offload parameters | `offload_fsdp_param_and_grad()` |

Sources: [verl/workers/fsdp_workers.py:400-446]()

## Memory Management and Offloading

### Offloading Strategies

The FSDP implementation supports three types of offloading to reduce GPU memory usage:

```mermaid
graph TB
    subgraph "Memory Offloading Types"
        subgraph "Parameter Offloading"
            PO[param_offload]
            PO_DESC["Offload model parameters<br/>to CPU when not in use"]
        end
        
        subgraph "Gradient Offloading"
            GO[grad_offload]
            GO_DESC["Offload gradients<br/>to CPU after computation"]
        end
        
        subgraph "Optimizer Offloading"
            OO[optimizer_offload]
            OO_DESC["Offload optimizer states<br/>to CPU between updates"]
        end
        
        subgraph "Load/Offload Operations"
            LOAD[load_fsdp_param_and_grad]
            LOAD_OPT[load_fsdp_optimizer]
            OFF[offload_fsdp_param_and_grad]
            OFF_OPT[offload_fsdp_optimizer]
        end
    end
    
    PO --> PO_DESC
    GO --> GO_DESC
    OO --> OO_DESC
    
    PO --> LOAD
    GO --> LOAD
    OO --> LOAD_OPT
    
    LOAD --> OFF
    LOAD_OPT --> OFF_OPT
```

Sources: [verl/workers/fsdp_workers.py:84-94](), [verl/workers/fsdp_workers.py:529-532]()

### Memory Usage Monitoring

The system includes GPU memory usage logging at key points during training and inference.

| Checkpoint | Purpose | Function |
|------------|---------|----------|
| Before/After HF model init | Track model loading memory | `log_gpu_memory_usage()` |
| After FSDP wrapping | Monitor FSDP overhead | `log_gpu_memory_usage()` |
| During training operations | Track memory during compute | `log_gpu_memory_usage()` |
| After offloading | Verify memory release | `log_gpu_memory_usage()` |

Sources: [verl/workers/fsdp_workers.py:125](), [verl/workers/fsdp_workers.py:224](), [verl/workers/fsdp_workers.py:369]()

## Ulysses Sequence Parallelism Integration

### Sharding Manager Integration

The FSDP strategy integrates with Ulysses sequence parallelism through the `FSDPUlyssesShardingManager` for efficient long sequence processing.

```mermaid
graph TB
    subgraph "Ulysses Integration"
        subgraph "Configuration"
            USP_SIZE[ulysses_sequence_parallel_size]
            DP_SIZE[dp = world_size // ulysses_sequence_parallel_size]
            DEVICE_MESH[ulysses_device_mesh]
        end
        
        subgraph "Sharding Manager"
            USM[FSDPUlyssesShardingManager]
            PREPROCESS[preprocess_data]
            POSTPROCESS[postprocess_data]
        end
        
        subgraph "Training Operations"
            CONTEXT[with sharding_manager]
            UPDATE[update_actor/update_critic]
            COMPUTE[compute_log_prob/compute_values]
        end
        
        subgraph "Batch Size Adjustment"
            MINI_BATCH[ppo_mini_batch_size //= dp]
            MICRO_BATCH[ppo_micro_batch_size //= dp]
            FORWARD_BATCH[forward_micro_batch_size //= dp]
        end
    end
    
    USP_SIZE --> DP_SIZE
    DP_SIZE --> DEVICE_MESH
    DEVICE_MESH --> USM
    
    USM --> PREPROCESS
    USM --> POSTPROCESS
    
    PREPROCESS --> CONTEXT
    CONTEXT --> UPDATE
    CONTEXT --> COMPUTE
    POSTPROCESS --> CONTEXT
    
    DP_SIZE --> MINI_BATCH
    DP_SIZE --> MICRO_BATCH
    DP_SIZE --> FORWARD_BATCH
```

Sources: [verl/workers/fsdp_workers.py:68-109](), [verl/workers/fsdp_workers.py:371-390]()

### Batch Size Normalization

The system automatically adjusts batch sizes to account for distributed processing across different parallelism dimensions.

| Batch Size Type | Adjustment Formula | Applied To |
|-----------------|-------------------|------------|
| `ppo_mini_batch_size` | `//= (world_size // ulysses_sp_size)` | Actor training |
| `ppo_micro_batch_size` | `//= (world_size // ulysses_sp_size)` | Actor training |
| `log_prob_micro_batch_size` | `//= (world_size // ulysses_sp_size)` | Rollout/Reference |
| `forward_micro_batch_size` | `//= (world_size // ulysses_sp_size)` | Critic forward |

Sources: [verl/workers/fsdp_workers.py:96-109](), [verl/workers/fsdp_workers.py:534-538]()

---

# Page: Megatron Strategy

# Megatron Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile.ngc.vllm](docker/Dockerfile.ngc.vllm)
- [docker/Dockerfile.vemlp.vllm.te](docker/Dockerfile.vemlp.vllm.te)
- [docs/advance/fsdp_extension.rst](docs/advance/fsdp_extension.rst)
- [docs/advance/megatron_extension.rst](docs/advance/megatron_extension.rst)
- [docs/experiment/ppo.rst](docs/experiment/ppo.rst)
- [examples/ppo_trainer/run_deepseek_megatron.sh](examples/ppo_trainer/run_deepseek_megatron.sh)
- [examples/split_placement/config/ppo_trainer_split.yaml](examples/split_placement/config/ppo_trainer_split.yaml)
- [examples/split_placement/run_deepseek7b_llm.sh](examples/split_placement/run_deepseek7b_llm.sh)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [verl/trainer/config/ppo_megatron_trainer.yaml](verl/trainer/config/ppo_megatron_trainer.yaml)
- [verl/workers/critic/megatron_critic.py](verl/workers/critic/megatron_critic.py)
- [verl/workers/rollout/vllm_rollout/vllm_rollout.py](verl/workers/rollout/vllm_rollout/vllm_rollout.py)

</details>



## Purpose and Scope

This document explains the Megatron Strategy in TinyZero, which is a distributed training approach based on the Megatron-LM framework. It enables efficient training of large language models across multiple GPUs by implementing tensor parallelism, pipeline parallelism, and sequence parallelism. For information about alternative distributed training methods, see [FSDP Strategy](#4.1).

## Overview of Megatron Parallelism

The Megatron Strategy distributes model training across multiple GPUs using several parallelism techniques:

```mermaid
graph TD
    subgraph "MegatronParallelism"
        TP["Tensor Parallelism"]
        PP["Pipeline Parallelism"]
        SP["Sequence Parallelism"]
        VPP["Virtual Pipeline Parallelism"]
    end
    
    TP --> |"Splits individual layers<br>across multiple GPUs"| TensorSplit["Reduces parameter<br>size per GPU"]
    PP --> |"Splits model layers<br>sequentially across GPUs"| PipelineSplit["Processes mini-batches<br>in pipeline stages"]
    SP --> |"Splits sequences<br>across GPUs"| SequenceSplit["Reduces activation<br>memory per GPU"]
    VPP --> |"Creates virtual stages<br>within PP ranks"| VirtualStages["Improves pipeline<br>efficiency"]
```

Sources: [docs/advance/megatron_extension.rst:1-25](), [verl/trainer/config/ppo_megatron_trainer.yaml:35-39, 43-48, 93-98, 112-117]()

## Megatron Configuration in TinyZero

The Megatron Strategy is configured through specific parameters in the configuration files:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `tensor_model_parallel_size` | Number of GPUs for tensor parallelism | 4 |
| `pipeline_model_parallel_size` | Number of GPUs for pipeline parallelism | 1 |
| `num_layers_per_virtual_pipeline_stage` | Layers per virtual pipeline stage | null |
| `sequence_parallel` | Enable sequence parallelism | True |
| `seed` | Random seed for reproducibility | 1 |

### Example Configuration

```yaml
actor_rollout_ref:
  actor:
    strategy: megatron
    megatron:
      tensor_model_parallel_size: 4
      pipeline_model_parallel_size: 1
      num_layers_per_virtual_pipeline_stage: null
      sequence_parallel: True
      seed: 1
  rollout:
    tensor_model_parallel_size: 2
    load_format: dummy_megatron
```

Sources: [verl/trainer/config/ppo_megatron_trainer.yaml:21-69]()

## Implementation Architecture

The Megatron Strategy implementation consists of several key components that work together to enable distributed training:

```mermaid
graph TD
    subgraph "TinyZero_Megatron_Implementation"
        ModelImpl["Model Implementation"]
        CheckpointUtils["Checkpoint Utilities"]
        WeightLoaders["Weight Loaders"]
        Rollout["vLLMRollout"]
        CriticWorker["MegatronPPOCritic"]
    end
    
    ModelImpl --> |"Register in<br>registry.py"| MegatronModels["Megatron-Compatible Models"]
    MegatronModels --> LlamaModel["modeling_llama_megatron.py"]
    
    CheckpointUtils --> |"Register in<br>weight_loader_registry.py"| LoadCheckpoint["Load HF Checkpoint"]
    LoadCheckpoint --> PartitionModel["Partition to Distributed Model"]
    
    WeightLoaders --> |"Implemented in<br>megatron_weight_loaders.py"| SyncWeights["Synchronize Weights"]
    SyncWeights --> MegatronToRollout["Megatron to vLLM Transfer"]
    
    Rollout --> |"Uses vLLMRollout<br>with load_format='dummy_megatron'"| RolloutEngine["vLLM Inference Engine"]
    
    CriticWorker --> |"Uses DistributedOptimizer<br>and get_forward_backward_func()"| PipelineTraining["Pipeline Parallel Training"]
```

Sources: [docs/advance/megatron_extension.rst:4-25](), [verl/workers/rollout/vllm_rollout/vllm_rollout.py:14-26](), [verl/workers/critic/megatron_critic.py:41-76]()

## MegatronPPOCritic Implementation

The `MegatronPPOCritic` class in [verl/workers/critic/megatron_critic.py:41-230]() implements the core critic training logic with Megatron parallelism:

```mermaid
graph TD
    MegatronPPOCritic["MegatronPPOCritic"]
    
    MegatronPPOCritic --> |"Inherits from"| BasePPOCritic["BasePPOCritic"]
    MegatronPPOCritic --> |"Uses"| DistributedOptimizer["DistributedOptimizer"]
    MegatronPPOCritic --> |"Configured with"| OptimizerConfig["OptimizerConfig"]
    
    subgraph "Key Methods"
        ComputeValues["compute_values()"]
        ForwardBackward["forward_backward_batch()"]
        UpdateCritic["update_critic()"]
        MakeBatchIter["make_minibatch_iterator()"]
    end
    
    ComputeValues --> |"Calls"| ForwardBackward
    ForwardBackward --> |"Uses"| GetForwardBackwardFunc["get_forward_backward_func()"]
    GetForwardBackwardFunc --> |"From"| MegatronCore["megatron.core.pipeline_parallel"]
    
    UpdateCritic --> |"Calls"| OptimizerStep["critic_optimizer.step()"]
    OptimizerStep --> |"With"| MegatronConfig["megatron_config"]
```

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `critic_module` | `nn.ModuleList` | Pipeline parallel model stages |
| `critic_optimizer` | `DistributedOptimizer` | Megatron distributed optimizer |
| `critic_optimizer_config` | `OptimizerConfig` | Optimizer configuration |
| `kl_ctrl` | `FixedKLController` or `AdaptiveKLController` | KL divergence control |

### Pipeline Parallel Training Flow

The `forward_backward_batch()` method implements the core pipeline parallel training:

1. **Broadcast tensors** across pipeline ranks using `broadcast_dict_tensor()`
2. **Split into micro-batches** using `split_dict_tensor_into_batches()`
3. **Compute input shapes** for pipeline stages with `compute_transformers_input_shapes()`
4. **Execute forward-backward** using `get_forward_backward_func()`
5. **Synchronize gradients** across pipeline and tensor parallel ranks

Sources: [verl/workers/critic/megatron_critic.py:41-230]()

## Weight Management Flow

The Megatron Strategy implements a specific flow for weight management during training and inference:

```mermaid
sequenceDiagram
    participant MegatronPPOCritic as "MegatronPPOCritic"
    participant PPRanks as "Pipeline Parallel Ranks"
    participant TPRanks as "Tensor Parallel Ranks"
    participant vLLMRollout as "vLLMRollout"
    participant LLMEngine as "LLM.inference_engine"
    
    Note over MegatronPPOCritic: Training with PP/TP Parallelism
    
    MegatronPPOCritic->>PPRanks: "forward_backward_batch()"
    PPRanks->>PPRanks: "broadcast_dict_tensor()"
    PPRanks->>PPRanks: "get_forward_backward_func()"
    
    Note over PPRanks: Preparing for Inference
    
    PPRanks->>PPRanks: "Broadcast parameters from current PP rank"
    PPRanks->>vLLMRollout: "Pass complete parameters"
    vLLMRollout->>LLMEngine: "Configure with load_format='dummy_megatron'"
    LLMEngine->>TPRanks: "Distribute for tensor parallelism"
    
    Note over TPRanks: Inference with TP only
    
    TPRanks->>LLMEngine: "Return inference results"
    LLMEngine->>vLLMRollout: "generate_sequences()"
    vLLMRollout->>PPRanks: "Free parameters not belonging to current PP rank"
    
    Note over MegatronPPOCritic: Resume Training
```

Sources: [verl/workers/rollout/vllm_rollout/vllm_rollout.py:14-26, 73-100](), [verl/workers/critic/megatron_critic.py:113-202]()

## vLLM Integration

The TinyZero implementation integrates Megatron training with vLLM for efficient inference through a specialized rollout system:

```mermaid
graph TD
    MegatronTraining["Megatron Training<br>(tensor_model_parallel_size=4)"]
    vLLMRollout["vLLMRollout Class<br>(load_format='dummy_megatron')"]
    
    MegatronTraining -->|"Tensor weights"| vLLMRollout
    vLLMRollout -->|"Configure"| vLLMEngine["vLLM Engine<br>(tensor_model_parallel_size=2)"]
    
    vLLMEngine -->|"generate_sequences()"| Results["Generation Results"]
    Results -->|"Return to"| MegatronTraining
    
    subgraph "vLLMRollout Weight Management"
        WeightLoad["1. Use Megatron weight loader"]
        Broadcast["2. Broadcast parameters"]
        Bind["3. Bind parameters to engine"]
        Inference["4. Run inference with TP"]
        Free["5. Free irrelevant parameters"]
    end
```

Sources: [verl/workers/rollout/vllm_rollout/vllm_rollout.py:57-226]()

## Adding New Models with Megatron Support

To add support for a new model with the Megatron Strategy, follow these steps:

1. **Implement a Megatron-compatible model**:
   - Create a model similar to `modeling_llama_megatron.py` that supports tensor, pipeline, and sequence parallelism
   - Register your model in `registry.py`

2. **Implement checkpoint utilities**:
   - Create utilities to load HuggingFace checkpoints into your partitioned model
   - Register your loader in `weight_loader_registry.py`

3. **Implement weight loaders**:
   - Create a weight loader in `megatron_weight_loaders.py` to synchronize weights between Megatron and vLLM
   - Ensure proper mapping between model parameter names

Sources: [docs/advance/megatron_extension.rst:4-25]()

## Comparison with FSDP Strategy

| Feature | Megatron Strategy | FSDP Strategy |
|---------|-------------------|---------------|
| **Parallelism Type** | Tensor, Pipeline, Sequence | Parameter Sharding, Data |
| **Memory Efficiency** | High for large models | High with parameter offloading |
| **Implementation** | Requires Megatron-specific model implementations | Works with most HF models |
| **Weight Loading** | Uses specialized Megatron weight loaders | Uses dtensor or hf weight loaders |
| **vLLM Integration** | Uses `load_format: dummy_megatron` | Uses `load_format: dummy_dtensor` |
| **Dependency** | Requires TransformerEngine, Apex | Doesn't require special libraries |

Sources: [docs/advance/fsdp_extension.rst:2-95](), [verl/trainer/config/ppo_megatron_trainer.yaml:65-66](), [examples/split_placement/config/ppo_trainer_split.yaml:63-64]()

## Performance Considerations

### Optimizing Megatron Configuration

- **Tensor Parallelism**: Typically set to 2-4 GPUs for efficient layer distribution
- **Pipeline Parallelism**: Usually set to 1 for smaller models; increase for very large models
- **Sequence Parallelism**: Enable to reduce activation memory footprint
- **Virtual Pipeline Parallelism**: Use with caution as it may cause hanging issues

### Resource Requirements

When configuring Megatron training, consider:

- Higher tensor parallelism reduces memory per GPU but increases communication
- Set appropriate micro-batch sizes based on available GPU memory
- For vLLM rollout, set `gpu_memory_utilization` typically to 0.4-0.5
- Different parallelism settings may be optimal for actor vs. rollout

### Pipeline Parallel Considerations

The `MegatronPPOCritic` implementation handles several pipeline parallel-specific optimizations:

| Configuration | Purpose | Implementation |
|---------------|---------|----------------|
| `sequence_parallel` | Reduce activation memory | Handled in `optimizer_step_args` |
| `gradient_accumulation_steps` | Control gradient updates | Set to 1 in `optimizer_step_args` |
| `pipeline_model_parallel_split_rank` | Control pipeline splits | Set to None by default |
| `micro_batch_size` | Memory vs. throughput tradeoff | Configured per component |

### Optimizer Configuration

The `OptimizerConfig` and `DistributedOptimizer` work together to handle:

- **Gradient synchronization** across pipeline and tensor parallel ranks
- **Parameter updates** with distributed optimizer state
- **Memory management** for large model training
- **Gradient clipping** and learning rate scheduling

Sources: [examples/ppo_trainer/run_deepseek_megatron.sh:1-32](), [verl/trainer/config/ppo_megatron_trainer.yaml:35-69](), [verl/workers/critic/megatron_critic.py:54-76]()

## Troubleshooting

### Common Issues

1. **OOM Errors**: 
   - Reduce model size or batch size
   - Increase tensor or pipeline parallelism 
   - Ensure `gpu_memory_utilization` is not too high (0.4-0.5 is typical)

2. **VPP Hanging**:
   - Set `num_layers_per_virtual_pipeline_stage: null` to disable VPP
   - Comment in config notes this as "vpp will hang. need debug."

3. **Weight Loading Issues**:
   - Ensure model architecture is compatible with Megatron-LM
   - Check for correct parameter name mapping in weight loaders

Sources: [verl/trainer/config/ppo_megatron_trainer.yaml:38, 47, 97, 116]()

## Sample Usage

To run training with the Megatron Strategy, use a command like this example:

```bash
python3 -m verl.trainer.main_ppo --config-path=./config --config-name='ppo_megatron_trainer' \
    data.train_files=$HOME/data/gsm8k/train.parquet \
    data.val_files=$HOME/data/gsm8k/test.parquet \
    actor_rollout_ref.model.path=deepseek-ai/deepseek-coder-6.7b-instruct \
    actor_rollout_ref.actor.optim.lr=2e-6 \
    actor_rollout_ref.rollout.tensor_model_parallel_size=2 \
    actor_rollout_ref.rollout.gpu_memory_utilization=0.5 \
    trainer.n_gpus_per_node=8 \
    trainer.nnodes=1 \
    trainer.total_epochs=15
```

Sources: [examples/ppo_trainer/run_deepseek_megatron.sh:1-32]()

## Dependencies

The Megatron Strategy relies on several external libraries:

- **Apex**: For optimized CUDA operations
- **TransformerEngine**: For optimized transformer implementations
- **Flash Attention**: For efficient attention computation
- **vLLM**: For inference and rollout

Docker files show these dependencies are critical for the Megatron implementation:

```bash
# Remove any existing libraries
RUN pip3 uninstall ... megatron-core -y

# Install required versions
RUN pip3 install torch==2.4.0 ...
RUN pip3 install --no-cache-dir flash-attn==2.7.0.post2 --no-build-isolation
RUN MAX_JOBS=4 pip3 install -v ... git+https://github.com/NVIDIA/apex
RUN MAX_JOBS=4 NINJA_FLAGS="-j4" pip3 install git+https://github.com/NVIDIA/TransformerEngine.git@v1.7
```

Sources: [docker/Dockerfile.ngc.vllm:1-44](), [docker/Dockerfile.vemlp.vllm.te:1-42]()

---

# Page: Reward System

# Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OLD_README.md](OLD_README.md)
- [README.md](README.md)
- [examples/data_preprocess/arth.py](examples/data_preprocess/arth.py)
- [examples/data_preprocess/countdown.py](examples/data_preprocess/countdown.py)
- [examples/data_preprocess/gsm8k.py](examples/data_preprocess/gsm8k.py)
- [examples/data_preprocess/multiply.py](examples/data_preprocess/multiply.py)
- [examples/sft/gsm8k/run_deepseek_6b7.sh](examples/sft/gsm8k/run_deepseek_6b7.sh)
- [examples/sft/gsm8k/run_gemma_2b.sh](examples/sft/gsm8k/run_gemma_2b.sh)
- [examples/sft/gsm8k/run_gemma_7b.sh](examples/sft/gsm8k/run_gemma_7b.sh)
- [scripts/train_tiny_zero.sh](scripts/train_tiny_zero.sh)
- [tests/verl/utils/dataset/test_sft_dataset.py](tests/verl/utils/dataset/test_sft_dataset.py)
- [verl/trainer/main_ppo.py](verl/trainer/main_ppo.py)
- [verl/utils/dataset/rl_dataset.py](verl/utils/dataset/rl_dataset.py)
- [verl/utils/reward_score/countdown.py](verl/utils/reward_score/countdown.py)
- [verl/utils/reward_score/gsm8k.py](verl/utils/reward_score/gsm8k.py)
- [verl/utils/reward_score/multiply.py](verl/utils/reward_score/multiply.py)

</details>



The Reward System in TinyZero provides a flexible framework for computing reward scores during PPO training. It supports both rule-based and model-based reward computation, with built-in implementations for mathematical reasoning tasks including countdown, GSM8K, and arithmetic operations. The system is designed to be extensible, allowing easy addition of new reward functions for different tasks and datasets.

For information about the broader PPO training framework that uses this reward system, see [Core Training System](#3). For details on how to configure reward functions in training runs, see [Configuration System](#6).

## Architecture Overview

The reward system operates as a middleware layer between the PPO trainer and the actual reward computation logic. It receives decoded model responses and returns reward scores that guide the reinforcement learning process.

### Reward System Integration

```mermaid
graph TB
    subgraph "PPO Training Flow"
        RayTrainer["RayPPOTrainer"]
        ActorWorker["ActorRolloutRefWorker"]
        RewardMgr["RewardManager"]
    end
    
    subgraph "Reward Functions"
        SelectFn["_select_rm_score_fn()"]
        CountdownFn["countdown.compute_score()"]
        GSM8KFn["gsm8k.compute_score()"]
        MultiplyFn["multiply.compute_score()"]
        MathFn["math.compute_score()"]
    end
    
    subgraph "Data Processing"
        DataProto["DataProto"]
        Tokenizer["tokenizer.decode()"]
        GroundTruth["ground_truth metadata"]
    end
    
    RayTrainer --> ActorWorker
    ActorWorker --> RewardMgr
    RewardMgr --> DataProto
    RewardMgr --> Tokenizer
    RewardMgr --> SelectFn
    
    SelectFn --> CountdownFn
    SelectFn --> GSM8KFn
    SelectFn --> MultiplyFn
    SelectFn --> MathFn
    
    DataProto --> GroundTruth
    GroundTruth --> CountdownFn
    GroundTruth --> GSM8KFn
    GroundTruth --> MultiplyFn
    GroundTruth --> MathFn
```

Sources: [verl/trainer/main_ppo.py:37-91](), [verl/trainer/main_ppo.py:24-34]()

## RewardManager

The `RewardManager` class serves as the central orchestrator for reward computation. It handles tokenization, reward function selection, and score computation for batches of model responses.

### Core Implementation

```mermaid
graph LR
    subgraph "RewardManager.__call__()"
        Input["DataProto data"]
        CheckRM["Check existing rm_scores"]
        InitTensor["Initialize reward_tensor"]
        IterateData["Iterate over data items"]
        DecodeSeq["Decode sequences"]
        SelectRM["Select reward function"]
        ComputeScore["Compute score"]
        UpdateTensor["Update reward_tensor"]
    end
    
    Input --> CheckRM
    CheckRM --> InitTensor
    InitTensor --> IterateData
    IterateData --> DecodeSeq
    DecodeSeq --> SelectRM
    SelectRM --> ComputeScore
    ComputeScore --> UpdateTensor
    UpdateTensor --> IterateData
```

The `RewardManager` constructor takes a tokenizer and a `num_examine` parameter that controls how many decoded responses are printed to the console for debugging purposes.

Key responsibilities:
- Extract prompt and response token sequences from `DataProto`
- Decode sequences using the tokenizer
- Route to appropriate reward function based on data source
- Apply reward scores to the final token of each response
- Handle batch processing efficiently

Sources: [verl/trainer/main_ppo.py:37-91]()

## Task-Specific Reward Functions

The reward system includes several built-in reward functions for different mathematical reasoning tasks. Each function follows a consistent interface pattern.

### Function Selection Logic

```mermaid
graph TD
    DataSource["data_source"]
    SelectFn["_select_rm_score_fn()"]
    
    CountdownCheck{"'countdown' in data_source?"}
    GSM8KCheck{"data_source == 'openai/gsm8k'?"}
    MathCheck{"data_source == 'lighteval/MATH'?"}
    MultiplyCheck{"'multiply' or 'arithmetic' in data_source?"}
    
    CountdownFn["countdown.compute_score"]
    GSM8KFn["gsm8k.compute_score"]
    MathFn["math.compute_score"]
    MultiplyFn["multiply.compute_score"]
    NotImplemented["NotImplementedError"]
    
    DataSource --> SelectFn
    SelectFn --> CountdownCheck
    CountdownCheck -->|Yes| CountdownFn
    CountdownCheck -->|No| GSM8KCheck
    GSM8KCheck -->|Yes| GSM8KFn
    GSM8KCheck -->|No| MathCheck
    MathCheck -->|Yes| MathFn
    MathCheck -->|No| MultiplyCheck
    MultiplyCheck -->|Yes| MultiplyFn
    MultiplyCheck -->|No| NotImplemented
```

Sources: [verl/trainer/main_ppo.py:24-34]()

### Countdown Task Reward

The countdown task reward function evaluates mathematical equations where models must use given numbers to reach a target value.

#### Countdown Scoring Pipeline

```mermaid
graph TB
    SolutionStr["solution_str"]
    ExtractSol["extract_solution()"]
    ValidateEq["validate_equation()"]
    EvaluateEq["evaluate_equation()"]
    ComputeScore["compute_score()"]
    
    AnswerTag["Extract <answer> tags"]
    CheckNums["Check number usage"]
    SafeEval["Safe arithmetic evaluation"]
    ScoreResult["Return score"]
    
    SolutionStr --> ExtractSol
    ExtractSol --> AnswerTag
    AnswerTag --> ValidateEq
    ValidateEq --> CheckNums
    CheckNums --> EvaluateEq
    EvaluateEq --> SafeEval
    SafeEval --> ComputeScore
    ComputeScore --> ScoreResult
```

The countdown reward function implements a three-stage evaluation process:

1. **Solution Extraction**: Parses the model response to extract the equation from `<answer>` tags
2. **Equation Validation**: Ensures the equation uses only the provided numbers, each exactly once
3. **Equation Evaluation**: Safely evaluates the arithmetic expression and checks against the target

Scoring scheme:
- **1.0**: Correct equation that evaluates to the target
- **0.1**: Valid format but incorrect result or number usage
- **0.0**: Invalid format or unparseable equation

Sources: [verl/utils/reward_score/countdown.py:7-111]()

### GSM8K Reward

The GSM8K reward function evaluates mathematical word problem solutions that follow the GSM8K format with `#### answer` formatting.

#### GSM8K Implementation

| Method | Description | Format Requirement |
|--------|-------------|-------------------|
| `strict` | Requires exact `#### number` format | Tests model formatting compliance |
| `flexible` | Extracts last number from response | More lenient parsing |

The function supports configurable scoring with separate scores for format compliance and correctness.

Sources: [verl/utils/reward_score/gsm8k.py:18-63]()

### Arithmetic Operations Reward

The multiplication and arithmetic reward functions handle basic arithmetic operations with `<answer>` tag formatting.

Key features:
- Extracts integer answers from `<answer>` tags
- Handles multiplication, addition, and subtraction
- Provides format scores for valid structure with incorrect answers

Sources: [verl/utils/reward_score/multiply.py:5-59]()

## Data Integration

The reward system integrates with the data preprocessing pipeline through standardized metadata formats in parquet files.

### Data Format Requirements

Each dataset entry must include:

```python
{
    "data_source": "countdown",  # Used for reward function selection
    "prompt": [{"role": "user", "content": "..."}],
    "reward_model": {
        "style": "rule",
        "ground_truth": {
            "target": 42,
            "numbers": [1, 2, 3, 4, 5, 6]
        }
    }
}
```

### Data Processing Pipeline

```mermaid
graph LR
    subgraph "Data Preprocessing"
        RawData["Raw Dataset"]
        GenSamples["Generate samples"]
        MakePrefix["Format prompts"]
        AddMetadata["Add reward metadata"]
    end
    
    subgraph "Training Data"
        ParquetFiles["train.parquet, test.parquet"]
        DataProto["DataProto objects"]
        RewardMgr["RewardManager"]
    end
    
    RawData --> GenSamples
    GenSamples --> MakePrefix
    MakePrefix --> AddMetadata
    AddMetadata --> ParquetFiles
    ParquetFiles --> DataProto
    DataProto --> RewardMgr
```

Sources: [examples/data_preprocess/countdown.py:94-118](), [verl/utils/dataset/rl_dataset.py:120-152]()

## Extension Points

The reward system is designed for easy extension with new reward functions and task types.

### Adding New Reward Functions

1. **Implement the reward function** with the standard interface:
   ```python
   def compute_score(solution_str, ground_truth, method='strict', format_score=0.1, score=1.0):
       # Implementation
       pass
   ```

2. **Update the selection function** in `_select_rm_score_fn()` to include your new data source pattern

3. **Prepare data** with appropriate `data_source` and `ground_truth` metadata

### Model-Based Rewards

The system supports model-based reward computation through the `RewardModelWorker` when `config.reward_model.enable=True`. This allows integration of learned reward models alongside rule-based functions.

Sources: [verl/trainer/main_ppo.py:164-173]()

---

# Page: Reward Manager

# Reward Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/config.rst](docs/examples/config.rst)
- [docs/examples/gsm8k_example.rst](docs/examples/gsm8k_example.rst)
- [docs/preparation/prepare_data.rst](docs/preparation/prepare_data.rst)
- [docs/preparation/reward_function.rst](docs/preparation/reward_function.rst)
- [examples/data_preprocess/arth.py](examples/data_preprocess/arth.py)
- [examples/data_preprocess/multiply.py](examples/data_preprocess/multiply.py)
- [verl/trainer/main_ppo.py](verl/trainer/main_ppo.py)
- [verl/utils/dataset/rl_dataset.py](verl/utils/dataset/rl_dataset.py)
- [verl/utils/reward_score/multiply.py](verl/utils/reward_score/multiply.py)

</details>



The RewardManager is a central component of the TinyZero PPO training system that dispatches reward computation to appropriate scoring functions based on the data source. It handles both rule-based reward functions and model-based reward models, serving as the interface between the PPO trainer and the various reward computation backends.

For information about specific reward implementations like countdown task rewards, see [Countdown Task Reward](#5.2). For GSM8k reward scoring, see [GSM8k Reward](#5.3).

## Architecture Overview

The RewardManager operates as a dispatcher within the PPO training pipeline, selecting and executing the appropriate reward function based on the dataset source:

```mermaid
graph TB
    subgraph "PPO Training Pipeline"
        RayPPOTrainer["RayPPOTrainer"]
        DataProto["DataProto<br/>(responses, prompts, metadata)"]
    end
    
    subgraph "Reward Manager System"
        RewardManager["RewardManager<br/>__call__(data: DataProto)"]
        SelectFn["_select_rm_score_fn<br/>(data_source)"]
    end
    
    subgraph "Reward Functions"
        GSM8k["gsm8k.compute_score"]
        Math["math.compute_score"]
        Multiply["multiply.compute_score"]
        Countdown["countdown.compute_score"]
    end
    
    subgraph "Optional Model-based Rewards"
        RMScores["rm_scores<br/>(pre-computed)"]
        RewardModel["RewardModelWorker<br/>(FSDP/Megatron)"]
    end
    
    RayPPOTrainer --> DataProto
    DataProto --> RewardManager
    RewardManager --> SelectFn
    SelectFn --> GSM8k
    SelectFn --> Math
    SelectFn --> Multiply
    SelectFn --> Countdown
    
    RMScores --> RewardManager
    RewardModel --> RMScores
    
    RewardManager --> RayPPOTrainer
```

Sources: [verl/trainer/main_ppo.py:37-91](), [verl/trainer/main_ppo.py:174-177]()

## Core Components

### RewardManager Class

The `RewardManager` class is defined in [verl/trainer/main_ppo.py:37-91]() and serves as the main interface for reward computation:

| Component | Type | Purpose |
|-----------|------|---------|
| `tokenizer` | PreTrainedTokenizer | Decodes token sequences to strings |
| `num_examine` | int | Number of responses to print for debugging |
| `__call__` | Method | Main entry point for reward computation |

### Data Source Selection

The `_select_rm_score_fn` function [verl/trainer/main_ppo.py:24-34]() maps data sources to their corresponding reward functions:

| Data Source Pattern | Reward Function | Module |
|---------------------|-----------------|---------|
| `openai/gsm8k` | `gsm8k.compute_score` | `verl.utils.reward_score.gsm8k` |
| `lighteval/MATH` | `math.compute_score` | `verl.utils.reward_score.math` |
| `multiply` or `arithmetic` | `multiply.compute_score` | `verl.utils.reward_score.multiply` |
| `countdown` | `countdown.compute_score` | `verl.utils.reward_score.countdown` |

Sources: [verl/trainer/main_ppo.py:24-34]()

## Reward Computation Workflow

The reward computation process follows a systematic workflow within the `__call__` method:

```mermaid
graph TD
    Start["__call__(data: DataProto)"] --> CheckRM["Check if 'rm_scores' exists<br/>in data.batch"]
    CheckRM -->|Yes| ReturnRM["Return existing rm_scores"]
    CheckRM -->|No| InitTensor["Initialize reward_tensor<br/>torch.zeros_like(responses)"]
    
    InitTensor --> LoopStart["For each data item i"]
    LoopStart --> ExtractTokens["Extract prompt_ids and response_ids<br/>with attention_mask"]
    ExtractTokens --> Decode["Decode tokens to sequences_str<br/>tokenizer.decode()"]
    Decode --> GetGroundTruth["Get ground_truth from<br/>non_tensor_batch['reward_model']"]
    GetGroundTruth --> SelectFunction["Select compute_score_fn<br/>based on data_source"]
    SelectFunction --> ComputeScore["Call compute_score_fn<br/>(sequences_str, ground_truth)"]
    ComputeScore --> AssignScore["Assign score to<br/>reward_tensor[i, last_token_pos]"]
    AssignScore --> CheckPrint["Should print this example?<br/>(num_examine counter)"]
    CheckPrint -->|Yes| PrintExample["Print sequences_str"]
    CheckPrint -->|No| NextItem
    PrintExample --> NextItem["Next item"]
    NextItem -->|More items| LoopStart
    NextItem -->|Done| ReturnTensor["Return reward_tensor"]
    ReturnRM --> End
    ReturnTensor --> End["End"]
```

Sources: [verl/trainer/main_ppo.py:45-90]()

## Token Processing and Decoding

The RewardManager handles token-level processing to extract meaningful text for reward computation:

### Token Extraction Process

1. **Prompt Processing**: Extracts valid prompt tokens using attention mask [verl/trainer/main_ppo.py:59-64]()
2. **Response Processing**: Extracts valid response tokens from the generation [verl/trainer/main_ppo.py:66-68]()
3. **Sequence Concatenation**: Combines prompt and response tokens [verl/trainer/main_ppo.py:71-72]()
4. **Decoding**: Converts token sequence to string using tokenizer [verl/trainer/main_ppo.py:72]()

### Reward Assignment

The computed reward score is assigned to the last token position of the response sequence [verl/trainer/main_ppo.py:81](), following the standard practice in reinforcement learning where rewards are typically assigned to terminal states.

Sources: [verl/trainer/main_ppo.py:59-81]()

## Integration with PPO Training

The RewardManager is integrated into the PPO training pipeline through the main training entry point:

```mermaid
graph LR
    subgraph "main_ppo.py Integration"
        MainTask["main_task<br/>(Ray remote function)"]
        TokenizerInit["AutoTokenizer<br/>initialization"]
        RewardFnTrain["reward_fn = RewardManager<br/>(num_examine=0)"]
        RewardFnVal["val_reward_fn = RewardManager<br/>(num_examine=1)"]
        TrainerInit["RayPPOTrainer<br/>initialization"]
    end
    
    subgraph "RayPPOTrainer Usage"
        TrainingLoop["trainer.fit()"]
        RewardCompute["Reward computation<br/>during rollouts"]
        ValidationLoop["Validation with<br/>val_reward_fn"]
    end
    
    MainTask --> TokenizerInit
    TokenizerInit --> RewardFnTrain
    TokenizerInit --> RewardFnVal
    RewardFnTrain --> TrainerInit
    RewardFnVal --> TrainerInit
    TrainerInit --> TrainingLoop
    TrainingLoop --> RewardCompute
    TrainingLoop --> ValidationLoop
```

### Configuration Parameters

The RewardManager accepts the following initialization parameters:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `tokenizer` | PreTrainedTokenizer | Required | Token decoding |
| `num_examine` | int | 0 (training), 1 (validation) | Debug output control |

Sources: [verl/trainer/main_ppo.py:174-177](), [verl/trainer/main_ppo.py:181-187]()

## Model-based Reward Support

The RewardManager supports both rule-based and model-based reward computation:

### Pre-computed Rewards

If `rm_scores` already exist in the `DataProto.batch`, the RewardManager bypasses computation and returns the existing scores directly [verl/trainer/main_ppo.py:49-50]().

### Reward Model Integration

When reward models are enabled in the configuration, the system uses `RewardModelWorker` instances to compute model-based rewards, which are then passed to the RewardManager as pre-computed scores [verl/trainer/main_ppo.py:164-172]().

Sources: [verl/trainer/main_ppo.py:49-50](), [verl/trainer/main_ppo.py:164-172]()

## Error Handling and Debugging

The RewardManager includes built-in debugging capabilities:

- **Response Examination**: Prints decoded responses for debugging when `num_examine > 0` [verl/trainer/main_ppo.py:86-88]()
- **Data Source Tracking**: Tracks which data sources have been printed to avoid redundant output [verl/trainer/main_ppo.py:83-87]()
- **Validation Mode**: Uses separate validation RewardManager instance with `num_examine=1` for validation debugging [verl/trainer/main_ppo.py:177]()

Sources: [verl/trainer/main_ppo.py:83-88](), [verl/trainer/main_ppo.py:177]()

---

# Page: Countdown Task Reward

# Countdown Task Reward

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OLD_README.md](OLD_README.md)
- [README.md](README.md)
- [examples/data_preprocess/countdown.py](examples/data_preprocess/countdown.py)
- [scripts/train_tiny_zero.sh](scripts/train_tiny_zero.sh)
- [verl/utils/reward_score/countdown.py](verl/utils/reward_score/countdown.py)

</details>



The countdown task reward system implements rule-based scoring for mathematical equation generation problems. Given a target number and a set of available numbers, the system evaluates whether a language model can generate a valid arithmetic equation that reaches the target using each number exactly once.

This system is specifically designed for reinforcement learning training where models learn to solve countdown-style mathematical reasoning problems. For information about the broader reward system architecture, see [Reward Manager](#5.1). For other mathematical reasoning tasks, see [GSM8k Reward](#5.3).

## Overview

The countdown task reward system consists of three main components: solution extraction, equation validation, and score computation. The system processes model-generated responses that contain arithmetic equations wrapped in `<answer>` tags and assigns numerical scores based on correctness.

```mermaid
graph TD
    ModelResponse["Model Response Text"] --> ExtractSolution["extract_solution()"]
    ExtractSolution --> ValidationCheck{"validate_equation()"}
    ValidationCheck --> EvaluateEquation["evaluate_equation()"]
    EvaluateEquation --> ComputeScore["compute_score()"]
    
    GroundTruth["Ground Truth\n{target, numbers}"] --> ValidationCheck
    GroundTruth --> ComputeScore
    
    ComputeScore --> Score["Final Score\n0.0 / 0.1 / 1.0"]
    
    ValidationCheck -->|Invalid| FormatScore["format_score = 0.1"]
    EvaluateEquation -->|Evaluation Error| FormatScore
    EvaluateEquation -->|Wrong Result| FormatScore
    EvaluateEquation -->|Correct Result| FullScore["score = 1.0"]
    
    FormatScore --> Score
    FullScore --> Score
```

Sources: [verl/utils/reward_score/countdown.py:1-111]()

## Solution Extraction

The `extract_solution` function parses model responses to extract arithmetic equations from structured output formats. The function handles different conversation templates and looks for equations enclosed in `<answer>` tags.

```mermaid
graph LR
    SolutionString["Solution String"] --> CheckAssistant{"Contains 'Assistant:' or\n'<|im_start|>assistant'?"}
    CheckAssistant -->|Yes| SplitResponse["Split and take content\nafter assistant marker"]
    CheckAssistant -->|No| ReturnNone["Return None"]
    
    SplitResponse --> LastLine["Take last line"]
    LastLine --> RegexMatch["Regex: <answer>(.*?)</answer>"]
    RegexMatch --> ExtractEquation["Extract equation from\nlast <answer> tag"]
    ExtractEquation --> CleanEquation["Strip whitespace"]
    
    RegexMatch -->|No match| ReturnNone
```

The extraction process handles multiple conversation formats:
- Base model format: Searches for content after `"Assistant:"`
- Qwen instruct format: Searches for content after `"<|im_start|>assistant"`
- Extracts the final equation from the last `<answer>` tag found

Sources: [verl/utils/reward_score/countdown.py:7-25]()

## Equation Validation

The `validate_equation` function ensures that extracted equations use only the provided numbers and use each number exactly once. This prevents the model from cheating by using numbers not in the problem or reusing numbers.

```mermaid
graph TD
    Equation["Equation String"] --> ExtractNumbers["Extract all numbers\nusing regex \\d+"]
    AvailableNumbers["Available Numbers"] --> SortAvailable["Sort available numbers"]
    
    ExtractNumbers --> SortExtracted["Sort extracted numbers"]
    SortExtracted --> Compare["Compare sorted lists"]
    SortAvailable --> Compare
    
    Compare -->|Lists match| Valid["Return True"]
    Compare -->|Lists don't match| Invalid["Return False"]
    
    ExtractNumbers -->|Exception| Invalid
```

The validation process:
1. Extracts all numeric values from the equation string using regex `\d+`
2. Sorts both the extracted numbers and available numbers
3. Compares the sorted lists for exact equality
4. Returns `True` only if all numbers match exactly

Sources: [verl/utils/reward_score/countdown.py:28-41]()

## Equation Evaluation

The `evaluate_equation` function safely computes the arithmetic result of validated equations. It uses Python's `eval()` function with security restrictions to prevent code injection while allowing mathematical operations.

```mermaid
graph TD
    EquationString["Equation String"] --> SecurityCheck["Check allowed pattern\n^[\\d+\\-*/().\\s]+$"]
    SecurityCheck -->|Invalid chars| Error["Return None"]
    SecurityCheck -->|Valid chars| SafeEval["eval() with restricted\n__builtins__"]
    
    SafeEval --> Result["Return numeric result"]
    SafeEval -->|Exception| Error
```

Security measures:
- Regex pattern `^[\d+\-*/().\s]+$` allows only numbers, operators, parentheses, and whitespace
- Uses `eval()` with `{"__builtins__": None}` to prevent access to built-in functions
- Returns `None` for any evaluation errors or invalid characters

Sources: [verl/utils/reward_score/countdown.py:44-56]()

## Score Computation

The `compute_score` function coordinates the entire scoring process and assigns final numerical rewards based on equation correctness and format compliance.

### Scoring Logic

| Condition | Score | Description |
|-----------|-------|-------------|
| No equation extracted | 0.0 | Model failed to provide answer in correct format |
| Invalid equation (wrong numbers) | 0.1 | Model used wrong numbers or reused numbers |
| Evaluation error | 0.1 | Equation syntax errors or division by zero |
| Wrong result | 0.1 | Equation evaluates but doesn't equal target |
| Correct result | 1.0 | Equation correctly reaches target number |

### Score Computation Flow

```mermaid
graph TD
    ComputeScore["compute_score()"] --> ExtractEq["extract_solution()"]
    ExtractEq --> CheckNull{"Equation is None?"}
    CheckNull -->|Yes| ScoreZero["Return 0.0"]
    CheckNull -->|No| ValidateEq["validate_equation()"]
    
    ValidateEq --> CheckValid{"Valid equation?"}
    CheckValid -->|No| FormatScore["Return format_score (0.1)"]
    CheckValid -->|Yes| EvaluateEq["evaluate_equation()"]
    
    EvaluateEq --> CheckResult{"Result is None?"}
    CheckResult -->|Yes| FormatScore
    CheckResult -->|No| CompareTarget{"abs(result - target) < 1e-5?"}
    
    CompareTarget -->|Yes| FullScore["Return score (1.0)"]
    CompareTarget -->|No| FormatScore
```

### Debug Printing

The system includes random debug output (1 in 64 chance) to help monitor scoring decisions during training:

```
Target: 42 | Numbers: [1, 2, 3, 4, 5, 6]
Extracted equation: (1 + 2 + 3) * 4 + 5 + 6
Solution string: <answer> (1 + 2 + 3) * 4 + 5 + 6 </answer>
Correct equation: (1 + 2 + 3) * 4 + 5 + 6 = 42
```

Sources: [verl/utils/reward_score/countdown.py:59-111]()

## Integration with Training

The countdown reward system integrates with the PPO training framework through the reward function dispatch mechanism. The system processes model outputs during rollout generation and provides scores for policy optimization.

```mermaid
graph LR
    subgraph "Data Preparation"
        CountdownDataset["Countdown Dataset"] --> DataPreprocess["examples/data_preprocess/countdown.py"]
        DataPreprocess --> ParquetFiles["train.parquet\ntest.parquet"]
    end
    
    subgraph "Training Integration"
        PPOTrainer["PPO Trainer"] --> ModelGeneration["Model generates\nresponse with equation"]
        ModelGeneration --> RewardComputation["countdown.compute_score()"]
        RewardComputation --> PolicyUpdate["Policy gradient update"]
    end
    
    subgraph "Reward Configuration"
        GroundTruth["Ground truth:\n{target, numbers}"] --> RewardComputation
        RewardConfig["reward_model:\n{style: 'rule'}"] --> RewardComputation
    end
    
    ParquetFiles --> PPOTrainer
    GroundTruth --> ParquetFiles
    RewardConfig --> ParquetFiles
```

The training script configures the reward function through the data preprocessing pipeline, which embeds ground truth information and reward method specifications into the training data.

Sources: [examples/data_preprocess/countdown.py:94-118](), [scripts/train_tiny_zero.sh:1-31]()

## Data Format and Prompting

The countdown task uses structured prompts that guide the model to provide solutions in the expected format. The system supports different conversation templates for various model types.

### Base Model Template

```
A conversation between User and Assistant. The user asks a question, and the Assistant solves it. The assistant first thinks about the reasoning process in the mind and then provides the user with the answer.
User: Using the numbers [1, 2, 3, 4, 5, 6], create an equation that equals 42. You can use basic arithmetic operations (+, -, *, /) and each number can only be used once. Show your work in  tags. And return the final answer in <answer> </answer> tags, for example <answer> (1 + 2) / 3 </answer>.
Assistant: Let me solve this step by step.
 tags. And return the final answer in <answer> </answer> tags, for example <answer> (1 + 2) / 3 </answer>.<|im_end|>
<|im_start|>assistant
Let me solve this step by step.
<think>
```

Both templates encourage the model to:
1. Think through the problem in `<think>` tags
2. Provide the final equation in `<answer>` tags
3. Use each number exactly once
4. Apply basic arithmetic operations

Sources: [examples/data_preprocess/countdown.py:53-66]()

---

# Page: GSM8k Reward

# GSM8k Reward

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/data_preprocess/gsm8k.py](examples/data_preprocess/gsm8k.py)
- [examples/sft/gsm8k/run_deepseek_6b7.sh](examples/sft/gsm8k/run_deepseek_6b7.sh)
- [examples/sft/gsm8k/run_gemma_2b.sh](examples/sft/gsm8k/run_gemma_2b.sh)
- [examples/sft/gsm8k/run_gemma_7b.sh](examples/sft/gsm8k/run_gemma_7b.sh)
- [tests/verl/utils/dataset/test_sft_dataset.py](tests/verl/utils/dataset/test_sft_dataset.py)
- [verl/utils/reward_score/gsm8k.py](verl/utils/reward_score/gsm8k.py)

</details>



## Purpose and Scope

The GSM8k Reward module is a specialized component in TinyZero's reinforcement learning framework designed to evaluate language model responses to GSM8k (Grade School Math 8k) math problems. It extracts numerical answers from model outputs, compares them to ground truth solutions, and assigns reward scores based on correctness to guide model training through reinforcement learning.

This document covers the GSM8k-specific reward function implementation. For other reward functions like the Countdown Task, see [Countdown Task Reward](#5.2).

## Core Components

The GSM8k reward system consists of two primary functions in `verl.utils.reward_score.gsm8k`:

1. `extract_solution` - Parses model outputs to extract numerical answers
2. `compute_score` - Calculates reward scores by comparing extracted solutions to ground truth

```mermaid
graph TD
    solution_str["solution_str"] --> extract_solution["extract_solution()"]
    method["method='strict'|'flexible'"] --> extract_solution
    extract_solution --> final_answer["final_answer"]
    
    final_answer --> compute_score["compute_score()"]
    ground_truth["ground_truth"] --> compute_score
    format_score["format_score=0.0"] --> compute_score
    score["score=1.0"] --> compute_score
    
    compute_score --> reward_score["reward_score"]
```

Sources:
- [verl/utils/reward_score/gsm8k.py:18-41]()
- [verl/utils/reward_score/gsm8k.py:44-63]()

## Solution Extraction Methods

The GSM8k reward function supports two extraction methods to accommodate different output formats:

### Strict Method
- Requires solutions to be formatted as "#### [number]"
- Enforces proper formatting in addition to correctness
- Returns `None` if the formatting pattern is not found

### Flexible Method
- Identifies any numerical values in the response
- Uses the last valid number as the solution
- More forgiving, but potentially less precise

```mermaid
flowchart TD
    InputText["Model Output Text"] --> ExtMethod{"Extraction Method"}
    ExtMethod -->|"strict"| StrictRegex["RegEx: #### (\\-?[0-9\\.\\,]+)"]
    ExtMethod -->|"flexible"| FlexRegex["RegEx: (\\-?[0-9\\.\\,]+)"]
    
    StrictRegex --> StrictMatch{"Match Found?"}
    FlexRegex --> FlexMatch{"Matches Found?"}
    
    StrictMatch -->|"Yes"| ExtractFormat["Extract Number After ####"]
    StrictMatch -->|"No"| ReturnNone["Return None"]
    
    FlexMatch -->|"Yes"| ExtractLast["Find Last Valid Number"]
    FlexMatch -->|"No"| ReturnNone
    
    ExtractFormat --> CleanNumber["Clean Number (Remove commas)"]
    ExtractLast --> CleanNumber
    
    CleanNumber --> ReturnSolution["Return Solution"]
```

Sources:
- [verl/utils/reward_score/gsm8k.py:18-41]()

## Reward Calculation Process

The reward calculation follows a straightforward process:

```mermaid
flowchart TD
    Start["Start"] --> ExtractSol["Extract Solution"]
    ExtractSol --> SolCheck{"Solution Extracted?"}
    
    SolCheck -->|"No"| ZeroReward["Reward = 0"]
    SolCheck -->|"Yes"| MatchCheck{"Matches Ground Truth?"}
    
    MatchCheck -->|"Yes"| FullReward["Reward = Full Score (default 1.0)"]
    MatchCheck -->|"No"| FormatReward["Reward = Format Score (default 0.0)"]
    
    ZeroReward --> End["Return Final Reward"]
    FullReward --> End
    FormatReward --> End
```

The implementation allows configuring two reward parameters:
- `format_score`: Reward for correct formatting but wrong answer (default: 0.0)
- `score`: Reward for correct answer (default: 1.0)

Sources:
- [verl/utils/reward_score/gsm8k.py:44-63]()

## Data Preprocessing for GSM8k

Before the reward function can be used, the GSM8k dataset must be preprocessed:

```mermaid
flowchart TD
    LoadDataset["Load GSM8k Dataset"] --> ProcessData["Process Data Items"]
    ProcessData --> ExtractGT["Extract Ground Truth"]
    ExtractGT --> FormatData["Format Data Structure"]
    FormatData --> SaveParquet["Save to Parquet Files"]
```

During preprocessing:
1. The dataset is loaded from the source (`openai/gsm8k`)
2. Each problem is processed to extract the ground truth answer using `extract_solution()`
3. Data is structured with prompts, answers, and metadata including reward model configuration
4. The processed data is saved to parquet files for training

The ground truth extraction uses the same regex pattern as the strict method:

```python
solution = re.search("#### (\\-?[0-9\\.\\,]+)", solution_str)
```

The processed data structure includes:
- `prompt`: User question with instruction following prompt
- `reward_model`: Configuration with `style: "rule"` and `ground_truth` value
- `extra_info`: Contains original question, answer, split, and index
- `ability`: Set to `"math"` for mathematical reasoning tasks

Sources:
- [examples/data_preprocess/gsm8k.py:26-31]()
- [examples/data_preprocess/gsm8k.py:49-79]()

## Integration with Training Pipeline

The GSM8k reward function integrates with both SFT and PPO training workflows:

### SFT Training Integration
```mermaid
graph TD
    gsm8k_py["examples/data_preprocess/gsm8k.py"] --> parquet_files["train.parquet, test.parquet"]
    parquet_files --> fsdp_sft_trainer["verl.trainer.fsdp_sft_trainer"]
    
    fsdp_sft_trainer --> SFTDataset["SFTDataset"]
    SFTDataset --> prompt_key["prompt_key"]
    SFTDataset --> response_key["response_key"]
    SFTDataset --> prompt_dict_keys["prompt_dict_keys=['question']"]
    SFTDataset --> response_dict_keys["response_dict_keys=['answer']"]
```

### PPO Training Integration
```mermaid
graph TD
    parquet_files["GSM8k Parquet Files"] --> main_ppo["verl.trainer.main_ppo"]
    main_ppo --> RayPPOTrainer["RayPPOTrainer"]
    RayPPOTrainer --> RewardManager["RewardManager"]
    
    RewardManager --> gsm8k_compute_score["gsm8k.compute_score()"]
    actor_outputs["Actor Model Outputs"] --> gsm8k_compute_score
    ground_truth["reward_model.ground_truth"] --> gsm8k_compute_score
    
    gsm8k_compute_score --> reward_scores["Reward Scores"]
    reward_scores --> ppo_update["PPO Update"]
```

Available training configurations include:
- Gemma 2B/7B models with GSM8k SFT
- DeepSeek Coder 6.7B with GSM8k SFT
- Configurable batch sizes and training epochs

Sources:
- [examples/sft/gsm8k/run_gemma_2b.sh:1-31]()
- [examples/sft/gsm8k/run_deepseek_6b7.sh:1-19]()
- [examples/sft/gsm8k/run_gemma_7b.sh:1-19]()
- [examples/data_preprocess/gsm8k.py:1-96]()

## Example: Reward Calculation

Consider this example to understand how the GSM8k reward function operates:

**Problem**:
```
Janet's ducks lay 16 eggs per day. She eats 3 eggs per day and sells the rest at the farmers market daily for $2 per egg. How much money does she make in a year?
```

**Model Output**:
```
First, I need to find how many eggs Janet sells per day.
Eggs laid per day = 16
Eggs eaten per day = 3
Eggs sold per day = 16 - 3 = 13

Next, I need to find how much money she makes per day.
Money per day = 13 eggs × $2 per egg = $26

Finally, I need to find how much money she makes in a year.
Money per year = $26 per day × 365 days = $9,490

#### 9490
```

**Reward Calculation Steps**:
1. Extract solution: `"9490"` (using strict method)
2. Compare with ground truth: `"9490"`
3. Result: Reward = 1.0 (correct answer)

If the model had output `#### 9480` (incorrect answer):
- Reward = 0.0 (default format_score)

If the model had output a solution without the #### format:
- Reward = 0.0 (no valid solution extracted in strict mode)

Sources:
- [verl/utils/reward_score/gsm8k.py:18-41]()
- [verl/utils/reward_score/gsm8k.py:44-63]()

## Implementation Reference

The GSM8k reward function is implemented in `verl/utils/reward_score/gsm8k.py`. The implementation is based on the paper "Reft: Reasoning with reinforced fine-tuning" by Trung, Luong, et al. (2024).

The function signatures are:
- `extract_solution(solution_str, method='strict')`: Extracts numerical answer from text
- `compute_score(solution_str, ground_truth, method='strict', format_score=0., score=1.)`: Calculates reward

Sources:
- [verl/utils/reward_score/gsm8k.py:1-63]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/config.rst](docs/examples/config.rst)
- [docs/examples/gsm8k_example.rst](docs/examples/gsm8k_example.rst)
- [docs/preparation/prepare_data.rst](docs/preparation/prepare_data.rst)
- [docs/preparation/reward_function.rst](docs/preparation/reward_function.rst)
- [examples/ppo_trainer/run_deepseek7b_llm.sh](examples/ppo_trainer/run_deepseek7b_llm.sh)
- [examples/ppo_trainer/run_gemma.sh](examples/ppo_trainer/run_gemma.sh)
- [examples/ppo_trainer/run_qwen2-7b.sh](examples/ppo_trainer/run_qwen2-7b.sh)
- [examples/split_placement/config/ppo_trainer_split.yaml](examples/split_placement/config/ppo_trainer_split.yaml)
- [examples/split_placement/run_deepseek7b_llm.sh](examples/split_placement/run_deepseek7b_llm.sh)
- [verl/trainer/config/ppo_megatron_trainer.yaml](verl/trainer/config/ppo_megatron_trainer.yaml)
- [verl/workers/rollout/vllm_rollout/vllm_rollout.py](verl/workers/rollout/vllm_rollout/vllm_rollout.py)

</details>



The configuration system in TinyZero provides a flexible, hierarchical approach to controlling all aspects of the reinforcement learning training pipeline. This document explains how the configuration system is structured, how to modify configuration values, and the key configuration sections that drive the training process.

## Overview

TinyZero uses Hydra and OmegaConf to manage configurations through YAML files that define parameters for data processing, model initialization, training algorithms, and resource allocation. The configuration system allows you to:

1. Define all parameters in centralized YAML files
2. Override configuration values via command line arguments
3. Reference configuration values from other parts of the configuration
4. Support different training backends (FSDP and Megatron-LM)

Sources: [verl/trainer/config/ppo_trainer.yaml:1-160](), [verl/trainer/config/ppo_megatron_trainer.yaml:1-149]()

## Configuration Structure and Flow

Configuration Flow in TinyZero

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        ConfigFiles["Base Config Files"] --> |"Load"| YAML["YAML Configs\n(ppo_trainer.yaml,\nppo_megatron_trainer.yaml)"]
        CLI["Command Line\nArguments"] --> |"Override"| RuntimeConfig
        YAML --> |"Load via\nHydra/OmegaConf"| RuntimeConfig["Runtime Configuration"]
    end

    subgraph "Configuration Consumers"
        RuntimeConfig --> |"Initialize"| RayPPOTrainer["RayPPOTrainer"]
        RuntimeConfig --> |"Configure"| DataLoaders["RLHFDataset"]
        RuntimeConfig --> |"Configure"| ActorModel["ActorRolloutRefWorker"]
        RuntimeConfig --> |"Configure"| CriticModel["CriticWorker"]
        RuntimeConfig --> |"Configure"| RolloutEngine["vLLMRollout"]
        RuntimeConfig --> |"Configure"| RewardModel["RewardManager"]
        RuntimeConfig --> |"Configure"| ResourceAllocation["RayResourcePool"]
    end

    RayPPOTrainer --> |"Orchestrate"| Training["Training Process"]
```

Sources: [verl/trainer/config/ppo_trainer.yaml:1-160](), [verl/trainer/config/ppo_megatron_trainer.yaml:1-149](), [examples/ppo_trainer/run_deepseek7b_llm.sh:1-41]()

## Main Configuration Sections

The configuration is organized into several key sections, each controlling different aspects of the training pipeline:

TinyZero Configuration Structure

```mermaid
flowchart TD
    Config["Configuration"] --> Data["data: Dataset settings"]
    Config --> ActorRolloutRef["actor_rollout_ref: Actor, rollout\nand reference policy settings"]
    Config --> Critic["critic: Value function\nmodel settings"]
    Config --> RewardModel["reward_model: Reward model\nsettings"]
    Config --> Algorithm["algorithm: PPO algorithm\nparameters"]
    Config --> Trainer["trainer: Training process\ncontrol"]

    Data --> |"Used by"| RLHFDataset["RLHFDataset class"]
    Data --> |"Used by"| DataLoader["DataLoader initialization"]

    ActorRolloutRef --> ActorConfig["actor: Policy model config"]
    ActorRolloutRef --> RolloutConfig["rollout: Generation settings"]
    ActorRolloutRef --> RefConfig["ref: Reference model config"]
    
    ActorConfig --> |"Used by"| ActorWorker["ActorRolloutRefWorker"]
    RolloutConfig --> |"Used by"| vLLMRollout["vLLM Rollout Engine"]
    RefConfig --> |"Used by"| RefPolicyWorker["Reference Policy Worker"]

    Critic --> |"Used by"| CriticWorker["CriticWorker"]
    RewardModel --> |"Used by"| RewardModelWorker["RewardModelWorker"]
    Algorithm --> |"Used by"| RayPPOTrainer["RayPPOTrainer"]
    Trainer --> |"Used by"| RayPPOTrainer
```

Sources: [verl/trainer/config/ppo_trainer.yaml:1-160](), [verl/trainer/config/ppo_megatron_trainer.yaml:1-149](), [docs/examples/config.rst:1-332]()

## Configuration Files

TinyZero includes three primary configuration files:

1. **FSDP Configuration**: `ppo_trainer.yaml` - For Fully Sharded Data Parallelism backend
2. **Megatron Configuration**: `ppo_megatron_trainer.yaml` - For Megatron-LM backend with tensor/pipeline parallelism
3. **Split Placement Configuration**: `ppo_trainer_split.yaml` - For FSDP with custom resource allocation

### Loading and Overriding Configuration

The configuration is loaded using Hydra and OmegaConf and can be overridden via command-line arguments. This pattern is commonly used in training scripts:

```python
# Example of loading and overriding configuration
from omegaconf import OmegaConf

# Load base configuration
config = OmegaConf.load("verl/trainer/config/ppo_trainer.yaml")

# Override with CLI arguments
config = OmegaConf.merge(config, OmegaConf.from_cli())
```

A common pattern for overriding configuration values in shell scripts:

```bash
python -m verl.trainer.main_ppo \
    data.train_files=~/data/gsm8k/train.parquet \
    data.val_files=~/data/gsm8k/test.parquet \
    data.train_batch_size=1024 \
    data.val_batch_size=1312 \
    data.max_prompt_length=512 \
    data.max_response_length=512 \
    actor_rollout_ref.model.path=deepseek-ai/deepseek-llm-7b-chat \
    actor_rollout_ref.actor.optim.lr=1e-6 \
    critic.optim.lr=1e-5 \
    critic.model.path=deepseek-ai/deepseek-llm-7b-chat \
    algorithm.kl_ctrl.kl_coef=0.001 \
    trainer.project_name=verl_example_gsm8k \
    trainer.experiment_name=deepseek_llm_7b_function_rm
```

Sources: [examples/ppo_trainer/run_deepseek7b_llm.sh:1-41](), [examples/split_placement/run_deepseek7b_llm.sh:1-39](), [examples/split_placement/config/ppo_trainer_split.yaml:1-134]()

## Configuration Sections in Detail

### Data Configuration

Controls dataset loading, preprocessing, and batching:

| Parameter | Description |
|-----------|-------------|
| `tokenizer` | Optional custom tokenizer path |
| `train_files` | Path to training data (Parquet format) |
| `val_files` | Path to validation data (Parquet format) |
| `prompt_key` | Field name for prompts in the dataset (default: "prompt") |
| `max_prompt_length` | Maximum length for input prompts |
| `max_response_length` | Maximum length for generated responses |
| `train_batch_size` | Batch size for training |
| `val_batch_size` | Batch size for validation |
| `return_raw_input_ids` | Whether to return raw input IDs without applying chat templates |
| `return_raw_chat` | Whether to return raw chat format |
| `truncation` | Truncation strategy for inputs exceeding max length |

Sources: [verl/trainer/config/ppo_trainer.yaml:1-11](), [verl/trainer/config/ppo_megatron_trainer.yaml:1-11](), [docs/examples/config.rst:9-54](), [docs/preparation/prepare_data.rst:1-85]()

### Actor/Rollout/Reference Policy Configuration

Controls the policy model, generation process, and reference policy:

#### Actor/Rollout/Reference Configuration

The `actor_rollout_ref` section contains shared model configuration and specific settings for the actor (policy), rollout (generation), and reference (KL baseline) components:

**Common Model Configuration**:

| Parameter | Description |
|-----------|-------------|
| `hybrid_engine` | Whether to use hybrid engine (currently only supports true) |
| `model.path` | Huggingface model path (local or remote) |
| `model.external_lib` | Additional Python packages to import |
| `model.override_config` | Override model's original configurations |
| `model.enable_gradient_checkpointing` | Whether to enable gradient checkpointing |

**Actor Configuration**:

| Parameter | Description |
|-----------|-------------|
| `strategy` | Training strategy (fsdp or megatron) |
| `ppo_mini_batch_size` | Size of minibatches for PPO updates |
| `ppo_micro_batch_size` | Size of microbatches for forward passes |
| `grad_clip` | Gradient clipping value |
| `clip_ratio` | PPO clipping ratio |
| `entropy_coeff` | Entropy coefficient for PPO loss |
| `ppo_epochs` | Number of epochs for PPO updates on sampled data |
| `shuffle` | Whether to shuffle data for multiple epochs |
| `optim.lr` | Learning rate |
| `optim.lr_warmup_steps_ratio` | Ratio of warmup steps to total steps |
| `fsdp_config` | FSDP-specific configuration (for FSDP backend) |
| `megatron` | Megatron-specific configuration (for Megatron backend) |

**Rollout Configuration**:

| Parameter | Description |
|-----------|-------------|
| `name` | Rollout engine name (vllm or hf) |
| `temperature` | Sampling temperature |
| `top_k` | Top-k sampling parameter |
| `top_p` | Top-p (nucleus) sampling parameter |
| `response_length` | Maximum response length |
| `dtype` | Model parameter type (should align with actor) |
| `tensor_model_parallel_size` | Tensor parallelism size for vLLM |
| `gpu_memory_utilization` | GPU memory allocation for KV cache |
| `ignore_eos` | Whether to ignore EOS token during generation |
| `enforce_eager` | Whether to disable CUDAGraph in vLLM |
| `free_cache_engine` | Whether to free cache engine after generation |
| `load_format` | Weight loader format (dummy_dtensor, dummy_hf, dummy_megatron) |
| `log_prob_micro_batch_size` | Batch size for log probability calculation |
| `do_sample` | Whether to use sampling (false for greedy decoding) |

**Reference Model Configuration**:

| Parameter | Description |
|-----------|-------------|
| `fsdp_config` | FSDP configuration for reference model |
| `param_offload` | Whether to offload parameters to CPU |
| `log_prob_micro_batch_size` | Batch size for reference log probability calculation |
| `megatron` | Megatron-specific configuration (for Megatron backend) |

Sources: [verl/trainer/config/ppo_trainer.yaml:13-77](), [verl/trainer/config/ppo_megatron_trainer.yaml:13-77](), [docs/examples/config.rst:56-242](), [verl/workers/rollout/vllm_rollout/vllm_rollout.py:57-101]()

### Critic Configuration

Controls the value function model:

| Parameter | Description |
|-----------|-------------|
| `strategy` | Training strategy (fsdp or megatron) |
| `optim.lr` | Learning rate for critic |
| `optim.lr_warmup_steps_ratio` | Ratio of warmup steps to total steps |
| `optim.clip_grad` | Gradient clipping value (for Megatron) |
| `model.path` | Path to model weights |
| `model.tokenizer_path` | Path to tokenizer (defaults to actor model path) |
| `model.override_config` | Override model's original configurations |
| `model.enable_gradient_checkpointing` | Whether to enable gradient checkpointing |
| `model.fsdp_config` | FSDP-specific configuration (for FSDP backend) |
| `megatron` | Megatron-specific configuration (for Megatron backend) |
| `ppo_mini_batch_size` | Size of minibatches for PPO updates |
| `ppo_micro_batch_size` | Size of microbatches for forward passes |
| `ppo_epochs` | Number of epochs for PPO updates on sampled data |
| `shuffle` | Whether to shuffle data for multiple epochs |
| `grad_clip` | Gradient clipping value (for FSDP) |
| `cliprange_value` | Value clipping range for critic loss |

Sources: [verl/trainer/config/ppo_trainer.yaml:72-99](), [verl/trainer/config/ppo_megatron_trainer.yaml:78-107](), [docs/examples/config.rst:244-248]()

### Reward Model Configuration

Controls the reward model for evaluating generated responses:

| Parameter | Description |
|-----------|-------------|
| `enable` | Whether to use a reward model |
| `strategy` | Training strategy for reward model (fsdp or megatron) |
| `model.input_tokenizer` | Tokenizer for reward model input |
| `model.path` | Path to reward model weights |
| `model.external_lib` | Additional Python packages to import |
| `model.fsdp_config` | FSDP-specific configuration (for FSDP backend) |
| `megatron` | Megatron-specific configuration (for Megatron backend) |
| `load_weight` | Whether to load weights (for Megatron) |
| `param_offload` | Whether to offload parameters to CPU |
| `micro_batch_size` | Batch size for reward calculation |
| `max_length` | Maximum sequence length for reward model |

Sources: [verl/trainer/config/ppo_trainer.yaml:100-111](), [verl/trainer/config/ppo_megatron_trainer.yaml:109-125](), [docs/examples/config.rst:250-280](), [docs/preparation/reward_function.rst:1-39]()

### Algorithm Configuration

Controls PPO algorithm parameters:

| Parameter | Description |
|-----------|-------------|
| `gamma` | Discount factor |
| `lam` | GAE lambda parameter |
| `adv_estimator` | Advantage estimation method (currently only supports gae) |
| `kl_penalty` | KL divergence penalty type (kl, abs, mse, or full) |
| `kl_ctrl.type` | KL control type (fixed or adaptive) |
| `kl_ctrl.kl_coef` | KL coefficient |

Sources: [verl/trainer/config/ppo_trainer.yaml:113-120](), [verl/trainer/config/ppo_megatron_trainer.yaml:127-134](), [docs/examples/config.rst:282-302]()

### Trainer Configuration

Controls the overall training process:

| Parameter | Description |
|-----------|-------------|
| `total_epochs` | Number of training epochs |
| `total_training_steps` | Optional override for total training steps |
| `project_name` | Project name for logging |
| `experiment_name` | Experiment name for logging |
| `logger` | List of loggers to use (console, wandb, mlflow) |
| `nnodes` | Number of nodes for distributed training |
| `n_gpus_per_node` | Number of GPUs per node |
| `save_freq` | Frequency of model checkpoint saving (-1 to disable) |
| `test_freq` | Frequency of model validation |
| `critic_warmup` | Number of warmup iterations for critic |
| `default_hdfs_dir` | HDFS path for checkpoint storage |
| `default_local_dir` | Local path for checkpoint storage |

Sources: [verl/trainer/config/ppo_trainer.yaml:122-133](), [verl/trainer/config/ppo_megatron_trainer.yaml:136-148](), [docs/examples/config.rst:303-331]()

## Configuration Value References

The configuration system supports referencing other configuration values using the `${section.key}` syntax. This allows for maintaining consistency across related parameters:

```yaml
# Example of configuration references
data:
  max_prompt_length: 512
  max_response_length: 512

actor_rollout_ref:
  rollout:
    prompt_length: ${data.max_prompt_length}
    response_length: ${data.max_response_length}
```

Another example of configuration references for model paths and experiment naming:

```yaml
actor_rollout_ref:
  model:
    path: ~/models/deepseek-llm-7b-chat
    external_lib: null

critic:
  model:
    path: ~/models/deepseek-llm-7b-chat
    tokenizer_path: ${actor_rollout_ref.model.path}
    external_lib: ${actor_rollout_ref.model.external_lib}

trainer:
  project_name: verl_examples
  experiment_name: gsm8k
  default_local_dir: checkpoints/${trainer.project_name}/${trainer.experiment_name}
```

Sources: [verl/trainer/config/ppo_trainer.yaml:54-58](), [verl/trainer/config/ppo_trainer.yaml:81-83](), [verl/trainer/config/ppo_trainer.yaml:133]()

## Configuration Usage in Code

Configuration Integration with TinyZero Components

```mermaid
classDiagram
    class "RayPPOTrainer" {
        -config: DictConfig
        -tokenizer
        -reward_fn
        -val_reward_fn
        -kl_ctrl
        -train_dataset
        -val_dataset
        +__init__(config, tokenizer, role_worker_mapping, resource_pool_manager)
        +_create_dataloader()
        +init_workers()
        +fit()
    }

    class "RayResourcePool" {
        -resource_spec: dict
        -name: str
        -ray_remote_config: dict
        +get_resources()
        +create_actor()
    }

    class "RayWorkerGroup" {
        -worker_cls
        -resource_pool
        -num_workers
        -worker_options
        +create_workers()
        +execute_on_all_workers()
    }

    class "ActorRolloutRefWorker" {
        -actor_model
        -ref_model
        -rollout_engine
        -config
        +compute_action()
        +compute_ref_log_probs()
        +generate_sequences()
    }

    class "CriticWorker" {
        -critic_model
        -config
        +compute_values()
        +update_critic()
    }

    class "RewardManager" {
        -reward_model_worker
        -reward_fn_dict
        -tokenizer
        +__call__(data_proto)
        +compute_score_fn()
    }

    RayPPOTrainer --> RayResourcePool: "creates via\nResourcePoolManager"
    RayPPOTrainer --> RayWorkerGroup: "creates for\neach worker type"
    RayWorkerGroup --> ActorRolloutRefWorker: "manages"
    RayWorkerGroup --> CriticWorker: "manages"
    RayPPOTrainer --> RewardManager: "uses for\nreward computation"
```

Sources: [verl/trainer/ppo/ray_trainer.py:291-341](), [verl/trainer/ppo/ray_trainer.py:342-377](), [verl/trainer/ppo/ray_trainer.py:444-515](), [docs/preparation/reward_function.rst:11-34]()

## Runtime Configuration Injection

The trainer also injects some configuration values at runtime. For example, it calculates the total number of training steps and injects it into the optimizer configuration:

```python
# Example of runtime configuration modification
total_training_steps = len(self.train_dataloader) * self.config.trainer.total_epochs
if self.config.trainer.total_training_steps is not None:
    total_training_steps = self.config.trainer.total_training_steps

self.total_training_steps = total_training_steps
print(f'Total training steps: {self.total_training_steps}')

OmegaConf.set_struct(self.config, True)
with open_dict(self.config):
    self.config.actor_rollout_ref.actor.optim.total_training_steps = total_training_steps
    self.config.critic.optim.total_training_steps = total_training_steps
```

Configuration Flow in Training Process

```mermaid
sequenceDiagram
    participant Script as "Training Script"
    participant Hydra as "Hydra/OmegaConf"
    participant Trainer as "RayPPOTrainer"
    participant Workers as "Worker Initialization"
    participant Training as "Training Loop"
    
    Script->>Hydra: Load base config
    Script->>Hydra: Apply CLI overrides
    Script->>Trainer: Initialize with config
    Trainer->>Trainer: Calculate derived values
    Trainer->>Hydra: Inject runtime values
    Note over Trainer,Hydra: Sets total_training_steps
    Trainer->>Workers: Initialize with config sections
    Note over Trainer,Workers: Each worker gets relevant config
    Trainer->>Training: Begin training with config
    Training->>Training: Use config for algorithm parameters
```

Sources: [verl/trainer/ppo/ray_trainer.py:379-390](), [examples/ppo_trainer/run_deepseek7b_llm.sh:1-41]()

## Configuration for Different Backends

TinyZero supports two primary distributed training backends, each with its own configuration file:

Backend-Specific Configuration Components

```mermaid
flowchart TD
    subgraph "Training Backends"
        FSDP["FSDP Backend\n(ppo_trainer.yaml)"]
        Megatron["Megatron-LM Backend\n(ppo_megatron_trainer.yaml)"]
    end
    
    subgraph "FSDP Configuration"
        FSDPConfig["fsdp_config"]
        FSDPConfig --> WrapPolicy["wrap_policy:\nControls sharding granularity"]
        FSDPConfig --> ParamOffload["param_offload:\nOffload parameters to CPU"]
        FSDPConfig --> GradOffload["grad_offload:\nOffload gradients to CPU"]
        FSDPConfig --> OptimizerOffload["optimizer_offload:\nOffload optimizer states"]
    end
    
    subgraph "Megatron Configuration"
        MegatronConfig["megatron"]
        MegatronConfig --> TP["tensor_model_parallel_size:\nTensor parallelism"]
        MegatronConfig --> PP["pipeline_model_parallel_size:\nPipeline parallelism"]
        MegatronConfig --> SP["sequence_parallel:\nSequence parallelism"]
        MegatronConfig --> VPP["num_layers_per_virtual_pipeline_stage:\nVirtual pipeline stages"]
        MegatronConfig --> Seed["seed:\nRandom seed"]
    end
    
    FSDP --> FSDPConfig
    Megatron --> MegatronConfig
```

### FSDP (Fully Sharded Data Parallelism)

The FSDP backend uses PyTorch's Fully Sharded Data Parallelism for efficient distributed training. Key configuration parameters include:

- `fsdp_config.wrap_policy.min_num_params`: Minimum number of parameters for a module to be wrapped
- `fsdp_config.param_offload`: Whether to offload parameters to CPU
- `fsdp_config.grad_offload`: Whether to offload gradients to CPU
- `fsdp_config.optimizer_offload`: Whether to offload optimizer states to CPU

### Megatron-LM

The Megatron backend implements multiple parallelism strategies. Key configuration parameters include:

- `megatron.tensor_model_parallel_size`: Size of tensor parallelism
- `megatron.pipeline_model_parallel_size`: Size of pipeline parallelism
- `megatron.sequence_parallel`: Whether to use sequence parallelism
- `megatron.num_layers_per_virtual_pipeline_stage`: Layers per virtual pipeline stage
- `megatron.seed`: Random seed for initialization

Sources: [verl/trainer/config/ppo_trainer.yaml:33-42](), [verl/trainer/config/ppo_megatron_trainer.yaml:35-41](), [verl/trainer/config/ppo_megatron_trainer.yaml:93-98]()

## Example Configuration Usage

Here's an example of how to run training with configuration overrides for a GSM8k training task:

```bash
python -m verl.trainer.main_ppo \
    data.train_files=~/data/rlhf/gsm8k/train.parquet \
    data.val_files=~/data/rlhf/gsm8k/test.parquet \
    data.train_batch_size=1024 \
    data.val_batch_size=1312 \
    data.max_prompt_length=512 \
    data.max_response_length=512 \
    actor_rollout_ref.model.path=~/models/deepseek-llm-7b-chat \
    actor_rollout_ref.actor.optim.lr=1e-6 \
    critic.optim.lr=1e-5 \
    critic.model.path=~/models/deepseek-llm-7b-chat \
    algorithm.kl_ctrl.kl_coef=0.001 \
    trainer.logger=['console','wandb'] \
    trainer.project_name='verl_example_gsm8k' \
    trainer.experiment_name='deepseek_llm_7b_function_rm' \
    trainer.total_epochs=15
```

Sources: [docs/examples/gsm8k_example.rst:126-165](), [examples/split_placement/run_deepseek7b_llm.sh:1-39]()

---

# Page: PPO Configuration

# PPO Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/config.rst](docs/examples/config.rst)
- [docs/examples/gsm8k_example.rst](docs/examples/gsm8k_example.rst)
- [docs/preparation/prepare_data.rst](docs/preparation/prepare_data.rst)
- [docs/preparation/reward_function.rst](docs/preparation/reward_function.rst)
- [examples/split_placement/config/ppo_trainer_split.yaml](examples/split_placement/config/ppo_trainer_split.yaml)
- [examples/split_placement/run_deepseek7b_llm.sh](examples/split_placement/run_deepseek7b_llm.sh)
- [verl/trainer/config/ppo_megatron_trainer.yaml](verl/trainer/config/ppo_megatron_trainer.yaml)
- [verl/workers/rollout/vllm_rollout/vllm_rollout.py](verl/workers/rollout/vllm_rollout/vllm_rollout.py)

</details>



This page details the PPO trainer configuration options and YAML structure used in TinyZero. The configuration system uses Hydra framework to manage complex training setups with support for both FSDP and Megatron-LM backends.

For information about training scripts that use these configurations, see [Training Scripts](#6.2). For the core PPO training implementation, see [Main PPO Entry Point](#3.1).

## Configuration Structure Overview

The PPO configuration is organized into six main sections that control different aspects of the training pipeline:

```mermaid
graph TB
    subgraph "ppo_trainer.yaml"
        Data[data<br/>Data Loading & Processing]
        ActorRolloutRef[actor_rollout_ref<br/>Policy Components]
        Critic[critic<br/>Value Function]
        RewardModel[reward_model<br/>Reward Scoring]
        Algorithm[algorithm<br/>PPO Hyperparameters]
        Trainer[trainer<br/>Training Orchestration]
    end
    
    subgraph "Code Implementation"
        MainPPO[verl.trainer.main_ppo]
        RayPPOTrainer[RayPPOTrainer]
        ActorRolloutRefWorker[ActorRolloutRefWorker]
        CriticWorker[CriticWorker]
        RewardModelWorker[RewardModelWorker]
        RewardManager[RewardManager]
    end
    
    Data --> MainPPO
    ActorRolloutRef --> ActorRolloutRefWorker
    Critic --> CriticWorker
    RewardModel --> RewardModelWorker
    Algorithm --> RayPPOTrainer
    Trainer --> RayPPOTrainer
    RewardModel --> RewardManager
```

Sources: [docs/examples/config.rst:1-332](), [verl/trainer/config/ppo_megatron_trainer.yaml:1-149]()

## Data Configuration

The `data` section configures dataset loading, tokenization, and batch processing:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `tokenizer` | str/null | Tokenizer path (uses model path if null) | null |
| `train_files` | str/list | Training parquet files | required |
| `val_files` | str/list | Validation parquet files | required |
| `prompt_key` | str | Dataset field containing prompts | "prompt" |
| `max_prompt_length` | int | Maximum prompt token length | 512 |
| `max_response_length` | int | Maximum response token length | 512 |
| `train_batch_size` | int | Training batch size | 1024 |
| `val_batch_size` | int | Validation batch size | 1312 |
| `return_raw_input_ids` | bool | Return tokenized input without chat template | false |
| `return_raw_chat` | bool | Return raw chat format | false |

Example configuration:
```yaml
data:
  tokenizer: null
  train_files: ~/data/rlhf/gsm8k/train.parquet
  val_files: ~/data/rlhf/gsm8k/test.parquet
  prompt_key: prompt
  max_prompt_length: 512
  max_response_length: 512
  train_batch_size: 1024
  val_batch_size: 1312
  return_raw_input_ids: false
  return_raw_chat: false
```

Sources: [docs/examples/config.rst:12-54](), [verl/trainer/config/ppo_megatron_trainer.yaml:1-11]()

## Actor, Rollout, and Reference Configuration

The `actor_rollout_ref` section configures the three core policy components in PPO training:

```mermaid
graph LR
    subgraph "actor_rollout_ref Configuration"
        Model[model<br/>Base Model Config]
        Actor[actor<br/>Policy Training]
        Rollout[rollout<br/>Sequence Generation]
        Ref[ref<br/>Reference Policy]
    end
    
    subgraph "Worker Implementation"
        ActorRolloutRefWorker[ActorRolloutRefWorker]
        FSDPActor[FSDPActor]
        vLLMRollout[vLLMRollout]
        RefModel[Reference Model]
    end
    
    Model --> ActorRolloutRefWorker
    Actor --> FSDPActor
    Rollout --> vLLMRollout
    Ref --> RefModel
```

### Model Configuration

Common settings for all policy components:

| Parameter | Description |
|-----------|-------------|
| `path` | HuggingFace model path or local directory |
| `external_lib` | Additional Python packages to import |
| `override_config` | Model configuration overrides |
| `enable_gradient_checkpointing` | Enable gradient checkpointing for memory efficiency |

### Actor Configuration

PPO policy training parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `strategy` | Backend strategy (fsdp/megatron) | "fsdp" |
| `ppo_mini_batch_size` | Mini-batch size for PPO updates | 256 |
| `ppo_micro_batch_size` | Micro-batch size for gradient accumulation | 64 |
| `grad_clip` | Gradient clipping threshold | 1.0 |
| `clip_ratio` | PPO clipping ratio | 0.2 |
| `entropy_coeff` | Entropy coefficient for exploration | 0.001 |
| `ppo_epochs` | Number of PPO epochs per iteration | 1 |
| `shuffle` | Shuffle data between epochs | true |

### Rollout Configuration

Sequence generation parameters using vLLM:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `name` | Rollout engine (vllm/hf) | "vllm" |
| `temperature` | Sampling temperature | 1.0 |
| `top_k` | Top-k sampling (-1 for vllm) | -1 |
| `top_p` | Top-p sampling | 1.0 |
| `response_length` | Maximum response length | `${data.max_response_length}` |
| `tensor_model_parallel_size` | vLLM tensor parallelism | 2 |
| `gpu_memory_utilization` | GPU memory fraction for vLLM | 0.5 |
| `ignore_eos` | Continue after EOS token | false |
| `enforce_eager` | Disable CUDA graph optimization | true |
| `free_cache_engine` | Free KV cache after generation | true |
| `load_format` | Weight loader format | "dummy_dtensor" |

Sources: [docs/examples/config.rst:59-242](), [verl/trainer/config/ppo_megatron_trainer.yaml:13-77]()

## Critic Configuration

The `critic` section configures the value function model:

| Parameter | Description |
|-----------|-------------|
| `strategy` | Backend strategy (fsdp/megatron) |
| `model.path` | Critic model path |
| `model.tokenizer_path` | Tokenizer path (usually same as actor) |
| `optim.lr` | Learning rate |
| `optim.clip_grad` | Gradient clipping |
| `ppo_mini_batch_size` | Mini-batch size |
| `ppo_micro_batch_size` | Micro-batch size |
| `cliprange_value` | Value function clipping range |

Example configuration:
```yaml
critic:
  strategy: fsdp
  optim:
    lr: 1e-5
    clip_grad: 1.0
  model:
    path: ~/models/deepseek-llm-7b-chat
    tokenizer_path: ${actor_rollout_ref.model.path}
  ppo_mini_batch_size: ${actor_rollout_ref.actor.ppo_mini_batch_size}
  ppo_micro_batch_size: 64
  cliprange_value: 0.5
```

Sources: [docs/examples/config.rst:244-247](), [verl/trainer/config/ppo_megatron_trainer.yaml:78-108]()

## Reward Model Configuration

The `reward_model` section configures optional reward model scoring:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `enable` | Enable reward model scoring | false |
| `model.path` | Reward model path | - |
| `model.input_tokenizer` | Input tokenizer for different chat templates | - |
| `micro_batch_size` | Micro-batch size for reward computation | 64 |
| `max_length` | Maximum sequence length | null |

When `enable: false`, the system uses only rule-based reward functions defined in the `RewardManager`.

Sources: [docs/examples/config.rst:249-281](), [verl/trainer/config/ppo_megatron_trainer.yaml:109-125]()

## Algorithm Configuration

The `algorithm` section configures PPO-specific hyperparameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `gamma` | Discount factor | 1.0 |
| `lam` | GAE lambda parameter | 1.0 |
| `adv_estimator` | Advantage estimator (gae) | "gae" |
| `kl_penalty` | KL divergence computation method | "kl" |
| `kl_ctrl.type` | KL control type (fixed/adaptive) | "fixed" |
| `kl_ctrl.kl_coef` | KL coefficient | 0.005 |

Example configuration:
```yaml
algorithm:
  gamma: 1.0
  lam: 1.0
  adv_estimator: gae
  kl_penalty: kl
  kl_ctrl:
    type: fixed
    kl_coef: 0.005
```

Sources: [docs/examples/config.rst:284-301](), [verl/trainer/config/ppo_megatron_trainer.yaml:127-134]()

## Trainer Configuration

The `trainer` section configures training orchestration and logging:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `total_epochs` | Number of training epochs | 30 |
| `project_name` | Project name for logging | "verl_examples" |
| `experiment_name` | Experiment name | "gsm8k" |
| `logger` | Logging backends | ["console", "wandb"] |
| `nnodes` | Number of training nodes | 1 |
| `n_gpus_per_node` | GPUs per node | 8 |
| `save_freq` | Checkpoint save frequency | -1 |
| `test_freq` | Validation frequency | 2 |
| `critic_warmup` | Critic warmup iterations | 0 |
| `default_hdfs_dir` | HDFS checkpoint directory | - |
| `default_local_dir` | Local checkpoint directory | - |

Sources: [docs/examples/config.rst:303-332](), [verl/trainer/config/ppo_megatron_trainer.yaml:136-149]()

## Backend-Specific Configurations

The configuration system supports two distributed training backends:

### FSDP Backend Configuration

FSDP-specific settings are defined in `fsdp_config` sections:

| Parameter | Description |
|-----------|-------------|
| `wrap_policy.min_num_params` | Minimum parameters for FSDP wrapping |
| `param_offload` | Offload parameters to CPU |
| `grad_offload` | Offload gradients to CPU |
| `optimizer_offload` | Offload optimizer states to CPU |

### Megatron Backend Configuration

Megatron-specific settings are defined in `megatron` sections:

| Parameter | Description |
|-----------|-------------|
| `tensor_model_parallel_size` | Tensor parallelism size |
| `pipeline_model_parallel_size` | Pipeline parallelism size |
| `sequence_parallel` | Enable sequence parallelism |
| `seed` | Random seed |

Sources: [verl/trainer/config/ppo_megatron_trainer.yaml:35-48](), [examples/split_placement/config/ppo_trainer_split.yaml:35-47]()

## Configuration Workflow

The configuration system integrates with the training workflow through Hydra:

```mermaid
graph TB
    subgraph "Configuration Loading"
        ConfigFile[ppo_trainer.yaml]
        HydraFramework[Hydra Framework]
        CLIOverrides[Command Line Overrides]
    end
    
    subgraph "Training Components"
        MainPPO[verl.trainer.main_ppo]
        RayPPOTrainer[RayPPOTrainer]
        WorkerGroups[Worker Groups]
        RewardManager[RewardManager]
    end
    
    subgraph "Runtime Systems"
        RayCluster[Ray Cluster]
        FSDPWorkers[FSDP Workers]
        MegatronWorkers[Megatron Workers]
        vLLMEngines[vLLM Engines]
    end
    
    ConfigFile --> HydraFramework
    CLIOverrides --> HydraFramework
    HydraFramework --> MainPPO
    MainPPO --> RayPPOTrainer
    RayPPOTrainer --> WorkerGroups
    RayPPOTrainer --> RewardManager
    WorkerGroups --> RayCluster
    RayCluster --> FSDPWorkers
    RayCluster --> MegatronWorkers
    RayCluster --> vLLMEngines
```

The configuration is passed through the training pipeline, with each component extracting relevant settings for initialization and runtime behavior.

Sources: [docs/examples/gsm8k_example.rst:129-165](), [examples/split_placement/run_deepseek7b_llm.sh:3-38]()

---

# Page: Training Scripts

# Training Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile.ngc.vllm](docker/Dockerfile.ngc.vllm)
- [docker/Dockerfile.vemlp.vllm.te](docker/Dockerfile.vemlp.vllm.te)
- [examples/ppo_trainer/run_deepseek7b_llm.sh](examples/ppo_trainer/run_deepseek7b_llm.sh)
- [examples/ppo_trainer/run_deepseek_megatron.sh](examples/ppo_trainer/run_deepseek_megatron.sh)
- [examples/ppo_trainer/run_gemma.sh](examples/ppo_trainer/run_gemma.sh)
- [examples/ppo_trainer/run_qwen2-7b.sh](examples/ppo_trainer/run_qwen2-7b.sh)

</details>



This document covers the shell scripts used to launch PPO training with different models and configurations in TinyZero. These scripts serve as the primary entry points for initiating training runs and provide a convenient way to configure complex training setups through command-line parameter overrides.

For detailed information about the configuration parameters themselves, see [PPO Configuration](#6.1). For complete end-to-end training workflows, see [Training Workflows](#7).

## Script Structure and Purpose

Training scripts in TinyZero are bash scripts that invoke the main PPO trainer with specific configuration overrides. They abstract the complexity of configuring distributed training, model parameters, and hyperparameters into reusable, version-controlled scripts.

## Script Architecture

```mermaid
graph TB
    subgraph "Training Script Layer"
        RunScript["run_*.sh<br/>Training Scripts"]
        EnvVars["Environment Variables<br/>HOME, N_GPUS"]
        DataPaths["Data Path Variables<br/>gsm8k_train_path, math_train_path"]
    end
    
    subgraph "Main PPO Invocation"
        MainPPO["python3 -m verl.trainer.main_ppo"]
        ConfigOverrides["Configuration Overrides<br/>data.*, actor_rollout_ref.*, critic.*"]
        HydraConfig["Hydra Configuration System<br/>--config-path, --config-name"]
    end
    
    subgraph "Configuration Categories"
        DataConfig["data.train_files<br/>data.val_files<br/>data.train_batch_size"]
        ActorConfig["actor_rollout_ref.model.path<br/>actor_rollout_ref.actor.optim.lr<br/>actor_rollout_ref.rollout.name"]
        CriticConfig["critic.model.path<br/>critic.optim.lr<br/>critic.ppo_micro_batch_size"]
        TrainerConfig["trainer.n_gpus_per_node<br/>trainer.logger<br/>trainer.project_name"]
    end
    
    subgraph "Training Backends"
        FSDP["FSDP Backend<br/>Default Configuration"]
        Megatron["Megatron Backend<br/>ppo_megatron_trainer.yaml"]
        vLLM["vLLM Rollout Engine<br/>rollout.name=vllm"]
    end
    
    RunScript --> MainPPO
    EnvVars --> DataPaths
    DataPaths --> MainPPO
    MainPPO --> ConfigOverrides
    MainPPO --> HydraConfig
    
    ConfigOverrides --> DataConfig
    ConfigOverrides --> ActorConfig
    ConfigOverrides --> CriticConfig
    ConfigOverrides --> TrainerConfig
    
    HydraConfig --> FSDP
    HydraConfig --> Megatron
    ActorConfig --> vLLM
```

**Sources:** [examples/ppo_trainer/run_gemma.sh:1-42](), [examples/ppo_trainer/run_deepseek_megatron.sh:1-33](), [examples/ppo_trainer/run_qwen2-7b.sh:1-50]()

## Common Script Patterns

All training scripts follow a consistent structure with these key components:

### Basic Script Template

```bash
set -x

python3 -m verl.trainer.main_ppo \
    data.train_files=$HOME/data/dataset/train.parquet \
    data.val_files=$HOME/data/dataset/test.parquet \
    data.train_batch_size=1024 \
    actor_rollout_ref.model.path=model/path \
    critic.model.path=model/path \
    trainer.n_gpus_per_node=8 \
    trainer.logger=['console','wandb'] $@
```

### Parameter Categories

Training scripts configure parameters across these main categories:

| Category | Purpose | Example Parameters |
|----------|---------|-------------------|
| `data.*` | Dataset configuration | `train_files`, `val_files`, `train_batch_size`, `max_prompt_length` |
| `actor_rollout_ref.*` | Actor and rollout configuration | `model.path`, `actor.optim.lr`, `rollout.name`, `rollout.tensor_model_parallel_size` |
| `critic.*` | Critic model configuration | `model.path`, `optim.lr`, `ppo_micro_batch_size` |
| `algorithm.*` | PPO algorithm parameters | `kl_ctrl.kl_coef` |
| `trainer.*` | Training orchestration | `n_gpus_per_node`, `logger`, `project_name`, `total_epochs` |

**Sources:** [examples/ppo_trainer/run_gemma.sh:3-41](), [examples/ppo_trainer/run_deepseek7b_llm.sh:3-40]()

## Script Types and Configurations

### FSDP Training Scripts

Standard scripts use the default FSDP backend for distributed training:

```bash
# Basic FSDP configuration
python3 -m verl.trainer.main_ppo \
    actor_rollout_ref.actor.fsdp_config.param_offload=False \
    actor_rollout_ref.actor.fsdp_config.grad_offload=False \
    actor_rollout_ref.ref.fsdp_config.param_offload=True \
    critic.model.fsdp_config.param_offload=False
```

### Megatron Training Scripts

Scripts using Megatron backend specify a different configuration file:

```bash
python3 -m verl.trainer.main_ppo --config-path=./config --config-name='ppo_megatron_trainer'
```

### Multi-Dataset Training

Scripts can combine multiple datasets using array syntax:

```bash
train_files="['$gsm8k_train_path', '$math_train_path']"
test_files="['$gsm8k_test_path', '$math_test_path']"

python3 -m verl.trainer.main_ppo \
    data.train_files="$train_files" \
    data.val_files="$test_files"
```

**Sources:** [examples/ppo_trainer/run_qwen2-7b.sh:3-9](), [examples/ppo_trainer/run_deepseek_megatron.sh:3]()

## Model-Specific Configuration Examples

### Gemma 2B Configuration

```bash
actor_rollout_ref.model.path=google/gemma-2-2b-it
actor_rollout_ref.actor.optim.lr=1e-6
actor_rollout_ref.actor.ppo_mini_batch_size=128
actor_rollout_ref.actor.ppo_micro_batch_size=4
actor_rollout_ref.rollout.tensor_model_parallel_size=2
trainer.n_gpus_per_node=2
```

### DeepSeek 7B Configuration

```bash
actor_rollout_ref.model.path=deepseek-ai/deepseek-llm-7b-chat
actor_rollout_ref.actor.optim.lr=1e-6
actor_rollout_ref.actor.ppo_mini_batch_size=256
actor_rollout_ref.actor.ppo_micro_batch_size=32
actor_rollout_ref.rollout.tensor_model_parallel_size=4
trainer.n_gpus_per_node=8
```

### Qwen2 7B Configuration

```bash
actor_rollout_ref.model.path=Qwen/Qwen2-7B-Instruct
actor_rollout_ref.actor.optim.lr=1e-6
actor_rollout_ref.actor.ppo_mini_batch_size=256
actor_rollout_ref.actor.ppo_micro_batch_size=16
actor_rollout_ref.rollout.tensor_model_parallel_size=2
trainer.n_gpus_per_node=8
```

**Sources:** [examples/ppo_trainer/run_gemma.sh:10-37](), [examples/ppo_trainer/run_deepseek7b_llm.sh:10-38](), [examples/ppo_trainer/run_qwen2-7b.sh:18-46]()

## Training Script Execution Flow

```mermaid
graph LR
    subgraph "Script Execution"
        ShellScript["run_*.sh<br/>Training Script"]
        SetupEnv["Environment Setup<br/>set -x, data paths"]
        BuildCmd["Build Command<br/>python3 -m verl.trainer.main_ppo"]
    end
    
    subgraph "Parameter Processing"
        HydraOverride["Hydra Configuration Override<br/>data.*, actor_rollout_ref.*, critic.*"]
        ConfigMerge["Configuration Merging<br/>Base YAML + Overrides"]
        Validation["Parameter Validation<br/>Type checking, constraints"]
    end
    
    subgraph "Training Initialization"
        RayInit["Ray Cluster Initialization<br/>trainer.n_gpus_per_node"]
        WorkerSpawn["Worker Group Spawn<br/>ActorRolloutRefWorker, CriticWorker"]
        ModelLoad["Model Loading<br/>actor_rollout_ref.model.path"]
    end
    
    subgraph "Training Loop"
        PPOLoop["PPO Training Loop<br/>RayPPOTrainer"]
        Logging["Experiment Logging<br/>wandb, console"]
        Checkpointing["Model Checkpointing<br/>trainer.save_freq"]
    end
    
    ShellScript --> SetupEnv
    SetupEnv --> BuildCmd
    BuildCmd --> HydraOverride
    HydraOverride --> ConfigMerge
    ConfigMerge --> Validation
    Validation --> RayInit
    RayInit --> WorkerSpawn
    WorkerSpawn --> ModelLoad
    ModelLoad --> PPOLoop
    PPOLoop --> Logging
    PPOLoop --> Checkpointing
```

**Sources:** [examples/ppo_trainer/run_gemma.sh:1-42](), [examples/ppo_trainer/run_deepseek_megatron.sh:1-33]()

## Key Configuration Parameters

### Data Configuration

- `data.train_files`: Path to training data parquet files
- `data.val_files`: Path to validation data parquet files  
- `data.train_batch_size`: Training batch size
- `data.val_batch_size`: Validation batch size
- `data.max_prompt_length`: Maximum input prompt length
- `data.max_response_length`: Maximum response length

### Actor Configuration

- `actor_rollout_ref.model.path`: HuggingFace model path
- `actor_rollout_ref.actor.optim.lr`: Actor learning rate
- `actor_rollout_ref.actor.ppo_mini_batch_size`: PPO mini batch size
- `actor_rollout_ref.actor.ppo_micro_batch_size`: PPO micro batch size
- `actor_rollout_ref.rollout.name`: Rollout engine (`vllm` or `hf`)
- `actor_rollout_ref.rollout.tensor_model_parallel_size`: Tensor parallelism degree

### Critic Configuration

- `critic.model.path`: Critic model path
- `critic.optim.lr`: Critic learning rate
- `critic.ppo_micro_batch_size`: Critic micro batch size

### Training Configuration

- `trainer.n_gpus_per_node`: Number of GPUs per node
- `trainer.nnodes`: Number of nodes
- `trainer.logger`: Logging backends (`console`, `wandb`)
- `trainer.project_name`: Experiment project name
- `trainer.total_epochs`: Total training epochs

**Sources:** [examples/ppo_trainer/run_gemma.sh:4-41](), [examples/ppo_trainer/run_qwen2-7b.sh:11-49]()

## Running Training Scripts

### Basic Execution

```bash
# Run with default parameters
bash examples/ppo_trainer/run_gemma.sh

# Run with additional overrides
bash examples/ppo_trainer/run_gemma.sh trainer.total_epochs=20
```

### Environment Prerequisites

Training scripts expect certain environment variables and data paths:

- `$HOME/data/gsm8k/train.parquet`: GSM8K training data
- `$HOME/data/gsm8k/test.parquet`: GSM8K test data
- `$HOME/data/math/train.parquet`: MATH training data (for multi-dataset scripts)

### Script Customization

Scripts can be customized by:

1. **Modifying parameter values**: Edit the script directly
2. **Adding command-line overrides**: Pass additional parameters as arguments
3. **Changing configuration files**: Use different `--config-name` for Megatron scripts
4. **Setting environment variables**: Override data paths and model paths

**Sources:** [examples/ppo_trainer/run_qwen2-7b.sh:3-9](), [examples/ppo_trainer/run_deepseek_megatron.sh:32]()

---

# Page: Training Workflows

# Training Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OLD_README.md](OLD_README.md)
- [README.md](README.md)
- [examples/data_preprocess/countdown.py](examples/data_preprocess/countdown.py)
- [examples/data_preprocess/gsm8k.py](examples/data_preprocess/gsm8k.py)
- [examples/sft/gsm8k/run_deepseek_6b7.sh](examples/sft/gsm8k/run_deepseek_6b7.sh)
- [examples/sft/gsm8k/run_gemma_2b.sh](examples/sft/gsm8k/run_gemma_2b.sh)
- [examples/sft/gsm8k/run_gemma_7b.sh](examples/sft/gsm8k/run_gemma_7b.sh)
- [scripts/train_tiny_zero.sh](scripts/train_tiny_zero.sh)
- [tests/verl/utils/dataset/test_rl_dataset.py](tests/verl/utils/dataset/test_rl_dataset.py)
- [tests/verl/utils/dataset/test_rm_dataset.py](tests/verl/utils/dataset/test_rm_dataset.py)
- [tests/verl/utils/dataset/test_sft_dataset.py](tests/verl/utils/dataset/test_sft_dataset.py)
- [verl/trainer/fsdp_sft_trainer.py](verl/trainer/fsdp_sft_trainer.py)
- [verl/utils/reward_score/countdown.py](verl/utils/reward_score/countdown.py)
- [verl/utils/reward_score/gsm8k.py](verl/utils/reward_score/gsm8k.py)

</details>



This page provides end-to-end examples of different training scenarios and use cases supported by TinyZero. It covers the complete workflows from data preparation through model training to evaluation, with detailed code mappings and execution steps.

For configuration details and parameter tuning, see [Configuration System](#6). For understanding the core training components, see [Core Training System](#3).

## Overview

TinyZero supports three primary training workflows, each designed for different use cases and model types:

| Workflow | Purpose | Key Components | Target Models |
|----------|---------|----------------|---------------|
| **TinyZero Countdown Demo** | RL training on countdown arithmetic tasks | PPO + vLLM rollout + rule-based rewards | Qwen2.5-0.5B to 3B |
| **GSM8k Training** | Mathematical reasoning with PPO | PPO + GSM8k dataset + answer extraction | Various LLMs |
| **SFT Training** | Supervised fine-tuning preparation | FSDP + standard SFT loss | Any HuggingFace model |

## Training Workflow Architecture

```mermaid
graph TB
    subgraph "Data Preparation Phase"
        RawData["Raw Dataset<br/>(HuggingFace/Custom)"]
        DataPrep["Data Preprocessing<br/>examples/data_preprocess/"]
        ParquetFiles["Parquet Files<br/>train.parquet, test.parquet"]
    end
    
    subgraph "Training Execution Phase"
        TrainScript["Training Script<br/>scripts/*.sh"]
        MainTrainer["Main Trainer<br/>verl.trainer.main_ppo<br/>verl.trainer.fsdp_sft_trainer"]
        ConfigSystem["Hydra Config<br/>config/*.yaml"]
    end
    
    subgraph "Distributed Training Phase"
        RayTrainer["RayPPOTrainer<br/>Distributed Orchestrator"]
        Workers["Worker Groups<br/>Actor/Critic/Rollout"]
        Backends["Training Backends<br/>FSDP/Megatron/vLLM"]
    end
    
    subgraph "Evaluation Phase"
        RewardFn["Reward Functions<br/>verl.utils.reward_score/"]
        Tracking["Experiment Tracking<br/>wandb/mlflow"]
        Checkpoints["Model Checkpoints<br/>Local/HDFS Storage"]
    end
    
    RawData --> DataPrep
    DataPrep --> ParquetFiles
    ParquetFiles --> TrainScript
    TrainScript --> MainTrainer
    ConfigSystem --> MainTrainer
    MainTrainer --> RayTrainer
    RayTrainer --> Workers
    Workers --> Backends
    Backends --> RewardFn
    RewardFn --> Tracking
    Tracking --> Checkpoints
```

Sources: [README.md:1-115](), [scripts/train_tiny_zero.sh:1-32](), [verl/trainer/fsdp_sft_trainer.py:1-370]()

## TinyZero Countdown Demo Workflow

The countdown demo represents the core TinyZero training workflow, implementing reinforcement learning for arithmetic reasoning tasks.

### Data Preparation

The countdown task generates problems where models must create equations using given numbers to reach a target value.

```mermaid
graph LR
    subgraph "gen_dataset Function"
        GenParams["Parameters<br/>num_samples, num_operands<br/>max_target, operations"]
        GenLoop["Generation Loop<br/>for _ in range(num_samples)"]
        GenTarget["target = randint(1, max_target)"]
        GenNumbers["numbers = [randint(min, max)]"]
        GenTuple["(target, numbers) tuple"]
    end
    
    subgraph "make_prefix Function"
        PrefixInput["Input: dp, template_type"]
        BaseTemplate["base template<br/>conversation format"]
        QwenTemplate["qwen-instruct template<br/>chat format"]
        PrefixOutput["formatted prompt string"]
    end
    
    subgraph "Dataset Processing"
        RawDataset["Countdown-Tasks-3to4<br/>HuggingFace Dataset"]
        MapFunction["make_map_fn<br/>process_fn"]
        FinalDataset["train.parquet<br/>test.parquet"]
    end
    
    GenParams --> GenLoop
    GenLoop --> GenTarget
    GenTarget --> GenNumbers
    GenNumbers --> GenTuple
    
    PrefixInput --> BaseTemplate
    PrefixInput --> QwenTemplate
    BaseTemplate --> PrefixOutput
    QwenTemplate --> PrefixOutput
    
    RawDataset --> MapFunction
    MapFunction --> FinalDataset
```

**Key Functions:**
- `gen_dataset()` [examples/data_preprocess/countdown.py:15-51](): Generates random countdown problems
- `make_prefix()` [examples/data_preprocess/countdown.py:53-66](): Creates prompt templates for base and instruct models
- `make_map_fn()` [examples/data_preprocess/countdown.py:94-118](): Processes dataset into required format

Sources: [examples/data_preprocess/countdown.py:1-132]()

### Training Execution

The training script orchestrates the complete PPO training pipeline through environment variables and Hydra configuration.

```mermaid
graph TB
    subgraph "Environment Setup"
        EnvVars["Environment Variables<br/>N_GPUS, BASE_MODEL<br/>DATA_DIR, ROLLOUT_TP_SIZE<br/>EXPERIMENT_NAME"]
        TrainScript["train_tiny_zero.sh<br/>Bash Script"]
    end
    
    subgraph "Hydra Configuration"
        DataConfig["Data Configuration<br/>train_files, val_files<br/>batch_size, max_length"]
        ModelConfig["Model Configuration<br/>actor_rollout_ref.model.path<br/>critic.model.path"]
        TrainerConfig["Trainer Configuration<br/>n_gpus_per_node, total_epochs<br/>project_name, logger"]
    end
    
    subgraph "PPO Training"
        MainPPO["verl.trainer.main_ppo<br/>Entry Point"]
        RayPPOTrainer["RayPPOTrainer<br/>Distributed Coordinator"]
        WorkerGroups["Worker Groups<br/>ActorRolloutRefWorker<br/>CriticWorker"]
    end
    
    EnvVars --> TrainScript
    TrainScript --> DataConfig
    TrainScript --> ModelConfig
    TrainScript --> TrainerConfig
    
    DataConfig --> MainPPO
    ModelConfig --> MainPPO
    TrainerConfig --> MainPPO
    
    MainPPO --> RayPPOTrainer
    RayPPOTrainer --> WorkerGroups
```

**Key Command Structure:**
```bash
python3 -m verl.trainer.main_ppo \
    data.train_files=$DATA_DIR/train.parquet \
    actor_rollout_ref.model.path=$BASE_MODEL \
    critic.model.path=$BASE_MODEL \
    trainer.n_gpus_per_node=$N_GPUS \
    trainer.experiment_name=$EXPERIMENT_NAME
```

Sources: [scripts/train_tiny_zero.sh:1-32](), [README.md:44-99]()

### Reward Scoring System

The countdown reward system evaluates model outputs through equation parsing, validation, and evaluation.

```mermaid
graph TB
    subgraph "extract_solution Function"
        SolutionInput["solution_str<br/>Model Output"]
        AssistantSplit["Split on 'Assistant:' or<br/>'<|im_start|>assistant'"]
        AnswerPattern["Regex: r'<answer>(.*?)</answer>'"]
        ExtractedEq["extracted equation<br/>or None"]
    end
    
    subgraph "validate_equation Function"
        ValidationInput["equation_str<br/>available_numbers"]
        NumExtract["Extract numbers<br/>re.findall(r'\\d+')"]
        NumCheck["Check: numbers_in_eq<br/>== available_numbers"]
        ValidationResult["boolean validation"]
    end
    
    subgraph "evaluate_equation Function"
        EvalInput["equation_str"]
        SafetyCheck["Regex check<br/>r'^[\\d+\\-*/().\\s]+$'"]
        SafeEval["eval() with<br/>restricted globals"]
        EvalResult["result or None"]
    end
    
    subgraph "compute_score Function"
        ScoreInput["solution_str<br/>ground_truth"]
        ScoreLogic["Score Logic<br/>correct: 1.0<br/>format: 0.1<br/>invalid: 0.0"]
        FinalScore["final score"]
    end
    
    SolutionInput --> AssistantSplit
    AssistantSplit --> AnswerPattern
    AnswerPattern --> ExtractedEq
    
    ValidationInput --> NumExtract
    NumExtract --> NumCheck
    NumCheck --> ValidationResult
    
    EvalInput --> SafetyCheck
    SafetyCheck --> SafeEval
    SafeEval --> EvalResult
    
    ExtractedEq --> ScoreInput
    ValidationResult --> ScoreInput
    EvalResult --> ScoreInput
    ScoreInput --> ScoreLogic
    ScoreLogic --> FinalScore
```

**Scoring Logic:**
- **Correct answer**: 1.0 (equation evaluates to target using exact numbers)
- **Format score**: 0.1 (valid format but wrong answer)
- **Invalid**: 0.0 (no extractable equation or invalid format)

Sources: [verl/utils/reward_score/countdown.py:1-111]()

## GSM8k Training Workflow

The GSM8k workflow demonstrates mathematical reasoning training with step-by-step solution evaluation.

### Data Processing

```mermaid
graph LR
    subgraph "GSM8k Dataset"
        OriginalData["openai/gsm8k<br/>HuggingFace Dataset"]
        QuestionField["question field"]
        AnswerField["answer field"]
    end
    
    subgraph "extract_solution Function"
        AnswerRaw["answer string<br/>with #### format"]
        RegexExtract["re.search<br/>'#### (\\\\-?[0-9\\\\.\\\\,]+)'"]
        CleanSolution["remove commas<br/>extract number"]
    end
    
    subgraph "Data Transformation"
        ProcessFn["process_fn<br/>in make_map_fn"]
        PromptFormat["question + instruction"]
        RewardFormat["rule-based reward<br/>with ground_truth"]
        ParquetOutput["train.parquet<br/>test.parquet"]
    end
    
    OriginalData --> QuestionField
    OriginalData --> AnswerField
    AnswerField --> AnswerRaw
    AnswerRaw --> RegexExtract
    RegexExtract --> CleanSolution
    
    QuestionField --> ProcessFn
    CleanSolution --> ProcessFn
    ProcessFn --> PromptFormat
    ProcessFn --> RewardFormat
    RewardFormat --> ParquetOutput
```

**Key Processing Steps:**
- Extract numerical answers from `#### format` [examples/data_preprocess/gsm8k.py:26-31]()
- Add instruction following prompt [examples/data_preprocess/gsm8k.py:49]()
- Structure for rule-based reward evaluation [examples/data_preprocess/gsm8k.py:68-71]()

Sources: [examples/data_preprocess/gsm8k.py:1-96]()

### Reward Evaluation

```mermaid
graph TB
    subgraph "GSM8k Reward System"
        RewardInput["solution_str<br/>ground_truth<br/>method (strict/flexible)"]
        StrictMethod["Strict Method<br/>re.search('#### (\\\\-?[0-9\\\\.\\\\,]+)')<br/>exact format required"]
        FlexibleMethod["Flexible Method<br/>re.findall('(\\\\-?[0-9\\\\.\\\\,]+)')<br/>last valid number"]
        ScoreLogic["Score Computation<br/>exact match: score (1.0)<br/>no match: format_score (0.0)"]
    end
    
    RewardInput --> StrictMethod
    RewardInput --> FlexibleMethod
    StrictMethod --> ScoreLogic
    FlexibleMethod --> ScoreLogic
```

**Evaluation Methods:**
- **Strict**: Requires exact `#### number` format [verl/utils/reward_score/gsm8k.py:21-28]()
- **Flexible**: Extracts last valid number from response [verl/utils/reward_score/gsm8k.py:29-41]()

Sources: [verl/utils/reward_score/gsm8k.py:1-63]()

## SFT Training Workflow

The SFT (Supervised Fine-Tuning) workflow provides traditional supervised learning for model preparation before RL training.

### FSDP Training Architecture

```mermaid
graph TB
    subgraph "FSDPSFTTrainer Class"
        InitMethod["__init__<br/>config, device_mesh"]
        BuildTokenizer["_build_tokenizer<br/>from local_model_path"]
        BuildDataloader["_build_dataloader<br/>SFTDataset + DistributedSampler"]
        BuildModel["_build_model_optimizer<br/>FSDP + AdamW + LRScheduler"]
    end
    
    subgraph "Training Loop"
        TrainingStep["training_step<br/>micro_batch processing"]
        ComputeLoss["_compute_loss<br/>CrossEntropyLoss + loss_mask"]
        ValidationStep["validation_step<br/>eval mode"]
        SaveCheckpoint["save_checkpoint<br/>FullStateDictConfig"]
    end
    
    subgraph "Data Processing"
        SFTDataset["SFTDataset<br/>parquet_files, tokenizer"]
        DataLoader["DataLoader<br/>DistributedSampler"]
        TensorDict["TensorDict<br/>batch processing"]
    end
    
    InitMethod --> BuildTokenizer
    BuildTokenizer --> BuildDataloader
    BuildDataloader --> BuildModel
    BuildModel --> TrainingStep
    
    TrainingStep --> ComputeLoss
    ComputeLoss --> ValidationStep
    ValidationStep --> SaveCheckpoint
    
    SFTDataset --> DataLoader
    DataLoader --> TensorDict
    TensorDict --> TrainingStep
```

**Key Components:**
- `FSDPSFTTrainer` [verl/trainer/fsdp_sft_trainer.py:58-350](): Main training class
- `SFTDataset` [verl/trainer/fsdp_sft_trainer.py:95-111](): Dataset handling
- FSDP configuration [verl/trainer/fsdp_sft_trainer.py:184-193](): Distributed training setup

### Training Scripts

The SFT training scripts demonstrate different model configurations:

| Script | Model | Key Parameters |
|--------|-------|----------------|
| `run_gemma_2b.sh` | google/gemma-2b-it | 2-4 GPUs, micro_batch_size=8 |
| `run_gemma_7b.sh` | google/gemma-1.1-7b-it | Multi-GPU, 4 epochs |
| `run_deepseek_6b7.sh` | deepseek-ai/deepseek-coder-6.7b-instruct | 4 epochs, GSM8k focus |

**Common Pattern:**
```bash
torchrun --standalone --nnodes=1 --nproc_per_node=$nproc_per_node \
    -m verl.trainer.fsdp_sft_trainer \
    data.train_files=$HOME/data/gsm8k/train.parquet \
    data.val_files=$HOME/data/gsm8k/test.parquet \
    model.partial_pretrain=MODEL_PATH \
    trainer.total_epochs=EPOCHS
```

Sources: [verl/trainer/fsdp_sft_trainer.py:1-370](), [examples/sft/gsm8k/run_gemma_2b.sh:1-31](), [examples/sft/gsm8k/run_gemma_7b.sh:1-19](), [examples/sft/gsm8k/run_deepseek_6b7.sh:1-19]()

## Workflow Comparison

| Aspect | TinyZero Countdown | GSM8k Training | SFT Training |
|--------|-------------------|----------------|--------------|
| **Algorithm** | PPO Reinforcement Learning | PPO Reinforcement Learning | Supervised Fine-Tuning |
| **Data Format** | Custom countdown problems | Mathematical word problems | Question-answer pairs |
| **Reward Signal** | Rule-based equation validation | Answer extraction matching | Cross-entropy loss |
| **Distributed Backend** | Ray + FSDP/Megatron | Ray + FSDP/Megatron | FSDP only |
| **Inference Backend** | vLLM for rollouts | vLLM for rollouts | Not applicable |
| **Primary Use Case** | Arithmetic reasoning demo | Mathematical reasoning | Model preparation |

Sources: [README.md:1-115](), [scripts/train_tiny_zero.sh:1-32](), [verl/trainer/fsdp_sft_trainer.py:1-370]()

---

# Page: TinyZero Countdown Demo

# TinyZero Countdown Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OLD_README.md](OLD_README.md)
- [README.md](README.md)
- [examples/data_preprocess/countdown.py](examples/data_preprocess/countdown.py)
- [scripts/train_tiny_zero.sh](scripts/train_tiny_zero.sh)
- [verl/utils/reward_score/countdown.py](verl/utils/reward_score/countdown.py)

</details>



This page provides a complete walkthrough of the TinyZero Countdown Demo, from data preparation to model evaluation. The Countdown Demo is the primary training workflow in TinyZero that demonstrates how reinforcement learning can develop reasoning abilities in language models. This task trains models to create mathematical equations that reach a target number using a provided set of numbers and basic arithmetic operations.

For information about other mathematical tasks such as GSM8k training, see page 7.2.

## Overview

The Countdown Demo presents a language model with a target number and a set of available numbers. The model must create an equation using basic arithmetic operations (+, -, *, /) that evaluates to the target number. Each available number can only be used once in the solution.

For example, given a target of 765 and numbers [1, 3, 5, 10, 25, 100], a valid solution might be: `(100 * 5 + 25) * 3 + 10 + 5 = 765`.

This task serves as an effective benchmark for developing reasoning abilities in language models through reinforcement learning because it:
- Requires multi-step planning and search
- Has clearly verifiable solutions
- Encourages exploration of solution spaces  
- Enables models to develop self-verification abilities

### Complete Workflow Architecture

```mermaid
flowchart TD
    DataGen["gen_dataset()"] --> DataPrep["make_prefix()"]
    DataPrep --> ParquetFiles["train.parquet<br/>test.parquet"]
    
    ParquetFiles --> MainPPO["verl.trainer.main_ppo"]
    TrainScript["train_tiny_zero.sh"] --> MainPPO
    
    MainPPO --> RayPPOTrainer["RayPPOTrainer"]
    RayPPOTrainer --> ActorWorker["ActorRolloutRefWorker"]
    RayPPOTrainer --> CriticWorker["CriticWorker"]
    
    ActorWorker --> RolloutEngine["vLLM Rollout Engine"]
    RolloutEngine --> RewardScoring["compute_score()"]
    
    RewardScoring --> ExtractSol["extract_solution()"]
    ExtractSol --> ValidateEq["validate_equation()"]
    ValidateEq --> EvaluateEq["evaluate_equation()"]
    EvaluateEq --> PPOUpdate["PPO Policy Update"]
    
    PPOUpdate --> ActorWorker
```

Sources: [examples/data_preprocess/countdown.py:15-51](), [verl/utils/reward_score/countdown.py:59-111](), [scripts/train_tiny_zero.sh:1-31]()

## Step 1: Data Preparation

The data preparation workflow generates random problems and formats them into training prompts.

### Data Generation Process

```mermaid
flowchart LR
    HFDataset["Jiayi-Pan/Countdown-Tasks-3to4<br/>HuggingFace Dataset"] --> LoadDataset["load_dataset()"]
    LoadDataset --> TrainSplit["train_dataset.select()"]
    LoadDataset --> TestSplit["test_dataset.select()"]
    
    TrainSplit --> MapFunction["make_map_fn('train')"]
    TestSplit --> MapFunction2["make_map_fn('test')"]
    
    MapFunction --> MakePrefix["make_prefix()"]
    MapFunction2 --> MakePrefix
    
    MakePrefix --> ParquetTrain["train.parquet"]
    MakePrefix --> ParquetTest["test.parquet"]
```

### Data Preprocessing Command

```bash
conda activate zero
python ./examples/data_preprocess/countdown.py --local_dir {path_to_your_dataset}
```

The preprocessing script configures the following parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `num_samples` | 100000 | Total samples to generate |
| `num_operands` | 6 | Numbers provided per problem |
| `max_target` | 1000 | Maximum target value |
| `min_number` | 1 | Minimum operand value |
| `max_number` | 100 | Maximum operand value |
| `train_size` | 327680 | Training set size |
| `test_size` | 1024 | Test set size |
| `template_type` | 'base' | Prompt format ('base' or 'qwen-instruct') |

### Prompt Template Implementation

The `make_prefix()` function creates structured prompts based on the model type:

**Base Model Template:**
```
A conversation between User and Assistant. The user asks a question, and the Assistant solves it. The assistant first thinks about the reasoning process in the mind and then provides the user with the answer.
User: Using the numbers [1, 3, 5, 10, 25, 100], create an equation that equals 765. You can use basic arithmetic operations (+, -, *, /) and each number can only be used once. Show your work in  tags. And return the final answer in <answer> </answer> tags, for example <answer> (1 + 2) / 3 </answer>.
Assistant: Let me solve this step by step.
 tags. And return the final answer in <answer> </answer> tags, for example <answer> (1 + 2) / 3 </answer>.<|im_end|>
<|im_start|>assistant
Let me solve this step by step.
<think>
```

The output data structure includes:
- `data_source`: "countdown"
- `prompt`: Formatted conversation prompt
- `ability`: "math"
- `reward_model`: Ground truth target and numbers
- `extra_info`: Split and index metadata

Sources: [examples/data_preprocess/countdown.py:53-131](), [README.md:38-42]()

## Step 2: Reward Scoring System

The reward scoring system evaluates model-generated solutions through a three-stage validation process.

### Reward Scoring Architecture

```mermaid
flowchart TD
    SolutionStr["Model Generated Solution"] --> ExtractSol["extract_solution()"]
    ExtractSol --> AnswerPattern["Regex: <answer>(.*?)</answer>"]
    AnswerPattern --> ValidateEq["validate_equation()"]
    
    ValidateEq --> NumberExtract["Extract numbers with regex"]
    NumberExtract --> NumberCheck["Check against available_numbers"]
    NumberCheck --> EvaluateEq["evaluate_equation()"]
    
    EvaluateEq --> SafeEval["eval() with restricted builtins"]
    SafeEval --> CompareTarget["Compare result to target"]
    CompareTarget --> ComputeScore["compute_score()"]
    
    ComputeScore --> ScoreCorrect["1.0 - Correct answer"]
    ComputeScore --> ScoreFormat["0.1 - Wrong answer, correct format"]
    ComputeScore --> ScoreInvalid["0.0 - Invalid format"]
```

### Scoring Functions

The reward system implements three core functions:

1. **`extract_solution()`**: Extracts the final answer from model output
   - Removes everything before "Assistant:" or "<|im_start|>assistant"
   - Uses regex pattern `<answer>(.*?)</answer>` to find the final answer
   - Returns the last match if multiple answer tags exist

2. **`validate_equation()`**: Validates equation uses only available numbers
   - Extracts all numbers from equation using regex `\d+`
   - Checks that extracted numbers match exactly the available numbers
   - Each number must be used exactly once

3. **`evaluate_equation()`**: Safely evaluates arithmetic expressions
   - Uses restricted `eval()` with `{"__builtins__": None}`
   - Validates input contains only allowed characters: `[\d+\-*/().\s]`
   - Returns `None` if evaluation fails

### Scoring Logic

The `compute_score()` function applies the following scoring rubric:

| Condition | Score | Description |
|-----------|-------|-------------|
| Correct equation and result | 1.0 | Full credit |
| Valid format, wrong result | 0.1 | Partial credit for format |
| Invalid format or equation | 0.0 | No credit |

Sources: [verl/utils/reward_score/countdown.py:7-111]()

### Example Prompt Template

For base models, the prompt follows this format:

```
A conversation between User and Assistant. The user asks a question, and the Assistant solves it. The assistant first thinks about the reasoning process in the mind and then provides the user with the answer.

User: Using the numbers [1, 3, 5, 10, 25, 100], create an equation that equals 765. You can use basic arithmetic operations (+, -, *, /) and each number can only be used once. Show your work in  tags. And return the final answer in <answer> </answer> tags, for example <answer> (1 + 2) / 3 </answer>.

---

# Page: GSM8k Training

# GSM8k Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/data_preprocess/gsm8k.py](examples/data_preprocess/gsm8k.py)
- [examples/ppo_trainer/run_deepseek7b_llm.sh](examples/ppo_trainer/run_deepseek7b_llm.sh)
- [examples/ppo_trainer/run_gemma.sh](examples/ppo_trainer/run_gemma.sh)
- [examples/ppo_trainer/run_qwen2-7b.sh](examples/ppo_trainer/run_qwen2-7b.sh)
- [examples/sft/gsm8k/run_deepseek_6b7.sh](examples/sft/gsm8k/run_deepseek_6b7.sh)
- [examples/sft/gsm8k/run_gemma_2b.sh](examples/sft/gsm8k/run_gemma_2b.sh)
- [examples/sft/gsm8k/run_gemma_7b.sh](examples/sft/gsm8k/run_gemma_7b.sh)
- [tests/verl/utils/dataset/test_sft_dataset.py](tests/verl/utils/dataset/test_sft_dataset.py)
- [verl/utils/reward_score/gsm8k.py](verl/utils/reward_score/gsm8k.py)

</details>



This document covers the implementation and workflow for training language models on the GSM8k (Grade School Math 8k) dataset using TinyZero. GSM8k is a dataset of math word problems that serves as an important benchmark for evaluating mathematical reasoning capabilities in language models through reinforcement learning.

## What is GSM8k?

GSM8k is a dataset containing approximately 8.5K high-quality linguistically diverse grade school math word problems created by human problem writers. The problems require 2-8 steps to solve and test a model's ability to perform multi-step mathematical reasoning.

```mermaid
graph TD
    GSMT["GSM8k Training"] --> DPrep["Data Preparation"]
    GSMT --> RLT["Reinforcement Learning Training"]
    GSMT --> REval["Reward Evaluation"]
    
    DPrep --> PP["Parquet Files Production"]
    DPrep --> Format["Structured Format Creation"]
    
    RLT --> PPO["PPO Training Loop"]
    RLT --> ActorCritic["Actor-Critic Architecture"]
    
    REval --> Extract["Solution Extraction"]
    REval --> Scoring["Accuracy Scoring"]
    
    subgraph "Implementation Files"
        PP -.-> DFile["examples/data_preprocess/gsm8k.py"]
        Extract -.-> RFile["verl/utils/reward_score/gsm8k.py"]
        PPO -.-> TFiles["tests/e2e/run_qwen_gsm8k_*.sh"]
    end
```

Sources: 
- [examples/data_preprocess/gsm8k.py]()
- [verl/utils/reward_score/gsm8k.py]()

## Data Preprocessing

Before training can begin, the GSM8k dataset needs to be processed and converted to the appropriate format for use in TinyZero.

```mermaid
flowchart TD
    LoadData["Load Dataset from openai/gsm8k"] --> Process["Process Each Example"]
    Process --> ExtractQ["Extract Question"]
    Process --> ExtractA["Extract Answer"]
    
    ExtractQ --> AddInstruction["Add Instruction:<br>Let's think step by step and output the final answer after \"####\"."]
    ExtractA --> ExtractSolution["Extract Final Solution<br>Using Regular Expressions"]
    
    AddInstruction --> FormatData["Format Data Structure"]
    ExtractSolution --> FormatData
    
    FormatData --> ConvertParquet["Convert to Parquet Format"]
    ConvertParquet --> SaveFiles["Save train.parquet and test.parquet"]
```

The preprocessing workflow involves:

1. **Loading the dataset** from the openai/gsm8k source
2. **Processing each example** by:
   - Extracting the question and appending an instruction to think step by step
   - Extracting the answer and the numerical solution
3. **Creating a structured format** with fields:
   - `data_source`: 'openai/gsm8k'
   - `prompt`: Array containing user message with question
   - `ability`: 'math'
   - `reward_model`: Contains rule-based scoring config and ground truth
   - `extra_info`: Contains metadata including original question and answer

The processed data is saved as parquet files for efficient loading during training.

Sources:
- [examples/data_preprocess/gsm8k.py]()
- [tests/e2e/run_qwen_gsm8k_function_rm.sh]()

## Reward Scoring Mechanism

The reward scoring mechanism is critical for reinforcement learning as it provides the feedback signal for training the model.

```mermaid
flowchart TD
    MS["Model Solution"] --> ES["extract_solution()"]
    ES --> SF{"Solution Found?"}
    
    SF -->|"No"| ZR["Return 0"]
    SF -->|"Yes"| CP["compute_score()"]
    
    CP --> CM{"Solution Matches<br>Ground Truth?"}
    CM -->|"Yes"| FS["Return full score (1.0)"]
    CM -->|"No"| PS["Return format score (0.0)"]
```

TinyZero implements a specialized reward function for GSM8k in [verl/utils/reward_score/gsm8k.py]() with two key functions:

1. **`extract_solution(solution_str, method='strict')`**:
   - Extracts the numerical answer from the model's response
   - `strict` method: Searches for the pattern `#### [number]`
   - `flexible` method: Finds the last number in the response

2. **`compute_score(solution_str, ground_truth, method='strict', format_score=0., score=1.)`**:
   - Compares the extracted solution with the ground truth
   - Returns full score (default 1.0) for matching answers
   - Returns format score (default 0.0) for incorrect answers but proper formatting
   - Returns 0 if no solution is found

Sources:
- [verl/utils/reward_score/gsm8k.py]()

## PPO Training Workflow

GSM8k training in TinyZero follows the PPO (Proximal Policy Optimization) reinforcement learning workflow:

```mermaid
flowchart TD
    Data["GSM8k Parquet Data Files"] --> Train["verl.trainer.main_ppo"]
    
    Train --> Actor["Actor Model (Policy)"]
    Train --> Critic["Critic Model (Value Function)"]
    Train --> RM["Reward Model (Optional)"]
    
    Actor --> Generate["Generate Step-by-Step Solutions"]
    Generate --> Rewards["Calculate Rewards Using GSM8k Scorer"]
    
    Rewards --> Advantage["Compute Advantages"]
    Advantage --> UpdateCritic["Update Critic Model"]
    UpdateCritic --> UpdateActor["Update Actor Model"]
    
    UpdateActor --> NextBatch["Process Next Batch"]
    NextBatch --> Actor
```

The core workflow for GSM8k training includes:

1. **Data Loading**: Loading preprocessed GSM8k data from parquet files
2. **Actor-Critic Setup**: Initializing the language model as both actor and critic
3. **Generation Loop**:
   - The actor generates step-by-step solutions to math problems
   - Solutions are scored using the GSM8k reward function
   - Advantages are computed based on rewards and critic's value estimates
   - The critic model is updated to better predict rewards
   - The actor model is updated to maximize expected rewards while minimizing divergence from reference model
4. **Training Continuation**: The process repeats for multiple iterations

Sources:
- [tests/e2e/run_qwen_gsm8k_model_rm.sh]()
- [tests/e2e/run_qwen_gsm8k_function_rm.sh]()

## Configuration Options

TinyZero provides comprehensive configuration options for GSM8k training through command-line parameters. Here are the key configuration categories and options:

### Data Configuration

| Parameter | Description | Example Value |
|-----------|-------------|--------------|
| `data.train_files` | Path to training data | `$HOME/data/gsm8k/train.parquet` |
| `data.val_files` | Path to validation data | `$HOME/data/gsm8k/test.parquet` |
| `data.train_batch_size` | Batch size for training | `1024` |
| `data.val_batch_size` | Batch size for validation | `1312` |
| `data.max_prompt_length` | Maximum prompt token length | `512` |
| `data.max_response_length` | Maximum response token length | `512` |
| `data.return_raw_chat` | Whether to return raw chat format | `True` |

### Actor, Rollout, and Reference Model Configuration

| Parameter | Description | Example Value |
|-----------|-------------|--------------|
| `actor_rollout_ref.model.path` | Path to pretrained model | `Qwen/Qwen2.5-0.5B` |
| `actor_rollout_ref.actor.optim.lr` | Learning rate for actor | `1e-6` |
| `actor_rollout_ref.model.use_remove_padding` | Enable remove padding optimization | `True` |
| `actor_rollout_ref.actor.ppo_mini_batch_size` | PPO mini-batch size | `256` |
| `actor_rollout_ref.rollout.tensor_model_parallel_size` | Tensor parallelism size | `2` |
| `actor_rollout_ref.rollout.name` | Rollout implementation | `vllm` |

### Critic Configuration

| Parameter | Description | Example Value |
|-----------|-------------|--------------|
| `critic.optim.lr` | Learning rate for critic | `1e-5` |
| `critic.model.path` | Path to critic model | `Qwen/Qwen2.5-0.5B` |
| `critic.ppo_micro_batch_size` | Micro-batch size for critic | `32` |
| `critic.model.use_remove_padding` | Enable remove padding for critic | `True` |

### Reward Model Configuration

| Parameter | Description | Example Value |
|-----------|-------------|--------------|
| `reward_model.enable` | Enable reward model | `True` |
| `reward_model.model.path` | Path to reward model | `Qwen/Qwen2.5-0.5B` |
| `reward_model.micro_batch_size` | Micro-batch size for reward model | `16` |

### Trainer Configuration

| Parameter | Description | Example Value |
|-----------|-------------|--------------|
| `trainer.critic_warmup` | Warmup steps for critic | `0` |
| `trainer.logger` | Logger type | `['console']` |
| `trainer.project_name` | Project name | `verl_example` |
| `trainer.experiment_name` | Experiment name | `Qwen2.5-0.5B-gsm8k` |
| `trainer.n_gpus_per_node` | GPUs per node | `8` |
| `trainer.nnodes` | Number of nodes | `1` |
| `trainer.total_training_steps` | Total training steps | `10000` |

Sources:
- [tests/e2e/run_qwen_gsm8k_function_rm.sh]()
- [tests/e2e/run_qwen_gsm8k_model_rm.sh]()
- [tests/e2e/run_qwen_gsm8k_model_rm_no_rmpad.sh]()

## Function vs. Model Reward Approaches

TinyZero supports two approaches for calculating rewards in GSM8k training:

```mermaid
graph TD
    subgraph "Function Reward Approach"
        FRA["Model Output"] --> FRE["extract_solution()<br>Function"]
        FRE --> FRC["compute_score()<br>Function"]
        FRC --> FRR["Rule-based<br>Reward"]
    end
    
    subgraph "Model Reward Approach"
        MRA["Model Output"] --> MRM["Reward Model<br>Forward Pass"]
        MRM --> MRR["Learned<br>Reward"]
    end
    
    FRA -.-> Scripts1["run_qwen_gsm8k_function_rm.sh"]
    MRA -.-> Scripts2["run_qwen_gsm8k_model_rm.sh"]
```

### Function Reward Approach
- Uses rule-based functions to calculate rewards
- Implemented in [verl/utils/reward_score/gsm8k.py]()
- Configuration example: [tests/e2e/run_qwen_gsm8k_function_rm.sh]()
- No separate reward model is used

### Model Reward Approach
- Uses a trained reward model to predict rewards
- Configuration example: [tests/e2e/run_qwen_gsm8k_model_rm.sh]()
- Requires `reward_model.enable=True` and corresponding model configuration

Sources:
- [tests/e2e/run_qwen_gsm8k_function_rm.sh]()
- [tests/e2e/run_qwen_gsm8k_model_rm.sh]()
- [verl/utils/reward_score/gsm8k.py]()

## Running GSM8k Training

To run GSM8k training in TinyZero, follow these steps:

1. **Prepare the data**:
   ```bash
   python3 examples/data_preprocess/gsm8k.py
   ```

2. **Launch training** with the appropriate configuration:
   ```bash
   python3 -m verl.trainer.main_ppo data.train_files=$HOME/data/gsm8k/train.parquet [other options...]
   ```

### Example Command for Training with Qwen2.5-0.5B

```bash
python3 -m verl.trainer.main_ppo \
    data.train_files=$HOME/data/gsm8k/train.parquet \
    data.val_files=$HOME/data/gsm8k/test.parquet \
    data.train_batch_size=1024 \
    actor_rollout_ref.model.path=Qwen/Qwen2.5-0.5B \
    actor_rollout_ref.actor.optim.lr=1e-6 \
    critic.model.path=Qwen/Qwen2.5-0.5B \
    trainer.n_gpus_per_node=8 \
    trainer.total_training_steps=10000
```

### Supervised Fine-Tuning Alternative

As an alternative to PPO, you can also run supervised fine-tuning on GSM8k:

```bash
torchrun --standalone --nnodes=1 --nproc_per_node=$nproc_per_node \
     -m verl.trainer.fsdp_sft_trainer \
    data.train_files=$HOME/data/gsm8k/train.parquet \
    data.val_files=$HOME/data/gsm8k/test.parquet \
    data.prompt_key=extra_info \
    data.response_key=extra_info \
    +data.prompt_dict_keys=['question'] \
    +data.response_dict_keys=['answer'] \
    model.partial_pretrain=google/gemma-2b-it
```

Sources:
- [examples/sft/gsm8k/run_gemma_2b.sh]()
- [examples/sft/gsm8k/run_gemma_7b.sh]()
- [examples/sft/gsm8k/run_deepseek_6b7.sh]()

## System Components Interaction

The following diagram shows how the various components interact during GSM8k training:

```mermaid
graph TD
    subgraph "Data Pipeline"
        Raw["openai/gsm8k<br>Dataset"] --> Preprocess["examples/data_preprocess/gsm8k.py"]
        Preprocess --> Parquet["train.parquet<br>test.parquet"]
    end
    
    subgraph "Training Pipeline"
        Parquet --> DataLoader["RLHFDataset"]
        DataLoader --> RayPPO["RayPPOTrainer"]
        
        RayPPO --> ActorWorker["ActorWorker<br>Generates Solutions"]
        RayPPO --> CriticWorker["CriticWorker<br>Estimates Values"]
        RayPPO --> RewardWorker["RewardModelWorker<br>(Optional)"]
        
        ActorWorker --> Rollouts["Generated<br>Solutions"]
        Rollouts --> RewardCalc["verl/utils/reward_score/gsm8k.py"]
        RewardCalc --> Rewards["Calculated<br>Rewards"]
        
        Rewards --> Update["Model<br>Updates"]
        Update --> ActorWorker
    end
    
    subgraph "Evaluation Pipeline"
        Update --> EvalModel["Trained<br>Model"]
        Parquet --> TestData["GSM8k<br>Test Set"]
        EvalModel --> ModelInference["Model<br>Inference"]
        TestData --> ModelInference
        ModelInference --> RewardCalc
        RewardCalc --> Metrics["Performance<br>Metrics"]
    end
```

Sources:
- [examples/data_preprocess/gsm8k.py]()
- [verl/utils/reward_score/gsm8k.py]()
- [.github/workflows/e2e_gsm8k.yml]()
- [tests/e2e/run_qwen_gsm8k_model_rm.sh]()

## Related Pages

For more information on related topics:
- For general PPO training concepts, see [Core Training System](#3)
- For details on the RayPPOTrainer, see [RayPPOTrainer](#3.1)
- For information on worker architecture, see [Worker Architecture](#3.2)
- For more details on reward systems, see [Reward System](#5)
- For GSM8k-specific reward implementation, see [GSM8k Reward](#5.2)

---

# Page: SFT Training

# SFT Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/verl/utils/dataset/test_rl_dataset.py](tests/verl/utils/dataset/test_rl_dataset.py)
- [tests/verl/utils/dataset/test_rm_dataset.py](tests/verl/utils/dataset/test_rm_dataset.py)
- [verl/trainer/fsdp_sft_trainer.py](verl/trainer/fsdp_sft_trainer.py)

</details>



This document covers the supervised fine-tuning (SFT) training workflow in TinyZero, which prepares language models for subsequent reinforcement learning with human feedback (RLHF) training. The SFT training system uses Fully Sharded Data Parallel (FSDP) for efficient distributed training across multiple GPUs.

For information about PPO training that follows SFT, see [PPO Training](#3.1). For details about the FSDP distributed training strategy, see [FSDP Strategy](#4.1).

## Overview

The SFT training system in TinyZero provides a lightweight, single-file implementation for supervised fine-tuning of language models using FSDP. The `FSDPSFTTrainer` class orchestrates the entire training process, from data loading and model initialization to distributed training and checkpoint management.

The SFT training workflow serves as a crucial preparation step before PPO training, allowing models to be fine-tuned on supervised datasets before being further optimized with reward signals.

## FSDPSFTTrainer Architecture

The core SFT training system is built around the `FSDPSFTTrainer` class, which manages all aspects of the training process:

```mermaid
graph TB
    subgraph "FSDPSFTTrainer Core"
        FSDPTrainer[FSDPSFTTrainer]
        Config[Hydra Configuration]
        DeviceMesh[DeviceMesh]
    end
    
    subgraph "Data Components"
        Tokenizer[HF Tokenizer]
        SFTDataset[SFTDataset]
        TrainLoader[Train DataLoader]
        ValLoader[Val DataLoader]
        DistSampler[DistributedSampler]
    end
    
    subgraph "Model Components"
        HFModel[AutoModelForCausalLM]
        FSDPModel[FSDP Wrapped Model]
        Optimizer[AdamW Optimizer]
        Scheduler[Cosine LR Scheduler]
    end
    
    subgraph "Training Loop"
        TrainStep[training_step]
        ValStep[validation_step]
        SaveCheckpoint[save_checkpoint]
        ComputeLoss[_compute_loss]
    end
    
    Config --> FSDPTrainer
    DeviceMesh --> FSDPTrainer
    FSDPTrainer --> Tokenizer
    FSDPTrainer --> SFTDataset
    
    SFTDataset --> TrainLoader
    SFTDataset --> ValLoader
    TrainLoader --> DistSampler
    ValLoader --> DistSampler
    
    FSDPTrainer --> HFModel
    HFModel --> FSDPModel
    FSDPTrainer --> Optimizer
    FSDPTrainer --> Scheduler
    
    FSDPTrainer --> TrainStep
    FSDPTrainer --> ValStep
    FSDPTrainer --> SaveCheckpoint
    TrainStep --> ComputeLoss
    ValStep --> ComputeLoss
```

Sources: [verl/trainer/fsdp_sft_trainer.py:58-80](), [verl/trainer/fsdp_sft_trainer.py:139-217]()

## Training Workflow

The SFT training process follows a structured workflow managed by the `fit()` method:

```mermaid
flowchart TD
    Start[Start Training] --> InitEpoch[Initialize Epoch]
    InitEpoch --> SetEpoch[train_sampler.set_epoch]
    SetEpoch --> LoadBatch[Load Training Batch]
    LoadBatch --> TensorDict[Convert to TensorDict]
    TensorDict --> TrainingStep[training_step]
    
    subgraph "Training Step Details"
        TrainingStep --> ZeroGrad[optimizer.zero_grad]
        ZeroGrad --> SplitMicro[Split into micro_batches]
        SplitMicro --> MicroLoop[Process Each Micro Batch]
        MicroLoop --> ComputeLoss[_compute_loss]
        ComputeLoss --> Backward[loss.backward]
        Backward --> ClipGrad[clip_grad_norm_]
        ClipGrad --> OptimStep[optimizer.step]
        OptimStep --> SchedulerStep[lr_scheduler.step]
    end
    
    TrainingStep --> MoreBatches{More Batches?}
    MoreBatches -->|Yes| LoadBatch
    MoreBatches -->|No| Validation[Validation Loop]
    
    subgraph "Validation Loop"
        Validation --> LoadValBatch[Load Validation Batch]
        LoadValBatch --> ValStep[validation_step]
        ValStep --> ValLoss[Compute Validation Loss]
        ValLoss --> MoreValBatches{More Val Batches?}
        MoreValBatches -->|Yes| LoadValBatch
        MoreValBatches -->|No| LogMetrics[Log Metrics]
    end
    
    LogMetrics --> SaveCheckpoint[save_checkpoint]
    SaveCheckpoint --> MoreEpochs{More Epochs?}
    MoreEpochs -->|Yes| InitEpoch
    MoreEpochs -->|No| End[End Training]
```

Sources: [verl/trainer/fsdp_sft_trainer.py:313-349](), [verl/trainer/fsdp_sft_trainer.py:252-286]()

## Configuration and Setup

The SFT trainer uses Hydra for configuration management with a structured configuration system:

| Configuration Section | Purpose | Key Parameters |
|----------------------|---------|----------------|
| `model` | Model configuration | `partial_pretrain`, `trust_remote_code`, `fsdp_config` |
| `data` | Data configuration | `train_files`, `val_files`, `train_batch_size`, `micro_batch_size` |
| `optim` | Optimizer configuration | `lr`, `betas`, `weight_decay`, `warmup_steps_ratio` |
| `trainer` | Training configuration | `total_epochs`, `project_name`, `experiment_name` |

The main entry point uses Hydra configuration loading:

```python
@hydra.main(config_path='config', config_name='sft_trainer', version_base=None)
def main(config):
    local_rank, rank, world_size = initialize_global_process_group()
    device_mesh = init_device_mesh(device_type='cuda', mesh_shape=(world_size,), mesh_dim_names=('dp',))
    trainer = FSDPSFTTrainer(config=config, device_mesh=device_mesh)
    trainer.fit()
```

Sources: [verl/trainer/fsdp_sft_trainer.py:359-369](), [verl/trainer/fsdp_sft_trainer.py:60-80]()

## Data Handling

The SFT training system uses `SFTDataset` for data loading with support for distributed training:

```mermaid
graph LR
    subgraph "Data Input"
        ParquetFiles[Parquet Files]
        TrainFiles[train_files]
        ValFiles[val_files]
    end
    
    subgraph "Dataset Processing"
        SFTDataset[SFTDataset]
        Tokenizer[HF Tokenizer]
        PromptKey[prompt_key]
        ResponseKey[response_key]
        MaxLength[max_length]
    end
    
    subgraph "Data Loading"
        TrainSampler[DistributedSampler]
        ValSampler[DistributedSampler]
        TrainLoader[Train DataLoader]
        ValLoader[Val DataLoader]
    end
    
    subgraph "Batch Processing"
        TensorDict[TensorDict]
        MicroBatches[Micro Batches]
        LossMask[Loss Mask]
    end
    
    ParquetFiles --> TrainFiles
    ParquetFiles --> ValFiles
    TrainFiles --> SFTDataset
    ValFiles --> SFTDataset
    
    SFTDataset --> Tokenizer
    SFTDataset --> PromptKey
    SFTDataset --> ResponseKey
    SFTDataset --> MaxLength
    
    SFTDataset --> TrainSampler
    SFTDataset --> ValSampler
    TrainSampler --> TrainLoader
    ValSampler --> ValLoader
    
    TrainLoader --> TensorDict
    TensorDict --> MicroBatches
    MicroBatches --> LossMask
```

The data loading process normalizes batch sizes across distributed processes and handles sequence masking for proper loss computation.

Sources: [verl/trainer/fsdp_sft_trainer.py:92-137](), [verl/trainer/fsdp_sft_trainer.py:81-91]()

## Model Management

The SFT trainer manages model initialization, FSDP wrapping, and optimization:

```mermaid
graph TB
    subgraph "Model Initialization"
        ModelPath[local_model_path]
        AutoConfig[AutoConfig.from_pretrained]
        InitContext[init_weight_context_manager]
        AutoModel[AutoModelForCausalLM.from_pretrained]
    end
    
    subgraph "FSDP Configuration"
        MixedPrecision[MixedPrecision]
        WrapPolicy[auto_wrap_policy]
        CPUOffload[CPU Offload]
        ShardingStrategy[FULL_SHARD]
    end
    
    subgraph "FSDP Wrapping"
        FSDPWrapper[FSDP Wrapper]
        DeviceMesh[DeviceMesh]
        SyncStates[sync_module_states]
        ParamInitFn[param_init_fn]
    end
    
    subgraph "Optimization"
        AdamW[AdamW Optimizer]
        CosineScheduler[Cosine LR Scheduler]
        GradClipping[Gradient Clipping]
    end
    
    ModelPath --> AutoConfig
    AutoConfig --> InitContext
    InitContext --> AutoModel
    
    AutoModel --> MixedPrecision
    MixedPrecision --> WrapPolicy
    WrapPolicy --> CPUOffload
    CPUOffload --> ShardingStrategy
    
    ShardingStrategy --> FSDPWrapper
    FSDPWrapper --> DeviceMesh
    FSDPWrapper --> SyncStates
    FSDPWrapper --> ParamInitFn
    
    FSDPWrapper --> AdamW
    AdamW --> CosineScheduler
    CosineScheduler --> GradClipping
```

The model management includes gradient checkpointing support and mixed precision training with bfloat16 parameters.

Sources: [verl/trainer/fsdp_sft_trainer.py:139-217](), [verl/trainer/fsdp_sft_trainer.py:171-194]()

## Loss Computation

The SFT trainer implements causal language modeling loss with proper sequence masking:

```mermaid
graph LR
    subgraph "Loss Computation Flow"
        InputBatch[Input Batch]
        LossMask[loss_mask]
        Labels[labels]
        ModelForward[Model Forward Pass]
        Logits[logits]
        ShiftLogits[Shift Logits]
        CrossEntropy[CrossEntropyLoss]
        MaskedLoss[Masked Loss]
        TokenBalance[Token Balancing]
        FinalLoss[Final Loss]
    end
    
    InputBatch --> LossMask
    InputBatch --> Labels
    InputBatch --> ModelForward
    ModelForward --> Logits
    Logits --> ShiftLogits
    Labels --> ShiftLogits
    ShiftLogits --> CrossEntropy
    CrossEntropy --> MaskedLoss
    LossMask --> MaskedLoss
    MaskedLoss --> TokenBalance
    TokenBalance --> FinalLoss
```

The loss computation includes optional token balancing across distributed processes and proper handling of sequence masking to compute loss only on relevant tokens.

Sources: [verl/trainer/fsdp_sft_trainer.py:218-250]()

## Checkpoint Management

The SFT trainer provides checkpoint saving functionality with support for both local and HDFS storage:

```mermaid
graph TB
    subgraph "Checkpoint Saving"
        SaveStep[save_checkpoint]
        FullStateDict[FullStateDictConfig]
        StateDict[FSDP State Dict]
        LocalPath[Local Path]
        SavePretrained[model.save_pretrained]
        TokenizerSave[tokenizer.save_pretrained]
        HDFSCopy[HDFS Copy]
        Barrier[Distributed Barrier]
    end
    
    SaveStep --> FullStateDict
    FullStateDict --> StateDict
    StateDict --> LocalPath
    LocalPath --> SavePretrained
    LocalPath --> TokenizerSave
    SavePretrained --> HDFSCopy
    TokenizerSave --> HDFSCopy
    HDFSCopy --> Barrier
```

The checkpoint management ensures only rank 0 saves the model state and handles optional HDFS uploading for distributed storage.

Sources: [verl/trainer/fsdp_sft_trainer.py:295-312]()

## Distributed Training Strategy

The SFT trainer leverages FSDP for efficient distributed training across multiple GPUs with specific configuration for optimal performance:

| FSDP Configuration | Value | Purpose |
|-------------------|--------|---------|
| `sharding_strategy` | `FULL_SHARD` | Full parameter sharding |
| `mixed_precision` | `bfloat16` params, `float32` reduce | Memory efficiency |
| `sync_module_states` | `True` | Synchronize parameters |
| `use_orig_params` | `False` | Use flattened parameters |
| `cpu_offload` | Optional | CPU parameter offloading |

The distributed training includes proper initialization of process groups and device mesh configuration for optimal GPU utilization.

Sources: [verl/trainer/fsdp_sft_trainer.py:184-194](), [verl/trainer/fsdp_sft_trainer.py:360-365]()

---

# Page: Experiment Management

# Experiment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile.ngc.vllm](docker/Dockerfile.ngc.vllm)
- [docker/Dockerfile.vemlp.vllm.te](docker/Dockerfile.vemlp.vllm.te)
- [examples/ppo_trainer/run_deepseek_megatron.sh](examples/ppo_trainer/run_deepseek_megatron.sh)
- [verl/utils/tracking.py](verl/utils/tracking.py)

</details>



The experiment management system in TinyZero provides unified tracking, logging, and environment management capabilities for distributed PPO training experiments. This system enables researchers to monitor training progress, manage hyperparameters, and track experimental results across multiple backend systems.

For information about the core training orchestration and configuration, see [Core Training System](#3). For details on training scripts and workflow execution, see [Training Workflows](#7).

## Unified Tracking System

The TinyZero experiment management system is built around the `Tracking` class, which provides a unified interface for logging experimental data to multiple backends simultaneously. This abstraction allows researchers to switch between different tracking systems without modifying their training code.

### Tracking Class Architecture

```mermaid
graph TB
    subgraph "Tracking Interface"
        TrackingClass["Tracking"]
        SupportedBackends["supported_backend = ['wandb', 'mlflow', 'console']"]
    end
    
    subgraph "Backend Implementations"
        WandbLogger["wandb logger"]
        MlflowAdapter["_MlflowLoggingAdapter"]
        LocalLogger["LocalLogger (console)"]
    end
    
    subgraph "Logging Operations"
        LogMethod["log(data, step, backend)"]
        DataTransform["_transform_params_to_json_serializable"]
        DictFlattener["_flatten_dict"]
    end
    
    subgraph "Configuration Processing"
        ConfigParams["config parameters"]
        MlflowParams["_compute_mlflow_params_from_objects"]
        JsonSerialization["JSON serialization"]
    end
    
    TrackingClass --> SupportedBackends
    TrackingClass --> WandbLogger
    TrackingClass --> MlflowAdapter
    TrackingClass --> LocalLogger
    
    LogMethod --> WandbLogger
    LogMethod --> MlflowAdapter
    LogMethod --> LocalLogger
    
    ConfigParams --> MlflowParams
    MlflowParams --> DataTransform
    DataTransform --> DictFlattener
    DictFlattener --> JsonSerialization
```

Sources: [verl/utils/tracking.py:24-63]()

### Backend Configuration

The tracking system supports three primary backends that can be used individually or in combination:

| Backend | Purpose | Configuration |
|---------|---------|---------------|
| `wandb` | Weights & Biases integration | Requires `WANDB_API_KEY` environment variable |
| `mlflow` | MLflow experiment tracking | Automatic run management with parameter logging |
| `console` | Local console logging | Uses `LocalLogger` for immediate feedback |

The `Tracking` class constructor accepts a `default_backend` parameter that can be either a string or list of strings to enable multiple backends simultaneously.

Sources: [verl/utils/tracking.py:27-57]()

## Configuration and Logging Setup

Training experiments are configured through YAML configuration files and environment variables. The logging configuration is integrated into the main training configuration system.

### Training Script Configuration

```mermaid
graph LR
    subgraph "Script Configuration"
        ShellScript["run_deepseek_megatron.sh"]
        ConfigArgs["--config-path=./config"]
        ConfigName["--config-name='ppo_megatron_trainer'"]
    end
    
    subgraph "Logging Parameters"
        LoggerBackends["trainer.logger=['console','wandb']"]
        ProjectName["trainer.project_name='verl_megatron_gsm8k_examples'"]
        ExperimentName["trainer.experiment_name='deepseek_llm_7b_function_rm'"]
    end
    
    subgraph "Data Configuration"
        TrainFiles["data.train_files"]
        ValFiles["data.val_files"]
        BatchSizes["data.train_batch_size=1024"]
    end
    
    subgraph "Model Configuration"
        ActorModel["actor_rollout_ref.model.path"]
        CriticModel["critic.model.path"]
        OptimParams["actor_rollout_ref.actor.optim.lr=2e-6"]
    end
    
    ShellScript --> ConfigArgs
    ShellScript --> LoggerBackends
    ShellScript --> ProjectName
    ShellScript --> ExperimentName
    
    LoggerBackends --> TrainFiles
    ProjectName --> ValFiles
    ExperimentName --> BatchSizes
    
    ConfigArgs --> ActorModel
    ConfigName --> CriticModel
    ConfigArgs --> OptimParams
```

Sources: [examples/ppo_trainer/run_deepseek_megatron.sh:25-27]()

### Parameter Serialization

The tracking system includes robust parameter serialization capabilities to handle complex configuration objects:

- **Dataclass Support**: Automatic conversion of dataclass objects using `dataclasses.asdict()`
- **Path Handling**: Conversion of `Path` objects to strings for JSON compatibility
- **Enum Processing**: Extraction of enum values using `.value` attribute
- **List Flattening**: Conversion of lists to dictionaries with indexed keys for MLflow compatibility

Sources: [verl/utils/tracking.py:79-96]()

## Environment Management

The experiment management system integrates with containerized environments to ensure reproducible experimental conditions.

### Docker Environment Setup

```mermaid
graph TB
    subgraph "Base Environment"
        BaseImage["nvcr.io/nvidia/pytorch:24.05-py3"]
        TorchVersion["torch==2.4.0"]
        CudaVersion["cu124"]
    end
    
    subgraph "Core Dependencies"
        Accelerate["accelerate"]
        Hydra["hydra-core"]
        TensorDict["tensordict"]
        Transformers["transformers<=4.46.0"]
    end
    
    subgraph "Distributed Computing"
        VllmEngine["vllm==0.6.3"]
        RayFramework["ray (via vllm)"]
        FlashAttention["flash-attn==2.7.0.post2"]
    end
    
    subgraph "Experiment Tracking"
        WandbPackage["wandb==0.18.7"]
        PySpy["py-spy"]
    end
    
    subgraph "High-Performance Computing"
        Apex["NVIDIA/apex"]
        TransformerEngine["TransformerEngine@v1.7"]
    end
    
    BaseImage --> TorchVersion
    TorchVersion --> CudaVersion
    
    BaseImage --> Accelerate
    BaseImage --> Hydra
    BaseImage --> TensorDict
    BaseImage --> Transformers
    
    CudaVersion --> VllmEngine
    VllmEngine --> RayFramework
    CudaVersion --> FlashAttention
    
    BaseImage --> WandbPackage
    BaseImage --> PySpy
    
    CudaVersion --> Apex
    FlashAttention --> TransformerEngine
```

Sources: [docker/Dockerfile.ngc.vllm:1-44](), [docker/Dockerfile.vemlp.vllm.te:13-42]()

### Environment Variables

Key environment variables for experiment management:

| Variable | Purpose | Usage |
|----------|---------|-------|
| `WANDB_API_KEY` | Weights & Biases authentication | Required for wandb backend |
| `CUDNN_PATH` | CUDA Deep Neural Network library path | Required for TransformerEngine |
| `MAX_JOBS` | Parallel compilation jobs | Controls resource usage during installation |

Sources: [verl/utils/tracking.py:42-44]()

## Logging and Metrics

The experiment tracking system provides standardized logging capabilities across all supported backends.

### Log Data Structure

The `log()` method accepts structured data with the following characteristics:

- **Step-based Logging**: Each log entry is associated with a training step
- **Backend Filtering**: Optional backend parameter to selectively log to specific systems
- **Metric Standardization**: Consistent data format across all backend implementations

### MLflow Integration

The MLflow adapter (`_MlflowLoggingAdapter`) provides specialized functionality for MLflow tracking:

- **Automatic Run Management**: Starts runs with experiment names
- **Parameter Flattening**: Converts nested configurations to flat key-value pairs
- **Metric Logging**: Step-based metric tracking with `mlflow.log_metrics()`

Sources: [verl/utils/tracking.py:65-70]()

### Console Logging

The console backend uses `LocalLogger` from the aggregate logger system to provide immediate feedback during training. This backend is particularly useful for debugging and development scenarios where external tracking systems are not available.

Sources: [verl/utils/tracking.py:54-57]()

## Practical Usage Examples

### Basic Tracking Setup

```python
# Initialize tracking with multiple backends
tracker = Tracking(
    project_name='verl_megatron_gsm8k_examples',
    experiment_name='deepseek_llm_7b_function_rm',
    default_backend=['console', 'wandb'],
    config=training_config
)

# Log training metrics
tracker.log({
    'train_loss': 0.045,
    'learning_rate': 2e-6,
    'kl_divergence': 0.001
}, step=1000)
```

### Configuration-based Logging

Training scripts use Hydra configuration overrides to specify logging parameters:

```bash
trainer.logger=['console','wandb'] \
trainer.project_name='verl_megatron_gsm8k_examples' \
trainer.experiment_name='deepseek_llm_7b_function_rm'
```

This approach allows for flexible experiment configuration without modifying training code.

Sources: [examples/ppo_trainer/run_deepseek_megatron.sh:25-27]()

---

# Page: Experiment Tracking

# Experiment Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/utils/tracking.py](verl/utils/tracking.py)

</details>



## Purpose and Scope

This document covers the experiment tracking system in TinyZero, which provides a unified interface for logging training metrics and experiment data to multiple backends including Weights & Biases (wandb), MLflow, and console output. The tracking system enables centralized monitoring and analysis of training runs across different distributed training strategies.

For information about the overall training orchestration that uses this tracking system, see [Core Training System](#3). For configuration options that control tracking behavior, see [Configuration System](#6).

## System Overview

The experiment tracking system is built around the `Tracking` class in [verl/utils/tracking.py:24-63](), which provides a unified interface for logging to multiple backends simultaneously. This allows researchers to capture training metrics consistently regardless of their preferred monitoring platform.

### Tracking System Architecture

```mermaid
graph TB
    subgraph "Training Components"
        RayPPOTrainer["RayPPOTrainer"]
        MainPPO["main_ppo"]
        Workers["Actor/Critic Workers"]
    end
    
    subgraph "Tracking Interface"
        TrackingClass["Tracking Class"]
        LogMethod["log() method"]
        InitMethod["__init__() method"]
    end
    
    subgraph "Backend Loggers"
        WandbLogger["wandb logger"]
        MlflowAdapter["_MlflowLoggingAdapter"]
        ConsoleLogger["LocalLogger"]
    end
    
    subgraph "External Services"
        WandbService["Weights & Biases"]
        MlflowService["MLflow Tracking"]
        ConsoleOutput["Console Output"]
    end
    
    RayPPOTrainer --> TrackingClass
    MainPPO --> TrackingClass
    Workers --> TrackingClass
    
    TrackingClass --> LogMethod
    TrackingClass --> InitMethod
    
    LogMethod --> WandbLogger
    LogMethod --> MlflowAdapter
    LogMethod --> ConsoleLogger
    
    WandbLogger --> WandbService
    MlflowAdapter --> MlflowService
    ConsoleLogger --> ConsoleOutput
```

Sources: [verl/utils/tracking.py:24-63]()

## Supported Backends

The tracking system supports three backends as defined in [verl/utils/tracking.py:25]():

| Backend | Description | Configuration |
|---------|-------------|---------------|
| `wandb` | Weights & Biases cloud logging | Requires `WANDB_API_KEY` environment variable |
| `mlflow` | MLflow experiment tracking | Automatically starts MLflow run |
| `console` | Local console output | Uses `LocalLogger` for terminal display |

### Backend Initialization Flow

```mermaid
graph LR
    subgraph "Initialization Process"
        Init["Tracking.__init__()"]
        ValidateBackend["Validate Backend"]
        SetupLoggers["Setup Logger Dict"]
    end
    
    subgraph "Wandb Setup"
        WandbCheck["Check WANDB_API_KEY"]
        WandbLogin["wandb.login()"]
        WandbInit["wandb.init()"]
    end
    
    subgraph "MLflow Setup"
        MlflowStart["mlflow.start_run()"]
        MlflowParams["mlflow.log_params()"]
        MlflowAdapter["_MlflowLoggingAdapter"]
    end
    
    subgraph "Console Setup"
        LocalLogger["LocalLogger"]
        ConsoleConfig["print_to_console=True"]
    end
    
    Init --> ValidateBackend
    ValidateBackend --> SetupLoggers
    
    SetupLoggers --> WandbCheck
    WandbCheck --> WandbLogin
    WandbLogin --> WandbInit
    
    SetupLoggers --> MlflowStart
    MlflowStart --> MlflowParams
    MlflowParams --> MlflowAdapter
    
    SetupLoggers --> LocalLogger
    LocalLogger --> ConsoleConfig
```

Sources: [verl/utils/tracking.py:27-57]()

## Configuration and Initialization

The `Tracking` class is initialized with project and experiment names, along with backend configuration:

```python
def __init__(self, project_name, experiment_name, default_backend: Union[str, List[str]] = 'console', config=None)
```

### Initialization Parameters

- `project_name`: Name of the overall project for organizing experiments
- `experiment_name`: Specific name for this training run
- `default_backend`: Single backend string or list of backends to use
- `config`: Configuration object that gets logged as experiment parameters

The initialization process validates backends against the supported list and sets up logger instances for each requested backend as shown in [verl/utils/tracking.py:27-57]().

## Logging Interface

The primary logging interface is the `log()` method which accepts structured data and step information:

```python
def log(self, data, step, backend=None)
```

### Logging Data Flow

```mermaid
graph TB
    subgraph "Data Input"
        TrainingMetrics["Training Metrics"]
        DataDict["data: Dict"]
        StepNumber["step: int"]
        BackendFilter["backend: Optional[List[str]]"]
    end
    
    subgraph "Log Method Processing"
        LogMethod["Tracking.log()"]
        IterateLoggers["Iterate self.logger.items()"]
        BackendCheck["Check backend filter"]
    end
    
    subgraph "Backend Dispatch"
        WandbLog["wandb.log()"]
        MlflowLog["mlflow.log_metrics()"]
        ConsoleLog["LocalLogger.log()"]
    end
    
    TrainingMetrics --> DataDict
    DataDict --> LogMethod
    StepNumber --> LogMethod
    BackendFilter --> LogMethod
    
    LogMethod --> IterateLoggers
    IterateLoggers --> BackendCheck
    
    BackendCheck --> WandbLog
    BackendCheck --> MlflowLog
    BackendCheck --> ConsoleLog
```

Sources: [verl/utils/tracking.py:59-62]()

## Backend-Specific Implementation

### MLflow Adapter

The `_MlflowLoggingAdapter` class provides a consistent interface for MLflow logging:

```python
class _MlflowLoggingAdapter:
    def log(self, data, step):
        import mlflow
        mlflow.log_metrics(metrics=data, step=step)
```

### Parameter Serialization

MLflow requires special handling for complex configuration objects. The system includes utilities for parameter transformation:

- `_compute_mlflow_params_from_objects()`: Converts configuration objects to MLflow-compatible format
- `_transform_params_to_json_serializable()`: Handles dataclasses, enums, and nested structures
- `_flatten_dict()`: Flattens nested dictionaries with separator-based keys

### Configuration Transformation Pipeline

```mermaid
graph LR
    subgraph "Input Objects"
        ConfigObj["Config Object"]
        DataclassObj["Dataclass"]
        NestedDict["Nested Dict"]
        EnumValue["Enum Value"]
    end
    
    subgraph "Transformation Steps"
        Transform["_transform_params_to_json_serializable()"]
        Flatten["_flatten_dict()"]
        Serialize["JSON Serializable"]
    end
    
    subgraph "Output Format"
        FlatDict["Flattened Dict"]
        MLflowParams["MLflow Parameters"]
    end
    
    ConfigObj --> Transform
    DataclassObj --> Transform
    NestedDict --> Transform
    EnumValue --> Transform
    
    Transform --> Flatten
    Flatten --> Serialize
    Serialize --> FlatDict
    FlatDict --> MLflowParams
```

Sources: [verl/utils/tracking.py:72-103]()

## Integration with Training System

The tracking system is integrated into the training pipeline through the main training components. Training metrics, loss values, and performance statistics are logged at regular intervals during the PPO training process.

### Training Integration Points

```mermaid
graph TB
    subgraph "Training Flow"
        TrainingLoop["Training Loop"]
        MetricsCollection["Metrics Collection"]
        StepComplete["Step Complete"]
    end
    
    subgraph "Tracking Integration"
        TrackingInstance["Tracking Instance"]
        LogCall["tracking.log()"]
        BackendDispatch["Backend Dispatch"]
    end
    
    subgraph "Logged Metrics"
        LossMetrics["Loss Values"]
        RewardMetrics["Reward Scores"]
        PerformanceMetrics["Performance Stats"]
        ModelMetrics["Model Metrics"]
    end
    
    TrainingLoop --> MetricsCollection
    MetricsCollection --> StepComplete
    StepComplete --> TrackingInstance
    
    TrackingInstance --> LogCall
    LogCall --> BackendDispatch
    
    LossMetrics --> LogCall
    RewardMetrics --> LogCall
    PerformanceMetrics --> LogCall
    ModelMetrics --> LogCall
```

Sources: [verl/utils/tracking.py:1-104]()

The tracking system provides essential observability for the distributed training process, enabling researchers to monitor training progress, debug issues, and compare different experimental configurations across multiple backends simultaneously.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_digit_completion.yml](.github/workflows/e2e_digit_completion.yml)
- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)
- [.github/workflows/model.yml](.github/workflows/model.yml)
- [.github/workflows/ray_test.yml](.github/workflows/ray_test.yml)
- [.github/workflows/yapf_format.yml](.github/workflows/yapf_format.yml)
- [tests/model/test_transformer.py](tests/model/test_transformer.py)
- [verl/models/llama/megatron/modeling_llama_megatron.py](verl/models/llama/megatron/modeling_llama_megatron.py)
- [verl/utils/megatron/tensor_parallel.py](verl/utils/megatron/tensor_parallel.py)
- [verl/utils/torch_functional.py](verl/utils/torch_functional.py)

</details>



This guide provides essential information for developers contributing to the TinyZero project. It covers development environment setup, testing practices, code style guidelines, and continuous integration workflows. TinyZero is a reproduction of DeepSeek R1 Zero capabilities using the veRL framework for countdown and mathematical reasoning tasks. For detailed information about the architecture and components of TinyZero, see [Core Training System](#3) and [Distributed Training Strategies](#4).

## Development Environment Setup

To contribute to TinyZero, you'll need to set up a proper development environment with the following components.

```mermaid
flowchart TD
    subgraph "Development Environment"
        Python["Python 3.x"] --> PyTorch["PyTorch 2.x"]
        PyTorch --> FlashAttention["Flash Attention 2.x"]
        Python --> Ray["Ray 2.10+"]
        Python --> VLLM["VLLM 0.6.3+"]
        Python --> Transformers["Transformers Library"]
        Python --> TensorDict["TensorDict"]
        Python --> DevTools["Development Tools"]
        DevTools --> YAPF["YAPF Formatter"]
        DevTools --> Pytest["Pytest"]
    end
```

Sources: `.github/workflows/e2e_digit_completion.yml`, `.github/workflows/e2e_gsm8k.yml`, `.github/workflows/yapf_format.yml`

### Prerequisites

1. Python 3.x (CI uses Python 3.12)
2. CUDA-compatible GPU environment (CUDA 12.4 recommended)
3. Git

### Installation for Development

Clone the repository and install in development mode:

```bash
git clone https://github.com/Jiayi-Pan/TinyZero
cd TinyZero
pip install -e .[test]
```

This installs the package in development mode with testing dependencies. For Flash Attention support, you may need to install it separately:

```bash
pip install flash-attn --no-build-isolation
```

The CI environment uses a Docker container with all dependencies pre-installed:

```
verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3
```

## Code Structure

TinyZero organizes its codebase into several key components focusing on reinforcement learning for language models, particularly through a distributed training framework.

```mermaid
flowchart TD
    subgraph "TinyZero Code Structure"
        verl["verl/"] --> models["models/"]
        verl --> utils["utils/"]
        verl --> ray["ray/"]
        verl --> ppo["ppo/"]
        verl --> trainer["trainer/"]
        
        models --> llama["llama/"]
        models --> mistral["mistral/"]
        
        llama --> megatron["megatron/modeling_llama_megatron.py"]
        
        utils --> torch_f["torch_functional.py"]
        utils --> megatron_utils["megatron/"]
        
        megatron_utils --> tensor_p["tensor_parallel.py"]
        megatron_utils --> sequence_p["sequence_parallel.py"]
        
        tests["tests/"] --> e2e["e2e/"]
        tests --> model_tests["model/"]
        tests --> ray_tests["ray/"]
    end
```

Sources: `verl/utils/torch_functional.py`, `verl/models/llama/megatron/modeling_llama_megatron.py`, `verl/utils/megatron/tensor_parallel.py`

## Testing Framework

TinyZero has a comprehensive testing infrastructure using pytest with various levels of testing from unit tests to end-to-end training workflows.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        pytest["Pytest"] --> unit["Unit Tests"]
        pytest --> model["Model Tests"]
        pytest --> ray["Ray Tests"]
        pytest --> e2e["End-to-End Tests"]
        
        unit --> utils_test["Utils Tests"]
        unit --> torch_func["torch_functional Tests"]
        
        model --> transformer_test["test_transformer.py"]
        model --> rmpad["RmPad Optimization Tests"]
        model --> flash_attn["Flash Attention Tests"]
        
        ray --> worker["Worker Tests"]
        ray --> resource["Resource Management Tests"]
        
        e2e --> gsm8k["GSM8k Tests"]
        e2e --> digit["Digit Completion Tests"]
        
        gsm8k --> func_rm["Function RM Tests"]
        gsm8k --> model_rm["Model RM Tests"]
        gsm8k --> ulysses["Ulysses SP Tests"]
        gsm8k --> seq_balance["Sequence Balancing Tests"]
        
        digit --> ray_trainer["Ray Trainer Tests"]
    end
```

Sources: `.github/workflows/e2e_gsm8k.yml`, `.github/workflows/e2e_digit_completion.yml`, `.github/workflows/model.yml`, `.github/workflows/ray_test.yml`, `tests/model/test_transformer.py`

### Running Tests

To run the tests, use the following commands:

#### Unit and Model Tests

```bash
# Run model tests
pytest -s tests/model/test_transformer.py

# Run Ray-specific tests
cd tests/ray
pytest -s -x --ignore=test_check_worker_alive.py --ignore=test_rvdz.py .
```

#### End-to-End Tests

For end-to-end tests, TinyZero provides several bash scripts in the `tests/e2e/` directory:

```bash
# Prepare test datasets (for GSM8k tests)
python examples/data_preprocess/gsm8k.py

# Run GSM8k tests with function reward model
bash tests/e2e/run_qwen_gsm8k_function_rm.sh

# Run GSM8k tests with model reward model
bash tests/e2e/run_qwen_gsm8k_model_rm.sh

# Run GSM8k tests with sequence balancing
bash tests/e2e/run_qwen_gsm8k_model_rm_seq_balance.sh

# Run digit completion test
bash tests/e2e/run_ray_trainer.sh
```

End-to-end tests verify the complete training pipelines and require significant computational resources (typically 8 GPUs on L20 instances).

## Model Testing

TinyZero includes specific tests for the transformer models to ensure they function correctly with various configurations and optimizations.

```mermaid
flowchart TD
    subgraph "Model Testing Flow"
        start["Start Test"] --> config["Create Test Configurations"]
        config --> init["Initialize Model with Flash Attention"]
        init --> inputs["Create Test Inputs with Random Masks"]
        inputs --> rmpad["Apply RmPad Optimization"]
        rmpad --> forward["Run Forward Pass"]
        forward --> logits["Compute Logits"]
        logits --> pad["Pad Results Back"]
        pad --> verify["Verify Against Non-RmPad Version"]
        verify --> next{"More Configs?"}
        next -- "Yes" --> config
        next -- "No" --> end["End Test"]
    end
```

Sources: `tests/model/test_transformer.py`

The model testing suite tests various model architectures (LLaMA, Mistral, Gemma, Qwen2) with Flash Attention integration and right-matrix padding (rmpad) optimization. The tests verify that:

1. Models with RmPad optimization produce the same results as standard models
2. Flash Attention 2 integration works correctly
3. Log probability computation is accurate with and without padding
4. Value models (critic) produce correct outputs

```mermaid
classDiagram
    class test_hf_casual_models {
        +create_random_mask()
        +compute_position_id_with_mask()
        +unpad_input()
        +log_probs_from_logits_all_rmpad()
        +masked_mean()
    }
    
    class test_hf_value_models {
        +create_random_mask()
        +compute_position_id_with_mask()
        +unpad_input()
        +pad_input()
        +masked_mean()
    }
```

Sources: `tests/model/test_transformer.py`

## Code Style and Formatting

TinyZero uses YAPF for code formatting to maintain consistent coding style across the project. The formatting style is defined in `.style.yapf`.

### Running YAPF

To check code formatting without making changes:

```bash
yapf -r -vv -d --style=./.style.yapf verl tests examples
```

To format your code in-place:

```bash
yapf -r -i --style=./.style.yapf verl tests examples
```

The CI pipeline includes a YAPF check that will fail if code is not properly formatted:

```mermaid
flowchart LR
    subgraph "YAPF Workflow"
        pr["Pull Request"] --> checkout["Checkout Code"]
        checkout --> setup["Setup Python 3.12"]
        setup --> install["Install YAPF"]
        install --> check["Run YAPF Check"]
        check -- "Passes" --> success["PR Ready for Review"]
        check -- "Fails" --> fail["Format Code and Update PR"]
    end
```

Sources: `.github/workflows/yapf_format.yml`

## Continuous Integration

TinyZero uses GitHub Actions for continuous integration. The following workflows are defined:

| Workflow | Purpose | Trigger | Environment |
|----------|---------|---------|-------------|
| `yapf_format.yml` | Check code formatting | PRs with Python changes | Ubuntu |
| `e2e_gsm8k.yml` | Test GSM8k training | PRs with Python changes | GPU (L20-1) |
| `e2e_digit_completion.yml` | Test digit completion | PRs with Python changes | GPU (L20-0) |
| `model.yml` | Test model implementation | PRs with Python changes | GPU (L20-1) |
| `ray_test.yml` | Test Ray components | PRs with Python changes | GPU (L20-0) |

Sources: `.github/workflows/yapf_format.yml`, `.github/workflows/e2e_gsm8k.yml`, `.github/workflows/e2e_digit_completion.yml`, `.github/workflows/model.yml`, `.github/workflows/ray_test.yml`

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        pr["Pull Request"] --> yapf["YAPF Check"]
        pr --> tests["Run Tests"]
        
        tests --> ray_test["Ray Tests"]
        tests --> model_test["Model Tests"]
        tests --> e2e_tests["End-to-End Tests"]
        
        e2e_tests --> gsm8k["GSM8k Training"]
        gsm8k --> func_rm["Function RM"]
        gsm8k --> model_rm["Model RM"]
        gsm8k --> no_rmpad["No RmPad Tests"]
        gsm8k --> ulysses["Ulysses SP Tests"]
        gsm8k --> seq_balance["Sequence Balancing"]
        
        e2e_tests --> digit["Digit Completion"]
        
        yapf -- "Pass" --> merge_ready["Ready for Review"]
        ray_test -- "Pass" --> merge_ready
        model_test -- "Pass" --> merge_ready
        e2e_tests -- "Pass" --> merge_ready
    end
```

Sources: `.github/workflows/e2e_gsm8k.yml`, `.github/workflows/e2e_digit_completion.yml`, `.github/workflows/model.yml`, `.github/workflows/ray_test.yml`

Each workflow runs in a containerized environment with all dependencies pre-installed. The GSM8k workflow is particularly comprehensive, testing multiple configurations:

1. Function reward model with and without RmPad
2. Model reward model with and without RmPad
3. Ulysses sequence parallelism (SP=2)
4. Dynamic batch size with sequence balancing

## Model Implementation and Testing

TinyZero includes optimized model implementations with support for distributed training strategies like Megatron-style tensor parallelism.

### Key Model Components

```mermaid
classDiagram
    class ParallelLlamaModel {
        +embed_tokens: VocabParallelEmbedding
        +layers: ModuleList
        +norm: ParallelLlamaRMSNorm
        +_prepare_decoder_attention_mask()
        +forward(input_ids, attention_mask, position_ids)
    }
    
    class ParallelLlamaForCausalLM {
        +model: ParallelLlamaModel
        +lm_head: ColumnParallelLinear
        +forward(input_ids, attention_mask, position_ids)
    }
    
    class ParallelLlamaModelRmPad {
        +embed_tokens: VocabParallelEmbedding
        +layers: ModuleList
        +norm: ParallelLlamaRMSNorm
        +forward(input_ids, position_ids, indices, cu_seqlens, max_seqlen_in_batch)
    }
    
    class ParallelLlamaForCausalLMRmPad {
        +model: ParallelLlamaModelRmPad
        +lm_head: ColumnParallelLinear
        +_init_head()
        +_forward_head(hidden_states)
        +forward(input_ids, attention_mask, position_ids)
    }
    
    class ParallelLlamaForValueRmPad {
        +_init_head()
        +_forward_head(hidden_states)
        +forward(input_ids, attention_mask, position_ids)
    }
    
    class ParallelLlamaModelRmPadPP {
        +embed_tokens: VocabParallelEmbedding
        +layers: ModuleList
        +norm: ParallelLlamaRMSNorm
        +set_input_tensor(input_tensor)
        +forward(input_ids, position_ids, indices, cu_seqlens, max_seqlen_in_batch)
    }
    
    class ParallelLlamaForCausalLMRmPadPP {
        +model: ParallelLlamaModelRmPadPP
        +lm_head: ColumnParallelLinear
        +set_input_tensor(input_tensor)
        +_init_head()
        +_forward_head(hidden_states)
        +forward(input_ids, attention_mask, position_ids)
    }
    
    ParallelLlamaForCausalLM --> ParallelLlamaModel
    ParallelLlamaForCausalLMRmPad --> ParallelLlamaModelRmPad
    ParallelLlamaForValueRmPad --|> ParallelLlamaForCausalLMRmPad
    ParallelLlamaForCausalLMRmPadPP --> ParallelLlamaModelRmPadPP
    ParallelLlamaForValueRmPadPP --|> ParallelLlamaForCausalLMRmPadPP
```

Sources: `verl/models/llama/megatron/modeling_llama_megatron.py`

The model implementations include optimizations like:

1. **Remove Padding (RmPad)**: Optimizing computation by removing padding tokens using `unpad_input` and `pad_input` from Flash Attention
2. **Tensor Parallelism (TP)**: Distributing model layers across multiple GPUs using `VocabParallelEmbedding` and `ColumnParallelLinear`
3. **Sequence Parallelism (SP)**: Parallelizing across the sequence dimension with `scatter_to_sequence_parallel_region` and `gather_from_sequence_parallel_region`
4. **Pipeline Parallelism (PP)**: Splitting the model across multiple GPUs in a pipeline with `set_input_tensor` for communication

### Testing Model Components

The model testing framework verifies:

1. Correctness of forward pass outputs with and without RmPad optimization
2. Compatibility with Flash Attention 2
3. Proper handling of attention masks and position IDs
4. Logit computation with and without padding
5. Log probability computation accuracy

```mermaid
flowchart TD
    subgraph "Model Test Components"
        config["Test Configs<br/>LlamaConfig<br/>MistralConfig<br/>GemmaConfig<br/>Qwen2Config"]
        
        causal["test_hf_casual_models()"]
        value["test_hf_value_models()"]
        
        causal --> create_mask["create_random_mask()"]
        causal --> position_id["compute_position_id_with_mask()"]
        causal --> unpad["unpad_input()"]
        causal --> logits_rmpad["model(input_ids_rmpad)"]
        causal --> logits_orig["model(input_ids, attention_mask)"]
        causal --> log_probs["log_probs_from_logits_all_rmpad()"]
        causal --> verify["torch.testing.assert_close()"]
        
        value --> create_mask
        value --> position_id
        value --> unpad
        value --> value_rmpad["model(input_ids_rmpad)"]
        value --> value_orig["model(input_ids, attention_mask)"]
        value --> pad["pad_input()"]
        value --> verify
    end
```

Sources: `tests/model/test_transformer.py`

## Tensor Operations

TinyZero includes custom PyTorch tensor operations for efficient training, particularly for removing padding and computing probabilities.

```mermaid
classDiagram
    class torch_functional {
        +logprobs_from_logits(logits, labels)
        +logprobs_from_logits_flash_attn(logits, labels)
        +logprobs_from_logits_naive(logits, labels)
        +masked_sum(values, mask, axis)
        +masked_mean(values, mask, axis)
        +masked_var(values, mask, unbiased)
        +masked_whiten(values, mask, shift_mean)
        +get_eos_mask(response_id, eos_token)
        +log_probs_from_logits_response(input_ids, logits, response_length)
        +log_probs_from_logits_response_rmpad(input_ids, attention_mask, logits_rmpad, response_length)
        +log_probs_from_logits_all_rmpad(input_ids_rmpad, logits_rmpad, indices, batch_size, seqlen, response_length)
        +get_cosine_schedule_with_warmup(optimizer, num_warmup_steps, num_training_steps)
        +get_constant_schedule_with_warmup(optimizer, num_warmup_steps)
    }
    
    class tensor_parallel {
        +update_kwargs_with_config(dictionary, config)
        +get_default_kwargs_for_model_parallel_config()
        +get_default_model_parallel_config()
        +get_common_default_kwargs_for_parallel_linear()
        +get_default_kwargs_for_column_parallel_linear()
        +get_default_kwargs_for_row_parallel_linear()
        +get_default_kwargs_for_parallel_embedding()
        +is_tensor_parallel_param(param)
        +vocab_parallel_entropy(vocab_parallel_logits)
        +vocab_parallel_log_probs_from_logits(logits, labels)
        +vocab_parallel_log_probs_from_logits_response_rmpad(input_ids, attention_mask, logits_rmpad, response_length)
        +vocab_parallel_compute_entropy_loss(logits, eos_mask)
    }
```

Sources: `verl/utils/torch_functional.py`, `verl/utils/megatron/tensor_parallel.py`

Key utility functions include:

- `logprobs_from_logits`: Compute log probabilities from logits, with optimized Flash Attention implementation when available
- `masked_mean`: Compute mean of tensor with masked values for accurate loss computation
- `masked_var`: Compute variance of tensor with masked values with optional Bessel correction
- `log_probs_from_logits_response_rmpad`: Compute response log probabilities with efficient padding removal
- `log_probs_from_logits_all_rmpad`: Compute log probabilities for all tokens with RmPad optimization
- `get_cosine_schedule_with_warmup`: Learning rate scheduling with warmup and cosine decay
- `vocab_parallel_entropy`: Compute entropy when logits are sharded across tensor parallel ranks
- `vocab_parallel_log_probs_from_logits`: Compute log probabilities with tensor-parallel distributed logits

These utilities are optimized for memory efficiency and compatibility with distributed training strategies including tensor parallelism and sequence parallelism.

## Performance Optimization

The codebase includes several performance optimizations for large-scale training:

```mermaid
flowchart TD
    subgraph "Performance Optimizations"
        rmpad["Remove Padding<br/>(RmPad)"] --> faster["Faster Computation"]
        rmpad --> less_waste["Eliminate Wasted Computation"]
        rmpad --> unpad["unpad_input/pad_input"]
        
        tp["Tensor Parallelism<br/>(TP)"] --> model_shard["Model Parameter Sharding"]
        model_shard --> reduced_mem["Reduced Memory Per GPU"]
        tp --> vocab_parallel["VocabParallelEmbedding"]
        tp --> column_parallel["ColumnParallelLinear"]
        
        sp["Sequence Parallelism<br/>(SP)"] --> seq_shard["Sequence Dimension Sharding"]
        seq_shard --> higher_bs["Higher Batch Size"]
        sp --> scatter["scatter_to_sequence_parallel_region"]
        sp --> gather["gather_from_sequence_parallel_region"]
        
        pp["Pipeline Parallelism<br/>(PP)"] --> layer_dist["Layer Distribution"]
        layer_dist --> bigger_models["Support for Bigger Models"]
        pp --> pp_ranks["Pipeline Model Parallel Ranks"]
        pp --> vpp["Virtual Pipeline Parallelism"]
        
        flash["Flash Attention 2"] --> efficient["Efficient Attention"]
        efficient --> less_mem["Lower Memory Usage"]
        flash --> flash_impl["flash_attn_varlen_func"]
    end
```

Sources: `verl/models/llama/megatron/modeling_llama_megatron.py`, `verl/utils/megatron/tensor_parallel.py`, `verl/utils/megatron/sequence_parallel.py`

The implementation includes specialized model variants for each optimization:

| Model Class | Optimizations | Purpose |
|-------------|--------------|---------|
| `ParallelLlamaForCausalLM` | Tensor Parallelism | Basic TP-only implementation |
| `ParallelLlamaForCausalLMRmPad` | TP + RmPad | Memory-efficient implementation |
| `ParallelLlamaForValueRmPad` | TP + RmPad for Critic | Value function estimation |
| `ParallelLlamaForCausalLMRmPadPP` | TP + RmPad + PP | Full distributed training |
| `ParallelLlamaForValueRmPadPP` | TP + RmPad + PP for Critic | Distributed value function |

Sources: `verl/models/llama/megatron/modeling_llama_megatron.py`

## Contributing Workflow

When contributing to TinyZero, follow these steps:

1. **Fork and clone** the repository
2. **Create a branch** for your feature or bugfix
3. **Implement your changes** following the code style guidelines
4. **Run tests** locally to ensure your changes don't break existing functionality
5. **Format your code** with YAPF
6. **Submit a pull request** with a clear description of the changes and their purpose
7. **Address review comments** and make necessary adjustments
8. Once approved, your changes will be **merged** into the main branch

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_digit_completion.yml](.github/workflows/e2e_digit_completion.yml)
- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)
- [.github/workflows/model.yml](.github/workflows/model.yml)
- [tests/model/test_transformer.py](tests/model/test_transformer.py)
- [tests/ray/check_worker_alive/main.py](tests/ray/check_worker_alive/main.py)
- [tests/ray/test_data_transfer.py](tests/ray/test_data_transfer.py)
- [tests/ray/test_driverfunc_to_worker.py](tests/ray/test_driverfunc_to_worker.py)
- [tests/ray/test_rvdz.py](tests/ray/test_rvdz.py)
- [verl/models/llama/megatron/modeling_llama_megatron.py](verl/models/llama/megatron/modeling_llama_megatron.py)
- [verl/utils/megatron/tensor_parallel.py](verl/utils/megatron/tensor_parallel.py)
- [verl/utils/torch_functional.py](verl/utils/torch_functional.py)

</details>



This page documents the testing infrastructure and methodologies used in the TinyZero repository. It explains how tests are structured, executed, and automated within the project's continuous integration (CI) pipeline. For information about code style guidelines, see [Code Style and Formatting](#8.2).

## Testing Architecture

The TinyZero testing framework consists of end-to-end tests, model-specific tests, and a CI system that automates test execution. The framework ensures that code changes don't introduce regressions and that the system behaves correctly across different configurations.

### Test Types and Structure

```mermaid
flowchart TD
    TestingFramework["Testing Framework"] --> UnitTests["Unit Tests"]
    TestingFramework --> E2ETests["End-to-End Tests"]
    TestingFramework --> CISystem["CI System"]
    
    UnitTests --> ModelTests["Model Tests<br>tests/model/test_transformer.py"]
    UnitTests --> UtilTests["Utility Tests"]
    
    E2ETests --> GSM8kTests["GSM8k Tests<br>tests/e2e/run_qwen_gsm8k*.sh"]
    E2ETests --> DigitCompletionTests["Digit Completion Tests<br>tests/e2e/run_ray_trainer.sh"]
    
    CISystem --> GithubActions["GitHub Actions"]
    GithubActions --> GSM8kWorkflow["GSM8k Workflow<br>.github/workflows/e2e_gsm8k.yml"]
    GithubActions --> DigitCompletionWorkflow["Digit Completion Workflow<br>.github/workflows/e2e_digit_completion.yml"]
    GithubActions --> ModelWorkflow["Model Workflow<br>.github/workflows/model.yml"]
```

Sources: [.github/workflows/e2e_gsm8k.yml](), [.github/workflows/e2e_digit_completion.yml](), [.github/workflows/model.yml](), [tests/model/test_transformer.py]()

## Continuous Integration System

TinyZero utilizes GitHub Actions for continuous integration. The CI system automatically runs tests when changes are pushed to the main branch or when a pull request is created, ensuring code changes maintain system integrity.

### CI Workflow

```mermaid
flowchart TD
    PR["Pull Request"] --> Trigger["Trigger Workflows"]
    Trigger --> GSM8kWorkflow["GSM8k Workflow"]
    Trigger --> DigitCompletionWorkflow["Digit Completion Workflow"]
    Trigger --> ModelWorkflow["Model Workflow"]
    
    GSM8kWorkflow --> InstallRepo["Install Repository"]
    GSM8kWorkflow --> PrepareData["Prepare GSM8k Dataset"]
    GSM8kWorkflow --> RunTests["Run E2E Tests"]
    
    DigitCompletionWorkflow --> InstallRepo2["Install Repository"]
    DigitCompletionWorkflow --> RunDigitTests["Run Digit Completion Tests"]
    
    ModelWorkflow --> InstallRepo3["Install Repository"]
    ModelWorkflow --> RunModelTests["Run Model Tests"]
    
    RunTests --> Test1["Function RM with rmpad"]
    RunTests --> Test2["Function RM without rmpad"]
    RunTests --> Test3["Model RM with rmpad"]
    RunTests --> Test4["Model RM without rmpad"]
    RunTests --> Test5["Model RM with Ulysses SP=2"]
    RunTests --> Test6["Model RM with dynamic batch size"]
```

Sources: [.github/workflows/e2e_gsm8k.yml:42-66](), [.github/workflows/e2e_digit_completion.yml:39-42](), [.github/workflows/model.yml:37-43]()

The CI workflows are defined in the `.github/workflows/` directory:

1. **e2e_gsm8k.yml**: Runs end-to-end tests for GSM8k training scenarios
2. **e2e_digit_completion.yml**: Runs end-to-end tests for digit completion tasks
3. **model.yml**: Tests model implementation, particularly focusing on padding removal optimizations

Each workflow runs on self-hosted runners with GPU access and uses a Docker container with pre-installed dependencies.

## End-to-End Tests

End-to-end tests verify the entire training pipeline, from data preparation to model training and evaluation. These tests ensure all components work together correctly under different configurations.

### GSM8k Tests

The GSM8k tests validate the training pipeline on the GSM8k math problem-solving dataset. These tests run through various configurations:

| Test Configuration | Description | Script |
|-------------------|-------------|--------|
| Function RM with rmpad | Tests function reward model with padding removal | tests/e2e/run_qwen_gsm8k_function_rm.sh |
| Function RM without rmpad | Tests function reward model without padding removal | tests/e2e/run_qwen_gsm8k_function_rm_no_rmpad.sh |
| Model RM with rmpad | Tests model reward model with padding removal | tests/e2e/run_qwen_gsm8k_model_rm.sh |
| Model RM without rmpad | Tests model reward model without padding removal | tests/e2e/run_qwen_gsm8k_model_rm_no_rmpad.sh |
| Model RM with Ulysses SP=2 | Tests model reward model with sequence parallelism | tests/e2e/run_qwen_gsm8k_model_rm_ulysses.sh |
| Model RM with dynamic batch size | Tests model reward model with dynamic batching | tests/e2e/run_qwen_gsm8k_model_rm_seq_balance.sh |

Sources: [.github/workflows/e2e_gsm8k.yml:43-66]()

### Digit Completion Tests

The digit completion tests verify the training pipeline on a simpler digit completion task, providing a faster test to catch basic issues in the training pipeline. These tests are run using the `tests/e2e/run_ray_trainer.sh` script.

Sources: [.github/workflows/e2e_digit_completion.yml:39-42]()

## Model Tests

Model tests verify that transformer models work correctly, with a particular focus on optimization techniques like padding removal (rmpad).

### Model Testing Process

```mermaid
flowchart TD
    ModelTest["Model Test<br>test_transformer.py"] --> ConfigureModels["Configure Test Models<br>LLaMA, Mistral, Gemma, Qwen2"]
    ConfigureModels --> TestCausal["Test Causal Models<br>test_hf_casual_models()"]
    ConfigureModels --> TestValue["Test Value Models<br>test_hf_value_models()"]
    
    TestCausal --> CreateInputs["Create random inputs and masks"]
    CreateInputs --> GenLogits["Generate logits with padding"]
    CreateInputs --> GenLogitsRmpad["Generate logits with removed padding"]
    GenLogits --> CompareLogits["Compare log probabilities"]
    GenLogitsRmpad --> CompareLogits
    
    TestValue --> CreateValueInputs["Create value model inputs"]
    CreateValueInputs --> GenValueLogits["Generate value logits with padding"]
    CreateValueInputs --> GenValueLogitsRmpad["Generate value logits with removed padding"]
    GenValueLogits --> CompareValueLogits["Compare mean values"]
    GenValueLogitsRmpad --> CompareValueLogits
```

Sources: [tests/model/test_transformer.py:32-141]()

The main model test file is `tests/model/test_transformer.py`, which includes tests for:

1. **Causal language models** (LLaMA, Mistral, Gemma, Qwen2):
   - Creates random input IDs and attention masks
   - Generates logits with standard padding
   - Generates logits with removed padding
   - Compares log probabilities to ensure consistency

2. **Value models**:
   - Similar process but for models that output scalar values
   - Tests ensure consistency between padded and unpadded implementations

These tests are critical for ensuring that memory optimizations like padding removal don't affect model accuracy or behavior.

## Testing Utilities

TinyZero includes several utility functions to support testing, particularly for handling tensors and calculating metrics:

| Utility Type | Functions | Purpose |
|--------------|-----------|---------|
| Masked operations | `masked_mean`, `masked_var`, `masked_sum` | Calculate statistics on tensors with masked values |
| Log probability calculation | `logprobs_from_logits`, `log_probs_from_logits_all_rmpad` | Calculate log probabilities from model logits |
| Padding utilities | `pad_sequence_to_length`, `remove_pad_token` | Handle padding in tensors |
| Entropy calculations | `entropy_from_logits` | Calculate entropy from model logits |

Sources: [verl/utils/torch_functional.py:102-137](), [verl/utils/torch_functional.py:49-83](), [verl/utils/torch_functional.py:209-281](), [verl/utils/torch_functional.py:95-99]()

These utilities are essential for implementing tests that verify model behavior, especially when comparing different optimization techniques.

## Running Tests

### Running Tests Locally

To run tests locally, follow these steps:

1. Install the repository with test dependencies:
   ```bash
   pip install -e .[test]
   ```

2. To run model tests:
   ```bash
   pytest -s tests/model/test_transformer.py
   ```

3. To run end-to-end tests, use the scripts in the `tests/e2e/` directory:
   ```bash
   bash tests/e2e/run_ray_trainer.sh
   ```

### Running Tests in CI

Tests are automatically run in CI when:

1. Changes are pushed to the main branch
2. A pull request is created against the main branch

The CI system only runs tests when Python files or workflow files change, to avoid unnecessary test runs. This is configured in the workflow trigger definitions.

Sources: [.github/workflows/e2e_gsm8k.yml:3-18](), [.github/workflows/e2e_digit_completion.yml:3-18](), [.github/workflows/model.yml:3-18]()

## Testing for Distributed Systems

TinyZero uses specific tests to validate its distributed training capabilities, particularly for tensor parallelism and sequence parallelism optimizations.

### Megatron Integration Testing

A significant part of the testing framework verifies correct integration with Megatron for distributed training strategies. The tests ensure that:

1. Tensor-parallel models produce correct outputs
2. Sequence parallelism works correctly with padding removal
3. Operations like log probability calculation work correctly with sharded vocabulary

Sources: [verl/models/llama/megatron/modeling_llama_megatron.py:215-276](), [verl/utils/megatron/tensor_parallel.py:100-184]()

## Conclusion

The testing framework in TinyZero ensures the codebase remains reliable and that optimizations don't affect model accuracy. By combining model tests and end-to-end tests with a robust CI system, the framework catches issues early in the development process and ensures that distributed training optimizations work correctly.

---

# Page: Code Style and Formatting

# Code Style and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ray_test.yml](.github/workflows/ray_test.yml)
- [.github/workflows/yapf_format.yml](.github/workflows/yapf_format.yml)

</details>



This page documents the code style guidelines and formatting tools used in the TinyZero repository to maintain consistent code quality and readability across the codebase.

## Overview

TinyZero uses automated style enforcement to ensure all contributors follow the same coding standards without requiring manual style reviews. The primary tool used is YAPF (Yet Another Python Formatter), which automatically formats Python code according to predefined style rules.

For information about testing the codebase, see page 9.1.

## Style Configuration

### YAPF Configuration

The project uses a custom YAPF configuration defined in `.style.yapf` at the repository root. This file controls formatting parameters such as indentation style, line length, spacing, and other code layout specifications.

Sources: [.github/workflows/yapf_format.yml:45]()

### Directories Under Style Enforcement

The following directories are subject to YAPF formatting as specified in [.github/workflows/yapf_format.yml:45]():

| Directory | Description |
|-----------|-------------|
| `verl/`   | Core source code for the TinyZero framework |
| `tests/`  | Test files to verify functionality |
| `examples/` | Example code demonstrating usage |

## Automated Style Checking

### GitHub Actions Workflow

TinyZero uses GitHub Actions to automatically verify code formatting. The workflow is defined in [.github/workflows/yapf_format.yml]() and triggers when:

- Python files are modified in pushes to the main branch
- Python files are modified in pull requests targeting the main branch

### Workflow Process

The GitHub Actions workflow executes these key steps:

1. Checks out the repository code [.github/workflows/yapf_format.yml:26]()
2. Sets up Python 3.12 environment [.github/workflows/yapf_format.yml:34-37]()
3. Installs YAPF and dependencies [.github/workflows/yapf_format.yml:38-42]()
4. Runs the YAPF verification command [.github/workflows/yapf_format.yml:43-45]()
   ```bash
   yapf -r -vv -d --style=./.style.yapf verl tests examples
   ```

If YAPF detects any formatting inconsistencies, the workflow fails, indicating that code requires formatting adjustments before it can be merged.

## Developer Guide

### Setting Up Local Environment

To ensure your code passes the CI formatting checks:

```bash
# Install YAPF and dependencies
pip install --upgrade yapf
pip install toml==0.10.2
```

### Common YAPF Commands

| Command | Description | Usage |
|---------|-------------|-------|
| `yapf -r -d --style=./.style.yapf verl tests examples` | Check formatting without making changes | Verify if code meets formatting requirements |
| `yapf -r -i --style=./.style.yapf verl tests examples` | Format code in-place | Fix formatting issues automatically |
| `yapf -r -vv -d --style=./.style.yapf path/to/file.py` | Verbose check of specific file | Debug formatting issues in a specific file |

### Pre-commit Workflow

To avoid CI failures due to formatting issues, follow this workflow:

1. Write/modify your code
2. Run the in-place formatting command to automatically fix formatting issues
3. Review the changes made by YAPF
4. Commit and push your changes
5. Monitor the GitHub Actions workflow to ensure it passes

## Code Style Enforcement Workflow

## YAPF Workflow Integration

```mermaid
flowchart TD
    subgraph "LocalDevelopment"
        DevCode["Developer writes/modifies code"] --> LocalFormat["yapf -r -i --style=./.style.yapf"]
        LocalFormat --> GitCommit["git commit and push"]
    end
    
    subgraph "GitHubActions"
        GitCommit --> ActionTrigger["yapf_format.yml workflow triggered"]
        ActionTrigger --> CheckoutCode["actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683"]
        CheckoutCode --> SetupPython["actions/setup-python@0b93645e9fea7318ecaed2b359559ac225c90a2b"]
        SetupPython --> InstallYapf["pip install --upgrade yapf"]
        InstallYapf --> RunCheck["yapf -r -vv -d --style=./.style.yapf verl tests examples"]
        RunCheck --> CheckResult{"Format check passes?"}
        CheckResult -->|"Yes"| CIPasses["CI continues"]
        CheckResult -->|"No"| CIFails["CI fails"]
        CIFails --> DevFix["Developer fixes formatting"]
        DevFix --> GitCommit
    end
```

Sources: [.github/workflows/yapf_format.yml:20-45]()

## YAPF Integration with TinyZero Codebase

## Code Coverage by YAPF

```mermaid
graph LR
    subgraph "Configuration"
        StyleYapf[".style.yapf"] --> YapfTool["yapf"]
    end
    
    subgraph "SourceDirectories"
        YapfTool --> VerlDir["verl/"]
        YapfTool --> TestsDir["tests/"]
        YapfTool --> ExamplesDir["examples/"]
        
        VerlDir --> VerlModules["main_ppo.py<br/>RayPPOTrainer<br/>fsdp_workers.py<br/>DataProto"]
        TestsDir --> TestModules["test_ray/<br/>test_fsdp/<br/>test_megatron/"]
        ExamplesDir --> ExampleModules["data_preprocess/<br/>ppo_trainer/<br/>training scripts"]
    end
    
    subgraph "CIWorkflow"
        GHWorkflow["yapf_format.yml"] --> YapfCommand["yapf -r -vv -d --style=./.style.yapf"]
        YapfCommand --> PythonFiles["**/*.py files"]
    end
```

Sources: [.github/workflows/yapf_format.yml:9-17](), [.github/workflows/yapf_format.yml:45]()

## Best Practices

While YAPF handles most formatting automatically, developers should still follow these additional best practices:

1. Write meaningful variable and function names
2. Include descriptive docstrings for modules, classes, and functions
3. Add comments for complex algorithms and logic
4. Follow PEP 8 guidelines for aspects not controlled by YAPF

By following these guidelines and using the automated formatting tools, contributors help maintain a clean, consistent codebase that's easier to read, understand, and maintain.