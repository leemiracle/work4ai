<!-- source: DeepWiki mcp.deepwiki.com · repo WooooDyy/AgentGym-RL · page 2 Getting Started · fetched 2026-11-22 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/start/install.rst](AgentGym-RL/docs/start/install.rst)

</details>



This section provides a comprehensive introduction to setting up and using the verl framework within AgentGym-RL. It covers the essential concepts, system requirements, and initial setup procedures needed to begin training large language models using reinforcement learning.

The material here focuses on the fundamental workflow and prerequisites. For detailed installation instructions, see [Installation](#2.1). For a complete walkthrough of your first training job, see [Quickstart](#2.2). For in-depth architectural details, see [Core Architecture](#3).

## What is verl?

verl (Versatile and Efficient Library for Large Language Model RL Post-training) is the core framework within AgentGym-RL that enables scalable reinforcement learning training for large language models. It implements a HybridFlow architecture that separates control flow from computation flow, allowing researchers to write simple single-process algorithms while leveraging distributed computation transparently.

### Core System Overview

```mermaid
graph TB
    subgraph "verl Framework"
        Controller["main_ppo.py<br/>RayPPOTrainer"]
        
        subgraph "Worker Groups"
            ActorWorkers["ActorRolloutRef<br/>Policy Generation"]
            CriticWorkers["CriticWorker<br/>Value Estimation"] 
            RewardWorkers["RewardWorker<br/>Score Computation"]
        end
        
        subgraph "Backend Systems"
            TrainingBackend["Training Backend<br/>FSDP | Megatron-LM"]
            InferenceBackend["Inference Backend<br/>vLLM | TGI"]
        end
        
        subgraph "Data Pipeline"
            DataLoader["RLHFDataset<br/>Parquet Files"]
            RewardManager["RewardManager<br/>Rule/Model Rewards"]
        end
    end
    
    Controller --> ActorWorkers
    Controller --> CriticWorkers  
    Controller --> RewardWorkers
    Controller --> DataLoader
    Controller --> RewardManager
    
    ActorWorkers --> InferenceBackend
    CriticWorkers --> TrainingBackend
    RewardWorkers --> RewardManager
    
    DataLoader --> ActorWorkers
    RewardManager --> Controller
```

**verl Training Flow Architecture**

Sources: [docs/start/install.rst:10-21]()

### Key Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **RayPPOTrainer** | Central controller orchestrating training | Single-process control flow |
| **ActorRolloutRef** | Policy rollout generation | Distributed worker groups |
| **CriticWorker** | Value function training | Backend-agnostic workers |
| **RewardManager** | Reward computation and caching | Rule-based or model-based |
| **RayResourcePool** | GPU resource allocation | Ray-based resource management |

## System Requirements

### Hardware Requirements
- **CUDA**: Version >= 12.1
- **GPU Memory**: Varies by model size and backend choice
- **Multi-GPU**: Supported via Ray distributed computing

### Software Requirements
- **Python**: Version >= 3.9  
- **PyTorch**: 2.4.0 recommended
- **Ray**: For distributed worker orchestration
- **Flash Attention**: For memory-efficient attention computation

Sources: [docs/start/install.rst:4-13]()

### Backend Configurations

verl supports flexible backend combinations:

```mermaid
graph LR
    subgraph "Training Backends"
        FSDP["FSDP Backend<br/>Research & Prototyping"]
        Megatron["Megatron-LM Backend<br/>Production Scale"]
    end
    
    subgraph "Inference Backends" 
        vLLM["vLLM Backend<br/>High Throughput"]
        TGI["TGI Backend<br/>HuggingFace Native"]
        SGLang["SGLang Backend<br/>Coming Soon"]
    end
    
    subgraph "Configuration"
        Config["ppo_trainer.yaml<br/>Backend Selection"]
    end
    
    Config --> FSDP
    Config --> Megatron
    Config --> vLLM
    Config --> TGI
    Config --> SGLang
```

**Backend Selection Matrix**

Sources: [docs/start/install.rst:10-13](), [docs/start/install.rst:15-21]()

## Installation Overview

verl offers two primary installation methods:

### Docker Installation (Recommended)
Pre-built Docker images provide the fastest setup path with all dependencies configured:
- Image tag: `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3`
- Includes CUDA 12.4, PyTorch 2.4.0, vLLM 0.6.3, and Ray 2.10
- Optional Megatron-LM setup via patch application

### Custom Environment Installation
For development or customization:
- Conda environment creation with Python 3.9
- PyTorch installation with CUDA support
- verl installation via pip
- Optional backend-specific dependencies

Sources: [docs/start/install.rst:23-43](), [docs/start/install.rst:66-85]()

## Training Workflow

### Basic Training Pipeline

```mermaid
graph TD
    subgraph "Data Preparation"
        RawData["Raw Dataset<br/>GSM8K, MATH, etc."]
        Preprocess["data_preprocess/<br/>Format Conversion"]
        ParquetFiles["*.parquet<br/>Standardized Format"]
    end
    
    subgraph "Training Configuration"
        ConfigFile["ppo_trainer.yaml<br/>Hyperparameters"]
        BackendConfig["Backend Selection<br/>FSDP + vLLM"]
    end
    
    subgraph "Training Execution"
        MainScript["main_ppo.py<br/>Training Entry Point"]
        RayCluster["Ray Cluster<br/>Worker Orchestration"]
        TrainingLoop["PPO Training Loop<br/>Policy Updates"]
    end
    
    subgraph "Outputs"
        Checkpoints["Model Checkpoints<br/>Policy & Value"]
        Logs["Training Logs<br/>Metrics & Progress"]
    end
    
    RawData --> Preprocess
    Preprocess --> ParquetFiles
    ConfigFile --> MainScript
    BackendConfig --> MainScript
    ParquetFiles --> MainScript
    MainScript --> RayCluster
    RayCluster --> TrainingLoop
    TrainingLoop --> Checkpoints
    TrainingLoop --> Logs
```

**End-to-End Training Workflow**

Sources: [docs/start/install.rst:18](), [docs/start/install.rst:20]()

## Next Steps

1. **Installation**: Follow the detailed setup instructions in [Installation](#2.1) to configure your environment with the appropriate backends.

2. **Quickstart**: Complete your first training run using the GSM8K example in [Quickstart](#2.2) to verify your setup.

3. **Configuration**: Learn about the full range of training parameters in [Configuration](#7).

4. **Examples**: Explore additional use cases in [Examples and Use Cases](#8) to understand different training scenarios.

The following sections will guide you through each step of the process, from environment setup to running your first successful training job with verl.

Sources: [docs/start/install.rst:1-111]()

---

