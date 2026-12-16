<!-- source: DeepWiki mcp.deepwiki.com · repo WooooDyy/AgentGym-RL · page 1 Overview · fetched 2026-11-22 -->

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

