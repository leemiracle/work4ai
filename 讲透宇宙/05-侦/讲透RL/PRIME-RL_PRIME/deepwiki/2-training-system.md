<!-- source: DeepWiki mcp.deepwiki.com · repo PRIME-RL/PRIME · page 2 Training System · fetched 2026-11-13 -->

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

