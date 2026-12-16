<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/One-RL-to-See-Them-All · page 2 Getting Started · fetched 2026-12-14 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile.v_triune](docker/Dockerfile.v_triune)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of setting up and running the V-Triune framework for Vision-Language Model reinforcement learning training. It covers the essential prerequisites, system components, and high-level workflow to get you from installation to your first training run.

For detailed installation instructions including dependency management and Docker setup, see [Installation and Dependencies](#2.1). For a step-by-step walkthrough of running your first experiment, see [Quick Start Training](#2.2).

## Prerequisites

Before beginning, ensure you have:
- NVIDIA GPUs with CUDA 12.4 support
- Python 3.12 environment  
- Access to distributed computing resources (recommended: multi-node setup)
- Hugging Face CLI for dataset download

## System Architecture Overview

The V-Triune system consists of several interconnected components that work together to enable distributed RL training of vision-language models.

**V-Triune Core Components and Code Mapping**

```mermaid
graph TB
    subgraph "Development Environment"
        CONDA["conda environment<br/>v_triune"]
        DOCKER["docker/Dockerfile.v_triune"]
        PY_PKG["pyproject.toml<br/>v-triune package"]
    end
    
    subgraph "Data Infrastructure" 
        DATASET["Orsta-Data-47k/<br/>train/*.parquet<br/>test/*.parquet"]
        DATA_VARS["DATA_TRAIN_FILE<br/>DATA_TEST_FILE<br/>environment variables"]
    end
    
    subgraph "Distributed Computing"
        RAY_HEAD["ray start --head<br/>Ray cluster coordinator"]
        RAY_WORKER["ray start --address<br/>Worker nodes"]
        RAY_STATUS["ray status<br/>Cluster verification"]
    end
    
    subgraph "Reward Infrastructure"
        REWARD_SCRIPT["scripts/reward_server.sh"]
        FASTAPI_SRV["FastAPI service<br/>PORT, WORKERS config"]
        JOB_ID[".reward_server/<br/>JOB_ID files"]
        REWARD_VAR["REMOTE_REWARD_JOB_ID<br/>environment variable"]
    end
    
    subgraph "Training Pipeline"
        TRAIN_SCRIPT["scripts/train.sh"]
        VERL_PKG["verl package<br/>training infrastructure"]
        PPO_MAIN["verl.trainer.main_ppo"]
        WANDB_LOG["WANDB_API_KEY<br/>experiment tracking"]
    end
    
    CONDA --> PY_PKG
    DOCKER --> PY_PKG
    
    DATASET --> DATA_VARS
    DATA_VARS --> TRAIN_SCRIPT
    
    RAY_HEAD --> RAY_WORKER
    RAY_STATUS --> RAY_HEAD
    RAY_HEAD --> TRAIN_SCRIPT
    
    REWARD_SCRIPT --> FASTAPI_SRV
    FASTAPI_SRV --> JOB_ID
    JOB_ID --> REWARD_VAR
    REWARD_VAR --> TRAIN_SCRIPT
    
    TRAIN_SCRIPT --> PPO_MAIN
    PPO_MAIN --> VERL_PKG
    WANDB_LOG --> TRAIN_SCRIPT
    
    style CONDA fill:#e1f5fe
    style DATASET fill:#fff3e0
    style RAY_HEAD fill:#f3e5f5
    style REWARD_SCRIPT fill:#e8f5e8
    style TRAIN_SCRIPT fill:#fce4ec
```

Sources: [README.md:97-346](), [docker/Dockerfile.v_triune:1-93](), [pyproject.toml:1-64]()

## Setup Workflow

The following diagram shows the step-by-step process for setting up and running V-Triune training, with specific commands and scripts used at each stage.

**End-to-End Setup Process**

```mermaid
sequenceDiagram
    participant User as "User/Administrator"
    participant Env as "Environment Setup"
    participant Cluster as "Ray Cluster"
    participant Reward as "Reward Server"
    participant Data as "Data Pipeline" 
    participant Train as "Training Process"
    
    User->>Env: "conda create -n v_triune python=3.12"
    User->>Env: "pip install -e ."
    Env-->>User: "Environment ready"
    
    User->>Cluster: "ray start --head --dashboard-host=0.0.0.0"
    User->>Cluster: "ray start --address=xxxxxx:6379"
    Cluster->>Cluster: "ray status"
    Cluster-->>User: "Cluster verification"
    
    User->>Reward: "bash scripts/reward_server.sh"
    Reward->>Reward: "FastAPI service startup"
    Reward->>Reward: "Generate .reward_server/JOB_ID"
    Reward-->>User: "JOB_ID for configuration"
    
    User->>Data: "huggingface-cli download Orsta-Data-47k"
    Data->>Data: "Structure train/ and test/ directories"
    Data-->>User: "Dataset ready"
    
    User->>Train: "export REMOTE_REWARD_JOB_ID=j-xxxxxxxxxx"
    User->>Train: "export DATA_TRAIN_FILE=[...parquet files...]"
    User->>Train: "export NUM_NODES=2, GPUS_PER_NODE=8"
    User->>Train: "bash scripts/train.sh"
    Train->>Train: "verl.trainer.main_ppo execution"
    Train-->>User: "Training metrics and checkpoints"
```

Sources: [README.md:97-131](), [README.md:179-199](), [README.md:209-227](), [README.md:134-174](), [README.md:232-346]()

## Key Configuration Points

The V-Triune system relies on several critical configuration elements that must be properly set:

| Component | Configuration Method | Key Variables/Files |
|-----------|---------------------|-------------------|
| Environment | Conda + pip installation | `v_triune` environment, [pyproject.toml:1-64]() |
| Ray Cluster | Command-line setup | `NUM_NODES`, `GPUS_PER_NODE` |
| Reward Server | Script execution | [scripts/reward_server.sh](), `REMOTE_REWARD_JOB_ID` |
| Training Data | Environment variables | `DATA_TRAIN_FILE`, `DATA_TEST_FILE` |
| Model Configuration | Environment variables | `ACTOR_LOAD_PATH`, `ACTOR_LR`, `ROLLOUT_N` |
| Training Control | Environment variables | `TRAIN_TOTAL_EPOCHS`, `TRAIN_TEST_FREQ` |

Sources: [README.md:232-346]()

## System Dependencies and Package Structure

The V-Triune framework integrates multiple high-performance libraries and frameworks:

**Core Dependencies Mapping**

```mermaid
graph LR
    subgraph "ML Framework Stack"
        TORCH["torch==2.6.0<br/>torchvision==0.21.0"]
        FLASH["flash-attn==2.7.3"]
        VLLM["vllm==0.8.5.post1"]
    end
    
    subgraph "Distributed Computing"
        RAY["ray[all]<br/>cluster management"]
        HYDRA["hydra-core==1.4.0.dev1<br/>configuration"]
    end
    
    subgraph "Model Infrastructure"
        HF["transformers==4.51.1<br/>model loading"]
        ACCEL["accelerate<br/>distributed training"]
        PEFT["peft<br/>parameter efficient training"]
    end
    
    subgraph "Vision Processing"
        CV["opencv-python<br/>image processing"]
        QWEN["qwen-vl-utils[decord]<br/>video/image utils"]
        COCO["pycocotools<br/>evaluation metrics"]
    end
    
    subgraph "Web Services"
        FAST["fastapi<br/>reward server"]
        UVICORN["uvicorn<br/>ASGI server"]
    end
    
    subgraph "Monitoring & Logging"
        WANDB["wandb<br/>experiment tracking"]
        NVML["nvidia-ml-py<br/>GPU monitoring"]
    end
    
    TORCH --> FLASH
    FLASH --> VLLM
    RAY --> HYDRA
    HF --> ACCEL
    ACCEL --> PEFT
    CV --> QWEN
    QWEN --> COCO
    FAST --> UVICORN
    WANDB --> NVML
    
    style TORCH fill:#e1f5fe
    style RAY fill:#fff3e0
    style HF fill:#f3e5f5
    style CV fill:#e8f5e8
    style FAST fill:#fce4ec
    style WANDB fill:#f1f8e9
```

Sources: [pyproject.toml:7-58](), [docker/Dockerfile.v_triune:22-88](), [README.md:104-115]()

## Next Steps

Once you understand the system architecture and components:

1. **Set up your environment**: Follow the detailed instructions in [Installation and Dependencies](#2.1) to configure your conda environment, install dependencies, and set up Docker containers if needed.

2. **Run your first experiment**: Use [Quick Start Training](#2.2) for a complete walkthrough of launching a training run with the provided scripts and sample data.

3. **Understand the framework**: Learn about the three core components of V-Triune in [V-Triune Framework](#3), including sample-level formatting, verifier-level rewards, and source-level monitoring.

4. **Configure rewards**: Explore the [Reward System](#4) documentation to understand how the FastAPI reward server works and how to customize verification logic for your tasks.

5. **Scale your training**: Review [Training and Deployment](#6) for advanced configuration options, distributed training setup, and model deployment workflows.

Sources: [README.md:82-347]()

---

