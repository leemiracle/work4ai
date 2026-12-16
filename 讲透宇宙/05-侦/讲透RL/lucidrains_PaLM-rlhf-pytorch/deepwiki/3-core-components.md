<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/PaLM-rlhf-pytorch · page 3 Core Components · fetched 2026-11-13 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [palm_rlhf_pytorch/__init__.py](palm_rlhf_pytorch/__init__.py)

</details>



This page provides an overview of the main components that make up the PaLM-RLHF-PyTorch implementation. For a higher-level system overview, see [System Architecture](#2). For detailed information about individual components, refer to the specific component pages: [PaLM Model](#3.1), [Reward Models](#3.2), and [RLHF Trainers](#3.3).

## Component Overview

The PaLM-RLHF-PyTorch implementation consists of four primary component types that work together to enable Reinforcement Learning from Human Feedback:

1. **PaLM Language Model** - The core transformer-based language model
2. **Reward Models** - Models that evaluate text quality based on human preferences
3. **RLHF Trainers** - Components that manage the reinforcement learning process 
4. **Support Modules** - Utilities for efficient training and inference

These components are exposed as the main exports of the library:

```
PaLM               # Core language model
RewardModel        # Standard reward model
ImplicitPRM        # Process reward model
RLHFTrainer        # Trainer using PPO algorithm
ActorCritic        # Agent for RL training
```

Sources: [palm_rlhf_pytorch/__init__.py:1-6]()

## Component Relationships

The following diagram illustrates the relationships between the core components and how they interact during the RLHF training process:

```mermaid
graph TD
    subgraph "Core Components"
        PaLM["PaLM"]
        RM["RewardModel"]
        IPRM["ImplicitPRM"]
        RLHF["RLHFTrainer"]
        AC["ActorCritic"]
    end
    
    subgraph "Support Modules"
        Attn["Attention"]
        LoRA["LoRA"]
        Utils["Utilities"]
    end
    
    PaLM --> RM
    PaLM --> AC
    RM --> RLHF
    IPRM --> RLHF
    AC --> RLHF
    
    Attn --> PaLM
    LoRA --> PaLM
    LoRA --> RM
    Utils --> PaLM
    Utils --> RLHF
```

Sources: [palm_rlhf_pytorch/__init__.py:1-6](), [README.md:44-145]()

## Key Component Details

### PaLM Language Model

The Pathways Language Model (PaLM) serves as the foundation of the system. It's an autoregressive transformer-based language model that can be used for generating text and can be fine-tuned through RLHF.

**Key Features:**
- Transformer-based architecture
- Support for Flash Attention for improved performance
- Built-in generation capabilities
- Support for LoRA fine-tuning

Sources: [README.md:45-66]()

### Reward Models

Two types of reward models are implemented:

1. **RewardModel** - A standard reward model that wraps a PaLM model to evaluate text quality based on human feedback
2. **ImplicitPRM** - An implementation of Implicit Process Reward Model, which can evaluate process-level aspects of generated text

Reward models are trained on curated human feedback data and provide the signal used for reinforcement learning.

Sources: [README.md:68-100](), [palm_rlhf_pytorch/__init__.py:4-5]()

### RLHF Trainers

The system includes an implementation of Reinforcement Learning from Human Feedback (RLHF) through the `RLHFTrainer` class, which coordinates the training process. It uses the Proximal Policy Optimization (PPO) algorithm by default.

**Key Components:**
- **ActorCritic** - Combines the language model (actor) with a value function (critic)
- Policy updates via PPO algorithm
- Experience collection and batch processing
- Generation with reward-based filtering

Sources: [README.md:102-145](), [palm_rlhf_pytorch/__init__.py:2-3]()

## Training Pipeline

The following diagram illustrates how these components interact during the RLHF training pipeline:

```mermaid
sequenceDiagram
    participant P as "PaLM (Actor)"
    participant AC as "ActorCritic"
    participant RM as "RewardModel"
    participant RLHF as "RLHFTrainer"
    
    Note over RLHF: Initialize with pretrained PaLM and RewardModel
    
    loop Training Episodes
        RLHF->>P: Select prompt
        P->>P: Generate response
        P->>RM: Evaluate response
        RM->>RLHF: Return reward score
        RLHF->>AC: Store experience
        
        alt PPO Update Interval
            RLHF->>AC: Calculate policy gradients
            AC->>P: Update actor parameters
            AC->>AC: Update critic parameters
        end
    end
    
    RLHF->>P: Save finetuned model
```

Sources: [README.md:102-140]()

## Code Structure Mapping

This diagram maps the abstract RLHF components to their actual code entities:

```mermaid
classDiagram
    class PaLM {
        +forward(tokens)
        +generate(max_seq_len)
        +add_finetune_params()
    }
    
    class RewardModel {
        -palm: PaLM
        +forward(tokens, prompt_mask)
        +finetune_parameters()
    }
    
    class ImplicitPRM {
        -model: Module
        -ref_model: Module
        +forward(tokens)
    }
    
    class ActorCritic {
        -actor_palm: PaLM
        -critic: Module
        +generate()
        +actor_parameters()
        +critic_parameters()
    }
    
    class RLHFTrainer {
        -actor_critic: ActorCritic
        -reward_model: RewardModel
        +train(num_episodes)
        +generate(prompt)
    }
    
    PaLM <-- RewardModel
    PaLM <-- ActorCritic
    RewardModel <-- RLHFTrainer
    ImplicitPRM <-- RLHFTrainer
    ActorCritic <-- RLHFTrainer
```

Sources: [palm_rlhf_pytorch/__init__.py:1-6](), [README.md:102-145]()

## Component Usage Flow

The typical usage flow for these components involves three main stages:

| Stage | Components Used | Purpose |
|-------|----------------|---------|
| 1. Pretraining | PaLM | Train the base language model on text data |
| 2. Reward Model Training | PaLM, RewardModel/ImplicitPRM | Train a model to evaluate text quality based on human feedback |
| 3. RLHF Training | PaLM, RewardModel/ImplicitPRM, RLHFTrainer | Fine-tune the language model using reinforcement learning |

Sources: [README.md:44-145]()

## Component Configuration

Each component can be configured with various parameters to control model size, training behavior, and generation properties:

```mermaid
graph TD
    subgraph "PaLM Configuration"
        P1["num_tokens"]
        P2["dim"]
        P3["depth"]
        P4["flash_attn"]
    end
    
    subgraph "RewardModel Configuration"
        R1["palm"]
        R2["num_binned_output"]
    end
    
    subgraph "RLHFTrainer Configuration"
        T1["palm"]
        T2["reward_model"]
        T3["prompt_token_ids"]
        T4["learning_rate"]
    end
```

Sources: [README.md:51-55](), [README.md:81-84](), [README.md:133-137]()

For detailed information about each component, including implementation details, parameters, and usage examples, refer to the dedicated component pages: [PaLM Model](#3.1), [Reward Models](#3.2), and [RLHF Trainers](#3.3).

---

