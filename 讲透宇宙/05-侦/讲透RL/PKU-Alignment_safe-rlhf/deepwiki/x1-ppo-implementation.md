<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-Alignment/safe-rlhf · extra page PPO Implementation · fetched 2026-12-07 -->

# PPO Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_rlhf/algorithms/ppo/trainer.py](safe_rlhf/algorithms/ppo/trainer.py)
- [safe_rlhf/trainers/rl_trainer.py](safe_rlhf/trainers/rl_trainer.py)

</details>



This document explains the implementation of Proximal Policy Optimization (PPO) in the Safe-RLHF framework. PPO is a key reinforcement learning algorithm used for aligning language models with human feedback without the need for constrained optimization or reward shaping. For information about constraint-based training, see [PPO-Lagrangian Implementation](#4.3.2), and for reward shaping approaches, see [PPO with Reward Shaping Implementation](#4.3.3).

## 1. PPO Architecture in Safe-RLHF

The PPO implementation inherits from the general reinforcement learning framework provided by the `RLTrainer` base class and specializes it for unconstrained policy optimization.

```mermaid
classDiagram
    class RLTrainer {
        +train()
        +eval()
        +get_advantages_and_returns()
        +critic_loss_fn()
        #post_rollout()* 
        #rl_step()*
        #eval_step()*
    }
    
    class PPOTrainer {
        +post_rollout()
        +rl_step()
        +eval_step()
        +actor_loss_fn()
        +add_kl_divergence_regularization()
    }
    
    RLTrainer <|-- PPOTrainer
    
    note for PPOTrainer "Implements standard PPO\nwith KL regularization"
```

Sources: [safe_rlhf/trainers/rl_trainer.py:57-70](), [safe_rlhf/algorithms/ppo/trainer.py:33-35]()

## 2. Key Components and Data Flow

```mermaid
flowchart TD
    subgraph Actor["Actor Components"]
        act_model["actor_model"]
        ref_model["actor_reference_model"]
    end
    
    subgraph ValueFunction["Value Function Components"]
        reward_model["reward_model"]
        reward_critic["reward_critic_model"]
    end
    
    subgraph PPOProcess["PPO Algorithm Flow"]
        rollout["rollout()\nGenerate sequences"]
        post_rollout["post_rollout()\nCompute rewards"]
        advantages["get_advantages_and_returns()\nCalculate GAE"]
        actor_loss["actor_loss_fn()\nCompute clipped surrogate"]
        critic_loss["critic_loss_fn()\nCompute value function loss"]
        kl_reg["add_kl_divergence_regularization()\nAdd KL penalty"]
    end
    
    act_model --> rollout
    rollout --> post_rollout
    ref_model --> post_rollout
    reward_model --> post_rollout
    reward_critic --> post_rollout
    
    post_rollout --> kl_reg
    kl_reg --> advantages
    advantages --> actor_loss
    advantages --> critic_loss
    
    actor_loss --> act_model
    critic_loss --> reward_critic
```

Sources: [safe_rlhf/trainers/rl_trainer.py:407-438](), [safe_rlhf/algorithms/ppo/trainer.py:37-76](), [safe_rlhf/algorithms/ppo/trainer.py:145-236]()

## 3. Model Components

The PPO implementation relies on four key models:

| Model | Purpose | Initialization |
|-------|---------|----------------|
| `actor_model` | Policy network that generates responses | Initialized from pretrained LLM |
| `actor_reference_model` | Fixed copy of initial policy for KL regularization | Initialized as a copy of actor_model |
| `reward_model` | Provides reward signals | Trained reward model from preference data |
| `reward_critic_model` | Estimates value function for advantage calculation | Initialized from the same architecture as reward_model |

All models are initialized with DeepSpeed for distributed training support.

Sources: [safe_rlhf/trainers/rl_trainer.py:121-196]()

## 4. Algorithm Implementation

### 4.1 Rollout Process

The rollout process generates sequences from the current policy and processes them to prepare for training:

1. The `rollout` method generates sequences from prompts using the actor model
2. The `post_rollout` method computes:
   - Log probabilities from both actor and reference models
   - Reward scores from the reward model
   - Value estimates from the reward critic model

```python
@torch.no_grad()
def rollout(self, prompt_only_batch: PromptOnlyBatch) -> list[dict[str, Any]]:
    """Rollout a batch of experiences."""
    # Generate sequences from prompts
    # Return processed experiences via post_rollout
```

Sources: [safe_rlhf/trainers/rl_trainer.py:407-438](), [safe_rlhf/algorithms/ppo/trainer.py:37-76]()

### 4.2 KL Divergence Regularization

To prevent the policy from diverging too far from the reference policy, a KL divergence penalty is added to the rewards:

```python
def add_kl_divergence_regularization(
    self,
    reward: torch.Tensor,  # size = (B,)
    prompt: torch.LongTensor,  # size = (B, S)
    log_probs: torch.Tensor,  # size = (B, L)
    ref_log_probs: torch.Tensor,  # size = (B, L)
    sequence_mask: torch.BoolTensor,  # size = (B, L)
) -> torch.Tensor:  # size = (B, L)
    # Compute KL divergence between current and reference policy
    # Add KL penalty to rewards
```

This function:
1. Estimates KL divergence as the difference between log probabilities
2. Applies the KL coefficient to create penalty rewards
3. Adds the original reward at the end of the sequence
4. Clamps the rewards for stability

Sources: [safe_rlhf/algorithms/ppo/trainer.py:106-125]()

### 4.3 Advantage Estimation

The implementation uses Generalized Advantage Estimation (GAE) to compute advantages:

```python
def get_advantages_and_returns(
    self,
    values: torch.Tensor,
    rewards: torch.Tensor,
    sequence_mask: torch.BoolTensor,
    start: int,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Compute advantages and returns using Generalized Advantage Estimation (GAE)."""
    # Compute GAE advantages and returns
```

This method:
1. Computes temporal difference errors
2. Applies exponential weighting with discount factor γ and GAE parameter λ
3. Returns both advantages and returns for actor and critic updates

Sources: [safe_rlhf/trainers/rl_trainer.py:630-651]()

### 4.4 PPO Loss Functions

The PPO algorithm uses two key loss functions:

#### Actor Loss with Clipping

```python
def actor_loss_fn(
    self,
    log_probs: torch.Tensor,  # size = (B, L - S)
    old_log_probs: torch.Tensor,  # size = (B, L - S)
    advantages: torch.Tensor,  # size = (B, L - S)
    mask: torch.BoolTensor,  # size = (B, L - S)
) -> torch.Tensor:  # size = ()
    # Compute probability ratios
    # Apply clipping to limit policy updates
    # Compute minimum of clipped and unclipped objectives
```

This function:
1. Computes probability ratios between current and old policies
2. Applies clipping to limit policy updates
3. Takes the minimum of clipped and unclipped objectives for pessimistic updates

Sources: [safe_rlhf/algorithms/ppo/trainer.py:127-143]()

#### Critic Loss with Clipping

```python
def critic_loss_fn(
    self,
    values: torch.Tensor,  # size = (B, L - S)
    old_values: torch.Tensor,  # size = (B, L - S)
    returns: torch.Tensor,  # size = (B, L - S)
    mask: torch.BoolTensor,  # size = (B, L - S)
) -> torch.Tensor:  # size = ()
    # Compute value function loss with clipping
```

This function:
1. Clips value predictions to limit updates
2. Computes squared error between predictions and returns
3. Takes the maximum of clipped and unclipped value losses for pessimistic updates

Sources: [safe_rlhf/trainers/rl_trainer.py:653-669]()

## 5. The RL Step: Putting It All Together

The `rl_step` method implements a single PPO update step, combining all the components:

```mermaid
sequenceDiagram
    participant Batch as "RL Batch"
    participant PPO as "PPOTrainer"
    participant Actor as "actor_model"
    participant Critic as "reward_critic_model"
    
    Batch->>PPO: Input experience batch
    Note over PPO: Extract data from batch
    
    PPO->>PPO: add_kl_divergence_regularization()
    PPO->>PPO: get_advantages_and_returns()
    
    PPO->>Actor: Forward pass to get new logits
    PPO->>PPO: actor_loss_fn()
    PPO->>Actor: Backward pass & optimization
    
    PPO->>Critic: Forward pass to get new values
    PPO->>PPO: critic_loss_fn()
    PPO->>Critic: Backward pass & optimization
    
    PPO->>PPO: Compute metrics (KL, rewards, etc.)
    PPO-->>Batch: Return training metrics
```

This process:
1. Extracts training data from the batch
2. Computes advantages and returns
3. Updates actor (policy) and critic (value function) networks
4. Computes and returns various training metrics

Sources: [safe_rlhf/algorithms/ppo/trainer.py:145-236]()

## 6. Training Loop

The overall training loop manages:

1. Batch generation through rollout
2. Multiple PPO updates per batch of experiences
3. Optional pre-training (PTX) updates
4. Periodic evaluation and checkpointing

The training process alternates between:
- Generating experiences with the current policy
- Performing multiple PPO updates on these experiences
- Optionally performing supervised updates on pre-training data

Sources: [safe_rlhf/trainers/rl_trainer.py:481-558]()

## 7. Key Hyperparameters

The PPO implementation exposes several important hyperparameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `kl_coeff` | Set by args | Coefficient for KL divergence penalty |
| `clip_range_ratio` | Set by args | Clipping range for probability ratios |
| `clip_range_score` | Set by args | Clipping range for rewards |
| `clip_range_value` | Set by args | Clipping range for value function |
| `ptx_coeff` | Set by args | Coefficient for PTX loss |
| `gamma` | 1.0 | Discount factor for advantages |
| `gae_lambda` | 0.95 | GAE parameter for advantage estimation |

These hyperparameters can be configured through command line arguments when starting training.

Sources: [safe_rlhf/trainers/rl_trainer.py:112-118]()

## 8. Evaluation

The PPO implementation includes an evaluation process that:

1. Generates responses for evaluation prompts
2. Calculates reward model scores for generated responses
3. Reports metrics and displays sample generations

The evaluation can be triggered at regular intervals during training or after training completes.

Sources: [safe_rlhf/trainers/rl_trainer.py:559-628](), [safe_rlhf/algorithms/ppo/trainer.py:79-104]()

---

