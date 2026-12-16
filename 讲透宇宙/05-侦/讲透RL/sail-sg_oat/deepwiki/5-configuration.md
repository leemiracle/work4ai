<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/oat · page 5 Configuration · fetched 2026-11-13 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [oat/args.py](oat/args.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a comprehensive explanation of the configuration system in OAT (Open Alignment Toolkit). It covers how to configure the framework for different alignment algorithms, distributed training settings, and experiment parameters.

For information about running experiments with these configurations, see [Running Experiments](#6.2).

## 1. Configuration System Overview

OAT uses a centralized configuration system through a hierarchical structure of dataclasses. The base configuration class `OATArgs` defines common parameters, while algorithm-specific configurations (like `PPOArgs`) extend it with additional parameters.

```mermaid
classDiagram
    class OATArgs {
        +Resource Settings
        +Training Configurations
        +Evaluation Configurations
        +Training Specs
        +Optimization Settings
        +Misc Settings
        +validate()
    }
    
    class PPOArgs {
        +num_ppo_epochs
        +whiten_rewards
        +kl_penalty_coef
        +non_stop_penalty
        +non_stop_fixed_reward
        +reinforce_update
        +ignore_no_eos
        +whiten_adv
        +reward_scale
        +cliprange
        +vf_coef
        +cliprange_value
        +gamma
        +lam
    }
    
    OATArgs <|-- PPOArgs
```

Diagram: OAT Configuration Class Hierarchy

Sources: [oat/args.py:25-237](), [oat/algorithms/ppo.py:49-106]()

## 2. Configuration Flow

The configuration system works as follows:

```mermaid
flowchart TD
    A["CLI Arguments / Config File"] --> B["Tyro Parser"]
    B --> C["OATArgs Instance"]
    C --> D["Arguments Validation"]
    D --> E["Algorithm-specific Config"]
    E --> F1["Actor Configuration"]
    E --> F2["Learner Configuration"]
    E --> F3["Oracle Configuration"]
    
    F1 --> G["Sampling Parameters\n(temperature, top_p, etc.)"]
    F2 --> H["Training Parameters\n(learning_rate, batch_size, etc.)"]
    F3 --> I["Evaluation Parameters"]
```

Diagram: Configuration Flow in OAT System

Sources: [oat/args.py:239-280]()

## 3. Core Configuration Categories

The `OATArgs` class organizes configuration options into several categories:

### 3.1 Resource Configurations

Controls hardware resource allocation and distributed computing setup.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `gpus` | int | 8 | Number of GPUs to use |
| `vllm_gpu_ratio` | float | 0.25 | Ratio of pre-allocated GPU memory for vLLM |
| `max_model_len` | Optional[int] | None | Maximum model sequence length |
| `collocate` | bool | False | Actor-learner collocation |
| `shm_size_mb` | int | 5000 | Size of Plasma shared memory in MB |
| `asynchronous` | bool | False | Whether to use asynchronous training |

Sources: [oat/args.py:29-47]()

### 3.2 Training Configurations

Defines models, algorithms, and core hyperparameters.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pretrain` | str | "trl-lib/pythia-1b-deduped-tldr-sft" | Base model name |
| `ref_pretrain` | str | None | Reference model name (for DPO-style algorithms) |
| `algo` | Literal | "DPO" | Alignment algorithm (DPO, IPO, SimPO, PPO, etc.) |
| `beta` | float | 0.1 | KL penalty coefficient |
| `oracle` | str | "pairrm" | Oracle type for feedback |
| `prompt_data` | str | "lkevinzc/tldr-with-sft-reference" | Dataset for prompts |
| `temperature` | float | 0.7 | Sampling temperature |
| `top_p` | float | 1.0 | Top-p sampling parameter |
| `num_samples` | int | 2 | Number of samples per prompt |

Sources: [oat/args.py:49-147]()

### 3.3 Evaluation Configurations

Controls evaluation settings and metrics.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `online_evaluation` | bool | False | Enable online evaluation |
| `max_eval` | int | 1000 | Maximum number of evaluation examples |
| `eval_temperature` | float | 0.0 | Temperature for evaluation sampling |
| `eval_steps` | int | 20 | Frequency of evaluation |
| `eval_data` | str | "" | Evaluation dataset (defaults to training data) |

Sources: [oat/args.py:148-169]()

### 3.4 Training Specifications

Defines batch sizes, buffer sizes, and other training specifics.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `save_path` | str | "./oat-output" | Output directory |
| `train_batch_size` | int | 128 | Global training batch size |
| `train_batch_size_per_device` | int | 1 | Per-device batch size |
| `max_epochs` | int | 1 | Maximum epochs to train |
| `max_sgd_steps` | float | math.inf | Maximum number of SGD steps |
| `pi_buffer_maxlen_per_device` | int | 16 | On-policy buffer size per device |

Sources: [oat/args.py:170-192]()

### 3.5 Optimization Settings

Controls learning rates, optimizers, and related parameters.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `learning_rate` | float | 5e-7 | Learning rate |
| `critic_learning_rate` | float | 9e-6 | Critic learning rate (for RL algorithms) |
| `lr_scheduler` | Literal | "cosine_with_min_lr" | Learning rate scheduler type |
| `lr_warmup_ratio` | float | 0.03 | Learning rate warmup ratio |
| `zero_stage` | int | 2 | DeepSpeed ZeRO optimization stage |
| `adam_beta_1` | float | 0.9 | Adam optimizer beta1 |
| `adam_beta_2` | float | 0.95 | Adam optimizer beta2 |
| `l2` | float | 0.0 | L2 regularization weight |
| `max_norm` | float | 1.0 | Gradient clipping norm |

Sources: [oat/args.py:193-221]()

## 4. Algorithm-Specific Configurations

Different algorithms have specific configuration needs beyond the base settings.

### 4.1 PPO Configuration

The `PPOArgs` class extends `OATArgs` with PPO-specific settings:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_ppo_epochs` | int | 1 | Number of PPO training epochs |
| `kl_penalty_coef` | float | 0 | KL coefficient for pseudo rewards |
| `whiten_rewards` | bool | False | Whether to whiten rewards |
| `cliprange` | float | 0.2 | PPO clipping range parameter |
| `gamma` | float | 1.0 | Discount factor |
| `lam` | float | 1.0 | GAE lambda value |
| `vf_coef` | float | 1.0 | Value function coefficient |

Sources: [oat/algorithms/ppo.py:49-106]()

### 4.2 DAP (DPO, SimPO, etc.) Configuration

DAP algorithms use the base `OATArgs` class with specific parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `beta` | float | 0.1 | KL coefficient for reference model |
| `label_smoothing` | float | 0 | Label smoothing for preference loss |
| `gamma_beta_ratio` | float | 0.5 | Gamma/Beta ratio for SimPO |
| `dpo_positive_lambda` | float | 0 | DPO-Positive lambda parameter |
| `sft_weight` | float | 0 | Weight of SFT loss component |

Sources: [oat/learners/dap.py:37-94]()

## 5. Configuration Validation and Processing

OAT performs validation on user-provided configurations to ensure consistency and set sensible defaults:

```mermaid
flowchart TD
    A[Parse Arguments] --> B["default_args_validation()"]
    
    B --> C["Resolve algorithm type\nDAPAlgo, RLAlgo, or SFTAlgo"]
    B --> D["Set default ref_pretrain\nif not provided"]
    B --> E["Validate GPU availability"]
    B --> F["Set dependent parameters\n(eval_batch_size, max_queries, etc.)"]
    
    C --> G["Return validated OATArgs"]
    D --> G
    E --> G
    F --> G
```

Diagram: Configuration Validation Flow

Sources: [oat/args.py:243-280]()

Key validation steps include:
- Resolving algorithm names to their appropriate enum types
- Setting reference model to pretrain model if not specified
- Validating that sufficient GPU resources are available
- Setting dependent parameters based on other config values

## 6. How Configurations Are Used

### 6.1 In Actors

Actors use configuration to determine:
- Generation parameters (temperature, top_p, max_tokens)
- Sampling strategy
- Interaction with the Oracle

Example from `PPOActor`:
```
PPOActor uses args.non_stop_penalty and args.non_stop_fixed_reward 
to handle responses that don't finish with an EOS token
```

Sources: [oat/algorithms/ppo.py:109-204]()

### 6.2 In Learners

Learners use configuration to control:
- Optimization parameters (learning rate, scheduler, etc.)
- Loss function parameters (beta, cliprange, etc.)
- Training loop behavior (epochs, batch size, etc.)

From `DAPLearner`:
```
DAPLearner selects the appropriate loss function based on algorithm type
and configures it with parameters from args
```

Sources: [oat/learners/dap.py:37-94]()

### 6.3 Example Configuration Flow

```mermaid
sequenceDiagram
    participant CLI as Command Line
    participant Args as OATArgs
    participant Main as System Init
    participant Actor as Actor
    participant Learner as Learner
    participant Oracle as Oracle
    
    CLI->>Args: Parse Arguments
    Args->>Args: Validate Configuration
    Args->>Main: Pass Validated Config
    
    Main->>Actor: Initialize with Config
    Main->>Learner: Initialize with Config
    Main->>Oracle: Initialize with Config
    
    Actor->>Actor: Set Sampling Parameters
    Learner->>Learner: Configure Loss Function
    Learner->>Learner: Set Optimization Parameters
    Oracle->>Oracle: Configure Feedback Mechanism
    
    Actor->>Actor: Generate Responses
    Actor->>Oracle: Request Evaluation
    Oracle->>Learner: Send Feedback Data
    Learner->>Learner: Update Policy
    Learner->>Actor: Sync Model Weights
```

Diagram: Configuration Usage Flow in OAT

Sources: [oat/args.py:25-237](), [oat/algorithms/ppo.py:109-204](), [oat/learners/dap.py:37-94]()

## 7. Best Practices

1. **Algorithm Selection**: Choose your algorithm based on your alignment task:
   - For preference learning: DPO, SimPO, IPO
   - For reinforcement learning: PPO
   - For supervised fine-tuning: SFT

2. **Resource Allocation**: 
   - For large models, set appropriate `shm_size_mb` and consider `collocate: false`
   - When using multiple GPUs, ensure `train_batch_size_per_device` is appropriate

3. **Hyperparameter Selection**:
   - For DPO-family algorithms, tune `beta` (typically 0.1-0.5)
   - For PPO, tune `cliprange` (typically 0.1-0.2) and `kl_penalty_coef` if using KL penalty

4. **Training Stability**:
   - Use gradient clipping with `max_norm` (typically 1.0)
   - Consider lower learning rates (1e-6 to 1e-5) for more stable training

5. **Evaluation**:
   - Set `eval_steps` to regularly evaluate model performance
   - Use `eval_temperature: 0.0` for deterministic evaluation

Sources: [oat/args.py:25-237](), [oat/algorithms/ppo.py:49-106](), [oat/learners/dap.py:37-94]()

---

