<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/PaLM-rlhf-pytorch · page 2 System Architecture · fetched 2026-11-13 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [palm_rlhf_pytorch/__init__.py](palm_rlhf_pytorch/__init__.py)
- [palm_rlhf_pytorch/grpo.py](palm_rlhf_pytorch/grpo.py)
- [palm_rlhf_pytorch/ppo.py](palm_rlhf_pytorch/ppo.py)

</details>



This document provides a comprehensive overview of the system architecture for PaLM-RLHF-PyTorch, focusing on how the different components interact to implement Reinforcement Learning from Human Feedback (RLHF) with the Pathways Language Model (PaLM). For a general introduction to the repository, see [Overview](#1). For details about individual components, see [Core Components](#3).

## High-Level System Design

The PaLM-RLHF-PyTorch system implements a complete pipeline for fine-tuning language models using human feedback through reinforcement learning. The architecture consists of three main components:

1. **PaLM Language Model** - The core language model that generates text
2. **Reward Models** - Models that evaluate the quality of generated text based on human preferences
3. **RLHF Trainers** - Components that implement the reinforcement learning algorithms (PPO or GRPO)

### System Components Diagram

```mermaid
flowchart TD
    subgraph "Core Models"
        PaLM["PaLM
        Language Model"]
        RM["RewardModel
        Human Feedback"]
        IPRM["ImplicitPRM
        Process Reward"]
    end

    subgraph "RLHF Training"
        AC["ActorCritic
        Actor-Critic Structure"]
        PPO["RLHFTrainer (PPO)
        ppo.py"]
        GRPO["RLHFTrainer (GRPO)
        grpo.py"]
    end

    subgraph "Supporting Components"
        LoRA["LoRA
        Low-Rank Adaptation"]
        Attn["Attention
        Flash + Standard"]
        Utils["Utilities
        Masked Operations"]
    end

    PaLM --> AC
    PaLM --> RM
    PaLM -.-> IPRM

    RM --> PPO
    IPRM --> PPO
    
    PaLM --> GRPO
    RM --> GRPO
    
    AC --> PPO
    
    LoRA --> PaLM
    LoRA --> RM
    
    Attn --> PaLM
    
    Utils --> RM
    Utils --> PPO
    Utils --> GRPO
```

Sources: [palm_rlhf_pytorch/__init__.py:1-6](), [palm_rlhf_pytorch/ppo.py:29-33]()

## RLHF Training Pipeline

The RLHF training pipeline consists of multiple stages, starting with a pretrained PaLM model and progressing through reinforcement learning fine-tuning guided by human feedback.

```mermaid
sequenceDiagram
    participant User
    participant PaLM as "PaLM Model"
    participant RM as "Reward Model"
    participant Trainer as "RLHFTrainer"
    
    Note over PaLM: Pretrained on text data
    Note over RM: Trained on human feedback
    
    User->>Trainer: Initialize with prompts
    
    loop For each episode/timestep
        Trainer->>PaLM: Select random prompt
        PaLM->>Trainer: Generate text continuation
        Trainer->>RM: Evaluate generated response
        RM->>Trainer: Return reward score
        
        Note over Trainer: Store experience in memory
        
        alt Time to update model
            Trainer->>Trainer: Update policy using PPO/GRPO
            Note over Trainer: Learn from collected experiences
        end
    end
    
    User->>Trainer: Generate high-quality response
    Trainer->>PaLM: Pass prompt
    PaLM->>Trainer: Generate multiple candidates
    Trainer->>RM: Evaluate candidates
    RM->>Trainer: Return rewards
    Trainer->>User: Return highest-quality response
```

Sources: [palm_rlhf_pytorch/ppo.py:620-716](), [palm_rlhf_pytorch/grpo.py:460-564]()

## Component Architecture

### 1. PaLM Language Model

The PaLM language model is the core component that generates text. It is a transformer-based architecture that can be fine-tuned using the RLHF process.

```mermaid
classDiagram
    class PaLM {
        +forward(): tensor
        +generate(): tensor
        +add_finetune_params()
        +finetune_parameters()
    }
    
    class LoRAAdapter {
        +apply()
    }
    
    class Attention {
        +forward()
        +flash_attn()
    }
    
    PaLM --> Attention: uses
    PaLM --> LoRAAdapter: can use for fine-tuning
```

Sources: [README.md:47-66]()

### 2. Reward Models

Reward models evaluate the quality of generated text based on human preferences. Two types of reward models are supported:

```mermaid
classDiagram
    class RewardModel {
        -PaLM palm
        -num_binned_output
        +forward(): tensor
        +finetune_parameters()
    }
    
    class ImplicitPRM {
        -Module model
        -Module ref_model
        +forward(): tensor
        +parameters()
    }
    
    class PaLM {
        +forward()
        +generate()
    }
    
    RewardModel --> PaLM: wraps
    ImplicitPRM --> PaLM: can use
```

Sources: [README.md:68-100](), [palm_rlhf_pytorch/__init__.py:4-5]()

### 3. RLHF Trainers

The RLHF trainers implement the reinforcement learning algorithms that fine-tune the PaLM model based on the rewards from the reward model.

#### PPO-based RLHFTrainer

```mermaid
classDiagram
    class RLHFTrainer {
        -ActorCritic actor_critic
        -RewardModel reward_model
        -prompt_token_ids
        +train()
        +learn()
        +generate()
    }
    
    class ActorCritic {
        -PaLM actor_palm
        -PaLM/ImplicitPRM critic
        +actor_parameters()
        +critic_parameters()
        +generate()
        +forward()
    }
    
    class Memory {
        +sequence
        +prompt_mask
        +mask
        +action_prob
        +action_log_prob
        +reward
        +value
    }
    
    RLHFTrainer --> ActorCritic: trains
    RLHFTrainer --> Memory: collects
    ActorCritic --> PaLM: uses as actor
```

Sources: [palm_rlhf_pytorch/ppo.py:37-209](), [palm_rlhf_pytorch/ppo.py:307-716]()

#### GRPO-based RLHFTrainer

```mermaid
classDiagram
    class RLHFTrainer {
        -Actor actor
        -RewardModel reward_model
        -prompt_token_ids
        +train()
        +learn()
        +generate()
    }
    
    class Actor {
        -PaLM actor_palm
        +parameters()
        +generate()
        +forward()
    }
    
    class Memory {
        +sequence
        +prompt_mask
        +mask
        +action_prob
        +action_log_prob
        +group_relative_normalized_reward
    }
    
    RLHFTrainer --> Actor: trains
    RLHFTrainer --> Memory: collects
    Actor --> PaLM: uses
```

Sources: [palm_rlhf_pytorch/grpo.py:46-565]()

## Training Process Details

The training process involves multiple steps, with different approaches depending on whether PPO or GRPO is used.

### PPO Training Process

The PPO (Proximal Policy Optimization) approach uses an actor-critic architecture where:

1. The actor (PaLM model) generates text responses
2. The critic evaluates the value of states/actions
3. The reward model provides feedback on the quality of the generated text

```mermaid
flowchart TD
    subgraph "PPO Training Loop"
        P["Generate responses with PaLM (Actor)"]
        E["Evaluate responses with Reward Model"]
        S["Store experience in Memory"]
        U["Update actor and critic using PPO algorithm"]
        
        P --> E
        E --> S
        S --> U
        U --> P
    end
    
    subgraph "PPO Update"
        C1["Calculate action log probabilities"]
        C2["Calculate advantages"]
        C3["Compute policy gradient losses"]
        C4["Compute value function losses"]
        U1["Update actor parameters"]
        U2["Update critic parameters"]
        
        C1 --> C2
        C2 --> C3
        C3 --> U1
        C2 --> C4
        C4 --> U2
    end
    
    U --> C1
```

Sources: [palm_rlhf_pytorch/ppo.py:493-618]()

### GRPO Training Process

The GRPO approach simplifies the PPO process by eliminating the explicit critic component:

```mermaid
flowchart TD
    subgraph "GRPO Training Loop"
        P["Generate multiple responses with PaLM (Actor)"]
        E["Evaluate responses with Reward Model"]
        N["Normalize rewards relative to group"]
        S["Store experience in Memory"]
        U["Update actor using policy gradient"]
        
        P --> E
        E --> N
        N --> S
        S --> U
        U --> P
    end
    
    subgraph "GRPO Update"
        C1["Calculate action log probabilities"]
        C2["Calculate policy ratios"]
        C3["Compute clipped objective"]
        U1["Update actor parameters"]
        
        C1 --> C2
        C2 --> C3
        C3 --> U1
    end
    
    U --> C1
```

Sources: [palm_rlhf_pytorch/grpo.py:382-458]()

## Memory and Experience Collection

Both training approaches collect experiences in memory before updating the models:

```mermaid
classDiagram
    class Memory {
        +sequence: tensor
        +prompt_mask: tensor
        +mask: tensor
        +action_prob: tensor
        +action_log_prob: tensor
        +reward: tensor
        +value: tensor (PPO only)
    }
    
    class ExperienceDataset {
        +data
        +__len__()
        +__getitem__()
    }
    
    class DataLoader {
        +dataset
        +batch_size
        +shuffle
    }
    
    Memory --> ExperienceDataset: stored in
    ExperienceDataset --> DataLoader: loaded via
```

Sources: [palm_rlhf_pytorch/ppo.py:211-241](), [palm_rlhf_pytorch/grpo.py:139-168]()

## LoRA Adaptation Integration

Low-Rank Adaptation (LoRA) is used to efficiently fine-tune the PaLM model without updating all parameters:

```mermaid
flowchart TD
    PaLM["PaLM Model"] --> FP["Full Parameters
    (Frozen during fine-tuning)"]
    
    PaLM --> LoRA["LoRA Parameters
    (Updated during fine-tuning)"]
    
    LoRA --> AC["Actor LoRA Parameters"]
    LoRA --> CC["Critic LoRA Parameters"]
    
    AC --> AP["actor_lora_scope: 'actor'"]
    CC --> CP["critic_lora_scope: 'critic'"]
```

Sources: [palm_rlhf_pytorch/ppo.py:64-97](), [palm_rlhf_pytorch/grpo.py:59-75]()

## Implementation Technologies

The system uses several key technologies and libraries for implementation:

| Component | Technology | Purpose |
|-----------|------------|---------|
| Core Framework | PyTorch | Deep learning foundation |
| Training Acceleration | Accelerate | Multi-device training support |
| Attention Mechanism | Flash Attention | Efficient attention computation |
| Fine-tuning Method | LoRA | Low-rank parameter-efficient fine-tuning |
| Optimization | AdoptAtan2 | Specialized optimizer for training |
| Tensor Operations | einops | Readable tensor manipulations |

Sources: [palm_rlhf_pytorch/ppo.py:14-33](), [palm_rlhf_pytorch/grpo.py:15-34]()

## System Integration

The different components are integrated through the `RLHFTrainer` class, which serves as the main interface for users:

```mermaid
flowchart TD
    User["User Code"] --> |"Initialize"| RLHF["RLHFTrainer"]
    
    RLHF --> |"1. Initialize with"| PaLM["PaLM Model"]
    RLHF --> |"2. Initialize with"| RM["Reward Model"]
    RLHF --> |"3. Create"| AC["ActorCritic (PPO) or Actor (GRPO)"]
    
    User --> |"train()"| RLHF
    User --> |"generate()"| RLHF
    
    RLHF --> |"Training"| LP["Learning Process
    (PPO or GRPO)"]
    
    LP --> |"Updates"| PaLM
```

Sources: [README.md:102-145](), [palm_rlhf_pytorch/ppo.py:307-447](), [palm_rlhf_pytorch/grpo.py:227-337]()

This architecture allows for a flexible implementation of RLHF with different approaches (PPO or GRPO) while maintaining a consistent interface for users.

---

