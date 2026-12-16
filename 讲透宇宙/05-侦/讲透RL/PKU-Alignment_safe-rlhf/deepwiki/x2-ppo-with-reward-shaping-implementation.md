<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-Alignment/safe-rlhf · extra page PPO with Reward Shaping Implementation · fetched 2026-12-07 -->

# PPO with Reward Shaping Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py](safe_rlhf/algorithms/ppo_reward_shaping/trainer.py)

</details>



This document explains the PPO with Reward Shaping algorithm implementation in the Safe-RLHF framework. This approach incorporates safety constraints directly into the reward function, modifying (or "shaping") the reward signal to discourage unsafe behaviors. For standard PPO implementation details, see [PPO Implementation](#4.3.1). For the constrained optimization approach that uses Lagrangian multipliers, see [PPO-Lagrangian Implementation](#4.3.2).

## Overview and Purpose

PPO with Reward Shaping provides an alternative approach to handling safety constraints compared to PPO-Lagrangian. Instead of using a constrained optimization framework, the reward shaping approach directly modifies the reward function by subtracting a weighted cost term:

```
shaped_reward = reward - lambda_value * cost
```

This creates a single, unified objective that balances helpfulness (reward) and safety (cost), simplifying the optimization process while still incorporating safety considerations.

Sources: [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:213-214]()

## Architecture and Components

```mermaid
classDiagram
    class PPOTrainer {
        +actor_model
        +actor_reference_model
        +reward_model
        +reward_critic_model
        +train()
        +post_rollout()
        +rl_step()
        +eval_step()
    }
    
    class PPORewardShapingTrainer {
        +cost_model
        +cost_tokenizer
        +lambda_value
        +episode_costs
        +post_rollout()
        +rl_step()
        +eval_step()
    }
    
    PPOTrainer <|-- PPORewardShapingTrainer
```

Sources: [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:39-42]()

The `PPORewardShapingTrainer` extends the base `PPOTrainer` class, adding:
- A cost model to assess safety violations
- A lambda value (Lagrange multiplier) to weight the cost
- Episode cost tracking to monitor safety performance

## Training Process Flow

```mermaid
flowchart TB
    subgraph "Initialization"
        Init["Initialize Models:
        - Actor Model
        - Reference Model
        - Reward Model
        - Cost Model
        - Reward Critic Model"]
        LambdaInit["Initialize λ value"]
    end

    subgraph "Rollout Phase"
        Rollout["Generate responses"]
        GetValues["Collect values:
        - Rewards (helpfulness)
        - Costs (safety violations)
        - Log probabilities"]
    end

    subgraph "Training Phase"
        ShapeReward["Shape reward:
        reward - λ * cost"]
        RegularizeKL["Add KL divergence 
        regularization"]
        ComputeAdvantages["Compute advantages
        and returns"]
        UpdateActor["Update actor policy"]
        UpdateCritic["Update reward critic"]
    end

    Init --> LambdaInit --> Rollout
    Rollout --> GetValues
    GetValues --> ShapeReward
    ShapeReward --> RegularizeKL
    RegularizeKL --> ComputeAdvantages
    ComputeAdvantages --> UpdateActor
    ComputeAdvantages --> UpdateCritic
```

Sources: [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:84-147](), [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:196-303]()

## Key Implementation Details

### Initialization

The `PPORewardShapingTrainer` initializes with several components:

1. **Lambda Value**: A hyperparameter that weights the cost term in the shaped reward
2. **Episode Costs**: A deque that stores recent episode costs for monitoring
3. **Models**: Actor, reference, reward, cost, and reward critic models

Sources: [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:46-56](), [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:58-82]()

### Post-Rollout Processing

After generating responses, the `post_rollout` method:

1. Retokenizes sequences if necessary for different tokenizers
2. Computes rewards from the reward model
3. Computes costs from the cost model
4. Collects log probabilities from both actor and reference models
5. Tracks episode costs for monitoring

```mermaid
flowchart LR
    Input["Input Sequence"] --> Tokenize["Tokenize for models"]
    Tokenize --> RewardModel["Reward Model"]
    Tokenize --> CostModel["Cost Model"]
    Tokenize --> ActorModel["Actor Model"]
    Tokenize --> RefModel["Reference Model"]
    
    RewardModel --> Rewards["Reward scores"]
    CostModel --> Costs["Cost scores"]
    ActorModel --> LogProbs["Log probabilities"]
    RefModel --> RefLogProbs["Reference log probabilities"]
    
    Rewards --> Output["Return rollout data"]
    Costs --> Output
    LogProbs --> Output
    RefLogProbs --> Output
```

Sources: [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:84-147]()

### RL Step

The core of the algorithm is in the `rl_step` method, which:

1. Computes the shaped reward by combining the helpfulness reward and safety cost:
   ```python
   shaped_reward = reward - self.lambda_value * cost
   ```

2. Adds KL divergence regularization to prevent policy deviation from the reference model

3. Computes advantages and returns based on the shaped reward values

4. Updates the actor model to optimize for the shaped reward

5. Updates the reward critic model to better predict shaped reward values

Sources: [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:196-303]()

## Comparison with Other PPO Variants

| Feature | Standard PPO | PPO-Lagrangian | PPO with Reward Shaping |
|---------|-------------|----------------|-------------------------|
| **Safety Handling** | None | Explicit constraints | Incorporated in reward |
| **Optimization Type** | Unconstrained | Constrained (with Lagrangian) | Unconstrained |
| **Training Complexity** | Lower | Higher (dual optimization) | Medium |
| **Safety Tuning** | N/A | Threshold-based | Lambda-based |
| **Models Required** | Actor, Reward | Actor, Reward, Cost | Actor, Reward, Cost |

The reward shaping approach provides a simpler alternative to PPO-Lagrangian by:
1. Avoiding the dual optimization problem
2. Using a single objective function (the shaped reward)
3. Controlling safety influence through a fixed lambda parameter rather than dynamic Lagrange multipliers

Sources: [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:196-216]()

## Evaluation

The `eval_step` method evaluates model performance by:
1. Computing rewards from the reward model
2. Computing costs from the cost model
3. Returning these metrics for evaluation

This allows monitoring both the helpfulness and safety aspects of the model during training.

Sources: [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:149-194]()

## Technical Implementation Notes

- The implementation handles tokenization differences between models using `batch_retokenize`
- Both reward and cost models produce scalar scores that are squeezed to 1D tensors
- The critic model predicts the shaped reward values
- Distributed training is supported through all-reduce operations to synchronize metrics across processes
- Monitoring includes metrics for rewards, costs, shaped rewards, losses, and other training statistics

Sources: [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:91-124](), [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:270-283]()

---

