<!-- source: DeepWiki mcp.deepwiki.com · repo OpenLMLab/MOSS-RLHF · page 2 Core Models · fetched 2026-12-07 -->

# Core Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train_ppo.py](train_ppo.py)
- [utils.py](utils.py)

</details>



This page documents the core model components of the MOSS-RLHF system, which implements Reinforcement Learning from Human Feedback for large language models. These models form the foundation of the RLHF pipeline, which aligns language models with human preferences. For information about training pipelines, see [Training Pipelines](#3).

## Overview

The MOSS-RLHF system consists of four primary model types, each serving a specific purpose in the RLHF process:

```mermaid
flowchart TD
    A["Pre-trained Base LLM<br>(e.g., Llama-7B)"] --> B["SFT Model<br>(Supervised Fine-Tuned)"]
    B --> C["Policy Model<br>(Optimized via PPO)"]
    B --> D["Reference Model<br>(Fixed copy of SFT)"]
    A --> E["Reward Model<br>(Trained on preference data)"]
    
    D -- "KL divergence constraint" --> C
    E -- "Reward signal" --> C
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:2px
    style B fill:#f5f5f5,stroke:#333,stroke-width:2px 
    style C fill:#f5f5f5,stroke:#333,stroke-width:2px
    style D fill:#f5f5f5,stroke:#333,stroke-width:2px
    style E fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [README.md:60-69](). [train_ppo.py:163-180]()

## Model Architectures

The MOSS-RLHF system implements two primary model architectures based on the LLaMA architecture:

```mermaid
classDiagram
    class LlamaForCausalLM {
        +forward()
        +generate()
    }
    
    class Llama {
        -opt
        -tokenizer
        +forward(decoder_input, incr_state)
        +generate(batch, **kwargs)
    }
    
    class LlamaRewardModel {
        -opt
        -tokenizer
        -reward_head: Linear(hidden_size, 1)
        +forward(decoder_input, only_last)
    }
    
    LlamaForCausalLM <|-- Llama
    LlamaForCausalLM <|-- LlamaRewardModel
    
    note for Llama "Used for SFT, Policy, and Reference models"
    note for LlamaRewardModel "Used for Reward model"
```

Sources: [train_ppo.py:15-135]()

### 1. Llama (SFT, Policy, and Reference Models)

The `Llama` class extends `LlamaForCausalLM` and is used for models that generate text:

```mermaid
flowchart LR
    subgraph "Llama Class Functionality"
        A["forward()"] --> B["Process input with<br>attention masks"]
        B --> C["Return logits and<br>incremental states"]
        
        D["generate()"] --> E["Iterative token<br>generation"]
        E --> F["Apply temperature<br>& repetition penalty"]
        F --> G["Apply nucleus<br>sampling (top-p)"]
        G --> H["Return generated<br>responses"]
    end
```

Key implementation details:
- Forward pass handles attention masking and incremental states for efficient generation
- Generation includes temperature control, repetition penalty, and nucleus (top-p) sampling
- Provides length normalization for scoring generation candidates

Sources: [train_ppo.py:15-110](), [utils.py:143-158]()

### 2. LlamaRewardModel (Reward Model)

The `LlamaRewardModel` class extends `LlamaForCausalLM` but adds a reward head for scoring text:

```mermaid
flowchart LR
    subgraph "LlamaRewardModel Functionality"
        A["Input text"] --> B["Process through<br>LLaMA backbone"]
        B --> C["Extract hidden states"]
        C --> D["Linear reward head"]
        D --> E["Scalar reward score"]
    end
```

Key implementation details:
- Adds a single linear layer (reward head) on top of the LLaMA model
- Can extract rewards from only the last token or all tokens in a sequence
- Returns scalar values representing the quality/preference score of the input text

Sources: [train_ppo.py:113-135]()

## Model Roles and Relationships

Each model in the MOSS-RLHF system plays a specific role in the RLHF pipeline:

```mermaid
flowchart TD
    subgraph "RLHF Training Process"
        A["SFT Model<br>(Llama Class)"] --> B{"Generate responses<br>to prompts"}
        B --> C["Policy Model<br>(Llama Class)"]
        
        D["Reference Model<br>(Llama Class)"] --> E{"Calculate KL<br>divergence"}
        F["Reward Model<br>(LlamaRewardModel)"] --> G{"Calculate reward<br>for responses"}
        
        E --> H["PPO Loss"]
        G --> H
        H --> I["Update Policy Model"]
        I --> C
    end
```

Sources: [train_ppo.py:174-183]()

### SFT Model

- **Purpose**: Provides the starting point for RL optimization after supervised fine-tuning on demonstration data
- **Implementation**: Uses the `Llama` class
- **Usage**: Serves as the initial checkpoint for both the policy and reference models

### Policy Model

- **Purpose**: The model being actively optimized through PPO to align with human preferences
- **Implementation**: Uses the `Llama` class
- **Usage**: Generates responses that are evaluated by the reward model and optimized via PPO

### Reference Model

- **Purpose**: Constrains policy model updates to prevent significant divergence from the original behavior
- **Implementation**: Uses the `Llama` class (identical to SFT model but kept frozen)
- **Usage**: Computes KL divergence with the policy model to regularize updates

### Reward Model

- **Purpose**: Provides the reward signal that guides policy optimization
- **Implementation**: Uses the `LlamaRewardModel` class with additional reward head
- **Usage**: Scores generated responses to provide the reinforcement learning reward signal

Sources: [train_ppo.py:163-183]()

## Model Variants and Languages

MOSS-RLHF supports both English and Chinese language models:

| Model Type | English | Chinese |
|------------|---------|---------|
| Base Model | Llama-7B | OpenChineseLlama-7B |
| SFT Model | moss-rlhf-sft-model-7B-en | Not publicly released |
| Reward Model | moss-rlhf-reward-model-7B-en | moss-rlhf-reward-model-7B-zh |
| Policy Model | moss-rlhf-policy-model-7B-en | Not publicly released |

Sources: [README.md:27-39](), [README.md:42-57]()

## Model Loading and Weight Management

MOSS-RLHF implements a weight differencing mechanism to share model improvements without distributing complete weights:

```mermaid
flowchart TD
    subgraph "Weight Management System"
        A["Original Base Model<br>(e.g., Llama-7B)"] --> B{"Weight Differencing<br>Algorithm"}
        C["MOSS-RLHF Models"] --> B
        
        B --> D["Model Weight Differences<br>(Distributable)"]
        
        A --> E{"Weight Recovery<br>Algorithm"}
        D --> E
        
        E --> F["Reconstructed<br>MOSS-RLHF Models"]
    end
```

Key components of the weight management system:
- Original base models (Llama-7B, OpenChineseLlama-7B) provide the foundation
- Weight differences are computed and distributed instead of full model weights
- Recovery process combines original weights with differences to reconstruct full models

The weight differencing system is implemented in:
- `merge_weight_en.py` for English models
- `merge_weight_zh.py` for Chinese models

Example recovery process:
```
python merge_weight_en.py recover \
  --path_raw decapoda-research/llama-7b-hf \
  --path_diff ./models/moss-rlhf-reward-model-7B-en/diff \
  --path_tuned ./models/moss-rlhf-reward-model-7B-en/recover \
  --model_type reward
```

Sources: [README.md:110-146]()

## Model Initialization in Training

During training, models are initialized sequentially:

```mermaid
sequenceDiagram
    participant Main as "Main Training Loop"
    participant Policy as "Policy Model"
    participant Critic as "Critic Model"
    participant Ref as "Reference Model"
    participant Reward as "Reward Model"
    participant Trainer as "PPO Trainer"
    
    Main->>Policy: Load from path
    Main->>Critic: Load from path
    Main->>Ref: Copy from Policy
    Main->>Reward: Copy from Critic
    Main->>Trainer: Initialize with all models
    Trainer->>Main: Begin training
```

Sources: [train_ppo.py:163-183]()

This initialization process ensures that the models work together properly:
1. Policy and critic models are loaded from their respective paths
2. Reference model is initialized from the same checkpoint as the policy model
3. Reward model is initialized from the same checkpoint as the critic model
4. All models are passed to the PPO trainer for the RLHF training process

---

