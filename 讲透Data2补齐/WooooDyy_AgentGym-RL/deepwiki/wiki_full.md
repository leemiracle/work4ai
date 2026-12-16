# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/VERL_README.md](AgentGym-RL/VERL_README.md)
- [AgentGym-RL/docs/index.rst](AgentGym-RL/docs/index.rst)

</details>



This document provides an introduction to the AgentGym-RL repository and its core framework, `verl` (Volcano Engine Reinforcement Learning for LLM). It covers the system's purpose, key capabilities, and high-level architecture.

For detailed installation instructions, see [Installation](#2.1). For a hands-on tutorial, see [Quickstart](#2.2). For deep technical details about the core architecture, see [Core Architecture](#3).

## What is verl?

`verl` is a flexible, efficient, and production-ready reinforcement learning training framework designed specifically for large language model (LLM) post-training. It serves as the open-source implementation of the **HybridFlow** architecture described in the [HybridFlow: A Flexible and Efficient RLHF Framework](https://arxiv.org/abs/2409.19256v2) paper.

The framework enables researchers and practitioners to train LLMs using reinforcement learning from human feedback (RLHF) with state-of-the-art performance and scalability up to 70B+ parameter models across hundreds of GPUs.

**Sources:** [AgentGym-RL/VERL_README.md:1-6](), [AgentGym-RL/docs/index.rst:1-6]()

## Key Capabilities

### Flexible Algorithm Support
`verl` implements multiple RL algorithms for LLM post-training:

| Algorithm | Implementation | Purpose |
|-----------|---------------|---------|
| **PPO** | `examples/ppo_trainer/` | Proximal Policy Optimization |
| **GRPO** | `examples/grpo_trainer/` | Generalized Relative Preference Optimization |
| **ReMax** | `examples/remax_trainer/` | Reward Maximization |
| **DPO** | Coming soon | Direct Preference Optimization |

### Multi-Backend Architecture
The system supports multiple training and inference backends that can be mixed and matched:

**Training Backends:**
- **PyTorch FSDP**: Research-friendly, PyTorch-native distributed training
- **Megatron-LM**: Production-scale training with 3D parallelism

**Inference Backends:**
- **vLLM**: High-throughput inference with CUDA graphs and advanced optimizations
- **TGI**: HuggingFace Text Generation Interface
- **SGLang**: Coming soon

### Advanced Optimizations
- **Flash Attention**: Memory-efficient attention computation
- **Sequence Packing**: Efficient batch processing
- **Long Context Support**: Via DeepSpeed Ulysses sequence parallelism
- **LoRA**: Parameter-efficient fine-tuning
- **Liger Kernel**: Custom CUDA kernels for optimization

**Sources:** [AgentGym-RL/VERL_README.md:38-55](), [AgentGym-RL/docs/index.rst:7-24]()

## System Architecture Overview

The following diagram shows the high-level architecture of `verl` and how its major components interact:

### HybridFlow Architecture

```mermaid
graph TB
    subgraph "verl Framework"
        subgraph "Control Layer"
            RayPPOTrainer["RayPPOTrainer<br/>(Single Controller)"]
            RayResourcePool["RayResourcePool<br/>(Resource Management)"]
        end
        
        subgraph "Computation Layer"
            subgraph "Worker Groups"
                ActorWorkers["ActorRolloutRef Workers<br/>(Distributed)"]
                CriticWorkers["Critic Workers<br/>(Distributed)"]
                RewardWorkers["Reward Workers<br/>(Distributed)"]
            end
        end
        
        subgraph "Backend Integration"
            FSDPBackend["FSDP Backend<br/>(fsdp_workers)"]
            MegatronBackend["Megatron Backend<br/>(megatron_workers)"]
            vLLMBackend["vLLM Backend<br/>(vllm_rollout)"]
            TGIBackend["TGI Backend<br/>(tgi_server)"]
        end
        
        subgraph "3D-HybridEngine"
            ModelSync["Model Weight<br/>Synchronization"]
        end
    end
    
    RayPPOTrainer --> RayResourcePool
    RayPPOTrainer --> ActorWorkers
    RayPPOTrainer --> CriticWorkers
    RayPPOTrainer --> RewardWorkers
    
    ActorWorkers --> FSDPBackend
    ActorWorkers --> MegatronBackend
    ActorWorkers --> vLLMBackend
    ActorWorkers --> TGIBackend
    
    CriticWorkers --> FSDPBackend
    CriticWorkers --> MegatronBackend
    
    RewardWorkers --> ModelSync
    
    FSDPBackend --> ModelSync
    MegatronBackend --> ModelSync
    ModelSync --> vLLMBackend
    ModelSync --> TGIBackend
```

The **HybridFlow** pattern separates control flow (single controller) from computation flow (distributed workers), enabling algorithm developers to write simple single-process code while leveraging distributed computation transparently.

**Sources:** [AgentGym-RL/VERL_README.md:9-11](), [AgentGym-RL/docs/index.rst:10-12]()

## Training Pipeline Flow

The following diagram illustrates the complete RL training pipeline with specific code entities:

### PPO Training Flow

```mermaid
graph LR
    subgraph "Data Pipeline"
        RLHFDataset["RLHFDataset<br/>(data loading)"]
        DataPreprocess["data_preprocess/<br/>(parquet conversion)"]
    end
    
    subgraph "Training Loop"
        MainPPO["main_ppo.py<br/>(RayPPOTrainer)"]
        ActorRollout["ActorRolloutRef<br/>(policy inference)"]
        CriticCompute["Critic Workers<br/>(value estimation)"]
        RewardManager["RewardManager<br/>(reward computation)"]
        PolicyUpdate["PPO Algorithm<br/>(policy optimization)"]
    end
    
    subgraph "Reward Functions"
        RuleReward["Rule-based Rewards<br/>(regex matching)"]
        ModelReward["Model-based Rewards<br/>(AutoModel)"]
    end
    
    DataPreprocess --> RLHFDataset
    RLHFDataset --> MainPPO
    MainPPO --> ActorRollout
    ActorRollout --> RewardManager
    ActorRollout --> CriticCompute
    RewardManager --> RuleReward
    RewardManager --> ModelReward
    RuleReward --> PolicyUpdate
    ModelReward --> PolicyUpdate
    CriticCompute --> PolicyUpdate
    PolicyUpdate --> MainPPO
```

**Sources:** [AgentGym-RL/VERL_README.md:65-72](), [AgentGym-RL/docs/index.rst:57-60]()

## Backend Flexibility

One of `verl`'s key strengths is its ability to seamlessly integrate different training and inference backends through configuration:

### Multi-Backend Integration

```mermaid
graph TD
    subgraph "Configuration"
        ConfigYAML["ppo_trainer.yaml<br/>(training config)"]
    end
    
    subgraph "Training Backends"
        ConfigYAML --> TrainingChoice{Training Backend}
        TrainingChoice --> FSDPTrain["FSDP Training<br/>PyTorch native<br/>Research friendly"]
        TrainingChoice --> MegatronTrain["Megatron Training<br/>3D Parallelism<br/>Production scale"]
    end
    
    subgraph "Inference Backends"
        ConfigYAML --> InferenceChoice{Inference Backend}
        InferenceChoice --> vLLMInfer["vLLM Rollout<br/>High throughput<br/>CUDA graphs<br/>Sleep mode"]
        InferenceChoice --> TGIInfer["TGI Rollout<br/>HuggingFace native"]
    end
    
    subgraph "Model Synchronization"
        HybridEngine["3D-HybridEngine<br/>Efficient resharding"]
        FSDPTrain --> HybridEngine
        MegatronTrain --> HybridEngine
        HybridEngine --> vLLMInfer
        HybridEngine --> TGIInfer
    end
```

The **3D-HybridEngine** enables efficient model weight synchronization between different backends, eliminating memory redundancy and reducing communication overhead during transitions between training and generation phases.

**Sources:** [AgentGym-RL/VERL_README.md:22-23](), [AgentGym-RL/docs/index.rst:23-24]()

## Example Applications

`verl` includes complete examples for common use cases:

- **GSM8K Math Reasoning**: Rule-based reward functions using regex matching for mathematical correctness
- **Custom Tasks**: Extensible framework for implementing domain-specific reward functions
- **Multi-modal Alignment**: Support for training vision-language models

The framework has been used to train production models including **Doubao-1.5-pro**, which achieved OpenAI O1-level performance on math benchmarks (70.0 pass@1 on AIME).

For detailed usage examples, see [GSM8K Math Reasoning](#8.1).

**Sources:** [AgentGym-RL/VERL_README.md:33](), [AgentGym-RL/VERL_README.md:125-134]()

## Performance and Scale

`verl` is designed for production deployment with:

- **Scale**: Supports models up to 70B+ parameters across hundreds of GPUs
- **Throughput**: State-of-the-art generation and training performance through backend integration
- **Efficiency**: Advanced optimizations including sequence packing, flash attention, and custom kernels
- **Monitoring**: Integration with Weights & Biases, SwanLab, and MLflow for experiment tracking

For performance optimization guidance, see [Performance Optimization](#9).

**Sources:** [AgentGym-RL/VERL_README.md:18-23](), [AgentGym-RL/VERL_README.md:47-48](), [AgentGym-RL/VERL_README.md:89-90]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/start/install.rst](AgentGym-RL/docs/start/install.rst)

</details>



This document covers the installation procedures for verl, the reinforcement learning framework for LLM post-training within AgentGym-RL. It includes system requirements, installation paths, and backend configuration. For detailed backend usage guides, see [FSDP Training Backend](#4.1) and [Megatron-LM Training Backend](#4.2). For performance optimization during installation, see [Performance Optimization](#9).

## System Requirements

The verl framework requires specific system dependencies to function correctly:

| Component | Minimum Version | Notes |
|-----------|----------------|-------|
| Python | 3.9+ | Required for all installations |
| CUDA | 12.1+ | GPU acceleration support |
| Docker | Latest | Optional, for containerized setup |

verl supports multiple backend combinations for flexible deployment:

- **Training Backends**: FSDP (recommended for research), Megatron-LM (recommended for production scale)
- **Inference Backends**: vLLM, TGI (SGLang support coming soon)

Sources: [AgentGym-RL/docs/start/install.rst:4-13]()

## Installation Architecture

```mermaid
graph TD
    subgraph "Installation Paths"
        DOCKER["Docker Installation"]
        CUSTOM["Custom Environment"]
    end
    
    subgraph "Core Package"
        VERL_PKG["pip install verl"]
        TORCH["torch==2.4.0"]
        FLASH_ATTN["flash-attn"]
    end
    
    subgraph "Optional Backend Dependencies"
        MEGATRON_DEPS["Megatron Dependencies"]
        APEX["NVIDIA/apex"]
        TE["TransformerEngine v1.7"]
        MEGATRON_CORE["Megatron-LM core_v0.4.0"]
        PATCH["verl/patches/megatron_v4.patch"]
    end
    
    subgraph "Environment Setup"
        CONDA_ENV["conda create -n verl python==3.9"]
        PYTHONPATH["export PYTHONPATH"]
    end
    
    DOCKER --> VERL_PKG
    CUSTOM --> CONDA_ENV
    CONDA_ENV --> TORCH
    TORCH --> FLASH_ATTN
    FLASH_ATTN --> VERL_PKG
    
    VERL_PKG --> MEGATRON_DEPS
    MEGATRON_DEPS --> APEX
    MEGATRON_DEPS --> TE
    MEGATRON_DEPS --> MEGATRON_CORE
    MEGATRON_CORE --> PATCH
    PATCH --> PYTHONPATH
```

This diagram shows the two primary installation paths and their dependency chains. The Docker path provides a pre-configured environment, while the custom environment path offers more control over dependencies.

Sources: [AgentGym-RL/docs/start/install.rst:23-109]()

## Docker Installation

The Docker installation provides the fastest setup path using a pre-built image with all dependencies configured.

### Docker Image Specification

The official Docker image is: `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3`

### Installation Steps

1. **Launch Docker Container**
   ```bash
   docker run --runtime=nvidia -it --rm --shm-size="10g" --cap-add=SYS_ADMIN -v <image:tag>
   ```

2. **Install verl Package**
   ```bash
   pip3 install verl
   ```

3. **Optional: Setup Megatron-LM Backend**
   ```bash
   cd ..
   git clone -b core_v0.4.0 https://github.com/NVIDIA/Megatron-LM.git
   cp verl/patches/megatron_v4.patch Megatron-LM/
   cd Megatron-LM && git apply megatron_v4.patch
   pip3 install -e .
   export PYTHONPATH=$PYTHONPATH:$(pwd)
   ```

   Alternative approach using pre-patched repository:
   ```bash
   git clone -b core_v0.4.0_verl https://github.com/eric-haibin-lin/Megatron-LM
   export PYTHONPATH=$PYTHONPATH:$(pwd)/Megatron-LM
   ```

Sources: [AgentGym-RL/docs/start/install.rst:23-65]()

## Custom Environment Installation

For users who need more control over their environment or want to modify verl source code, a custom installation is recommended.

### Environment Setup

1. **Create Conda Environment**
   ```bash
   conda create -n verl python==3.9
   conda activate verl
   ```

2. **Install Core Dependencies**
   ```bash
   pip3 install torch==2.4.0 --index-url https://download.pytorch.org/whl/cu124
   pip3 install flash-attn --no-build-isolation
   pip3 install verl
   ```

### Optional Megatron-LM Dependencies

For production-scale training, install Megatron-LM backend dependencies:

1. **Install APEX**
   ```bash
   pip3 install -v --disable-pip-version-check --no-cache-dir --no-build-isolation \
       --config-settings "--build-option=--cpp_ext" \
       --config-settings "--build-option=--cuda_ext" \
       git+https://github.com/NVIDIA/apex
   ```

2. **Install Transformer Engine**
   ```bash
   pip3 install git+https://github.com/NVIDIA/TransformerEngine.git@v1.7
   ```

3. **Setup Megatron Core**
   ```bash
   cd ..
   git clone -b core_v0.4.0 https://github.com/NVIDIA/Megatron-LM.git
   cd Megatron-LM
   cp ../verl/patches/megatron_v4.patch .
   git apply megatron_v4.patch
   pip3 install -e .
   export PYTHONPATH=$PYTHONPATH:$(pwd)
   ```

Sources: [AgentGym-RL/docs/start/install.rst:66-109]()

## Backend Dependency Mapping

```mermaid
graph LR
    subgraph "Training Backends"
        FSDP["FSDP Backend"]
        MEGATRON["Megatron-LM Backend"]
    end
    
    subgraph "Inference Backends"
        VLLM["vLLM Backend"]
        TGI["TGI Backend"]
        SGLANG["SGLang Backend<br/>(Coming Soon)"]
    end
    
    subgraph "Core Dependencies"
        TORCH_CORE["torch==2.4.0"]
        FLASH_ATTN_CORE["flash-attn"]
        VERL_CORE["verl package"]
    end
    
    subgraph "Megatron Dependencies"
        APEX_DEP["NVIDIA/apex"]
        TE_DEP["TransformerEngine@v1.7"]
        MEGATRON_CORE_DEP["Megatron-LM@core_v0.4.0"]
        MEGATRON_PATCH["megatron_v4.patch"]
    end
    
    FSDP --> TORCH_CORE
    FSDP --> FLASH_ATTN_CORE
    FSDP --> VERL_CORE
    
    MEGATRON --> APEX_DEP
    MEGATRON --> TE_DEP
    MEGATRON --> MEGATRON_CORE_DEP
    MEGATRON --> MEGATRON_PATCH
    
    VLLM --> VERL_CORE
    TGI --> VERL_CORE
    SGLANG --> VERL_CORE
    
    APEX_DEP --> MEGATRON_CORE_DEP
    TE_DEP --> MEGATRON_CORE_DEP
    MEGATRON_PATCH --> MEGATRON_CORE_DEP
```

This diagram shows the specific dependency relationships between backends and their required packages. The FSDP backend has minimal dependencies, while Megatron-LM requires additional components for production-scale training.

Sources: [AgentGym-RL/docs/start/install.rst:10-20](), [AgentGym-RL/docs/start/install.rst:88-109]()

## Installation Verification

After installation, verify that verl is properly installed and can access the required backends:

```python
# Verify core installation
import verl
print(f"verl version: {verl.__version__}")

# Verify CUDA availability
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA version: {torch.version.cuda}")

# Verify backend availability (if Megatron installed)
try:
    import megatron
    print("Megatron-LM backend available")
except ImportError:
    print("Megatron-LM backend not installed")
```

For complete examples of using the installed framework, see [Quickstart](#2.2) and [GSM8K Math Reasoning](#8.1).

Sources: [AgentGym-RL/docs/start/install.rst:37-43]()

---

# Page: Quickstart

# Quickstart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/start/quickstart.rst](AgentGym-RL/docs/start/quickstart.rst)

</details>



This page provides a complete walkthrough for running your first PPO training experiment with verl using the GSM8K math reasoning dataset. You'll learn how to prepare data, configure training parameters, and execute a full reinforcement learning training run from start to finish.

For comprehensive installation instructions, see [Installation](#2.1). For detailed configuration explanations, see [Configuration](#7). For the complete GSM8K use case with additional features, see [GSM8K Math Reasoning](#8.1).

## Prerequisites and Setup

Before starting, ensure you have:
- verl installed with all dependencies (Docker image recommended)
- At least 24GB GPU memory
- Basic familiarity with command-line operations

The quickstart uses the `Qwen/Qwen2.5-0.5B-Instruct` model and GSM8K dataset to demonstrate core verl capabilities with minimal resource requirements.

## Quickstart Workflow Overview

The quickstart process follows three main steps that demonstrate the complete verl training pipeline:

```mermaid
graph LR
    subgraph "Step 1: Data Preparation"
        RAW["GSM8K Raw Dataset<br/>HuggingFace Hub"]
        PREPROCESS["examples/data_preprocess/gsm8k.py"]
        PARQUET["~/data/gsm8k/*.parquet<br/>Processed Training Data"]
    end
    
    subgraph "Step 2: Model Setup"
        DOWNLOAD["transformers.pipeline()<br/>Download Model"]
        MODEL["Qwen/Qwen2.5-0.5B-Instruct<br/>Base Model"]
    end
    
    subgraph "Step 3: PPO Training"
        MAIN_PPO["verl.trainer.main_ppo"]
        REWARD_FUNC["verl.utils.reward_score.gsm8k"]
        CONFIG["Hydra Configuration<br/>CLI Parameters"]
        CHECKPOINT["checkpoints/<project>/<experiment><br/>Trained Model"]
    end
    
    RAW --> PREPROCESS
    PREPROCESS --> PARQUET
    DOWNLOAD --> MODEL
    PARQUET --> MAIN_PPO
    MODEL --> MAIN_PPO
    CONFIG --> MAIN_PPO
    REWARD_FUNC --> MAIN_PPO
    MAIN_PPO --> CHECKPOINT
    
    style MAIN_PPO fill:#ff9999
    style REWARD_FUNC fill:#99ccff
```

**Sources:** [AgentGym-RL/docs/start/quickstart.rst:42-143]()

## Step 1: Dataset Preparation

### GSM8K Dataset Processing

The GSM8K dataset contains elementary school math problems that require multi-step reasoning. The preprocessing script converts the raw dataset into an optimized parquet format for efficient RL training.

```bash
python3 examples/data_preprocess/gsm8k.py --local_dir ~/data/gsm8k
```

This command executes the preprocessing pipeline:

```mermaid
graph TD
    subgraph "Data Processing Pipeline"
        HF_DATASET["datasets.load_dataset('gsm8k')"]
        EXTRACT["Extract prompt and solution"]
        FORMAT["Standardize format for RL"]
        PARQUET_OUT["Write train.parquet and test.parquet"]
    end
    
    subgraph "Output Structure"
        TRAIN["train.parquet<br/>Training prompts"]
        TEST["test.parquet<br/>Validation prompts"]
        FIELDS["Fields: prompt, solution, etc."]
    end
    
    HF_DATASET --> EXTRACT
    EXTRACT --> FORMAT
    FORMAT --> PARQUET_OUT
    PARQUET_OUT --> TRAIN
    PARQUET_OUT --> TEST
    PARQUET_OUT --> FIELDS
```

**Sources:** [AgentGym-RL/docs/start/quickstart.rst:42-49](), [AgentGym-RL/docs/start/quickstart.rst:23-41]()

## Step 2: Model Download

Download the base model that will be post-trained with RL. The quickstart uses `Qwen2.5-0.5B-Instruct` for its balance of capability and resource efficiency:

```bash
python3 -c "import transformers; transformers.pipeline('text-generation', model='Qwen/Qwen2.5-0.5B-Instruct')"
```

This downloads and caches the model locally for use in both the actor and critic components of PPO training.

**Sources:** [AgentGym-RL/docs/start/quickstart.rst:51-61]()

## Step 3: PPO Training Configuration

### Reward Function Architecture

The GSM8K training uses a rule-based reward function that evaluates mathematical correctness:

```mermaid
graph LR
    subgraph "verl.utils.reward_score.gsm8k"
        REGEX["RegEx Pattern<br/>#### (answer)"]
        EXTRACT["extract_final_answer()"]
        COMPARE["Answer Comparison"]
        SCORING["Reward Assignment<br/>1.0: Correct<br/>0.1: Incorrect<br/>0.0: No Answer"]
    end
    
    subgraph "Training Flow"
        RESPONSE["Model Response"]
        SOLUTION["Ground Truth Solution"]
    end
    
    RESPONSE --> EXTRACT
    SOLUTION --> EXTRACT
    EXTRACT --> COMPARE
    COMPARE --> SCORING
    REGEX --> EXTRACT
```

**Sources:** [AgentGym-RL/docs/start/quickstart.rst:65-74]()

### Training Execution

Execute PPO training with the complete parameter configuration:

```bash
PYTHONUNBUFFERED=1 python3 -m verl.trainer.main_ppo \
 data.train_files=$HOME/data/gsm8k/train.parquet \
 data.val_files=$HOME/data/gsm8k/test.parquet \
 data.train_batch_size=256 \
 data.val_batch_size=1312 \
 data.max_prompt_length=512 \
 data.max_response_length=256 \
 actor_rollout_ref.model.path=Qwen/Qwen2.5-0.5B-Instruct \
 actor_rollout_ref.actor.optim.lr=1e-6 \
 actor_rollout_ref.actor.ppo_mini_batch_size=64 \
 actor_rollout_ref.actor.ppo_micro_batch_size_per_gpu=4 \
 critic.optim.lr=1e-5 \
 critic.model.path=Qwen/Qwen2.5-0.5B-Instruct \
 algorithm.kl_ctrl.kl_coef=0.001 \
 trainer.total_epochs=15
```

### Configuration Parameter Mapping

The CLI parameters map directly to verl's internal components:

| Parameter Category | Key Parameters | Code Component |
|-------------------|----------------|----------------|
| Data Configuration | `data.train_files`, `data.val_files` | Dataset loading in `RLHFDataset` |
| Actor Configuration | `actor_rollout_ref.model.path`, `actor_rollout_ref.actor.optim.lr` | `ActorRolloutRef` worker group |
| Critic Configuration | `critic.model.path`, `critic.optim.lr` | Critic worker group |
| Algorithm Settings | `algorithm.kl_ctrl.kl_coef` | PPO algorithm implementation |
| Training Control | `trainer.total_epochs`, `trainer.save_freq` | `RayPPOTrainer` orchestration |

**Sources:** [AgentGym-RL/docs/start/quickstart.rst:80-110]()

## Training Pipeline Execution

The `main_ppo` module orchestrates the distributed training process:

```mermaid
graph TD
    subgraph "verl.trainer.main_ppo"
        TRAINER["RayPPOTrainer<br/>Main Controller"]
        CONFIG_LOAD["Hydra Config Loading"]
        WORKER_INIT["Ray Worker Initialization"]
    end
    
    subgraph "Distributed Workers"
        ACTOR_GROUP["ActorRolloutRef Workers<br/>Model inference + training"]
        CRITIC_GROUP["Critic Workers<br/>Value function training"]
        REWARD_GROUP["Reward Workers<br/>gsm8k reward function"]
    end
    
    subgraph "Data Flow"
        PROMPT_BATCH["Prompt Batches"]
        RESPONSE_GEN["Response Generation"]
        REWARD_COMPUTE["Reward Computation"]
        PPO_UPDATE["PPO Policy Updates"]
    end
    
    CONFIG_LOAD --> TRAINER
    TRAINER --> WORKER_INIT
    WORKER_INIT --> ACTOR_GROUP
    WORKER_INIT --> CRITIC_GROUP
    WORKER_INIT --> REWARD_GROUP
    
    PROMPT_BATCH --> ACTOR_GROUP
    ACTOR_GROUP --> RESPONSE_GEN
    RESPONSE_GEN --> REWARD_GROUP
    REWARD_GROUP --> REWARD_COMPUTE
    REWARD_COMPUTE --> CRITIC_GROUP
    CRITIC_GROUP --> PPO_UPDATE
    PPO_UPDATE --> ACTOR_GROUP
```

**Sources:** [AgentGym-RL/docs/start/quickstart.rst:84]()

## Expected Training Output

During training, you'll see detailed logging output with key metrics:

```
step:0 - timing/gen:21.470 - critic/vf_loss:14.947 - actor/entropy_loss:0.433 - 
critic/score/mean:0.004 - critic/rewards/mean:0.004 - response_length/mean:239.133
```

### Key Metrics to Monitor

| Metric Category | Example Metrics | Purpose |
|----------------|-----------------|---------|
| Performance | `timing/gen`, `timing/ref` | Inference and training timing |
| Training Progress | `critic/vf_loss`, `actor/pg_loss` | Loss convergence |
| Reward Quality | `critic/score/mean`, `critic/rewards/mean` | Math problem solving accuracy |
| Model Behavior | `response_length/mean`, `actor/entropy_loss` | Generation quality indicators |

The critical metric `val/test_score/openai/gsm8k` is computed every `trainer.test_freq` steps and measures mathematical reasoning performance on the validation set.

**Sources:** [AgentGym-RL/docs/start/quickstart.rst:112-118]()

## Resource Optimization

For systems with limited GPU memory (less than 32GB), use these memory-efficient settings:

```bash
actor_rollout_ref.actor.ppo_micro_batch_size_per_gpu=1 \
critic.ppo_micro_batch_size_per_gpu=1 \
```

For experiment tracking with Weights & Biases:

```bash
trainer.logger=['console','wandb'] \
trainer.project_name=$YOUR_PROJECT_NAME \
trainer.experiment_name=$YOUR_RUN_NAME \
```

**Sources:** [AgentGym-RL/docs/start/quickstart.rst:131-137](), [AgentGym-RL/docs/start/quickstart.rst:123-129]()

## Checkpoint Management

Training checkpoints are automatically saved to:
```
checkpoints/${trainer.project_name}/${trainer.experiment_name}/
```

The checkpoint directory contains the trained actor and critic models that can be used for inference or further training.

**Sources:** [AgentGym-RL/docs/start/quickstart.rst:121-122]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/hybrid_flow.rst](AgentGym-RL/docs/hybrid_flow.rst)

</details>



This document explains the fundamental architectural design of the verl framework, focusing on the core HybridFlow pattern that enables flexible reinforcement learning training for large language models. 

For detailed information about specific implementations of the HybridFlow pattern, see [HybridFlow Framework](#3.1). For Ray-specific distributed computing details, see [Distributed Computing with Ray](#3.2). For PPO-specific implementation details, see [PPO Implementation](#3.3).

## Architectural Overview

The verl framework implements the HybridFlow architecture, which fundamentally separates control flow from computation flow to enable flexible, scalable RL training. This separation allows algorithm developers to write simple single-process control logic while leveraging distributed multi-process computation transparently.

```mermaid
graph TB
    subgraph "Control Flow - Single Process"
        MainTask["main_task()"]
        RayPPOTrainer["RayPPOTrainer"]
        RewardManager["RewardManager"]
    end
    
    subgraph "Computation Flow - Distributed Workers"
        subgraph "ActorRolloutRef Workers"
            ARW1["ActorRolloutRefWorker"]
            ARW2["ActorRolloutRefWorker"]
        end
        
        subgraph "Critic Workers" 
            CW1["CriticWorker"]
            CW2["CriticWorker"]
        end
        
        subgraph "Reward Workers"
            RW1["RewardModelWorker"] 
            RW2["RewardModelWorker"]
        end
    end
    
    subgraph "Resource Management"
        RayResourcePool["RayResourcePool"]
        GPUMapping["Worker-to-GPU Mapping"]
    end
    
    MainTask --> RayPPOTrainer
    RayPPOTrainer --> RewardManager
    RayPPOTrainer --> ARW1
    RayPPOTrainer --> ARW2
    RayPPOTrainer --> CW1
    RayPPOTrainer --> CW2
    RayPPOTrainer --> RW1
    RayPPOTrainer --> RW2
    
    RayResourcePool --> GPUMapping
    GPUMapping --> ARW1
    GPUMapping --> ARW2
    GPUMapping --> CW1
    GPUMapping --> CW2
    GPUMapping --> RW1
    GPUMapping --> RW2
```

**Title:** HybridFlow Control and Computation Separation

Sources: [verl/trainer/main_ppo.py:91-98](), [verl/trainer/ppo/ray_trainer.py:99-108](), [docs/hybrid_flow.rst:79-86]()

## Design Principles

The verl architecture is built on three core principles that address the challenges of scaling RL training to large language models:

### Two-Level Dataflow Problem

Reinforcement learning presents a fundamentally different dataflow challenge compared to standard neural network training:

| Aspect | Neural Network Training | Reinforcement Learning |
|--------|------------------------|----------------------|
| **Node Operations** | Low-level operators (+, -, matmul, softmax) | High-level operators (rollout, model forward) |
| **Edge Data** | Tensor movement | Data movement |
| **Execution Model** | Single dataflow graph | Two-level dataflow |

The two levels are:
- **Control Flow**: Defines execution order of high-level RL operations (rollout → advantage computation → training)
- **Computation Flow**: Defines neural network dataflow (forward/backward/optimizer steps)

Sources: [docs/hybrid_flow.rst:25-47]()

### Separation of Concerns

The HybridFlow architecture separates control flow (single process) from computation flow (multi-process) to achieve:

**Advantages:**
- **Code Reusability**: Computation flows can be swapped without modifying control logic
- **Algorithm Simplicity**: New RL algorithms require only single-process control code
- **Backend Flexibility**: Mix and match training backends (FSDP/Megatron) with inference backends (vLLM/TGI)

**Trade-offs:**
- **Communication Overhead**: Additional data transfer between controller and workers
- **Memory Usage**: Data must be serialized for inter-process communication

Sources: [docs/hybrid_flow.rst:49-77]()

## Worker Management System

The verl framework organizes distributed computation through a hierarchical worker management system that maps directly to code entities:

```mermaid
graph TB
    subgraph "Controller Process"
        RayPPOTrainer["RayPPOTrainer.fit()"]
        DataLoader["DataLoader"]
    end
    
    subgraph "Worker Groups"
        ARWG["actor_rollout_ref_wg<br/>WorkerGroup"]
        CWG["critic_wg<br/>WorkerGroup"] 
        RWG["reward_wg<br/>WorkerGroup"]
    end
    
    subgraph "Individual Workers"
        subgraph "FSDP Backend"
            FSDP_ARW["fsdp_workers.py<br/>ActorRolloutRefWorker"]
            FSDP_CW["fsdp_workers.py<br/>CriticWorker"]
            FSDP_RW["fsdp_workers.py<br/>RewardModelWorker"]
        end
        
        subgraph "Megatron Backend"
            MEG_ARW["megatron_workers.py<br/>ActorRolloutRefWorker"]
            MEG_CW["megatron_workers.py<br/>CriticWorker"] 
            MEG_RW["megatron_workers.py<br/>RewardModelWorker"]
        end
    end
    
    subgraph "Resource Pools"
        ActorPool["Actor Resource Pool<br/>GPUs 0-3"]
        CriticPool["Critic Resource Pool<br/>GPUs 4-7"]
        RewardPool["Reward Resource Pool<br/>GPUs 8-11"]
    end
    
    RayPPOTrainer --> DataLoader
    RayPPOTrainer --> ARWG
    RayPPOTrainer --> CWG  
    RayPPOTrainer --> RWG
    
    ARWG --> FSDP_ARW
    ARWG --> MEG_ARW
    CWG --> FSDP_CW
    CWG --> MEG_CW
    RWG --> FSDP_RW
    RWG --> MEG_RW
    
    ActorPool --> FSDP_ARW
    ActorPool --> MEG_ARW
    CriticPool --> FSDP_CW
    CriticPool --> MEG_CW
    RewardPool --> FSDP_RW
    RewardPool --> MEG_RW
```

**Title:** Worker Management Hierarchy and Code Mapping

### WorkerGroup Abstraction

Each `WorkerGroup` serves as a proxy between the controller and distributed workers, managing:

- **Worker Lifecycle**: Construction, initialization, and resource binding
- **Data Dispatch**: Splitting controller data across workers
- **Result Collection**: Gathering and concatenating worker outputs

The three primary worker groups in PPO are:
- **ActorRolloutRef**: Manages policy models (actor), sequence generation (rollout), and reference policy
- **Critic**: Manages value function estimation
- **Reward**: Manages reward model scoring

Sources: [docs/hybrid_flow.rst:110-122](), [verl/trainer/ppo/ray_trainer.py]()

## Communication Pattern and Data Flow

The framework implements a decorator-based system that simplifies distributed method calls through the `@register` pattern:

```mermaid
graph LR
    subgraph "Controller Process"
        Controller["RayPPOTrainer"]
        Data["Input Data<br/>DataProto"]
    end
    
    subgraph "WorkerGroup Proxy"
        WG["WorkerGroup"]
        Dispatcher["@register(dispatch_mode=<br/>Dispatch.DP_COMPUTE_PROTO)"]
        DataSplit["Split into<br/>DP chunks"]
    end
    
    subgraph "Distributed Workers"
        W1["Worker 1<br/>GPU 0"]
        W2["Worker 2<br/>GPU 1"] 
        W3["Worker N<br/>GPU N"]
    end
    
    subgraph "Result Collection"
        Concat["Concatenate<br/>Results"]
        Output["Output Data<br/>DataProto"]
    end
    
    Controller --> Data
    Data --> WG
    WG --> Dispatcher
    Dispatcher --> DataSplit
    DataSplit --> W1
    DataSplit --> W2
    DataSplit --> W3
    
    W1 --> Concat
    W2 --> Concat
    W3 --> Concat
    Concat --> Output
    Output --> Controller
```

**Title:** Data Dispatch and Collection Pattern

### Method Registration System

The `@register` decorator encapsulates the three-step process of distributed method calls:

1. **Data Splitting**: Partition input based on data parallel size
2. **Method Dispatch**: Send method calls with data chunks to workers via `worker.method.remote()`
3. **Result Collection**: Use `ray.get()` to collect and concatenate results

Example worker method decoration:
```python
@register(dispatch_mode=Dispatch.DP_COMPUTE_PROTO)
def generate_sequences(self, data):
    # Worker-specific computation
    pass
```

Controller usage:
```python
# Simple single-line call that internally handles distribution
output = actor_rollout_ref_wg.generate_sequences(data)
```

Sources: [docs/hybrid_flow.rst:158-175](), [verl/workers/protocol.py]()

## PPO Training Loop Integration

The HybridFlow architecture enables expressing the complete PPO algorithm as a simple single-process control flow:

```mermaid
graph TD
    subgraph "PPO Control Flow - Single Process"
        Start["Data Loader<br/>Prompts"]
        Generate["actor_rollout_ref_wg.<br/>generate_sequences()"]
        LogProb["actor_rollout_ref_wg.<br/>compute_log_prob()"]
        RefLogProb["actor_rollout_ref_wg.<br/>compute_ref_log_prob()"]
        Values["critic_wg.<br/>compute_values()"]
        Rewards["reward_wg.<br/>compute_scores()"]
        Advantages["compute_advantages()<br/>(Controller Process)"]
        UpdateActor["actor_rollout_ref_wg.<br/>update_actor()"]
        UpdateCritic["critic_wg.<br/>update_critic()"]
        End["Next Iteration"]
    end
    
    Start --> Generate
    Generate --> LogProb
    LogProb --> RefLogProb
    RefLogProb --> Values
    Values --> Rewards
    Rewards --> Advantages
    Advantages --> UpdateActor
    UpdateActor --> UpdateCritic
    UpdateCritic --> End
    End --> Start
```

**Title:** PPO Algorithm Control Flow Mapping

This control flow directly maps to the implementation in the main training loop, where each method call transparently distributes work across the appropriate worker groups while maintaining simple, readable algorithm logic.

Sources: [docs/hybrid_flow.rst:178-200](), [verl/trainer/ppo/ray_trainer.py]()

## Backend Flexibility Architecture

The separation of control and computation flows enables seamless backend switching through configuration without code changes:

| Component | FSDP Backend | Megatron Backend | vLLM Backend |
|-----------|-------------|------------------|--------------|
| **Actor Training** | `fsdp_workers.py` | `megatron_workers.py` | N/A |
| **Critic Training** | `fsdp_workers.py` | `megatron_workers.py` | N/A |
| **Rollout Generation** | `fsdp_workers.py` | `megatron_workers.py` | `vllm_rollout.py` |
| **Weight Synchronization** | `fsdp_vllm.py` | `megatron_vllm.py` | N/A |

The framework provides `3D-HybridEngine` components for efficient model weight resharding between different backends, enabling optimal performance combinations like Megatron training with vLLM inference.

Sources: [verl/workers/sharding_manager/](), [docs/hybrid_flow.rst:207-264]()

---

# Page: HybridFlow Framework

# HybridFlow Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/hybrid_flow.rst](AgentGym-RL/docs/hybrid_flow.rst)

</details>



This document explains the HybridFlow framework, the core architectural pattern underlying verl's design. HybridFlow separates control flow (single controller process) from computation flow (distributed worker processes) to enable flexible reinforcement learning training systems for large language models.

For information about specific RL algorithm implementations using HybridFlow, see [PPO Implementation](#3.3). For details about Ray's role in distributed computing, see [Distributed Computing with Ray](#3.2).

## Architecture Overview

HybridFlow addresses the fundamental challenge of scaling reinforcement learning algorithms to large language models. Unlike traditional neural network training where computation can be embedded within a single control process, LLM-scale RL requires multi-process computation while maintaining algorithm simplicity.

The framework adopts a hybrid approach where:
- **Control Flow**: Single-process controller that implements RL algorithm logic
- **Computation Flow**: Multi-process distributed workers that handle model operations

### HybridFlow Pattern

```mermaid
graph TB
    subgraph "Single Controller Process"
        CONTROLLER["main_task()"]
        TRAINER["RayPPOTrainer"]
        REWARD_MGR["RewardManager"]
    end
    
    subgraph "Distributed Worker Groups"
        subgraph "ActorRolloutRef WorkerGroup"
            ARW1["ActorRolloutRefWorker 1"]
            ARW2["ActorRolloutRefWorker N"]
        end
        
        subgraph "Critic WorkerGroup"
            CW1["CriticWorker 1"]
            CW2["CriticWorker N"]
        end
        
        subgraph "Reward WorkerGroup"
            RW1["RewardModelWorker 1"]
            RW2["RewardModelWorker N"]
        end
    end
    
    subgraph "Resource Management"
        RAY_POOL["RayResourcePool"]
        GPU_MAPPING["GPU Allocation"]
    end
    
    CONTROLLER --> TRAINER
    TRAINER --> ARW1
    TRAINER --> ARW2
    TRAINER --> CW1
    TRAINER --> CW2
    TRAINER --> RW1
    TRAINER --> RW2
    
    RAY_POOL --> GPU_MAPPING
    GPU_MAPPING --> ARW1
    GPU_MAPPING --> ARW2
    GPU_MAPPING --> CW1
    GPU_MAPPING --> CW2
    GPU_MAPPING --> RW1
    GPU_MAPPING --> RW2
```

Sources: [AgentGym-RL/docs/hybrid_flow.rst:79-86]()

## Single Controller Design

The controller operates as a single process that orchestrates the entire RL training pipeline. This design choice provides significant advantages for algorithm development and maintenance.

### Controller Implementation

The main controller function is implemented as a Ray remote task that manages the complete training workflow:

```mermaid
graph LR
    subgraph "Controller Process Flow"
        MAIN_TASK["main_task()"]
        PPO_TRAINER["RayPPOTrainer"]
        FIT_METHOD["fit()"]
        
        MAIN_TASK --> PPO_TRAINER
        PPO_TRAINER --> FIT_METHOD
    end
    
    subgraph "Training Loop"
        DATALOADER["DataLoader"]
        ROLLOUT["generate_sequences()"]
        ADVANTAGE["compute_advantages()"]
        UPDATE["update_actor()"]
        
        DATALOADER --> ROLLOUT
        ROLLOUT --> ADVANTAGE
        ADVANTAGE --> UPDATE
        UPDATE --> DATALOADER
    end
    
    FIT_METHOD --> DATALOADER
```

The controller is responsible for:
- Constructing and managing WorkerGroups
- Implementing the main PPO algorithm loop
- Handling data flow between computation stages
- Managing checkpointing and logging

Sources: [AgentGym-RL/docs/hybrid_flow.rst:90-98](), [AgentGym-RL/docs/hybrid_flow.rst:99-108]()

## Worker Organization

Workers are organized into WorkerGroups that manage specific computational responsibilities. Each WorkerGroup acts as a proxy between the single controller and multiple distributed workers.

### WorkerGroup Architecture

```mermaid
graph TB
    subgraph "WorkerGroup Structure"
        WG["WorkerGroup"]
        
        subgraph "Worker Instances"
            W1["Worker 1<br/>GPU 0"]
            W2["Worker 2<br/>GPU 1"]
            WN["Worker N<br/>GPU N-1"]
        end
        
        subgraph "Method Binding"
            METHOD1["@register decorated method"]
            DISPATCH["Data Dispatch Logic"]
            COLLECT["Data Collection Logic"]
        end
    end
    
    subgraph "Controller Interaction"
        CONTROLLER["Controller Process"]
        SINGLE_CALL["wg.method_name(data)"]
    end
    
    WG --> W1
    WG --> W2
    WG --> WN
    
    WG --> METHOD1
    METHOD1 --> DISPATCH
    METHOD1 --> COLLECT
    
    CONTROLLER --> SINGLE_CALL
    SINGLE_CALL --> WG
```

### Core WorkerGroups

The PPO implementation defines three primary WorkerGroups:

| WorkerGroup | Purpose | Key Methods |
|-------------|---------|-------------|
| `ActorRolloutRef` | Actor model, rollout generation, reference policy | `generate_sequences()`, `compute_log_prob()`, `compute_ref_log_prob()` |
| `Critic` | Value function estimation | `compute_values()`, `update_critic()` |
| `Reward` | Reward computation | `compute_scores()` |

Each WorkerGroup can be configured to colocate different functionalities for efficiency. For example, `ActorRolloutRefWorker` can run as separate components or combined actor/rollout/reference for faster weight transfer.

Sources: [AgentGym-RL/docs/hybrid_flow.rst:110-123](), [AgentGym-RL/docs/hybrid_flow.rst:116-121]()

## Dispatch System

The dispatch system enables the controller to interact with WorkerGroups using simple method calls while automatically handling data parallelism and result aggregation.

### Register Decorator

The `@register` decorator transforms worker methods into distributed operations:

```mermaid
graph LR
    subgraph "Without @register"
        MANUAL["Manual Distribution"]
        SPLIT["data.split(dp_size)"]
        REMOTE["worker.method.remote()"]
        COLLECT["ray.get() + concat"]
        
        MANUAL --> SPLIT
        SPLIT --> REMOTE  
        REMOTE --> COLLECT
    end
    
    subgraph "With @register"
        DECORATOR["@register(dispatch_mode)"]
        SIMPLE_CALL["wg.method_name(data)"]
        AUTO_RESULT["Automatic result"]
        
        DECORATOR --> SIMPLE_CALL
        SIMPLE_CALL --> AUTO_RESULT
    end
```

### Dispatch Modes

Common dispatch modes handle different data distribution patterns:

| Dispatch Mode | Purpose | Data Flow |
|---------------|---------|-----------|
| `Dispatch.DP_COMPUTE_PROTO` | Data parallel computation | Split input → Distribute → Collect → Concatenate |
| `Dispatch.BROADCAST` | Broadcast same data to all workers | Broadcast → Compute → Collect |
| `Dispatch.ALL_GATHER` | Gather results from all workers | Local compute → All-gather results |

Sources: [AgentGym-RL/docs/hybrid_flow.rst:158-176]()

## Implementation Details

### PPO Training Loop

The HybridFlow pattern enables writing the PPO algorithm as if it were a single-process program:

```mermaid
graph TD
    subgraph "PPO Training Loop"
        START["Start Iteration"]
        GENERATE["actor_rollout_ref_wg.generate_sequences()"]
        LOG_PROB["actor_rollout_ref_wg.compute_log_prob()"]
        REF_PROB["actor_rollout_ref_wg.compute_ref_log_prob()"]
        VALUES["critic_wg.compute_values()"]
        REWARDS["reward_wg.compute_scores()"]
        ADVANTAGES["compute_advantages()<br/>(controller process)"]
        UPDATE_ACTOR["actor_rollout_ref_wg.update_actor()"]
        UPDATE_CRITIC["critic_wg.update_critic()"]
        END["End Iteration"]
        
        START --> GENERATE
        GENERATE --> LOG_PROB
        LOG_PROB --> REF_PROB
        REF_PROB --> VALUES
        VALUES --> REWARDS
        REWARDS --> ADVANTAGES
        ADVANTAGES --> UPDATE_ACTOR
        UPDATE_ACTOR --> UPDATE_CRITIC
        UPDATE_CRITIC --> END
        END --> START
    end
```

This abstraction hides the complexity of distributed computation while maintaining the clarity of the algorithm logic.

Sources: [AgentGym-RL/docs/hybrid_flow.rst:178-200]()

### File Organization

The HybridFlow implementation is organized across several key modules:

| Module | Purpose | Key Files |
|--------|---------|-----------|
| `trainer/` | Controller implementation | `main_ppo.py`, `ppo/ray_trainer.py` |
| `workers/` | Worker definitions and interfaces | `fsdp_workers.py`, `megatron_workers.py` |
| `protocol.py` | Data protocol definitions | DataProto interface |
| `third_party/vllm/` | Backend adaptors | Weight loaders, parallel state management |

Sources: [AgentGym-RL/docs/hybrid_flow.rst:206-264]()

## Backend Flexibility

HybridFlow's separation of concerns enables seamless backend switching without algorithm modifications. The same control flow can work with different computation backends:

```mermaid
graph TB
    subgraph "Algorithm Control Flow"
        ALGORITHM["PPO Algorithm Logic"]
    end
    
    subgraph "Training Backends"
        FSDP["FSDP Backend<br/>fsdp_workers.py"]
        MEGATRON["Megatron Backend<br/>megatron_workers.py"]
    end
    
    subgraph "Inference Backends"
        VLLM["vLLM Backend<br/>vllm_rollout.py"]
        TGI["TGI Backend<br/>hf_rollout.py"]
    end
    
    subgraph "Model Sharding"
        FSDP_VLLM["fsdp_vllm.py"]
        MEGATRON_VLLM["megatron_vllm.py"]
        FSDP_ULYSSES["fsdp_ulysses.py"]
    end
    
    ALGORITHM --> FSDP
    ALGORITHM --> MEGATRON
    ALGORITHM --> VLLM
    ALGORITHM --> TGI
    
    FSDP --> FSDP_VLLM
    MEGATRON --> MEGATRON_VLLM
    FSDP --> FSDP_ULYSSES
    VLLM --> FSDP_VLLM
    VLLM --> MEGATRON_VLLM
```

This flexibility allows users to:
- Mix training backends (FSDP/Megatron) with inference backends (vLLM/TGI)
- Switch backends through configuration without code changes
- Optimize for different scenarios (research vs. production)

Sources: [AgentGym-RL/docs/hybrid_flow.rst:202-205](), [AgentGym-RL/docs/hybrid_flow.rst:237-260]()

## Key Benefits

The HybridFlow framework provides several advantages for RL system development:

1. **Algorithm Simplicity**: Write RL algorithms as single-process programs while leveraging distributed computation
2. **Backend Reusability**: Decouple algorithm logic from computation backends for maximum flexibility  
3. **Resource Efficiency**: Optimize placement and resource allocation independently from algorithm logic
4. **Development Velocity**: Rapid prototyping and experimentation with different backend combinations

Sources: [AgentGym-RL/docs/hybrid_flow.rst:202-205]()

---

# Page: Distributed Computing with Ray

# Distributed Computing with Ray

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/advance/placement.rst](AgentGym-RL/docs/advance/placement.rst)

</details>



This document explains how verl leverages Ray for distributed computing to orchestrate RL training across multiple GPUs and nodes. It covers the resource management system, worker orchestration patterns, and data flow mechanisms that enable the HybridFlow architecture to scale efficiently.

For information about the overall HybridFlow pattern design, see [HybridFlow Framework](#3.1). For specific PPO training implementation details, see [PPO Implementation](#3.3).

## Ray's Role in verl Architecture

Ray serves as the distributed computing backbone that enables verl's HybridFlow pattern. The framework uses Ray to separate control flow (single controller process) from computation flow (distributed worker processes), allowing algorithm developers to write simple single-process code while transparently leveraging distributed computation.

### Core Ray Integration Pattern

```mermaid
graph TB
    subgraph "Single Controller Process"
        MainTrainer["RayPPOTrainer<br/>(main process)"]
        ResourcePool["RayResourcePool<br/>(resource management)"]
    end
    
    subgraph "Distributed Ray Actors"
        ActorGroup["ActorRolloutRef<br/>(actor workers)"]
        CriticGroup["CriticWorkerGroup<br/>(critic workers)"]
        RewardGroup["RewardWorkerGroup<br/>(reward workers)"]
    end
    
    subgraph "Ray Runtime"
        Scheduler["Ray Scheduler"]
        ObjectStore["Ray Object Store"]
        NodeManager["Ray Node Manager"]
    end
    
    MainTrainer --> ResourcePool
    ResourcePool --> ActorGroup
    ResourcePool --> CriticGroup  
    ResourcePool --> RewardGroup
    
    ActorGroup --> Scheduler
    CriticGroup --> Scheduler
    RewardGroup --> Scheduler
    
    Scheduler --> ObjectStore
    Scheduler --> NodeManager
```

Sources: [AgentGym-RL/docs/advance/placement.rst:1-11]()

## Resource Management with RayResourcePool

The `RayResourcePool` class manages GPU allocation and worker-to-resource mappings across the distributed system. It provides a unified interface for managing heterogeneous compute resources required by different worker types.

### Resource Pool Architecture

```mermaid
graph LR
    subgraph "RayResourcePool"
        PoolManager["resource_pool<br/>(allocation logic)"]
        Mapping["worker_gpu_mapping<br/>(resource assignment)"]
    end
    
    subgraph "Worker Groups"
        ActorWorkers["actor_rollout_ref<br/>(N workers)"]
        CriticWorkers["critic_workers<br/>(M workers)"]
        RewardWorkers["reward_workers<br/>(K workers)"]
    end
    
    subgraph "Physical Resources"
        GPU0["GPU:0"]
        GPU1["GPU:1"]
        GPUn["GPU:n"]
    end
    
    PoolManager --> Mapping
    Mapping --> ActorWorkers
    Mapping --> CriticWorkers
    Mapping --> RewardWorkers
    
    ActorWorkers --> GPU0
    CriticWorkers --> GPU1
    RewardWorkers --> GPUn
```

The resource pool handles:
- **GPU allocation**: Assigning specific GPUs to worker groups based on memory requirements
- **Worker placement**: Ensuring workers are co-located with their assigned compute resources  
- **Resource isolation**: Preventing resource conflicts between different worker types

Sources: [AgentGym-RL/docs/advance/placement.rst:7-8]()

## Worker Groups and Orchestration

verl organizes Ray actors into specialized worker groups, each handling a specific aspect of the RL training pipeline. The `RayWorkerGroup` abstraction provides a unified interface for managing these distributed worker collections.

### Worker Group Types and Responsibilities

```mermaid
graph TB
    subgraph "ActorRolloutRef Workers"
        ARW1["actor_rollout_ref[0]<br/>• Generate responses<br/>• Run inference<br/>• Handle vLLM/TGI backends"]
        ARW2["actor_rollout_ref[1]"]
        ARWn["actor_rollout_ref[n]"]
    end
    
    subgraph "Critic Workers"
        CW1["critic_worker[0]<br/>• Value function training<br/>• FSDP/Megatron backends<br/>• Gradient computation"]
        CW2["critic_worker[1]"]
        CWm["critic_worker[m]"]
    end
    
    subgraph "Reward Workers"  
        RW1["reward_worker[0]<br/>• Reward computation<br/>• Rule-based scoring<br/>• Model-based evaluation"]
        RW2["reward_worker[1]"]
        RWk["reward_worker[k]"]
    end
    
    subgraph "Coordination Layer"
        Controller["RayPPOTrainer<br/>• Orchestrates workers<br/>• Manages data flow<br/>• Handles synchronization"]
    end
    
    Controller --> ARW1
    Controller --> ARW2  
    Controller --> ARWn
    Controller --> CW1
    Controller --> CW2
    Controller --> CWm
    Controller --> RW1
    Controller --> RW2
    Controller --> RWk
```

Each worker group operates independently but coordinates through the central controller:

| Worker Type | Ray Actor Class | Primary Function | Backend Integration |
|-------------|-----------------|------------------|-------------------|
| Actor Rollout | `ActorRolloutRef` | Response generation, policy inference | vLLM, TGI, SGLang |
| Critic | `CriticWorkerGroup` | Value function training, advantage computation | FSDP, Megatron-LM |
| Reward | `RewardWorkerGroup` | Reward scoring, preference evaluation | Rule-based, Model-based |

Sources: [AgentGym-RL/docs/advance/placement.rst:7-8]()

## Data Dispatch and Collection Patterns

The distributed data flow in verl follows a hub-and-spoke pattern where the controller dispatches work to workers and collects results. Ray's object store provides efficient zero-copy data sharing for large tensors and model states.

### Data Flow Architecture

```mermaid
graph LR
    subgraph "Controller Process"
        DataLoader["data_loader<br/>(batch preparation)"]
        Dispatcher["dispatch_fn<br/>(work distribution)"]
        Collector["collect_fn<br/>(result aggregation)"]
    end
    
    subgraph "Ray Object Store"
        ObjectRef1["ray.ObjectRef<br/>(prompts)"]
        ObjectRef2["ray.ObjectRef<br/>(responses)"] 
        ObjectRef3["ray.ObjectRef<br/>(rewards)"]
    end
    
    subgraph "Worker Processes"
        Worker1["worker.remote()<br/>(computation)"]
        Worker2["worker.remote()<br/>(computation)"]
        WorkerN["worker.remote()<br/>(computation)"]
    end
    
    DataLoader --> Dispatcher
    Dispatcher --> ObjectRef1
    ObjectRef1 --> Worker1
    ObjectRef1 --> Worker2
    ObjectRef1 --> WorkerN
    
    Worker1 --> ObjectRef2
    Worker2 --> ObjectRef2  
    WorkerN --> ObjectRef2
    
    ObjectRef2 --> Collector
    Collector --> ObjectRef3
```

### Execution and Collection Workflow

The distributed computation follows these key patterns:

1. **Work Distribution**: Controller creates Ray object references for input data and dispatches them to worker groups
2. **Parallel Execution**: Workers execute computations independently using their assigned resources
3. **Result Collection**: Controller gathers Ray object references from workers and materializes results
4. **Synchronization**: Built-in Ray mechanisms handle worker synchronization and fault tolerance

The `RayWorkerGroup` provides methods for:
- **Initialization**: `init_workers()` for distributed worker setup
- **Execution**: `execute_distributed()` for parallel computation dispatch  
- **Collection**: `collect_results()` for gathering and aggregating worker outputs

Sources: [AgentGym-RL/docs/advance/placement.rst:8-10]()

## Implementation Integration

The Ray distributed computing layer integrates seamlessly with verl's training backends through the resource pool abstraction. Workers can be dynamically allocated to different backends (FSDP, Megatron-LM, vLLM) while maintaining unified resource management.

### Backend Integration Pattern

```mermaid
graph TB
    subgraph "Ray Resource Management"
        ResourcePool["RayResourcePool"]
        Placement["placement_strategy"]
    end
    
    subgraph "Training Backends"
        FSDPWorkers["FSDP Workers<br/>pytorch_fsdp_backend"]
        MegatronWorkers["Megatron Workers<br/>megatron_backend"]  
    end
    
    subgraph "Inference Backends"
        VLLMWorkers["vLLM Workers<br/>vllm_rollout_ref"]
        TGIWorkers["TGI Workers<br/>tgi_rollout_ref"]
    end
    
    ResourcePool --> Placement
    Placement --> FSDPWorkers
    Placement --> MegatronWorkers
    Placement --> VLLMWorkers  
    Placement --> TGIWorkers
    
    FSDPWorkers --> GPU_Train["Training GPUs"]
    MegatronWorkers --> GPU_Train
    VLLMWorkers --> GPU_Infer["Inference GPUs"]
    TGIWorkers --> GPU_Infer
```

This architecture enables:
- **Mixed precision**: Different worker groups can use different compute precisions
- **Resource isolation**: Training and inference workloads use separate GPU pools
- **Dynamic scaling**: Worker groups can be resized based on workload requirements
- **Fault tolerance**: Ray handles worker failures and automatic recovery

For detailed tutorials and examples of the Ray API design patterns used in verl, refer to the interactive notebook tutorial that demonstrates resource pool initialization and distributed computation execution.

Sources: [AgentGym-RL/docs/advance/placement.rst:9-11]()

---

# Page: PPO Implementation

# PPO Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/examples/ppo_code_architecture.rst](AgentGym-RL/docs/examples/ppo_code_architecture.rst)

</details>



## Purpose and Scope

This page details the architectural implementation of Proximal Policy Optimization (PPO) training within the verl framework. It covers the `RayPPOTrainer` class structure, worker role organization, resource pool management, and the distributed training loop coordination. The implementation demonstrates how verl's HybridFlow pattern enables PPO training across different backends while maintaining a single-controller architecture.

For general information about verl's distributed computing foundations, see [Distributed Computing with Ray](#3.2). For detailed PPO algorithm usage and configuration, see [PPO Training](#5.1).

## PPO Trainer Architecture

The PPO implementation centers around the `RayPPOTrainer` class, which orchestrates distributed training through Ray workers while maintaining centralized control flow. The trainer manages multiple specialized worker groups for different aspects of PPO training.

```mermaid
graph TB
    subgraph "Single Controller Process"
        RayPPOTrainer["RayPPOTrainer<br/>verl/trainer/ppo/ray_trainer.py"]
        MainPPO["main_ppo.py<br/>Entry Point"]
        RewardManager["RewardManager<br/>Reward Computation"]
        RLHFDataset["RLHFDataset<br/>Data Loading"]
    end
    
    subgraph "Distributed Worker Groups"
        ActorRolloutRef["ActorRolloutRefWorker<br/>Policy + Rollout + Reference"]
        CriticWorker["CriticWorker<br/>Value Function"]
        RewardModelWorker["RewardModelWorker<br/>Model-based Rewards"]
    end
    
    subgraph "Resource Management"
        ResourcePoolManager["ResourcePoolManager<br/>GPU Allocation"]
        RayWorkerGroup["RayWorkerGroup<br/>Worker Coordination"]
    end
    
    subgraph "Backend Support"
        FSDPWorkers["FSDP Workers<br/>verl/workers/fsdp_workers.py"]
        MegatronWorkers["Megatron Workers<br/>verl/workers/megatron_workers.py"]
    end
    
    MainPPO --> RayPPOTrainer
    RayPPOTrainer --> RewardManager
    RayPPOTrainer --> RLHFDataset
    RayPPOTrainer --> ResourcePoolManager
    ResourcePoolManager --> RayWorkerGroup
    RayWorkerGroup --> ActorRolloutRef
    RayWorkerGroup --> CriticWorker
    RayWorkerGroup --> RewardModelWorker
    
    ActorRolloutRef --> FSDPWorkers
    ActorRolloutRef --> MegatronWorkers
    CriticWorker --> FSDPWorkers
    CriticWorker --> MegatronWorkers
```

**Sources**: [AgentGym-RL/docs/examples/ppo_code_architecture.rst:7-9](), [AgentGym-RL/docs/examples/ppo_code_architecture.rst:186-194]()

## Worker Role System

The PPO implementation uses a role-based worker organization where each role represents a specific function in the training pipeline. This design enables flexible worker deployment and resource allocation.

```mermaid
graph LR
    subgraph "Role Definitions"
        RoleEnum["Role Enum<br/>ray_trainer.py:38"]
        Actor["Actor<br/>Policy Network Only"]
        Rollout["Rollout<br/>Generation Only"] 
        ActorRollout["ActorRollout<br/>Policy + Generation"]
        Critic["Critic<br/>Value Function"]
        RefPolicy["RefPolicy<br/>Reference Policy"]
        RewardModel["RewardModel<br/>Model-based RM"]
        ActorRolloutRef["ActorRolloutRef<br/>Policy + Generation + Ref"]
    end
    
    subgraph "Worker Implementations"
        ActorRolloutRefWorker["ActorRolloutRefWorker<br/>Multi-purpose Worker"]
        CriticWorkerImpl["CriticWorker<br/>Value Function Worker"]
        RewardModelWorkerImpl["RewardModelWorker<br/>Reward Model Worker"]
    end
    
    subgraph "Role-Worker Mapping"
        RoleWorkerMapping["role_worker_mapping<br/>Dict[Role, WorkerClass]"]
    end
    
    RoleEnum --> Actor
    RoleEnum --> Rollout
    RoleEnum --> ActorRollout
    RoleEnum --> Critic
    RoleEnum --> RefPolicy
    RoleEnum --> RewardModel
    RoleEnum --> ActorRolloutRef
    
    ActorRollout --> ActorRolloutRefWorker
    Critic --> CriticWorkerImpl
    RefPolicy --> ActorRolloutRefWorker
    RewardModel --> RewardModelWorkerImpl
    ActorRolloutRef --> ActorRolloutRefWorker
    
    ActorRolloutRefWorker --> RoleWorkerMapping
    CriticWorkerImpl --> RoleWorkerMapping
    RewardModelWorkerImpl --> RoleWorkerMapping
```

### Role Configuration

The system defines specific roles for PPO training with clear responsibilities:

| Role | Worker Class | Purpose |
|------|-------------|---------|
| `ActorRollout` | `ActorRolloutRefWorker` | Combined policy network and generation |
| `Critic` | `CriticWorker` | Value function estimation |
| `RefPolicy` | `ActorRolloutRefWorker` | Reference policy for KL divergence |
| `RewardModel` | `RewardModelWorker` | Model-based reward computation |

The `ActorRolloutRefWorker` serves multiple roles through configuration, enabling efficient resource utilization by combining related functions in a single worker process.

**Sources**: [AgentGym-RL/docs/examples/ppo_code_architecture.rst:66-70](), [AgentGym-RL/docs/examples/ppo_code_architecture.rst:88-101]()

## Resource Pool Management

The PPO implementation uses a resource pool system to manage GPU allocation across different worker groups. This enables flexible deployment strategies from co-located to fully distributed setups.

```mermaid
graph TB
    subgraph "Resource Pool Configuration"
        ResourcePoolSpec["resource_pool_spec<br/>Dict[str, List[int]]"]
        GlobalPoolId["global_pool_id<br/>'global_pool'"]
        PoolMapping["mapping<br/>Dict[Role, str]"]
    end
    
    subgraph "Resource Allocation"
        ResourcePoolManager2["ResourcePoolManager<br/>GPU Allocation Logic"]
        NodeConfig["config.trainer.nnodes<br/>Number of Nodes"]
        GPUsPerNode["config.trainer.n_gpus_per_node<br/>GPUs per Node"]
    end
    
    subgraph "Worker Placement"
        ActorRolloutPlacement["ActorRollout → global_pool"]
        CriticPlacement["Critic → global_pool"] 
        RefPolicyPlacement["RefPolicy → global_pool"]
        RewardModelPlacement["RewardModel → global_pool"]
    end
    
    ResourcePoolSpec --> GlobalPoolId
    NodeConfig --> ResourcePoolSpec
    GPUsPerNode --> ResourcePoolSpec
    ResourcePoolSpec --> ResourcePoolManager2
    PoolMapping --> ResourcePoolManager2
    
    ResourcePoolManager2 --> ActorRolloutPlacement
    ResourcePoolManager2 --> CriticPlacement
    ResourcePoolManager2 --> RefPolicyPlacement
    ResourcePoolManager2 --> RewardModelPlacement
```

### Co-located Placement Strategy

The default PPO configuration uses a co-located placement where all roles share the same GPU resource pool:

```python
global_pool_id = 'global_pool'
resource_pool_spec = {
    global_pool_id: [config.trainer.n_gpus_per_node] * config.trainer.nnodes,
}
mapping = {
    Role.ActorRollout: global_pool_id,
    Role.Critic: global_pool_id,
    Role.RefPolicy: global_pool_id,
}
```

This approach maximizes GPU utilization by allowing different models to share the same hardware resources during different phases of training.

**Sources**: [AgentGym-RL/docs/examples/ppo_code_architecture.rst:72-80](), [AgentGym-RL/docs/examples/ppo_code_architecture.rst:116-128]()

## Backend Integration

The PPO trainer supports multiple training backends through conditional worker selection. The backend choice determines the underlying distributed training framework while maintaining the same high-level API.

```mermaid
graph TD
    subgraph "Backend Selection Logic"
        ConfigStrategy["config.actor_rollout_ref.actor.strategy"]
        FSDPCheck["strategy == 'fsdp'"]
        MegatronCheck["strategy == 'megatron'"]
    end
    
    subgraph "FSDP Backend Path"
        FSDPWorkers2["verl.workers.fsdp_workers<br/>ActorRolloutRefWorker<br/>CriticWorker"]
        RayWorkerGroup2["verl.single_controller.ray<br/>RayWorkerGroup"]
    end
    
    subgraph "Megatron Backend Path"
        MegatronWorkers2["verl.workers.megatron_workers<br/>ActorRolloutRefWorker<br/>CriticWorker"]
        NVMegatronRayWorkerGroup["verl.single_controller.ray.megatron<br/>NVMegatronRayWorkerGroup"]
    end
    
    subgraph "Trainer Initialization"
        WorkerClasses["Worker Classes"]
        WorkerGroupClass["Worker Group Class"]
        RayPPOTrainerInit["RayPPOTrainer(...)")
    end
    
    ConfigStrategy --> FSDPCheck
    ConfigStrategy --> MegatronCheck
    
    FSDPCheck --> FSDPWorkers2
    FSDPCheck --> RayWorkerGroup2
    MegatronCheck --> MegatronWorkers2
    MegatronCheck --> NVMegatronRayWorkerGroup
    
    FSDPWorkers2 --> WorkerClasses
    MegatronWorkers2 --> WorkerClasses
    RayWorkerGroup2 --> WorkerGroupClass
    NVMegatronRayWorkerGroup --> WorkerGroupClass
    
    WorkerClasses --> RayPPOTrainerInit
    WorkerGroupClass --> RayPPOTrainerInit
```

### Backend-Specific Worker Selection

The implementation uses runtime configuration to select appropriate worker classes and coordination mechanisms:

- **FSDP Backend**: Uses PyTorch FSDP workers with standard Ray coordination
- **Megatron Backend**: Uses Megatron-LM workers with specialized NVMegatron Ray coordination

Both backends share the same `ActorRolloutRefWorker` and `CriticWorker` interfaces but implement different underlying distributed training strategies.

**Sources**: [AgentGym-RL/docs/examples/ppo_code_architecture.rst:49-62]()

## Training Loop Coordination

The `RayPPOTrainer` orchestrates the complete PPO training process through a two-phase initialization and execution pattern.

```mermaid
graph TB
    subgraph "Trainer Initialization"
        TrainerConstruct["RayPPOTrainer(...)<br/>Constructor"]
        InitWorkers["trainer.init_workers()<br/>Model Loading"]
        FitTraining["trainer.fit()<br/>Training Loop"]
    end
    
    subgraph "Initialization Phase"
        TokenizerSetup["Tokenizer Configuration"]
        RoleWorkerSetup["Role-Worker Mapping"]
        ResourcePoolSetup["Resource Pool Manager"]
        RewardFunctionSetup["Reward Functions"]
        WorkerGroupSetup["Ray Worker Group"]
    end
    
    subgraph "Training Execution Phase"
        ModelAllocation["Model Allocation to GPUs"]
        DataLoading["RLHFDataset Loading"]
        TrainingIterations["PPO Training Iterations"]
        RewardComputation["Reward Score Computation"]
    end
    
    TrainerConstruct --> TokenizerSetup
    TrainerConstruct --> RoleWorkerSetup
    TrainerConstruct --> ResourcePoolSetup
    TrainerConstruct --> RewardFunctionSetup
    TrainerConstruct --> WorkerGroupSetup
    
    InitWorkers --> ModelAllocation
    FitTraining --> DataLoading
    FitTraining --> TrainingIterations
    FitTraining --> RewardComputation
    
    TokenizerSetup --> InitWorkers
    RoleWorkerSetup --> InitWorkers
    ResourcePoolSetup --> InitWorkers
    RewardFunctionSetup --> FitTraining
    WorkerGroupSetup --> InitWorkers
```

### Reward Function Integration

The PPO trainer integrates both rule-based and model-based reward computation through the `RewardManager`:

- **Rule-based rewards**: Task-specific functions (e.g., `gsm8k.compute_score`, `math.compute_score`)
- **Model-based rewards**: HuggingFace `AutoModelForSequenceClassification` models
- **Hybrid rewards**: Combination of multiple reward sources based on data tags

The reward computation is decoupled from the main training loop, allowing for flexible reward function composition and validation.

**Sources**: [AgentGym-RL/docs/examples/ppo_code_architecture.rst:186-201](), [AgentGym-RL/docs/examples/ppo_code_architecture.rst:133-149](), [AgentGym-RL/docs/examples/ppo_code_architecture.rst:170-177]()

---

# Page: Training and Inference Backends

# Training and Inference Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/README_vllm0.7.md](AgentGym-RL/docs/README_vllm0.7.md)
- [AgentGym-RL/docs/advance/fsdp_extension.rst](AgentGym-RL/docs/advance/fsdp_extension.rst)
- [AgentGym-RL/docs/advance/megatron_extension.rst](AgentGym-RL/docs/advance/megatron_extension.rst)

</details>



This document covers the training and inference backend systems in verl, explaining the available options and how they integrate with the HybridFlow architecture. verl's modular design allows flexible mixing and matching of training backends (FSDP, Megatron-LM) with inference backends (vLLM, TGI) through configuration.

For information about configuring specific backend parameters, see [Configuration](#7). For implementation details of the PPO training loop, see [PPO Implementation](#3.3).

## Backend Architecture Overview

verl implements a multi-backend architecture that separates training computation from inference/rollout computation. This separation enables optimal resource utilization and backend-specific optimizations.

### Backend Integration Pattern

```mermaid
graph TD
    subgraph "Controller Process"
        RayPPOTrainer["RayPPOTrainer<br/>main_ppo.py"]
        ResourcePool["RayResourcePool<br/>GPU allocation"]
    end
    
    subgraph "Training Worker Group"
        TrainingBackend{"Training Backend Selection"}
        FSDPWorker["FSDPWorker<br/>fsdp_worker.py"]
        MegatronWorker["MegatronWorker<br/>megatron_worker.py"]
    end
    
    subgraph "Rollout Worker Group"  
        RolloutBackend{"Rollout Backend Selection"}
        VLLMWorker["vLLMWorker<br/>vllm_rollout_ref.py"]
        TGIWorker["TGIWorker<br/>hf_rollout_ref.py"]
    end
    
    subgraph "Model Synchronization"
        HybridEngine["3D-HybridEngine<br/>Efficient weight transfer"]
        WeightLoader["Weight Loaders<br/>Backend-specific sync"]
    end
    
    RayPPOTrainer --> ResourcePool
    ResourcePool --> TrainingBackend
    ResourcePool --> RolloutBackend
    
    TrainingBackend --> FSDPWorker
    TrainingBackend --> MegatronWorker
    
    RolloutBackend --> VLLMWorker  
    RolloutBackend --> TGIWorker
    
    FSDPWorker --> HybridEngine
    MegatronWorker --> HybridEngine
    HybridEngine --> WeightLoader
    WeightLoader --> VLLMWorker
    WeightLoader --> TGIWorker
```

Sources: [verl/trainer/ppo/ray_ppo_trainer.py:1-50](), [verl/workers/fsdp_worker.py:1-30](), [verl/workers/megatron_worker.py:1-30]()

## Training Backends

### FSDP Backend

The FSDP (Fully Sharded Data Parallel) backend uses PyTorch's native distributed training capabilities. It's designed for research environments and supports rapid prototyping.

#### Key Components

```mermaid
graph LR
    subgraph "FSDP Training Pipeline"
        FSDPWorker["FSDPWorker<br/>fsdp_worker.py"]
        FSDPTrainer["FSDPTrainer<br/>fsdp_trainer.py"] 
        HFModel["HuggingFace Models<br/>AutoModelForCausalLM"]
        FSDPWrapper["FSDP Wrapper<br/>PyTorch FSDP"]
    end
    
    subgraph "Weight Synchronization"
        DTensorLoader["dtensor_weight_loader<br/>Layer-by-layer loading"]
        HFLoader["hf_weight_loader<br/>Full state_dict loading"]
        WeightUtils["weight_utils.py<br/>Redistribution logic"]
    end
    
    FSDPWorker --> FSDPTrainer
    FSDPTrainer --> HFModel
    HFModel --> FSDPWrapper
    
    FSDPWrapper --> DTensorLoader
    FSDPWrapper --> HFLoader
    DTensorLoader --> WeightUtils
    HFLoader --> WeightUtils
```

Sources: [verl/workers/fsdp_worker.py:1-100](), [verl/trainer/fsdp_trainer.py:1-50](), [docs/advance/fsdp_extension.rst:1-95]()

The FSDP backend supports the following models through `dtensor_weight_loader`:

| Model Class | Registry Name | Memory Optimization |
|-------------|---------------|---------------------|
| `GPT2LMHeadModel` | gpt2 | Layer-by-layer loading |
| `LlamaForCausalLM` | llama | Layer-by-layer loading |
| `Qwen2ForCausalLM` | qwen2 | Layer-by-layer loading |
| `GemmaForCausalLM` | gemma | Layer-by-layer loading |
| `MistralForCausalLM` | mistral | Layer-by-layer loading |

### Megatron-LM Backend  

The Megatron-LM backend provides production-scale distributed training with 3D parallelism (data, tensor, pipeline) and advanced optimizations.

#### Key Components

```mermaid
graph TD
    subgraph "Megatron Training Pipeline"
        MegatronWorker["MegatronWorker<br/>megatron_worker.py"]
        MegatronTrainer["MegatronTrainer<br/>megatron_trainer.py"]
        ModelImpl["modeling_llama_megatron.py<br/>Custom model implementation"]
        ParallelEngine["Megatron Parallel Engine<br/>3D parallelism"]
    end
    
    subgraph "Model Registry"
        ModelRegistry["registry.py<br/>Model registration"]
        WeightLoaderRegistry["weight_loader_registry.py<br/>Checkpoint loaders"]
    end
    
    subgraph "Weight Management"
        MegatronWeightLoader["megatron_weight_loaders.py<br/>Cross-backend sync"]
        CheckpointUtils["Checkpoint utilities<br/>HF to partitioned"]
    end
    
    MegatronWorker --> MegatronTrainer
    MegatronTrainer --> ModelImpl
    ModelImpl --> ParallelEngine
    
    ModelImpl --> ModelRegistry
    ModelRegistry --> WeightLoaderRegistry
    
    ParallelEngine --> MegatronWeightLoader
    WeightLoaderRegistry --> CheckpointUtils
    CheckpointUtils --> MegatronWeightLoader
```

Sources: [verl/workers/megatron_worker.py:1-50](), [verl/models/llama/megatron/modeling_llama_megatron.py:1-30](), [docs/advance/megatron_extension.rst:1-26]()

## Inference Backends

### vLLM Backend

The vLLM backend provides high-throughput inference optimized for RL rollout generation. It supports advanced features like CUDA graphs and sleep mode.

#### vLLM Integration Features

```mermaid
graph LR
    subgraph "vLLM Rollout System"
        VLLMWorker["vLLMRolloutRef<br/>vllm_rollout_ref.py"]
        VLLMEngine["vLLMEngine<br/>Inference engine"]
        SamplingParams["SamplingParams<br/>Generation config"]
        CacheEngine["CacheEngine<br/>KV cache management"]
    end
    
    subgraph "Performance Features"
        CUDAGraphs["CUDA Graphs<br/>enforce_eager=False"]
        SleepMode["Sleep Mode<br/>free_cache_engine=False"] 
        ChunkedPrefill["Chunked Prefill<br/>Supported"]
        SequencePacking["Sequence Packing<br/>Batch optimization"]
    end
    
    subgraph "Version Support"
        VLLM06["vLLM 0.6.x<br/>Basic support"]
        VLLM07["vLLM ≥0.7<br/>Enhanced features"]
        Patches["Manual Patches<br/>For stable versions"]
    end
    
    VLLMWorker --> VLLMEngine
    VLLMEngine --> SamplingParams
    VLLMEngine --> CacheEngine
    
    VLLMEngine --> CUDAGraphs
    VLLMEngine --> SleepMode
    VLLMEngine --> ChunkedPrefill
    VLLMEngine --> SequencePacking
    
    VLLM07 --> CUDAGraphs
    VLLM07 --> SleepMode
    VLLM06 --> Patches
```

Sources: [docs/README_vllm0.7.md:1-65](), [verl/workers/rollout/vllm_rollout_ref.py:1-50]()

#### vLLM Performance Optimization

The vLLM backend supports several optimization features:

- **CUDA Graphs**: Enable with `actor_rollout_ref.rollout.enforce_eager=False`
- **Sleep Mode**: Enable with `actor_rollout_ref.rollout.free_cache_engine=False`  
- **Performance Impact**: Generation time reduced from 115s (vLLM 0.6.3) to 62s (vLLM 0.7.0 + CUDA graphs)

### TGI Backend

The TGI (Text Generation Interface) backend provides HuggingFace-native inference capabilities through the `transformers` library.

```mermaid
graph LR
    subgraph "TGI Rollout System"
        TGIWorker["HuggingFaceRolloutRef<br/>hf_rollout_ref.py"]
        HFPipeline["HF Text Generation Pipeline<br/>transformers library"]
        TokenizerManager["Tokenizer Management<br/>AutoTokenizer"]
        GenerationConfig["GenerationConfig<br/>HF generation params"]
    end
    
    subgraph "Integration Features"
        HFNative["HuggingFace Native<br/>Direct model loading"]
        ConfigCompat["Config Compatibility<br/>Standard HF parameters"]
        ModelSupport["Broad Model Support<br/>Any HF model"]
    end
    
    TGIWorker --> HFPipeline
    HFPipeline --> TokenizerManager
    HFPipeline --> GenerationConfig
    
    HFPipeline --> HFNative
    HFPipeline --> ConfigCompat
    HFPipeline --> ModelSupport
```

Sources: [verl/workers/rollout/hf_rollout_ref.py:1-50]()

## Backend Selection and Configuration

### Configuration-Based Backend Selection

Backend selection is controlled through YAML configuration files. The training and rollout backends can be independently configured.

| Configuration Key | Available Options | Purpose |
|-------------------|-------------------|---------|
| `trainer.trainer_class_path` | `FSDPTrainer`, `MegatronTrainer` | Training backend selection |
| `actor_rollout_ref.rollout.backend` | `vllm`, `hf` | Rollout backend selection |
| `model.model_type` | Model-specific names | Model architecture selection |

### Backend Compatibility Matrix

| Training Backend | Inference Backend | Status | Notes |
|------------------|-------------------|--------|-------|
| FSDP | vLLM | ✅ Supported | Recommended for research |
| FSDP | TGI | ✅ Supported | HuggingFace integration |
| Megatron-LM | vLLM | ✅ Supported | Production scale |
| Megatron-LM | TGI | ⚠️ Limited | Custom model registration required |

## Model Weight Synchronization

The `3D-HybridEngine` manages efficient weight synchronization between training and inference backends, handling the complexity of different parallelism strategies and weight formats.

### Weight Loading Mechanisms

```mermaid
graph TD
    subgraph "Weight Synchronization Flow"
        TrainingModel["Training Model<br/>(FSDP/Megatron)"]
        WeightExtractor["Weight Extraction<br/>Backend-specific"]
        WeightTransformer["Weight Transformation<br/>Format conversion"]
        InferenceModel["Inference Model<br/>(vLLM/TGI)"]
    end
    
    subgraph "FSDP Path"
        FSDPModel["FSDP Model"]
        DTensorRedist["redistribute_dtensor<br/>Layer-by-layer"]
        VLLMDTensor["dtensor_weight_loaders.py<br/>Efficient loading"]
    end
    
    subgraph "Megatron Path"  
        MegatronModel["Megatron Model"]
        PartitionedWeights["Partitioned Weights<br/>TP/PP shards"]
        MegatronLoader["megatron_weight_loaders.py<br/>Cross-partition sync"]
    end
    
    TrainingModel --> WeightExtractor
    WeightExtractor --> WeightTransformer
    WeightTransformer --> InferenceModel
    
    FSDPModel --> DTensorRedist
    DTensorRedist --> VLLMDTensor
    VLLMDTensor --> InferenceModel
    
    MegatronModel --> PartitionedWeights
    PartitionedWeights --> MegatronLoader  
    MegatronLoader --> InferenceModel
```

Sources: [verl/third_party/vllm/vllm_v_0_5_4/dtensor_weight_loaders.py:1-50](), [verl/third_party/vllm/vllm_v_0_6_3/megatron_weight_loaders.py:1-30]()

The weight synchronization system addresses several challenges:

- **Memory Efficiency**: `dtensor_weight_loader` performs layer-by-layer loading to avoid OOM
- **Parallelism Mapping**: Handles conversion between different parallelism strategies
- **Format Translation**: Converts between HuggingFace, FSDP, and Megatron weight formats
- **Runtime Synchronization**: Enables efficient weight updates during training iterations

---

# Page: FSDP Training Backend

# FSDP Training Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/advance/fsdp_extension.rst](AgentGym-RL/docs/advance/fsdp_extension.rst)

</details>



## Purpose and Scope

This document covers the FSDP (Fully Sharded Data Parallel) training backend in the verl framework. The FSDP backend provides PyTorch-native distributed training capabilities optimized for research and prototyping workflows. It integrates with the HybridFlow architecture to enable efficient model training with automatic weight synchronization to inference backends.

For production-scale training with advanced parallelism strategies, see [Megatron-LM Training Backend](#4.2). For inference backend integration details, see [vLLM Inference Backend](#4.3).

## FSDP Backend Architecture

The FSDP training backend operates within verl's HybridFlow pattern, providing distributed training capabilities through PyTorch's native FSDP implementation.

```mermaid
graph TB
    subgraph "HybridFlow Controller"
        MainTrainer["RayPPOTrainer<br/>main_ppo.py"]
    end
    
    subgraph "FSDP Training Workers"
        ActorWorker["ActorRolloutRef<br/>FSDP Training"]
        CriticWorker["CriticRef<br/>FSDP Training"] 
    end
    
    subgraph "Weight Synchronization Layer"
        WeightSync["3D-HybridEngine"]
        HFLoader["hf_weight_loader.py"]
        DTensorLoader["dtensor_weight_loader.py"]
    end
    
    subgraph "vLLM Inference Workers"
        vLLMWorker["vLLMRolloutRef<br/>Inference"]
    end
    
    subgraph "Supported Models"
        LlamaModel["LlamaForCausalLM"]
        MistralModel["MistralForCausalLM"] 
        Qwen2Model["Qwen2ForCausalLM"]
        OtherModels["+ 20+ Other Models"]
    end
    
    MainTrainer --> ActorWorker
    MainTrainer --> CriticWorker
    
    ActorWorker --> WeightSync
    WeightSync --> DTensorLoader
    WeightSync --> HFLoader
    DTensorLoader --> vLLMWorker
    HFLoader --> vLLMWorker
    
    ActorWorker --> LlamaModel
    ActorWorker --> MistralModel
    ActorWorker --> Qwen2Model
    ActorWorker --> OtherModels
```

Sources: [AgentGym-RL/docs/advance/fsdp_extension.rst:1-95]()

## Model Support and Weight Loading

The FSDP backend supports any HuggingFace model through two weight loading mechanisms that handle synchronization between FSDP training workers and vLLM inference workers.

### Weight Loading Mechanisms

```mermaid
graph LR
    subgraph "FSDP Actor Model"
        FSDPWeights["FSDP Sharded Weights<br/>PyTorch FSDP Format"]
    end
    
    subgraph "Weight Synchronization"
        HFPath["hf_weight_loader.py<br/>Full State Dict"]
        DTensorPath["dtensor_weight_loader.py<br/>Layer-by-Layer Loading"]
        
        Memory1["High Memory Usage<br/>May Cause OOM"]
        Memory2["Reduced Peak Memory<br/>Memory Efficient"]
    end
    
    subgraph "vLLM Inference Model"
        vLLMWeights["vLLM Model Weights<br/>Inference Format"]
    end
    
    FSDPWeights --> HFPath
    FSDPWeights --> DTensorPath
    
    HFPath --> Memory1
    DTensorPath --> Memory2
    
    HFPath --> vLLMWeights
    DTensorPath --> vLLMWeights
```

### Supported Model Architectures

The FSDP backend provides `dtensor_weight_loader` implementations for the following models:

| Model Family | Class Name | Status |
|--------------|------------|---------|
| GPT-2 | `GPT2LMHeadModel` | ✓ Supported |
| LLaMA | `LlamaForCausalLM`, `LLaMAForCausalLM` | ✓ Supported |
| Mistral | `MistralForCausalLM` | ✓ Supported |
| InternLM | `InternLMForCausalLM` | ✓ Supported |
| Aquila | `AquilaModel`, `AquilaForCausalLM` | ✓ Supported |
| Phi-3 | `Phi3ForCausalLM` | ✓ Supported |
| Gemma | `GemmaForCausalLM`, `Gemma2ForCausalLM` | ✓ Supported |
| Code Models | `GPTBigCodeForCausalLM`, `Starcoder2ForCausalLM` | ✓ Supported |
| Qwen | `Qwen2ForCausalLM` | ✓ Supported |
| DeepSeek | `DeepseekV2ForCausalLM` | ✓ Supported |

Sources: [AgentGym-RL/docs/advance/fsdp_extension.rst:14-29]()

## Weight Loading Implementation

The weight loading system handles the complex task of synchronizing model weights between different backend formats while managing memory efficiently.

### DTensor Weight Loader Architecture

```mermaid
graph TD
    subgraph "FSDP Training Process"
        ActorWeights["actor_weights: Dict<br/>Sharded FSDP Weights"]
    end
    
    subgraph "DTensor Weight Loader Process"
        LoaderRegistry["__MODEL_DTENSOR_WEIGHT_LOADER_REGISTRY__<br/>Model-Specific Loaders"]
        RedistributeDTensor["redistribute_dtensor()<br/>Layer-by-Layer Processing"]
        WeightLoader["param.weight_loader<br/>vLLM Parameter Loading"]
    end
    
    subgraph "vLLM Model Process" 
        vLLMModel["vllm_model: nn.Module<br/>Target Inference Model"]
        ParamsDict["params_dict<br/>vLLM Named Parameters"]
    end
    
    ActorWeights --> LoaderRegistry
    LoaderRegistry --> RedistributeDTensor
    RedistributeDTensor --> WeightLoader
    WeightLoader --> ParamsDict
    ParamsDict --> vLLMModel
    
    LoaderRegistry --> WeightLoader
```

### Key Implementation Components

The `dtensor_weight_loader` system uses several key components:

- **Model Registry**: `__MODEL_DTENSOR_WEIGHT_LOADER_REGISTRY__` maps model classes to their specific weight loading functions
- **Parameter Redistribution**: `redistribute_dtensor()` function handles layer-by-layer weight distribution to reduce memory usage
- **Weight Loading Interface**: Each model's `weight_loader` function handles the actual parameter assignment with proper dtype conversion

Sources: [AgentGym-RL/docs/advance/fsdp_extension.rst:31-44]()

## Adding New Model Support

To extend FSDP backend support for new models, implement a custom `dtensor_weight_loader` following the established pattern.

### Implementation Steps

1. **Copy Base Implementation**: Extract the `load_weights` method from the corresponding vLLM model class
2. **Modify Function Signature**: Change from `load_weights(self, weights: Iterable[Tuple[str, torch.Tensor]])` to custom loader signature
3. **Add DTensor Redistribution**: Insert `redistribute_dtensor()` calls before parameter assignments
4. **Register Loader**: Add the implementation to `__MODEL_DTENSOR_WEIGHT_LOADER_REGISTRY__`

### Implementation Pattern

The following shows the key transformation pattern for implementing new model support:

```python
# Original vLLM method signature
def load_weights(self, weights: Iterable[Tuple[str, torch.Tensor]]):

# Becomes custom dtensor loader  
def model_dtensor_weight_loader(actor_weights: Dict, vllm_model: nn.Module) -> nn.Module:
```

Key modifications include:
- Replace `self` references with `vllm_model` parameter
- Change weight iteration from `weights` to `actor_weights.items()`
- Add `redistribute_dtensor()` calls before each parameter assignment
- Ensure proper dtype conversion with `.to(dtype=param.dtype)`

Sources: [AgentGym-RL/docs/advance/fsdp_extension.rst:46-95]()

## Memory Optimization

The FSDP backend prioritizes memory efficiency through its layer-by-layer weight loading approach, making it suitable for research environments with limited GPU memory compared to production deployments.

### DTensor vs HF Weight Loading

| Aspect | `dtensor_weight_loader` | `hf_weight_loader` |
|--------|------------------------|-------------------|
| Memory Usage | Layer-by-layer, low peak memory | Full state_dict, high memory |
| OOM Risk | Reduced risk | Higher OOM risk |
| Implementation | Model-specific required | Universal support |
| Performance | Optimized for memory | Simpler implementation |

The `dtensor_weight_loader` approach is recommended for memory-constrained environments, while `hf_weight_loader` provides broader compatibility with any HuggingFace model at the cost of higher memory requirements.

Sources: [AgentGym-RL/docs/advance/fsdp_extension.rst:8-13]()

---

# Page: Megatron-LM Training Backend

# Megatron-LM Training Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/advance/megatron_extension.rst](AgentGym-RL/docs/advance/megatron_extension.rst)

</details>



This document covers the Megatron-LM training backend in the verl framework, which provides production-scale distributed training capabilities for large language models. The Megatron-LM backend supports 3D parallelism (data, tensor, pipeline) and advanced optimizations for training efficiency at scale.

For information about the alternative FSDP training backend, see [FSDP Training Backend](#4.1). For details about inference backends that work with Megatron-trained models, see [vLLM Inference Backend](#4.3).

## Architecture Overview

The Megatron-LM backend integrates with verl's HybridFlow architecture to provide scalable distributed training while maintaining the framework's flexibility for mixing training and inference backends.

### Megatron-LM Integration Architecture

```mermaid
graph TB
    subgraph "verl Framework"
        RayPPO["RayPPOTrainer<br/>Controller Process"]
        ActorWorker["ActorRolloutRef<br/>Training Workers"]
    end
    
    subgraph "Megatron-LM Backend"
        MegatronModel["modeling_llama_megatron.py<br/>Model Implementation"]
        ModelRegistry["registry.py<br/>Model Registration"]
        WeightLoader["weight_loader_registry.py<br/>Checkpoint Loading"]
    end
    
    subgraph "Parallelism Strategies"
        DataPar["Data Parallelism<br/>Batch Distribution"]
        TensorPar["Tensor Parallelism<br/>Weight Sharding"]
        PipelinePar["Pipeline Parallelism<br/>Layer Distribution"]
        SequencePar["Sequence Parallelism<br/>Sequence Sharding"]
    end
    
    subgraph "Weight Synchronization"
        HybridEngine["3D-HybridEngine<br/>Model Resharding"]
        MegatronWeightLoader["megatron_weight_loaders.py<br/>Weight Transfer"]
    end
    
    RayPPO --> ActorWorker
    ActorWorker --> MegatronModel
    MegatronModel --> ModelRegistry
    MegatronModel --> DataPar
    MegatronModel --> TensorPar
    MegatronModel --> PipelinePar
    MegatronModel --> SequencePar
    
    WeightLoader --> HybridEngine
    HybridEngine --> MegatronWeightLoader
```

Sources: [AgentGym-RL/docs/advance/megatron_extension.rst:7-26]()

### 3D Parallelism Implementation

```mermaid
graph TB
    subgraph "Data Parallelism"
        DataGroup1["GPU Group 1<br/>Batch Chunk A"]
        DataGroup2["GPU Group 2<br/>Batch Chunk B"]
    end
    
    subgraph "Tensor Parallelism"
        TensorShard1["Weight Shard 1<br/>Attention Heads 1-4"]
        TensorShard2["Weight Shard 2<br/>Attention Heads 5-8"]
    end
    
    subgraph "Pipeline Parallelism"
        Stage1["Pipeline Stage 1<br/>Layers 1-8"]
        Stage2["Pipeline Stage 2<br/>Layers 9-16"]
        Stage3["Pipeline Stage 3<br/>Layers 17-24"]
    end
    
    subgraph "Sequence Parallelism"
        SeqShard1["Sequence Chunk 1<br/>Tokens 1-512"]
        SeqShard2["Sequence Chunk 2<br/>Tokens 513-1024"]
    end
    
    subgraph "Optimizations"
        RemovePadding["Sequence Packing<br/>Remove Padding"]
        vPP["Virtual Pipeline Parallel<br/>Interleaved Scheduling"]
    end
    
    DataGroup1 --> TensorShard1
    DataGroup1 --> TensorShard2
    DataGroup2 --> TensorShard1
    DataGroup2 --> TensorShard2
    
    TensorShard1 --> Stage1
    TensorShard2 --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    
    Stage1 --> SeqShard1
    Stage1 --> SeqShard2
    
    SeqShard1 --> RemovePadding
    Stage2 --> vPP
```

Sources: [AgentGym-RL/docs/advance/megatron_extension.rst:8-10]()

## Model Implementation Requirements

To add a new model to the Megatron-LM backend, developers must implement three core components that handle model definition, checkpoint loading, and weight synchronization.

### Required Implementation Components

| Component | File Location | Purpose | Registration Required |
|-----------|--------------|---------|----------------------|
| Model Implementation | Similar to `modeling_llama_megatron.py` | Define model with Megatron parallelism support | Yes, in `registry.py` |
| Checkpoint Utils | Custom implementation | Load full checkpoints to partitioned models | Yes, in `weight_loader_registry.py` |
| Weight Loader | `megatron_weight_loaders.py` | Synchronize weights between Megatron and rollout models | Implementation required |

### Model Implementation Flow

```mermaid
graph LR
    subgraph "Model Definition"
        CustomModel["CustomModel<br/>modeling_custom_megatron.py"]
        LlamaReference["modeling_llama_megatron.py<br/>Reference Implementation"]
    end
    
    subgraph "Registration"
        ModelReg["registry.py<br/>Model Registration"]
        WeightLoaderReg["weight_loader_registry.py<br/>Weight Loader Registration"]
    end
    
    subgraph "Runtime Components"
        CheckpointLoader["Checkpoint Utils<br/>Full → Partitioned"]
        WeightSync["Weight Synchronization<br/>Megatron → vLLM"]
    end
    
    subgraph "Parallelism Support"
        DataPar["Data Parallelism"]
        TensorPar["Tensor Parallelism"] 
        PipelinePar["Pipeline Parallelism"]
        SeqPar["Sequence Parallelism"]
    end
    
    LlamaReference --> CustomModel
    CustomModel --> ModelReg
    CustomModel --> DataPar
    CustomModel --> TensorPar
    CustomModel --> PipelinePar
    CustomModel --> SeqPar
    
    CheckpointLoader --> WeightLoaderReg
    WeightSync --> WeightLoaderReg
    
    ModelReg --> CheckpointLoader
    WeightLoaderReg --> WeightSync
```

Sources: [AgentGym-RL/docs/advance/megatron_extension.rst:13-26]()

## Checkpoint and Weight Management

The Megatron-LM backend requires sophisticated checkpoint handling to manage the transformation between full model checkpoints (e.g., HuggingFace format) and the partitioned models used during distributed training.

### Checkpoint Loading Architecture

```mermaid
graph TB
    subgraph "Source Checkpoints"
        HFCheckpoint["HuggingFace Checkpoint<br/>Full Model Weights"]
        CustomCheckpoint["Custom Checkpoint<br/>Full Model Format"]
    end
    
    subgraph "Checkpoint Utils"
        CheckpointLoader["Custom Checkpoint Utils<br/>Runtime Loading"]
        WeightLoaderRegistry["weight_loader_registry.py<br/>Loader Registration"]
    end
    
    subgraph "Partitioned Models"
        DataParModel["Data Parallel Partition<br/>Full Model per GPU Group"]
        TensorParModel["Tensor Parallel Partition<br/>Weight Shards per GPU"]
        PipelineParModel["Pipeline Parallel Partition<br/>Layer Groups per Stage"]
    end
    
    subgraph "Weight Synchronization"
        MegatronWeights["Megatron Model Weights<br/>Partitioned Training State"]
        HybridEngine["3D-HybridEngine<br/>Weight Resharding"]
        VLLMWeights["vLLM Model Weights<br/>Inference-Optimized Format"]
    end
    
    HFCheckpoint --> CheckpointLoader
    CustomCheckpoint --> CheckpointLoader
    CheckpointLoader --> WeightLoaderRegistry
    
    WeightLoaderRegistry --> DataParModel
    WeightLoaderRegistry --> TensorParModel
    WeightLoaderRegistry --> PipelineParModel
    
    DataParModel --> MegatronWeights
    TensorParModel --> MegatronWeights
    PipelineParModel --> MegatronWeights
    
    MegatronWeights --> HybridEngine
    HybridEngine --> VLLMWeights
```

Sources: [AgentGym-RL/docs/advance/megatron_extension.rst:18-26]()

### Weight Loader Implementation

The weight synchronization between Megatron training models and vLLM rollout models requires careful handling of partitioned weights and potentially different model name mappings.

```mermaid
graph LR
    subgraph "Actor Model State"
        MegatronActor["Megatron Actor Model<br/>Partitioned Weights"]
        ActorParams["Actor Parameters<br/>Training Optimized"]
    end
    
    subgraph "Weight Transformation"
        NameMapping["Model Name Mapping<br/>Megatron → vLLM Format"]
        WeightTransform["Weight Transformation<br/>Shape/Layout Changes"]
        MegatronWeightLoader["megatron_weight_loaders.py<br/>Transfer Implementation"]
    end
    
    subgraph "Rollout Model State"
        VLLMRollout["vLLM Rollout Model<br/>Inference Partitioned"]
        RolloutParams["Rollout Parameters<br/>Inference Optimized"]
    end
    
    MegatronActor --> ActorParams
    ActorParams --> NameMapping
    NameMapping --> WeightTransform
    WeightTransform --> MegatronWeightLoader
    MegatronWeightLoader --> RolloutParams
    RolloutParams --> VLLMRollout
```

Sources: [AgentGym-RL/docs/advance/megatron_extension.rst:21-26]()

## Integration with verl Framework

The Megatron-LM backend integrates seamlessly with verl's HybridFlow architecture, allowing users to combine Megatron training with different inference backends through configuration.

### Backend Configuration Options

| Training Backend | Inference Backend | Use Case | Configuration |
|------------------|-------------------|----------|---------------|
| Megatron-LM | vLLM | Production scale training with high-throughput inference | `train_backend: megatron, rollout_backend: vllm` |
| Megatron-LM | TGI | Production training with HuggingFace-native inference | `train_backend: megatron, rollout_backend: tgi` |

### Runtime Model Synchronization

The `3D-HybridEngine` handles efficient model weight synchronization between different backend formats, enabling users to train with Megatron-LM while performing rollouts with different inference engines.

```mermaid
graph TB
    subgraph "Training Phase"
        MegatronTraining["Megatron-LM Training<br/>3D Parallelism"]
        ActorUpdate["Actor Model Update<br/>PPO Policy Updates"]
    end
    
    subgraph "Synchronization Phase"
        HybridEngine["3D-HybridEngine<br/>Model Resharding"]
        WeightSync["Weight Synchronization<br/>Format Conversion"]
    end
    
    subgraph "Inference Phase"
        VLLMInference["vLLM Rollout<br/>High-throughput Generation"]
        TGIInference["TGI Rollout<br/>HuggingFace Integration"]
    end
    
    MegatronTraining --> ActorUpdate
    ActorUpdate --> HybridEngine
    HybridEngine --> WeightSync
    WeightSync --> VLLMInference
    WeightSync --> TGIInference
    
    VLLMInference --> MegatronTraining
    TGIInference --> MegatronTraining
```

Sources: [AgentGym-RL/docs/advance/megatron_extension.rst:21-26]()

## Performance and Scalability

The Megatron-LM backend provides several optimization features designed for large-scale training:

- **3D Parallelism**: Combines data, tensor, and pipeline parallelism for maximum scalability
- **Virtual Pipeline Parallelism (vPP)**: Interleaved pipeline scheduling for better GPU utilization
- **Sequence Parallelism**: Additional parallelization dimension for long sequences
- **Sequence Packing**: Removes padding to improve training efficiency
- **Advanced Memory Management**: Optimized for large model training with limited memory

The backend is specifically designed for production environments where training efficiency and scalability are critical requirements.

Sources: [AgentGym-RL/docs/advance/megatron_extension.rst:8-11]()

---

# Page: vLLM Inference Backend

# vLLM Inference Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/README_vllm0.7.md](AgentGym-RL/docs/README_vllm0.7.md)

</details>



This document covers the vLLM inference backend integration in verl, which provides high-throughput rollout generation for RL training workloads. The vLLM backend is responsible for generating model responses during the actor rollout phase of PPO training, leveraging vLLM's optimized inference engine for efficient token generation.

For information about training backends, see [FSDP Training Backend](#4.1) and [Megatron-LM Training Backend](#4.2). For details on the overall PPO training pipeline, see [PPO Implementation](#3.3).

## Architecture Overview

The vLLM backend integrates with verl's HybridFlow architecture as a distributed rollout service. It operates within the actor rollout workers to generate model responses during the data collection phase of RL training.

```mermaid
graph TB
    subgraph "HybridFlow Controller"
        RayPPOTrainer["RayPPOTrainer"]
        DataLoader["DataLoader"]
    end
    
    subgraph "Actor Rollout Workers"
        ARW1["ActorRolloutRef Worker 1"]
        ARW2["ActorRolloutRef Worker N"]
        
        subgraph "vLLM Integration"
            LLMEngine["LLM Engine"]
            AsyncLLMEngine["AsyncLLMEngine"] 
            SamplingParams["SamplingParams"]
            CudaGraph["CUDA Graph Optimization"]
            SleepMode["Sleep Mode Cache"]
        end
    end
    
    subgraph "Model Synchronization"
        HybridEngine["3D-HybridEngine"]
        WeightLoader["dtensor_weight_loader"]
    end
    
    RayPPOTrainer --> DataLoader
    RayPPOTrainer --> ARW1
    RayPPOTrainer --> ARW2
    
    ARW1 --> LLMEngine
    ARW2 --> LLMEngine
    LLMEngine --> AsyncLLMEngine
    AsyncLLMEngine --> SamplingParams
    
    HybridEngine --> WeightLoader
    WeightLoader --> LLMEngine
    
    LLMEngine --> CudaGraph
    LLMEngine --> SleepMode
```

*vLLM Backend Architecture in verl's HybridFlow Pattern*

The vLLM backend receives model weights from the training backend through the `3D-HybridEngine` and generates rollout data using optimized inference techniques including CUDA graphs and sleep mode caching.

Sources: [AgentGym-RL/docs/README_vllm0.7.md:1-65]()

## Installation and Setup

### Version Requirements

The vLLM backend requires vLLM version 0.7 or higher for optimal performance and compatibility with verl's features.

```mermaid
graph LR
    subgraph "Installation Options"
        Nightly["vLLM Nightly Build<br/>wheels.vllm.ai/nightly"]
        Stable["vLLM >= 0.7.0<br/>PyPI Release"]
    end
    
    subgraph "Manual Patches (Stable Only)"
        ParallelState["parallel_state.py<br/>Remove world_size assertion"]
        UniprocExecutor["uniproc_executor.py<br/>Fix LOCAL_RANK"]
        WeightUtils["weight_utils.py<br/>Remove empty_cache()"]
    end
    
    subgraph "Dependencies"
        FlashAttn["flash-attn<br/>--no-build-isolation"]
        VERL["verl framework"]
    end
    
    Stable --> ParallelState
    Stable --> UniprocExecutor
    Stable --> WeightUtils
    
    Nightly --> VERL
    ParallelState --> VERL
    UniprocExecutor --> VERL
    WeightUtils --> VERL
    
    VERL --> FlashAttn
```

*vLLM Installation Dependencies and Patches*

### Required Patches for Stable Versions

When using stable vLLM versions (not nightly builds), manual patches are required:

1. **parallel_state.py**: Remove world size validation assertion [AgentGym-RL/docs/README_vllm0.7.md:31-36]()
2. **uniproc_executor.py**: Fix `LOCAL_RANK` environment variable handling [AgentGym-RL/docs/README_vllm0.7.md:40]()
3. **weight_utils.py**: Remove `torch.cuda.empty_cache()` call in `pt_weights_iterator` [AgentGym-RL/docs/README_vllm0.7.md:41]()

Sources: [AgentGym-RL/docs/README_vllm0.7.md:26-43]()

## Performance Optimizations

### CUDA Graph Integration

The vLLM backend supports CUDA graph optimization for improved inference performance. This feature is controlled through configuration parameters in the rollout settings.

```mermaid
graph TB
    subgraph "Configuration Parameters"
        EnforceEager["enforce_eager=False<br/>Enable CUDA Graphs"]
        FreeCacheEngine["free_cache_engine=False<br/>Preserve Cache State"]
    end
    
    subgraph "Performance Impact"
        vLLM06["vLLM 0.6.3<br/>115 seconds"]
        vLLM07["vLLM 0.7.0<br/>85 seconds"]
        CudaGraph["vLLM 0.7.0 + CUDA Graph<br/>62 seconds"]
    end
    
    subgraph "Trade-offs"
        Memory["Higher Memory Usage<br/>Graph Storage"]
        Stability["Potential Stability Issues<br/>with n>1 sampling"]
    end
    
    EnforceEager --> CudaGraph
    FreeCacheEngine --> CudaGraph
    
    vLLM06 --> vLLM07
    vLLM07 --> CudaGraph
    
    CudaGraph --> Memory
    CudaGraph --> Stability
```

*CUDA Graph Performance Optimization Pipeline*

### Sleep Mode Caching

The sleep mode feature in vLLM 0.7+ allows the inference engine to maintain cache state between rollout batches, reducing initialization overhead.

| Feature | Status | Performance Impact |
|---------|--------|-------------------|
| CUDA Graphs | Supported | ~27% speed improvement |
| Sleep Mode | Supported | Reduced initialization overhead |
| Chunked Prefill | Supported | Better memory efficiency |
| Prefix Caching | Not Supported | Incompatible with sleep mode |
| Multi-step Scheduling | Not Supported | Weight loading alignment issue |

Sources: [AgentGym-RL/docs/README_vllm0.7.md:47-65]()

## Configuration Integration

### Rollout Configuration

The vLLM backend is configured through the `actor_rollout_ref.rollout` configuration section:

```mermaid
graph LR
    subgraph "Configuration Hierarchy"
        PPOTrainer["ppo_trainer.yaml"]
        ActorRollout["actor_rollout_ref"]
        RolloutConfig["rollout"]
    end
    
    subgraph "vLLM Parameters"
        EnforceEager["enforce_eager: bool"]
        FreeCacheEngine["free_cache_engine: bool"]
        SamplingParams["SamplingParams config"]
        ModelConfig["model config"]
    end
    
    subgraph "Performance Tuning"
        BatchSize["batch_size"]
        MaxTokens["max_tokens"]
        Temperature["temperature"]
        TopP["top_p"]
    end
    
    PPOTrainer --> ActorRollout
    ActorRollout --> RolloutConfig
    RolloutConfig --> EnforceEager
    RolloutConfig --> FreeCacheEngine
    RolloutConfig --> SamplingParams
    RolloutConfig --> ModelConfig
    
    SamplingParams --> BatchSize
    SamplingParams --> MaxTokens
    SamplingParams --> Temperature
    SamplingParams --> TopP
```

*vLLM Configuration Structure*

### Backend Selection

The vLLM backend is selected by configuring the rollout backend type in the training configuration. This allows mixing different training and inference backends within the same experiment.

Sources: [AgentGym-RL/docs/README_vllm0.7.md:49-55]()

## Limitations and Compatibility

### Current Limitations

The vLLM backend has specific limitations in the current implementation:

```mermaid
graph TB
    subgraph "Supported Features"
        CudaGraphs["CUDA Graphs"]
        SleepMode["Sleep Mode"]
        ChunkedPrefill["Chunked Prefill"]
        SingleSample["n=1 Sampling"]
    end
    
    subgraph "Unsupported Features"
        MultiStep["num_scheduler_step > 1"]
        PrefixCache["Prefix Caching"]
        MultiSample["n > 1 Sampling (unstable)"]
    end
    
    subgraph "Compatibility Issues"
        WeightLoading["Weight Loading<br/>MultiStepModelRunner"]
        SleepPrefixConflict["Sleep Mode + Prefix Cache<br/>Mutual Exclusion"]
        GenerationBursts["Generation Time Bursts<br/>Multi-sampling"]
    end
    
    MultiStep --> WeightLoading
    PrefixCache --> SleepPrefixConflict
    MultiSample --> GenerationBursts
```

*vLLM Backend Limitations and Issues*

### Performance Considerations

| Scenario | Performance | Stability | Recommendation |
|----------|-------------|-----------|---------------|
| Single sampling (n=1) | High | Stable | Recommended |
| Multi-sampling (n>1) | Variable | Unstable bursts | Avoid in production |
| CUDA graphs enabled | Very High | Stable | Recommended |
| Sleep mode enabled | High | Stable | Recommended |
| Prefix caching | Not Available | N/A | Use alternative backends |

Sources: [AgentGym-RL/docs/README_vllm0.7.md:59-64]()

## Integration with Training Backends

The vLLM backend integrates with FSDP training backends through the model synchronization system. It does not currently support Megatron-LM training backends in the vLLM 0.7+ version.

```mermaid
graph LR
    subgraph "Training Backend Support"
        FSDP["FSDP Backend<br/>Supported"]
        Megatron["Megatron-LM Backend<br/>Not Supported"]
    end
    
    subgraph "Model Sync"
        WeightTransfer["Weight Transfer"]
        FormatConversion["Format Conversion"]
    end
    
    subgraph "vLLM Engine"
        ModelLoader["Model Loader"]
        InferenceEngine["Inference Engine"]
    end
    
    FSDP --> WeightTransfer
    WeightTransfer --> FormatConversion
    FormatConversion --> ModelLoader
    ModelLoader --> InferenceEngine
    
    Megatron -.->|"Not Available"| WeightTransfer
```

*Training Backend Compatibility Matrix*

This limitation is specific to the vLLM 0.7+ version and may be addressed in future releases.

Sources: [AgentGym-RL/docs/README_vllm0.7.md:5]()

---

# Page: RL Algorithms

# RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/advance/dpo_extension.rst](AgentGym-RL/docs/advance/dpo_extension.rst)
- [AgentGym-RL/docs/experiment/ppo.rst](AgentGym-RL/docs/experiment/ppo.rst)

</details>



This document provides an overview of the reinforcement learning algorithms implemented in the verl framework. It covers the available algorithms, their integration with the HybridFlow architecture, and the patterns for extending to new algorithms.

For detailed implementation of PPO training, see [PPO Training](#5.1). For guidance on implementing new algorithms, see [Algorithm Extensions](#5.2). For the core architectural concepts that enable flexible algorithm implementation, see [Core Architecture](#3).

## Available Algorithms

verl implements several state-of-the-art reinforcement learning algorithms for LLM post-training:

| Algorithm | Full Name | Implementation Status | Key Features |
|-----------|-----------|---------------------|--------------|
| PPO | Proximal Policy Optimization | ✅ Production Ready | Actor-critic, clipped surrogate objective |
| GRPO | Generalized Preference Optimization | ✅ Production Ready | Group-wise preference learning |  
| ReMax | Reward Model Maximization | ✅ Production Ready | Direct reward maximization |
| DPO | Direct Preference Optimization | 🔧 Extension Example | Preference-based training without reward model |

## Algorithm Architecture Integration

The following diagram shows how RL algorithms integrate with verl's HybridFlow architecture:

```mermaid
graph TB
    subgraph "Single Controller Process"
        MainTrainer["main_ppo.py<br/>RayPPOTrainer"]
        AlgorithmLogic["Algorithm Logic<br/>PPO/DPO/GRPO Updates"]
        DataFlow["Data Orchestration<br/>Prompt → Response → Reward"]
    end
    
    subgraph "Distributed Worker Groups"
        subgraph "Actor Components"
            ActorRollout["ActorRolloutRef<br/>@ray.remote<br/>generate_sequences()"]
            ActorUpdate["PPOActor<br/>@ray.remote<br/>update_policy()"]
        end
        
        subgraph "Critic Components" 
            CriticUpdate["PPOCritic<br/>@ray.remote<br/>update_value()"]
            CriticRollout["CriticRolloutRef<br/>@ray.remote<br/>compute_values()"]
        end
        
        subgraph "Reward Components"
            RewardWorker["RewardManager<br/>@ray.remote<br/>compute_rewards()"]
        end
    end
    
    subgraph "Algorithm Extension Pattern"
        DPOExample["DPO Extension<br/>SampleGenerator<br/>ReferencePolicy<br/>DPOActor"]
    end
    
    MainTrainer --> AlgorithmLogic
    AlgorithmLogic --> DataFlow
    DataFlow --> ActorRollout
    DataFlow --> ActorUpdate
    DataFlow --> CriticUpdate
    DataFlow --> CriticRollout
    DataFlow --> RewardWorker
    
    AlgorithmLogic --> DPOExample
    
    ActorRollout --> AlgorithmLogic
    ActorUpdate --> AlgorithmLogic
    CriticUpdate --> AlgorithmLogic
    CriticRollout --> AlgorithmLogic
    RewardWorker --> AlgorithmLogic
```

**Sources:** [AgentGym-RL/docs/advance/dpo_extension.rst:1-272]()

## PPO Algorithm Implementation

PPO is the flagship algorithm in verl, demonstrating the full capabilities of the HybridFlow framework:

```mermaid
graph LR
    subgraph "PPO Training Loop"
        Prompts["Prompts<br/>DataLoader"]
        Generation["Response Generation<br/>ActorRolloutRef.generate_sequences()"]
        Rewards["Reward Computation<br/>RewardManager.compute_rewards()"]
        Values["Value Estimation<br/>CriticRolloutRef.compute_values()"]
        Updates["Policy & Value Updates<br/>PPOActor.update_policy()<br/>PPOCritic.update_value()"]
    end
    
    subgraph "PPO Components"
        ActorModel["Actor Model<br/>FSDP/Megatron Backend"]
        CriticModel["Critic Model<br/>FSDP/Megatron Backend"]
        RewardFunction["Reward Function<br/>Rule-based/Model-based"]
    end
    
    Prompts --> Generation
    Generation --> Rewards
    Generation --> Values
    Rewards --> Updates
    Values --> Updates
    Updates --> ActorModel
    Updates --> CriticModel
    Updates --> Generation
    
    ActorModel --> Generation
    CriticModel --> Values
    RewardFunction --> Rewards
```

### Experimental Results

PPO training on GSM8K demonstrates significant improvements over base models:

| Model | Method | Test Score | Improvement |
|-------|--------|------------|-------------|
| `google/gemma-2-2b-it` | Pretrained | 23.9% | - |
| `google/gemma-2-2b-it` | SFT | 52.06% | +28.16% |
| `google/gemma-2-2b-it` | SFT + PPO | 64.02% | +40.12% |
| `Qwen/Qwen2.5-0.5B-Instruct` | Pretrained | 36.4% | - |
| `Qwen/Qwen2.5-0.5B-Instruct` | PPO | 56.7% | +20.3% |
| `deepseek-ai/deepseek-llm-7b-chat` | PPO | 69.5% | - |

**Sources:** [AgentGym-RL/docs/experiment/ppo.rst:1-46]()

## Algorithm Extension Pattern

verl provides a systematic approach for implementing new RL algorithms. The pattern follows three key steps:

### Step 1: Multi-Process Computation Design

Identify the distributed computations needed for your algorithm:

```mermaid
graph TB
    subgraph "Algorithm Components"
        PolicyModel["Policy Model<br/>@ray.remote<br/>class PolicyWorker"]
        ReferenceModel["Reference Model<br/>@ray.remote<br/>class ReferenceWorker"]
        SampleGenerator["Sample Generator<br/>@ray.remote<br/>class SampleGenerator"]
    end
    
    subgraph "Required APIs"
        GenerateAPI["generate_sequences()<br/>@register(dispatch_mode=...)"]
        UpdateAPI["update_policy()<br/>@register(dispatch_mode=...)"]
        InferAPI["compute_log_prob()<br/>@register(dispatch_mode=...)"]
    end
    
    PolicyModel --> UpdateAPI
    PolicyModel --> InferAPI
    ReferenceModel --> InferAPI
    SampleGenerator --> GenerateAPI
```

### Step 2: Data Communication Patterns

Use verl's `@register` decorator system for data distribution:

```python
from verl.single_controller.base.decorator import register, Dispatch

@register(dispatch_mode=Dispatch.DP_COMPUTE_PROTO)
def generate_sequences(self, data: DataProto) -> DataProto:
    # Implementation handles data parallelism automatically
    pass
```

### Step 3: Control Flow Implementation

Implement the main training loop as a Ray remote function:

```python
@ray.remote(num_cpus=1)
def main_task(config):
    # Initialize worker groups
    sample_gen = RayWorkerGroup(resource_pool, ray_cls)
    ref_policy = RayWorkerGroup(resource_pool, ray_cls)
    dpo_policy = RayWorkerGroup(resource_pool, ray_cls)
    
    # Training loop
    for data in dataloader:
        data = sample_gen.generate_sequences(data)
        data.batch['ref_log_prob'] = ref_policy.infer(data)
        dpo_policy.update(data)
```

**Sources:** [AgentGym-RL/docs/advance/dpo_extension.rst:26-272]()

## Advanced Algorithm Features

### GRPO Implementation
- Group-wise preference optimization for better sample efficiency
- Supports both on-policy and off-policy training modes
- Achieved 89% accuracy on GSM8K with `Qwen/Qwen2-7B-Instruct`

### ReMax Implementation  
- Direct reward model maximization without policy gradients
- Optimized for high-reward scenarios
- Achieved 97% accuracy on GSM8K with `Qwen/Qwen2.5-7B-Instruct`

### Algorithm-Agnostic Components

verl's design allows algorithms to share common components:

| Component | Reusability | Algorithms Using |
|-----------|-------------|------------------|
| `ActorRolloutRef` | High | PPO, GRPO, ReMax |
| `RewardManager` | High | PPO, GRPO, ReMax |
| `RayResourcePool` | Universal | All algorithms |
| `RayWorkerGroup` | Universal | All algorithms |

**Sources:** [AgentGym-RL/docs/experiment/ppo.rst:38-43](), [AgentGym-RL/docs/advance/dpo_extension.rst:115-125]()

---

# Page: PPO Training

# PPO Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/experiment/ppo.rst](AgentGym-RL/docs/experiment/ppo.rst)

</details>



This document covers the Proximal Policy Optimization (PPO) implementation in verl, including the distributed architecture, training pipeline, and experimental baselines. PPO is the primary reinforcement learning algorithm for LLM post-training in the verl framework.

For information about other RL algorithms like DPO and GRPO, see [Algorithm Extensions](#5.2). For backend configuration options, see [Training and Inference Backends](#4).

## PPO Algorithm Overview

PPO (Proximal Policy Optimization) is implemented as the core RL algorithm in verl for training language models using human feedback or rule-based rewards. The implementation leverages the HybridFlow pattern to distribute computation across multiple worker types while maintaining a centralized control flow.

The verl PPO implementation supports:
- Actor-critic architecture with separate policy and value networks
- Distributed rollout generation using high-throughput inference backends
- Flexible reward computation (rule-based or model-based)
- Multiple training backends (FSDP, Megatron-LM)
- Advanced optimizations (sequence packing, Flash Attention, LoRA)

**PPO Training Architecture**
```mermaid
graph TB
    subgraph "Controller Process"
        RayPPOTrainer["RayPPOTrainer<br/>(main_ppo.py)"]
        DataLoader["DataLoader<br/>(RLHFDataset)"]
        RewardManager["RewardManager<br/>(compute_score_fn)"]
    end
    
    subgraph "Distributed Workers"
        subgraph "Actor Workers"
            ActorRollout1["ActorRolloutRef<br/>(Worker 1)"]
            ActorRollout2["ActorRolloutRef<br/>(Worker N)"]
        end
        
        subgraph "Critic Workers"
            CriticWorker1["CriticWorker<br/>(Worker 1)"]
            CriticWorker2["CriticWorker<br/>(Worker N)"]
        end
        
        subgraph "Reward Workers"
            RewardWorker1["RewardWorker<br/>(Worker 1)"]
            RewardWorker2["RewardWorker<br/>(Worker N)"]
        end
    end
    
    subgraph "Resource Management"
        RayResourcePool["RayResourcePool<br/>(GPU allocation)"]
    end
    
    RayPPOTrainer --> DataLoader
    RayPPOTrainer --> RewardManager
    RayPPOTrainer --> ActorRollout1
    RayPPOTrainer --> ActorRollout2
    RayPPOTrainer --> CriticWorker1
    RayPPOTrainer --> CriticWorker2
    RayPPOTrainer --> RewardWorker1
    RayPPOTrainer --> RewardWorker2
    
    RayResourcePool --> ActorRollout1
    RayResourcePool --> ActorRollout2
    RayResourcePool --> CriticWorker1
    RayResourcePool --> CriticWorker2
    RayResourcePool --> RewardWorker1
    RayResourcePool --> RewardWorker2
```

Sources: [AgentGym-RL/docs/experiment/ppo.rst:1-46]()

## Training Pipeline Components

The PPO training pipeline consists of four main phases executed in sequence across distributed workers:

**PPO Training Pipeline Flow**
```mermaid
graph LR
    subgraph "Phase 1: Rollout Generation"
        Prompts["Input Prompts<br/>(from dataset)"]
        ActorModel["Actor Model<br/>(Policy Network)"]
        Responses["Generated Responses<br/>(sequences)"]
    end
    
    subgraph "Phase 2: Reward Computation"
        RewardFn["Reward Function<br/>(rule-based/model-based)"]
        Scores["Reward Scores<br/>(per response)"]
    end
    
    subgraph "Phase 3: Value Estimation"
        CriticModel["Critic Model<br/>(Value Network)"]
        Values["Value Estimates<br/>(V(s))"]
        Advantages["Advantage Estimates<br/>(GAE)"]
    end
    
    subgraph "Phase 4: Policy Update"
        PPOLoss["PPO Loss<br/>(clipped objective)"]
        PolicyUpdate["Policy Gradient<br/>(actor update)"]
        ValueUpdate["Value Loss<br/>(critic update)"]
    end
    
    Prompts --> ActorModel
    ActorModel --> Responses
    Responses --> RewardFn
    RewardFn --> Scores
    Responses --> CriticModel
    CriticModel --> Values
    Values --> Advantages
    Scores --> Advantages
    Advantages --> PPOLoss
    PPOLoss --> PolicyUpdate
    PPOLoss --> ValueUpdate
    PolicyUpdate --> ActorModel
    ValueUpdate --> CriticModel
```

### Worker Types and Responsibilities

The distributed architecture uses specialized worker types for different computation phases:

| Worker Type | Responsibility | Backend Options | Key Functions |
|-------------|---------------|-----------------|---------------|
| `ActorRolloutRef` | Generate responses from prompts | vLLM, TGI | Rollout generation, sequence packing |
| `CriticWorker` | Estimate state values | FSDP, Megatron | Value function approximation |
| `RewardWorker` | Compute reward scores | CPU/GPU | Rule-based or model-based scoring |
| Controller | Orchestrate training loop | Single process | Data loading, gradient updates |

Sources: [AgentGym-RL/docs/experiment/ppo.rst:1-46]()

## Experimental Results and Baselines

The verl PPO implementation has been validated on the GSM8K mathematical reasoning dataset with significant performance improvements across different base models:

### GSM8K Mathematical Reasoning Results

| Base Model | Training Method | Test Accuracy | Improvement |
|------------|----------------|---------------|-------------|
| `google/gemma-2-2b-it` | Pretrained | 23.9% | Baseline |
| `google/gemma-2-2b-it` | SFT | 52.06% | +28.16% |
| `google/gemma-2-2b-it` | SFT + PPO | 64.02% | +40.12% |
| `Qwen/Qwen2.5-0.5B-Instruct` | Pretrained | 36.4% | Baseline |
| `Qwen/Qwen2.5-0.5B-Instruct` | PPO | 56.7% | +20.3% |
| `deepseek-ai/deepseek-llm-7b-chat` | PPO | 69.5% | - |

### Training Configuration Examples

The experimental results use the following typical configurations:

- **Batch Size**: 256-512 samples per update
- **Prompt Length**: 512-1024 tokens
- **Response Length**: 512 tokens maximum
- **Learning Rate**: Adaptive based on model size
- **Training Backend**: FSDP for research models, Megatron for production scale
- **Inference Backend**: vLLM for high-throughput rollout generation

**PPO Training Configuration Flow**
```mermaid
graph TB
    subgraph "Configuration Management"
        YamlConfig["ppo_trainer.yaml<br/>(training config)"]
        ModelConfig["model_config<br/>(architecture params)"]
        DataConfig["data_config<br/>(dataset params)"]
        TrainerConfig["trainer_config<br/>(PPO hyperparams)"]
    end
    
    subgraph "Training Setup"
        BackendSelection["Backend Selection<br/>(FSDP/Megatron + vLLM/TGI)"]
        ResourceAllocation["Resource Allocation<br/>(GPU mapping)"]
        WorkerInitialization["Worker Initialization<br/>(distributed setup)"]
    end
    
    subgraph "Training Execution"
        EpisodeLoop["Training Episodes<br/>(rollout + update)"]
        Checkpointing["Model Checkpointing<br/>(periodic saves)"]
        Evaluation["Evaluation<br/>(GSM8K test set)"]
    end
    
    YamlConfig --> ModelConfig
    YamlConfig --> DataConfig  
    YamlConfig --> TrainerConfig
    
    ModelConfig --> BackendSelection
    DataConfig --> BackendSelection
    TrainerConfig --> BackendSelection
    
    BackendSelection --> ResourceAllocation
    ResourceAllocation --> WorkerInitialization
    WorkerInitialization --> EpisodeLoop
    EpisodeLoop --> Checkpointing
    EpisodeLoop --> Evaluation
```

Sources: [AgentGym-RL/docs/experiment/ppo.rst:11-46]()

## Performance Optimizations

The PPO implementation includes several performance optimizations for efficient training:

### Sequence Packing and Memory Optimization
- Dynamic batching with sequence packing to maximize GPU utilization
- Flash Attention integration for memory-efficient attention computation
- Gradient checkpointing to reduce memory footprint during backpropagation

### Distributed Training Features
- 3D parallelism support (data, tensor, pipeline) via Megatron backend
- Efficient model weight synchronization between training and inference workers
- Ray-based resource management with automatic GPU allocation

### Advanced Training Techniques
- LoRA (Low-Rank Adaptation) support for parameter-efficient training
- Long context support with Ulysses sequence parallelism
- Liger kernel integration for optimized operations

Sources: [AgentGym-RL/docs/experiment/ppo.rst:1-46]()

## Usage and Integration

The PPO trainer integrates with the broader verl ecosystem through standardized interfaces:

- **Data Pipeline Integration**: Works with `RLHFDataset` for standardized data loading
- **Reward Function Integration**: Supports both rule-based rewards (regex matching for GSM8K) and model-based rewards
- **Backend Flexibility**: Can mix training backends (FSDP/Megatron) with inference backends (vLLM/TGI)
- **Monitoring Integration**: Built-in Weights & Biases logging for experiment tracking

The implementation serves as the foundation for other RL algorithms in verl, providing reusable components for distributed training, worker management, and model synchronization.

Sources: [AgentGym-RL/docs/experiment/ppo.rst:1-46]()

---

# Page: Algorithm Extensions

# Algorithm Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/advance/dpo_extension.rst](AgentGym-RL/docs/advance/dpo_extension.rst)

</details>



This document explains how to extend the verl framework to implement new reinforcement learning algorithms beyond PPO. It covers the architectural patterns, worker implementation strategies, and provides a complete example of implementing Direct Preference Optimization (DPO).

For information about the core PPO implementation, see [PPO Training](#5.1). For details about the underlying HybridFlow architecture, see [HybridFlow Framework](#3.1).

## Extension Architecture

The verl framework follows a three-step approach for implementing new RL algorithms:

1. **Identify Multi-GPU Computations**: Determine what distributed operations are needed (e.g., `generate_sequence`, `compute_log_prob`, `update_policy`)
2. **Implement Worker Classes**: Create Ray-based worker classes that encapsulate distributed computation
3. **Design Control Flow**: Implement single-process coordination of multi-process computations

### Worker Extension Pattern

```mermaid
graph TB
    subgraph "Control Process"
        MainTask["main_task()"]
        DataLoader["DataLoader"]
        ResourcePool["RayResourcePool"]
    end
    
    subgraph "Worker Classes"
        BaseWorker["Worker<br/>(base class)"]
        SampleGen["SampleGenerator<br/>(@ray.remote)"]
        RefPolicy["ReferencePolicy<br/>(@ray.remote)"] 
        ActorUpdate["DPOActor<br/>(@ray.remote)"]
    end
    
    subgraph "Worker Groups"
        SampleWG["RayWorkerGroup<br/>(SampleGenerator)"]
        RefWG["RayWorkerGroup<br/>(ReferencePolicy)"]
        ActorWG["RayWorkerGroup<br/>(DPOActor)"]
    end
    
    subgraph "Dispatch System"
        RegisterDec["@register<br/>decorator"]
        DispatchMode["dispatch_mode<br/>configurations"]
        DataProto["DataProto<br/>protocol"]
    end
    
    BaseWorker --> SampleGen
    BaseWorker --> RefPolicy
    BaseWorker --> ActorUpdate
    
    MainTask --> ResourcePool
    ResourcePool --> SampleWG
    ResourcePool --> RefWG
    ResourcePool --> ActorWG
    
    SampleGen --> SampleWG
    RefPolicy --> RefWG
    ActorUpdate --> ActorWG
    
    RegisterDec --> SampleGen
    RegisterDec --> RefPolicy
    RegisterDec --> ActorUpdate
    
    DispatchMode --> RegisterDec
    DataProto --> RegisterDec
```

**Sources:** [AgentGym-RL/docs/advance/dpo_extension.rst:50-114]()

## Worker Implementation Patterns

### Base Worker Class Structure

All algorithm workers inherit from the `Worker` base class and are decorated with `@ray.remote` for distributed execution:

```python
@ray.remote
class CustomAlgorithmWorker(Worker):
    def __init__(self, config):
        super().__init__()
        self.config = config
        # Initialize model, optimizer, etc.
    
    def compute_method(self, data):
        # Implement distributed computation
        pass
```

### Core Worker Types

| Worker Type | Purpose | Key Methods | Reusable Components |
|-------------|---------|-------------|-------------------|
| **SampleGenerator** | Response generation | `generate_sequences()` | vLLM rollout logic |
| **ReferencePolicy** | Reference log probabilities | `infer()` | HuggingFace models |
| **ActorUpdate** | Policy parameter updates | `update()` | FSDP/Megatron backends |
| **CriticUpdate** | Value function updates | `update()` | Training backends |

**Sources:** [AgentGym-RL/docs/advance/dpo_extension.rst:44-114]()

## Dispatch and Collection System

The framework provides a decorator-based system for handling data distribution and collection across workers:

### Manual Dispatch Configuration

```python
def dispatch_data(worker_group, data):
    return data.chunk(worker_group.world_size)

def collect_data(worker_group, data):
    return torch.cat(data)

dispatch_mode = {
    'dispatch_fn': dispatch_data,
    'collect_fn': collect_data
}

@register(dispatch_mode=dispatch_mode)
def compute_method(self, data):
    # Worker computation logic
    pass
```

### Pre-built Dispatch Modes

The framework provides common dispatch patterns in `decorator.py`:

```python
from verl.single_controller.base.decorator import register, Dispatch

@register(dispatch_mode=Dispatch.DP_COMPUTE_PROTO)
def compute_method(self, data: DataProto) -> DataProto:
    # Uses data parallelism with DataProto interface
    pass
```

**Sources:** [AgentGym-RL/docs/advance/dpo_extension.rst:187-228]()

## DPO Algorithm Implementation

### Algorithm Flow

```mermaid
flowchart TD
    Start["Algorithm Start"] --> LoadData["Load Prompts<br/>from DataLoader"]
    LoadData --> Generate["SampleGenerator<br/>generate_sequences()"]
    Generate --> Score["Reward Scoring<br/>rule-based or model-based"]
    Score --> Pair["Create Pairwise Data<br/>from scores"]
    Pair --> RefLogProb["ReferencePolicy<br/>infer() for ref_log_prob"]
    RefLogProb --> Update["DPOActor<br/>update() policy"]
    Update --> Log["Logging &<br/>Checkpointing"]
    Log --> LoadData
    
    subgraph "Worker Groups"
        SampleGenWG["sample_gen<br/>RayWorkerGroup"]
        RefPolicyWG["ref_policy<br/>RayWorkerGroup"] 
        DPOActorWG["dpo_policy<br/>RayWorkerGroup"]
    end
    
    Generate -.-> SampleGenWG
    RefLogProb -.-> RefPolicyWG
    Update -.-> DPOActorWG
```

### Worker Group Initialization

The main training loop initializes worker groups within a single control process:

```python
@ray.remote(num_cpus=1)
def main_task(config):
    # Resource allocation
    resource_pool = RayResourcePool(process_on_nodes=[8] * 2)  # 16 GPUs
    
    # Sample generator
    ray_cls = RayClassWithInitArgs(SampleGenerator, config=config)
    sample_gen = RayWorkerGroup(resource_pool, ray_cls)
    
    # Reference policy  
    ray_cls = RayClassWithInitArgs(ReferencePolicy)
    ref_policy = RayWorkerGroup(resource_pool, ray_cls)
    
    # DPO actor
    ray_cls = RayClassWithInitArgs(DPOActor)
    dpo_policy = RayWorkerGroup(resource_pool, ray_cls)
```

### Training Loop Implementation

The control flow coordinates all worker groups through simple method calls:

```python
for data in dataloader:
    # Generate multiple responses per prompt
    data = sample_gen.generate_sequences(data)
    
    # Score responses (rule-based or model-based)
    data = generate_scores(data)
    
    # Create preference pairs from scores
    data = generate_pairwise_data(data)
    
    # Compute reference log probabilities
    data.batch['ref_log_prob'] = ref_policy.infer(data)
    
    # Update policy using DPO loss
    dpo_policy.update(data)
```

**Sources:** [AgentGym-RL/docs/advance/dpo_extension.rst:236-268]()

## Worker Group Resource Management

### Resource Pool Configuration

Worker groups can share resources or use dedicated allocations:

```python
# Shared resource pool
shared_pool = RayResourcePool(process_on_nodes=[8] * 4)  # 32 GPUs
sample_gen = RayWorkerGroup(shared_pool, sample_ray_cls)
ref_policy = RayWorkerGroup(shared_pool, ref_ray_cls)

# Dedicated resource pools
gen_pool = RayResourcePool(process_on_nodes=[8] * 2)  # 16 GPUs for generation
train_pool = RayResourcePool(process_on_nodes=[8] * 2)  # 16 GPUs for training
```

### Colocation Patterns

Similar to PPO implementation in `ray_trainer.py`, workers can be colocated using `create_colocated_worker_cls` for efficient resource utilization.

**Sources:** [AgentGym-RL/docs/advance/dpo_extension.rst:269-271]()

## Control vs Computation Process Distinction

Understanding the architectural separation is crucial for extensions:

### Control Processes
- Single process coordination logic
- Decorated directly with `@ray.remote`
- Handle data loading, algorithm flow, logging
- Example: `main_task()` function

### Computation Processes  
- Multi-GPU distributed computation
- Wrapped in `RayWorkerGroup`
- Implement specific model operations
- Example: `SampleGenerator`, `DPOActor` workers

This separation enables algorithm developers to write simple single-process control logic while leveraging distributed computation transparently.

**Sources:** [AgentGym-RL/docs/advance/dpo_extension.rst:115-124]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/preparation/prepare_data.rst](AgentGym-RL/docs/preparation/prepare_data.rst)
- [AgentGym-RL/docs/preparation/reward_function.rst](AgentGym-RL/docs/preparation/reward_function.rst)

</details>



This page covers the complete data pipeline in verl, from raw dataset preparation through reward computation during RL training. The data pipeline handles the transformation of raw datasets into structured training data, manages data loading during training, and implements reward computation for reinforcement learning.

For information about specific training algorithms that consume this data, see [RL Algorithms](#5). For configuration of data pipeline components, see [Configuration](#7).

## Overview

The verl data pipeline consists of three main stages:

1. **Data Preparation**: Converting raw datasets into standardized parquet format with required fields
2. **Runtime Data Loading**: Loading and batching data during training via `RLHFDataset`
3. **Reward Computation**: Computing rewards for generated responses using `RewardManager` and task-specific reward functions

## Data Preparation Pipeline

### Preprocessing Architecture

The data preparation process transforms raw datasets from HuggingFace into standardized parquet files suitable for RL training. Each dataset requires a custom preprocessing script that implements the `make_map_fn` function.

```mermaid
graph TB
    subgraph "Raw Data Sources"
        HF["HuggingFace Datasets<br/>GSM8K, MATH, etc."]
        CUSTOM["Custom Datasets"]
    end
    
    subgraph "Preprocessing Scripts"
        LOAD["datasets.load_dataset()"]
        MAP_FN["make_map_fn(split)<br/>Custom preprocessing logic"]
        EXTRACT["extract_solution()<br/>Task-specific extraction"]
    end
    
    subgraph "Standardized Output"
        PARQUET["Parquet Files<br/>train.parquet<br/>test.parquet"]
    end
    
    subgraph "Required Fields"
        FIELDS["data_source: dataset name<br/>prompt: chat template format<br/>ability: task category<br/>reward_model: ground truth info<br/>extra_info: metadata"]
    end
    
    HF --> LOAD
    CUSTOM --> LOAD
    LOAD --> MAP_FN
    MAP_FN --> EXTRACT
    EXTRACT --> PARQUET
    PARQUET --> FIELDS
```

**Data Format Requirements**

Each processed data record must contain these five standardized fields:

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `data_source` | string | Dataset identifier for reward routing | `"openai/gsm8k"` |
| `prompt` | list[dict] | HuggingFace chat template format | `[{"role": "user", "content": "What is 2+2?"}]` |
| `ability` | string | Task category classification | `"math"`, `"reasoning"` |
| `reward_model` | dict | Ground truth and reward configuration | `{"style": "rule", "ground_truth": "4"}` |
| `extra_info` | dict | Additional metadata | `{"split": "train", "index": 123}` |

Sources: [AgentGym-RL/docs/preparation/prepare_data.rst:70-86]()

### GSM8K Preprocessing Example

The GSM8K dataset preprocessing demonstrates the typical implementation pattern:

```mermaid
graph LR
    subgraph "GSM8K Processing"
        RAW["Raw GSM8K<br/>question + answer"]
        EXTRACT["extract_solution()<br/>Regex: #### (number)"]
        TEMPLATE["Chat Template<br/>Add instruction"]
        STRUCT["Structured Data<br/>5 required fields"]
    end
    
    subgraph "Implementation Functions"
        MAKE_MAP["make_map_fn('train')<br/>make_map_fn('test')"]
        PROCESS["process_fn(example, idx)"]
    end
    
    RAW --> EXTRACT
    RAW --> TEMPLATE
    EXTRACT --> STRUCT
    TEMPLATE --> STRUCT
    MAKE_MAP --> PROCESS
    PROCESS --> STRUCT
```

The `extract_solution` function extracts numerical answers from GSM8K solution strings using regex pattern matching to find answers after the "####" marker.

Sources: [AgentGym-RL/docs/preparation/prepare_data.rst:89-127]()

## Runtime Data Flow

### Training Data Pipeline

During training, the data flows through several components before reaching the RL algorithm:

```mermaid
graph TB
    subgraph "Data Loading"
        PARQUET_FILES["Parquet Files<br/>train.parquet"]
        RLHF_DATASET["RLHFDataset<br/>Data loading & batching"]
        TOKENIZER["Tokenizer<br/>Chat template application"]
    end
    
    subgraph "Model Inference"
        ACTOR["Actor Model<br/>Response generation"]
        RESPONSES["Generated Responses<br/>Token sequences"]
    end
    
    subgraph "Reward Computation"
        DATA_PROTO["DataProto<br/>input_ids, responses<br/>ground_truth, data_source"]
        REWARD_MGR["RewardManager<br/>__call__ method"]
        COMPUTE_SCORE["compute_score_fn<br/>Task-specific scoring"]
    end
    
    subgraph "Training Update"
        PPO_TRAINER["PPO Trainer<br/>Policy updates"]
    end
    
    PARQUET_FILES --> RLHF_DATASET
    RLHF_DATASET --> TOKENIZER
    TOKENIZER --> ACTOR
    ACTOR --> RESPONSES
    RESPONSES --> DATA_PROTO
    DATA_PROTO --> REWARD_MGR
    REWARD_MGR --> COMPUTE_SCORE
    COMPUTE_SCORE --> PPO_TRAINER
```

The `RLHFDataset` class handles loading parquet files and applying tokenization with chat templates. The `DataProto` object encapsulates all data needed for reward computation, including both tensor data (`input_ids`, `attention_mask`, `responses`) and non-tensor metadata (`ground_truth`, `data_source`).

Sources: [AgentGym-RL/docs/preparation/reward_function.rst:14-34]()

## Reward Computation System

### RewardManager Architecture

The `RewardManager` serves as the central component for computing rewards during training. It routes different datasets to appropriate reward functions based on the `data_source` field.

```mermaid
graph TB
    subgraph "RewardManager Components"
        CALL["__call__(data_proto)<br/>Main entry point"]
        DETOKENIZE["Detokenize responses<br/>Convert tokens to text"]
        ROUTE["Dataset routing<br/>Based on data_source"]
    end
    
    subgraph "Reward Functions"
        GSM8K_FN["gsm8k.py<br/>Rule-based matching<br/>Format + correctness scoring"]
        MATH_FN["math.py<br/>Answer extraction<br/>Mathematical equivalence"]
        REWARD_MODEL["HuggingFace AutoModel<br/>Model-based scoring"]
    end
    
    subgraph "Input Data"
        INPUT_IDS["input_ids<br/>Prompt + response tokens"]
        RESPONSES["responses<br/>Response token sequences"]
        GROUND_TRUTH["ground_truth<br/>Expected answer string"]
        DATA_SOURCE["data_source<br/>Dataset identifier"]
    end
    
    INPUT_IDS --> CALL
    RESPONSES --> CALL
    GROUND_TRUTH --> CALL
    DATA_SOURCE --> CALL
    
    CALL --> DETOKENIZE
    DETOKENIZE --> ROUTE
    ROUTE --> GSM8K_FN
    ROUTE --> MATH_FN
    ROUTE --> REWARD_MODEL
```

### Task-Specific Reward Functions

Different datasets require specialized reward computation approaches:

| Dataset | Reward Function | Scoring Method | Implementation |
|---------|-----------------|----------------|----------------|
| GSM8K | Rule-based | Format checking + exact match | `verl/utils/reward_score/gsm8k.py` |
| MATH | Rule-based | Answer extraction + equivalence | `verl/utils/reward_score/math.py` |
| HH-RLHF | Model-based | Neural reward model scoring | HuggingFace AutoModel |
| Code Tasks | Sandbox-based | Execution testing (coming soon) | External sandbox |

**GSM8K Scoring Logic:**
- Correct answer + correct format: 1.0 points
- Incorrect answer + correct format: 0.1 points  
- Incorrect format: 0.0 points

The reward functions operate on detokenized response strings and ground truth strings, returning numerical scores that guide the RL training process.

Sources: [AgentGym-RL/docs/preparation/reward_function.rst:36-47]()

## Implementation Guide

### Creating Custom Dataset Processors

To add support for a new dataset, implement these key functions:

1. **Extract Solution Function**: Parse ground truth from raw data
```python
def extract_solution(solution_str):
    # Task-specific parsing logic
    # Return standardized ground truth string
```

2. **Map Function Factory**: Create dataset-specific preprocessing
```python
def make_map_fn(split):
    def process_fn(example, idx):
        return {
            "data_source": "your_dataset_name",
            "prompt": [{"role": "user", "content": processed_question}],
            "ability": "task_category",
            "reward_model": {"style": "rule", "ground_truth": solution},
            "extra_info": {"split": split, "index": idx}
        }
    return process_fn
```

### Adding Custom Reward Functions

New reward functions should be implemented in the `verl/utils/reward_score/` directory and follow the `compute_score_fn` interface that takes response strings and ground truth strings as input.

Sources: [AgentGym-RL/docs/preparation/prepare_data.rst:61-127](), [AgentGym-RL/docs/preparation/reward_function.rst:1-47]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/preparation/prepare_data.rst](AgentGym-RL/docs/preparation/prepare_data.rst)

</details>



This document covers the data preparation pipeline for policy training in the verl framework. It explains how to convert raw datasets into the standardized parquet format required by the training system, including format requirements, processing scripts, and implementation guidelines for custom datasets.

For information about reward function implementation that works with prepared data, see [Reward Functions](#6.2). For training configuration that uses prepared data, see [Configuration](#7).

## Overview

The verl framework requires training data to be preprocessed into a specific parquet format before beginning policy training. The data preparation pipeline transforms raw datasets from various sources (such as HuggingFace datasets) into standardized parquet files containing structured prompts and metadata required by the `RLHFDataset` class.

## Data Format Requirements

### Required Schema

Each processed data record must contain exactly five fields with specific structures:

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `data_source` | string | Dataset identifier for reward function routing | `"openai/gsm8k"` |
| `prompt` | list of dict | HuggingFace chat template format messages | `[{"role": "user", "content": "What is 2+2?"}]` |
| `ability` | string | Task category classification | `"math"` |
| `reward_model` | dict | Ground truth and reward configuration | `{"style": "rule", "ground_truth": "4"}` |
| `extra_info` | dict | Additional metadata (currently unused) | `{"split": "train", "index": 0}` |

### Chat Template Format

The `prompt` field must follow the HuggingFace chat template structure that the tokenizer in `RLHFDataset` can process. This typically consists of role-based messages:

```python
"prompt": [
    {
        "role": "user", 
        "content": "Question text with instructions"
    }
]
```

Sources: [AgentGym-RL/docs/preparation/prepare_data.rst:75-77](), [AgentGym-RL/docs/preparation/prepare_data.rst:110-113]()

## Processing Pipeline

### Data Processing Flow

```mermaid
graph TD
    raw["Raw Dataset Source<br/>(HuggingFace datasets)"] 
    load["datasets.load_dataset()"]
    map_fn["make_map_fn()<br/>User-implemented transformer"]
    extract["extract_solution()<br/>Ground truth extraction"]
    parquet["Parquet Files<br/>(train.parquet, test.parquet)"]
    storage["Storage<br/>(Local + HDFS)"]
    
    raw --> load
    load --> map_fn
    map_fn --> extract
    extract --> parquet
    parquet --> storage
    
    subgraph "Required Implementation"
        map_fn
        extract
    end
    
    subgraph "Output Format"
        parquet
    end
```

**Data Processing Pipeline**: Shows the transformation from raw datasets to processed parquet files ready for training.

Sources: [AgentGym-RL/docs/preparation/prepare_data.rst:40-55](), [AgentGym-RL/docs/preparation/prepare_data.rst:61-63]()

### Processing Script Structure

```mermaid
graph TB
    script["Data Processing Script"]
    
    subgraph "Common Components"
        import_libs["Import libraries<br/>datasets, verl.utils.hdfs_io"]
        load_data["Load HuggingFace dataset<br/>datasets.load_dataset()"]
        apply_map["Apply transformation<br/>dataset.map(make_map_fn)"]
        save_parquet["Save parquet files<br/>dataset.to_parquet()"]
        copy_hdfs["Copy to HDFS<br/>hdfs_io.copy()"]
    end
    
    subgraph "User Implementation Required"
        make_map["make_map_fn(split)<br/>Dataset-specific transformer"]
        extract_sol["extract_solution()<br/>Ground truth extraction"]
    end
    
    script --> import_libs
    import_libs --> load_data
    load_data --> apply_map
    apply_map --> make_map
    make_map --> extract_sol
    extract_sol --> save_parquet
    save_parquet --> copy_hdfs
```

**Processing Script Architecture**: Shows the common components provided by the framework and the user-implemented functions required for custom datasets.

Sources: [AgentGym-RL/docs/preparation/prepare_data.rst:16-59](), [AgentGym-RL/docs/preparation/prepare_data.rst:61-63]()

## Implementation Requirements

### Core Functions

Users must implement two key functions for each dataset:

#### `make_map_fn(split)`

This function returns a processing function that transforms each raw data example into the required format:

```python
def make_map_fn(split):
    def process_fn(example, idx):
        # Transform example into required schema
        return {
            "data_source": "dataset_name",
            "prompt": [...],  # Chat template format
            "ability": "task_category", 
            "reward_model": {...},
            "extra_info": {...}
        }
    return process_fn
```

#### `extract_solution(solution_str)`

This function extracts the ground truth answer from the dataset's solution format. The implementation must align with the corresponding reward function logic.

Sources: [AgentGym-RL/docs/preparation/prepare_data.rst:99-126](), [AgentGym-RL/docs/preparation/prepare_data.rst:89-94]()

### GSM8K Example Implementation

The framework includes a complete implementation for the GSM8K math reasoning dataset:

```mermaid
graph LR
    question["Raw Question<br/>from GSM8K"]
    instruct["Add Instruction<br/>'Let's think step by step...'"]
    chat_format["Convert to Chat Format<br/>role: user, content: question"]
    
    answer["Raw Answer<br/>from GSM8K"] 
    regex["Regex Extraction<br/>re.search('#### (\\-?[0-9\\.\\,]+)')"]
    ground_truth["Ground Truth<br/>Numeric answer"]
    
    question --> instruct
    instruct --> chat_format
    answer --> regex  
    regex --> ground_truth
    
    subgraph "Final Record"
        chat_format
        ground_truth
    end
```

**GSM8K Processing Example**: Shows how the GSM8K dataset transforms questions and extracts numeric answers for ground truth.

The GSM8K `extract_solution` function uses regex to extract answers that follow the `#### number` format:

```python
def extract_solution(solution_str):
    solution = re.search("#### (\\-?[0-9\\.\\,]+)", solution_str)
    final_solution = solution.group(0).split('#### ')[1].replace(',', '')
    return final_solution
```

Sources: [AgentGym-RL/docs/preparation/prepare_data.rst:89-94](), [AgentGym-RL/docs/preparation/prepare_data.rst:101-124]()

## Supported Datasets

The framework provides preprocessing scripts for several datasets:

| Dataset | Domain | Ground Truth Format | Reward Type |
|---------|--------|-------------------|-------------|
| GSM8K | Math reasoning | Numeric answers after `####` | Rule-based |
| MATH | Mathematical problems | Extracted solutions | Rule-based |
| HelloSwag | Commonsense reasoning | Multiple choice answers | Rule-based |  
| Full_hh_rlhf | Conversational AI | Human preferences | Model-based |

For datasets not listed above, users must implement custom `make_map_fn` and `extract_solution` functions following the same patterns.

Sources: [AgentGym-RL/docs/preparation/prepare_data.rst:7-8](), [AgentGym-RL/docs/preparation/prepare_data.rst:65-66]()

## Storage and Distribution

### File Organization

Processed datasets are saved as parquet files with standardized naming:

- `train.parquet` - Training split data
- `test.parquet` - Evaluation split data (optional)

### Storage Backends

The framework supports multiple storage backends through the `verl.utils.hdfs_io` module:

- **Local filesystem** - For development and small-scale experiments
- **HDFS** - For distributed storage in production environments

The `copy` and `makedirs` functions handle transparent copying between local and distributed storage.

Sources: [AgentGym-RL/docs/preparation/prepare_data.rst:51-59](), [AgentGym-RL/docs/preparation/prepare_data.rst:22-23]()

## Integration with Training Pipeline

### RLHFDataset Integration

The processed parquet files are consumed by the `RLHFDataset` class during training:

```mermaid
graph TD
    parquet["Processed Parquet Files<br/>(train.parquet, test.parquet)"]
    dataset["RLHFDataset<br/>Data loading class"]
    tokenizer["Tokenizer<br/>Chat template processing"] 
    prompts["Tokenized Prompts<br/>Ready for model input"]
    rewards["Reward Computation<br/>Using ground_truth field"]
    
    parquet --> dataset
    dataset --> tokenizer
    tokenizer --> prompts
    dataset --> rewards
    
    subgraph "Training Loop"
        prompts
        rewards
    end
```

**Training Integration**: Shows how processed data flows into the training system through RLHFDataset.

### Reward Function Alignment

The `data_source` field in processed data determines which reward function is applied during training. The `ground_truth` values extracted during preprocessing must match the format expected by the corresponding reward function in the `RewardManager`.

Sources: [AgentGym-RL/docs/preparation/prepare_data.rst:73-84]()

## Best Practices

### Data Quality
- Ensure `extract_solution` logic matches reward function expectations
- Validate ground truth extraction on sample data before full processing
- Test chat template formatting with your target tokenizer

### Performance
- Process large datasets in chunks to manage memory usage
- Use appropriate batch sizes for `dataset.map()` operations
- Consider parallel processing for multiple dataset splits

### Debugging
- Include meaningful `extra_info` fields for traceability
- Preserve original data indices for debugging failed examples
- Validate parquet files can be loaded correctly before training

Sources: [AgentGym-RL/docs/preparation/prepare_data.rst:119-122]()

---

# Page: Reward Functions

# Reward Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/preparation/reward_function.rst](AgentGym-RL/docs/preparation/reward_function.rst)

</details>



This page covers the implementation and management of reward functions in verl, which are essential components for computing reward signals during RL training. Reward functions evaluate the quality of model-generated responses and provide feedback signals for policy optimization.

For information about data preparation and dataset formatting, see [Data Preparation](#6.1). For details about RL algorithm implementations that consume these rewards, see [PPO Training](#5.1).

## Architecture Overview

The reward function system in verl is designed around a centralized `RewardManager` that coordinates the execution of task-specific reward functions. This architecture supports both rule-based reward functions and external reward models.

### Reward Function Flow

```mermaid
graph TB
    subgraph "Training Pipeline"
        PROMPT["Prompt Data"]
        MODEL["Actor Model"]
        RESPONSE["Generated Responses"]
    end
    
    subgraph "Reward Computation"
        REWARD_MGR["RewardManager.__call__()"]
        DATA_PROTO["DataProto Input"]
        COMPUTE_FN["compute_score_fn()"]
    end
    
    subgraph "Reward Functions"
        GSM8K_FN["gsm8k.py<br/>compute_score()"]
        MATH_FN["math.py<br/>compute_score()"]
        CUSTOM_FN["Custom Functions"]
        REWARD_MODEL["External Reward Models"]
    end
    
    subgraph "Output"
        SCORES["Reward Scores"]
        PPO_TRAIN["PPO Training Loop"]
    end
    
    PROMPT --> MODEL
    MODEL --> RESPONSE
    RESPONSE --> REWARD_MGR
    REWARD_MGR --> DATA_PROTO
    DATA_PROTO --> COMPUTE_FN
    
    COMPUTE_FN --> GSM8K_FN
    COMPUTE_FN --> MATH_FN
    COMPUTE_FN --> CUSTOM_FN
    COMPUTE_FN --> REWARD_MODEL
    
    GSM8K_FN --> SCORES
    MATH_FN --> SCORES
    CUSTOM_FN --> SCORES
    REWARD_MODEL --> SCORES
    
    SCORES --> PPO_TRAIN
```

Sources: [AgentGym-RL/docs/preparation/reward_function.rst:1-47]()

## RewardManager Implementation

The `RewardManager` class serves as the central coordinator for reward computation in the PPO training pipeline. It is instantiated in the main PPO training script and provides a unified interface for computing rewards across different datasets.

### Core Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `RewardManager` | Central reward computation coordinator | [verl/trainer/main_ppo.py:33]() |
| `__call__` method | Main entry point for reward computation | [AgentGym-RL/docs/preparation/reward_function.rst:17-18]() |
| `compute_score_fn` | Executes dataset-specific reward functions | [AgentGym-RL/docs/preparation/reward_function.rst:19]() |

The `RewardManager` processes batches of data through its `__call__` method, which internally delegates to `compute_score_fn` for the actual reward calculation.

Sources: [AgentGym-RL/docs/preparation/reward_function.rst:11-19]()

## DataProto Input Format

Reward functions receive input through a `DataProto` object that contains both tensor and non-tensor data necessary for reward computation.

### DataProto Structure

The `DataProto` input includes the following key components:

```mermaid
graph LR
    subgraph "DataProto Input"
        subgraph "Tensor Data"
            INPUT_IDS["input_ids<br/>Tokenized prompt + response"]
            ATTENTION_MASK["attention_mask<br/>Attention masks"]
            RESPONSES["responses<br/>Response tokens only"]
        end
        
        subgraph "Non-Tensor Data (non_tensor_batch)"
            GROUND_TRUTH["ground_truth<br/>Expected answer string"]
            DATA_SOURCE["data_source<br/>Dataset name identifier"]
        end
    end
    
    subgraph "Processing"
        DETOKENIZE["Response Detokenization"]
        SCORE_FN["Reward Function Execution"]
    end
    
    INPUT_IDS --> DETOKENIZE
    ATTENTION_MASK --> DETOKENIZE
    RESPONSES --> DETOKENIZE
    GROUND_TRUTH --> SCORE_FN
    DATA_SOURCE --> SCORE_FN
    DETOKENIZE --> SCORE_FN
```

### Field Descriptions

- **`input_ids`** and **`attention_mask`**: Tokenized data after applying chat template, containing both prompt and response
- **`responses`**: Response tokens only, used for detokenization
- **`ground_truth`**: Expected answer string stored in `non_tensor_batch`, preprocessed in parquet files
- **`data_source`**: Dataset name identifier stored in `non_tensor_batch`, used for routing to appropriate reward function

Sources: [AgentGym-RL/docs/preparation/reward_function.rst:20-34]()

## Existing Reward Functions

verl provides pre-implemented reward functions for mathematical reasoning tasks, located in the reward score directory.

### GSM8K Reward Function

The GSM8K reward function implements a structured scoring system based on answer format and correctness:

```mermaid
graph TD
    RESPONSE["Generated Response"]
    EXTRACT["Extract answer after ####"]
    
    FORMAT_CHECK{"Format Check<br/>Answer after ####?"}
    CONTENT_CHECK{"Content Check<br/>Matches ground truth?"}
    
    SCORE_1["Score: 1.0<br/>Correct answer"]
    SCORE_01["Score: 0.1<br/>Correct format only"]
    SCORE_0["Score: 0.0<br/>Incorrect format"]
    
    RESPONSE --> EXTRACT
    EXTRACT --> FORMAT_CHECK
    FORMAT_CHECK -->|Yes| CONTENT_CHECK
    FORMAT_CHECK -->|No| SCORE_0
    CONTENT_CHECK -->|Yes| SCORE_1
    CONTENT_CHECK -->|No| SCORE_01
```

**Scoring Logic:**
- **1.0 points**: Complete correctness (proper format + correct answer)
- **0.1 points**: Correct format but wrong answer
- **0.0 points**: Incorrect format

Sources: [AgentGym-RL/docs/preparation/reward_function.rst:40-44](), [verl/utils/reward_score/gsm8k.py]()

### MATH Reward Function

The MATH dataset reward function follows the implementation from the lm-evaluation-harness repository, providing standardized evaluation for mathematical problem solving.

**Implementation Details:**
- Uses established evaluation metrics from lm-evaluation-harness
- Handles complex mathematical notation and formatting
- Provides binary correct/incorrect scoring

Sources: [AgentGym-RL/docs/preparation/reward_function.rst:45-46](), [verl/utils/reward_score/math.py]()

## Supported Dataset Types

verl's reward system supports different evaluation approaches based on dataset characteristics:

| Dataset Type | Evaluation Method | Example Datasets |
|--------------|-------------------|------------------|
| Mathematical Reasoning | Rule-based functions | GSM8K, MATH |
| RLHF | Reward models | full_hh_rlhf |
| Code Generation | SandBox evaluation | APPS |

Sources: [AgentGym-RL/docs/preparation/reward_function.rst:7-9]()

## Implementing Custom Reward Functions

To implement reward functions for new datasets, create a new module in the reward score directory following the established pattern:

### Implementation Pattern

1. **Create reward function module** in [verl/utils/reward_score/]()
2. **Implement `compute_score()` function** that takes response and ground truth strings
3. **Return numerical score** between 0.0 and 1.0
4. **Register function** with the `RewardManager` through `compute_score_fn`

### Function Signature

Custom reward functions should follow this signature:
```python
def compute_score(response_string: str, ground_truth: str, **kwargs) -> float:
    # Implementation logic
    return score
```

The function receives detokenized response strings and ground truth data, then returns a numerical reward score that will be used by the PPO algorithm for policy updates.

Sources: [AgentGym-RL/docs/preparation/reward_function.rst:32-34](), [AgentGym-RL/docs/preparation/reward_function.rst:38-46]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/examples/config.rst](AgentGym-RL/docs/examples/config.rst)

</details>



This document provides a comprehensive guide to configuring verl training runs, covering all parameters and settings available in the framework. The configuration system uses YAML files to specify data processing, model backends, training algorithms, and runtime parameters.

For information about specific training backends, see [Training and Inference Backends](#4). For algorithm-specific details, see [RL Algorithms](#5).

## Configuration Structure

The verl framework uses a hierarchical YAML configuration system with six main sections that control different aspects of the training pipeline. The configuration follows a modular design where settings can reference other configuration values using YAML anchors and references.

```mermaid
graph TD
    CONFIG["ppo_trainer.yaml"] --> DATA["data"]
    CONFIG --> ACTOR_REF["actor_rollout_ref"]  
    CONFIG --> CRITIC["critic"]
    CONFIG --> REWARD["reward_model"]
    CONFIG --> ALGORITHM["algorithm"]
    CONFIG --> TRAINER["trainer"]
    
    DATA --> DATASET["RLHFDataset"]
    ACTOR_REF --> ACTOR["ActorRolloutRef workers"]
    CRITIC --> CRITIC_WORKER["Critic workers"] 
    REWARD --> REWARD_WORKER["Reward workers"]
    ALGORITHM --> PPO_TRAINER["RayPPOTrainer"]
    TRAINER --> RAY_CONTROLLER["Ray controller process"]
    
    ACTOR_REF --> HYBRID_ENGINE["3D-HybridEngine"]
    HYBRID_ENGINE --> FSDP_BACKEND["FSDP backend"]
    HYBRID_ENGINE --> VLLM_BACKEND["vLLM backend"]
```

**Configuration Flow in verl Framework**

Sources: [AgentGym-RL/docs/examples/config.rst:1-366]()

## Data Configuration

The `data` section configures dataset loading, tokenization, and batch processing parameters that control how training and validation data flows through the system.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `tokenizer` | str/null | Tokenizer path, defaults to model tokenizer | null |
| `train_files` | str/list | Training parquet files (local or HDFS) | Required |
| `val_files` | str/list | Validation parquet files | Required |
| `prompt_key` | str | Dataset field containing prompts | "prompt" |
| `max_prompt_length` | int | Maximum prompt length, left-padded | Required |
| `max_response_length` | int | Maximum response length for rollout | Required |
| `train_batch_size` | int | Global batch size for training iterations | Required |
| `val_batch_size` | int | Global batch size for validation | Required |
| `return_raw_input_ids` | bool | Return raw input_ids without chat template | false |
| `return_raw_chat` | bool | Return raw chat format | false |
| `truncation` | str | Handling of length exceeded prompts | "error" |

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
  return_raw_input_ids: False
```

The `return_raw_input_ids` parameter is critical when policy and reward models use different chat templates, requiring decoding and re-tokenization with the reward model's template.

Sources: [AgentGym-RL/docs/examples/config.rst:12-54]()

## Actor, Rollout, and Reference Model Configuration

The `actor_rollout_ref` section defines the core model configuration for the three primary model roles in PPO training. This section uses the HybridEngine pattern to coordinate between training and inference backends.

```mermaid
graph LR
    ACTOR_CONFIG["actor_rollout_ref config"] --> MODEL_SECTION["model"]
    ACTOR_CONFIG --> ACTOR_SECTION["actor"] 
    ACTOR_CONFIG --> REF_SECTION["ref"]
    ACTOR_CONFIG --> ROLLOUT_SECTION["rollout"]
    
    MODEL_SECTION --> MODEL_PATH["model.path"]
    MODEL_SECTION --> EXTERNAL_LIB["model.external_lib"]
    MODEL_SECTION --> OVERRIDE_CONFIG["model.override_config"]
    
    ACTOR_SECTION --> FSDP_CONFIG["fsdp_config"]
    ACTOR_SECTION --> PPO_PARAMS["PPO parameters"]
    ACTOR_SECTION --> OPTIM["optimizer config"]
    
    ROLLOUT_SECTION --> VLLM_ENGINE["vLLM engine"]
    ROLLOUT_SECTION --> SAMPLING_PARAMS["SamplingParams"]
    
    REF_SECTION --> REF_FSDP["ref FSDP config"]
    REF_SECTION --> LOG_PROB_CONFIG["log_prob config"]
```

**Actor-Rollout-Reference Configuration Structure**

### Model Section

Common model configuration shared across actor, rollout, and reference components:

```yaml
actor_rollout_ref:
  hybrid_engine: True
  model:
    path: ~/models/deepseek-llm-7b-chat
    external_lib: null
    override_config: {}
    enable_gradient_checkpointing: False
    use_remove_padding: False
```

- `hybrid_engine`: Must be `True` for current verl implementation
- `model.path`: HuggingFace model path (local or HDFS)
- `model.external_lib`: Additional Python packages for model registration
- `model.override_config`: Override model configuration parameters (e.g., dropout)

### Actor Configuration

The actor section configures the policy network for PPO training:

```yaml
actor:
  strategy: fsdp
  ppo_mini_batch_size: 256
  ppo_micro_batch_size_per_gpu: 8
  ppo_max_token_len_per_gpu: 16384
  grad_clip: 1.0
  clip_ratio: 0.2
  entropy_coeff: 0.001
  use_kl_loss: False
  ppo_epochs: 1
  ulysses_sequence_parallel_size: 1
```

Key parameters for PPO optimization:
- `ppo_mini_batch_size`: Global mini-batch size for PPO updates
- `ppo_micro_batch_size_per_gpu`: Local micro-batch size for gradient accumulation
- `clip_ratio`: PPO clipping parameter (typically 0.2)
- `entropy_coeff`: Entropy bonus coefficient for exploration

### Rollout Configuration

The rollout section configures inference backend for response generation:

```yaml
rollout:
  name: vllm
  temperature: 1.0
  top_k: -1
  top_p: 1
  dtype: bfloat16
  gpu_memory_utilization: 0.5
  tensor_model_parallel_size: 2
  load_format: dummy_dtensor
  enforce_eager: True
  free_cache_engine: True
```

Critical vLLM-specific parameters:
- `load_format`: Weight loader type (`dtensor`, `hf`, `megatron`, or dummy variants)
- `tensor_model_parallel_size`: Tensor parallelism for vLLM inference
- `free_cache_engine`: Offload KV cache after generation (requires `enforce_eager: True`)

Sources: [AgentGym-RL/docs/examples/config.rst:59-271]()

## Critic Model Configuration

The critic model configuration follows similar patterns to the actor but focuses on value function estimation. Most parameters mirror the actor configuration with critic-specific batch sizing.

```yaml
critic:
  model:
    path: ${actor_rollout_ref.model.path}
    external_lib: ${actor_rollout_ref.model.external_lib}
    override_config: ${actor_rollout_ref.model.override_config}
  strategy: fsdp
  ppo_micro_batch_size_per_gpu: 8
  optim:
    lr: 1e-5
  fsdp_config:
    param_offload: False
```

The critic typically uses the same model architecture as the actor but with a different learning rate and potentially different memory management settings.

Sources: [AgentGym-RL/docs/examples/config.rst:274-277]()

## Reward Model Configuration

The reward model section handles both model-based and rule-based reward computation through the `RewardManager` system:

```yaml
reward_model:
  enable: False
  model:
    input_tokenizer: ${actor_rollout_ref.model.path}
    path: ~/models/Anomy-RM-v0.1
    external_lib: ${actor_rollout_ref.model.external_lib}
    fsdp_config:
      min_num_params: 0
      param_offload: False
  micro_batch_size_per_gpu: 16
  max_length: null
  reward_manager: naive
```

Key reward model parameters:
- `enable`: When `False`, uses only rule-based rewards (common for math reasoning tasks)
- `input_tokenizer`: Separate tokenizer if reward model uses different chat template
- `reward_manager`: Reward computation strategy (`naive` for sequential, `prime` for parallel)

```mermaid
graph TD
    RM_CONFIG["reward_model config"] --> ENABLE{"enable: True/False"}
    ENABLE -->|True| MODEL_RM["Model-based rewards"]
    ENABLE -->|False| RULE_RM["Rule-based rewards only"]
    
    MODEL_RM --> RM_PATH["model.path"]
    MODEL_RM --> INPUT_TOK["input_tokenizer"]
    MODEL_RM --> RM_FSDP["FSDP config"]
    
    RULE_RM --> REWARD_MGR["RewardManager"]
    MODEL_RM --> REWARD_MGR
    
    REWARD_MGR --> NAIVE_MGR["naive: sequential"]
    REWARD_MGR --> PRIME_MGR["prime: parallel"]
```

**Reward Model Configuration Flow**

Sources: [AgentGym-RL/docs/examples/config.rst:282-315]()

## Algorithm Configuration

The algorithm section configures PPO-specific parameters for advantage estimation and policy optimization:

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

Algorithm parameters:
- `gamma`: Discount factor for future rewards
- `lam`: GAE (Generalized Advantage Estimation) lambda parameter
- `adv_estimator`: Advantage estimation method (`gae`, `grpo`, `reinforce_plus_plus`)
- `kl_penalty`: KL divergence calculation method (`kl`, `abs`, `mse`, `full`)

The `kl_ctrl` section configures KL penalty scheduling between actor and reference policies.

Sources: [AgentGym-RL/docs/examples/config.rst:319-336]()

## Trainer Configuration

The trainer section configures experiment management, logging, and resource allocation:

```yaml
trainer:
  total_epochs: 30
  project_name: verl_examples
  experiment_name: gsm8k
  logger: ['console', 'wandb']
  nnodes: 1
  n_gpus_per_node: 8
  save_freq: -1
  test_freq: 2
  critic_warmup: 0
  default_hdfs_dir: ~/experiments/gsm8k/ppo/${trainer.experiment_name}
  default_local_dir: checkpoints/${trainer.project_name}/${trainer.experiment_name}
```

Trainer parameters control:
- **Experiment lifecycle**: `total_epochs`, `save_freq`, `test_freq`
- **Logging**: `project_name`, `experiment_name`, `logger` (console/wandb)
- **Resource allocation**: `nnodes`, `n_gpus_per_node`
- **Model management**: Checkpoint paths and critic warmup iterations

Sources: [AgentGym-RL/docs/examples/config.rst:340-366]()

## Configuration Inheritance and References

The verl configuration system supports YAML references and inheritance to reduce duplication and maintain consistency across related settings:

```mermaid
graph TD
    ROOT_CONFIG["Root configuration"] --> DATA_REF["${data.max_prompt_length}"]
    ROOT_CONFIG --> MODEL_REF["${actor_rollout_ref.model.path}"]
    ROOT_CONFIG --> ACTOR_REF["${actor_rollout_ref.actor.use_dynamic_bsz}"]
    
    DATA_REF --> ROLLOUT_PROMPT["rollout.prompt_length"]
    MODEL_REF --> CRITIC_PATH["critic.model.path"]
    MODEL_REF --> RM_TOKENIZER["reward_model.input_tokenizer"]
    ACTOR_REF --> REF_DYNAMIC["ref.log_prob_use_dynamic_bsz"]
    ACTOR_REF --> ROLLOUT_DYNAMIC["rollout.log_prob_use_dynamic_bsz"]
    
    SHARED_VALUES["Shared parameter values"] --> DATA_REF
    SHARED_VALUES --> MODEL_REF
    SHARED_VALUES --> ACTOR_REF
```

**Configuration Reference System**

Common reference patterns:
- Model paths shared between actor, critic, and reward model tokenizer
- Batch size and memory settings inherited across components  
- Dynamic batching flags synchronized between actor, reference, and rollout

This reference system ensures configuration consistency and simplifies maintenance of complex multi-backend setups.

Sources: [AgentGym-RL/docs/examples/config.rst:107-134]()

---

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/examples/gsm8k_example.rst](AgentGym-RL/docs/examples/gsm8k_example.rst)

</details>



This page provides practical examples demonstrating how to use the verl framework for specific reinforcement learning tasks with large language models. It covers end-to-end workflows from data preparation through model training, showing how to configure and run complete RLHF pipelines.

For detailed configuration options, see [Configuration](#7). For performance tuning of these examples, see [Performance Optimization](#9).

## Overview of Available Examples

The verl framework currently provides comprehensive examples for mathematical reasoning tasks, with the GSM8K dataset serving as the primary reference implementation. The examples demonstrate key patterns that can be adapted to other domains:

| Example | Task Type | Reward Function | Backend Support | Location |
|---------|-----------|-----------------|-----------------|----------|
| GSM8K | Math Reasoning | Rule-based | FSDP + vLLM | `examples/ppo_trainer/` |
| Custom Tasks | User-defined | Configurable | All backends | Template available |

The GSM8K example provides a complete workflow including data preprocessing, optional SFT training, and PPO training with rule-based rewards.

**Sources:** [AgentGym-RL/docs/examples/gsm8k_example.rst:1-169]()

## Training Pipeline Overview

This diagram shows how the key components connect in a typical verl training workflow:

```mermaid
graph TD
    subgraph "Data Preparation"
        RAW_DATA[Raw Dataset]
        PREPROCESS_SCRIPT["data_preprocess/gsm8k.py"]
        PARQUET_FILES["train.parquet, test.parquet"]
    end
    
    subgraph "Model Setup"
        HF_MODEL["HuggingFace Model"]
        LOCAL_MODEL["Local Model Checkpoint"]
        SFT_TRAINER["fsdp_sft_trainer.py"]
    end
    
    subgraph "PPO Training"
        MAIN_PPO["main_ppo.py"]
        CONFIG_PARAMS["Configuration Parameters"]
        
        subgraph "Worker Components"
            ACTOR_WORKER["ActorRolloutRef Workers"]
            CRITIC_WORKER["Critic Workers"] 
            REWARD_MANAGER["RewardManager"]
        end
    end
    
    RAW_DATA --> PREPROCESS_SCRIPT
    PREPROCESS_SCRIPT --> PARQUET_FILES
    
    HF_MODEL --> SFT_TRAINER
    SFT_TRAINER --> LOCAL_MODEL
    
    PARQUET_FILES --> MAIN_PPO
    LOCAL_MODEL --> MAIN_PPO
    CONFIG_PARAMS --> MAIN_PPO
    
    MAIN_PPO --> ACTOR_WORKER
    MAIN_PPO --> CRITIC_WORKER
    MAIN_PPO --> REWARD_MANAGER
    
    ACTOR_WORKER --> CRITIC_WORKER
    CRITIC_WORKER --> REWARD_MANAGER
```

**Sources:** [AgentGym-RL/docs/examples/gsm8k_example.rst:41-169]()

## GSM8K Math Reasoning Example

### Data Preparation Workflow

The GSM8K example begins with dataset preparation using a dedicated preprocessing script:

```mermaid
graph LR
    subgraph "Input"
        GSM8K_HF["GSM8K HuggingFace Dataset"]
    end
    
    subgraph "Processing Script"
        GSM8K_PY["gsm8k.py"]
        LOCAL_DIR["--local_dir ~/data/gsm8k"]
    end
    
    subgraph "Output"
        TRAIN_PARQUET["train.parquet"]
        TEST_PARQUET["test.parquet"]
    end
    
    GSM8K_HF --> GSM8K_PY
    LOCAL_DIR --> GSM8K_PY
    GSM8K_PY --> TRAIN_PARQUET
    GSM8K_PY --> TEST_PARQUET
```

The preprocessing script [examples/data_preprocess/gsm8k.py:1-999]() converts the raw GSM8K dataset into the standardized parquet format required by verl's data pipeline.

### Model Preparation Options

The example supports three model preparation approaches:

1. **Direct HuggingFace download**: Using `huggingface-cli download deepseek-ai/deepseek-math-7b-instruct`
2. **Local checkpoint**: Using existing model files in local directories or HDFS
3. **Model name reference**: Directly specifying HuggingFace model names in configuration

### Optional SFT Training Step

Before PPO training, users can optionally perform supervised fine-tuning using the `fsdp_sft_trainer.py`:

```mermaid
graph LR
    subgraph "SFT Configuration"
        TRAIN_FILES["data.train_files"]
        VAL_FILES["data.val_files"]
        PROMPT_KEY["data.prompt_key=question"]
        RESPONSE_KEY["data.response_key=answer"]
    end
    
    subgraph "SFT Trainer"
        FSDP_SFT["fsdp_sft_trainer.py"]
        MODEL_PATH["model.partial_pretrain"]
    end
    
    subgraph "Output"
        SFT_CHECKPOINT["Fine-tuned Model"]
    end
    
    TRAIN_FILES --> FSDP_SFT
    VAL_FILES --> FSDP_SFT
    PROMPT_KEY --> FSDP_SFT
    RESPONSE_KEY --> FSDP_SFT
    MODEL_PATH --> FSDP_SFT
    FSDP_SFT --> SFT_CHECKPOINT
```

**Sources:** [AgentGym-RL/docs/examples/gsm8k_example.rst:69-95]()

### PPO Training Configuration

The main PPO training uses `main_ppo.py` with extensive configuration parameters:

```mermaid
graph TD
    subgraph "Data Configuration"
        TRAIN_FILES_PPO["data.train_files"]
        VAL_FILES_PPO["data.val_files"] 
        BATCH_SIZES["data.train_batch_size, data.val_batch_size"]
        LENGTH_LIMITS["data.max_prompt_length, data.max_response_length"]
    end
    
    subgraph "Actor-Rollout-Ref Configuration"
        ACTOR_MODEL_PATH["actor_rollout_ref.model.path"]
        ACTOR_OPTIM["actor_rollout_ref.actor.optim.lr"]
        ROLLOUT_CONFIG["actor_rollout_ref.rollout.name=vllm"]
        REF_CONFIG["actor_rollout_ref.ref.log_prob_micro_batch_size_per_gpu"]
    end
    
    subgraph "Critic Configuration"
        CRITIC_MODEL_PATH["critic.model.path"]
        CRITIC_OPTIM["critic.optim.lr"]
        CRITIC_BATCH_SIZE["critic.ppo_micro_batch_size_per_gpu"]
    end
    
    subgraph "Training Parameters"
        ALGORITHM_PARAMS["algorithm.kl_ctrl.kl_coef"]
        TRAINER_PARAMS["trainer.total_epochs, trainer.n_gpus_per_node"]
    end
    
    subgraph "Main PPO Trainer"
        MAIN_PPO_TRAINER["main_ppo.py"]
    end
    
    TRAIN_FILES_PPO --> MAIN_PPO_TRAINER
    VAL_FILES_PPO --> MAIN_PPO_TRAINER
    BATCH_SIZES --> MAIN_PPO_TRAINER
    LENGTH_LIMITS --> MAIN_PPO_TRAINER
    ACTOR_MODEL_PATH --> MAIN_PPO_TRAINER
    ACTOR_OPTIM --> MAIN_PPO_TRAINER
    ROLLOUT_CONFIG --> MAIN_PPO_TRAINER
    REF_CONFIG --> MAIN_PPO_TRAINER
    CRITIC_MODEL_PATH --> MAIN_PPO_TRAINER
    CRITIC_OPTIM --> MAIN_PPO_TRAINER
    CRITIC_BATCH_SIZE --> MAIN_PPO_TRAINER
    ALGORITHM_PARAMS --> MAIN_PPO_TRAINER
    TRAINER_PARAMS --> MAIN_PPO_TRAINER
```

**Sources:** [AgentGym-RL/docs/examples/gsm8k_example.rst:129-168]()

### Rule-Based Reward Function

The GSM8K example implements a rule-based reward function that:

1. **Answer Extraction**: Forces models to produce final answers following "####" delimiter
2. **Regex Matching**: Extracts numerical answers using regular expressions  
3. **Scoring Logic**:
   - Correct answer: reward = 1.0
   - Incorrect answer: reward = 0.1  
   - No answer found: reward = 0.0

This approach avoids the need for a separate reward model while providing effective training signals for mathematical reasoning tasks.

**Sources:** [AgentGym-RL/docs/examples/gsm8k_example.rst:106-113]()

## Common Configuration Patterns

### Backend Selection Patterns

The examples demonstrate flexible backend combinations:

| Training Backend | Inference Backend | Use Case |
|------------------|-------------------|----------|
| FSDP | vLLM | Research and prototyping |
| Megatron-LM | vLLM | Production scale training |
| FSDP | TGI | HuggingFace-native inference |

### Resource Configuration

Typical resource allocation patterns from the GSM8K example:

```mermaid
graph LR
    subgraph "GPU Allocation"
        ACTOR_GPUS["Actor: FSDP Sharding"]
        ROLLOUT_GPUS["Rollout: tensor_model_parallel_size=4"]
        CRITIC_GPUS["Critic: FSDP Sharding"]
    end
    
    subgraph "Memory Optimization"
        PARAM_OFFLOAD["param_offload=False/True"]
        GRAD_OFFLOAD["grad_offload=False"]
        GPU_MEMORY["gpu_memory_utilization=0.5"]
    end
    
    subgraph "Batch Size Configuration"
        TRAIN_BATCH["train_batch_size=1024"]
        MICRO_BATCH["ppo_micro_batch_size_per_gpu=16/32"]
        MINI_BATCH["ppo_mini_batch_size=256"]
    end
```

**Sources:** [AgentGym-RL/docs/examples/gsm8k_example.rst:138-168]()

## Execution Commands

### Complete Workflow Commands

The GSM8K example provides these key execution steps:

**Data Preparation:**
```bash
cd examples/data_preprocess
python3 gsm8k.py --local_dir ~/data/gsm8k
```

**Optional SFT Training:**
```bash
torchrun -m verl.trainer.fsdp_sft_trainer \
    data.train_files=$HOME/data/gsm8k/train.parquet \
    # ... additional parameters
```

**PPO Training:**
```bash
cd examples/ppo_trainer
python3 -m verl.trainer.main_ppo \
    data.train_files=$HOME/data/gsm8k/train.parquet \
    # ... extensive configuration parameters
```

### Script Organization

Training scripts are organized in the repository as:
- Data preprocessing: [examples/data_preprocess/]()
- SFT training: [examples/sft/gsm8k/]()  
- PPO training: [examples/ppo_trainer/]()

**Sources:** [AgentGym-RL/docs/examples/gsm8k_example.rst:44-47](), [AgentGym-RL/docs/examples/gsm8k_example.rst:79-94](), [AgentGym-RL/docs/examples/gsm8k_example.rst:118-121]()

## Extending to Custom Tasks

The GSM8K example serves as a template for implementing custom RL training tasks. Key adaptation points include:

1. **Data preprocessing script**: Modify the preprocessing logic in [examples/data_preprocess/]()
2. **Reward function**: Implement custom reward logic in the `RewardManager`
3. **Configuration parameters**: Adjust model paths, batch sizes, and training parameters
4. **Backend selection**: Choose appropriate training and inference backends for the task scale

For detailed information about implementing custom reward functions, see [Reward Functions](#6.2). For specific GSM8K implementation details, see [GSM8K Math Reasoning](#8.1).

**Sources:** [AgentGym-RL/docs/examples/gsm8k_example.rst:1-169]()

---

# Page: GSM8K Math Reasoning

# GSM8K Math Reasoning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/examples/gsm8k_example.rst](AgentGym-RL/docs/examples/gsm8k_example.rst)

</details>



This document explains how to use the verl framework to train language models on mathematical reasoning tasks using the GSM8K dataset. It covers the complete pipeline from data preparation through PPO training, including the rule-based reward function implementation and configuration options.

For general information about PPO training in verl, see [PPO Training](#5.1). For details on data preparation patterns, see [Data Preparation](#6.1). For reward function concepts, see [Reward Functions](#6.2).

## Dataset Overview

GSM8K is a dataset of grade school math word problems that require multi-step reasoning to solve. The dataset contains 7,473 training samples and 1,319 test samples. Each sample consists of a math word problem and a step-by-step solution ending with a final numerical answer marked by four hash symbols (`####`).

| Property | Value |
|----------|-------|
| Task Type | Mathematical reasoning |
| Training Samples | 7,473 |
| Test Samples | 1,319 |
| Answer Format | Step-by-step solution with `#### final_answer` |
| Evaluation Metric | Exact match on extracted final answer |

**Example Problem:**
```
Prompt: Katy makes coffee using teaspoons of sugar and cups of water in the 
ratio of 7:13. If she used a total of 120 teaspoons of sugar and cups of 
water, calculate the number of teaspoonfuls of sugar she used.

Solution: The total ratio representing the ingredients she used to make the 
coffee is 7+13 = <<7+13=20>>20 Since the fraction representing the number 
of teaspoons she used is 7/20, she used 7/20*120 = <<7/20*120=42>>42 #### 42
```

Sources: [docs/examples/gsm8k_example.rst:20-39]()

## Training Pipeline Architecture

The GSM8K training pipeline follows verl's HybridFlow architecture with specialized components for math reasoning:

```mermaid
graph TB
    subgraph "Data Processing"
        RAW["gsm8k dataset<br/>HuggingFace"]
        PREPROCESS["gsm8k.py<br/>Data Preprocessor"]
        PARQUET["train.parquet<br/>test.parquet"]
    end
    
    subgraph "PPO Training Controller"
        MAIN["main_ppo<br/>RayPPOTrainer"]
        CONFIG["ppo_trainer.yaml<br/>Configuration"]
    end
    
    subgraph "Actor-Critic System"
        ACTOR["ActorRolloutRef<br/>Policy Network"]
        CRITIC["Critic<br/>Value Network"]
        ROLLOUT["vLLM Rollout<br/>Response Generation"]
    end
    
    subgraph "Reward System" 
        REWARD_MGR["RewardManager"]
        RULE_REWARD["GSM8K Rule Reward<br/>Regex Answer Extraction"]
    end
    
    subgraph "Training Backend"
        FSDP["PyTorch FSDP<br/>Parameter Updates"]
        OPTIM["AdamW Optimizer<br/>Learning Rate Schedule"]
    end
    
    RAW --> PREPROCESS
    PREPROCESS --> PARQUET
    PARQUET --> MAIN
    CONFIG --> MAIN
    MAIN --> ACTOR
    MAIN --> CRITIC
    ACTOR --> ROLLOUT
    ROLLOUT --> REWARD_MGR
    REWARD_MGR --> RULE_REWARD
    RULE_REWARD --> MAIN
    MAIN --> FSDP
    FSDP --> OPTIM
    OPTIM --> ACTOR
    OPTIM --> CRITIC
```

**GSM8K PPO Training Flow**

This architecture uses `main_ppo` as the central controller orchestrating the distributed training components. The `ActorRolloutRef` generates mathematical reasoning responses, which are evaluated by the rule-based reward function before policy updates.

Sources: [docs/examples/gsm8k_example.rst:96-168]()

## Data Preparation Workflow

The GSM8K data preparation follows a standardized pipeline that converts the raw dataset into the format required by verl's training system:

```mermaid
graph LR
    subgraph "Raw Data Source"
        HF_DATASET["huggingface.co/datasets/gsm8k<br/>question + answer fields"]
    end
    
    subgraph "Preprocessing Script"
        GSM8K_PY["examples/data_preprocess/gsm8k.py<br/>--local_dir ~/data/gsm8k"]
        EXTRACT["Answer Extraction<br/>#### pattern matching"]
        FORMAT["Parquet Conversion<br/>question → prompt<br/>answer → response"]
    end
    
    subgraph "Training Data"
        TRAIN_PARQUET["~/data/gsm8k/train.parquet<br/>data.train_files"]
        TEST_PARQUET["~/data/gsm8k/test.parquet<br/>data.val_files"]
    end
    
    subgraph "PPO Training Input"
        PROMPT_KEY["data.prompt_key=question"]
        RESPONSE_KEY["data.response_key=answer"]
        BATCH_CONFIG["data.train_batch_size=1024<br/>data.max_prompt_length=512<br/>data.max_response_length=512"]
    end
    
    HF_DATASET --> GSM8K_PY
    GSM8K_PY --> EXTRACT
    EXTRACT --> FORMAT
    FORMAT --> TRAIN_PARQUET
    FORMAT --> TEST_PARQUET
    TRAIN_PARQUET --> PROMPT_KEY
    TEST_PARQUET --> RESPONSE_KEY
    PROMPT_KEY --> BATCH_CONFIG
    RESPONSE_KEY --> BATCH_CONFIG
```

**Data Processing Pipeline for GSM8K**

The preprocessing script `gsm8k.py` handles the conversion from HuggingFace dataset format to verl's expected parquet format, ensuring proper field mapping and answer format validation.

Sources: [docs/examples/gsm8k_example.rst:41-47]()

## Reward Function Implementation

GSM8K uses a rule-based reward function that evaluates mathematical reasoning by comparing extracted numerical answers:

```mermaid
graph TB
    subgraph "Response Processing"
        MODEL_OUTPUT["Model Generated Response<br/>Step-by-step solution"]
        REGEX_EXTRACT["Regex Pattern Matching<br/>#### (\\d+) extraction"]
        EXTRACTED_ANSWER["Extracted Final Answer<br/>Numerical value"]
    end
    
    subgraph "Ground Truth Processing"
        GT_SOLUTION["Ground Truth Solution<br/>From training data"]
        GT_REGEX["Same Regex Extraction<br/>#### (\\d+) pattern"]
        GT_ANSWER["Ground Truth Answer<br/>Expected numerical value"]
    end
    
    subgraph "Reward Computation"
        COMPARE["Answer Comparison<br/>Exact match check"]
        REWARD_LOGIC["Reward Assignment<br/>Correct: 1.0<br/>Incorrect: 0.1<br/>No answer: 0.0"]
    end
    
    subgraph "Training Signal"
        REWARD_SIGNAL["Reward Score<br/>Fed to PPO algorithm"]
        POLICY_UPDATE["Policy Gradient Update<br/>Maximize expected reward"]
    end
    
    MODEL_OUTPUT --> REGEX_EXTRACT
    REGEX_EXTRACT --> EXTRACTED_ANSWER
    GT_SOLUTION --> GT_REGEX
    GT_REGEX --> GT_ANSWER
    EXTRACTED_ANSWER --> COMPARE
    GT_ANSWER --> COMPARE
    COMPARE --> REWARD_LOGIC
    REWARD_LOGIC --> REWARD_SIGNAL
    REWARD_SIGNAL --> POLICY_UPDATE
```

**GSM8K Rule-Based Reward Function**

The reward function enforces the constraint that models must produce answers in the format `#### final_number`. This approach provides immediate feedback without requiring a separate reward model, making training more efficient for mathematical reasoning tasks.

| Condition | Reward Value | Description |
|-----------|--------------|-------------|
| Correct answer extracted | 1.0 | Model produces correct numerical answer |
| Incorrect answer extracted | 0.1 | Model produces wrong numerical answer |
| No answer pattern found | 0.0 | Model fails to use `#### number` format |

Sources: [docs/examples/gsm8k_example.rst:106-112]()

## Configuration and Training

The GSM8K training configuration demonstrates verl's flexible backend system with optimized settings for mathematical reasoning:

### Model Configuration

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| Actor Model | `actor_rollout_ref.model.path=deepseek-ai/deepseek-llm-7b-chat` | Policy network for response generation |
| Critic Model | `critic.model.path=deepseek-ai/deepseek-llm-7b-chat` | Value function estimation |
| Rollout Backend | `actor_rollout_ref.rollout.name=vllm` | High-throughput inference engine |

### Training Hyperparameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `data.train_batch_size` | 1024 | Total training batch size |
| `actor_rollout_ref.actor.optim.lr` | 1e-6 | Actor learning rate |
| `critic.optim.lr` | 1e-5 | Critic learning rate |
| `algorithm.kl_ctrl.kl_coef` | 0.001 | KL divergence penalty |
| `trainer.total_epochs` | 15 | Total training epochs |

### FSDP Backend Configuration

The training uses PyTorch FSDP with optimized memory settings:

```bash
actor_rollout_ref.actor.fsdp_config.param_offload=False
actor_rollout_ref.actor.fsdp_config.grad_offload=False
actor_rollout_ref.actor.fsdp_config.optimizer_offload=False
```

### vLLM Rollout Configuration

Response generation uses vLLM with tensor parallelism:

```bash
actor_rollout_ref.rollout.tensor_model_parallel_size=4
actor_rollout_ref.rollout.gpu_memory_utilization=0.5
```

Sources: [docs/examples/gsm8k_example.rst:125-168]()

## Training Execution

The complete GSM8K training workflow involves three main steps:

### Step 1: Data Preparation
```bash
cd examples/data_preprocess
python3 gsm8k.py --local_dir ~/data/gsm8k
```

### Step 2: Model Download
```bash
huggingface-cli download deepseek-ai/deepseek-math-7b-instruct \
  --local-dir ~/models/deepseek-math-7b-instruct \
  --local-dir-use-symlinks False
```

### Step 3: PPO Training
```bash
cd examples/ppo_trainer
python3 -m verl.trainer.main_ppo \
  data.train_files=$HOME/data/gsm8k/train.parquet \
  data.val_files=$HOME/data/gsm8k/test.parquet \
  actor_rollout_ref.model.path=deepseek-ai/deepseek-llm-7b-chat \
  critic.model.path=deepseek-ai/deepseek-llm-7b-chat \
  # ... additional configuration parameters
```

### Optional: Supervised Fine-Tuning
For improved baseline performance, users can perform SFT before PPO training using `fsdp_sft_trainer`:

```bash
torchrun -m verl.trainer.fsdp_sft_trainer \
  data.train_files=$HOME/data/gsm8k/train.parquet \
  data.prompt_key=question \
  data.response_key=answer \
  model.partial_pretrain=deepseek-ai/deepseek-coder-6.7b-instruct
```

Sources: [docs/examples/gsm8k_example.rst:44-94](), [docs/examples/gsm8k_example.rst:118-168]()

## Performance Optimizations

The GSM8K configuration includes several optimizations for mathematical reasoning tasks:

### Memory Optimization
- FSDP parameter sharding without offloading for faster training
- Gradient checkpointing enabled: `actor_rollout_ref.model.enable_gradient_checkpointing=True`
- Remove padding optimization: `actor_rollout_ref.model.use_remove_padding=True`

### Inference Optimization  
- vLLM tensor parallelism: `tensor_model_parallel_size=4`
- Controlled GPU memory usage: `gpu_memory_utilization=0.5`
- Micro-batching for efficient memory usage

### Training Stability
- Critic warmup disabled: `trainer.critic_warmup=0`
- Conservative KL penalty: `algorithm.kl_ctrl.kl_coef=0.001`
- Regular validation: `trainer.test_freq=1`

The GSM8K example demonstrates verl's capability to handle structured reasoning tasks through rule-based rewards, showcasing how domain-specific knowledge can be incorporated into the RL training loop without requiring separate reward models.

Sources: [docs/examples/gsm8k_example.rst:138-168]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/perf/perf_tuning.rst](AgentGym-RL/docs/perf/perf_tuning.rst)

</details>



This document provides comprehensive guidance for optimizing verl performance across all stages of the RL training pipeline. It covers rollout generation throughput, training efficiency optimizations, memory management, and advanced techniques for scaling to production workloads.

For algorithm-specific training details, see [PPO Training](#5.1). For backend configuration, see [Training and Inference Backends](#4).

## Optimization Overview

The verl framework has multiple optimization points across the distributed training pipeline, from data loading through model updates:

```mermaid
graph TB
    subgraph "Performance Optimization Areas"
        ROLLOUT["Rollout Generation<br/>vLLM/TGI Backends"]
        TRAINING["Training Pipeline<br/>FSDP/Megatron Backends"] 
        MEMORY["Memory Optimization<br/>Sequence Packing & Dynamic Batching"]
        CONTEXT["Long Context<br/>Ulysses Sequence Parallel"]
        ADVANCED["Advanced Optimizations<br/>LigerKernel & Flash Attention"]
    end
    
    subgraph "Key Configuration Parameters"
        GPU_MEM["gpu_memory_utilization"]
        MAX_SEQS["max_num_seqs"]
        BATCH_SIZE["micro_batch_size_per_gpu"]
        REMOVE_PAD["use_remove_padding"]
        DYN_BSZ["use_dynamic_bsz"] 
        ULYSSES["ulysses_sequence_parallel_size"]
    end
    
    subgraph "Performance Monitoring"
        STATS["disable_log_stats=False"]
        METRICS["GPU Cache Utilization"]
        THROUGHPUT["Tokens/Second Metrics"]
    end
    
    ROLLOUT --> GPU_MEM
    ROLLOUT --> MAX_SEQS
    TRAINING --> BATCH_SIZE
    MEMORY --> REMOVE_PAD
    MEMORY --> DYN_BSZ
    CONTEXT --> ULYSSES
    
    STATS --> METRICS
    METRICS --> THROUGHPUT
```

Sources: [AgentGym-RL/docs/perf/perf_tuning.rst:1-165]()

## Rollout Generation Optimization

### vLLM Backend Tuning

The rollout generation phase typically represents the performance bottleneck in RL training. verl supports optimizing vLLM-based rollout through several key parameters:

```mermaid
graph LR
    subgraph "vLLM Optimization Pipeline"
        CONFIG["actor_rollout_ref.rollout"]
        MEMORY["gpu_memory_utilization<br/>0.5-0.7 recommended"]
        BATCH["max_num_seqs<br/>max_num_batched_tokens"]
        PARALLEL["tensor_parallel_size<br/>Balance TP vs DP"]
        CACHE["KVCache Utilization<br/>Monitor via logs"]
    end
    
    subgraph "Performance Monitoring"
        STATS["disable_log_stats=False"]
        LOGS["Rollout Statistics"]
        UTIL["GPU Cache Utilization"]
    end
    
    CONFIG --> MEMORY
    CONFIG --> BATCH  
    CONFIG --> PARALLEL
    MEMORY --> CACHE
    BATCH --> CACHE
    
    STATS --> LOGS
    LOGS --> UTIL
    UTIL --> CACHE
    
    subgraph "Trade-offs"
        TP_VS_DP["TP: Lower Memory<br/>DP: Higher Throughput"]
        BATCH_VS_MEM["Larger Batches vs<br/>Memory Constraints"]
    end
    
    PARALLEL --> TP_VS_DP
    BATCH --> BATCH_VS_MEM
```

#### Key Parameters

| Parameter | Purpose | Recommended Values |
|-----------|---------|-------------------|
| `gpu_memory_utilization` | Pre-allocates GPU KVCache memory | 0.5-0.7 (balance throughput vs OOM risk) |
| `max_num_seqs` | Maximum concurrent sequences per batch | Increase if cache utilization is low |
| `max_num_batched_tokens` | Maximum tokens processed per batch | > 2048 for higher throughput |
| `tensor_parallel_size` | Tensor parallelism degree | Smaller values enable more replicas |

#### Optimization Process

1. **Enable logging**: Set `actor_rollout_ref.rollout.disable_log_stats=False` 
2. **Monitor cache utilization**: Check GPU cache usage in logs
3. **Increase batch parameters**: If utilization is low, increase `max_num_seqs` or `max_num_batched_tokens`
4. **Balance parallelism**: Prefer data parallelism over tensor parallelism when memory allows

Sources: [AgentGym-RL/docs/perf/perf_tuning.rst:20-44]()

### Backend Upgrade Considerations

Performance can be significantly improved by upgrading vLLM versions. The framework supports upgrading from v0.6.3 to v0.7 for enhanced throughput.

Sources: [AgentGym-RL/docs/perf/perf_tuning.rst:45]()

## Training Pipeline Optimization

### Sequence Packing (Remove Padding)

Sequence packing eliminates padding tokens and improves GPU utilization by concatenating multiple sequences:

```mermaid
graph TB
    subgraph "Sequence Packing Support"
        SUPPORTED["Supported Models<br/>llama, mistral, gemma1, qwen"]
        CONFIG["use_remove_padding=True"]
        TRANSFORMERS["transformers library<br/>sequence packing implementation"]
    end
    
    subgraph "Model Registration Process"
        TEST["tests/model/test_transformer.py"]
        REGISTRY["verl/models/registry.py"]
        VALIDATE["pytest validation"]
    end
    
    subgraph "Performance Benefits"
        UTIL["Higher GPU Utilization"]
        THROUGHPUT["Increased Training Throughput"]
        MEMORY["Reduced Memory Waste"]
    end
    
    SUPPORTED --> CONFIG
    CONFIG --> TRANSFORMERS
    TRANSFORMERS --> UTIL
    UTIL --> THROUGHPUT
    UTIL --> MEMORY
    
    TEST --> VALIDATE
    VALIDATE --> REGISTRY
    REGISTRY --> CONFIG
```

#### Adding New Models

To enable sequence packing for additional models:

1. Add model config to [tests/model/test_transformer.py:24]()
2. Run validation: `pytest -s tests/model/test_transformer.py`
3. If tests pass, add to [verl/models/registry.py:24]()

Sources: [AgentGym-RL/docs/perf/perf_tuning.rst:47-63]()

### Batch Size Optimization

verl uses a hierarchical batching system with global algorithmic parameters and local performance parameters:

```mermaid
graph TB
    subgraph "Batch Size Architecture"
        GLOBAL["Global Parameters<br/>train_batch_size<br/>ppo_mini_batch_size"]
        LOCAL["Local Parameters<br/>*micro_batch_size_per_gpu<br/>*max_token_len_per_gpu"]
        NORM["Normalization Logic<br/>Per-worker distribution"]
    end
    
    subgraph "Worker Types & Batch Sizes"
        ACTOR["Actor Workers<br/>actor.ppo_micro_batch_size_per_gpu"]
        CRITIC["Critic Workers<br/>critic.ppo_micro_batch_size_per_gpu"]
        REF["Reference Workers<br/>ref.log_prob_micro_batch_size_per_gpu"]
        REWARD["Reward Workers<br/>reward_model.forward_micro_batch_size_per_gpu"]
    end
    
    subgraph "Optimization Guidelines"
        GRAD_CKPT["enable_gradient_checkpointing=True"]
        FWD_ONLY["Forward-only: 2x larger batches"]
        VOCAB_SIZE["Critic/Reward: Larger than Actor<br/>Due to vocab size differences"]
    end
    
    GLOBAL --> NORM
    NORM --> ACTOR
    NORM --> CRITIC
    NORM --> REF
    NORM --> REWARD
    
    GRAD_CKPT --> ACTOR
    GRAD_CKPT --> CRITIC
    FWD_ONLY --> REF
    FWD_ONLY --> REWARD
    VOCAB_SIZE --> CRITIC
    VOCAB_SIZE --> REWARD
```

#### Batch Size Tuning Strategy

| Component | Parameter | Optimization Approach |
|-----------|-----------|----------------------|
| Actor Training | `actor.ppo_micro_batch_size_per_gpu` | Increase until equals normalized mini-batch size |
| Critic Training | `critic.ppo_micro_batch_size_per_gpu` | Can be larger than actor (no vocab size constraint) |
| Reference Forward | `ref.log_prob_micro_batch_size_per_gpu` | 2x larger than training batches |
| Rollout Forward | `rollout.log_prob_micro_batch_size_per_gpu` | 2x larger than training batches |

Sources: [AgentGym-RL/docs/perf/perf_tuning.rst:66-101](), [AgentGym-RL/verl/workers/fsdp_workers.py:120-127]()

## Dynamic Batch Size Optimization

Dynamic batching processes a consistent number of tokens per forward pass while varying the actual batch size:

```mermaid
graph TB
    subgraph "Dynamic Batch Size Configuration"
        ENABLE["use_dynamic_bsz=True"]
        TOKEN_LIMITS["Token-based Parameters<br/>Replace micro_batch_size_per_gpu"]
    end
    
    subgraph "Token Limit Parameters"
        ACTOR_BWD["actor.ppo_max_token_len_per_gpu<br/>Forward + Backward"]
        CRITIC_BWD["critic.ppo_max_token_len_per_gpu<br/>Forward + Backward"] 
        REF_FWD["ref.log_prob_max_token_len_per_gpu<br/>Forward Only"]
        ROLLOUT_FWD["rollout.log_prob_max_token_len_per_gpu<br/>Forward Only"]
        REWARD_FWD["reward_model.forward_max_token_len_per_gpu<br/>Forward Only"]
    end
    
    subgraph "Sizing Guidelines"
        BASE_SIZE["Base: 2-3x (prompt + response) length"]
        FWD_MULTIPLIER["Forward-only: 2x backward limits"]
        CRITIC_MULTIPLIER["Critic/Reward: 2-4x actor limits"]
    end
    
    ENABLE --> TOKEN_LIMITS
    TOKEN_LIMITS --> ACTOR_BWD
    TOKEN_LIMITS --> CRITIC_BWD
    TOKEN_LIMITS --> REF_FWD
    TOKEN_LIMITS --> ROLLOUT_FWD
    TOKEN_LIMITS --> REWARD_FWD
    
    BASE_SIZE --> ACTOR_BWD
    BASE_SIZE --> CRITIC_BWD
    FWD_MULTIPLIER --> REF_FWD
    FWD_MULTIPLIER --> ROLLOUT_FWD
    CRITIC_MULTIPLIER --> REWARD_FWD
```

### Dynamic Batch Size Benefits

- **Memory efficiency**: Consistent token processing regardless of sequence length variation
- **Higher throughput**: Better GPU utilization across varying sequence lengths  
- **Simplified tuning**: Focus on token limits rather than batch sizes

### Parameter Relationships

The token limits follow this hierarchy:
- `actor.ppo_max_token_len_per_gpu` (base limit)
- `ref/rollout.log_prob_max_token_len_per_gpu` ≥ 2x actor limit
- `critic.ppo_max_token_len_per_gpu` ≥ 2x actor limit  
- `reward_model.forward_max_token_len_per_gpu` ≥ 2x actor limit

Sources: [AgentGym-RL/docs/perf/perf_tuning.rst:103-139](), [AgentGym-RL/examples/ppo_trainer/run_qwen2-7b_rm_seq_balance.sh:25-40]()

## Long Context Training Optimization

### Ulysses Sequence Parallel

For training with sequences longer than 32k tokens, Ulysses Sequence Parallel distributes attention computation across multiple GPUs:

```mermaid
graph TB
    subgraph "Ulysses Sequence Parallel Architecture"
        CONFIG["ulysses_sequence_parallel_size > 1"]
        MODELS["Per-Model Configuration<br/>actor, ref, critic, reward"]
        FLEXIBLE["Different sizes per model type"]
    end
    
    subgraph "Long Context Adaptations"
        REDUCE_BATCH["Decrease micro_batch_size_per_gpu"]
        REDUCE_TOKENS["Decrease max_token_len_per_gpu"] 
        AVOID_OOM["Prevent Out-of-Memory"]
    end
    
    subgraph "Attention Distribution"
        SEQ_SPLIT["Sequence Dimension Splitting"]
        MULTI_GPU["Multi-GPU Attention Compute"]
        COMMUNICATION["Inter-GPU Communication"]
    end
    
    CONFIG --> MODELS
    MODELS --> FLEXIBLE
    CONFIG --> SEQ_SPLIT
    SEQ_SPLIT --> MULTI_GPU
    MULTI_GPU --> COMMUNICATION
    
    CONFIG --> REDUCE_BATCH
    CONFIG --> REDUCE_TOKENS
    REDUCE_BATCH --> AVOID_OOM
    REDUCE_TOKENS --> AVOID_OOM
```

### Configuration Strategy

When enabling Ulysses Sequence Parallel:

1. **Set parallel size**: Configure `ulysses_sequence_parallel_size` for each model type
2. **Reduce batch parameters**: Lower `micro_batch_size_per_gpu` and `max_token_len_per_gpu` 
3. **Balance memory vs parallelism**: Higher parallel sizes reduce per-GPU memory but increase communication overhead

Sources: [AgentGym-RL/docs/perf/perf_tuning.rst:140-148]()

## Advanced Optimizations

### LigerKernel for SFT

LigerKernel provides high-performance kernels specifically optimized for Supervised Fine-Tuning:

```mermaid
graph LR
    subgraph "LigerKernel Integration"
        INSTALL["pip3 install liger-kernel"]
        CONFIG["use_liger: True"]
        SFT_CONFIG["verl/trainer/config/sft_trainer.yaml"]
    end
    
    subgraph "Performance Benefits"
        KERNEL_OPT["Optimized Kernel Operations"]
        SFT_PERF["Improved SFT Training Efficiency"]
        MEMORY_EFF["Better Memory Utilization"]
    end
    
    INSTALL --> CONFIG
    CONFIG --> SFT_CONFIG
    CONFIG --> KERNEL_OPT
    KERNEL_OPT --> SFT_PERF
    KERNEL_OPT --> MEMORY_EFF
```

#### Configuration

In your SFT configuration file:

```yaml
model:
  use_liger: True  # Enable LigerKernel optimizations
```

LigerKernel is particularly effective for SFT scenarios and should be enabled when training efficiency is critical.

Sources: [AgentGym-RL/docs/perf/perf_tuning.rst:149-164]()

### Additional Optimization Features

The framework includes several other performance optimizations:

| Feature | Purpose | Configuration |
|---------|---------|---------------|
| Gradient Checkpointing | Reduce memory usage during backpropagation | `enable_gradient_checkpointing=True` |
| Flash Attention | Accelerated attention computation | Automatically enabled when available |
| Sequence Packing | Eliminate padding overhead | `use_remove_padding=True` |
| Sleep Mode | Reduce GPU idle time in vLLM | Built into vLLM backend |

## Performance Monitoring

### Key Metrics to Track

Monitor these metrics to assess optimization effectiveness:

- **Rollout throughput**: Tokens/second during generation
- **GPU cache utilization**: From vLLM statistics  
- **Memory utilization**: Per-GPU memory usage
- **Training throughput**: Samples/second during policy updates

### Debugging Performance Issues

1. **Enable detailed logging**: Set `disable_log_stats=False` for all components
2. **Check resource utilization**: Monitor GPU memory and compute usage
3. **Profile bottlenecks**: Use tools like `nvidia-smi` and Ray dashboard
4. **Validate configurations**: Ensure batch sizes and token limits are appropriate

Sources: [AgentGym-RL/docs/perf/perf_tuning.rst:25]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/faq/faq.rst](AgentGym-RL/docs/faq/faq.rst)

</details>



This page provides comprehensive reference material for the verl framework within AgentGym-RL, including key components, APIs, configuration options, and project structure. It serves as a quick lookup guide for developers working with the codebase.

For detailed troubleshooting and common questions, see [FAQ](#10.1). For information about the repository organization and development infrastructure, see [Project Structure](#10.2).

## Core Components Reference

The following diagram maps the main system concepts to their concrete implementations in the codebase:

### verl Framework Core Components

```mermaid
graph TB
    subgraph "Main Entry Points"
        MainPPO["main_ppo.py<br/>RayPPOTrainer"]
        MainDPO["main_dpo.py<br/>RayDPOTrainer"] 
        MainGRPO["main_grpo.py<br/>RayGRPOTrainer"]
    end
    
    subgraph "Core Framework Classes"
        RayPPOTrainer["RayPPOTrainer<br/>verl/trainer/ppo/ray_ppo_trainer.py"]
        RayResourcePool["RayResourcePool<br/>verl/utils/ray_utils.py"]
        DatasetRegistry["DatasetRegistry<br/>verl/trainer/ppo/rollout/rollout_ref.py"]
    end
    
    subgraph "Worker Implementations"
        ActorRolloutRef["ActorRolloutRef<br/>verl/trainer/ppo/workers/actor_rollout_ref.py"]
        CriticRef["CriticRef<br/>verl/trainer/ppo/workers/critic_ref.py"]
        RewardModelRef["RewardModelRef<br/>verl/trainer/ppo/workers/reward_model_ref.py"]
    end
    
    subgraph "Backend Integration"
        FSDPActor["FSDPActor<br/>verl/trainer/ppo/workers/fsdp_workers.py"]
        MegatronActor["MegatronActor<br/>verl/trainer/ppo/workers/megatron_workers.py"]
        VLLMRollout["VLLMRollout<br/>verl/trainer/ppo/rollout/vllm_rollout.py"]
    end
    
    MainPPO --> RayPPOTrainer
    MainDPO --> RayPPOTrainer
    MainGRPO --> RayPPOTrainer
    
    RayPPOTrainer --> RayResourcePool
    RayPPOTrainer --> DatasetRegistry
    RayPPOTrainer --> ActorRolloutRef
    RayPPOTrainer --> CriticRef
    RayPPOTrainer --> RewardModelRef
    
    ActorRolloutRef --> FSDPActor
    ActorRolloutRef --> MegatronActor
    ActorRolloutRef --> VLLMRollout
```

Sources: [verl/single_controller/base/trainer.py](), [verl/trainer/ppo/ray_ppo_trainer.py](), [verl/utils/ray_utils.py]()

### Configuration and Data Pipeline

```mermaid
graph LR
    subgraph "Configuration System"
        ConfigYAML["ppo_trainer.yaml<br/>examples/ppo_trainer/*.yaml"]
        HydraCfg["HydraConfig<br/>@dataclass configurations"]
        DataCfg["DataConfig<br/>dataset specifications"]
    end
    
    subgraph "Data Loading Components"
        RLHFDataset["RLHFDataset<br/>verl/trainer/ppo/dataset/rlhf_dataset.py"]
        DataLoader["make_map_fn<br/>data preprocessing functions"]
        RewardManager["RewardManager<br/>verl/trainer/ppo/reward/reward_manager.py"]
    end
    
    subgraph "Model Management"
        ModelRegistry["ModelRegistry<br/>backend-specific model loading"]
        WeightLoader["dtensor_weight_loader<br/>verl/utils/dtensor_weight_loader.py"]
        HybridEngine["HybridEngine<br/>model synchronization"]
    end
    
    ConfigYAML --> HydraCfg
    HydraCfg --> DataCfg
    DataCfg --> RLHFDataset
    RLHFDataset --> DataLoader
    DataLoader --> RewardManager
    
    HydraCfg --> ModelRegistry
    ModelRegistry --> WeightLoader
    WeightLoader --> HybridEngine
```

Sources: [verl/trainer/ppo/dataset/rlhf_dataset.py](), [verl/trainer/ppo/reward/reward_manager.py](), [verl/utils/dtensor_weight_loader.py]()

## Key APIs and Interfaces

### Training API Reference

| Component | Class/Function | Purpose | Location |
|-----------|----------------|---------|----------|
| PPO Trainer | `RayPPOTrainer.fit()` | Main training loop | [verl/trainer/ppo/ray_ppo_trainer.py]() |
| Worker Registration | `@register` decorator | Register custom workers | [verl/utils/registry.py]() |
| Data Processing | `make_map_fn()` | Create data transformation functions | [verl/trainer/ppo/dataset/]() |
| Reward Computation | `compute_score_fn()` | Define reward calculation logic | [verl/trainer/ppo/reward/]() |
| Model Loading | `dtensor_weight_loader()` | Load model weights for FSDP | [verl/utils/dtensor_weight_loader.py]() |

### Backend Extension APIs

| Backend Type | Extension Point | Registration Method | Example |
|--------------|-----------------|---------------------|---------|
| Training Backend | Worker Classes | `@register` decorator | `FSDPActor`, `MegatronActor` |
| Inference Backend | Rollout Classes | Import and configure | `VLLMRollout`, `TGIRollout` |
| RL Algorithm | Trainer Classes | Inherit base trainer | `RayPPOTrainer`, `RayDPOTrainer` |
| Reward Function | Score Functions | `compute_score_fn` interface | Rule-based, model-based rewards |

Sources: [verl/utils/registry.py](), [verl/trainer/ppo/workers/](), [verl/trainer/ppo/rollout/]()

## Configuration Reference

### Core Configuration Structure

```yaml
# Main configuration sections
algorithm:
  n_training_epochs: 4
  n_rollout_rounds: 16
  
data:
  train_files: ["/path/to/data.parquet"]
  val_files: ["/path/to/val.parquet"]
  
model:
  actor:
    model_path: "microsoft/DialoGPT-medium"
  critic:
    model_path: "microsoft/DialoGPT-medium"
    
trainer:
  default_hdfs_cache_dir: "/tmp/verl_cache"
  project_name: "verl_experiment"
```

### Backend Configuration Options

| Backend | Configuration Key | Required Parameters | Optional Parameters |
|---------|-------------------|---------------------|---------------------|
| FSDP | `actor.strategy: fsdp` | `model_path` | `torch_dtype`, `attn_implementation` |
| Megatron | `actor.strategy: megatron` | `model_path`, `megatron_config` | `tensor_model_parallel_size` |
| vLLM | `rollout.name: vllm` | `model_path` | `max_model_len`, `gpu_memory_utilization` |
| TGI | `rollout.name: tgi` | `model_path` | `max_input_length`, `max_total_tokens` |

Sources: [examples/ppo_trainer/](), [verl/trainer/ppo/ray_ppo_trainer.py]()

## Command Line Interface

### Main Training Commands

```bash
# PPO Training
python examples/train_ppo.py config=ppo_trainer/gsm8k

# DPO Training  
python examples/train_dpo.py config=dpo_trainer/gsm8k

# Custom configuration override
python examples/train_ppo.py config=ppo_trainer/gsm8k \
  algorithm.n_training_epochs=8 \
  data.train_files=["/custom/path.parquet"]
```

### Data Preprocessing Commands

```bash
# GSM8K preprocessing
python examples/data_preprocess/gsm8k_preprocess.py \
  --input_file /path/to/gsm8k.jsonl \
  --output_file /path/to/gsm8k.parquet

# MATH dataset preprocessing  
python examples/data_preprocess/math_preprocess.py \
  --input_dir /path/to/math_dataset \
  --output_file /path/to/math.parquet
```

Sources: [examples/train_ppo.py](), [examples/train_dpo.py](), [examples/data_preprocess/]()

## Ray Cluster Management

### Ray Debugging and Observability

For distributed debugging with Ray workers, use the Ray distributed debugger:

```bash
# Enable Ray debugging
export RAY_DEBUG=1
python examples/train_ppo.py config=ppo_trainer/gsm8k
```

Ray provides comprehensive debugging tools at: https://docs.ray.io/en/latest/ray-observability/ray-distributed-debugger.html

### Multi-Node Setup

For multi-node training, start a Ray cluster and submit jobs:

```bash
# Start Ray cluster
ray start --head --port=6379

# On worker nodes
ray start --address='head-node-ip:6379'

# Submit training job
ray job submit --working-dir . -- python examples/train_ppo.py config=ppo_trainer/gsm8k
```

For Slurm-managed clusters, refer to Ray's Slurm deployment guide: https://docs.ray.io/en/latest/cluster/vms/user-guides/community/slurm.html

Sources: [docs/faq/faq.rst:4-22]()

## Error Handling and Debugging

### Common Issues and Solutions

| Issue | Symptoms | Solution | Reference |
|-------|----------|----------|-----------|
| Ray initialization failure | `ConnectionError` on worker start | Check Ray cluster status with `ray status` | [Ray debugging guide](https://docs.ray.io/en/latest/ray-observability/) |
| CUDA OOM errors | `torch.cuda.OutOfMemoryError` | Reduce batch size or model parallel size | [Performance Optimization](#9) |
| Model loading failures | Import errors for custom models | Verify model registration and backend compatibility | [Training Backends](#4) |
| Data format issues | `KeyError` in dataset loading | Check parquet file schema and column names | [Data Pipeline](#6) |

### Logging and Monitoring

The framework uses structured logging through multiple channels:

- **Ray Dashboard**: Monitor worker status and resource usage
- **Weights & Biases**: Track training metrics and model performance  
- **Console Output**: Real-time training progress and error messages
- **File Logging**: Detailed logs saved to experiment directories

Sources: [verl/utils/log_utils.py](), [verl/trainer/ppo/ray_ppo_trainer.py]()

For detailed troubleshooting guides and frequently asked questions, see [FAQ](#10.1). For information about the repository structure and development setup, see [Project Structure](#10.2).

---

# Page: FAQ

# FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/faq/faq.rst](AgentGym-RL/docs/faq/faq.rst)

</details>



This document provides answers to frequently asked questions about using the verl framework for reinforcement learning training of large language models. It covers common issues, troubleshooting steps, and best practices across installation, configuration, distributed training, and performance optimization.

For general setup instructions, see [Installation](#2.1) and [Quickstart](#2.2). For detailed configuration options, see [Configuration](#7). For specific algorithm implementation details, see [RL Algorithms](#5).

## Installation and Setup

### How do I resolve CUDA version conflicts during installation?

The most common installation issue is CUDA version mismatches between PyTorch, Ray, and backend dependencies. Ensure you're using compatible versions:

```bash
# Check your CUDA version
nvidia-smi

# Install PyTorch with matching CUDA version
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Install verl with proper backend support
pip install verl[vllm,fsdp]
```

If using Docker, the provided Dockerfiles in [verl/docker/]() handle version compatibility automatically.

**Sources**: [verl/docker/Dockerfile:1-50]()

### Why can't verl find my model during FSDP training?

This typically occurs when the model isn't properly registered with the FSDP backend. Verify your model is either:

1. A supported HuggingFace model with proper `dtensor_weight_loader` implementation
2. Properly registered using the model extension mechanism in [verl/trainer/fsdp_trainer.py:100-150]()

Check that your model configuration matches the expected format in [verl/models/]().

**Sources**: [verl/trainer/fsdp_trainer.py:100-150](), [verl/models/]()

### How do I troubleshoot Megatron-LM backend setup?

Megatron-LM setup requires specific model implementations. Common issues include:

- Missing model registration in the Megatron model registry
- Incorrect tensor parallel/pipeline parallel configuration
- Checkpoint format mismatches

Verify your model follows the pattern in [verl/trainer/ppo/megatron_ppo_trainer.py:200-250]() and that checkpoints are properly formatted for Megatron consumption.

**Sources**: [verl/trainer/ppo/megatron_ppo_trainer.py:200-250]()

## Configuration and Backend Selection

### How do I choose between FSDP and Megatron-LM for training?

The choice depends on your scale and requirements:

```mermaid
graph TB
    CHOICE["Backend Selection Decision"]
    
    FSDP["FSDP Backend<br/>fsdp_trainer.yaml"]
    MEGATRON["Megatron Backend<br/>megatron_trainer.yaml"]
    
    RESEARCH["Research/Prototyping<br/>• Single node<br/>• PyTorch native<br/>• Easy debugging"]
    PRODUCTION["Production Scale<br/>• Multi-node clusters<br/>• 3D parallelism<br/>• Memory efficient"]
    
    CHOICE --> FSDP
    CHOICE --> MEGATRON
    FSDP --> RESEARCH
    MEGATRON --> PRODUCTION
```

Use FSDP ([examples/ppo_trainer.yaml:1-50]()) for research and development. Use Megatron-LM for production-scale training with models >70B parameters.

**Sources**: [examples/ppo_trainer.yaml:1-50](), [examples/megatron_trainer.yaml:1-50]()

### Which inference backend should I use for rollout generation?

Backend selection depends on throughput requirements and model compatibility:

| Backend | Best For | Configuration Key | Performance Features |
|---------|----------|-------------------|---------------------|
| vLLM | High throughput production | `rollout_cls: "vllm"` | CUDA graphs, PagedAttention |
| TGI | HuggingFace compatibility | `rollout_cls: "tgi"` | Native HF integration |
| SGLang | Advanced scheduling | `rollout_cls: "sglang"` | Coming soon |

Configure in your trainer YAML using the `rollout_cls` parameter. vLLM is recommended for most use cases due to its optimization features in [verl/worker/rollout/vllm_rollout.py:100-200]().

**Sources**: [verl/worker/rollout/vllm_rollout.py:100-200](), [verl/worker/rollout/tgi_rollout.py:50-100]()

## Ray and Distributed Computing

### How to add breakpoint for debugging with distributed Ray?

Please checkout the official debugging guide from Ray: https://docs.ray.io/en/latest/ray-observability/ray-distributed-debugger.html

For verl-specific debugging, you can also use Ray's dashboard to monitor worker status and resource utilization. Access it at `http://localhost:8265` when Ray is running.

**Sources**: [docs/faq/faq.rst:7-10]()

### How to run multi-node post-training with Ray?

You can start a ray cluster and submit a ray job, following the official guide from Ray: https://docs.ray.io/en/latest/ray-core/starting-ray.html

If your cluster is managed by Slurm, please refer to the guide for deploying Ray on Slurm: https://docs.ray.io/en/latest/cluster/vms/user-guides/community/slurm.html

**Sources**: [docs/faq/faq.rst:16-21]()

### Why are my Ray workers running out of GPU memory?

This is usually caused by improper resource allocation in the `RayResourcePool`. Common solutions:

1. **Check GPU allocation**: Verify your worker configuration in [verl/utils/ray_utils.py:50-100]()
2. **Adjust batch sizes**: Reduce `rollout_batch_size` and `train_batch_size` in your config
3. **Enable memory optimization**: Use sequence packing and flash attention features

```yaml
# Example configuration for memory optimization
rollout_batch_size: 64
train_batch_size: 8
rollout:
  enable_sequence_packing: true
  use_flash_attention: true
```

**Sources**: [verl/utils/ray_utils.py:50-100]()

### How do I handle Ray worker failures during long training runs?

Ray workers can fail due to OOM, hardware issues, or timeouts. Implement robust error handling:

1. **Enable Ray fault tolerance**: Configure Ray with proper retry policies
2. **Use checkpointing**: Regularly save model checkpoints in [verl/trainer/ppo/ray_ppo_trainer.py:300-350]()
3. **Monitor worker health**: Use Ray's health check mechanisms

The `HybridFlow` architecture automatically handles worker restarts through the resource pool management system.

**Sources**: [verl/trainer/ppo/ray_ppo_trainer.py:300-350]()

## Training Issues

### My PPO training is unstable with high loss spikes

PPO training instability often stems from:

1. **Learning rate too high**: Reduce `actor_lr` and `critic_lr` in your configuration
2. **KL divergence issues**: Adjust `kl_coeff` and `clip_range` parameters
3. **Reward scale problems**: Check your reward function implementation

```mermaid
graph TB
    INSTABILITY["PPO Training Instability"]
    
    SYMPTOMS["Symptoms<br/>• Loss spikes<br/>• Policy collapse<br/>• Reward hacking"]
    
    CAUSES["Common Causes"]
    LR["Learning Rate<br/>actor_lr, critic_lr"]
    KL["KL Divergence<br/>kl_coeff, clip_range"]
    REWARD["Reward Scale<br/>compute_score_fn"]
    
    SOLUTIONS["Solutions"]
    TUNE_LR["Reduce Learning Rates<br/>actor_lr: 1e-6<br/>critic_lr: 1e-5"]
    TUNE_KL["Adjust KL Parameters<br/>kl_coeff: 0.05<br/>clip_range: 0.2"]
    NORM_REWARD["Normalize Rewards<br/>Whitening/Scaling"]
    
    INSTABILITY --> SYMPTOMS
    INSTABILITY --> CAUSES
    CAUSES --> LR
    CAUSES --> KL
    CAUSES --> REWARD
    
    CAUSES --> SOLUTIONS
    SOLUTIONS --> TUNE_LR
    SOLUTIONS --> TUNE_KL
    SOLUTIONS --> NORM_REWARD
```

Monitor these metrics in your training logs and adjust accordingly. The reward manager implementation is in [verl/trainer/ppo/ray_ppo_trainer.py:400-500]().

**Sources**: [verl/trainer/ppo/ray_ppo_trainer.py:400-500]()

### How do I handle OOM errors during FSDP training?

FSDP out-of-memory errors typically require:

1. **Enable CPU offloading**: Set `cpu_offload: true` in FSDP config
2. **Reduce microbatch size**: Adjust gradient accumulation instead of batch size
3. **Use activation checkpointing**: Enable in your model configuration

Check the FSDP trainer implementation in [verl/trainer/fsdp_trainer.py:200-300]() for memory optimization options.

**Sources**: [verl/trainer/fsdp_trainer.py:200-300]()

## Data Pipeline and Rewards

### How do I implement custom reward functions?

Custom reward functions should follow the pattern in [verl/trainer/ppo/reward_manager.py:50-100]():

```python
def compute_score_fn(responses, prompts):
    """Custom reward computation logic"""
    scores = []
    for response in responses:
        # Your custom logic here
        score = custom_evaluation(response)
        scores.append(score)
    return scores
```

Register your function using the `make_reward_manager` factory pattern.

**Sources**: [verl/trainer/ppo/reward_manager.py:50-100]()

### Why is my dataset loading slowly?

Slow dataset loading is often due to:

1. **File format**: Use Parquet format instead of JSON for large datasets
2. **Preprocessing**: Ensure data is properly preprocessed using [examples/data_preprocess/]() scripts  
3. **Ray dataset optimization**: Enable dataset caching and proper sharding

The data loading implementation is in [verl/trainer/ppo/ray_ppo_trainer.py:150-200]().

**Sources**: [examples/data_preprocess/](), [verl/trainer/ppo/ray_ppo_trainer.py:150-200]()

### How do I handle variable-length sequences efficiently?

Use sequence packing to improve training efficiency:

1. **Enable sequence packing**: Set `enable_sequence_packing: true` in your rollout config
2. **Adjust padding strategy**: Configure appropriate padding tokens
3. **Optimize batch construction**: Use dynamic batching based on sequence length

The sequence packing implementation is in [verl/worker/rollout/vllm_rollout.py:250-300]().

**Sources**: [verl/worker/rollout/vllm_rollout.py:250-300]()

## Performance Optimization

### How can I maximize GPU utilization during training?

GPU utilization optimization involves several strategies:

```mermaid
graph TB
    OPTIMIZATION["GPU Utilization Optimization"]
    
    COMPUTE["Compute Optimization"]
    MEMORY["Memory Optimization"]  
    PARALLEL["Parallelization"]
    
    FLASH["Flash Attention<br/>use_flash_attention"]
    LIGER["Liger Kernel<br/>fused operations"]
    COMPILE["torch.compile<br/>graph optimization"]
    
    PACK["Sequence Packing<br/>enable_sequence_packing"]
    OFFLOAD["CPU Offload<br/>cpu_offload"]
    GRADIENT["Gradient Checkpointing<br/>activation checkpointing"]
    
    TP["Tensor Parallel<br/>tp_size"]
    PP["Pipeline Parallel<br/>pp_size"]
    DP["Data Parallel<br/>dp_size"]
    
    OPTIMIZATION --> COMPUTE
    OPTIMIZATION --> MEMORY
    OPTIMIZATION --> PARALLEL
    
    COMPUTE --> FLASH
    COMPUTE --> LIGER  
    COMPUTE --> COMPILE
    
    MEMORY --> PACK
    MEMORY --> OFFLOAD
    MEMORY --> GRADIENT
    
    PARALLEL --> TP
    PARALLEL --> PP
    PARALLEL --> DP
```

Enable these optimizations in your configuration file. Monitor GPU memory usage and throughput to find the optimal balance.

**Sources**: [verl/trainer/fsdp_trainer.py:400-500](), [verl/trainer/ppo/megatron_ppo_trainer.py:350-400]()

### What causes slow rollout generation and how to fix it?

Slow rollout generation typically stems from:

1. **Backend selection**: Use vLLM for high-throughput generation
2. **Batch size tuning**: Increase `rollout_batch_size` within memory limits
3. **CUDA graphs**: Enable CUDA graph optimization in vLLM
4. **Sleep mode**: Use vLLM's sleep mode to reduce initialization overhead

The vLLM rollout worker optimizations are implemented in [verl/worker/rollout/vllm_rollout.py:300-400]().

**Sources**: [verl/worker/rollout/vllm_rollout.py:300-400]()

## Model Integration

### How do I add support for a new model architecture?

Adding new model support requires implementing the appropriate interfaces:

For FSDP backend:
1. Implement `dtensor_weight_loader` in [verl/models/]()
2. Add model configuration mapping
3. Test with your specific model architecture

For Megatron backend:
1. Register model in Megatron model registry
2. Implement proper checkpoint conversion
3. Ensure 3D parallelism compatibility

**Sources**: [verl/models/]()

### Why does model weight synchronization fail between backends?

The `3D-HybridEngine` handles weight synchronization between training and inference backends. Failures usually indicate:

1. **Incompatible model formats**: Ensure proper weight conversion
2. **Shape mismatches**: Verify tensor parallel configurations match
3. **Missing weight mappings**: Check model registration completeness

The synchronization logic is implemented in [verl/trainer/ppo/ray_ppo_trainer.py:500-600]().

**Sources**: [verl/trainer/ppo/ray_ppo_trainer.py:500-600]()

## Debugging and Monitoring

### How do I monitor training progress and detect issues early?

Use comprehensive logging and monitoring:

1. **Training metrics**: Monitor loss curves, KL divergence, and reward trends
2. **Resource utilization**: Track GPU memory, CPU usage, and network I/O  
3. **Ray dashboard**: Monitor worker status and task distribution
4. **Custom callbacks**: Implement validation callbacks for early stopping

The logging infrastructure is built into [verl/trainer/ppo/ray_ppo_trainer.py:50-100]().

**Sources**: [verl/trainer/ppo/ray_ppo_trainer.py:50-100]()

### What are the most common configuration mistakes?

Common configuration errors include:

| Error Type | Symptoms | Solution |
|------------|----------|----------|
| Resource over-allocation | OOM crashes | Reduce batch sizes, check GPU memory |
| Backend mismatch | Model loading failures | Verify model compatibility |
| Learning rate issues | Training instability | Start with smaller learning rates |
| Reward scale problems | Policy collapse | Normalize reward signals |

Always validate your configuration against working examples in [examples/]().

**Sources**: [examples/]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [AgentGym-RL/.gitignore](AgentGym-RL/.gitignore)
- [AgentGym-RL/Notice.txt](AgentGym-RL/Notice.txt)
- [AgentGym-RL/VERL_LICENSE](AgentGym-RL/VERL_LICENSE)

</details>



This document provides an overview of the AgentGym-RL repository structure, licensing information, and development infrastructure. It covers the organization of directories, key files, and conventions used throughout the codebase.

For information about the core verl framework architecture, see [Core Architecture](#3). For installation and setup procedures, see [Installation](#2.1).

## Repository Overview

The AgentGym-RL repository is organized as a comprehensive framework containing the verl system for reinforcement learning training of large language models, along with supporting examples, documentation, and tooling.

```mermaid
graph TB
    subgraph "AgentGym-RL Repository"
        ROOT["/"]
        
        subgraph "Core Framework"
            VERL["verl/"]
            VERL_SRC["verl/src/"]
            TRAINERS["verl/trainers/"]
            WORKERS["verl/workers/"]
            BACKENDS["verl/backends/"]
        end
        
        subgraph "Submodules"
            AGENTGYM["AgentGym/"]
        end
        
        subgraph "Examples & Documentation"
            EXAMPLES["examples/"]
            CONFIGS["configs/"]
            SCRIPTS["scripts/"]
        end
        
        subgraph "Development Infrastructure"
            GITIGNORE[".gitignore"]
            GITMODULES[".gitmodules"]
            LICENSE["VERL_LICENSE"]
            NOTICE["Notice.txt"]
        end
    end
    
    ROOT --> VERL
    ROOT --> AGENTGYM
    ROOT --> EXAMPLES
    ROOT --> CONFIGS
    ROOT --> SCRIPTS
    ROOT --> GITIGNORE
    ROOT --> GITMODULES
    ROOT --> LICENSE
    ROOT --> NOTICE
    
    VERL --> VERL_SRC
    VERL --> TRAINERS
    VERL --> WORKERS
    VERL --> BACKENDS
```

**Repository Structure Diagram**

Sources: [.gitmodules:1-4](), [AgentGym-RL/.gitignore:1-116]()

## Core Directory Organization

The repository follows a modular structure with clear separation of concerns between framework code, examples, and infrastructure:

| Directory | Purpose | Key Components |
|-----------|---------|----------------|
| `verl/` | Core framework implementation | Trainers, workers, backends, algorithms |
| `AgentGym/` | Submodule for agent environments | External dependency via git submodule |
| `examples/` | Sample implementations and tutorials | PPO training examples, data preprocessing |
| `configs/` | Configuration files | YAML configurations for different training setups |
| `scripts/` | Utility and automation scripts | Setup, deployment, and maintenance tools |

### Submodule Integration

The repository integrates with the AgentGym project as a submodule, providing access to agent environments and benchmarks:

```mermaid
graph LR
    subgraph "AgentGym-RL Main Repository"
        MAIN_REPO["AgentGym-RL"]
        VERL_CODE["verl framework"]
        EXAMPLES_CODE["examples/"]
    end
    
    subgraph "External Submodule"
        AGENTGYM_SUB["AgentGym submodule"]
        AGENTGYM_REMOTE["github.com/WooooDyy/AgentGym"]
    end
    
    MAIN_REPO --> AGENTGYM_SUB
    AGENTGYM_SUB --> AGENTGYM_REMOTE
    VERL_CODE --> AGENTGYM_SUB
    EXAMPLES_CODE --> AGENTGYM_SUB
```

**Submodule Integration Architecture**

Sources: [.gitmodules:1-4]()

## Licensing and Copyright

The project uses a dual licensing structure with clear attribution requirements:

### Primary License

The verl framework is licensed under the Apache License 2.0, providing broad permissions for use, modification, and distribution:

- **License Type**: Apache License 2.0
- **License File**: [VERL_LICENSE:1-203]()
- **Copyright Holder**: Bytedance Ltd. and/or its affiliates
- **Copyright Period**: 2023-2024

### Key License Terms

| Permission | Restriction | Requirement |
|------------|-------------|-------------|
| Commercial use | No trademark use | Include license copy |
| Modification | Patent litigation clause | State changes |
| Distribution | No warranty | Include attribution notices |
| Private use | | Retain copyright notices |

### Copyright Attribution

The repository includes a separate notice file specifying the copyright holder:

```
Copyright 2023-2024 Bytedance Ltd. and/or its affiliates
```

Sources: [VERL_LICENSE:1-203](), [Notice.txt:1]()

## Development Infrastructure

The repository includes comprehensive development tooling and conventions to maintain code quality and facilitate collaboration.

### Git Configuration

```mermaid
graph TB
    subgraph "Git Infrastructure"
        GITIGNORE[".gitignore"]
        GITMODULES[".gitmodules"]
        
        subgraph "Ignored Patterns"
            MODEL_FILES["*.pt, *.ckpt"]
            OUTPUTS["outputs/, checkpoints/"]
            BUILD_ARTIFACTS["_build/, dist/"]
            PYTHON_CACHE["__pycache__/"]
            IDE_FILES[".vscode, .idea/"]
        end
        
        subgraph "Submodule Config"
            AGENTGYM_CONFIG["AgentGym -> WooooDyy/AgentGym"]
        end
    end
    
    GITIGNORE --> MODEL_FILES
    GITIGNORE --> OUTPUTS
    GITIGNORE --> BUILD_ARTIFACTS
    GITIGNORE --> PYTHON_CACHE
    GITIGNORE --> IDE_FILES
    
    GITMODULES --> AGENTGYM_CONFIG
```

**Git Infrastructure Configuration**

### File Exclusion Patterns

The `.gitignore` configuration excludes several categories of files to maintain repository cleanliness:

| Category | Patterns | Purpose |
|----------|----------|---------|
| **Model Files** | `*.pt`, `*.ckpt`, `*.tar.gz` | Large model checkpoints |
| **Build Artifacts** | `_build/`, `dist/`, `build/` | Generated build outputs |
| **Runtime Data** | `outputs/`, `checkpoints/`, `wandb/` | Training outputs and logs |
| **Python Cache** | `__pycache__/`, `*.pyc` | Compiled Python files |
| **Development** | `.vscode`, `.idea/`, `*.swp` | IDE and editor files |
| **Dataset Storage** | `dataset/*` | Large dataset files |

### Development Environment Support

The infrastructure supports multiple development environments and tools:

- **IDEs**: VSCode (`.vscode`), PyCharm (`.idea/`)
- **Version Control**: Git with submodule support
- **Documentation**: Sphinx documentation building (`docs/_build/`)
- **Testing**: Coverage reports and test artifacts
- **Environment Management**: Virtual environment support (`venv/`, `ENV/`)

Sources: [AgentGym-RL/.gitignore:1-116]()

## File Organization Conventions

The codebase follows consistent naming and organization conventions that facilitate navigation and maintenance:

### Naming Patterns

| Component Type | Convention | Example |
|---------------|------------|---------|
| **Configuration Files** | `*.yaml`, snake_case | `ppo_trainer.yaml` |
| **Python Modules** | snake_case directories | `verl/trainers/` |
| **Example Scripts** | descriptive names | `main_ppo.py` |
| **Data Processing** | prefix indication | `data_preprocess/` |

### Directory Hierarchy Principles

1. **Separation of Concerns**: Core framework, examples, and tooling are isolated
2. **Modular Organization**: Each major component has its own directory
3. **Resource Isolation**: Large files (models, datasets) are excluded from version control
4. **Platform Independence**: Cross-platform file handling and path conventions

The project structure enables efficient development workflows while maintaining clear boundaries between different functional areas of the codebase.

Sources: [AgentGym-RL/.gitignore:15](), [AgentGym-RL/.gitignore:76](), [AgentGym-RL/.gitignore:8]()

---

# Page: Documentation Infrastructure

# Documentation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/.readthedocs.yaml](AgentGym-RL/.readthedocs.yaml)
- [AgentGym-RL/docs/Makefile](AgentGym-RL/docs/Makefile)
- [AgentGym-RL/docs/README.md](AgentGym-RL/docs/README.md)
- [AgentGym-RL/docs/conf.py](AgentGym-RL/docs/conf.py)
- [AgentGym-RL/docs/requirements-docs.txt](AgentGym-RL/docs/requirements-docs.txt)

</details>



This page covers the technical infrastructure used to build and deploy the verl framework documentation. It includes the Sphinx-based documentation system, local development workflow, Read the Docs deployment configuration, and dependency management.

For information about the overall project structure, see [Project Structure](#10.2). For troubleshooting documentation build issues, see [FAQ](#10.1).

## Documentation System Architecture

The documentation infrastructure uses Sphinx as the primary documentation generator with Read the Docs for automated deployment. The system supports both reStructuredText and Markdown formats.

```mermaid
graph TB
    subgraph "Source Files"
        MD["Markdown Files<br/>(.md)"]
        RST["reStructuredText Files<br/>(.rst)"] 
        CONF["docs/conf.py<br/>Sphinx Configuration"]
    end
    
    subgraph "Build System"
        SPHINX["sphinx-build<br/>Documentation Generator"]
        MAKEFILE["docs/Makefile<br/>Build Automation"]
        DEPS["docs/requirements-docs.txt<br/>Python Dependencies"]
    end
    
    subgraph "Extensions & Themes"
        RECOMMONMARK["recommonmark<br/>Markdown Parser"]
        RTD_THEME["sphinx_rtd_theme<br/>Read the Docs Theme"]
        MARKDOWN_TABLES["sphinx-markdown-tables<br/>Table Support"]
        AUTOSECTION["sphinx.ext.autosectionlabel<br/>Auto Labels"]
    end
    
    subgraph "Output & Deployment"
        BUILD_DIR["_build/html/<br/>Generated Documentation"]
        RTD_CONFIG[".readthedocs.yaml<br/>Deployment Configuration"]
        RTD_HOSTING["Read the Docs<br/>Public Hosting"]
    end
    
    MD --> SPHINX
    RST --> SPHINX
    CONF --> SPHINX
    MAKEFILE --> SPHINX
    DEPS --> RECOMMONMARK
    DEPS --> RTD_THEME
    DEPS --> MARKDOWN_TABLES
    
    RECOMMONMARK --> SPHINX
    RTD_THEME --> SPHINX
    MARKDOWN_TABLES --> SPHINX
    AUTOSECTION --> SPHINX
    
    SPHINX --> BUILD_DIR
    RTD_CONFIG --> RTD_HOSTING
    BUILD_DIR --> RTD_HOSTING
```

**Documentation Build Pipeline**

Sources: [docs/conf.py:15-81](), [docs/Makefile:1-21](), [docs/requirements-docs.txt:1-9](), [.readthedocs.yaml:1-16]()

## Local Development Workflow

The documentation can be built and tested locally using the provided Makefile and development server setup.

```mermaid
graph LR
    subgraph "Development Commands"
        INSTALL["pip install -r<br/>requirements-docs.txt"]
        CLEAN["make clean"]
        BUILD["make html"]
        SERVE["python -m http.server<br/>-d _build/html/"]
    end
    
    subgraph "File Monitoring"
        SOURCE_CHANGE["Source File Changes<br/>.md, .rst files"]
        CONF_CHANGE["Configuration Changes<br/>docs/conf.py"]
    end
    
    subgraph "Output Verification"
        LOCAL_SERVER["localhost:8000<br/>Local Preview"]
        BROWSER["Browser Testing"]
    end
    
    INSTALL --> BUILD
    CLEAN --> BUILD
    SOURCE_CHANGE --> BUILD
    CONF_CHANGE --> BUILD
    BUILD --> SERVE
    SERVE --> LOCAL_SERVER
    LOCAL_SERVER --> BROWSER
```

**Local Documentation Development Process**

### Build Commands

The primary build commands are defined in [docs/Makefile:7-20]():

| Command | Purpose | Description |
|---------|---------|-------------|
| `make clean` | Cleanup | Removes `_build` directory contents |
| `make html` | Build | Generates HTML documentation |
| `make help` | Reference | Shows available build targets |

### Development Server

Local preview is available through Python's built-in HTTP server as documented in [docs/README.md:14-19]():

```bash
python -m http.server -d _build/html/
```

Sources: [docs/README.md:1-19](), [docs/Makefile:1-21]()

## Sphinx Configuration

The Sphinx configuration defines project metadata, extensions, and build settings through [docs/conf.py]().

```mermaid
graph TB
    subgraph "Project Metadata"
        PROJECT["project = 'verl'"]
        COPYRIGHT["copyright = '2024 ByteDance<br/>Seed Foundation MLSys Team'"]
        AUTHOR["author = 'Guangming Sheng,<br/>Chi Zhang, Yanghua Peng,<br/>Haibin Lin'"]
    end
    
    subgraph "Core Configuration"
        MASTER["master_doc = 'index'"]
        LANGUAGE["language = 'en'"]
        SOURCE_SUFFIX["source_suffix = ['.rst', 'rest', '.md']"]
    end
    
    subgraph "Extensions Configuration"
        RECOMMONMARK_EXT["'recommonmark'<br/>Markdown Support"]
        AUTOSECTION_EXT["'sphinx.ext.autosectionlabel'<br/>Automatic Section Labels"]
    end
    
    subgraph "HTML Theme Settings"
        HTML_THEME["html_theme = 'sphinx_rtd_theme'"]
        STATIC_PATH["html_static_path = ['_static']"]
        TEMPLATES_PATH["templates_path = ['_templates']"]
    end
    
    subgraph "Build Exclusions"
        EXCLUDE["exclude_patterns = ['_build',<br/>'Thumbs.db', '.DS_Store']"]
    end
    
    PROJECT --> MASTER
    COPYRIGHT --> LANGUAGE  
    AUTHOR --> SOURCE_SUFFIX
    
    RECOMMONMARK_EXT --> HTML_THEME
    AUTOSECTION_EXT --> STATIC_PATH
    
    STATIC_PATH --> EXCLUDE
    TEMPLATES_PATH --> EXCLUDE
```

**Sphinx Configuration Structure**

### Key Configuration Sections

| Section | File Location | Purpose |
|---------|---------------|---------|
| Project Information | [docs/conf.py:34-37]() | Defines project name, copyright, and authors |
| Extensions | [docs/conf.py:47-49]() | Enables Sphinx extensions for enhanced functionality |
| Source Processing | [docs/conf.py:53]() | Configures supported file formats |
| HTML Output | [docs/conf.py:76-81]() | Sets theme and static file paths |

Sources: [docs/conf.py:1-81]()

## Read the Docs Integration

The documentation is automatically deployed through Read the Docs using configuration specified in [.readthedocs.yaml]().

```mermaid
graph TB
    subgraph "Read the Docs Configuration"
        VERSION["version: 2<br/>Config Format"]
        OS["os: ubuntu-22.04<br/>Build Environment"]
        PYTHON["python: '3.8'<br/>Python Version"]
    end
    
    subgraph "Build Specification"
        SPHINX_CONFIG["configuration: docs/conf.py<br/>Sphinx Entry Point"]
        REQUIREMENTS["requirements: docs/requirements-docs.txt<br/>Python Dependencies"]
    end
    
    subgraph "Automated Process"
        GIT_TRIGGER["Git Push Trigger"]
        RTD_BUILD["Read the Docs Builder"]
        DEPLOYMENT["Public Documentation<br/>Hosting"]
    end
    
    VERSION --> OS
    OS --> PYTHON
    PYTHON --> SPHINX_CONFIG
    SPHINX_CONFIG --> REQUIREMENTS
    
    GIT_TRIGGER --> RTD_BUILD
    REQUIREMENTS --> RTD_BUILD
    RTD_BUILD --> DEPLOYMENT
```

**Read the Docs Deployment Pipeline**

### Configuration Parameters

The [.readthedocs.yaml:1-16]() file specifies:

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `version` | `2` | Read the Docs configuration format version |
| `build.os` | `ubuntu-22.04` | Build environment operating system |
| `build.tools.python` | `"3.8"` | Python version for build process |
| `sphinx.configuration` | `docs/conf.py` | Path to Sphinx configuration file |
| `python.install.requirements` | `docs/requirements-docs.txt` | Python dependencies file |

Sources: [.readthedocs.yaml:1-16]()

## Documentation Dependencies

The documentation build system requires specific Python packages defined in [docs/requirements-docs.txt]().

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `recommonmark` | Latest | Markdown parsing for Sphinx |
| `sphinx-markdown-tables` | Latest | Enhanced table support in Markdown |
| `sphinx-rtd-theme` | Latest | Read the Docs HTML theme |

### Dependency Categories

```mermaid
graph LR
    subgraph "Markup Processing"
        RECOMMONMARK["recommonmark<br/>CommonMark Parser"]
        TABLES["sphinx-markdown-tables<br/>Table Extensions"]
    end
    
    subgraph "Theming"
        RTD_THEME["sphinx-rtd-theme<br/>Visual Theme"]
    end
    
    subgraph "Sphinx Core"
        SPHINX["sphinx<br/>(Implicit Dependency)"]
    end
    
    RECOMMONMARK --> SPHINX
    TABLES --> SPHINX
    RTD_THEME --> SPHINX
```

**Documentation Dependency Graph**

The dependencies enable:
- **Markdown Support**: `recommonmark` provides CommonMark specification compliance
- **Table Rendering**: `sphinx-markdown-tables` adds enhanced table formatting
- **Theme Integration**: `sphinx-rtd-theme` provides the standard Read the Docs appearance

Sources: [docs/requirements-docs.txt:1-9]()

## Build Output Structure

The Sphinx build process generates documentation in the `_build` directory with the following structure:

| Directory/File | Purpose |
|----------------|---------|
| `_build/html/` | Generated HTML documentation |
| `_build/html/index.html` | Main documentation entry point |
| `_build/doctrees/` | Sphinx internal doctree cache |

The `_build` directory is excluded from version control and should be regenerated for each deployment.

Sources: [docs/Makefile:9](), [docs/conf.py:68]()