<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · page 5 Training Algorithms · fetched 2026-11-22 -->

# Training Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)
- [prime/config/prime_trainer.yaml](prime/config/prime_trainer.yaml)
- [prime/prime_dp_rm.py](prime/prime_dp_rm.py)
- [prime/prime_fsdp_workers.py](prime/prime_fsdp_workers.py)
- [prime/prime_ray_trainer.py](prime/prime_ray_trainer.py)

</details>



This page provides an overview of the reinforcement learning training algorithms supported by `verl-recipe`. It compares their reward computation strategies, advantage estimation methods, and use cases. For implementation details of each algorithm, see the child pages: [PPO Training](#5.1), [PRIME Training](#5.2), [DAPO Training](#5.3), [GRPO and Variant Algorithms](#5.4), and [Algorithm Comparison](#5.5).

For information about the fault recovery infrastructure that wraps these algorithms, see [Fault Recovery System](#3). For details about the distributed training infrastructure (Ray, FSDP, Megatron), see [Training Infrastructure](#4).

## Supported Algorithms

`verl-recipe` implements a diverse set of RL training algorithms, primarily based on policy gradient methods but differing in reward modeling, advantage estimation, and filtering strategies:

| Algorithm | Full Name | Primary Use Case | Key Feature |
|-----------|-----------|------------------|-------------|
| **PPO** | Proximal Policy Optimization | General-purpose RLHF | Actor-critic framework with stable clipping |
| **PRIME** | Policy optimization with Reward model In the MiddlE | Reasoning tasks | Trainable reward model with token-level scoring |
| **DAPO** | Data-Augmented Policy Optimization | Visual reasoning | Response filtering and accuracy-based selection |
| **GRPO** | Group Relative Policy Optimization | Mathematical reasoning | Advantage estimation relative to group mean |

Sources: [dapo/main_dapo.py:14-17](), [prime/prime_ray_trainer.py:15-17](), [prime/config/prime_trainer.yaml:64-65]()

## Common Training Pipeline

All algorithms share a common training pipeline structure, differing primarily in the **reward computation** and **advantage estimation** phases. The following diagram illustrates this shared flow:

```mermaid
graph TB
    DataLoader["DataLoader<br/>create_rl_dataset()"]
    
    Generation["Sequence Generation<br/>async_rollout_manager.generate_sequences()"]
    
    RewardBranch{"Reward<br/>Computation<br/>(Algorithm-Specific)"}
    
    PPO_Reward["PPO Path<br/>extract_reward()<br/>- Fixed reward function"]
    
    PRIME_Reward["PRIME Path<br/>DataParallelPRIMERewardModel<br/>- Trainable RM<br/>- Token-level log-probs"]
    
    DAPO_Reward["DAPO Path<br/>DAPORewardManager<br/>- Accuracy filtering<br/>- Overlong buffer penalty"]
    
    RefLogProb["Reference Policy<br/>_compute_ref_log_prob()<br/>- KL divergence computation"]
    
    Advantage["Advantage Estimation<br/>compute_advantage()<br/>- GRPO/RLOO/GAE/ReMax"]
    
    ActorUpdate["Actor Update<br/>actor_rollout_wg.update_actor()<br/>- PPO clipping loss"]
    
    Checkpoint["Checkpoint & Validation<br/>_save_checkpoint()<br/>_validate()"]
    
    DataLoader --> Generation
    Generation --> RewardBranch
    
    RewardBranch -->|"PPO"| PPO_Reward
    RewardBranch -->|"PRIME"| PRIME_Reward
    RewardBranch -->|"DAPO"| DAPO_Reward
    
    PPO_Reward --> RefLogProb
    PRIME_Reward --> RefLogProb
    DAPO_Reward --> RefLogProb
    
    RefLogProb --> Advantage
    Advantage --> ActorUpdate
    ActorUpdate --> Checkpoint
    Checkpoint --> DataLoader
```

**Diagram: Shared Training Pipeline Across Algorithms**

The training loop executes the following phases:

1.  **Data Loading**: Prompts are loaded and batched using `create_rl_dataset` [dapo/main_dapo.py:77-84]().
2.  **Sequence Generation**: The `async_rollout_manager` generates responses, often with $N$ samples per prompt [dapo/dapo_ray_trainer.py:164-168]().
3.  **Reward Computation**: Algorithm-specific reward calculation (e.g., token-level for PRIME, filtered for DAPO).
4.  **Reference Policy**: `_compute_ref_log_prob` computes reference log probabilities for KL penalty [dapo/dapo_ray_trainer.py:75-78]().
5.  **Advantage Estimation**: `compute_advantage` calculates advantages using the configured estimator like RLOO [prime/prime_ray_trainer.py:43-57]().
6.  **Actor Update**: The actor model is updated using the computed advantages and PPO loss.
7.  **Checkpoint**: Periodic validation and model saving via `_save_checkpoint` [dapo/dapo_ray_trainer.py:104-105]().

Sources: [dapo/dapo_ray_trainer.py:81-175](), [prime/prime_ray_trainer.py:376-563]()

## Code Entry Points and Trainer Classes

The following diagram maps algorithm names to their concrete code implementations:

```mermaid
graph LR
    subgraph "Main Entry Points"
        PPO_Main["PPO<br/>verl.trainer.main_ppo<br/>run_ppo()"]
        PRIME_Main["PRIME<br/>prime.main_prime<br/>main()"]
        DAPO_Main["DAPO<br/>dapo.main_dapo<br/>main()"]
    end
    
    subgraph "Trainer Classes"
        PPO_Trainer["RayPPOTrainer<br/>verl.trainer.ppo.ray_trainer"]
        PRIME_Trainer["RayPRIMETrainer<br/>prime.prime_ray_trainer.RayPRIMETrainer"]
        DAPO_Trainer["RayDAPOTrainer<br/>dapo.dapo_ray_trainer.RayDAPOTrainer"]
    end
    
    subgraph "Reward Components"
        PPO_Reward["RewardManager<br/>verl.trainer.ppo.reward"]
        PRIME_Reward["PRIMERewardModelWorker<br/>prime.prime_fsdp_workers<br/>DataParallelPRIMERewardModel<br/>prime.prime_dp_rm"]
        DAPO_Reward["DAPORewardManager<br/>dapo.dapo_reward_function"]
    end
    
    subgraph "Configuration Files"
        PPO_Config["ppo_trainer.yaml"]
        PRIME_Config["prime_trainer.yaml<br/>prime/config/"]
        DAPO_Config["dapo_trainer.yaml<br/>dapo/config/"]
    end
    
    PPO_Main --> PPO_Trainer
    PRIME_Main --> PRIME_Trainer
    DAPO_Main --> DAPO_Trainer
    
    PPO_Trainer --> PPO_Reward
    PRIME_Trainer --> PRIME_Reward
    DAPO_Trainer --> DAPO_Reward
    
    PPO_Main -.uses.-> PPO_Config
    PRIME_Main -.uses.-> PRIME_Config
    DAPO_Main -.uses.-> DAPO_Config
```

**Diagram: Algorithm Implementation Mapping**

### Main Entry Points

All algorithms use Hydra for configuration management and Ray for distributed execution:

*   **DAPO**: `dapo/main_dapo.py` defines `DAPOTaskRunner` which uses `RayDAPOTrainer` [dapo/main_dapo.py:38-98]().
*   **PRIME**: `prime/main_prime.py` uses `RayPRIMETrainer` and supports a trainable reward model [prime/prime_ray_trainer.py:148-177]().

### Trainer Instantiation

The training logic is encapsulated in `TaskRunner` subclasses that initialize specific trainers:

*   **DAPO**: `DAPOTaskRunner` replaces the standard PPO trainer with `RayDAPOTrainer` [dapo/main_dapo.py:96-109]().
*   **PRIME**: `RayPRIMETrainer` extends `RayPPOTrainer` and typically sets `self.use_critic = False` [prime/prime_ray_trainer.py:179]().

Sources: [dapo/main_dapo.py:38-113](), [prime/prime_ray_trainer.py:148-180]()

## Advantage Estimators

Algorithms support multiple advantage estimation methods, configured via `algorithm.adv_estimator`:

| Estimator | Description | Primary Usage |
|-----------|-------------|---------------|
| **RLOO** | REINFORCE Leave-One-Out | PRIME, PPO |
| **GRPO** | Group Relative Policy Optimization | DAPO, GRPO Variants |
| **GAE** | Generalized Advantage Estimation | PPO (requires Critic) |
| **ReMax** | Response Maximization baseline | PRIME variant |

PRIME's RLOO implementation calculates advantages and returns using response masks and the number of samples $N$ [prime/prime_ray_trainer.py:43-57]().

Sources: [prime/prime_ray_trainer.py:43-57](), [dapo/dapo_ray_trainer.py:169-170]()

## Algorithm-Specific Reward Computation

The primary difference between algorithms lies in how rewards are computed and processed:

| Feature | PPO | PRIME | DAPO |
|-----------|-----|-------|------|
| **Reward Manager** | `default` | `prime` [prime/config/prime_trainer.yaml:62]() | `dapo` [dapo/config/dapo_trainer.yaml:14]() |
| **Granularity** | Sequence-level | Token-level [prime/config/prime_trainer.yaml:59]() | Sequence-level |
| **RM Training** | Fixed RM | Trainable RM (DPO loss) | Fixed RM |
| **Filtering** | None | Accuracy filter [prime/config/prime_trainer.yaml:12]() | Group filtering [dapo/config/dapo_trainer.yaml:24]() |

### PRIME Reward Modeling
PRIME utilizes a `DataParallelPRIMERewardModel` that can compute log-probabilities for both the reward model and a reference model to calculate DPO-style losses [prime/prime_dp_rm.py:38-43](). It supports both sequence-level and token-level granularity [prime/config/prime_trainer.yaml:59]().

### DAPO Reward Filtering
DAPO introduces `filter_groups` configuration to select responses based on metrics like accuracy or sequence reward [dapo/config/dapo_trainer.yaml:24-29](). It also supports an `overlong_buffer_cfg` to penalize responses exceeding a specific length [dapo/config/dapo_trainer.yaml:16-21]().

Sources: [prime/config/prime_trainer.yaml:57-65](), [dapo/config/dapo_trainer.yaml:12-29](), [prime/prime_dp_rm.py:38-50]()

## Configuration Hierarchy

All algorithm configurations extend the base PPO configuration using Hydra's `defaults` mechanism:

```yaml
# dapo/config/dapo_trainer.yaml
defaults:
  - ppo_trainer
  - _self_

reward:
  reward_manager:
    name: dapo
```

PRIME similarly overrides PPO defaults to enable its specific reward manager and advantage estimator [prime/config/prime_trainer.yaml:7-65]().

Sources: [dapo/config/dapo_trainer.yaml:5-14](), [prime/config/prime_trainer.yaml:7-10]()

## Detailed Algorithm Pages

For further technical details, please refer to the specific algorithm pages:

*   [PPO Training](#5.1) — Explain the base PPO implementation: actor/critic/ref models, advantage estimation, PPO clipping.
*   [PRIME Training](#5.2) — Detail PRIME algorithm with trainable reward model: DPO loss variants, token-level scoring, reward normalization.
*   [DAPO Training](#5.3) — Explain DAPO-specific features: response filtering, overlong buffer penalties, accuracy-based selection.
*   [GRPO and Variant Algorithms](#5.4) — Cover GRPO and its research variants (GVPO, FlowRL, FAPO, etc.).
*   [Algorithm Comparison](#5.5) — Compare PPO, PRIME, DAPO, and GRPO on key dimensions like computational cost and reward computation.

---

