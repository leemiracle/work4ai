<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRLHF/OpenRLHF · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)
- [version.txt](version.txt)

</details>



## Purpose and Scope

OpenRLHF is a high-performance, production-ready framework for Reinforcement Learning from Human Feedback (RLHF) [README.md:31-33](). This document outlines the framework's core architectural innovations, key components, and design philosophy, specifically focusing on the integration of Ray, vLLM, and DeepSpeed to enable scalable training for models exceeding 70B parameters [README.md:90-93]().

**Sources:** [README.md:31-33](), [README.md:90-93]()

---

## What is OpenRLHF

OpenRLHF is the first high-performance RLHF framework that combines a **Ray + vLLM distributed architecture** with a **unified agent-based design paradigm**. This architecture allows for seamless scaling across multi-node GPU clusters while maintaining a consistent interface for various RL algorithms and interaction modes [README.md:31-33]().

### Core Technology Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Distributed Orchestration** | [Ray](https://github.com/ray-project/ray) | Efficient distributed scheduling; separates Actor, Reward, Reference, and Critic models across GPUs [README.md:90-92](). |
| **Inference Engine** | [vLLM](https://github.com/vllm-project/vllm) | High-throughput sample generation (80% of RLHF time) with Auto Tensor Parallelism (AutoTP) and Pipeline Parallelism (PP) [README.md:94-96](). |
| **Training Backend** | [DeepSpeed](https://github.com/microsoft/DeepSpeed) | Memory-efficient training via ZeRO-3, `deepcompile`, and RingAttention [README.md:97-99](). |
| **Model Interface** | [Transformers](https://github.com/huggingface/transformers) | Native integration for model loading, state management, and fine-tuning [README.md:100-102](). |

### Key Framework Features

*   **Hybrid Engine Scheduling**: All models and vLLM engines can share GPU resources, minimizing idle time and maximizing utilization via colocation strategies [README.md:90-93]().
*   **Unified Agent Paradigm**: Implements a "token-in-token-out" execution model that unifies generation and training, ensuring zero text-level mismatches [README.md:115-117]().
*   **Broad Algorithm Support**: Supports PPO, REINFORCE++, GRPO, and RLOO [README.md:42-42]().
*   **Multimodal & Multi-turn**: Supports Vision-Language Model (VLM) RLHF and multi-turn interactions where images can appear in both prompts and environment feedback [README.md:58-60]().
*   **Clean Architecture**: Refactored based on a "Single Controller" and "Unified Packing Samples" for improved code maintainability and training stability [README.md:66-67]().

**Sources:** [README.md:31-105](), [README.md:42-42](), [README.md:58-60](), [README.md:66-67]()

---

## System Architecture Overview

The following diagram maps the major components in OpenRLHF, associating system names with specific code entities:

### OpenRLHF Component Map
```mermaid
graph TB
    subgraph CLI["CLI Entry Points (openrlhf.cli)"]
        TrainSFT["train_sft.py"]
        TrainRM["train_rm.py"]
        TrainPPO["train_ppo_ray.py"]
        TrainDPO["train_dpo.py"]
    end
    
    subgraph Orchestrators["Trainer Layer (openrlhf.trainer)"]
        SFTTrainer["SFTTrainer"]
        RMTrainer["RewardModelTrainer"]
        PPOTrainer["PPOTrainer"]
        DPOTrainer["DPOTrainer"]
    end
    
    subgraph RayActors["Ray Actor Groups (openrlhf.trainer.ray.launcher)"]
        ActorGroup["RayActorGroup: PolicyModelActor"]
        CriticGroup["RayActorGroup: CriticModelActor"]
        RewardGroup["RayActorGroup: RewardModelActor"]
    end
    
    subgraph VLLMEngine["vLLM Inference (openrlhf.trainer.ray.vllm_engine)"]
        LLMRayActor["LLMRayActor: vllm.LLM"]
        SamplesGen["SamplesGenerator: dispatch_prompts()"]
    end
    
    subgraph Experience["Experience Pipeline"]
        ExpMaker["RemoteExperienceMaker (launcher.py)"]
        AgentExec["AgentExecutorBase (openrlhf.utils.agent)"]
    end
    
    subgraph Training["DeepSpeed Training"]
        Strategy["DeepspeedStrategy (deepspeed_strategy.py)"]
        ActorPPO["ActorPPOTrainer (ppo_utils)"]
    end
    
    subgraph Models["Model Layer (openrlhf.models)"]
        Actor["Actor (actor.py)"]
        RewardModel["get_llm_for_sequence_regression (model.py)"]
    end
    
    TrainSFT --> SFTTrainer
    TrainPPO --> PPOTrainer
    
    PPOTrainer --> SamplesGen
    PPOTrainer --> AgentExec
    SamplesGen --> LLMRayActor
    AgentExec --> ExpMaker
    
    ExpMaker --> ActorGroup
    ExpMaker --> CriticGroup
    
    ActorGroup --> ActorPPO
    Strategy --> ActorPPO
    
    SFTTrainer --> Actor
    ActorPPO --> Actor
    ActorPPO -. "weight sync" .-> LLMRayActor
```

**Core component responsibilities:**

| Component | Module Path | Primary Class/Function | Purpose |
|-----------|-------------|------------------------|---------|
| **PPOTrainer** | `openrlhf.trainer.ppo_trainer` | `PPOTrainer` | Orchestrates distributed RL loop: rollout → experience → training [README.md:151-154](). |
| **AgentExecutorBase** | `openrlhf.utils.agent` | `AgentExecutorBase` | Core interface for unified token-in-token-out execution [README.md:121-125](). |
| **RemoteExperienceMaker** | `openrlhf.trainer.ray.launcher` | `RemoteExperienceMaker` | Handles distributed reward computation and advantage estimation [README.md:138-146](). |
| **LLMRayActor** | `openrlhf.trainer.ray.vllm_engine` | `LLMRayActor` | Manages vLLM engine lifecycle and handles weight updates from the training Actor [README.md:94-96](). |
| **DeepspeedStrategy** | `openrlhf.trainer.deepspeed_strategy` | `DeepspeedStrategy` | Abstraction for DeepSpeed initialization, model saving, and distributed communication [README.md:97-99](). |

**Sources:** [README.md:81-147](), [README.md:151-154]()

---

## Agent-Based Execution Paradigm

OpenRLHF unifies all RLHF training through the `AgentExecutorBase` abstraction. This design ensures consistency across different interaction modes (single-turn vs multi-turn) and algorithms by treating the LLM as an agent interacting with an environment.

### Agent Execution Logic
```mermaid
graph TB
    Base["AgentExecutorBase (openrlhf.utils.agent)"]
    
    subgraph SingleTurn["Single-Turn Execution"]
        Single["SingleTurnExecutor"]
        StandardRLHF["Standard RLHF: --reward_pretrain"]
        CustomReward["Custom Reward: --remote_rm_url"]
    end
    
    subgraph MultiTurn["Multi-Turn Execution"]
        Multi["MultiTurnAgentExecutor"]
        AgentInst["AgentInstanceBase"]
        ExtEnv["User Logic: --agent_func_path"]
    end
    
    subgraph Algorithms["RL Algorithms (Decoupled)"]
        PPO["PPO"]
        REINFORCE["REINFORCE++"]
        GRPO["GRPO"]
        RLOO["RLOO"]
    end
    
    Base --> Single
    Base --> Multi
    
    Single --> StandardRLHF
    Single --> CustomReward
    
    Multi --> AgentInst
    AgentInst --> ExtEnv
    
    StandardRLHF -. "Consistent Token Trajectory" .-> Algorithms
    CustomReward -. "Consistent Token Trajectory" .-> Algorithms
    ExtEnv -. "Consistent Token Trajectory" .-> Algorithms
```

**Key Concepts:**
*   **Token-in-Token-out**: All sampling produces token-level trajectories, eliminating text-level mismatches during training [README.md:115-117]().
*   **Single-Turn**: Standard one-shot generation per prompt, used for typical RLHF tasks [README.md:127-134]().
*   **Multi-Turn**: Enables complex reasoning and interaction with external environments (e.g., OpenAI Agent Server) via `AgentInstanceBase`. This includes support for multi-turn VLM RL [README.md:58-60]().
*   **Unified Interface**: Switching between execution modes is handled via a unified API, allowing one-flag toggling between scenarios [README.md:115-117]().

**Sources:** [README.md:58-60](), [README.md:108-172]()

---

## Training Pipeline Flow

OpenRLHF supports both the traditional three-stage RLHF pipeline and modern direct preference alignment methods. The codebase uses "Unified Packing Samples" to ensure data consistency across the pipeline [README.md:66-67]().

### RLHF Pipeline Stages
```mermaid
graph LR
    subgraph Stage1["Stage 1: SFT"]
        SFTTrainer["SFTTrainer (sft_trainer.py)"]
        SFTModel["Actor Model"]
    end
    
    subgraph Stage2["Stage 2: RM Training"]
        RMTrainer["RewardModelTrainer (rm_trainer.py)"]
        RMModel["Reward Model"]
    end
    
    subgraph Stage3["Stage 3: RL Training"]
        PPOTrainer["PPOTrainer (ppo_trainer.py)"]
        RLHFModel["Aligned Actor"]
    end
    
    SFTModel --> RMTrainer
    SFTModel --> PPOTrainer
    RMModel --> PPOTrainer
    PPOTrainer --> RLHFModel
```

**Pipeline Components:**
1.  **SFT**: Supervised Fine-Tuning using `SFTTrainer` to establish a base policy [README.md:45-47]().
2.  **Reward Model**: Training a scalar reward model using `RewardModelTrainer` and preference datasets [README.md:45-47]().
3.  **RL Training**: Large-scale distributed alignment using `PPOTrainer` (or REINFORCE++, GRPO, RLOO) orchestrated by Ray [README.md:42-44](), [README.md:90-93]().
4.  **Direct Alignment**: Methods like DPO (`DPOTrainer`) that bypass explicit reward modeling [README.md:45-47]().

**Sources:** [README.md:42-47](), [README.md:66-67](), [README.md:90-93]()

---

## Design Philosophy

*   **Production-First**: Designed for high-performance training of models up to 70B+ parameters across multi-node clusters [README.md:90-94]().
*   **Modularity**: Components are decoupled; for example, `SFTTrainer` can run without Ray, while `PPOTrainer` leverages Ray for complex orchestration [README.md:45-47](), [README.md:90-93]().
*   **Extensibility**: The framework supports custom reward functions via `--remote_rm_url` and complex environment interactions via `--train.agent_func_path` [README.md:162-172]().
*   **Efficiency**: Optimizes the most time-consuming part of RLHF (generation) using vLLM and hybrid resource sharing (colocation of models and vLLM engines) [README.md:90-96]().
*   **Unified Samples**: Employs "Unified Packing Samples" for consistent data handling across the pipeline, improving stability and performance [README.md:66-67]().

**Sources:** [README.md:1-172](), [README.md:66-67]()

---

