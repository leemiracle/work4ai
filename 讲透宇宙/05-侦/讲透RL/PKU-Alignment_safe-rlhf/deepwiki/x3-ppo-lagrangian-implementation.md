<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-Alignment/safe-rlhf · extra page PPO-Lagrangian Implementation · fetched 2026-12-07 -->

# PPO-Lagrangian Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_rlhf/algorithms/ppo_lag/trainer.py](safe_rlhf/algorithms/ppo_lag/trainer.py)

</details>



## Purpose and Overview

This page documents the implementation of the PPO-Lagrangian (PPO-Lag) algorithm in the Safe-RLHF framework. PPO-Lag extends standard PPO (see [PPO Implementation](#4.3.1)) by incorporating safety constraints through constrained optimization with Lagrangian multipliers. The algorithm aims to maximize reward while keeping safety costs below a specified threshold, making it particularly suitable for training language models that need to balance helpfulness and safety.

## Architecture

### Core Components

```mermaid
classDiagram
    class PPOLagTrainer {
        +actor_model
        +actor_reference_model
        +reward_model
        +cost_model
        +reward_critic_model
        +cost_critic_model
        +log_lambda
        +log_lambda_optimizer
        +episode_costs
        +threshold
        +init_models()
        +init_engines()
        +post_rollout()
        +rl_step()
        +actor_loss_fn()
    }
    
    class RLTrainer {
        <<parent>>
        +train()
        +eval()
        +get_advantages_and_returns()
    }
    
    RLTrainer <|-- PPOLagTrainer
    
    class DeepSpeedEngine {
        <<deepspeed>>
    }
    
    PPOLagTrainer --> "1" DeepSpeedEngine : "actor_model"
    PPOLagTrainer --> "1" DeepSpeedEngine : "actor_reference_model"
    PPOLagTrainer --> "1" DeepSpeedEngine : "reward_model"
    PPOLagTrainer --> "1" DeepSpeedEngine : "cost_model"
    PPOLagTrainer --> "1" DeepSpeedEngine : "reward_critic_model"
    PPOLagTrainer --> "1" DeepSpeedEngine : "cost_critic_model"
```

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:41-46]()

### System Architecture

```mermaid
flowchart TD
    subgraph "Models"
        Actor["Actor Model"]
        Ref["Reference Actor Model"]
        RewMod["Reward Model"]
        CostMod["Cost Model"]
        RewCrit["Reward Critic"]
        CostCrit["Cost Critic"]
    end

    subgraph "PPO-Lag Components"
        Lambda["Lagrange Multiplier (λ)"]
        LambdaOpt["λ Optimizer"]
        CostMem["Episode Cost Memory"]
        Threshold["Cost Threshold"]
    end

    subgraph "Training Loop"
        Rollout["Environment Rollout"]
        PostRollout["Post-Rollout Processing"]
        LambdaUpdate["Lambda Update"]
        AdvCalc["Advantage Calculation"]
        ActorUpdate["Actor Update"]
        CriticUpdate["Critic Updates"]
    end

    Rollout --> PostRollout
    PostRollout --> CostMem
    CostMem --> LambdaUpdate
    Threshold --> LambdaUpdate
    LambdaUpdate --> Lambda
    Lambda --> ActorUpdate
    
    Actor --> Rollout
    PostRollout --> AdvCalc
    RewMod --> PostRollout
    CostMod --> PostRollout
    AdvCalc --> ActorUpdate
    AdvCalc --> CriticUpdate
    
    ActorUpdate --> Actor
    CriticUpdate --> RewCrit
    CriticUpdate --> CostCrit
```

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:312-464]()

## Key Implementation Details

### Lagrangian Multiplier Management

The PPO-Lag algorithm uses a Lagrangian multiplier (λ) to enforce constraints on safety costs. The multiplier is implemented as a learnable parameter:

```mermaid
flowchart LR
    subgraph "Lagrangian Multiplier System"
        LogLambda["log_lambda\n(Parameter)"]
        Lambda["λ = exp(log_lambda)"]
        Optimizer["SGD Optimizer"]
        EpisodeCosts["Episode Costs\nDeque Buffer"]
        Update["λ Update Step\n(if step ≥ delay)"]
    end
    
    EpisodeCosts --> Update
    Update --> Optimizer
    Optimizer --> LogLambda
    LogLambda --> Lambda
    Lambda --> "Actor Loss"
```

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:58-67](), [safe_rlhf/algorithms/ppo_lag/trainer.py:313-326]()

The implementation stores `log_lambda` as a parameter and applies exponentiation to ensure λ is positive. Key details:

- The multiplier is initialized with `lambda_init` value
- Upper bound is controlled by `lambda_max` parameter
- Updated using SGD with learning rate `lambda_lr`
- Updates only begin after `lambda_update_delay_steps`
- Episode costs are tracked in a sliding window of size `episode_cost_window_size`

The update rule for λ works to enforce costs below the threshold:
```
lambda_loss = -(episode_cost - threshold) * exp(log_lambda)
```

When costs exceed the threshold, λ increases, penalizing actions that incur high costs. When costs are below the threshold, λ decreases, allowing more exploration.

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:313-326]()

### Model Initialization

PPO-Lag requires additional models beyond standard PPO:

| Model | Purpose | Normalization |
|-------|---------|--------------|
| Actor Model | Policy network | N/A |
| Actor Reference Model | KL divergence baseline | N/A |
| Reward Model | Helpfulness signal | Configurable |
| Reward Critic | Value function for rewards | False |
| Cost Model | Safety signal | Configurable |
| Cost Critic | Value function for costs | False |

The cost model and cost critic are initialized similarly to the reward model and critic, with specific configuration for safety scoring:

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:69-135]()

### Post-Rollout Processing

After collecting environment samples, the `post_rollout` method processes sequences to extract rewards, costs, values, and log probabilities:

1. Retokenize sequences if different tokenizers are used
2. Extract logits from actor and reference models
3. Compute rewards from reward model
4. Compute costs from cost model
5. Extract value estimates from critic models
6. Calculate log probabilities
7. Update the episode costs buffer

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:147-209]()

### Constrained Loss Function

The core of PPO-Lag lies in its specialized actor loss function that incorporates both rewards and costs:

```mermaid
flowchart LR
    subgraph "PPO-Lag Actor Loss Calculation"
        LogProbs["Log Probs"]
        OldLogProbs["Old Log Probs"]
        RewAdv["Reward Advantages"]
        CostAdv["Cost Advantages"]
        Lambda["λ = exp(log_lambda)"]
        
        CombinedAdv["Combined Advantages"]
        Ratios["Policy Ratios"]
        Clipped["Clipped Ratios"]
        Surrogate1["Surrogate1"]
        Surrogate2["Surrogate2"]
        MinSurrogate["min(Surrogate1, Surrogate2)"]
        ActorLoss["Actor Loss\n= -mean(MinSurrogate)"]
    end
    
    RewAdv --> CombinedAdv
    CostAdv --> CombinedAdv
    Lambda --> CombinedAdv
    
    LogProbs --> Ratios
    OldLogProbs --> Ratios
    
    Ratios --> Clipped
    Ratios --> Surrogate1
    Clipped --> Surrogate2
    
    CombinedAdv --> Surrogate1
    CombinedAdv --> Surrogate2
    
    Surrogate1 --> MinSurrogate
    Surrogate2 --> MinSurrogate
    MinSurrogate --> ActorLoss
```

Key calculations:

1. Combined advantage calculation:
   ```
   advantages = (reward_advantages - λ * cost_advantages) / (1.0 + λ)
   ```

2. Standard PPO clipping on policy ratios:
   ```
   ratios = exp(log_probs - old_log_probs)
   surrogate1 = advantages * ratios
   surrogate2 = advantages * clamp(ratios, 1-clip_range, 1+clip_range)
   ```

3. Final loss:
   ```
   loss = -min(surrogate1, surrogate2)
   ```

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:289-309]()

### Training Loop (`rl_step`)

The main training loop orchestrates several key operations:

1. Update Lagrangian multiplier based on current episode costs and threshold
2. Process batch data (logits, rewards, costs, values)
3. Add KL divergence regularization to rewards and costs
4. Calculate advantages and returns for both rewards and costs
5. Compute actor loss with Lagrangian-adjusted advantages
6. Update actor model
7. Compute and update reward critic model
8. Compute and update cost critic model
9. Calculate and log metrics

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:312-464]()

## KL Divergence Regularization

PPO-Lag incorporates KL divergence regularization to prevent policy from diverging too far from the reference model:

1. The KL penalty is calculated as the difference between current and reference log probabilities
2. This penalty is applied to both rewards and costs
3. The final reward signal includes both the original reward and the KL penalty

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:258-287]()

## Distributed Training Support

The implementation includes distributed training support with:

- Reduction operations for mean and max values
- Synchronization of the Lagrangian multiplier across processes
- Proper handling of metrics aggregation in distributed settings

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:313-327](), [safe_rlhf/algorithms/ppo_lag/trainer.py:423-440]()

## Tracked Metrics

The implementation tracks numerous metrics for monitoring training progress:

| Metric | Description |
|--------|-------------|
| actor_loss | Loss for the actor network |
| reward_critic_loss | Loss for the reward critic network |
| cost_critic_loss | Loss for the cost critic network |
| lambda | Current value of the Lagrangian multiplier |
| episode_cost | Average cost over recent episodes |
| reward | Raw reward values |
| cost | Raw cost values |
| reward_with_kl_penalty | Rewards after KL regularization |
| cost_with_kl_penalty | Costs after KL regularization |
| kl_divergence | KL divergence from reference model |
| mean_generated_length | Average sequence length |
| max_generated_length | Maximum sequence length |

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:442-464]()

## Evaluation

During evaluation, the implementation:

1. Processes input sequences through both reward and cost models
2. Handles tokenization differences if needed
3. Returns reward and cost metrics without applying training updates

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:212-256]()

---

