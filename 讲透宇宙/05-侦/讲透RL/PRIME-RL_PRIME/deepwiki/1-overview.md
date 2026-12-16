<!-- source: DeepWiki mcp.deepwiki.com · repo PRIME-RL/PRIME · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/performance.png](figures/performance.png)
- [figures/prime-algo.png](figures/prime-algo.png)
- [figures/prm.gif](figures/prm.gif)

</details>



PRIME (Process Reinforcement through IMplicit REwards) is an open-source framework for training language models with online reinforcement learning using process rewards. The system is designed to enhance reasoning abilities in large language models (LLMs) by providing dense, token-level feedback during generation rather than just sparse rewards at completion.

This document provides a technical overview of the PRIME repository, describing its architecture, components, and how they interact. For more detailed information about implementation specifics, refer to [Training System](#2) or [Data Preprocessing](#3).

## System Architecture

```mermaid
flowchart TD
    A["PRIME System"] --> B["Training Pipeline"]
    A --> C["Data Preprocessing"]
    A --> D["Evaluation Scripts"]
    A --> E["Implicit PRM Training"]
    
    B --> F["verl RL Framework"]
    F --> G["RayPRIMETrainer"]
    F --> H["PPO Implementation"]
    F --> I["Worker Architecture"]
    
    C --> J["Stage1: Filter"]
    C --> K["Stage2: Format Choice"]
    C --> L["Stage3: Merge"]
    C --> M["Stage4: Judge"]
    
    E --> N["ImplicitPRM External Repo"]
    
    G --> O["ResourcePoolManager"]
    O --> P["ActorRolloutRefWorker"]
    O --> Q["CriticWorker"]
    O --> R["RewardModelWorker"]
    O --> S["PRIMERewardModelWorker"]
```

Sources: README.md, System Overview diagram

The PRIME system consists of four main components:
1. **Training Pipeline**: The core reinforcement learning infrastructure built on veRL
2. **Data Preprocessing**: A four-stage pipeline to prepare high-quality training data
3. **Evaluation Scripts**: Tools to evaluate model performance on reasoning tasks
4. **Implicit PRM**: Integration with the external ImplicitPRM library for token-level rewards

## Core Concepts

### Process Rewards

Unlike traditional reinforcement learning in LLMs that only provides feedback at the end of generation (outcome rewards), PRIME leverages process rewards that offer dense, token-level feedback throughout the generation process. This approach helps guide the model's learning more effectively, particularly for complex reasoning tasks where the generation process matters as much as the final answer.

```mermaid
flowchart LR
    A["Input Prompt"] --> B["LLM Generation"]
    B --> C["Generated Response"]
    
    subgraph "Traditional RL"
        C --> D["Outcome Reward"]
        D -- "Sparse Feedback" --> B
    end
    
    subgraph "Process RL (PRIME)"
        C --> E["Outcome Reward"]
        C --> F["Implicit PRM"]
        F --> G["Token-level Rewards"]
        G -- "Dense Feedback" --> B
        E -- "Sparse Feedback" --> B
    end
```

Sources: README.md

### Implicit Process Reward Modeling

A key innovation in PRIME is the Implicit Process Reward Model (PRM), which provides token-level feedback without requiring explicit process annotations. The Implicit PRM is trained as an outcome reward model but functions as a process reward model, eliminating the need for expensive process annotations.

Benefits of Implicit PRM:
- **Dense Rewards**: Provides token-by-token feedback during generation
- **Scalability**: Can be updated online with only outcome labels
- **Simplicity**: Works as a language model, with SFT models serving as strong starting points

Sources: README.md

### RLOO Algorithm

PRIME implements Return Leave-One-Out (RLOO), an algorithm for advantage estimation that effectively combines outcome rewards and process rewards:

1. For outcome rewards, standard RLOO is applied
2. For process rewards, a three-step process is followed:
   - Calculate the average implicit process rewards as a baseline
   - Normalize process rewards by subtracting this baseline
   - Compute discounted returns for each response

Sources: README.md

## Training Pipeline

```mermaid
flowchart TD
    A["run_prime_main.sh"] -->|"configures"| B["main_ppo.py"]
    B -->|"initializes"| C["RayPRIMETrainer"]
    
    subgraph "Core Training Flow"
        D["RLHF Dataset"] -->|"loads"| E["Prompt Filtering"]
        E -->|"filtered prompts"| F["Actor Rollout"]
        F -->|"trajectories"| G["Reward Calculation"]
        G -->|"rewards"| H["Advantage Estimation (RLOO)"]
        H -->|"advantages"| I["Policy Update (PPO)"]
        G -->|"ground truth"| J["Implicit PRM Update"]
    end
    
    C -->|"orchestrates"| D
    K["ppo_trainer.yaml"] -->|"configures"| B
    
    G --> G1["Outcome Reward"]
    G --> G2["Process Reward"]
    G1 --> G3["Combined Reward"]
    G2 --> G3
```

Sources: README.md, PRIME Training Pipeline diagram

The training pipeline consists of the following steps:

1. **Prompt Filtering**: Select prompts where the policy model's accuracy is between 0.2 and 0.8
2. **Actor Rollout**: Generate responses using the current policy model
3. **Reward Calculation**: Compute implicit process rewards and outcome rewards
4. **Update Implicit PRM**: Update the process reward model based on ground truth outcome labels
5. **Advantage Estimation**: Calculate advantages using RLOO for both reward types
6. **Policy Update**: Update the policy model using PPO with the calculated advantages

The main configuration file `ppo_trainer.yaml` controls various hyperparameters of the training process, and the training is orchestrated by `RayPRIMETrainer`.

## Worker Architecture

```mermaid
graph TD
    A["RayPRIMETrainer"] --> B["ResourcePoolManager"]
    B --> C["Ray Resource Pools"]
    
    C --> D["ActorRolloutRefWorker"]
    C --> E["CriticWorker"]
    C --> F["RewardModelWorker"]
    C --> G["PRIMERewardModelWorker"]
    
    D --> H["FSDP Actor Module"]
    D --> I["Rollout Engine"]
    D --> J["Reference Policy"]
    
    E --> K["FSDP Critic Module"]
    
    F --> L["FSDP Reward Model"]
    
    G --> M["FSDP Prime Model"]
    
    subgraph "Memory Management"
        N["Parameter Offloading"]
        O["Gradient Offloading"]
        P["Optimizer Offloading"]
    end
    
    D -.-> N & O & P
    E -.-> N & O & P
    F -.-> N & O & P
    G -.-> N & O & P
```

Sources: Worker Architecture and Distributed Training diagram

PRIME uses a distributed worker architecture based on Ray:

1. **ResourcePoolManager**: Manages the allocation of GPU and CPU resources
2. **Worker Types**:
   - **ActorRolloutRefWorker**: Handles policy model inference and trajectory generation
   - **CriticWorker**: Computes value estimates for advantage calculation
   - **RewardModelWorker**: Calculates outcome rewards
   - **PRIMERewardModelWorker**: Computes token-level process rewards

The system uses Fully Sharded Data Parallelism (FSDP) for efficient training across multiple GPUs, with sophisticated memory management techniques including parameter, gradient, and optimizer offloading.

## Reward Computation

```mermaid
flowchart LR
    A["Generated Response"] --> B{"Reward Computation"}
    
    subgraph "Ground Truth Reward"
        C["Verifier Function"]
        D["Outcome Verification"]
    end
    
    subgraph "Process Reward"
        E["Implicit PRM"]
        F["Token-level Scores"]
    end
    
    B --> C
    B --> E
    C --> G["Verifier Score"]
    E --> F
    F --> H["Process Reward"]
    
    G --> I{"Weighted Combination"}
    H --> I
    
    I --> J["Final Reward"]
    J --> K["Advantage Estimation"]
    
    K --> L["GAE/RLOO Algorithm"]
    L --> M["Policy Gradient"]
```

Sources: Reward Computation and Advantage Estimation diagram, README.md

PRIME combines two types of rewards:

1. **Outcome Reward**: A sparse reward signal provided by a verifier function (e.g., checking if the answer is correct)
2. **Process Reward**: A dense, token-level reward signal from the Implicit PRM

These rewards are combined with appropriate weighting and used for advantage estimation with the RLOO algorithm. The advantages are then used to compute the policy gradient for updating the policy model.

## Data Preprocessing Pipeline

```mermaid
graph LR
    A["Raw Data Sources"] --> B["stage1_filter.py"]
    B --> C["stage2_format_choice.py"]
    C --> D["stage3_merge.py"]
    D --> E["stage4_judge.py"]
    E --> F["Processed Training Data"]
    
    subgraph "Data Sources"
        G["NuminaMath-CoT"]
        H["APPS"]
        I["CodeContests"]
        J["TACO"]
        K["Codeforces"]
    end
    
    G & H & I & J & K --> A
```

Sources: Data Preprocessing Pipeline diagram, README.md

The data preprocessing pipeline consists of four stages:

1. **Stage 1 - Filtering**: Initial filtering of problems from various data sources
2. **Stage 2 - Format Choice**: Reformatting multiple-choice questions for consistency
3. **Stage 3 - Merge**: Combining and further filtering datasets
4. **Stage 4 - Judge**: Validating problems and solutions using LLMs

The pipeline processes data from various sources, including NuminaMath-CoT, APPS, CodeContests, TACO, and Codeforces, to create high-quality training examples.

## Usage and Prompting

PRIME applies tailored prompts for different task types:

For coding tasks:
```
{question} + "\n\nWrite Python code to solve the problem. Present the code in \n```python\nYour code\n```\nat the end.
```

For math tasks:
```
{question} + "\n\nPresent the answer in LaTex format: \\boxed{Your answer}"
```

Sources: README.md

## System Performance

PRIME achieves substantial improvements over the baseline SFT models, with an average improvement of 16.7% across key reasoning benchmarks:

| Benchmark | Eurus-2-7B-PRIME | Eurus-2-7B-SFT | Improvement |
|-----------|------------------|----------------|-------------|
| AIME 2024 | 26.7             | 3.3            | +23.3       |
| MATH-500  | 79.2             | 65.1           | +14.1       |
| AMC       | 57.8             | 30.1           | +27.7       |
| Minerva Math | 38.6          | 32.7           | +5.9        |
| OlympiadBench | 42.1         | 29.8           | +12.3       |
| Avg.      | 48.9             | 32.2           | +16.7       |

Sources: README.md

## Implementation Acknowledgements

PRIME builds upon and extends several open-source projects:
- **veRL**: The reinforcement learning framework that PRIME extends
- **vLLM**: Used for inference
- **Eurus, Qwen2.5-Math, LiveCodeBench**: Evaluation script foundations
- **Data sources**: NuminaMath, APPS, CodeContests, TACO, and Codeforces

For Implicit PRM training and evaluation, PRIME uses the separate [ImplicitPRM](https://github.com/PRIME-RL/ImplicitPRM) repository.

Sources: README.md

---

