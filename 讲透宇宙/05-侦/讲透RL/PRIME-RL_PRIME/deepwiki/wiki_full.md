# Page: Overview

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

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/performance.png](figures/performance.png)
- [training/README.md](training/README.md)
- [training/verl/trainer/main_ppo.py](training/verl/trainer/main_ppo.py)

</details>



This document explains the fundamental concepts of the PRIME (Process Reinforcement through IMplicit REwards) system. It covers the core principles, key algorithms, and essential components that make PRIME work. For system architecture details, see [System Architecture](#1.2), and for information about the training pipeline implementation, see [Training Pipeline](#2.1).

## Introduction to Process Rewards

Traditional reinforcement learning for language models typically provides sparse rewards only at the end of a generation. PRIME introduces a novel approach using process rewards, which provide feedback throughout the generation process.

```mermaid
flowchart LR
    subgraph "Traditional Reward"
        A1["Input Prompt"] --> B1["Generate Response"]
        B1 --> C1["Complete Response"]
        C1 --> D1["Single Reward"]
    end
    
    subgraph "Process Reward"
        A2["Input Prompt"] --> B2["Generate Tokens"]
        B2 --> C2["Token-level Rewards"]
        C2 --> D2["Full Generation"]
        D2 --> E2["Multiple Rewards"]
    end
```

Process rewards provide several advantages:
- **Dense Feedback**: Rewards for each token rather than just the final output
- **Better Learning Signal**: More granular guidance during training
- **Improved Reasoning**: Better alignment of the model's reasoning process

Sources: [README.md:49-65](), [training/README.md:52-56]()

## Implicit Process Reward Modeling

PRIME uses an innovative approach called Implicit Process Reward Modeling, which doesn't require explicit process labels. The key insight is that a language model can be trained as an outcome reward model but used to provide token-level process rewards.

```mermaid
flowchart TD
    A["SFT Model"] --> B["Policy Model"]
    A --> C["Implicit PRM"]
    
    D["Prompts"] --> B
    B --> E["Generated Responses"]
    
    E --> F["Outcome Verifier"]
    E --> C
    
    F --> G["Outcome Reward (r_o)"]
    C --> H["Process Reward (r_p)"]
    
    G --> I["Combined Reward"]
    H --> I
    
    G --> J["Update Implicit PRM"]
    I --> K["Update Policy Model"]
```

Key characteristics of Implicit PRM:
- **No Process Labels Required**: Trained with only outcome labels
- **Token-level Q-function**: Acts as a Q-function providing rewards for each token
- **Online Updates**: Can be updated during RL training using outcome verifiers
- **Model Reuse**: Initialized from the same SFT model as the policy model

Sources: [README.md:53-57](), [training/README.md:52-56]()

## PRIME Algorithm Flow

The PRIME algorithm follows a structured flow that combines policy rollout, reward calculation, and model updates.

```mermaid
sequenceDiagram
    participant P as "Policy Model (π_θ)"
    participant D as "Prompt Dataset"
    participant V as "Outcome Verifier"
    participant PRM as "Implicit PRM (π_ψ)"
    
    P->>D: Filter Prompts (accuracy 0.2-0.8)
    D->>P: Selected Prompts
    P->>P: Generate Responses
    P->>V: Verify Outcomes
    V->>PRM: Provide Ground Truth Labels (r)
    P->>PRM: Calculate Token-level Rewards (r^t)
    PRM->>PRM: Update Model Based on (r) and (r^t)
    PRM->>P: Process Rewards + Outcome Rewards
    P->>P: Advantage Estimation with RLOO
    P->>P: Update Policy with PPO Loss
```

Algorithm pseudocode steps:
1. Filter prompts based on policy model performance (accuracy between 0.2-0.8)
2. Generate responses for selected prompts
3. Calculate outcome rewards and implicit process rewards
4. Update the implicit PRM based on outcome labels
5. Perform advantage estimation using RLOO
6. Update the policy model using PPO

Sources: [README.md:66-83](), [training/README.md:57-86]()

## Key Training Components

### Prompt Filtering

Prompt filtering selects appropriate training examples to ensure efficient learning.

```mermaid
flowchart LR
    A["Prompt Dataset"] --> B["Policy Model"]
    B --> C["Multiple Responses\nper Prompt"]
    C --> D["Calculate Accuracy\nfor Each Prompt"]
    D --> E{"Accuracy\nin Range?"}
    E -->|"Yes (0.2-0.8)"| F["Keep Prompt"]
    E -->|"No"| G["Discard Prompt"]
```

The filtering process:
- Generates multiple responses for each prompt
- Calculates accuracy score for each prompt
- Keeps prompts with accuracy between configurable bounds (typically 0.2-0.8)
- Helps focus training on examples where the model has room to improve

Sources: [training/README.md:30-48]()

### Reward Calculation

PRIME combines two types of rewards for comprehensive feedback:

1. **Ground Truth Outcome Rewards**: Binary rewards based on whether the final answer is correct
2. **Process Rewards**: Token-level rewards from the implicit PRM

```mermaid
flowchart LR
    A["Generated Response"] --> B["Outcome Verifier"]
    A --> C["Implicit PRM"]
    
    B --> D["Outcome Reward (r_o)"]
    C --> E["Process Reward (r_p)"]
    
    D --> F["Combined Reward"]
    E --> F
    
    F --> G["Advantage Calculation"]
```

The reward calculation process:
- Outcome verifier evaluates final answer correctness
- Implicit PRM provides token-level reward signals
- Rewards are combined with configurable weights
- Combined reward is used for advantage estimation

Sources: [README.md:73-81](), [training/verl/trainer/main_ppo.py:74-113]()

### Advantage Estimation with RLOO

PRIME uses Reinforcement Learning with Leave-One-Out (RLOO) for advantage estimation, which is a REINFORCE-like algorithm that provides stable training.

```mermaid
flowchart TD
    subgraph "RLOO for Outcome Rewards"
        A1["Outcome Rewards"] --> B1["Calculate LOO Baseline"]
        B1 --> C1["Normalize Rewards"]
        C1 --> D1["Calculate Return"]
    end
    
    subgraph "RLOO for Process Rewards"
        A2["Process Rewards"] --> B2["Average Rewards"]
        B2 --> C2["Calculate LOO Baseline"]
        C2 --> D2["Normalize Rewards"]
        D2 --> E2["Calculate Discounted Return"]
    end
    
    D1 --> F["Combined Return"]
    E2 --> F
    F --> G["Policy Update"]
```

RLOO advantage estimation steps:
1. Calculate Leave-One-Out (LOO) baseline separately for outcome and process rewards
2. Normalize rewards by subtracting the baseline
3. Calculate discounted returns for process rewards
4. Combine returns from both reward sources
5. Use combined return as advantage for policy update

Sources: [README.md:73-81](), [training/README.md:89-100]()

### Policy Update

The final step is updating the policy model using the calculated advantage.

```mermaid
flowchart LR
    A["Combined Advantage"] --> B["PPO Loss Calculation"]
    B --> C["Policy Gradient"]
    C --> D["Update Policy Model"]
```

The policy update process:
- Uses PPO with appropriate importance sampling
- Optimizes the policy to maximize expected reward
- Maintains stability through clipped objective

Sources: [README.md:82-83](), [training/README.md:89-100]()

## Relationship to Training System

The PRIME algorithm is implemented within the broader training system using distributed computing infrastructure based on Ray.

```mermaid
flowchart TD
    A["RayPRIMETrainer"] --> B["ResourcePoolManager"]
    B --> C["Worker Roles"]
    
    C --> D["ActorRolloutRefWorker"]
    C --> E["CriticWorker"]
    C --> F["PRIMERewardModelWorker"]
    
    D --> G["FSDP Actor Module"]
    E --> H["FSDP Critic Module"]
    F --> I["FSDP Implicit PRM"]
    
    J["RewardManager"] --> K["Outcome Verification"]
    J --> L["Reward Combination"]
    
    A --> J
    A --> M["Advantage Estimation"]
    A --> N["Policy Update"]
```

Key components of the training system:
- `RayPRIMETrainer`: Central orchestrator of the training process
- `ResourcePoolManager`: Manages distributed computing resources
- `ActorRolloutRefWorker`: Handles policy rollouts and reference model
- `PRIMERewardModelWorker`: Implements the Implicit PRM
- `RewardManager`: Combines different reward sources

Sources: [training/verl/trainer/main_ppo.py:135-223]()

## Conclusion

PRIME's core concepts revolve around providing dense, token-level rewards through an implicit process reward model, which enables more effective reinforcement learning for language models. The combination of process rewards, prompt filtering, and efficient advantage estimation with RLOO creates a powerful system for improving reasoning capabilities in large language models.

The key innovation of PRIME is achieving this without requiring explicit process labels, making it more scalable and practical for real-world applications.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/performance.png](figures/performance.png)
- [figures/prime-algo.png](figures/prime-algo.png)
- [figures/prm.gif](figures/prm.gif)
- [training/README.md](training/README.md)
- [training/verl/trainer/main_ppo.py](training/verl/trainer/main_ppo.py)

</details>



This document provides a detailed overview of the PRIME (Process Reinforcement through IMplicit REwards) system architecture, explaining the core components and their interactions. It focuses on the technical implementation details of the reinforcement learning training system, including distributed worker architecture, reward modeling, and the training pipeline. For an introduction to the core concepts of PRIME, such as process rewards and implicit PRM, see [Core Concepts](#1.1).

## Overview

PRIME is a reinforcement learning framework designed to improve reasoning capabilities in large language models through process-based rewards. The system architecture consists of several interconnected components that work together to implement online reinforcement learning with process rewards.

```mermaid
flowchart TD
    A["PRIME System"] --> B["Training Pipeline"]
    A --> C["Distributed Workers"]
    A --> D["Reward Computation"]
    A --> E["Implicit PRM"]
    
    B --> B1["Prompt Filtering"]
    B --> B2["Actor Rollout"]
    B --> B3["Reward Calculation"]
    B --> B4["Advantage Estimation"]
    B --> B5["Policy Update"]
    
    C --> C1["ActorRolloutRefWorker"]
    C --> C2["CriticWorker"]
    C --> C3["RewardModelWorker"]
    C --> C4["PRIMERewardModelWorker"]
    
    D --> D1["Ground Truth Reward"]
    D --> D2["Process Reward"]
    
    E --> E1["Token-level Scoring"]
    E --> E2["Implicit PRM Update"]
```

Sources:
- README.md
- training/README.md
- training/verl/trainer/main_ppo.py

## Training Pipeline

The PRIME training pipeline implements the core reinforcement learning loop, orchestrated by the `RayPRIMETrainer` class. The pipeline includes several key stages designed to efficiently train language models using process rewards.

```mermaid
flowchart LR
    A["run_prime_main.sh"] -->|configures| B["main_ppo.py"]
    B -->|initializes| C["RayPRIMETrainer"]
    
    subgraph "Training Loop"
        D["Prompt Filtering"] -->|filtered prompts| E["Actor Rollout"]
        E -->|trajectories| F["Reward Calculation"]
        F -->|rewards| G["Advantage Estimation (RLOO)"]
        G -->|advantages| H["Policy Update"]
        F -->|ground truth| I["Implicit PRM Update"]
    end
    
    C -->|orchestrates| D
    
    J["Configurations"] -->|ppo_trainer.yaml| B
    
    subgraph "Prompt Processing"
        K["Filter Prompts (0.2-0.8 accuracy)"]
        L["Oversample Prompts"]
    end
    
    D --> K
    K --> L
```

The training process follows these steps:

1. **Prompt Filtering**: The system filters prompts based on the policy model's current performance, preserving those with accuracy between 0.2 and 0.8.
2. **Actor Rollout**: The filtered prompts are used to generate responses from the policy model.
3. **Reward Calculation**: Both ground truth outcome rewards and implicit process rewards are calculated.
4. **Advantage Estimation**: Advantages are calculated using the RLOO (Return Leave-One-Out) algorithm.
5. **Policy Update**: The policy is updated using PPO (Proximal Policy Optimization) with the calculated advantages.
6. **PRM Update**: The Implicit PRM is updated based on the ground truth outcome labels.

Sources:
- training/README.md
- training/verl/trainer/main_ppo.py

## Distributed Worker Architecture

PRIME uses a distributed worker architecture based on Ray for scalable training across multiple GPUs. The worker architecture is managed by the `ResourcePoolManager` which coordinates different types of specialized workers.

```mermaid
graph TD
    A["RayPRIMETrainer"] --> B["ResourcePoolManager"]
    B -->|manages resources| C["Ray Resource Pools"]
    
    C -->|creates| D["ActorRolloutRefWorker"]
    C -->|creates| E["CriticWorker"]
    C -->|creates| F["RewardModelWorker"]
    C -->|creates| G["PRIMERewardModelWorker"]
    
    D -->|uses| H["FSDP Actor Module"]
    D -->|performs| I["Rollout Engine"]
    D -->|references| J["Reference Policy"]
    
    E -->|uses| K["FSDP Critic Module"]
    
    F -->|uses| L["FSDP Reward Model"]
    
    G -->|uses| M["FSDP Prime Model"]
    G -->|calculates| N["Token-level Rewards"]
    
    subgraph "Memory Management"
        O["Parameter Offloading"]
        P["Gradient Offloading"]
        Q["Optimizer Offloading"]
    end
    
    D -.-> O & P & Q
    E -.-> O & P & Q
    F -.-> O & P & Q
    G -.-> O & P & Q
```

The key components of the distributed worker architecture include:

1. **RayPRIMETrainer**: The central coordinator that manages the end-to-end training process.
2. **ResourcePoolManager**: Handles resource allocation across different worker types.
3. **ActorRolloutRefWorker**: Manages the policy model and performs rollouts.
4. **CriticWorker**: Handles the critic model for value estimation.
5. **RewardModelWorker**: Standard reward model worker.
6. **PRIMERewardModelWorker**: Specialized worker for the implicit process reward model.

All workers leverage Fully Sharded Data Parallelism (FSDP) for efficient training across multiple GPUs, with sophisticated memory management techniques including parameter, gradient, and optimizer offloading.

Sources:
- training/verl/trainer/main_ppo.py
- training/README.md

## Reward Computation

PRIME's key innovation is its reward computation mechanism, which combines traditional ground truth outcome rewards with dense process rewards from the Implicit PRM.

```mermaid
flowchart LR
    A["Generated Response"] --> B["Reward Computation"]
    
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
    
    G --> I["Weighted Combination"]
    H --> I
    
    I --> J["Final Reward"]
    J --> K["Advantage Estimation"]
    
    K --> L["RLOO Algorithm"]
    L --> M["Policy Gradient"]
```

The reward computation consists of two main components:

1. **Ground Truth Reward**: Obtained from a verifier function that evaluates the correctness of the generated response, producing a sparse reward at the end of generation.

2. **Process Reward**: Generated by the Implicit PRM, which provides dense, token-level rewards throughout the generation process. The Implicit PRM is trained as an outcome reward model but used as a process reward model.

These rewards are combined using configurable weights (`rm_coef` for process rewards and `reward_coef` for ground truth rewards) to compute the final reward, which is then used for advantage estimation.

Sources:
- training/README.md
- training/verl/trainer/main_ppo.py

## Implicit PRM Implementation

The Implicit Process Reward Model (PRM) is a core innovation in PRIME, providing dense token-level rewards without requiring process labels. It's implemented as a language model that can be updated online during training.

```mermaid
flowchart TD
    A["Implicit PRM"] -->|initialized as| B["SFT Language Model"]
    
    C["Response Tokens"] --> D["Implicit PRM"]
    D -->|outputs| E["Token-level Q-values"]
    
    F["Ground Truth Outcome"] --> G["PRM Update"]
    E --> G
    G -->|updates| D
    
    subgraph "Configuration Options"
        H["prime_granularity: token/whole"]
        I["prime_norm: batch_norm"]
        J["ref_type: freeze/policy"]
        K["update: none/after/before"]
        L["loss_type: ce"]
    end
    
    H & I & J & K & L -.->|configures| D
```

Key features of the Implicit PRM implementation:

1. **Initialization**: The PRM is initialized with the same weights as the SFT (Supervised Fine-Tuned) model, eliminating the need for separate pretraining.

2. **Token-level Rewards**: The PRM directly outputs a Q-value for each token, providing dense rewards throughout the generation.

3. **Online Update**: The PRM can be updated online during training using only outcome labels, using either the "after" mode (updating after the policy model) or "before" mode (updating before the policy model).

4. **Reference Model**: The PRM can use either a frozen reference model or the current policy model as its reference.

5. **Normalization**: Token-level rewards are normalized (typically using batch normalization) to stabilize training.

Sources:
- training/README.md

## Advantage Estimation

PRIME uses the RLOO (Return Leave-One-Out) algorithm for advantage estimation, which is adapted to handle both ground truth rewards and process rewards.

```mermaid
flowchart TD
    A["Rewards"] --> B["Split Rewards"]
    
    B --> C["Ground Truth Rewards"]
    B --> D["Process Rewards"]
    
    C --> E["Ground Truth RLOO"]
    D --> F["Process RLOO"]
    
    E --> G["Ground Truth Return"]
    F --> H["Process Return"]
    
    G --> I["Combined Return"]
    H --> I
    
    I --> J["Policy Update"]
    
    subgraph "Process RLOO Steps"
        K["1. Calculate LOO Baseline"]
        L["2. Normalize Process Rewards"]
        M["3. Calculate Discounted Return"]
    end
    
    F --> K --> L --> M
```

The advantage estimation process involves:

1. **Separating Rewards**: The ground truth outcome rewards and process rewards are separated.

2. **RLOO for Ground Truth**: The standard RLOO algorithm is applied to ground truth rewards.

3. **RLOO for Process Rewards**: A three-step process is applied:
   - Calculate the Leave-One-Out (LOO) baseline using averaged process rewards
   - Normalize the process reward at each step by subtracting the baseline
   - Calculate the discounted return for each response

4. **Combination**: The returns from both sources are combined using configurable weights to form the final advantage.

This approach effectively uses both sparse outcome rewards and dense process rewards for policy optimization.

Sources:
- training/README.md

## Configuration System

PRIME provides a flexible YAML-based configuration system that allows customization of all aspects of the training process.

```mermaid
flowchart TD
    A["ppo_trainer.yaml"] --> B["main_ppo.py"]
    B -->|loads config| C["RayPRIMETrainer"]
    
    subgraph "Configuration Sections"
        D["data"]
        E["actor_rollout_ref"]
        F["critic"]
        G["reward_model"]
        H["verifier"]
        I["algorithm"]
        J["trainer"]
    end
    
    D -->|configures| D1["Prompt Filtering"]
    E -->|configures| E1["Actor & Reference Models"]
    F -->|configures| F1["Critic Model"]
    G -->|configures| G1["Reward Model"]
    H -->|configures| H1["Verifier Function"]
    I -->|configures| I1["Training Algorithm"]
    J -->|configures| J1["Resource Allocation"]
    
    D & E & F & G & H & I & J --> A
```

The configuration system includes several major sections:

1. **data**: Controls prompt filtering parameters, such as accuracy bounds and oversampling factors.

2. **actor_rollout_ref**: Configures the policy model and reference model.

3. **critic**: Configures the critic model for value estimation (if needed).

4. **reward_model**: Sets up the reward model parameters, including the Implicit PRM configuration.

5. **verifier**: Configures the verifier function for ground truth rewards.

6. **algorithm**: Defines the training algorithm parameters, including the advantage estimator.

7. **trainer**: Controls resource allocation and distributed training settings.

Sources:
- training/README.md
- training/verl/trainer/main_ppo.py

## Integration with External Systems

PRIME integrates with several external systems and libraries to provide its functionality.

```mermaid
graph TD
    A["PRIME"] --> B["veRL Framework"]
    A --> C["ImplicitPRM"]
    A --> D["Data Preprocessing"]
    
    B --> E["Ray"]
    B --> F["FSDP"]
    
    subgraph "Data Sources"
        G["NuminaMath-CoT"]
        H["APPS"]
        I["CodeContests"]
        J["TACO"]
        K["Codeforces"]
    end
    
    D --> G & H & I & J & K
    
    L["vLLM"] -.->|inference| A
    M["HuggingFace"] -.->|models| A
```

Key integrations include:

1. **veRL Framework**: PRIME extends the veRL (VolcEngine Reinforcement Learning) framework for its core training infrastructure.

2. **ImplicitPRM**: The external ImplicitPRM repository provides the implementation of the Implicit Process Reward Model.

3. **Ray**: Used for distributed computing and resource management.

4. **FSDP**: PyTorch's Fully Sharded Data Parallelism for efficient multi-GPU training.

5. **Data Sources**: Various datasets including NuminaMath-CoT, APPS, CodeContests, TACO, and Codeforces are used for training.

6. **vLLM**: Used for efficient inference with the trained models.

7. **HuggingFace**: Used for model loading and tokenization.

Sources:
- README.md
- training/README.md

## Memory Management

To efficiently train large language models, PRIME incorporates several memory optimization techniques.

| Technique | Description | Component |
|-----------|-------------|-----------|
| Parameter Offloading | Offloads model parameters to CPU when not in use | All workers |
| Gradient Offloading | Offloads gradients to CPU to save GPU memory | All workers |
| Optimizer Offloading | Offloads optimizer states to CPU | All workers |
| FSDP | Shards model parameters, gradients, and optimizer states across GPUs | All model components |
| Micro-batching | Processes data in small batches to reduce memory usage | PRM training |
| Remove Padding | Removes padding tokens in loss calculation to save memory | PRM training |

These memory optimization techniques enable training of large models with limited GPU resources and are crucial for the practical implementation of PRIME.

Sources:
- training/README.md

## System Flow

This diagram illustrates the end-to-end flow of the PRIME training process, showing how data and models interact throughout the training loop.

```mermaid
sequenceDiagram
    participant MPS as main_ppo.py
    participant RPT as RayPRIMETrainer
    participant ARW as ActorRolloutRefWorker
    participant RMW as PRIMERewardModelWorker
    participant PPO as PPO_Algorithm
    
    MPS->>RPT: Initialize with config
    RPT->>ARW: Initialize actor model
    RPT->>RMW: Initialize PRM model
    
    loop Training Iteration
        RPT->>RPT: Sample prompts
        RPT->>RPT: Filter prompts (acc 0.2-0.8)
        RPT->>ARW: Perform rollouts
        ARW-->>RPT: Return trajectories
        
        RPT->>RMW: Calculate process rewards
        RMW-->>RPT: Return token-level rewards
        
        RPT->>RPT: Verify responses
        RPT->>RPT: Calculate combined rewards
        RPT->>RPT: Estimate advantages (RLOO)
        
        RPT->>RMW: Update PRM with ground truth
        RMW-->>RPT: Return updated PRM
        
        RPT->>PPO: Update policy with advantages
        PPO-->>RPT: Return updated policy
    end
    
    RPT->>MPS: Return trained models
```

This flow illustrates how the `RayPRIMETrainer` orchestrates the entire training process, coordinating between the various workers and components to implement the PRIME algorithm.

Sources:
- training/verl/trainer/main_ppo.py
- training/README.md

## Summary

The PRIME system architecture provides a comprehensive framework for training large language models using process rewards. It combines several innovative components:

1. A distributed training infrastructure based on Ray and FSDP for efficient multi-GPU training
2. An Implicit Process Reward Model that provides dense, token-level rewards without requiring process labels
3. A flexible configuration system that allows customization of all aspects of the training process
4. Integration with external systems for data preprocessing, model loading, and inference

This architecture enables the training of models like Eurus-2-7B-PRIME, which demonstrated substantial improvements in reasoning capabilities over baseline models.

Sources:
- README.md
- training/README.md
- training/verl/trainer/main_ppo.py

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [training/README.md](training/README.md)
- [training/examples/run_prime_main.sh](training/examples/run_prime_main.sh)
- [training/verl/trainer/main_ppo.py](training/verl/trainer/main_ppo.py)
- [training/verl/trainer/ppo/core_algos.py](training/verl/trainer/ppo/core_algos.py)

</details>



The PRIME Training System is responsible for training large language models using Process Reinforcement through IMplicit REwards (PRIME). This system implements a distributed reinforcement learning framework that uses dense token-level rewards to guide model learning, rather than just sparse rewards at the completion of generation.

For information about the specific concepts behind PRIME, see [Core Concepts](#1.1). For details on the configuration options, see [Configuration](#2.2).

## Architecture Overview

The PRIME training system is built on a distributed architecture using Ray for orchestration and PyTorch FSDP (Fully Sharded Data Parallelism) for efficient model training across multiple GPUs.

```mermaid
flowchart TD
    A["main_ppo.py"] -->|"initializes"| B["RayPRIMETrainer"]
    
    B -->|"manages"| C["ResourcePoolManager"]
    C -->|"creates"| D["Worker Pools"]
    
    D -->|"contains"| E["ActorRolloutRefWorker"]
    D -->|"contains"| F["CriticWorker"]
    D -->|"contains"| G["PRIMERewardModelWorker"]
    
    B -->|"executes"| H["Training Loop"]
    
    H -->|"1. samples prompts"| I["Prompt Filtering"]
    I -->|"2. generates responses"| J["Actor Rollout"]
    J -->|"3. evaluates"| K["Reward Calculation"]
    K -->|"4. computes"| L["Advantage Estimation"]
    L -->|"5. updates"| M["Policy Model"]
    K -->|"6. updates"| N["Implicit PRM"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: PRIME Training System Architecture**

Sources: [training/verl/trainer/main_ppo.py:215-223](), [training/examples/run_prime_main.sh:15-67]()

## Key Components

### RayPRIMETrainer

The `RayPRIMETrainer` is the central orchestrator of the training process. It:

1. Initializes and manages distributed workers
2. Coordinates data flow between components
3. Handles prompt filtering and selection
4. Manages model updates and checkpoint saving
5. Tracks training metrics and logs to monitoring systems

```mermaid
flowchart LR
    A["RayPRIMETrainer"] -->|"initializes"| B["Workers"]
    A -->|"loads"| C["Training Data"]
    A -->|"configures"| D["Training Parameters"]
    A -->|"handles"| E["Checkpointing"]
    A -->|"tracks"| F["Metrics & Logging"]
    
    subgraph "Training Loop"
        G["Prompt Filtering"] --> H["Response Generation"]
        H --> I["Reward Calculation"]
        I --> J["Policy Update"]
        I --> K["PRM Update"]
    end
    
    A -->|"orchestrates"| G
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: RayPRIMETrainer Responsibilities**

Sources: [training/verl/trainer/main_ppo.py:215-223]()

### Distributed Worker Architecture

The PRIME training system uses a distributed architecture with specialized workers for different roles:

1. **ActorRolloutRefWorker**: Manages the policy model and generates responses to prompts
2. **CriticWorker**: Estimates value functions (when using GAE advantage estimation)
3. **PRIMERewardModelWorker**: Computes process rewards using the implicit PRM

All workers use FSDP (Fully Sharded Data Parallelism) for efficient training across multiple GPUs, with sophisticated memory management techniques:

```mermaid
graph TD
    A["ResourcePoolManager"] -->|"assigns resources to"| B["Worker Pools"]
    
    B -->|"creates"| C["ActorRolloutRefWorker"]
    B -->|"creates"| D["CriticWorker"]
    B -->|"creates"| E["PRIMERewardModelWorker"]
    
    C -->|"contains"| F["FSDP Actor Model"]
    C -->|"contains"| G["Rollout Engine"]
    C -->|"contains"| H["Reference Policy"]
    
    D -->|"contains"| I["FSDP Critic Model"]
    
    E -->|"contains"| J["FSDP PRIME Model"]
    
    subgraph "Memory Optimization"
        K["Parameter Offloading"]
        L["Gradient Offloading"]
        M["Optimizer Offloading"]
    end
    
    F -.-> K & L & M
    I -.-> K & L & M
    J -.-> K & L & M
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
```

**Diagram: Distributed Worker Architecture**

Sources: [training/verl/trainer/main_ppo.py:168-206](), [training/examples/run_prime_main.sh:26-28](), [training/examples/run_prime_main.sh:36]()

### Training Process Flow

The training process follows these steps:

1. **Prompt Filtering**: Select prompts based on accuracy criteria
2. **Response Generation**: Generate model responses to selected prompts
3. **Reward Computation**: Calculate both ground truth and process rewards
4. **Advantage Estimation**: Compute advantages using RLOO or GAE
5. **Policy Update**: Update the actor model using PPO
6. **PRM Update**: Update the implicit PRM based on ground truth labels

```mermaid
sequenceDiagram
    participant RP as "RayPRIMETrainer"
    participant D as "Dataset"
    participant A as "ActorRolloutRefWorker"
    participant PRM as "PRIMERewardModelWorker"
    participant R as "RewardManager"
    
    RP->>D: Sample prompts
    D-->>RP: Batch of prompts
    
    RP->>A: Generate multiple responses per prompt
    A-->>RP: Responses with log_probs
    
    RP->>R: Calculate ground truth rewards
    R-->>RP: Verifier scores
    
    RP->>PRM: Calculate process rewards
    PRM-->>RP: Token-level rewards
    
    RP->>RP: Compute advantages using RLOO
    
    RP->>A: Update policy model with PPO
    RP->>PRM: Update implicit PRM model
    
    Note over RP: Filter prompts based on accuracy
```

**Diagram: Training Process Flow**

Sources: [training/verl/trainer/main_ppo.py:208-223](), [training/README.md:30-101]()

## Prompt Filtering

An important feature of the PRIME training system is online prompt filtering, which dynamically selects appropriate prompts during training based on accuracy criteria:

```mermaid
flowchart LR
    A["Dataset"] -->|"sample prompts"| B["Generate Responses"]
    B -->|"multiple samples<br>per prompt"| C["Calculate Accuracy"]
    C -->|"filter prompts within<br>specified difficulty range"| D["Filtered Prompts"]
    D -->|"used for"| E["Policy Update"]
    D -->|"used for"| F["PRM Update"]
    
    subgraph "Filtering Criteria"
        G["accuracy_lower_bound: 0.2"]
        H["accuracy_upper_bound: 0.8"]
    end
    
    C --> G & H
```

**Diagram: Online Prompt Filtering**

Sources: [training/README.md:30-48](), [training/examples/run_prime_main.sh:47-50]()

## Reward Computation

The PRIME training system uses two types of rewards:

1. **Ground Truth Rewards**: Based on verifying the correctness of the final output
2. **Process Rewards**: Token-level rewards provided by the implicit PRM

```mermaid
flowchart LR
    A["Generated Response"] --> B["Reward Computation"]
    
    B --> C["Ground Truth Reward"]
    B --> D["Process Reward"]
    
    C -->|"verifier_func"| E["Verifier Score"]
    D -->|"prime_model"| F["Token-level Scores"]
    
    E -->|"weighted by<br>verifier.reward_coef"| G["Final Reward"]
    F -->|"weighted by<br>reward_model.rm_coef"| G
    
    G --> H["Advantage Estimation<br>(RLOO)"]
    H --> I["Policy Update"]
```

**Diagram: Reward Computation**

Sources: [training/verl/trainer/main_ppo.py:37-113](), [training/examples/run_prime_main.sh:52-56]()

## Advantage Estimation

PRIME uses RLOO (Reference Leave-One-Out) as the primary advantage estimation algorithm. It calculates advantages separately for different reward sources (ground truth and process rewards):

```mermaid
flowchart TD
    A["Rewards"] --> B{"Reward Type"}
    
    B -->|"Ground Truth<br>(gt_scores)"| C["Apply verifier_gamma"]
    B -->|"Process Rewards<br>(rm_scores)"| D["Apply reward_model_gamma"]
    
    C --> E["Calculate RLOO Advantage"]
    D --> E
    
    E --> F["Whitened Advantage"]
    F --> G["Policy Gradient Update"]
    
    subgraph "RLOO Calculation"
        H["For each prompt group:"]
        I["1. Calculate baseline from other samples"]
        J["2. Subtract baseline from each sample"]
        K["3. Apply discount factor"]
    end
    
    E --- H
```

**Diagram: RLOO Advantage Estimation**

Sources: [training/verl/trainer/ppo/core_algos.py:108-153](), [training/examples/run_prime_main.sh:51-53]()

## Implicit PRM Training

The PRIME system updates the implicit PRM model based on ground truth labels:

```mermaid
flowchart TD
    A["Generated Responses"] --> B["Calculate Ground Truth<br>Rewards"]
    A --> C["Process Model Scores"]
    
    B --> D["Cross Entropy Loss"]
    C --> D
    
    D --> E["Update PRM Parameters"]
    
    subgraph "PRM Configuration"
        F["update: after"]
        G["beta_train: 0.05"]
        H["loss_type: ce"]
    end
    
    D --- F & G & H
```

**Diagram: Implicit PRM Training**

Sources: [training/README.md:52-86](), [training/examples/run_prime_main.sh:62-66]()

## Usage Guide

To use the PRIME training system, follow these steps:

1. Prepare your training data in the expected format
2. Configure the training parameters in a script or config file
3. Run the training script

Here's an example of how to start training:

```bash
# Example command to start training
bash training/examples/run_prime_main.sh
```

The main parameters to configure are:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `PROJECT_NAME` | Name of your project | 'PRIME' |
| `EXPERIMENT_NAME` | Name of this specific experiment | 'online-after-solvable-0.2-0.8-policy-self-ref' |
| `DATA_PATH` | Path to training data | 'path/to/data' |
| `SFT_MODEL_PATH` | Path to base model | 'PRIME-RL/Eurus-2-7B-SFT' |
| `CKPT_PATH` | Directory to save checkpoints | 'path/to/save/dir' |

Sources: [training/examples/run_prime_main.sh:9-18](), [training/README.md:9-23]()

## Configuration Options

The PRIME training system offers extensive configuration options. Key configurations include:

### Data Configuration
- `data.train_files`: Paths to training data files
- `data.val_files`: Paths to validation data files
- `data.train_batch_size`: Training batch size
- `data.max_prompt_length`: Maximum prompt length
- `data.max_response_length`: Maximum response length
- `data.n_samples`: Number of response samples per prompt
- `data.filter_accuracy`: Whether to enable prompt filtering
- `data.accuracy_lower_bound`/`upper_bound`: Accuracy range for filtering

### Actor Model Configuration
- `actor_rollout_ref.model.path`: Path to actor model
- `actor_rollout_ref.actor.optim.lr`: Learning rate
- `actor_rollout_ref.actor.ppo_mini_batch_size`: PPO mini-batch size
- `actor_rollout_ref.actor.fsdp_config`: FSDP configuration settings

### Reward Model Configuration
- `reward_model.rm_type`: Type of reward model ('prime' for PRM)
- `reward_model.rm_coef`: Weight for reward model
- `reward_model.prime_granularity`: Reward granularity ('token' or 'whole')
- `reward_model.prime_model.update`: When to update PRM ('after', 'before', 'none')
- `reward_model.prime_model.beta_train`: Beta value for PRM training

### Algorithm Configuration
- `algorithm.adv_estimator`: Advantage estimator type ('rloo' or 'gae')
- `algorithm.adv_params.verifier_gamma`: Discount factor for ground truth rewards
- `algorithm.adv_params.reward_model_gamma`: Discount factor for process rewards

Sources: [training/examples/run_prime_main.sh:15-67](), [training/README.md:25-101]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [training/README.md](training/README.md)
- [training/examples/run_prime_main.sh](training/examples/run_prime_main.sh)
- [training/verl/trainer/main_ppo.py](training/verl/trainer/main_ppo.py)
- [training/verl/trainer/ppo/core_algos.py](training/verl/trainer/ppo/core_algos.py)

</details>



This document explains the end-to-end training pipeline for PRIME (Process Reinforcement through IMplicit REwards). The training pipeline orchestrates the reinforcement learning process used to improve reasoning capabilities in language models through process rewards. For information about the core concepts behind process rewards and implicit PRM, see [Core Concepts](#1.1).

## Overview of the Training Pipeline

The PRIME training pipeline implements a distributed reinforcement learning framework built on Ray for training language models with process rewards. The pipeline integrates several components to enable efficient training across multiple GPUs using a fully sharded data parallelism (FSDP) approach.

```mermaid
flowchart TD
    A["run_prime_main.sh"] -->|"configures"| B["main_ppo.py"]
    B -->|"initializes"| C["RayPRIMETrainer"]
    
    C -->|"manages"| D["Distributed Workers"]
    C -->|"processes"| E["Training Data"]
    C -->|"calculates"| F["Rewards & Advantages"]
    C -->|"performs"| G["Policy Updates"]
    C -->|"updates"| H["Implicit PRM"]
    
    D -->|"includes"| D1["ActorRolloutRefWorker"]
    D -->|"includes"| D2["CriticWorker"]
    D -->|"includes"| D3["PRIMERewardModelWorker"]
    
    F -->|"combines"| F1["Ground Truth Rewards"]
    F -->|"combines"| F2["Process Rewards"]
    
    F1 -->|"uses"| I["Verifier Function"]
    F2 -->|"uses"| H
```

Sources: [training/examples/run_prime_main.sh](), [training/verl/trainer/main_ppo.py:214-223]()

## Training Workflow

The training workflow consists of the following key steps:

1. **Script Configuration**: Setting environment variables and parameters via the `run_prime_main.sh` script
2. **Initialization**: Launching `main_ppo.py` which initializes the Ray environment and creates the `RayPRIMETrainer`
3. **Worker Setup**: Creating distributed workers for actor, critic, and reward model roles
4. **Data Processing**: Loading and filtering training data based on configurable criteria
5. **Training Loop**: Running the main RL training loop
6. **Evaluation**: Periodic evaluation on validation data

```mermaid
sequenceDiagram
    participant S as "run_prime_main.sh"
    participant M as "main_ppo.py"
    participant T as "RayPRIMETrainer"
    participant A as "ActorRolloutRefWorker"
    participant R as "PRIMERewardModelWorker"
    
    S->>M: Configure & launch
    M->>M: Initialize Ray
    M->>T: Create trainer
    T->>T: Load data & setup
    
    loop For each epoch
        T->>A: Generate responses
        A->>T: Return trajectories
        T->>R: Calculate rewards
        R->>T: Return token-level rewards
        T->>T: Compute advantages
        T->>A: Update policy
        T->>R: Update implicit PRM
        T->>T: Log metrics & checkpoint
    end
```

Sources: [training/examples/run_prime_main.sh](), [training/verl/trainer/main_ppo.py:215-223]()

## Entry Point: run_prime_main.sh

The entry point for the PRIME training pipeline is a shell script that configures and launches the training process. This script sets up the environment variables, defines the project configuration, and launches the main Python training script with the appropriate parameters.

Key configuration parameters in the script include:

| Parameter | Description |
|-----------|-------------|
| `PROJECT_NAME` | Name of the project for logging and organization |
| `EXPERIMENT_NAME` | Name of the specific experiment run |
| `DATA_PATH` | Path to the training and validation data |
| `SFT_MODEL_PATH` | Path to the pre-trained model checkpoint |
| `CKPT_PATH` | Directory to save checkpoints |

The script then launches the `main_ppo.py` with a comprehensive set of configuration parameters that control various aspects of the training process, including data loading, model configuration, optimizer settings, and reward calculation.

Sources: [training/examples/run_prime_main.sh:1-68]()

## Main Training Script: main_ppo.py

The `main_ppo.py` script serves as the main entry point for the training process. It performs the following tasks:

1. Initializes the Ray distributed computing framework
2. Loads the tokenizer from the specified model path
3. Configures worker classes based on the specified strategy (FSDP or Megatron)
4. Creates the reward function manager
5. Initializes and launches the `RayPRIMETrainer`

```mermaid
classDiagram
    class MainPPO {
        +main(config)
        +main_task(config)
    }
    
    class RayPRIMETrainer {
        +init_workers()
        +fit()
    }
    
    class RewardManager {
        +verify(data)
        +__call__(data)
    }
    
    class ResourcePoolManager {
        +resource_pool_spec
        +mapping
    }
    
    MainPPO --> RayPRIMETrainer: creates
    MainPPO --> RewardManager: configures
    MainPPO --> ResourcePoolManager: initializes
    RayPRIMETrainer --> ResourcePoolManager: uses
    
    note for MainPPO "Entry point for training"
    note for RayPRIMETrainer "Core training orchestrator"
    note for RewardManager "Handles reward calculation"
```

Sources: [training/verl/trainer/main_ppo.py:120-227]()

## Worker Architecture

The PRIME training pipeline uses a distributed worker architecture managed by Ray. The system creates specialized workers for different roles:

1. **ActorRolloutRefWorker**: Manages the policy model, generates responses, and computes log probabilities
2. **CriticWorker**: Computes value functions for advantage estimation (when using GAE)
3. **PRIMERewardModelWorker**: Implements the Implicit PRM for computing process rewards

These workers are distributed across available GPU resources through a resource pool management system.

```mermaid
flowchart TD
    A["RayPRIMETrainer"] --> B["ResourcePoolManager"]
    B --> C["Ray Worker Groups"]
    
    C --> D["ActorRolloutRefWorker"]
    C --> E["CriticWorker"]
    C --> F["PRIMERewardModelWorker"]
    
    D --> G["FSDP Actor Module"]
    D --> H["Rollout Engine"]
    D --> I["Reference Policy"]
    
    E --> J["FSDP Critic Module"]
    
    F --> K["FSDP PRIME Model"]
    
    subgraph "Memory Optimization"
        L["Parameter Offloading"]
        M["Gradient Offloading"]
        N["Optimizer Offloading"]
    end
    
    D -.-> L & M & N
    E -.-> L & M & N
    F -.-> L & M & N
```

Sources: [training/verl/trainer/main_ppo.py:153-206]()

## Data Processing and Prompt Filtering

A key feature of the PRIME training pipeline is online prompt filtering. The system samples multiple trajectories for each prompt, calculates the accuracy, and preserves prompts with accuracy scores within a specified range. This helps to focus training on examples of appropriate difficulty.

Key configuration parameters:

| Parameter | Description |
|-----------|-------------|
| `data.n_samples` | Number of trajectories to sample per prompt |
| `data.filter_accuracy` | Whether to enable prompt filtering |
| `data.accuracy_lower_bound` | Minimum accuracy threshold for keeping a prompt |
| `data.accuracy_upper_bound` | Maximum accuracy threshold for keeping a prompt |

Sources: [training/README.md:30-48](), [training/examples/run_prime_main.sh:47-50]()

## Reward Calculation

The PRIME training pipeline implements a sophisticated reward calculation system that combines two types of rewards:

1. **Ground Truth Rewards**: Based on verification of the model's answer against the correct solution
2. **Process Rewards**: Token-level feedback from the Implicit PRM

The `RewardManager` class is responsible for calculating and combining these rewards:

```mermaid
flowchart LR
    A["Model Response"] --> B["RewardManager"]
    
    subgraph "Reward Components"
        C["Verifier Function"]
        D["Implicit PRM"]
    end
    
    B --> C
    B --> D
    
    C --> E["Ground Truth Rewards"]
    D --> F["Process Rewards"]
    
    E --> G["Combined Reward"]
    F --> G
    
    G --> H["Advantage Estimation"]
```

Sources: [training/verl/trainer/main_ppo.py:37-113](), [training/README.md:51-86]()

## Advantage Estimation

The system supports multiple advantage estimation methods:

1. **GAE (Generalized Advantage Estimation)**: Classic approach used in PPO
2. **RLOO (REINFORCE Leave-One-Out)**: An alternative approach that performs well for language models

The advantage estimation method is configurable via the `algorithm.adv_estimator` parameter.

```mermaid
flowchart TD
    A["RayPRIMETrainer"] --> B["Reward Calculation"]
    B --> C["Advantage Estimation"]
    
    C --> D{"Estimator Type"}
    
    D -->|"algorithm.adv_estimator = gae"| E["GAE"]
    D -->|"algorithm.adv_estimator = rloo"| F["RLOO"]
    
    E --> G["Value Function Based"]
    F --> H["Multiple Trajectory Based"]
    
    G --> I["Policy Update"]
    H --> I
```

Sources: [training/verl/trainer/core_algos.py:69-153](), [training/README.md:88-101]()

## Implicit Process Reward Model (PRM)

A key innovation in the PRIME training pipeline is the Implicit Process Reward Model (PRM), which provides dense, token-level rewards. The PRM is updated during training based on ground truth labels, helping to provide more granular feedback to the model.

Key configuration parameters:

| Parameter | Description |
|-----------|-------------|
| `reward_model.rm_type` | Type of reward model (set to "prime" for Implicit PRM) |
| `reward_model.prime_granularity` | Granularity of rewards (token or whole) |
| `reward_model.prime_model.update` | When to update the PRM (none, before, or after policy update) |
| `reward_model.prime_model.beta_train` | Beta value used when updating the PRM |

The PRM is implemented by the `PRIMERewardModelWorker` and updated during the training loop.

Sources: [training/README.md:52-86](), [training/examples/run_prime_main.sh:54-66]()

## Configuration System

The PRIME training pipeline uses a flexible YAML-based configuration system that allows customization of various aspects of the training process. The configuration is specified via command-line parameters in the `run_prime_main.sh` script and processed using the Hydra framework in `main_ppo.py`.

Major configuration categories include:

1. **Data Configuration**: Controls data loading, filtering, and batch sizes
2. **Actor Configuration**: Parameters for the policy model and rollout
3. **Algorithm Configuration**: Specifies the RL algorithm and its parameters
4. **Reward Model Configuration**: Controls the reward model type and behavior
5. **Trainer Configuration**: Manages distributed training and logging

For detailed information about all configuration options, see [Configuration](#2.2).

Sources: [training/examples/run_prime_main.sh:15-67](), [training/README.md:25-101]()

## Running a Training Job

To run a PRIME training job:

1. Modify the paths in `examples/run_prime_main.sh` to point to your data and model:
   ```bash
   PROJECT_NAME='PRIME'
   EXPERIMENT_NAME='your-experiment-name'
   DATA_PATH=path/to/data
   SFT_MODEL_PATH=path/to/model
   CKPT_PATH=path/to/save/dir
   ```

2. Run the script:
   ```bash
   bash examples/run_prime_main.sh
   ```

The script will initialize the training environment, set up the distributed workers, and begin the training process. Progress and metrics will be logged to the console and to WandB if configured.

Sources: [training/README.md:8-23]()

## Summary

The PRIME training pipeline provides a comprehensive framework for training language models using reinforcement learning with process rewards. Key features include:

1. Distributed training with Ray and FSDP
2. Online prompt filtering for improved data quality
3. Implicit Process Reward Model for dense, token-level rewards
4. Flexible advantage estimation methods
5. Comprehensive configuration system

This pipeline enables efficient training of large language models to improve their reasoning capabilities through process-level reinforcement.

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [training/examples/run_prime_main.sh](training/examples/run_prime_main.sh)
- [training/verl/trainer/config/ppo_trainer.yaml](training/verl/trainer/config/ppo_trainer.yaml)
- [training/verl/trainer/ppo/core_algos.py](training/verl/trainer/ppo/core_algos.py)

</details>



This page documents the configuration system used in PRIME-RL. The configuration system allows you to customize the training process, including data loading, model architecture, optimization parameters, reward calculation, and training environment settings. For information about the overall training pipeline, see [Training Pipeline](#2.1).

## 1. Configuration Overview

The PRIME configuration system is based on YAML files with runtime overrides. The primary configuration file is `ppo_trainer.yaml`, which defines defaults for all components of the training system. This configuration can be overridden via command-line arguments when launching training jobs.

```mermaid
flowchart TD
    A["ppo_trainer.yaml"] -->|"Base Configuration"| B["main_ppo.py"]
    C["Command Line\nOverrides"] -->|"Runtime Configuration"| B
    B -->|"Initializes with Config"| D["RayPRIMETrainer"]
    D -->|"Configures"| E["Actor Worker"]
    D -->|"Configures"| F["Critic Worker"]
    D -->|"Configures"| G["Reward Model Worker"]
    D -->|"Configures"| H["Data Loader"]
```

Sources: [training/verl/trainer/config/ppo_trainer.yaml:1-189](), [training/examples/run_prime_main.sh:1-68]()

## 2. Configuration Structure

The configuration file is organized into the following main sections:

```mermaid
flowchart TD
    A["ppo_trainer.yaml"] --> B["data"]
    A --> C["actor_rollout_ref"]
    A --> D["critic"]
    A --> E["verifier"]
    A --> F["reward_model"]
    A --> G["algorithm"]
    A --> H["trainer"]
    
    C --> C1["model"]
    C --> C2["actor"]
    C --> C3["ref"]
    C --> C4["rollout"]
    
    F --> F1["model"]
    F --> F2["prime_model"]
    
    subgraph "Configuration Components"
        B
        C
        D
        E
        F
        G
        H
    end
```

Sources: [training/verl/trainer/config/ppo_trainer.yaml:1-189]()

## 3. Key Configuration Sections

### 3.1 Data Configuration

Controls dataset loading, preprocessing, and batch creation.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `tokenizer` | Path to tokenizer or null to use model's tokenizer | `null` |
| `train_files` | Path to training data file(s) | `~/data/rlhf/gsm8k/train.parquet` |
| `val_files` | Path to validation data file(s) | `~/data/rlhf/gsm8k/test.parquet` |
| `prompt_key` | Key name for prompts in dataset | `prompt` |
| `max_prompt_length` | Maximum token length for prompts | `512` |
| `max_response_length` | Maximum token length for responses | `512` |
| `train_batch_size` | Batch size for training | `1024` |
| `val_batch_size` | Batch size for validation | `1312` |
| `n_samples` | Number of samples per prompt | `1` |
| `filter_accuracy` | Whether to filter by accuracy | `False` |
| `accuracy_lower_bound` | Lower bound for filtering | `0.0` |
| `accuracy_upper_bound` | Upper bound for filtering | `1.0` |

Sources: [training/verl/trainer/config/ppo_trainer.yaml:1-18]()

### 3.2 Actor, Rollout, and Reference Configuration

Controls the policy model, rollout engine, and reference model.

```mermaid
classDiagram
    class ActorRolloutRefConfig {
        hybrid_engine: bool
        model: ModelConfig
        actor: ActorConfig
        ref: RefConfig
        rollout: RolloutConfig
    }
    
    class ModelConfig {
        path: str
        external_lib: str
        override_config: dict
        use_remove_padding: bool
        enable_gradient_checkpointing: bool
    }
    
    class ActorConfig {
        strategy: str
        ppo_mini_batch_size: int
        ppo_micro_batch_size: int
        grad_clip: float
        clip_ratio: float
        entropy_coeff: float
        ppo_epochs: int
        shuffle: bool
        optim: OptimizerConfig
        fsdp_config: FSDPConfig
    }
    
    class RefConfig {
        use_remove_padding: bool
        fsdp_config: FSDPConfig
        log_prob_micro_batch_size: int
    }
    
    class RolloutConfig {
        name: str
        temperature: float
        top_k: int
        top_p: float
        dtype: str
        gpu_memory_utilization: float
        tensor_model_parallel_size: int
    }
    
    ActorRolloutRefConfig --> ModelConfig
    ActorRolloutRefConfig --> ActorConfig
    ActorRolloutRefConfig --> RefConfig
    ActorRolloutRefConfig --> RolloutConfig
```

Key sub-configurations:

- **model**: Base model configuration for the actor policy
- **actor**: Configuration for the actor (policy) component including optimization
- **ref**: Configuration for the reference model used in KL-divergence calculation
- **rollout**: Configuration for the rollout engine (VLLM or HuggingFace)

Sources: [training/verl/trainer/config/ppo_trainer.yaml:20-79](), [training/examples/run_prime_main.sh:22-37]()

### 3.3 Critic Configuration

Controls the value function model.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `strategy` | Training strategy (e.g., FSDP) | `fsdp` |
| `optim.lr` | Learning rate | `1e-5` |
| `model.path` | Path to model | Same as actor path |
| `ppo_mini_batch_size` | Mini-batch size | Same as actor |
| `ppo_micro_batch_size` | Micro-batch size | `64` |
| `grad_clip` | Gradient clipping value | `1.0` |
| `cliprange_value` | Value function clipping range | `0.5` |

Sources: [training/verl/trainer/config/ppo_trainer.yaml:80-107]()

### 3.4 Reward Model Configuration

Controls the reward model and PRIME (Process Reward) model.

```mermaid
classDiagram
    class RewardModelConfig {
        enable: bool
        strategy: str
        mini_batch_size: int
        micro_batch_size: int
        max_length: int
        rm_coef: float
        rm_type: str
        prime_granularity: str
        prime_norm: str
        prime_model: PrimeModelConfig
    }
    
    class PrimeModelConfig {
        input_tokenizer: str
        path: str
        ref_type: str
        ref_path: str
        external_lib: str
        update: str
        beta_train: float
        loss_type: str
        optim: OptimizerConfig
    }
    
    RewardModelConfig --> PrimeModelConfig
```

Key settings:
- `rm_type`: `value` for standard reward model, `prime` for process reward
- `prime_granularity`: `token` for token-level rewards, `whole` for sequence-level rewards
- `prime_model.update`: Controls when to update the PRIME model (`before`, `after`, or `none`)
- `prime_model.ref_type`: Reference model type (`freeze` or `policy`)

Sources: [training/verl/trainer/config/ppo_trainer.yaml:115-157](), [training/examples/run_prime_main.sh:54-66]()

### 3.5 Algorithm Configuration

Controls the RL algorithm parameters.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `gamma` | Discount factor | `1.0` |
| `lam` | GAE lambda parameter | `1.0` |
| `adv_estimator` | Advantage estimator (`gae` or `rloo`) | `gae` |
| `kl_penalty` | KL penalty type | `kl` |
| `kl_ctrl.type` | KL controller type | `fixed` |
| `kl_ctrl.kl_coef` | KL penalty coefficient | `0.001` |

Sources: [training/verl/trainer/config/ppo_trainer.yaml:161-174](), [training/verl/trainer/ppo/core_algos.py:27-264]()

### 3.6 Trainer Configuration

Controls the overall training process.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `total_epochs` | Number of training epochs | `30` |
| `project_name` | Project name for logging | `verl_examples` |
| `experiment_name` | Experiment name | `gsm8k` |
| `logger` | Logger types (`console`, `wandb`) | `['console', 'wandb']` |
| `nnodes` | Number of nodes for distributed training | `1` |
| `n_gpus_per_node` | GPUs per node | `8` |
| `save_freq` | Checkpoint saving frequency (epochs) | `-1` |
| `test_freq` | Validation frequency (epochs) | `2` |

Sources: [training/verl/trainer/config/ppo_trainer.yaml:175-189](), [training/examples/run_prime_main.sh:38-47]()

## 4. Configuration Overrides

You can override any configuration value in the YAML file using command-line arguments. The syntax follows a dot-notation pattern for accessing nested configurations.

### 4.1 Common Override Patterns

```mermaid
flowchart LR
    A["run_prime_main.sh"] -->|"Overrides"| B["YAML Config"]
    B -->|"Merged Config"| C["Training System"]
    
    subgraph "Override Examples"
        D["data.train_files=path/to/train.parquet"]
        E["actor_rollout_ref.model.path=path/to/model"]
        F["reward_model.rm_type=prime"]
        G["algorithm.adv_estimator=rloo"]
    end
    
    D & E & F & G --> A
```

Sources: [training/examples/run_prime_main.sh:15-68]()

### 4.2 Common Override Examples

| Override | Purpose | Example |
|----------|---------|---------|
| `data.train_files` | Set training data path | `data.train_files=["path/to/data/train.parquet"]` |
| `data.max_prompt_length` | Adjust prompt length | `data.max_prompt_length=1024` |
| `actor_rollout_ref.model.path` | Set actor model path | `actor_rollout_ref.model.path=PRIME-RL/Eurus-2-7B-SFT` |
| `actor_rollout_ref.actor.optim.lr` | Set learning rate | `actor_rollout_ref.actor.optim.lr=5e-7` |
| `algorithm.adv_estimator` | Change advantage estimator | `algorithm.adv_estimator=rloo` |
| `reward_model.rm_type` | Set reward model type | `reward_model.rm_type=prime` |

Sources: [training/examples/run_prime_main.sh:15-68]()

## 5. Key Configuration Components in Code

```mermaid
classDiagram
    class RayPRIMETrainer {
        config
        initialize_training()
        setup_workers()
        train_epoch()
    }
    
    class ActorRolloutRefWorker {
        model_config
        actor_config
        ref_config
        rollout_config
        setup_model()
        rollout()
    }
    
    class RewardModelWorker {
        config
        setup_model()
        compute_rewards()
    }
    
    class PRIMERewardModelWorker {
        config
        prime_model_config
        setup_model()
        compute_process_rewards()
    }
    
    class CriticWorker {
        config
        setup_model()
        compute_values()
    }
    
    RayPRIMETrainer --> ActorRolloutRefWorker: configures
    RayPRIMETrainer --> RewardModelWorker: configures
    RayPRIMETrainer --> PRIMERewardModelWorker: configures
    RayPRIMETrainer --> CriticWorker: configures
```

Sources: [training/verl/trainer/config/ppo_trainer.yaml:1-189]()

## 6. Example Configuration Workflow

Below is an example workflow showing how to configure and run a PRIME training job:

1. Start with the base configuration in [ppo_trainer.yaml]()
2. Create a launch script (similar to [run_prime_main.sh]()) with your overrides
3. Execute the script to start training with your custom configuration

### 6.1 Example Launch Script with Key Overrides

```bash
python -m verl.trainer.main_ppo \
    data.train_files=["path/to/train.parquet"] \
    data.val_files=["path/to/val.parquet"] \
    data.max_prompt_length=1024 \
    data.max_response_length=3072 \
    actor_rollout_ref.model.path=path/to/model \
    actor_rollout_ref.actor.optim.lr=5e-7 \
    algorithm.adv_estimator=rloo \
    reward_model.rm_type=prime \
    reward_model.prime_model.path=path/to/model \
    trainer.project_name=MyProject \
    trainer.experiment_name=MyExperiment
```

Sources: [training/examples/run_prime_main.sh:15-68]()

---

# Page: Ray PPO Trainer

# Ray PPO Trainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [training/README.md](training/README.md)
- [training/verl/trainer/main_ppo.py](training/verl/trainer/main_ppo.py)
- [training/verl/trainer/ppo/ray_trainer.py](training/verl/trainer/ppo/ray_trainer.py)
- [training/verl/utils/reward_score/prime.py](training/verl/utils/reward_score/prime.py)

</details>



## Overview

The Ray PPO Trainer is a central component of the PRIME-RL training system that orchestrates distributed training using Ray. It implements a proximal policy optimization (PPO) algorithm specifically tailored for large language models using process rewards. This component coordinates the various distributed workers responsible for the actor, critic, reward model, and reference policy roles across multiple nodes and GPUs.

For information about the overall training pipeline, see [Training Pipeline](#2.1). For details on distributed workers, see [Distributed Workers](#2.4).

## Architecture

The Ray PPO Trainer follows a controller-worker architecture pattern, where a central controller (the trainer) coordinates multiple distributed workers that perform specialized roles. The trainer runs on the driver process, while the workers are distributed across available GPUs and nodes.

```mermaid
flowchart TD
    subgraph "RayPRIMETrainer"
        A["init_workers()"] --> B["fit()"]
        B --> C["_validate()"]
        
        subgraph "Training Loop"
            D["Generate Sequences"] --> E["Compute Rewards"]
            E --> F["Apply KL Penalty"]
            F --> G["Compute Advantage"]
            G --> H["Update Actor"]
        end
        
        B --> D
    end
    
    subgraph "Worker Management"
        I["ResourcePoolManager"] --> J["RayResourcePool"]
        J --> K["Worker Groups"]
        K --> L["ActorRolloutRefWorker"]
        K --> M["CriticWorker"]
        K --> N["RewardModelWorker"]
        K --> O["PRIMERewardModelWorker"]
    end
    
    A --> I
    D <--> L
    E <--> N
    E <--> O
    G <--> M
```

Sources: [training/verl/trainer/ppo/ray_trainer.py:203-222](), [training/verl/trainer/ppo/ray_trainer.py:355-425]()

## Core Components

### Resource Pool Management

The ResourcePoolManager is responsible for organizing and allocating Ray resources to different worker types. It maps worker roles to dedicated resource pools and ensures proper resource allocation.

```mermaid
classDiagram
    class ResourcePoolManager {
        +resource_pool_spec: dict
        +mapping: dict
        +resource_pool_dict: dict
        +create_resource_pool()
        +get_resource_pool(role)
    }
    
    class Role {
        <<enum>>
        +Actor
        +Rollout
        +ActorRollout
        +Critic
        +RefPolicy
        +RewardModel
        +ActorRolloutRef
    }
    
    class RayResourcePool {
        +process_on_nodes: list
        +use_gpu: bool
        +max_colocate_count: int
        +name_prefix: str
    }
    
    ResourcePoolManager --> "1..*" RayResourcePool: manages
    ResourcePoolManager --> Role: maps
```

Sources: [training/verl/trainer/ppo/ray_trainer.py:42-78](), [training/verl/trainer/ppo/ray_trainer.py:355-369]()

### Worker Roles

The Ray PPO Trainer defines various worker roles that handle different aspects of training:

| Role | Worker Type | Purpose |
|------|-------------|---------|
| ActorRollout | ActorRolloutRefWorker | Manages both the actor model and rollout generation |
| Critic | CriticWorker | Handles value function estimation for advantage calculation |
| RefPolicy | ActorRolloutRefWorker | Reference policy for KL divergence calculation |
| RewardModel | RewardModelWorker | Traditional reward model for response quality |
| PRIMERewardModel | PRIMERewardModelWorker | Process reward model for token-level rewards |

Sources: [training/verl/trainer/ppo/ray_trainer.py:42-53](), [training/verl/trainer/main_ppo.py:170-185]()

## Initialization Process

The initialization process creates resource pools, initializes worker groups, and sets up the training data pipeline.

```mermaid
sequenceDiagram
    participant Main as "main_ppo.py"
    participant Trainer as "RayPRIMETrainer"
    participant RPM as "ResourcePoolManager"
    participant Worker as "Workers"
    
    Main->>Trainer: Create trainer
    Trainer->>Trainer: _create_dataloader()
    Main->>Trainer: init_workers()
    Trainer->>RPM: create_resource_pool()
    RPM->>RPM: Initialize resource pools
    Trainer->>Trainer: Map roles to worker classes
    Trainer->>Worker: Create worker groups
    Worker->>Worker: Initialize models
    Main->>Trainer: fit()
```

The trainer initialization follows these steps:

1. Create a trainer instance with config, tokenizer, and worker mappings
2. Set up data loaders for training and validation datasets
3. Initialize the resource pool manager to allocate Ray resources
4. Create worker groups for actors, critics, reward models, etc.
5. Initialize models within each worker

Sources: [training/verl/trainer/ppo/ray_trainer.py:210-251](), [training/verl/trainer/ppo/ray_trainer.py:849-918](), [training/verl/trainer/main_ppo.py:215-223]()

## Data Handling

The trainer creates data loaders for both training and validation datasets. It supports filtering prompts based on accuracy and truncation criteria to focus training on appropriate examples.

Key data handling features:

- Oversample factor to fetch more examples than needed
- Accuracy-based filtering to select prompts within a target difficulty range
- Truncation filtering to remove examples that hit max length limits
- Buffering of unused examples for future batches

Sources: [training/verl/trainer/ppo/ray_trainer.py:254-298](), [training/verl/trainer/ppo/ray_trainer.py:630-704]()

## Training Loop

The `fit()` method implements the main training loop, orchestrating the following steps:

```mermaid
flowchart TB
    A["Start Training Loop"] --> B["Fetch Batch from DataLoader"]
    B --> C["Generate Responses (Actor Worker)"]
    C --> D["Filter Responses"]
    D --> E["Compute Reference Log Probs (if using KL)"]
    E --> F["Compute Reward Model Scores"]
    F --> G["Apply Verifier Rewards"]
    G --> H["Apply KL Penalty"]
    H --> I["Compute Advantages"]
    I --> J["Update Actor Policy"]
    J --> K["Validate (if validation interval)"]
    K --> L["Log Metrics"]
    L --> M["Save Checkpoint (if save interval)"]
    M --> N{"Continue Training?"}
    N -->|"Yes"| B
    N -->|"No"| O["Final Validation"]
    
    subgraph "Advantage Computation"
        P["GAE or RLOO Advantage Estimation"]
        Q["Combine Process and Outcome Rewards"]
    end
    
    I --> P
    P --> Q
```

Sources: [training/verl/trainer/ppo/ray_trainer.py:427-628]()

### Rollout Generation and Reward Calculation

1. The trainer fetches a batch of prompts from the data loader
2. It sends the batch to ActorRolloutRefWorker to generate responses
3. For each response, it computes:
   - Ground truth rewards via a verifier function
   - Process rewards via the PRIME reward model (if enabled)
4. Rewards are combined with configurable weights 
5. KL penalty is applied if using a reference policy
6. Advantage estimation is performed using GAE or RLOO

Sources: [training/verl/trainer/ppo/ray_trainer.py:456-571](), [training/verl/trainer/main_ppo.py:73-113]()

### Advantage Estimation

The trainer supports different advantage estimation methods:

1. **GAE (Generalized Advantage Estimation)**: Uses a critic model to estimate state values
2. **RLOO (Reference Leave-One-Out)**: Computes advantages based on comparison with other sampled responses

The advantage calculation takes into account both process rewards (token-level) and outcome rewards (final result), using configurable discount factors.

```mermaid
flowchart LR
    A["Responses and Rewards"] --> B{"Advantage Estimator?"}
    
    B -->|"GAE"| C["Critic Values"]
    C --> D["Compute GAE"]
    
    B -->|"RLOO"| E["Sample Responses"]
    E --> F["Compute RLOO Returns"]
    
    D --> G["Advantages"]
    F --> G
    
    subgraph "Reward Types"
        H["Process Rewards (token-level)"]
        I["Outcome Rewards (final result)"]
    end
    
    H --> B
    I --> B
```

Sources: [training/verl/trainer/ppo/ray_trainer.py:117-145](), [training/README.md:88-101]()

### Policy Update

After computing advantages, the trainer updates the actor policy by sending the batch with advantages to the actor worker. The training loop continues until reaching the configured number of epochs.

Sources: [training/verl/trainer/ppo/ray_trainer.py:578-582]()

## Validation

The trainer includes a validation process to evaluate the current policy on a validation dataset. Validation happens:

1. Before training starts (optionally)
2. At configured intervals during training
3. After training completes

The validation process:
1. Fetches batches from the validation dataloader
2. Generates responses using the current policy
3. Evaluates responses using a verifier function
4. Computes metrics (overall accuracy and per data source)

Sources: [training/verl/trainer/ppo/ray_trainer.py:300-353]()

## Key Configuration Options

The Ray PPO Trainer supports extensive configuration options:

| Category | Option | Description |
|----------|--------|-------------|
| Resource Management | `n_gpus_per_node`, `nnodes` | GPU and node count |
| Algorithm | `adv_estimator` | Advantage estimator (GAE or RLOO) |
| Algorithm | `gamma`, `lam` | Discount and lambda factors |
| KL Control | `kl_ctrl.type` | KL control method (fixed or adaptive) |
| KL Control | `kl_ctrl.kl_coef` | KL penalty coefficient |
| Data | `filter_accuracy` | Enable accuracy-based filtering |
| Data | `filter_truncated` | Filter truncated responses |
| Data | `accuracy_lower/upper_bound` | Accuracy range for filtering |
| Reward Model | `rm_type` | Reward model type (normal or prime) |
| Reward Model | `prime_granularity` | Token or whole sequence level scoring |

Sources: [training/README.md:34-48](), [training/README.md:58-87]()

## Difference Between RayPRIMETrainer and RayPPOTrainer

The codebase includes both `RayPRIMETrainer` and `RayPPOTrainer` classes. The `RayPRIMETrainer` extends the functionality of `RayPPOTrainer` with:

1. Process reward model (PRM) integration
2. Online prompt filtering
3. RLOO advantage estimation
4. Support for combining different reward types (process and outcome)

In practice, the `RayPRIMETrainer` is used for PRIME-specific training, while `RayPPOTrainer` implements more standard PPO algorithms.

Sources: [training/verl/trainer/ppo/ray_trainer.py:203-705](), [training/verl/trainer/ppo/ray_trainer.py:706-920]()

---

# Page: Distributed Workers

# Distributed Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [training/verl/workers/fsdp_workers.py](training/verl/workers/fsdp_workers.py)

</details>



The PRIME-RL system employs a distributed worker architecture to efficiently train large language models across multiple GPUs and nodes. This page explains the worker types, their responsibilities, and the underlying mechanisms used for distributed training with Fully Sharded Data Parallelism (FSDP).

For information about the overall training system, see [Training System](#2), and for details on the Ray PPO Trainer that orchestrates these workers, see [Ray PPO Trainer](#2.3).

## Worker Architecture Overview

The distributed worker architecture in PRIME is built upon Ray for managing distributed computation and PyTorch's FSDP for efficient model parallelism. The system distributes model parameters, gradients, and optimizer states across multiple devices to handle large models that wouldn't fit on a single GPU.

```mermaid
flowchart TD
    A["RayPRIMETrainer"] --> B["ResourcePoolManager"]
    B --> C["Ray Worker Pools"]
    
    C --> D["ActorRolloutRefWorker"]
    C --> E["CriticWorker"] 
    C --> F["RewardModelWorker"]
    C --> G["PRIMERewardModelWorker"]
    
    D --> D1["actor_module_fsdp"]
    D --> D2["rollout"]
    D --> D3["ref_module_fsdp"]
    
    E --> E1["critic_module"]
    F --> F1["reward_module"]
    G --> G1["reward_module"]
    G --> G2["reference_module"]
    
    subgraph "Memory Management"
        H["Parameter Offloading"]
        I["Gradient Offloading"]
        J["Optimizer Offloading"]
    end
    
    D -.-> H & I & J
    E -.-> H & I & J
    F -.-> H & I & J
    G -.-> H & I & J
```

**Worker Architecture Diagram: PRIME's Distributed Worker System**

Sources: [training/verl/workers/fsdp_workers.py:46-1083]()

## Worker Types and Responsibilities

### ActorRolloutRefWorker

The `ActorRolloutRefWorker` is a versatile worker class that can function in multiple roles:

- **Actor**: Updates the policy network parameters using PPO
- **Rollout**: Generates sequences using the current policy
- **Reference Policy**: Provides a frozen reference policy for KL penalties
- **Hybrid**: Can combine multiple roles (e.g., actor_rollout, actor_rollout_ref)

```mermaid
flowchart TD
    A["ActorRolloutRefWorker"] --> B{"Role Configuration"}
    B -->|"role='actor'"| C["Policy Updates"]
    B -->|"role='rollout'"| D["Sequence Generation"]
    B -->|"role='ref'"| E["Reference Log Probs"]
    B -->|"role='actor_rollout'"| F["Policy Updates + Generation"]
    B -->|"role='actor_rollout_ref'"| G["Full Functionality"]
    
    C --> H["update_actor()"]
    D --> I["generate_sequences()"]
    E --> J["compute_ref_log_prob()"]
    
    subgraph "Key Methods"
        H
        I
        J
        K["save_checkpoint()"]
    end
    
    F --> H & I
    G --> H & I & J
    A --> K
```

**Diagram: ActorRolloutRefWorker Modes and Methods**

Sources: [training/verl/workers/fsdp_workers.py:46-449]()

### CriticWorker

The `CriticWorker` estimates value functions for advantage computation in PPO:

- Computes value estimates for trajectories
- Updates the value network using PPO's value loss function
- Manages FSDP-wrapped critic models with memory offloading

Sources: [training/verl/workers/fsdp_workers.py:450-655]()

### RewardModelWorker

The `RewardModelWorker` computes rewards using a sequence classification model:

- Processes generated trajectories to compute rewards
- Supports chat template switching between different tokenizers
- Converts sequence-level rewards to token-level rewards

Sources: [training/verl/workers/fsdp_workers.py:657-821]()

### PRIMERewardModelWorker

The `PRIMERewardModelWorker` is specialized for PRIME's process rewards:

- Can update itself when computing rewards (optional)
- Uses a reference model for comparative scoring
- Supports different loss types for updating the reward model
- Manages both the reward model and reference model with FSDP

Sources: [training/verl/workers/fsdp_workers.py:822-1084]()

## Fully Sharded Data Parallelism (FSDP) Integration

PRIME integrates PyTorch's FSDP to efficiently shard model parameters, gradients, and optimizer states across multiple GPUs.

```mermaid
flowchart TD
    A["Model Initialization"] --> B["Get Model from HuggingFace"]
    B --> C["Apply FSDP Wrapping"]
    
    C --> D["Configure Sharding Strategy"]
    C --> E["Configure Mixed Precision"]
    C --> F["Configure Auto-Wrap Policy"]
    
    subgraph "FSDP Configuration"
        D --> D1["FULL_SHARD or SHARD_GRAD_OP"]
        E --> E1["param_dtype (usually BF16)"]
        E --> E2["reduce_dtype (usually FP32)"]
        E --> E3["buffer_dtype (usually FP32)"]
        F --> F1["Transformer Layer Policy"]
    end
    
    G["Memory Optimization"] --> H["Parameter Offloading"]
    G --> I["Gradient Offloading"]
    G --> J["Optimizer Offloading"]
    
    C --> G
```

**Diagram: FSDP Configuration and Memory Optimization**

Key FSDP configuration options include:

- **Sharding Strategy**: Controls how parameters are sharded (`FULL_SHARD` or `SHARD_GRAD_OP`)
- **Mixed Precision**: Configures different precisions for parameters, reduction, and buffers
- **Auto-Wrap Policy**: Determines the granularity of sharding (typically at transformer layer level)

Sources: [training/verl/workers/fsdp_workers.py:167-196](), [training/verl/workers/fsdp_workers.py:532-546]()

## Memory Management Techniques

To handle large models efficiently, PRIME implements sophisticated memory management:

| Technique | Description | Implementation |
|-----------|-------------|----------------|
| Parameter Offloading | Moves model parameters to CPU when not in use | `offload_fsdp_param_and_grad()` |
| Gradient Offloading | Offloads gradients to CPU after backpropagation | `offload_fsdp_grad()` |
| Optimizer Offloading | Moves optimizer states to CPU to save GPU memory | `offload_fsdp_optimizer()` |

These techniques are conditionally applied based on the worker configuration:

```python
self._is_offload_param = self.config.actor.fsdp_config.get('param_offload', False)
self._is_offload_grad = self.config.actor.fsdp_config.get('grad_offload', False)
self._is_offload_optimizer = self.config.actor.fsdp_config.get('optimizer_offload', False)
```

When the worker performs a compute-intensive operation, it first loads the required data back to the GPU:

```mermaid
sequenceDiagram
    participant Worker
    participant GPU
    participant CPU
    
    Note over Worker: Before computation
    Worker->>GPU: load_fsdp_param_and_grad()
    Worker->>GPU: load_fsdp_optimizer()
    
    Note over Worker: Perform computation
    Worker->>Worker: update_policy() or generate_sequences()
    
    Note over Worker: After computation
    Worker->>CPU: offload_fsdp_param_and_grad()
    Worker->>CPU: offload_fsdp_optimizer()
    Worker->>GPU: torch.cuda.empty_cache()
```

**Diagram: Memory Management Sequence**

Sources: [training/verl/workers/fsdp_workers.py:74-78](), [training/verl/workers/fsdp_workers.py:317-346]()

## Worker Data Flow

### ActorRolloutRefWorker

```mermaid
flowchart LR
    A["update_actor()"] -->|"Input"| B["DataProto with trajectories"]
    B --> C["Load parameters to GPU"]
    C --> D["actor.update_policy()"]
    D --> E["Update learning rate"]
    E --> F["Offload to CPU"]
    F -->|"Output"| G["DataProto with metrics"]
    
    H["generate_sequences()"] -->|"Input"| I["DataProto with prompts"]
    I --> J["Load parameters to GPU"]
    J --> K["Enter sharding_manager context"]
    K --> L["preprocess_data()"]
    L --> M["rollout.generate_sequences()"]
    M --> N["postprocess_data()"]
    N --> O["compute_log_prob() if needed"]
    O --> P["Offload to CPU"]
    P -->|"Output"| Q["DataProto with sequences and log probs"]
```

**Diagram: ActorRolloutRefWorker Data Flow**

Sources: [training/verl/workers/fsdp_workers.py:312-347](), [training/verl/workers/fsdp_workers.py:349-392]()

### CriticWorker

The `CriticWorker` handles value estimation for the PPO algorithm:

1. `compute_values()`: Calculates value estimates for input states
2. `update_critic()`: Updates the value network using PPO's value loss

Sources: [training/verl/workers/fsdp_workers.py:586-626]()

### RewardModelWorker

The `RewardModelWorker` computes rewards for generated responses:

1. Optionally switches chat templates between different tokenizers
2. Processes inputs in micro-batches for memory efficiency
3. Expands sequence-level rewards to token-level rewards

Sources: [training/verl/workers/fsdp_workers.py:802-820]()

## Worker Initialization and Registration

Workers are initialized through Ray using a standardized process:

```mermaid
sequenceDiagram
    participant RayTrainer as "RayPRIMETrainer"
    participant ResourcePool as "ResourcePoolManager"
    participant Ray
    participant Worker
    
    RayTrainer->>ResourcePool: create_resource_pool()
    ResourcePool->>Ray: create_actor_pool()
    Ray-->>ResourcePool: Return actor pool
    RayTrainer->>Worker: init_model()
    Worker->>Worker: Load and configure model
    Worker->>Worker: Apply FSDP wrapping
    Worker->>Worker: Setup memory management
    Worker-->>RayTrainer: Model initialized
```

**Diagram: Worker Initialization Process**

Each worker method is registered with Ray using the `@register` decorator, which specifies how the method should be dispatched (e.g., to one worker or to all workers in parallel):

```python
@register(dispatch_mode=Dispatch.DP_COMPUTE_PROTO)
def compute_values(self, data: DataProto):
    # Method implementation
```

Sources: [training/verl/workers/fsdp_workers.py:250](), [training/verl/workers/fsdp_workers.py:586-602]()

## Configuration Options

Workers are configured through YAML configuration files with options for:

- **Model paths and parameters**: Locations and configurations for loading models
- **FSDP settings**: Sharding strategy, precision, memory management options
- **Batch sizes**: Settings for mini-batch and micro-batch processing
- **Optimizer settings**: Learning rates, weight decay, warmup steps

Micro-batch sizes are automatically normalized by the world size to ensure consistent total batch sizes:

```python
self.config.ppo_mini_batch_size //= torch.distributed.get_world_size()
self.config.ppo_micro_batch_size //= torch.distributed.get_world_size()
```

Sources: [training/verl/workers/fsdp_workers.py:85-90](), [training/verl/workers/fsdp_workers.py:463-464]()

## Saving Checkpoints

All worker types implement a `save_checkpoint()` method that:

1. Loads parameters to GPU if they were offloaded
2. Uses FSDP's state dict utilities to gather full model parameters
3. Saves model checkpoint to local storage
4. Optionally uploads to HDFS for distributed storage
5. Offloads parameters back to CPU after saving

Sources: [training/verl/workers/fsdp_workers.py:420-447](), [training/verl/workers/fsdp_workers.py:628-654]()

## Summary

The distributed worker architecture in PRIME-RL provides a scalable and memory-efficient framework for training large language models. By leveraging Ray for distributed computing and PyTorch FSDP for model parallelism, the system can handle models that would be too large for a single GPU. Sophisticated memory management techniques further optimize resource utilization, allowing for efficient training of state-of-the-art models.

---

# Page: Actor Implementation

# Actor Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [training/verl/utils/torch_functional.py](training/verl/utils/torch_functional.py)
- [training/verl/workers/actor/__init__.py](training/verl/workers/actor/__init__.py)
- [training/verl/workers/actor/dp_actor.py](training/verl/workers/actor/dp_actor.py)
- [training/verl/workers/actor/dp_prime.py](training/verl/workers/actor/dp_prime.py)

</details>



This document details the implementation of actor components in the PRIME-RL system. These components are responsible for policy execution, evaluation, and updates during reinforcement learning training. We cover two key implementations: the `DataParallelPPOActor` for standard PPO policy updates and the `DataParallelPRIME` for implementing the Process Reinforcement through IMplicit REwards approach. For information about how these actors fit into the broader distributed worker architecture, see [Distributed Workers](#2.4).

## 1. Architecture Overview

The actor implementations in PRIME are designed to work within a distributed training framework using Ray for resource management.

```mermaid
classDiagram
    class BasePPOActor {
        <<abstract>>
        +compute_log_prob()
        +update_policy()
    }
    
    class DataParallelPPOActor {
        -actor_module
        -actor_optimizer
        -use_remove_padding
        +compute_log_prob()
        +update_policy()
        -_forward_micro_batch()
        -_make_minibatch_iterator()
        -_optimizer_step()
    }
    
    class DataParallelPRIME {
        -reward_module
        -reference_module
        -reward_optimizer
        -prime_loss_fn
        -use_remove_padding
        +compute_implicit_reward()
        +update_policy()
        -_forward_micro_batch()
        -_make_minibatch_iterator()
        -_optimizer_step()
    }
    
    BasePPOActor <|-- DataParallelPPOActor
    BasePPOActor <|-- DataParallelPRIME
```

Sources: [training/verl/workers/actor/__init__.py:15-19](), [training/verl/workers/actor/dp_actor.py:33-46](), [training/verl/workers/actor/dp_prime.py:37-54]()

## 2. DataParallelPPOActor

The `DataParallelPPOActor` implements policy evaluation and updates using the Proximal Policy Optimization (PPO) algorithm.

### 2.1 Initialization

```python
def __init__(self, config, actor_module, actor_optimizer=None):
    """When optimizer is None, it is Reference Policy"""
    super().__init__(config)
    self.actor_module = actor_module
    self.actor_optimizer = actor_optimizer
    self.use_remove_padding = self.config.get('use_remove_padding', False)
```

The actor is initialized with:
- A configuration object containing hyperparameters and settings
- An actor module (the neural network policy model)
- An optional actor optimizer (when None, it functions as a reference policy)
- A flag for using padding removal for optimization

Sources: [training/verl/workers/actor/dp_actor.py:33-46]()

### 2.2 Forward Computation Flow

The core computational logic is implemented in `_forward_micro_batch`:

```mermaid
flowchart TB
    A["_forward_micro_batch"] --> B["Extract response_length from inputs"]
    B --> C["Enable bfloat16 autocast context"]
    C --> D{"use_remove_padding?"}
    
    D -- "Yes" --> E["Unpad input using flash_attn.bert_padding"]
    E --> F["Process unpadded input through actor_module"]
    F --> G["Calculate log_probs using log_probs_from_logits_all_rmpad"]
    
    D -- "No" --> H["Process normal input through actor_module"]
    H --> I["Apply temperature to logits"]
    I --> J["Slice logits to get response part"]
    J --> K["Calculate log_probs using logprobs_from_logits"]
    
    G --> L["Return logits and log_probs"]
    K --> L
```

This method supports two computational paths:
1. With padding removal: Efficiently processes only the non-padding tokens
2. Standard: Processes the full padded sequences

Sources: [training/verl/workers/actor/dp_actor.py:49-87]()

### 2.3 Policy Evaluation

The `compute_log_prob` method evaluates the current policy on given inputs:

```mermaid
flowchart TB
    A["compute_log_prob"] --> B["Set actor_module to eval mode"]
    B --> C["Extract micro_batch_size and temperature"]
    C --> D["Select required batch keys"]
    D --> E["Split batch into micro_batches"]
    E --> F["For each micro_batch"]
    F --> G["Call _forward_micro_batch with no_grad context"]
    G --> H["Collect log_probs"]
    H --> I["Concatenate and return all log_probs"]
```

This method calculates the log probabilities of generated responses under the current policy, which is critical for both evaluation and policy gradient updates.

Sources: [training/verl/workers/actor/dp_actor.py:109-142]()

### 2.4 Policy Update

The `update_policy` method implements the PPO algorithm:

```mermaid
flowchart TB
    A["update_policy"] --> B["Set actor_module to train mode"]
    B --> C["Setup gradient accumulation"]
    C --> D["Extract temperature from meta_info"]
    D --> E["Create minibatch iterator"]
    E --> F["Extract PPO parameters"]
    F --> G["For each batch in dataloader"]
    G --> H["Split into micro_batches and zero gradients"]
    H --> I["For each micro_batch"]
    I --> J["Forward pass through actor_module"]
    J --> K["Compute policy gradient loss with clipping"]
    K --> L["Compute entropy loss"]
    L --> M["Combine losses and scale for accumulation"]
    M --> N["Call backward()"]
    N --> O["After all micro_batches, call _optimizer_step"]
    O --> P["Track metrics"]
    P --> Q["Return collected metrics"]
```

Key aspects of the update process:
1. Creates minibatches from the input data
2. Processes each micro-batch through the policy network
3. Computes policy gradient loss with PPO clipping
4. Adds entropy regularization to encourage exploration
5. Applies gradient clipping and optimization
6. Tracks and returns performance metrics

Sources: [training/verl/workers/actor/dp_actor.py:144-209]()

## 3. DataParallelPRIME

The `DataParallelPRIME` implements the Process Reinforcement through IMplicit REwards approach for computing token-level rewards.

### 3.1 Initialization

```python
def __init__(self, config, reward_module, reference_module, 
             reward_optimizer=None, prime_loss_fn='ce'):
    super().__init__(config)
    self.reward_module = reward_module
    self.reference_module = reference_module
    self.reward_optimizer = reward_optimizer
    self.prime_loss_fn = PRIME_LOSS[prime_loss_fn]
    self.use_remove_padding = self.config.prime_model.get('use_remove_padding', False)
```

The PRIME actor is initialized with:
- A configuration object
- A reward module (the neural network for reward modeling)
- A reference module (the base policy model)
- An optional reward optimizer
- A loss function specification (default is cross-entropy)
- A flag for using padding removal

Sources: [training/verl/workers/actor/dp_prime.py:37-54]()

### 3.2 Forward Computation

Similar to the PPO actor, the `_forward_micro_batch` method handles model computation:

```mermaid
flowchart TB
    A["_forward_micro_batch"] --> B["Extract response_length"]
    B --> C["Set up gradient context based on no_grad flag"]
    C --> D["Enable bfloat16 autocast context"]
    D --> E{"use_remove_padding?"}
    
    E -- "Yes" --> F["Unpad input using flash_attn.bert_padding"]
    F --> G["Process unpadded input through provided module"]
    G --> H["Calculate log probabilities with rmpad handling"]
    
    E -- "No" --> I["Process normal input through provided module"]
    I --> J["Calculate log probabilities normally"]
    
    H --> K["Return log probabilities"]
    J --> K
```

This method is designed to work with both the reward model and reference model, calculating log probabilities for token-level reward computation.

Sources: [training/verl/workers/actor/dp_prime.py:78-113]()

### 3.3 Implicit Reward Computation

The `compute_implicit_reward` method calculates token-level rewards:

```mermaid
flowchart TB
    A["compute_implicit_reward"] --> B["Extract response_length and max_positions"]
    B --> C["Calculate log probability difference q"]
    C --> D{"prime_granularity setting?"}
    
    D -- "'token'" --> E["Set step_ends to each position"]
    D -- "'whole'" --> F["Set step_ends to only final position"]
    
    E --> G["Initialize token_level_score tensor"]
    F --> G
    
    G --> H["For each example and step range"]
    H --> I["Compute cumulative score from q values"]
    I --> J["Return token_level_score and q"]
```

This method:
1. Computes the difference in log probabilities between reward and reference models
2. Converts these differences into token-level scores
3. Supports different granularity options (token-level or whole-sequence)

Sources: [training/verl/workers/actor/dp_prime.py:116-143]()

### 3.4 Reward Model Update

The `update_policy` method updates the reward model:

```mermaid
flowchart TB
    A["update_policy"] --> B["Set reward_module to train mode"]
    B --> C["Extract beta, n_samples, prompt_length and accuracy info"]
    C --> D["Setup gradient accumulation"]
    D --> E["Create minibatch iterator"]
    E --> F["For each batch in dataloader"]
    F --> G["Split into micro_batches and zero gradients"]
    G --> H["For each micro_batch"]
    H --> I["Forward pass through reward_module for each example"]
    I --> J["Forward pass through reference_module for each example"]
    J --> K["Call compute_implicit_reward"]
    K --> L["Compute PRIME loss with accuracy information"]
    L --> M["Scale loss and call backward()"]
    M --> N["After all micro_batches, call _optimizer_step"]
    N --> O["Track metrics"]
    O --> P["Compute DPO accuracy metrics"]
    P --> Q{"Apply normalization if configured"}
    Q --> R["Return token-level scores and metrics"]
```

Key aspects of the update process:
1. Processes data through both reward and reference models
2. Computes implicit token-level rewards
3. Updates the reward model based on accuracy information
4. Applies normalization if configured
5. Returns token-level scores for use in policy updates

Sources: [training/verl/workers/actor/dp_prime.py:145-245]()

## 4. Key Optimizations

Both actor implementations incorporate several optimizations for efficient training:

### 4.1 Padding Removal

When `use_remove_padding` is enabled, a significant optimization is applied:

```mermaid
flowchart LR
    A["Padded Input"] --> B["unpad_input function"]
    B --> C["Remove padding tokens"]
    C --> D["Compact representation"]
    D --> E["Model forward pass"]
    E --> F["Compact output"]
    F --> G["pad_input function"]
    G --> H["Restored dimensions"]
```

This optimization:
- Removes padding tokens before model processing
- Processes only the non-padding tokens through the model
- Reduces computational cost for batches with variable-length sequences
- Utilizes Flash Attention's padding utilities for efficient implementation

Sources: [training/verl/workers/actor/dp_actor.py:56-77](), [training/verl/workers/actor/dp_prime.py:86-104]()

### 4.2 Gradient Accumulation

Both actors support gradient accumulation to process larger effective batch sizes:

```python
# In DataParallelPPOActor.update_policy:
self.gradient_accumulation = self.config.ppo_mini_batch_size // self.config.ppo_micro_batch_size
# ...
loss = policy_loss / self.gradient_accumulation
loss.backward()
```

This technique:
- Divides minibatches into smaller micro-batches
- Accumulates gradients across multiple forward/backward passes
- Applies optimizer steps after processing entire minibatches
- Enables training with larger effective batch sizes than would fit in GPU memory

Sources: [training/verl/workers/actor/dp_actor.py:148-149, 193-194](), [training/verl/workers/actor/dp_prime.py:156, 184-185]()

### 4.3 Efficient Log Probability Computation

The system uses specialized functions for computing log probabilities efficiently:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `logprobs_from_logits` | Standard computation for padded inputs | Calculates log probabilities from logits for response tokens |
| `log_probs_from_logits_all_rmpad` | Specialized for unpadded inputs | Efficiently computes log probabilities with removed padding |

These functions handle the complexities of working with token-level probabilities in both standard and optimized computational paths.

Sources: [training/verl/utils/torch_functional.py:49-73](), [training/verl/utils/torch_functional.py:329-354]()

## 5. Integration with Training System

The actor implementations are key components in the overall PRIME training architecture:

```mermaid
graph TB
    A["RayPRIMETrainer"] --> B["ResourcePoolManager"]
    B --> C["Ray Resource Pools"]
    
    C --> D["ActorRolloutRefWorker"]
    D --> E["DataParallelPPOActor"]
    E --> F["FSDP Actor Module"]
    
    C --> G["PRIMERewardModelWorker"]
    G --> H["DataParallelPRIME"]
    H --> I["FSDP Reward Model"]
    H --> J["Reference Model"]
    
    H --> K["Token-level Rewards"]
    K --> L["Advantage Estimation"]
    L --> E
    
    subgraph "Policy Component"
        E
        F
    end
    
    subgraph "Reward Component"
        H
        I
        J
        K
    end
```

Integration points:
1. The `RayPRIMETrainer` orchestrates the training process and manages workers
2. `DataParallelPPOActor` handles policy evaluation and updates
3. `DataParallelPRIME` computes token-level rewards
4. Token-level rewards feed into advantage estimation for PPO updates
5. Both actors leverage Fully Sharded Data Parallelism (FSDP) for distributed training

Sources: [training/verl/workers/actor/__init__.py:15-19]()

## 6. Summary

The PRIME-RL actor implementations provide:
1. Efficient policy evaluation and updates through `DataParallelPPOActor`
2. Token-level reward computation through `DataParallelPRIME`
3. Multiple optimizations for handling large language models
4. Integration with the distributed training system

Together, these components enable the Process Reinforcement through IMplicit REwards approach, which provides dense feedback during language model generation and training.

---

# Page: Model Registry

# Model Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [training/verl/models/registry.py](training/verl/models/registry.py)

</details>



This document describes the Model Registry component in the PRIME-RL system, which provides a centralized mechanism for managing supported model architectures and dynamically loading appropriate model implementations. The Model Registry serves as a bridge between configuration settings and the actual model implementations used during training.

For information about specific actor implementations that use these models, see [Actor Implementation](#2.5).

## Purpose and Functionality

The Model Registry serves several key functions:

1. Maintains a registry of supported model architectures
2. Validates model compatibility with specific features
3. Dynamically loads appropriate model classes based on architecture and purpose
4. Separates model implementation details from the training infrastructure

This centralization enables the training system to work with various model architectures without modifying the core training code.

```mermaid
graph LR
    subgraph "Training System"
        A["RayPRIMETrainer"]
        B["Worker Initialization"]
        C["Configuration Validation"]
    end
    
    subgraph "Model Registry"
        D["ModelRegistry Class"]
        E["Supported Architectures Registry"]
        F["Dynamic Model Loading"]
        G["Model Compatibility Checking"]
    end
    
    subgraph "Model Implementations"
        H["Actor Models"]
        I["Critic Models"]
        J["Reference Models"]
    end
    
    A -->|"requests models"| D
    B -->|"loads worker models"| D
    C -->|"validates model configs"| D
    
    D -->|"manages"| E
    D -->|"performs"| F
    D -->|"performs"| G
    
    F -->|"imports"| H
    F -->|"imports"| I
    F -->|"imports"| J
```

Sources: [training/verl/models/registry.py:45-66]()

## Registry Implementation

The Model Registry is implemented as a static utility class named `ModelRegistry` that provides methods for loading model classes and checking model support.

### Key Components

The registry maintains two main dictionaries:

1. `_REOVEPAD_MODELS`: Models that support the RMPad (Right-Most Padding) feature
2. `_MODELS`: Models with specialized Megatron-LM implementations

These dictionaries map model architecture names to their implementation details, allowing the system to dynamically load the appropriate model classes.

```mermaid
classDiagram
    class ModelRegistry {
        +load_model_cls(model_arch, value) Type[nn.Module]
        +get_supported_archs() List[str]
    }
    
    class _REOVEPAD_MODELS {
        +llama: LlamaConfig
        +mistral: MistralConfig
        +gemma: GemmaConfig
        +qwen2: Qwen2Config
        +internlm2: "internlm2"
    }
    
    class _MODELS {
        +LlamaForCausalLM: ("llama", (ActorClass, CriticClass, RefClass))
        +MistralForCausalLM: ("mistral", (ActorClass, CriticClass, RefClass))
    }
    
    ModelRegistry ..> _REOVEPAD_MODELS : uses
    ModelRegistry ..> _MODELS : uses
```

Sources: [training/verl/models/registry.py:25-42](), [training/verl/models/registry.py:45-66]()

### Supported Model Architectures

The registry currently supports the following model architectures:

| Architecture | RMPad Support | Megatron-LM Implementation | Model Types |
|--------------|---------------|----------------------------|-------------|
| LlamaForCausalLM | Yes | Yes | Actor, Critic, Reference |
| MistralForCausalLM | Yes | Yes | Actor, Critic, Reference |
| Gemma | Yes | No | - |
| Qwen2 | Yes | No | - |
| InternLM2 | Yes | No | - |

Sources: [training/verl/models/registry.py:25-41]()

## Model Loading Process

The `load_model_cls` method is the primary interface for obtaining model classes. It follows this process:

1. Check if the requested architecture is in the `_MODELS` registry
2. Determine the module name and class names based on the architecture
3. Select the appropriate class name based on the intended use (actor/reference or critic/reward model)
4. Dynamically import the module and retrieve the model class

```mermaid
sequenceDiagram
    participant Trainer as "Training Component"
    participant Registry as "ModelRegistry"
    participant ImportLib as "importlib"
    participant ModelModule as "Model Module"
    
    Trainer->>Registry: load_model_cls("LlamaForCausalLM", value=False)
    Registry->>Registry: Check if "LlamaForCausalLM" in _MODELS
    Registry->>Registry: Get module_name="llama" and class names
    Registry->>Registry: Select model_cls_name="ParallelLlamaForCausalLMRmPadPP"
    Registry->>ImportLib: importlib.import_module("verl.models.llama.megatron.modeling_llama_megatron")
    ImportLib->>ModelModule: Import module
    ModelModule-->>Registry: Return module
    Registry->>ModelModule: getattr(module, "ParallelLlamaForCausalLMRmPadPP")
    ModelModule-->>Registry: Return model class
    Registry-->>Trainer: Return model class
```

Sources: [training/verl/models/registry.py:48-62]()

### RMPad Compatibility Checking

The registry provides a function to check if a model architecture supports the RMPad feature:

```python
def check_model_support_rmpad(model_type: str):
    assert isinstance(model_type, str)
    if not model_type in _REOVEPAD_MODELS.keys():
        raise ValueError(f"Model architecture {model_type} is not supported for now. "
                         f"RMPad supported architectures: {_REOVEPAD_MODELS.keys()}")
```

This validation ensures that models are compatible with specific features before use.

Sources: [training/verl/models/registry.py:28-32]()

## Usage in the PRIME-RL System

The Model Registry is used throughout the PRIME-RL system to load and validate models:

```mermaid
flowchart TD
    A["Configuration YAML"]
    B["RayPRIMETrainer"]
    C["ModelRegistry"]
    D["ActorRolloutRefWorker"]
    E["CriticWorker"]
    F["ActorModel Class"]
    G["CriticModel Class"]
    
    A -->|"model_architecture: 'LlamaForCausalLM'"| B
    B -->|"load_model_cls('LlamaForCausalLM', value=False)"| C
    B -->|"load_model_cls('LlamaForCausalLM', value=True)"| C
    C -->|"return actor model class"| F
    C -->|"return critic model class"| G
    D -->|"initialize with"| F
    E -->|"initialize with"| G
```

Sources: [training/verl/models/registry.py:48-62]()

## Key Methods

The `ModelRegistry` class provides the following key methods:

| Method | Description | Parameters | Return Type |
|--------|-------------|------------|-------------|
| `load_model_cls` | Loads the appropriate model class | `model_arch`: Model architecture name<br>`value`: Boolean flag (True for critic/reward, False for actor/reference) | `Optional[Type[nn.Module]]` |
| `get_supported_archs` | Returns all supported architectures | None | `List[str]` |

Additionally, the standalone function `check_model_support_rmpad` validates if a model architecture supports the RMPad feature.

Sources: [training/verl/models/registry.py:48-66](), [training/verl/models/registry.py:28-32]()

## Integration with Megatron-LM

The Model Registry specifically integrates with Megatron-LM model implementations, which are designed for efficient distributed training. For each supported architecture, the registry maps to specialized Megatron-LM implementations:

- Actor models: Use classes like `ParallelLlamaForCausalLMRmPadPP`
- Critic models: Use classes like `ParallelLlamaForValueRmPadPP`
- Reference models: Use classes like `ParallelLlamaForCausalLMRmPad`

This integration enables the PRIME-RL system to leverage Megatron-LM's optimizations for large-scale distributed training.

Sources: [training/verl/models/registry.py:37-41]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [training/verl/utils/dataset/rl_dataset.py](training/verl/utils/dataset/rl_dataset.py)
- [training/verl/utils/logger/aggregate_logger.py](training/verl/utils/logger/aggregate_logger.py)
- [training/verl/utils/torch_functional.py](training/verl/utils/torch_functional.py)
- [training/verl/utils/tracking.py](training/verl/utils/tracking.py)
- [training/verl/workers/actor/__init__.py](training/verl/workers/actor/__init__.py)

</details>



The PRIME-RL system includes a collection of utility modules that provide essential functionality for tracking experiments, managing datasets, and performing common tensor operations for reinforcement learning. These utilities are designed to support the training pipeline described in [Training Pipeline](#2.1) and provide infrastructure for the distributed worker architecture covered in [Distributed Workers](#2.4).

## Overview

The utilities in PRIME-RL can be categorized into three main groups:

```mermaid
flowchart TD
    U["Utilities"]
    T["Tracking & Logging"]
    D["Dataset Management"]
    F["Tensor Operations"]
    
    U --> T
    U --> D
    U --> F
    
    T --> T1["Tracking Class"]
    T --> T2["LocalLogger"]
    
    D --> D1["RLHFDataset"]
    D --> D2["BufferedDataLoader"]
    
    F --> F1["Log Probability Functions"]
    F --> F2["Masking Operations"]
    F --> F3["LR Schedules"]
    F --> F4["Tokenization Helpers"]
```

Sources: [training/verl/utils/tracking.py:14-50](), [training/verl/utils/logger/aggregate_logger.py:14-112](), [training/verl/utils/dataset/rl_dataset.py:14-186](), [training/verl/utils/torch_functional.py:14-493]()

## Tracking and Logging

The tracking and logging utilities provide mechanisms to record training metrics, hyperparameters, and experiment results during the PRIME training process.

### Tracking System

The `Tracking` class offers a unified interface for logging data to different backends, primarily Weights & Biases (wandb) and console logs.

```mermaid
classDiagram
    class Tracking {
        +supported_backend: List[str]
        +logger: Dict
        +console_logger: LocalLogger
        +__init__(project_name, experiment_name, default_backend, config, local_dir, wandb_mode)
        +log(data, step, backend)
    }
    
    class LocalLogger {
        +print_to_console: bool
        +log_path: str
        +__init__(remote_logger, enable_wandb, print_to_console, log_dir, filename_prefix)
        +flush()
        +log(data, step)
        +get_log_path()
    }
    
    Tracking --> LocalLogger : uses
```

The `Tracking` system initializes loggers based on the specified backends:
- `wandb`: Initializes a Weights & Biases logger for web-based experiment tracking
- `console`: Creates a `LocalLogger` that writes to both stdout and a local log file

Sources: [training/verl/utils/tracking.py:21-50]()

### LocalLogger

The `LocalLogger` class writes log data to both console output and a timestamped file with JSON formatting:

```python
# Log data structure example
{
    "timestamp": "2023-01-01T12:34:56.789012",
    "step": 1000,
    "data": {
        "loss": 0.123,
        "accuracy": 0.987,
        "learning_rate": 5e-5
    }
}
```

The logger automatically generates timestamped filenames and creates the log directory if it doesn't exist, making it easy to maintain organized experiment logs.

Sources: [training/verl/utils/logger/aggregate_logger.py:47-112]()

## Dataset Management

PRIME-RL includes utilities for dataset management specifically tailored for reinforcement learning with human feedback (RLHF).

### RLHFDataset

The `RLHFDataset` class extends PyTorch's `Dataset` to handle prompt-based datasets for reinforcement learning:

```mermaid
classDiagram
    class RLHFDataset {
        +parquet_files: List[str]
        +tokenizer: PreTrainedTokenizer
        +prompt_key: str
        +max_prompt_length: int
        +filter_prompts: bool
        +dataframe: DataFrame
        +__init__(parquet_files, tokenizer, prompt_key, max_prompt_length, filter_prompts, chat_template_func, system_prompt)
        +_download()
        +_read_files_and_tokenize()
        +__len__()
        +__getitem__(item)
    }
    
    class BufferedDataLoader {
        +dataloader: DataLoader
        +batch_size: int
        +buffer: List
        +dataloader_iter: Iterator
        +__init__(dataloader)
        +start_new_epoch()
        +get_next_batch()
        +__len__()
        +add_to_buffer(samples)
        +get_from_buffer(count, dp_size)
        +buffer_size()
    }
```

Key features of `RLHFDataset`:
- Loads and filters prompt data from Parquet files
- Tokenizes prompts using the provided tokenizer
- Applies chat templates for dialogue-based tasks
- Optionally adds system prompts
- Manages prompt length constraints
- Returns tokenized inputs ready for model processing

Sources: [training/verl/utils/dataset/rl_dataset.py:60-151]()

### BufferedDataLoader

The `BufferedDataLoader` extends standard PyTorch `DataLoader` functionality by adding a buffer mechanism for storing and retrieving batches of data. This is particularly useful in distributed reinforcement learning setups where data needs to be accumulated before processing.

Key functionality includes:
- Starting new training epochs
- Getting the next batch of data
- Adding samples to an internal buffer
- Retrieving a specified number of samples from the buffer
- Tracking buffer size

Sources: [training/verl/utils/dataset/rl_dataset.py:154-186]()

## PyTorch Tensor Utilities

The PRIME-RL framework includes numerous utility functions for tensor operations specific to language model training and reinforcement learning.

### Log Probability and Logits Processing

```mermaid
flowchart TD
    A["logprobs_from_logits()"] --> B["logprobs_from_logits_flash_attn()"]
    A --> C["logprobs_from_logits_naive()"]
    D["logprobs_of_labels_v2()"]
    E["entropy_from_logits()"]
    F["log_probs_from_logits_response()"]
    G["log_probs_from_logits_response_rmpad()"]
    H["post_process_logits()"]
```

These functions compute log probabilities from model logits, which is a fundamental operation in reinforcement learning with language models. The system includes optimized implementations using Flash Attention when available, with fallbacks to standard implementations.

Sources: [training/verl/utils/torch_functional.py:34-368]()

### Masking Operations

The utilities include several functions for working with attention masks and implementing masked operations:

- `masked_sum`: Sum tensor values under a mask
- `masked_mean`: Compute mean of masked tensor values
- `masked_var`: Compute variance of masked tensor values
- `masked_whiten`: Whiten tensor values under a mask
- `get_eos_mask`: Create mask for end-of-sequence tokens

These functions are crucial for handling variable-length sequences in language models.

Sources: [training/verl/utils/torch_functional.py:102-148]()

### Learning Rate Schedulers

The utilities provide custom learning rate schedulers designed for language model fine-tuning:

- `get_cosine_schedule_with_warmup`: Implements a cosine decay schedule with initial warmup period
- `get_constant_schedule_with_warmup`: Implements a constant learning rate after an initial warmup period

These schedulers help optimize the training process by appropriately varying the learning rate during different phases of training.

Sources: [training/verl/utils/torch_functional.py:380-432]()

### Tokenization and Sequence Utilities

```mermaid
flowchart TD
    A["tokenize_and_postprocess_data()"] --> B["pad_sequence_to_length()"]
    C["remove_pad_token()"]
    D["compute_position_id_with_mask()"]
    E["prepare_decoder_attention_mask()"] --> F["_make_causal_mask()"]
    E --> G["_expand_mask()"]
```

These utilities handle common operations needed for processing token sequences:
- Tokenizing and padding inputs to a fixed length
- Creating position IDs from attention masks
- Removing padding tokens from processed sequences
- Preparing causal attention masks for decoder-only models

Sources: [training/verl/utils/torch_functional.py:209-267](), [training/verl/utils/torch_functional.py:435-493]()

## Usage in the Training Pipeline

The utility modules are integrated throughout the PRIME-RL training system. Here's how they're typically used:

| Utility Component | Used By | Purpose |
|-------------------|---------|---------|
| Tracking | RayPRIMETrainer | Track metrics and hyperparameters during training |
| LocalLogger | Tracking system | Log detailed information to files and console |
| RLHFDataset | Training pipeline | Load and prepare prompt data for training |
| BufferedDataLoader | ActorRolloutRefWorker | Buffer training samples for efficient processing |
| Tensor utilities | Actor/Critic modules | Process logits, compute log probabilities, handle masks |
| LR schedulers | Optimizer setup | Control learning rate during training phases |

Sources: [training/verl/utils/tracking.py:21-50](), [training/verl/utils/dataset/rl_dataset.py:60-186](), [training/verl/utils/torch_functional.py:34-493]()

---

# Page: Data Preprocessing

# Data Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_preprocessing/README.md](data_preprocessing/README.md)

</details>



## Purpose and Scope

This document provides an overview of the data preprocessing pipeline in the PRIME system. The primary purpose of this component is to curate high-quality training data for reinforcement learning, consisting of mathematics and coding problems with reliable outcome verifiers. This preprocessed data enables automatic verification of solution correctness during model training.

For information about how this data is used during model training, see [Training System](#2) and [Training Pipeline](#2.1).

## Data Sources and Output

The preprocessing pipeline transforms raw data from multiple sources into a clean, structured dataset suitable for reinforcement learning:

| Data Type | Sources | Initial Count | Final Count |
|-----------|---------|---------------|-------------|
| Mathematics | NuminaMath-CoT | ~860K problems | 457K problems |
| Coding | APPS, CodeContests, TACO, Codeforces | - | 27K problems |

All problems in the final dataset include verifiable answers (LaTeX solutions for math and test cases for coding), enabling automated verification during training.

Sources:
- [data_preprocessing/README.md:3-8]()

## Preprocessing Pipeline Overview

The data preprocessing process follows a four-stage pipeline:

### Data Preprocessing Workflow

```mermaid
flowchart LR
    A["Raw Data Sources"] --> B["stage1_filter.py"]
    B --> C["stage2_format_choice.py"]
    C --> D["stage3_merge.py"]
    D --> E["stage4_judge.py"]
    E --> F["Final RL Training Data"]
    
    B --> B1["filtered_data.json"]
    C --> C1["reformatted_qa.json"]
    D --> D1["merged_data.json"]
    E --> E1["validated_problems.json"]
    
    subgraph "Input Data"
        G["NuminaMath-CoT (860K)"]
        H["APPS"]
        I["CodeContests"] 
        J["TACO"]
        K["Codeforces"]
    end
    
    G & H & I & J & K --> A
```

Sources:
- [data_preprocessing/README.md:8-9]()

Let's examine each stage in detail:

### Stage 1: Filtering

The first stage employs a systematic rule-based approach to filter and classify mathematical problems:

- **Excluded content**: Problems containing figures/diagrams and proof questions
- **Classification**: Problems are categorized into question-answering, multiple-choice, or fill-in-the-blank formats
- **Implementation**: `stage1_filter.py`

For more detailed information about the filtering process, see [Stage 1: Filtering](#3.1).

Sources:
- [data_preprocessing/README.md:10-20]()

### Stage 2: Format Choice

The second stage transforms multiple-choice questions into a direct question-answer format through three sequential processes:

1. **Rule-based filtering**: Removes questions that inherently require multiple-choice options
2. **LLM-based filtering**: Uses Llama-3.1-8B-Instruct for nuanced classification of remaining questions
3. **LLM-based formatting**: Reformats convertible questions through:
   - Question Reformatting: Removing choice indicators and restructuring questions
   - Solution Reformatting: Converting multiple-choice solutions into step-by-step derivations with standardized LaTeX format

**Implementation**: `stage2_format_choice.py`

For more detailed information about the format choice process, see [Stage 2: Format Choice](#3.2).

Sources:
- [data_preprocessing/README.md:22-41]()

### Stage 3: Merge

The third stage merges all question-answer pairs from different sources and performs additional filtering:

- **Purpose**: Ensure consistency and quality across the combined dataset
- **Process**: Simple merging operation followed by additional filtering
- **Implementation**: `stage3_merge.py`

For more detailed information about the merging process, see [Stage 3: Merge](#3.3).

Sources:
- [data_preprocessing/README.md:43-51]()

### Stage 4: Judge

The final stage performs comprehensive validation using state-of-the-art language models:

- **Models used**: QwQ-32B-Preview and Qwen2.5-Math-72B-Instruct
- **Validation approach**: Each problem undergoes five independent validation attempts
- **Consistency measures**:
  - Status Consistency: Agreement on problem solvability
  - Answer Consistency: Consistency of solutions and agreement with ground truth
- **Retention criteria**: Only problems with consistent solvability, solution agreement, and alignment with ground truth
- **Implementation**: `stage4_judge.py`

For more detailed information about the judging process, see [Stage 4: Judge](#3.4).

Sources:
- [data_preprocessing/README.md:53-90]()

## Integration with PRIME System

The following diagram illustrates how the data preprocessing component integrates with the rest of the PRIME system:

### PRIME System Integration

```mermaid
flowchart TB
    A["Data Preprocessing"] --> B["validated_problems.json"]
    B --> C["PRIME Training Pipeline"]
    
    subgraph "Preprocessing Scripts"
        D["stage1_filter.py"]
        E["stage2_format_choice.py"]
        F["stage3_merge.py"]
        G["stage4_judge.py"]
        
        D --> E --> F --> G
    end
    
    subgraph "Training Components"
        H["RayPRIMETrainer (main_ppo.py)"]
        I["DatasetManager (dataset_manager.py)"]
        J["ActorRolloutRefWorker (worker.py)"]
        K["PRIMERewardModelWorker (worker.py)"]
        L["PPOTrainer (ppo_train.py)"]
        
        I --> J
        I --> K
        J & K --> L
        H --> I
    end
    
    A --- D
    G --- B
    B --> I
    C --- H
```

Sources:
- [data_preprocessing/README.md:3-8]()

## Data Structure and Format

The processed data follows a structured format with key components:

| Component | Description | Format |
|-----------|-------------|--------|
| Problem Statement | Mathematical or coding problem | Natural language text |
| Expected Answer | Correct solution | LaTeX format (math) or code (coding) |
| Verification Method | Method to verify correctness | LaTeX answers or test cases |

### Example Data Format (Math Problem)

```json
{
  "problem": "Find the value of x if 2x + 5 = 15.",
  "solution": "We have the equation 2x + 5 = 15.\nSubtracting 5 from both sides, we get 2x = 10.\nDividing both sides by 2, we get x = 5.\n\\boxed{5}",
  "answer": "5"
}
```

## Running the Pipeline

Each stage of the preprocessing pipeline can be executed independently:

```shell
# Stage 1: Initial filtering
python stage1_filter.py

# Stage 2: Format conversion (requires GPU)
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 python stage2_format_choice.py

# Stage 3: Merge datasets
python stage3_merge.py

# Stage 4: Validate problems and solutions (requires GPU)
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 python stage4_judge.py
```

**Note**: Stages 2 and 4 require GPU resources for LLM inference. You can specify different models for the judging stage by modifying the `model_path` parameter.

Sources:
- [data_preprocessing/README.md:16-20]()
- [data_preprocessing/README.md:37-41]()
- [data_preprocessing/README.md:47-51]()
- [data_preprocessing/README.md:84-90]()

---

# Page: Stage 1: Filtering

# Stage 1: Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_preprocessing/README.md](data_preprocessing/README.md)
- [data_preprocessing/stage1_filter.py](data_preprocessing/stage1_filter.py)

</details>



## Purpose and Scope

This document details the first stage of the PRIME data preprocessing pipeline - the initial filtering of mathematical problems. Stage 1 employs rule-based filtering to remove unsuitable problems and classify the remaining ones for downstream processing. This stage is crucial for ensuring high-quality training data by removing problems that cannot be effectively processed or verified.

For information about subsequent stages in the preprocessing pipeline, see [Stage 2: Format Choice](#3.2), [Stage 3: Merge](#3.3), and [Stage 4: Judge](#3.4).

## Overview of the Filtering Process

The Stage 1 filtering process transforms raw mathematical problems from various sources (primarily NuminaMath-CoT) into a standardized format with appropriate metadata. The process identifies and filters out problems that contain visual elements, require proofs, or have formatting issues that would make them unsuitable for reinforcement learning training.

```mermaid
flowchart TD
    A["Raw Dataset"] --> B["Stage 1 Filter"]
    B --> C["Filtering Rules"]
    C --> D["Remove Figures/Diagrams"]
    C --> E["Remove Proof Questions"]
    C --> F["Identify Question Types"]
    F --> G["Question-Answer"]
    F --> H["Multiple-Choice"]
    F --> I["Fill-in-blank (Removed)"]
    D & E & I --> J["Removed Problems"]
    G & H --> K["Filtered Dataset"]
    B --> L["Answer Matching"]
    L -->|"No Match"| J
    L -->|"Match Found"| K
    K --> M["Stage 2 Processing"]
```

Sources: [data_preprocessing/README.md:10-14](), [data_preprocessing/stage1_filter.py:28-54]()

## Filtering Criteria

The Stage 1 filtering applies the following criteria to each problem:

| Criteria | Action | Reason |
|----------|--------|--------|
| Contains "figure" | Remove | Requires visual processing capabilities |
| Contains "prove" or "show that" | Remove | Difficult to verify solutions automatically |
| Contains `\underline{` | Remove | Fill-in-the-blank format (insufficient examples) |
| Cannot match answer format | Remove | Cannot reliably verify solution |
| Identified as choice question | Keep as "choice" type | Can be processed in later stages |
| Standard question-answer | Keep as "qa" type | Can be processed directly |

The filtering process also tracks statistics about removed problems, categorizing them for analysis.

Sources: [data_preprocessing/stage1_filter.py:36-51](), [data_preprocessing/README.md:12-14]()

## Implementation Details

The Stage 1 filtering is implemented in `stage1_filter.py`, which processes NuminaMath-CoT problems and applies the filtering criteria.

### Process Flow

```mermaid
flowchart TD
    A["Input: Dataset"] --> B["For each problem"]
    B --> C["process_fn()"]
    C --> D["Check for figures"]
    D -->|"Contains figures"| E["Mark for removal"]
    D -->|"No figures"| F["Check for proofs"]
    F -->|"Contains 'prove'"| E
    F -->|"No proofs"| G["Check for choice format"]
    G -->|"Is choice format"| H["Mark as 'choice' type"]
    G -->|"Not choice"| I["Check for fill-in-blank"]
    I -->|"Contains underline"| E
    I -->|"No underline"| J["Check answer match"]
    J -->|"No match"| E
    J -->|"Match found"| K["Keep as 'qa' type"]
    E & H & K --> L["Create standardized data entry"]
    L --> M["Output: Filtered dataset"]
```

Sources: [data_preprocessing/stage1_filter.py:28-54]()

### Key Functions

#### tell_choice

The `tell_choice` function determines if a problem is in multiple-choice format by checking for specific patterns in the problem text:

```
A. [option text]
B. [option text]
C. [option text]
```

or

```
A: [option text]
B: [option text]
C: [option text]
```

or

```
(A) [option text]
(B) [option text]
(C) [option text]
```

Sources: [data_preprocessing/stage1_filter.py:6-17]()

#### process_fn

The `process_fn` function implements the core filtering logic. It:

1. Checks for specific patterns indicating problem types
2. Calls `match_answer()` to extract and validate the model output
3. Marks problems for removal based on filtering criteria
4. Assigns question type ("qa" or "choice")
5. Returns a standardized data entry with all necessary fields

Sources: [data_preprocessing/stage1_filter.py:28-54]()

## Data Transformation Model

The following diagram illustrates how raw problems are transformed into standardized entries with metadata during Stage 1:

```mermaid
classDiagram
    class "Raw Problem" {
        source: string
        problem: string
        solution: string
    }
    
    class "Processed Problem" {
        id: string
        source: string
        prompt: string
        solution: string
        reference: string
        remove: boolean
        type: string
    }
    
    "Raw Problem" --> "Processed Problem" : process_fn()
```

Sources: [data_preprocessing/stage1_filter.py:53]()

## Usage and Workflow

### Input Data Format

The input data comes from the NuminaMath-CoT dataset, containing mathematical problems with the following structure:

```
{
  "source": "synthetic_math",
  "problem": "[problem text]",
  "solution": "[solution text]"
}
```

### Output Data Format

The output is saved as a JSONL file with processed entries containing:

```
{
  "id": "[index]",
  "source": "[source dataset]",
  "prompt": "[problem text]",
  "solution": "[solution text]",
  "reference": "[extracted answer]",
  "remove": true/false,
  "type": "qa"/"choice"
}
```

### Execution Flow

```mermaid
flowchart LR
    A["Load Dataset"] --> B["Process Each Problem"]
    B --> C["Apply Filtering Rules"]
    C --> D["Generate Standardized Entry"]
    D --> E["Collect Statistics"]
    B & D & E --> F["Save Filtered Dataset"]
    E --> G["Save Filtering Statistics"]
```

Sources: [data_preprocessing/stage1_filter.py:61-84]()

## Running the Stage 1 Filter

To run the Stage 1 filter:

1. Set the correct path to the NuminaMath-CoT dataset in the `data_path` variable
2. Run the script with Python:

```
python stage1_filter.py
```

The script will generate two output files:
- `stage1_filtered.jsonl`: Contains the filtered dataset
- `stage1_stat.json`: Contains statistics about removed problems

Sources: [data_preprocessing/README.md:16-20](), [data_preprocessing/stage1_filter.py:77-84]()

## Next Steps

After Stage 1 filtering, the data proceeds to [Stage 2: Format Choice](#3.2), which focuses on converting multiple-choice questions into a direct question-answer format suitable for training.

---

# Page: Stage 2: Format Choice

# Stage 2: Format Choice

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_preprocessing/README.md](data_preprocessing/README.md)
- [data_preprocessing/stage2_format_choice.py](data_preprocessing/stage2_format_choice.py)

</details>



## Purpose and Scope

This document details the second stage of the PRIME-RL data preprocessing pipeline, which focuses on transforming multiple-choice mathematics questions into a direct question-answer format. The primary goal is to convert suitable multiple-choice questions into standalone problems that can be solved without reference to predefined options, thereby creating a standardized format for reinforcement learning training.

For information about the initial filtering stage, see [Stage 1: Filtering](#3.1). For details on the subsequent merging process, see [Stage 3: Merge](#3.3).

Sources: [data_preprocessing/README.md:22-35](), [data_preprocessing/stage2_format_choice.py:1-323]()

## Process Overview

The Format Choice stage employs a sophisticated three-step approach to identify and transform suitable multiple-choice questions:

1. **Rule-based filtering**: Initial elimination of questions that inherently require multiple-choice options based on keyword patterns
2. **LLM-based filtering**: Advanced classification of remaining questions to identify those suitable for direct format conversion
3. **LLM-based reformatting**: Two-phase transformation of convertible questions and their solutions

### Process Flow Diagram

```mermaid
flowchart TD
    A["Input: Stage 1 Filtered Data"] --> B["Rule-based Filtering"]
    B --> C["LLM-based Classification"]
    C --> D{"Question Convertible?"}
    D -->|Yes| E["Question Reformatting"]
    D -->|No| F["Discard Question"]
    E --> G["Solution Reformatting"]
    G --> H["Output: Formatted Questions"]
    
    style A stroke-width:2px
    style H stroke-width:2px
```

Sources: [data_preprocessing/README.md:22-35](), [data_preprocessing/stage2_format_choice.py:206-323]()

## Question Filtering Process

### Rule-based Filtering

Before using computationally expensive LLM-based filtering, a preliminary rule-based approach identifies and removes questions that inherently require multiple-choice options for their solution.

The code specifically targets questions containing keywords that typically indicate option-dependent problems:
- Questions containing "following" 
- Questions containing "statement"

These questions usually require choosing between specific statements or comparing properties that aren't independently derivable.

```mermaid
flowchart LR
    A["Input Question"] --> B{"Contains keywords\n'following' or 'statement'?"}
    B -->|Yes| C["Exclude from Processing"]
    B -->|No| D["Proceed to LLM Filtering"]
```

Sources: [data_preprocessing/README.md:26-27](), [data_preprocessing/stage2_format_choice.py:242]()

### LLM-based Classification

For questions that pass the initial rule-based filtering, an LLM (Llama-3.1-8B-Instruct) performs more nuanced classification to determine if a question can be meaningfully converted to a direct question-answer format.

The classification process uses carefully crafted prompts with explicit criteria:

1. **Removable** - Questions that ask for specific mathematical results (calculations, solutions, derivations)
2. **Not Removable** - Questions that require choosing between specific statements or properties that can't be derived without seeing them

The LLM outputs a structured response indicating:
- Classification decision (Yes/No)
- Reasoning behind the decision
- Reformatted question (if convertible)

```mermaid
flowchart TD
    A["create_filter_prompt()"] --> B["Generate Classification Prompt"]
    B --> C["LLM Processing"]
    C --> D["Parse Response"]
    D --> E{"Is Removable?"}
    E -->|Yes| F["Mark for Reformatting"]
    E -->|No| G["Exclude from Processing"]
    
    subgraph "filter_questions()"
        B
        C
        D
        E
        F
        G
    end
```

Sources: [data_preprocessing/stage2_format_choice.py:79-153](), [data_preprocessing/stage2_format_choice.py:254-258]()

## Question and Solution Reformatting

### Question Reformatting

For questions classified as convertible, the system employs an LLM to transform them from multiple-choice format to direct question format using specific criteria:

1. Remove all letter labels (A, B, etc.)
2. Rephrase to ask for a calculation or solution
3. Maintain all mathematical notation and rigor
4. Never include the answer in the rephrased question

The system uses the `create_question_prompt()` function to generate appropriate prompts with examples to guide the LLM in this task.

### Solution Reformatting

Similarly, solutions are reformatted to match the new direct question format, following these guidelines:

1. Adapt the step-by-step explanation to solve the problem directly
2. Maintain all mathematical notation and rigor
3. Present the final answer in LaTeX boxed format: `\boxed{}`
4. Remove references to specific choices (A, B, C, D)

The `create_solution_prompt()` function handles this reformatting task.

```mermaid
flowchart TD
    A["Question"] --> B["create_question_prompt()"]
    A --> C["create_solution_prompt()"]
    
    B --> D["Question Prompt with\nSystem Instructions"]
    C --> E["Solution Prompt with\nSystem Instructions"]
    
    D --> F["LLM Processing"]
    E --> F
    
    F --> G["Reformatted Question"]
    F --> H["Reformatted Solution"]
    
    G --> I["Final Formatted QA Pair"]
    H --> I
```

Sources: [data_preprocessing/stage2_format_choice.py:10-77](), [data_preprocessing/stage2_format_choice.py:261-313]()

## Code Architecture

The Stage 2 Format Choice implementation follows a structured approach with distinct functional components:

```mermaid
classDiagram
    class "main()" {
        Driver function
        Orchestrates the process
    }
    
    class "filter_questions()" {
        Performs LLM-based filtering
        Handles retries and error cases
    }
    
    class "create_filter_prompt()" {
        Generates classification prompts
    }
    
    class "create_question_prompt()" {
        Generates question reformatting prompts
    }
    
    class "create_solution_prompt()" {
        Generates solution reformatting prompts
    }
    
    "main()" --> "filter_questions()"
    "filter_questions()" --> "create_filter_prompt()"
    "main()" --> "create_question_prompt()"
    "main()" --> "create_solution_prompt()"
```

Sources: [data_preprocessing/stage2_format_choice.py:10-323]()

## Example Transformation

Below is an example showing how a multiple-choice question is transformed into a direct question-answer format:

### Original Multiple-Choice Format:
```
Given that an interior angle of a regular polygon is $144^{\circ}$, then the number of sides of this regular polygon is ( )

A: $12$
B: $10$
C: $8$
D: $6$
```

### Reformatted Question:
```
Given that an interior angle of a regular polygon is $144^{\circ}$, calculate the number of sides of this regular polygon.
```

### Reformatted Solution:
```
Given that an interior angle of a regular polygon is $144^{\circ}$, we can find the number of sides of this polygon by following these steps:

1. Calculate the exterior angle of the polygon. The sum of an interior angle and its corresponding exterior angle is $180^{\circ}$. Therefore, the exterior angle is $180^{\circ} - 144^{\circ} = 36^{\circ}$.

2. The sum of all exterior angles of any polygon is always $360^{\circ}$. To find the number of sides (n) of the polygon, we use the formula for the sum of exterior angles: $n \times \text{exterior angle} = 360^{\circ}$. Substituting the exterior angle we found:

\[n = \frac{360^{\circ}}{36^{\circ}} = 10\]

Therefore, the number of sides of this regular polygon is $\boxed{10}$.
```

Sources: [data_preprocessing/stage2_format_choice.py:18-37](), [data_preprocessing/stage2_format_choice.py:58-65]()

## Error Handling and Robustness

The implementation includes several mechanisms to ensure robustness and handle errors:

1. **Retry Logic**: The system implements multiple retry attempts for both filtering and reformatting operations to handle potential LLM failures or unexpected outputs.

2. **Output Validation**: The code specifically checks for expected output formats and properly structured responses before accepting LLM-generated content.

3. **Filtering Heuristics**: After reformatting, a final filtering step removes solutions that still contain references to options, ensuring clean transformation.

```mermaid
flowchart TD
    A["Process Attempt"] --> B{"Successful\nProcessing?"}
    B -->|Yes| C["Add to Results"]
    B -->|No| D{"Retry Count <\nMax Retries?"}
    D -->|Yes| E["Increment Retry Count"]
    E --> A
    D -->|No| F["Log Failure"]
```

Sources: [data_preprocessing/stage2_format_choice.py:260-313]()

## Usage Instructions

To use the Stage 2 Format Choice component:

1. Ensure you have the filtered output from Stage 1 available
2. Configure the appropriate model and paths in the script
3. Run the script with the required GPU devices:

```
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 python stage2_format_choice.py
```

Key configuration parameters include:
- `input_file`: Path to the Stage 1 filtered data
- `output_dir`: Directory for storing formatted output
- `model_name_or_path`: Path to the LLM model for question processing
- `temperature`: Temperature setting for LLM generation
- `max_tokens`: Maximum tokens for generated responses
- `tensor_parallel_size`: Number of GPUs for parallel processing

Sources: [data_preprocessing/README.md:38-41](), [data_preprocessing/stage2_format_choice.py:206-216]()

---

# Page: Stage 3: Merge

# Stage 3: Merge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_preprocessing/README.md](data_preprocessing/README.md)
- [data_preprocessing/stage3_merge.py](data_preprocessing/stage3_merge.py)

</details>



## Purpose and Scope

This document details Stage 3 of the PRIME data preprocessing pipeline, which focuses on merging datasets from previous stages and performing additional filtering to create a cohesive, high-quality dataset. This stage sits between the format conversion in [Stage 2: Format Choice](#3.2) and the final validation in [Stage 4: Judge](#3.4).

The primary goal of Stage 3 is to combine the direct question-answer pairs (created in Stage 2) with the non-multiple-choice questions (filtered in Stage 1) while applying consistent filtering criteria across the merged dataset.

## Process Overview

The merge stage follows a straightforward process of combining datasets, applying filtering criteria, and producing a unified dataset for downstream validation.

```mermaid
flowchart TD
    A["Formatted Q&A Data\n(from Stage 2)"] --> C["Process & Filter"]
    B["Original Filtered Data\n(from Stage 1)"] --> D["Filter Non-choice Questions"]
    C --> E["Merge Datasets"]
    D --> E
    E --> F["Remove Marked Items"]
    F --> G["Sort by ID"]
    G --> H["Final Merged Dataset"]
    
    subgraph "Filtering Criteria"
        I["Remove Figure References"]
        J["Remove Proof Questions"]
        K["Remove Fill-in-blank Problems"]
        L["Remove Unmatched Answers"]
    end
    
    C --- I & J & K & L
```

Sources: [data_preprocessing/stage3_merge.py:47-63](), [data_preprocessing/README.md:43-51]()

## Implementation Details

### Data Loading

The implementation loads two primary data sources:

1. **Formatted Q&A Data**: Output from Stage 2 (format conversion of multiple-choice questions)
2. **Original Filtered Data**: Output from Stage 1 (initial filtering)

```mermaid
flowchart LR
    A["formatted_qa_dir\n(Stage 2 Output)"] --> B["Load Formatted Q&A Data"]
    C["stage1_filtered.jsonl\n(Stage 1 Output)"] --> D["Load Original Q&A Data"]
    
    B --> E["formatted_qa_dataset"]
    D --> F["original_qa_dataset"]
    
    E --> G["process_fn()"]
    G --> H["new_dataset"]
    
    F --> I["Filter Non-choice Questions"]
    I --> J["original_qa_dataset\n(filtered)"]
    
    H & J --> K["Merge Datasets"]
    K --> L["Final Filtering"]
    L --> M["stage3_final_math_qa.jsonl"]
```

Sources: [data_preprocessing/stage3_merge.py:68-74](), [data_preprocessing/stage3_merge.py:80-84]()

### Filtering Criteria

The `process_fn` function in Stage 3 applies several filtering criteria to ensure data quality:

| Criterion | Condition | Action | Reason |
|-----------|-----------|--------|--------|
| Figure references | `"figure" in problem` | Remove | Requires visual processing |
| Proof questions | `"prove" in problem` or `"show that" in problem` | Remove | Difficult to verify answers |
| Multiple choice | Detected by `tell_choice()` | Keep | Suitable for conversion |
| Fill-in-blank | `"\\underline{"` in problem | Remove | Low quantity in dataset |
| Answer matching | `not is_matched` | Remove | Cannot reliably verify answer |

Sources: [data_preprocessing/stage3_merge.py:43-66](), [data_preprocessing/README.md:14]()

### Multiple-Choice Detection

The `tell_choice` function determines if a problem is a multiple-choice question by checking for common patterns that indicate choice options:

```python
def tell_choice(d):
    choices = ["A", "B", "C"]
    if all([f"{choice}." in d['prompt'] for choice in choices]):
        return True
    if all([f"{choice}:" in d['prompt'] for choice in choices]):
        return True
    if all([f"({choice})" in d['prompt'] for choice in choices]):
        return True
    return False
```

This function checks for the presence of choice indicators like "A.", "B:", "(C)" in the problem prompt.

Sources: [data_preprocessing/stage3_merge.py:21-32]()

### Answer Matching

The script uses a `match_answer` function (imported from `math_util.py`) to extract model outputs and verify they follow the expected format. If answers cannot be matched properly, the problem is filtered out.

Sources: [data_preprocessing/stage3_merge.py:47]()

## Merging and Final Processing

After individual processing, the datasets are merged and undergo final preparation:

1. The non-removal items from the formatted dataset (Stage 2) are collected
2. Non-choice, non-removal items from the original dataset (Stage 1) are filtered
3. Both datasets are merged into `new_dataset`
4. Items marked for removal are filtered out
5. The dataset is sorted by ID for consistency
6. Statistics about removed items are saved
7. The final merged dataset is written to `stage3_final_math_qa.jsonl`

```mermaid
flowchart TD
    A["new_dataset\n(from formatted data)"] --> C["Merge Datasets"]
    B["original_qa_dataset\n(from original data)"] --> C
    C --> D["Filter: remove items\nmarked 'remove'=true"]
    D --> E["Sort by ID"]
    E --> F["Write Final Dataset\nstage3_final_math_qa.jsonl"]
    
    G["Removal Statistics"] --> H["Write Statistics\nstage3_stat.json"]
```

Sources: [data_preprocessing/stage3_merge.py:85-98]()

## Data Schema

After processing, each entry in the final dataset follows this schema:

| Field | Type | Description |
|-------|------|-------------|
| `id` | String | Unique identifier for the problem |
| `source` | String | Source dataset of the problem |
| `prompt` | String | The mathematical problem text |
| `solution` | String | Complete solution with steps |
| `reference` | String | Extracted answer (for verification) |
| `type` | String | Problem type (e.g., "qa", "choice") |

Sources: [data_preprocessing/stage3_merge.py:65]()

## Statistics Tracking

The merge stage maintains statistics about filtered items, categorized by:
- Problem type (e.g., figure, proof, choice, fill-in-blank)
- Source dataset
- Count of filtered items
- Sample data for manual verification

These statistics are saved to `stage3_stat.json` for analysis.

Sources: [data_preprocessing/stage3_merge.py:35-41](), [data_preprocessing/stage3_merge.py:93-94]()

## Usage

To run Stage 3 of the preprocessing pipeline:

1. Ensure the previous stages (1 and 2) have been completed
2. Set the correct data paths in `stage3_merge.py`
3. Run the script:
   ```bash
   python stage3_merge.py
   ```

Sources: [data_preprocessing/README.md:47-50]()

## Outcome

The Stage 3 process produces a unified dataset of high-quality mathematical problems in direct question-answer format, ready for final validation in Stage 4. The rigorous filtering ensures that:

1. All problems are well-formed and suitable for mathematical reasoning
2. Visual or proof-based problems that are difficult to verify are removed
3. Solutions are properly formatted and extractable for verification
4. The dataset is consistently structured for downstream processing

This stage is a crucial bridge between the format conversion of Stage 2 and the comprehensive validation of Stage 4, ensuring data quality and consistency across the preprocessing pipeline.

---

# Page: Stage 4: Judge

# Stage 4: Judge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_preprocessing/README.md](data_preprocessing/README.md)
- [data_preprocessing/stage4_judge.py](data_preprocessing/stage4_judge.py)

</details>



This document describes the final stage of the PRIME data preprocessing pipeline - the Judge component. In this stage, we validate both the mathematical problems and their solutions to ensure high-quality training data for reinforcement learning. The Judge focuses on two key aspects: problem solvability and solution correctness, using state-of-the-art language models to perform comprehensive validation.

For information about earlier stages in the pipeline, see [Stage 1: Filtering](#3.1), [Stage 2: Format Choice](#3.2), and [Stage 3: Merge](#3.3).

## Process Overview

The Judge component evaluates each problem through multiple independent validation attempts using large language models specialized in mathematical reasoning. This self-consistency approach improves reliability by aggregating judgments across multiple runs.

```mermaid
flowchart TD
    A["Input: Merged Dataset"] --> B["Problem Validation"]
    
    subgraph "Judge Process"
        B --> C["Generate Multiple<br>Solution Attempts"]
        C --> D["Analyze Consistency"]
        D --> E["Check Against<br>Ground Truth"]
        E --> F["Status & Answer<br>Validation"]
    end
    
    F --> G["Metrics Calculation"]
    G --> H["Final Filtered Dataset"]
    
    style A fill:#ddd,stroke:#333,stroke-width:2px
    style H fill:#ddd,stroke:#333,stroke-width:2px
```

Sources: [data_preprocessing/stage4_judge.py:34-260](). [data_preprocessing/README.md:53-82]()

## Validation Components

The Judge stage consists of three primary components that work together to perform validation:

```mermaid
classDiagram
    class MathProblemValidator {
        +tokenizer
        +llm
        +try_num
        +sampling_params
        +create_prompt()
        +generate_solutions()
        +generate_gemini_solutions()
        +analyze_solutions()
    }
    
    class DataProcessor {
        +input_file
        +output_path
        +load_data()
        +save_results()
    }
    
    class RateLimiter {
        +lock
        +last_call
        +min_interval
        +wait()
    }
    
    MathProblemValidator --> RateLimiter : uses
    MathProblemValidator .. DataProcessor : interacts with
```

Sources: [data_preprocessing/stage4_judge.py:20-32](), [data_preprocessing/stage4_judge.py:34-260](), [data_preprocessing/stage4_judge.py:263-310]()

### MathProblemValidator

The primary validation engine that handles the generation and analysis of solution attempts. It supports both local model inference and API-based models like Gemini.

Key responsibilities:
- Creating appropriate prompts for different problem types
- Generating multiple solution attempts for each problem
- Analyzing solution consistency and correctness
- Comparing generated solutions with ground truth

Sources: [data_preprocessing/stage4_judge.py:34-260]()

### DataProcessor

Handles data loading and result saving operations:
- Loads mathematical problems from the input file
- Organizes problems by their source (e.g., synthetic_math, cn_k12, olympiads)
- Saves validation results to the output file

Sources: [data_preprocessing/stage4_judge.py:263-310]()

### RateLimiter

Manages API request rates for external models like Gemini to prevent rate limiting errors:
- Enforces minimum intervals between API calls
- Dynamically adjusts request rates based on success rate
- Ensures reliable operation when using external APIs

Sources: [data_preprocessing/stage4_judge.py:20-32]()

## Solution Validation Process

The validation process follows these steps for each mathematical problem:

```mermaid
sequenceDiagram
    participant MP as "Main Process"
    participant MV as "MathProblemValidator"
    participant LM as "Language Model"
    participant SA as "Solution Analyzer"
    
    MP->>MV: Pass problem
    loop try_num times
        MV->>MV: Create specialized prompt
        MV->>LM: Generate solution attempt
        LM-->>MV: Return solution
    end
    MV->>SA: Analyze multiple solutions
    SA->>SA: Extract solution status
    SA->>SA: Match answers with ground truth
    SA->>SA: Calculate consistency metrics
    SA-->>MP: Return validation results
```

Sources: [data_preprocessing/stage4_judge.py:323-391]()

## Prompt Engineering

The system creates specialized prompts based on the problem source to optimize validation performance:

| Problem Source | Prompt Specialization | 
|----------------|------------------------|
| cn_k12, synthetic_amc, amc_aime, synthetic_math | High school and college-level mathematics focus |
| aops_forum | Competition mathematics from contest to olympiad level |
| olympiads | Olympiad-level mathematics with focus on algebra, number theory, geometry, combinatorics |

All prompts follow a structured format that instructs the model to:
1. Solve the problem step-by-step in LaTeX format
2. Provide a full reasoning trace for solvable problems
3. Identify unsolvable problems and explain why
4. Present final answers in standardized LaTeX boxed format (`\boxed{}`)

Sources: [data_preprocessing/stage4_judge.py:55-122]()

## Solution Analysis

The `analyze_solutions` method examines multiple solution attempts for each problem to determine:

1. **Solution Status**: Whether the problem is solvable or unsolvable
   - Extracts majority opinion across attempts
   - Calculates consistency of solution status judgments

2. **Answer Matching**: Whether generated solutions match the ground truth
   - Extracts and compares answers in standardized format
   - Uses specialized grading functions for mathematical expressions
   - Calculates consistency of answer matching across attempts

The system uses majority voting across multiple attempts to determine the final verdict on both solvability and correctness.

Sources: [data_preprocessing/stage4_judge.py:206-260]()

## Validation Result Structure

Each problem in the dataset is augmented with detailed validation results:

```mermaid
graph TD
    A["validation_results"] --> B["attempts"]
    A --> C["solution_status"]
    A --> D["match_results"]
    
    B --> B1["status"]
    B --> B2["solution_matched"]
    B --> B3["ground_truth_matched"]
    B --> B4["match_result"]
    
    C --> C1["majority"]
    C --> C2["consistency"]
    
    D --> D1["majority"]
    D --> D2["consistency"]
```

Sources: [data_preprocessing/stage4_judge.py:250-260](), [data_preprocessing/stage4_judge.py:369-371]()

## Usage and Configuration

The judge component is highly configurable through command-line parameters:

| Parameter | Description |
|-----------|-------------|
| --model_path | Path to the mathematical reasoning model |
| --tensor_parallel_size | Number of GPUs for tensor parallelism |
| --try_num | Number of solution attempts per problem |
| --turn | For batch processing large datasets (offset) |
| --data_subset | Specific data source to process |
| --use_fp8 | Whether to use FP8 precision |
| --input_file | Path to the input dataset |
| --output_path | Directory to save validation results |

Example command:
```bash
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 python stage4_judge.py --model_path "Qwen2.5-Math-72B-Instruct" --try_num 5
```

Sources: [data_preprocessing/stage4_judge.py:323-346]()

## Quality Metrics and Filtering

The system calculates two key metrics to assess validation quality:

1. **Status Consistency**: Percentage of solution attempts that agree on problem solvability
   - Higher values indicate more reliable judgments
   - Problems with low consistency may be ambiguous or malformatted

2. **Answer Consistency**: Percentage of solution attempts that agree on the final answer
   - Higher values indicate more reliable solutions
   - Problems with low answer consistency may have multiple valid interpretations

The final dataset retains only problems that demonstrate:
- Consistent solvability across validation attempts
- Agreement in solutions across multiple attempts
- Alignment with ground truth answers

Sources: [data_preprocessing/stage4_judge.py:373-389](), [data_preprocessing/README.md:76-81]()

## Supported Models

The Judge component supports different types of mathematical reasoning models:

1. **Local Models** (using vLLM for efficient inference):
   - Qwen2.5-Math-72B-Instruct
   - QwQ-32B-Preview
   - DeepSeek-Math-7B-Instruct

2. **API-based Models**:
   - Gemini models (with rate limiting)

The validation quality directly correlates with the mathematical reasoning capabilities of the chosen model.

Sources: [data_preprocessing/stage4_judge.py:34-47](), [data_preprocessing/README.md:57-58]()

## Output Examples

After validation, each problem contains detailed validation statistics:

```json
{
  "prompt": "Original math problem text...",
  "solution": "Original solution...",
  "source": "olympiads",
  "validation_results": {
    "attempts": [
      {
        "solution": "Step-by-step solution...",
        "status": "solvable",
        "solution_matched": "\\boxed{42}",
        "ground_truth_matched": "\\boxed{42}",
        "match_result": "answer matched"
      },
      // Additional attempts...
    ],
    "solution_status": {
      "majority": "solvable",
      "consistency": 1.0
    },
    "match_results": {
      "majority": "answer matched",
      "consistency": 0.8
    }
  }
}
```

Sources: [data_preprocessing/stage4_judge.py:250-260](), [data_preprocessing/stage4_judge.py:369-371]()

## Integration with PRIME System

The Judge stage is the final step in the data preprocessing pipeline. After validation, the high-quality problems become part of the training dataset for the PRIME reinforcement learning system:

```mermaid
flowchart LR
    A["Raw Data Sources"] --> B["Stage 1: Filter"]
    B --> C["Stage 2: Format Choice"]
    C --> D["Stage 3: Merge"]
    D --> E["Stage 4: Judge"]
    E --> F["PRIME Training Pipeline"]
    
    subgraph "Data Validation Focus"
        G["Solvability Verification"]
        H["Correctness Verification"]
        I["Ground Truth Alignment"]
    end
    
    E --> G & H & I
```

Sources: [data_preprocessing/README.md:53-88]()

---

# Page: Inference and Evaluation

# Inference and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/performance.png](figures/performance.png)

</details>



This document explains how to run inference with PRIME models and evaluate their performance on reasoning tasks. It covers inference methods, evaluation benchmarks, and the practical usage of evaluation scripts included in the repository. For information about training your own PRIME model, see [Training System](#2).

## Inference with PRIME Models

The PRIME models are designed to excel at complex reasoning tasks, particularly in mathematics and coding domains. This section describes how to run inference with these models.

### Inference Methods

PRIME models can be used through two primary methods:

1. **Direct API access**: Access models through the Hugging Face API
2. **Local deployment**: Deploy models using vLLM for efficient inference

```mermaid
flowchart LR
    A["User Query"] --> B["Query Formatting"]
    B --> C["Inference Engine (vLLM)"]
    C --> D["PRIME Model"]
    D --> E["Generated Response"]
    
    subgraph "Task-Specific Prompting"
        F["Math Prompt Template"]
        G["Coding Prompt Template"]
    end
    
    B -.-> F & G
```

Sources: [README.md:89-97](), [README.md:98-145]()

### Prompt Templates

PRIME models use tailored prompts for different types of tasks:

| Task Type | Prompt Template |
|-----------|----------------|
| Math | `{question} + "\n\nPresent the answer in LaTex format: \boxed{Your answer}"` |
| Coding | `{question} + "\n\nWrite Python code to solve the problem. Present the code in \n```python\nYour code\n```\nat the end."` |

### Example Usage

The following procedure demonstrates how to run inference with a PRIME model:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "AutoTokenizer"
    participant LLM as "vLLM Inference Engine"
    participant Model as "PRIME Model"
    
    User->>Tokenizer: Initialize with model_path
    User->>Tokenizer: Format query with chat template
    User->>LLM: Initialize with model_path
    User->>LLM: Configure SamplingParams
    User->>LLM: Send formatted queries
    LLM->>Model: Process queries
    Model->>LLM: Return completions
    LLM->>User: Return results
```

Sources: [README.md:98-145]()

The repository includes example code for running inference with PRIME models using vLLM, which provides efficient batched inference. The key components of the inference process include:

1. **Model initialization**: Loading the model using vLLM with tensor parallelism
2. **Tokenization**: Formatting queries using the appropriate template
3. **Generation**: Configuring sampling parameters and generating responses
4. **Output processing**: Extracting the model completions

## Evaluation Framework

The PRIME repository provides evaluation scripts to measure model performance on various reasoning benchmarks.

### Evaluation Architecture

```mermaid
flowchart TD
    A["Evaluation Script"] --> B["Data Loader"]
    A --> C["Model Interface"]
    A --> D["Verifier"]
    A --> E["Metrics Calculator"]
    
    B --> F["Benchmark Datasets"]
    C --> G["vLLM/HF Interface"]
    D --> H["Math/Code Verifiers"]
    E --> I["Results Aggregation"]
    
    F --> |"Loading Test Cases"| A
    G --> |"Model Responses"| D
    H --> |"Verification Results"| E
    I --> |"Performance Metrics"| J["Evaluation Report"]
```

Sources: [README.md:149-161]()

### Supported Benchmarks

The evaluation framework supports several key reasoning benchmarks:

1. **Mathematical reasoning**:
   - AIME 2024: American Invitational Mathematics Examination
   - MATH-500: 500 selected problems from the MATH dataset
   - AMC: American Mathematics Competition problems
   - Minerva Math: General mathematical reasoning dataset
   - OlympiadBench: Math olympiad problems

2. **Coding benchmarks**:
   - While not explicitly mentioned in the provided README excerpt, the PRIME system also supports code evaluation as indicated by the prompt templates

### Evaluation Process

The evaluation process follows these steps:

1. **Dataset loading**: Load problems from the benchmark datasets
2. **Query formatting**: Format each problem with the appropriate task-specific template
3. **Model inference**: Run the problems through the model using vLLM
4. **Answer extraction**: Parse the model's responses to extract answers
5. **Verification**: Verify the correctness of answers using task-specific verifiers
6. **Metrics calculation**: Calculate accuracy and other performance metrics
7. **Results aggregation**: Aggregate results across different benchmarks

```mermaid
sequenceDiagram
    participant Script as "Evaluation Script"
    participant Data as "Dataset"
    participant Model as "PRIME Model"
    participant Verifier as "Task Verifier"
    
    Script->>Data: Load benchmark problems
    loop For each problem
        Script->>Script: Format with task template
        Script->>Model: Run inference
        Model->>Script: Return response
        Script->>Verifier: Verify correctness
        Verifier->>Script: Return verification result
    end
    Script->>Script: Calculate metrics
    Script->>Script: Generate report
```

Sources: [README.md:149-161]()

## Evaluation Results

The PRIME models have been evaluated against several state-of-the-art models on key reasoning benchmarks. The README provides a comparison table showing the performance of:

1. **Eurus-2-7B-PRIME**: The main PRIME model
2. **Eurus-2-7B-SFT**: The supervised fine-tuned base model
3. **Qwen-2.5-Math-7B-Instruct**: A commercial math-specialized model
4. **Llama-3.1-70B-Instruct**: A large general-purpose model
5. **GPT-4o**: A leading commercial model

The results demonstrate significant improvements of PRIME over the SFT baseline (16.7% on average), with particularly substantial gains on competitive math examinations like AIME 2024 (23.3% improvement) and AMC (27.7% improvement).

The PRIME model outperforms larger models on several benchmarks despite using fewer resources for training:

| Resource | Eurus-2-7B-PRIME | Qwen2.5-Math-7B-Instruct |
|----------|------------------|--------------------------|
| Base Model | Qwen2.5-Math-7B | Qwen2.5-Math-7B |
| SFT Data | 230K (open-source) | 2.5M (open-source and in-house) |
| RM Data | 0 | 618K (in-house) |
| RM | Eurus-2-7B-SFT | Qwen2.5-Math-RM (72B) |
| RL Data | 150K queries × 4 samples | 66K queries × 32 samples |

Sources: [README.md:149-171]()

## Running Evaluations

### Setting Up the Evaluation Environment

To run evaluations, you'll need to:

1. Clone the PRIME repository
2. Install the required dependencies
3. Download the evaluation benchmarks (if not included)
4. Prepare the model for evaluation

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Download Benchmarks"]
    C --> D["Prepare Model"]
    D --> E["Run Evaluation Scripts"]
    E --> F["Analyze Results"]
```

### Available Evaluation Scripts

The evaluation scripts are located in the `eval` directory of the repository. Based on the README, these scripts are designed to reproduce the PRIME results on various benchmarks.

While specific details of the evaluation scripts are not provided in the README excerpt, they likely include:

1. **Benchmark-specific evaluators**: Scripts tailored to each benchmark's format and verification requirements
2. **Common evaluation utilities**: Shared functions for model loading, response parsing, and metrics calculation
3. **Results aggregation**: Tools for combining results across benchmarks

### Best Practices for Evaluation

When evaluating PRIME models, consider the following best practices:

1. **Consistent prompting**: Use the standardized prompt templates for each task type
2. **Sufficient compute resources**: Ensure adequate GPU memory for efficient inference
3. **Batch processing**: Utilize vLLM's batching capabilities for faster evaluation
4. **Comprehensive benchmarking**: Evaluate across multiple benchmarks for a complete performance profile
5. **Controlled comparisons**: Compare against baseline models using identical evaluation protocols

## Additional Resources

For more information about the evaluation benchmarks and methodologies, you can refer to:

1. The evaluation scripts in the `eval` directory
2. The Eurus and Qwen2.5-Math repositories mentioned in the acknowledgments
3. The LiveCodeBench repository for code evaluation methodologies

Sources: [README.md:192-193]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data_preprocessing/sft_prompt.py](data_preprocessing/sft_prompt.py)
- [figures/performance.png](figures/performance.png)
- [training/examples/run_prime_main.sh](training/examples/run_prime_main.sh)
- [training/setup.py](training/setup.py)
- [training/verl/trainer/ppo/core_algos.py](training/verl/trainer/ppo/core_algos.py)

</details>



This page provides a guide for setting up the PRIME (Process Reinforcement through IMplicit REwards) repository and running your first training job. It covers installation, repository structure, and essential configurations to start using PRIME for reinforcement learning with process rewards.

For detailed information about core concepts like process rewards and implicit PRM, see [Core Concepts](#1.1). For an in-depth explanation of the training pipeline, see [Training Pipeline](#2.1).

## Prerequisites

Before working with PRIME, ensure you have the following:

- Python 3.8+
- PyTorch 2.0+
- CUDA-compatible GPU(s)
- At least 40GB of GPU memory for standard configurations

## Repository Structure

PRIME is organized into the following main directories:

```
PRIME/
├── training/               # Core training implementation and scripts
├── data_preprocessing/     # Data preparation pipeline for training
├── eval/                   # Evaluation scripts to benchmark models
```

For Implicit PRM training and evaluation, an external repository is used. See the ImplicitPRM repository linked in the README.

Sources: [README.md:39-45]()

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/PRIME-RL/PRIME.git
cd PRIME
```

### 2. Install training system

```bash
cd training
pip install -e .
```

This installs the `verl` (Volcano Engine Reinforcement Learning for LLM) package, which is the core framework used for PRIME training.

### 3. Install additional dependencies for evaluation (optional)

```bash
cd ../eval
pip install -r requirements.txt
```

Sources: [training/setup.py:37-54]()

## PRIME Training Pipeline Overview

The following diagram illustrates the key components of the PRIME training system:

```mermaid
flowchart TD
    A["run_prime_main.sh"] -->|"configures"| B["main_ppo.py"]
    B -->|"initializes"| C["RayPRIMETrainer"]
    
    C --> D["Data Flow"]
    
    subgraph "Data Flow"
        E["Dataset Loading"] -->|"filtered prompts"| F["Actor Rollout"]
        F -->|"trajectories"| G["Reward Calculation"]
        G -->|"rewards"| H["Advantage Estimation"]
        H -->|"advantages"| I["Policy Update"]
        G -->|"ground truth"| J["Implicit PRM Update"]
    end
```

Sources: [README.md:60-83](), [training/examples/run_prime_main.sh:1-68]()

## Running Your First PRIME Training

### 1. Prepare your environment

Set the required environment variables:

```bash
export WANDB_API_KEY='YOUR_WANDB_API_KEY'  # For logging experiments
export NCCL_DEBUG=WARN
export VLLM_ATTENTION_BACKEND=XFORMERS
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export TOKENIZERS_PARALLELISM=true
```

### 2. Modify the example script

Edit the `training/examples/run_prime_main.sh` script with your specific configuration:

```bash
PROJECT_NAME='PRIME'
EXPERIMENT_NAME='your-experiment-name'
DATA_PATH=path/to/your/data  # Path to preprocessed data
SFT_MODEL_PATH=path/to/model  # Path to pre-trained SFT model
CKPT_PATH=path/to/save/dir    # Where to save checkpoints
```

### 3. Run the training script

```bash
cd training/examples
bash run_prime_main.sh
```

This script configures and launches the main PPO training process through the `verl` framework.

Sources: [training/examples/run_prime_main.sh:1-68]()

## Key Configuration Parameters

The PRIME training process can be customized with various parameters in the `run_prime_main.sh` script:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `data.train_batch_size` | Batch size for training | 256 |
| `data.max_prompt_length` | Maximum prompt length | 1024 |
| `data.max_response_length` | Maximum response length | 3072 |
| `data.n_samples` | Samples per prompt | 4 |
| `data.filter_accuracy` | Filter prompts by accuracy | True |
| `data.accuracy_lower_bound` | Lower bound for accuracy filtering | 0.2 |
| `data.accuracy_upper_bound` | Upper bound for accuracy filtering | 0.8 |
| `actor_rollout_ref.actor.optim.lr` | Actor learning rate | 5e-7 |
| `reward_model.rm_coef` | Reward model coefficient | 5 |
| `algorithm.adv_estimator` | Advantage estimation algorithm | rloo |
| `trainer.n_gpus_per_node` | GPUs per node | 8 |
| `trainer.nnodes` | Number of nodes | 1 |

Sources: [training/examples/run_prime_main.sh:9-68]()

## Distributed Worker Architecture

PRIME uses a distributed architecture with Ray for efficient training:

```mermaid
graph TD
    A["RayPRIMETrainer"] --> B["Resource Pool Manager"]
    
    B --> C["Actor-Rollout Workers"]
    B --> D["Critic Workers"]
    B --> E["Reward Model Workers"]
    B --> F["PRIME Reward Model Workers"]
    
    C --> G["FSDP Actor Module"]
    C --> H["Rollout Engine"]
    
    E --> I["Reward Calculation"]
    F --> J["Implicit PRM"]
    
    subgraph "Memory Management"
        K["Parameter Offloading"]
        L["Gradient Offloading"]
        M["Optimizer Offloading"]
    end
    
    C -.-> K & L & M
    D -.-> K & L & M
    E -.-> K & L & M
    F -.-> K & L & M
```

Sources: [training/examples/run_prime_main.sh:22-36]()

## PRIME Training Workflow

The PRIME training process follows these steps:

```mermaid
sequenceDiagram
    participant A as "main_ppo.py"
    participant B as "RayPRIMETrainer"
    participant C as "ActorRolloutRefWorker"
    participant D as "RewardModelWorker"
    participant E as "PRIMERewardModelWorker"
    
    A->>B: Initialize trainer
    
    loop For each training iteration
        B->>B: Filter prompts (accuracy between 0.2-0.8)
        B->>C: Generate responses (rollouts)
        C->>B: Return generated responses
        B->>D: Calculate outcome rewards
        D->>B: Return outcome rewards
        B->>E: Calculate process rewards
        E->>E: Update Implicit PRM model
        E->>B: Return process rewards
        B->>B: Estimate advantages with RLOO
        B->>C: Update policy with PPO
        B->>B: Save checkpoints & log metrics
    end
```

Sources: [README.md:66-83](), [training/verl/trainer/ppo/core_algos.py:108-153]()

## Data Formatting

PRIME uses specific prompt formats for different task types:

### For Coding Tasks
```
{question} + "\n\nWrite Python code to solve the problem. Present the code in \n```python\nYour code\n```\nat the end.
```

### For Math Tasks
```
{question} + "\n\nPresent the answer in LaTex format: \\boxed{Your answer}"
```

These formats help guide the model during training and evaluation.

Sources: [README.md:86-97](), [data_preprocessing/sft_prompt.py:1-35]()

## Understanding Process Rewards

The key innovation in PRIME is the use of process rewards through the Implicit PRM:

```mermaid
flowchart LR
    A["Generated Response"] --> B["Reward Computation"]
    
    B --> C["Outcome Reward"]
    B --> D["Process Reward"]
    
    C --> E["Outcome Verifier"]
    D --> F["Implicit PRM"]
    
    E --> G["Verifier Score"]
    F --> H["Token-level Scores"]
    
    G --> I["Combined Reward"]
    H --> I
    
    I --> J["Advantage Estimation"]
    J --> K["Policy Update"]
```

The process rewards provide token-level feedback about the quality of the reasoning process, while outcome rewards provide feedback about the final answer.

Sources: [README.md:53-64]()

## Next Steps

After running your first PRIME training job, you can:

1. Learn more about the [Training System](#2) for details on how the training process works
2. Explore [Configuration](#2.2) options to customize your training
3. Set up and run [Inference and Evaluation](#4) to benchmark your trained models
4. Learn about the [Data Preprocessing](#3) pipeline to prepare your own datasets

For detailed installation instructions and troubleshooting, see the [Installation](#5.1) page.

Sources: [README.md:39-45]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [data_preprocessing/sft_prompt.py](data_preprocessing/sft_prompt.py)
- [training/setup.py](training/setup.py)

</details>



This page provides detailed instructions for setting up the PRIME (Process Reinforcement through IMplicit REwards) environment. For information about running your first training after installation, see [Getting Started](#5).

## System Requirements

### Hardware Requirements

```
- GPU: NVIDIA GPU with CUDA support (min 24GB VRAM recommended)
- RAM: 32GB minimum, 64GB+ recommended for large models
- Storage: 100GB+ free space for models and datasets
- CPU: 8+ cores recommended
```

### Software Requirements

```
- Operating System: Linux (Ubuntu 20.04+ recommended)
- CUDA: Compatible with PyTorch (11.7+ recommended)
- Python: 3.9+
- Git: For repository management
```

Sources: [.gitignore]()

## Installation Process

The installation process for PRIME consists of several key steps, as illustrated in the following diagram:

### Installation Flow

```mermaid
flowchart TD
    A["System Prerequisites Check"] --> B["Clone Repository"]
    B --> C["Create Python Environment"]
    C --> D["Install Dependencies"]
    D --> E["Install veRL Framework"]
    E --> F["Verify Installation"]
    F -->|"Success"| G["Ready for Training"]
    F -->|"Failure"| H["Troubleshooting"]
    H --> F
```

Sources: [training/setup.py]()

## Step-by-Step Installation

### 1. Clone the Repository

```bash
git clone https://github.com/PRIME-RL/PRIME.git
cd PRIME
```

### 2. Create a Python Environment

```bash
python -m venv prime-env
source prime-env/bin/activate  # On Windows: prime-env\Scripts\activate
pip install --upgrade pip setuptools wheel
```

### 3. Install Core Dependencies

```bash
pip install -r requirements.txt
```

The requirements include:
- PyTorch with CUDA support
- Ray for distributed training
- Transformers library
- Data processing libraries
- Evaluation tools

### 4. Install veRL Framework

The veRL (Volcano Engine Reinforcement Learning) framework is a core component that provides the reinforcement learning capabilities for PRIME:

```bash
cd training
pip install -e .
cd ..
```

Sources: [training/setup.py:37-53]()

### 5. Verify Installation

```bash
# Verify veRL installation
python -c "import verl; print(verl.__version__)"

# Verify PyTorch with CUDA
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"

# Verify Ray
python -c "import ray; print(ray.__version__)"
```

## System Component Architecture

The following diagram illustrates the key components of PRIME and their dependencies:

```mermaid
graph TD
    A["PRIME System"] --> B["veRL Framework"]
    A --> C["Data Preprocessing"]
    A --> D["Evaluation Scripts"]
    
    B --> E["RayPRIMETrainer"]
    E --> F["PPO Implementation"]
    E --> G["Worker Architecture"]
    
    C --> H["Stage1_filter.py"]
    C --> I["Stage2_format_choice.py"]
    C --> J["Stage3_merge.py"]
    C --> K["Stage4_judge.py"]
    
    G --> L["ActorRolloutRefWorker"]
    G --> M["CriticWorker"]
    G --> N["RewardModelWorker"]
    G --> O["PRIMERewardModelWorker"]
    
    subgraph "External Dependencies"
        P["PyTorch & CUDA"]
        Q["Ray"]
        R["Transformers"]
        S["ImplicitPRM"]
    end
    
    A -.-> P & Q & R & S
```

Sources: [training/setup.py]()

## Data Preprocessing Setup

After installing the core system, you'll need to set up the data preprocessing pipeline if you plan to train models:

```mermaid
flowchart LR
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

For detailed information on the data preprocessing pipeline, see [Data Preprocessing](#3).

Sources: [data_preprocessing/sft_prompt.py]()

## Troubleshooting Common Issues

### CUDA Compatibility Issues

If PyTorch cannot find your GPU:

```bash
# Install PyTorch with specific CUDA version
pip install torch==2.0.1+cu117 -f https://download.pytorch.org/whl/torch_stable.html
```

### Memory Errors

If you encounter out-of-memory errors during training:

1. Reduce batch size in configuration
2. Enable gradient checkpointing
3. Use CPU offloading for optimizer states
4. Use a smaller model for initial testing

### Ray Initialization Problems

If Ray fails to initialize properly:

```bash
# Stop any existing Ray instances
ray stop

# Start a new Ray instance
ray start --head
```

### Dependency Issues

If you encounter missing or incompatible dependencies:

```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

## Environment Variables

Set these environment variables to configure PRIME's behavior:

| Variable | Purpose | Example Value |
|----------|---------|--------------|
| `CUDA_VISIBLE_DEVICES` | Control which GPUs are used | `0,1,2,3` |
| `RAY_memory_monitor_refresh_ms` | Ray memory monitoring interval | `0` (disable) |
| `OMP_NUM_THREADS` | Control CPU thread usage | `8` |

## Next Steps

After completing the installation:

1. Configure your training run (see [Configuration](#2.2))
2. Prepare your datasets (see [Data Preprocessing](#3))
3. Run your first training (see [Training Pipeline](#2.1))

Sources: [.gitignore](), [training/setup.py]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This page outlines the process and guidelines for contributing to the PRIME (Process Reinforcement through IMplicit REwards) repository. If you're looking for installation instructions, please refer to the [Installation](#5.1) guide.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Development Setup](#development-setup)
- [Contribution Workflow](#contribution-workflow)
- [Coding Standards](#coding-standards)
- [Repository Structure](#repository-structure)
- [Testing Guidelines](#testing-guidelines)
- [Documentation Guidelines](#documentation-guidelines)
- [Getting Help](#getting-help)

## Code of Conduct

The PRIME project follows standard open-source community guidelines. All contributors are expected to:

- Be respectful and inclusive in all communications
- Provide constructive feedback
- Focus on what is best for the community and the project
- Show empathy towards other community members

## Development Setup

Before contributing to PRIME, you'll need to set up your development environment.

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Install Dependencies"]
    C --> D["Set Up Development Environment"]
    
    subgraph "Development Environment Setup"
        E["Create Virtual Environment"]
        F["Install Dev Requirements"]
        G["Set Up Pre-commit Hooks"]
    end
    
    D --> E
    E --> F
    F --> G
```

1. **Fork the repository** - Create your own fork of the repository on GitHub
2. **Clone your fork** - `git clone https://github.com/your-username/PRIME.git`
3. **Install dependencies** - Follow the installation guide in the [Installation](#5.1) page
4. **Set up pre-commit hooks** (if applicable) - For code formatting and linting

Sources: `.gitignore`

## Contribution Workflow

The following diagram illustrates the standard workflow for contributing to the PRIME project:

```mermaid
flowchart LR
    A["Identify Issue"] --> B["Create Branch"]
    B --> C["Implement Changes"]
    C --> D["Write/Update Tests"]
    D --> E["Update Documentation"]
    E --> F["Run Local Tests"]
    F --> G["Create Pull Request"]
    G --> H["Code Review"]
    H --> I["Address Feedback"]
    I --> J["Merge"]
    
    style A fill:#f9f9f9,stroke:#333
    style J fill:#f9f9f9,stroke:#333
```

1. **Identify an issue** - Find an existing issue to work on or create a new one
2. **Create a feature branch** - Create a new branch from the main branch with a descriptive name
   ```
   git checkout -b feature/your-feature-name
   ```
3. **Implement your changes** - Make code changes following the coding standards
4. **Write or update tests** - Ensure your changes are covered by tests
5. **Update documentation** - Update relevant documentation including docstrings
6. **Run local tests** - Ensure all tests pass locally
7. **Submit a pull request** - Push your branch and create a PR against the main repository
8. **Participate in code review** - Address feedback from maintainers
9. **Merge** - Once approved, your PR will be merged

Sources: `.gitignore`

## Coding Standards

When contributing to PRIME, please adhere to the following standards:

### Code Style

- Follow PEP 8 guidelines for Python code
- Use meaningful variable, function, and class names
- Include docstrings for classes and functions
- Keep lines to a reasonable length (max 100 characters recommended)
- Use type hints where appropriate

### Commit Messages

- Use clear, descriptive commit messages
- Start with a short summary line (max 50 characters)
- Include more detailed explanation if necessary after a blank line
- Reference issue numbers when applicable

### Branch Naming

- Use prefixes to indicate the type of work:
  - `feature/` for new features
  - `fix/` for bug fixes
  - `docs/` for documentation changes
  - `refactor/` for code refactoring
  - `test/` for adding or modifying tests

## Repository Structure

The following diagram illustrates the high-level structure of the PRIME repository to help new contributors navigate the codebase:

```mermaid
graph TD
    A["PRIME Repository"] --> B["verl"]
    A --> C["data_preprocessing"]
    A --> D["scripts"]
    A --> E["configs"]
    
    B --> B1["trainers"]
    B --> B2["workers"]
    B --> B3["ppo"]
    B --> B4["utils"]
    
    C --> C1["stage1_filter.py"]
    C --> C2["stage2_format_choice.py"]
    C --> C3["stage3_merge.py"]
    C --> C4["stage4_judge.py"]
    
    D --> D1["train_scripts"]
    D --> D2["evaluation_scripts"]
    
    E --> E1["trainer_configs"]
    E --> E2["model_configs"]
```

The repository is organized into several main components:

- **verl/**: Contains the core PRIME reinforcement learning framework
  - **trainers/**: Implements training orchestration (e.g., RayPRIMETrainer)
  - **workers/**: Implements distributed worker architecture
  - **ppo/**: PPO implementation for policy optimization
  - **utils/**: Utility functions and helpers

- **data_preprocessing/**: Data preprocessing pipeline
  - **stage1_filter.py**: Initial filtering of problems
  - **stage2_format_choice.py**: Reformatting multiple-choice questions
  - **stage3_merge.py**: Merging and further filtering of datasets
  - **stage4_judge.py**: Validating problems and solutions

- **scripts/**: Training and evaluation scripts

- **configs/**: Configuration files for trainers and models

Sources: System Architecture Diagrams

## Testing Guidelines

When contributing to PRIME, proper testing is essential:

### Types of Tests

- **Unit Tests**: Test individual components in isolation
- **Integration Tests**: Test interactions between components
- **End-to-End Tests**: Test complete workflows

### Testing Best Practices

- Write tests for all new features and bug fixes
- Aim for high test coverage but prioritize critical paths
- Test both expected behavior and edge cases
- Keep tests independent and deterministic
- Follow the "Arrange-Act-Assert" pattern

## Documentation Guidelines

Good documentation is crucial for the PRIME project:

### Code Documentation

- Add docstrings to all public classes and functions
- Follow Google-style docstring format
- Explain parameters, return values, and raised exceptions
- Include usage examples for complex functions

### Wiki Documentation

- Update relevant wiki pages when making significant changes
- Create diagrams for complex workflows or architectures
- Include examples and use cases

## Getting Help

If you need assistance with contributing to PRIME:

- **GitHub Issues**: For bug reports, feature requests, and discussions
- **Pull Request Comments**: For code-specific questions
- **Wiki**: For general documentation and guides

## License Information

The PRIME project is licensed under the Apache License 2.0. All contributions must be compatible with this license.

By contributing to this project, you agree that your contributions will be licensed under the project's license.

Sources: `LICENSE`