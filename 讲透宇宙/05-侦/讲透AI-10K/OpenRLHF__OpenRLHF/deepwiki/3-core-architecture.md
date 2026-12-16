<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRLHF/OpenRLHF · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [openrlhf/datasets/__init__.py](openrlhf/datasets/__init__.py)
- [openrlhf/models/__init__.py](openrlhf/models/__init__.py)
- [openrlhf/models/actor.py](openrlhf/models/actor.py)
- [openrlhf/models/model.py](openrlhf/models/model.py)
- [openrlhf/models/utils.py](openrlhf/models/utils.py)
- [openrlhf/trainer/__init__.py](openrlhf/trainer/__init__.py)
- [openrlhf/trainer/ppo_utils/__init__.py](openrlhf/trainer/ppo_utils/__init__.py)
- [openrlhf/trainer/ray/__init__.py](openrlhf/trainer/ray/__init__.py)
- [tests/test_kl_estimator_gradient.py](tests/test_kl_estimator_gradient.py)

</details>



This page explains the foundational components and design patterns that underpin OpenRLHF's training system. It covers the core abstractions (`Actor`, `RewardModel`, `CriticModel`, `SFTTrainer`, `DeepspeedStrategy`, and `AgentExecutorBase`), their relationships, and the modular layered design separating concerns across models, trainers, infrastructure, and agent execution. For detailed information about specific training methods, see [Training Methods](#5). For PPO-specific distributed architecture, see [PPO Training System](#4).

Sources: [README.md:31-33](), [openrlhf/models/actor.py:54-162](), [openrlhf/models/model.py:21-162]()

## Architectural Overview

OpenRLHF follows a layered architecture that separates concerns across five primary dimensions. The framework is built on a **Ray + vLLM distributed architecture** combined with a **unified agent-based design paradigm** [README.md:31-33]().

### Diagram: Layered Architecture Bridge (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph "ApplicationLayer"
        CLI_SFT["openrlhf.cli.train_sft"]
        CLI_RM["openrlhf.cli.train_rm"]
        CLI_DPO["openrlhf.cli.train_dpo"]
        CLI_PPO["openrlhf.cli.train_ppo_ray"]
    end
    
    subgraph "TrainingOrchestrationLayer"
        SFTTrainer["openrlhf.trainer.sft_trainer.SFTTrainer"]
        RMTrainer["openrlhf.trainer.rm_trainer.RewardModelTrainer"]
        DPOTrainer["openrlhf.trainer.dpo_trainer.DPOTrainer"]
        PPOTrainer["openrlhf.trainer.ppo_trainer.PPOTrainer"]
    end
    
    subgraph "ModelLayer"
        ActorMod["openrlhf.models.actor.Actor"]
        RewardMod["openrlhf.models.model.get_llm_for_sequence_regression"]
    end
    
    subgraph "InfrastructureLayer"
        Strategy["openrlhf.utils.deepspeed.deepspeed.DeepspeedStrategy"]
        DS["deepspeed.initialize"]
    end
    
    subgraph "DataLayer"
        SFTDataset["openrlhf.datasets.sft_dataset.SFTDataset"]
        RewardDataset["openrlhf.datasets.reward_dataset.RewardDataset"]
        PromptDataset["openrlhf.datasets.prompts_dataset.PromptDataset"]
    end
    
    CLI_SFT --> SFTTrainer
    CLI_RM --> RMTrainer
    CLI_DPO --> DPOTrainer
    CLI_PPO --> PPOTrainer
    
    SFTTrainer --> ActorMod
    RMTrainer --> RewardMod
    DPOTrainer --> ActorMod
    PPOTrainer --> ActorMod
    
    SFTTrainer --> Strategy
    RMTrainer --> Strategy
    DPOTrainer --> Strategy
    PPOTrainer --> Strategy
    
    Strategy --> DS
    
    SFTTrainer --> SFTDataset
    RMTrainer --> RewardDataset
    PPOTrainer --> PromptDataset
```

Sources: [openrlhf/models/actor.py:54-162](), [openrlhf/models/model.py:21-162](), [openrlhf/datasets/__init__.py:1-5]()

The architecture enforces clear separation of responsibilities across the stack:

| Layer | Responsibility | Key Code Entities |
|-------|----------------|-------------------|
| **Application** | CLI parsing, argument configuration | CLI modules in `openrlhf.cli` |
| **Training Orchestration** | Training loops, checkpointing, logging | `SFTTrainer`, `RewardModelTrainer`, `DPOTrainer`, `PPOTrainer` |
| **Model** | Neural network architectures, forward passes | `Actor`, `get_llm_for_sequence_regression` [openrlhf/models/__init__.py:1-25]() |
| **Infrastructure** | Distributed training, optimization | `DeepspeedStrategy`, DeepSpeed, PEFT, Ray, vLLM [openrlhf/utils/deepspeed/deepspeed.py:37-81]() |
| **Data** | Dataset loading, preprocessing, batching | `SFTDataset`, `RewardDataset`, `PromptDataset` [openrlhf/datasets/__init__.py:1-5]() |

Sources: [openrlhf/models/__init__.py:1-25](), [openrlhf/datasets/__init__.py:1-5]()

---

## Core Component Types

### 3.1. Model Components

OpenRLHF defines three primary model wrappers (`Actor`, `RewardModel`, and `CriticModel`), all built on top of HuggingFace Transformers [openrlhf/models/__init__.py:1-25](). These models are managed as Ray actors in distributed PPO scenarios to enable massive scaling [README.md:87-89]().

### Diagram: Model Classes and Factories

```mermaid
graph TB
    subgraph "BaseTransformers"
        AutoCLM["transformers.AutoModelForCausalLM"]
        AutoVLM["transformers.AutoModelForImageTextToText"]
        AutoBase["transformers.AutoModel"]
    end
    
    subgraph "OpenRLHFModels"
        ActorClass["openrlhf.models.actor.Actor"]
        RewardFactory["openrlhf.models.model.get_llm_for_sequence_regression"]
    end
    
    subgraph "ModelAttributes"
        ActorModel["self.model = model_class"]
        RewardHead["self.score = nn.Linear(hidden_size, 1)"]
    end
    
    AutoCLM --> ActorClass
    AutoVLM --> ActorClass
    AutoBase --> RewardFactory
    
    ActorClass --> ActorModel
    RewardFactory --> RewardHead
```

Sources: [openrlhf/models/actor.py:54-162](), [openrlhf/models/model.py:21-162]()

- **Actor**: Wraps `AutoModelForCausalLM` or `AutoModelForImageTextToText` [openrlhf/models/actor.py:136-143](), computing token log probabilities and supporting LoRA, 4-bit quantization, and Liger Kernel integrations [openrlhf/models/actor.py:115-139]().
- **Reward Model & Critic Model**: Built via `get_llm_for_sequence_regression(model_type="reward"|"critic")` [openrlhf/models/model.py:65-82]() to output scalar values for reward ranking or value function estimation.

For detailed configuration options, initialization, and forward pass implementations, see [Model Components](#3.1).

Sources: [openrlhf/models/actor.py:54-162](), [openrlhf/models/model.py:21-162]()

---

### 3.2. Training Framework Components

All trainers (`SFTTrainer`, `RewardModelTrainer`, `DPOTrainer`, and PPO trainers) adhere to a shared lifecycle pattern managed by strategy instances, orchestrating forward/backward passes, evaluation loops, and state checkpoints.

Trainers coordinate gradient accumulation, dataset iteration, and optimizer updates. For detailed class definitions, loss orchestration, and lifecycle methods, see [Training Framework Components](#3.2).

Sources: [README.md:43-45]()

---

### 3.3. DeepSpeed Strategy and Distributed Training

Distributed execution is abstracted through the Strategy pattern (primarily `DeepspeedStrategy`). This module handles DeepSpeed ZeRO optimization stages (ZeRO-1, ZeRO-2, ZeRO-3), tensor parallelism, ring attention, and initialization across multi-node Ray clusters [README.md:96-97](), [openrlhf/utils/deepspeed/deepspeed.py:37-81]().

Key mechanisms include automatic detection of ZeRO-3 leaf modules for MoE and hybrid architectures to ensure stable gradient prefetching [openrlhf/models/utils.py:10-46](), and hybrid engine configurations that colocate vLLM inference and training models on shared GPUs [README.md:91-92]().

For a complete walkthrough of distributed initialization and strategies, see [DeepSpeed Strategy and Distributed Training](#3.3).

Sources: [README.md:91-97](), [openrlhf/models/utils.py:10-46]()

---

## 3.4. Agent Execution Paradigm

OpenRLHF implements a unified Agent paradigm via `AgentExecutorBase` to handle both standard RLHF and complex multi-turn interactions through a consistent token-level execution model [README.md:108-114]().

### Diagram: Unified Agent Execution

```mermaid
graph TB
    subgraph "AgentAbstractions"
        AEB["openrlhf.utils.agent.AgentExecutorBase"]
        MTE["openrlhf.utils.agent.MultiTurnAgentExecutor"]
    end
    
    subgraph "ExecutionOutput"
        TRAJ["Consistent Token Trajectories"]
    end
    
    subgraph "Algorithms"
        ALG["PPO, REINFORCE++, GRPO, RLOO"]
    end
    
    AEB --> MTE
    MTE --> TRAJ
    TRAJ --> ALG
```

Sources: [README.md:108-114]()

### Key Design Principles:
- **Token-in-Token-out**: All sampling produces token-level trajectories, avoiding text-mismatch issues between inference engines and training models [README.md:113-114]().
- **Multi-Turn Interaction**: `MultiTurnAgentExecutor` orchestrates the iterative loop between generation engines and environment feedback.

For deeper details on agent classes and execution loops, see [Agent Execution Paradigm](#3.4).

Sources: [README.md:108-114]()

---

## Summary

OpenRLHF's core architecture divides responsibilities into distinct modular layers:
1. **Model Components**: `Actor`, `Critic`, and `Reward` models built on HuggingFace CausalLM and VLM classes [openrlhf/models/__init__.py:1-25]().
2. **Training Framework Components**: Specialized trainers managing loss optimization and training loops.
3. **Infrastructure Strategy**: Distributed execution management via DeepSpeed ZeRO and Ray.
4. **Agent Execution Paradigm**: Unified token-level trajectory generation supporting single-turn and multi-turn workflows.

For detailed exploration of each subsystem, proceed to the child pages:
- [Model Components](#3.1)
- [Training Framework Components](#3.2)
- [DeepSpeed Strategy and Distributed Training](#3.3)
- [Agent Execution Paradigm](#3.4)

Sources: [openrlhf/models/__init__.py:1-25](), [README.md:31-33]()

---

