<!-- source: DeepWiki mcp.deepwiki.com · repo Jiayi-Pan/TinyZero · page 3 Core Training System · fetched 2026-11-19 -->

# Core Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/data_preprocess/arth.py](examples/data_preprocess/arth.py)
- [examples/data_preprocess/multiply.py](examples/data_preprocess/multiply.py)
- [verl/trainer/config/ppo_trainer.yaml](verl/trainer/config/ppo_trainer.yaml)
- [verl/trainer/main_ppo.py](verl/trainer/main_ppo.py)
- [verl/trainer/ppo/ray_trainer.py](verl/trainer/ppo/ray_trainer.py)
- [verl/utils/dataset/rl_dataset.py](verl/utils/dataset/rl_dataset.py)
- [verl/utils/reward_score/multiply.py](verl/utils/reward_score/multiply.py)

</details>



## Purpose and Scope

The Core Training System implements the fundamental PPO (Proximal Policy Optimization) training framework for reinforcement learning from human feedback (RLHF). It orchestrates the distributed training of actor and critic models using Ray for scalability and supports both rule-based and model-based reward functions.

This page covers the central training orchestration and PPO algorithm implementation. For specific worker implementations, see [Worker Architecture](#3.3). For reward system details, see [Reward System](#5). For distributed training strategies, see [Distributed Training Strategies](#4).

## Architecture Overview

The core training system is built around the `RayPPOTrainer` class, which coordinates distributed PPO training through Ray worker groups. The `RewardManager` handles reward computation from various sources, while the training loop orchestrates the entire RLHF process.

### Core Training Components

```mermaid
graph TB
    subgraph "Entry Point"
        main_ppo["main_ppo.py<br/>@hydra.main"]
        main_task["main_task<br/>@ray.remote"]
    end
    
    subgraph "Training Orchestration"
        RayPPOTrainer["RayPPOTrainer<br/>Core Training Loop"]
        ResourcePoolManager["ResourcePoolManager<br/>GPU Resource Management"]
        RayWorkerGroup["RayWorkerGroup<br/>Distributed Worker Management"]
    end
    
    subgraph "Reward Management"
        RewardManager["RewardManager<br/>Reward Computation"]
        reward_score_fn["reward_score functions<br/>gsm8k, countdown, math"]
    end
    
    subgraph "Data Pipeline"
        RLHFDataset["RLHFDataset<br/>Parquet Data Loading"]
        DataLoader["DataLoader<br/>Batch Processing"]
        DataProto["DataProto<br/>Unified Data Protocol"]
    end
    
    subgraph "Training Algorithm"
        apply_kl_penalty["apply_kl_penalty<br/>KL Divergence Control"]
        compute_advantage["compute_advantage<br/>GAE/GRPO Advantage"]
        AdaptiveKLController["AdaptiveKLController<br/>KL Coefficient Adaptation"]
    end
    
    main_ppo --> main_task
    main_task --> RayPPOTrainer
    main_task --> RewardManager
    main_task --> ResourcePoolManager
    
    RayPPOTrainer --> RayWorkerGroup
    RayPPOTrainer --> RLHFDataset
    RayPPOTrainer --> DataLoader
    RayPPOTrainer --> apply_kl_penalty
    RayPPOTrainer --> compute_advantage
    RayPPOTrainer --> AdaptiveKLController
    
    RewardManager --> reward_score_fn
    
    RLHFDataset --> DataProto
    DataLoader --> DataProto
```

**Sources:** [verl/trainer/main_ppo.py:1-194](), [verl/trainer/ppo/ray_trainer.py:1-690]()

## PPO Training Flow

The PPO training follows a structured pipeline from data preparation through policy updates. The `RayPPOTrainer.fit()` method coordinates the entire process across distributed workers.

### Training Pipeline Flow

```mermaid
graph LR
    subgraph "Data Preparation"
        batch_dict["batch_dict<br/>from DataLoader"]
        DataProto_from_single_dict["DataProto.from_single_dict<br/>Data Conversion"]
        gen_batch["gen_batch<br/>pop input_ids, attention_mask"]
    end
    
    subgraph "Generation Phase"
        generate_sequences["actor_rollout_wg<br/>.generate_sequences"]
        batch_repeat["batch.repeat<br/>n rollouts per prompt"]
        balance_batch["_balance_batch<br/>Token Distribution"]
    end
    
    subgraph "Score Computation"
        compute_ref_log_prob["ref_policy_wg<br/>.compute_ref_log_prob"]
        compute_values["critic_wg<br/>.compute_values"]
        reward_fn["reward_fn<br/>RewardManager.__call__"]
        compute_rm_score["rm_wg<br/>.compute_rm_score"]
    end
    
    subgraph "Advantage Computation"
        apply_kl_penalty_fn["apply_kl_penalty<br/>KL Penalty Application"]
        compute_advantage_fn["compute_advantage<br/>GAE/GRPO Computation"]
    end
    
    subgraph "Model Updates"
        update_critic["critic_wg<br/>.update_critic"]
        update_actor["actor_rollout_wg<br/>.update_actor"]
    end
    
    batch_dict --> DataProto_from_single_dict
    DataProto_from_single_dict --> gen_batch
    gen_batch --> generate_sequences
    generate_sequences --> batch_repeat
    batch_repeat --> balance_batch
    
    balance_batch --> compute_ref_log_prob
    compute_ref_log_prob --> compute_values
    compute_values --> compute_rm_score
    compute_rm_score --> reward_fn
    
    reward_fn --> apply_kl_penalty_fn
    apply_kl_penalty_fn --> compute_advantage_fn
    
    compute_advantage_fn --> update_critic
    update_critic --> update_actor
```

**Sources:** [verl/trainer/ppo/ray_trainer.py:547-689]()

## Key Components

### RayPPOTrainer

The `RayPPOTrainer` class serves as the central coordinator for distributed PPO training. It manages worker groups, orchestrates the training loop, and handles checkpointing.

| Method | Purpose |
|--------|---------|
| `__init__` | Initialize trainer with config, tokenizer, and worker mappings |
| `init_workers` | Create resource pools and spawn distributed workers |
| `fit` | Main training loop with generation, scoring, and updates |
| `_validate` | Validation using rule-based reward functions |
| `_save_checkpoint` | Save actor and critic model checkpoints |
| `_balance_batch` | Balance token distribution across workers |

**Sources:** [verl/trainer/ppo/ray_trainer.py:291-690]()

### RewardManager

The `RewardManager` handles reward computation from multiple sources, supporting both rule-based and model-based scoring.

```python
class RewardManager:
    def __init__(self, tokenizer, num_examine):
        self.tokenizer = tokenizer
        self.num_examine = num_examine
    
    def __call__(self, data: DataProto):
        # Compute rewards using appropriate scoring function
        # based on data_source field
```

The reward manager selects appropriate scoring functions using `_select_rm_score_fn()` based on the data source:

| Data Source | Scoring Function |
|-------------|------------------|
| `openai/gsm8k` | `gsm8k.compute_score` |
| `lighteval/MATH` | `math.compute_score` |
| `countdown` | `countdown.compute_score` |
| `multiply/arithmetic` | `multiply.compute_score` |

**Sources:** [verl/trainer/main_ppo.py:37-91]()

### Resource Pool Management

The `ResourcePoolManager` handles GPU resource allocation and worker placement across the Ray cluster.

```python
@dataclass
class ResourcePoolManager:
    resource_pool_spec: dict[str, list[int]]
    mapping: dict[Role, str]
    resource_pool_dict: dict[str, RayResourcePool]
```

**Sources:** [verl/trainer/ppo/ray_trainer.py:54-78]()

## Training Loop Implementation

The core training loop in `RayPPOTrainer.fit()` implements the PPO algorithm with the following key phases:

### Generation Phase
1. **Sequence Generation**: `actor_rollout_wg.generate_sequences(gen_batch)`
2. **Batch Repetition**: `batch.repeat(repeat_times=n, interleave=True)`
3. **Load Balancing**: `_balance_batch()` redistributes sequences for optimal token distribution

### Scoring Phase
1. **Reference Policy**: `ref_policy_wg.compute_ref_log_prob(batch)` (if enabled)
2. **Value Computation**: `critic_wg.compute_values(batch)` (for GAE)
3. **Reward Model**: `rm_wg.compute_rm_score(batch)` (if enabled)
4. **Rule-based Rewards**: `reward_fn(batch)` via `RewardManager`

### Advantage Computation
1. **KL Penalty**: `apply_kl_penalty()` with `AdaptiveKLController`
2. **Advantage Estimation**: `compute_advantage()` using GAE or GRPO

### Model Updates
1. **Critic Update**: `critic_wg.update_critic(batch)`
2. **Actor Update**: `actor_rollout_wg.update_actor(batch)` (after warmup)

**Sources:** [verl/trainer/ppo/ray_trainer.py:575-689]()

## Algorithm Implementation Details

### KL Penalty Control

The system implements adaptive KL penalty control through `AdaptiveKLController`:

```python
def apply_kl_penalty(data: DataProto, kl_ctrl: AdaptiveKLController):
    kld = core_algos.kl_penalty(old_log_probs, ref_log_prob)
    beta = kl_ctrl.value
    token_level_rewards = token_level_scores - beta * kld
    kl_ctrl.update(current_kl=current_kl, n_steps=batch_size)
```

**Sources:** [verl/trainer/ppo/ray_trainer.py:84-113]()

### Advantage Estimation

The framework supports multiple advantage estimation methods:

| Method | Implementation |
|--------|---------------|
| GAE | `core_algos.compute_gae_advantage_return()` |
| GRPO | `core_algos.compute_grpo_outcome_advantage()` |

**Sources:** [verl/trainer/ppo/ray_trainer.py:116-147]()

## Configuration System

The training system uses Hydra for configuration management with the main config file at `verl/trainer/config/ppo_trainer.yaml`. Key configuration sections include:

| Section | Purpose |
|---------|---------|
| `data` | Dataset paths, batch sizes, sequence lengths |
| `actor_rollout_ref` | Actor model, rollout engine, reference policy |
| `critic` | Critic model configuration and training parameters |
| `reward_model` | Reward model settings (optional) |
| `algorithm` | PPO algorithm parameters (gamma, lambda, KL control) |
| `trainer` | Training loop settings, logging, checkpointing |

**Sources:** [verl/trainer/config/ppo_trainer.yaml:1-160]()

---

