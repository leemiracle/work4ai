<!-- source: DeepWiki mcp.deepwiki.com · repo pranz24/pytorch-soft-actor-critic · page 4 SAC Agent · fetched 2026-12-07 -->

# SAC Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.py](model.py)
- [sac.py](sac.py)
- [utils.py](utils.py)

</details>



## Purpose and Scope

This page documents the `SAC` class implementation in [sac.py](), which serves as the core learning algorithm in this repository. The `SAC` class encapsulates the Soft Actor-Critic algorithm, managing the policy network, critic networks, target networks, optimizers, and the complete training loop for the agent.

For details on the neural network architectures used by the SAC agent (GaussianPolicy, DeterministicPolicy, QNetwork), see [Neural Network Models](#5). For information about the training orchestration and environment interaction, see [Main Training Loop](#3).

## Class Overview

The `SAC` class is defined in [sac.py:9-138]() and implements the Soft Actor-Critic algorithm. It serves as the central learning component that:

- Maintains policy and critic networks with their corresponding target networks
- Implements the SAC update equations for policy improvement and value estimation
- Manages automatic entropy tuning when enabled
- Provides action selection for both training and evaluation
- Handles model checkpointing for persistence

```mermaid
graph TB
    subgraph "SAC Class Components"
        Init["__init__()<br/>sac.py:10-42"]
        SelectAction["select_action()<br/>sac.py:44-50"]
        UpdateParams["update_parameters()<br/>sac.py:52-104"]
        SaveCkpt["save_checkpoint()<br/>sac.py:107-117"]
        LoadCkpt["load_checkpoint()<br/>sac.py:120-137"]
    end
    
    subgraph "Managed Networks"
        Policy["self.policy<br/>GaussianPolicy or<br/>DeterministicPolicy"]
        Critic["self.critic<br/>QNetwork (dual Q)"]
        CriticTarget["self.critic_target<br/>QNetwork (target)"]
    end
    
    subgraph "Optimizers"
        PolicyOpt["self.policy_optim<br/>Adam"]
        CriticOpt["self.critic_optim<br/>Adam"]
        AlphaOpt["self.alpha_optim<br/>Adam (if auto-tune)"]
    end
    
    Init -->|creates| Policy
    Init -->|creates| Critic
    Init -->|creates| CriticTarget
    Init -->|creates| PolicyOpt
    Init -->|creates| CriticOpt
    Init -->|creates| AlphaOpt
    
    SelectAction -->|uses| Policy
    UpdateParams -->|updates| Policy
    UpdateParams -->|updates| Critic
    UpdateParams -->|soft_update| CriticTarget
    
    SaveCkpt -->|saves| Policy
    SaveCkpt -->|saves| Critic
    SaveCkpt -->|saves| CriticTarget
    
    LoadCkpt -->|restores| Policy
    LoadCkpt -->|restores| Critic
    LoadCkpt -->|restores| CriticTarget
```

**Sources:** [sac.py:1-138]()

## Initialization

The `SAC` class constructor [sac.py:10-42]() accepts three parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_inputs` | int | Dimensionality of the state space |
| `action_space` | gym.Space | Action space object from the environment |
| `args` | Namespace | Configuration arguments from argparse |

### Key Initialization Steps

The constructor performs the following initialization sequence:

1. **Hyperparameter Assignment** [sac.py:12-18]():
   - `self.gamma`: Discount factor for future rewards
   - `self.tau`: Soft update coefficient for target networks
   - `self.alpha`: Entropy regularization coefficient
   - `self.policy_type`: Either "Gaussian" or "Deterministic"
   - `self.target_update_interval`: Frequency of target network updates
   - `self.automatic_entropy_tuning`: Boolean flag for adaptive entropy

2. **Device Configuration** [sac.py:20]():
   - `self.device`: Set to CUDA if available and requested, otherwise CPU

3. **Critic Networks** [sac.py:22-26]():
   - `self.critic`: Main QNetwork with dual Q-functions
   - `self.critic_optim`: Adam optimizer for critic
   - `self.critic_target`: Target network initialized via `hard_update()`

4. **Policy Network** [sac.py:28-42]():
   - Conditional initialization based on `self.policy_type`
   - For "Gaussian": Creates `GaussianPolicy` with optional automatic entropy tuning
   - For "Deterministic": Creates `DeterministicPolicy` with `alpha=0`

```mermaid
flowchart TD
    Start["SAC.__init__()"]
    Start --> Hyperparams["Store hyperparameters<br/>gamma, tau, alpha, etc."]
    Hyperparams --> Device["Set device<br/>CUDA or CPU"]
    Device --> Critic["Create critic networks<br/>QNetwork + target"]
    Critic --> PolicyCheck{"policy_type?"}
    
    PolicyCheck -->|"Gaussian"| GaussianBranch["Create GaussianPolicy"]
    GaussianBranch --> EntropyCheck{"automatic_entropy_tuning?"}
    EntropyCheck -->|True| AutoEntropy["Setup auto-tuning<br/>target_entropy = -dim(A)<br/>log_alpha + optimizer"]
    EntropyCheck -->|False| CreateOptim["Create policy_optim"]
    AutoEntropy --> CreateOptim
    
    PolicyCheck -->|"Deterministic"| DetBranch["Create DeterministicPolicy<br/>Set alpha=0<br/>Disable auto-tuning"]
    DetBranch --> CreateOptim
    
    CreateOptim --> End["Initialization complete"]
```

**Sources:** [sac.py:10-42](), [model.py:64-112](), [model.py:114-152]()

## Core Components

The SAC agent maintains several key components that work together to implement the algorithm:

### Network Architecture

| Component | Class | Parameters | Purpose |
|-----------|-------|------------|---------|
| `self.policy` | `GaussianPolicy` or `DeterministicPolicy` | `num_inputs`, `action_dim`, `hidden_size` | Generates actions from states |
| `self.critic` | `QNetwork` | `num_inputs`, `action_dim`, `hidden_size` | Outputs dual Q-values Q1(s,a) and Q2(s,a) |
| `self.critic_target` | `QNetwork` | Same as critic | Stabilizes learning via soft updates |

### Optimizers

All networks use the Adam optimizer [sac.py:23,36,42]():
- `self.critic_optim`: Updates `self.critic` parameters
- `self.policy_optim`: Updates `self.policy` parameters  
- `self.alpha_optim`: Updates `self.log_alpha` (only when automatic entropy tuning is enabled)

### Hyperparameters

| Parameter | Typical Value | Role |
|-----------|---------------|------|
| `self.gamma` | 0.99 | Discount factor for future rewards in Bellman backup |
| `self.tau` | 0.005 (soft) or 1.0 (hard) | Target network update coefficient |
| `self.alpha` | 0.2 (fixed) or learned | Entropy regularization weight |
| `self.target_update_interval` | 1 (soft) or 1000 (hard) | Steps between target updates |

**Sources:** [sac.py:10-42]()

## Action Selection

The `select_action()` method [sac.py:44-50]() provides action selection for both training and evaluation modes:

```python
def select_action(self, state, evaluate=False):
    state = torch.FloatTensor(state).to(self.device).unsqueeze(0)
    if evaluate is False:
        action, _, _ = self.policy.sample(state)
    else:
        _, _, action = self.policy.sample(state)
    return action.detach().cpu().numpy()[0]
```

The method delegates to `self.policy.sample()`, which returns a 3-tuple:
- For `GaussianPolicy` [model.py:94-106](): `(action, log_prob, mean)`
  - Training mode: Uses stochastic action (first element)
  - Evaluation mode: Uses mean action (third element)
- For `DeterministicPolicy` [model.py:141-146](): `(action+noise, 0, mean)`
  - Training mode: Adds exploration noise
  - Evaluation mode: Returns deterministic mean

For detailed action selection mechanics, see [Action Selection](#4.2).

**Sources:** [sac.py:44-50](), [model.py:94-106](), [model.py:141-146]()

## Parameter Updates

The `update_parameters()` method [sac.py:52-104]() implements the core SAC learning algorithm. It performs a complete training step using a batch of experiences sampled from replay memory.

### Update Flow

```mermaid
flowchart TD
    Start["update_parameters(memory, batch_size, updates)"]
    Start --> Sample["Sample batch from memory<br/>states, actions, rewards, next_states, masks"]
    Sample --> ToTensor["Convert to FloatTensor<br/>Move to device"]
    
    ToTensor --> CriticUpdate["Critic Update"]
    CriticUpdate --> ComputeTarget["Compute Q-targets<br/>with target network"]
    ComputeTarget --> CriticLoss["Compute MSE loss<br/>qf1_loss + qf2_loss"]
    CriticLoss --> BackwardCritic["Backward + optimize<br/>critic_optim.step()"]
    
    BackwardCritic --> PolicyUpdate["Policy Update"]
    PolicyUpdate --> SamplePolicy["Sample actions from policy<br/>pi, log_pi = policy.sample()"]
    SamplePolicy --> PolicyLoss["Compute policy loss<br/>(alpha * log_pi - min_Q)"]
    PolicyLoss --> BackwardPolicy["Backward + optimize<br/>policy_optim.step()"]
    
    BackwardPolicy --> EntropyCheck{"automatic_entropy_tuning?"}
    EntropyCheck -->|True| AlphaUpdate["Update alpha<br/>alpha_loss computation<br/>alpha_optim.step()"]
    EntropyCheck -->|False| IntervalCheck{"updates % target_update_interval == 0?"}
    AlphaUpdate --> IntervalCheck
    
    IntervalCheck -->|True| TargetUpdate["soft_update()<br/>critic_target <- critic"]
    IntervalCheck -->|False| Return["Return losses"]
    TargetUpdate --> Return
```

### Update Equations

The implementation follows the SAC algorithm with these key equations:

**Critic Loss** [sac.py:62-74]():
```
Target: y = r + γ(1-done) * [min(Q1_target, Q2_target) - α * log_π(a'|s')]
Loss: JQ = MSE(Q1(s,a), y) + MSE(Q2(s,a), y)
```

**Policy Loss** [sac.py:76-85]():
```
Jπ = E[α * log_π(a|s) - min(Q1(s,a), Q2(s,a))]
```

**Entropy Loss** [sac.py:87-94]() (when automatic tuning enabled):
```
Jα = E[-log(α) * (log_π(a|s) + target_entropy)]
```

The method returns a 5-tuple of loss values for logging: `(qf1_loss, qf2_loss, policy_loss, alpha_loss, alpha_value)`.

For detailed explanation of the update equations and their derivation, see [Parameter Updates](#4.3).

**Sources:** [sac.py:52-104](), [utils.py:22-28]()

## Target Network Updates

Target networks stabilize learning by providing slowly-changing Q-value estimates. The SAC agent supports two update strategies:

### Soft Updates

When `tau` is small (e.g., 0.005) and `target_update_interval=1`, the agent performs soft updates every step [sac.py:101-102]():

```python
if updates % self.target_update_interval == 0:
    soft_update(self.critic_target, self.critic, self.tau)
```

The `soft_update()` function [utils.py:22-24]() blends target and current parameters:
```
θ_target = (1 - τ) * θ_target + τ * θ_current
```

### Hard Updates

When `tau=1.0` and `target_update_interval` is large (e.g., 1000), the agent performs periodic hard copies [utils.py:26-28]():
```
θ_target = θ_current
```

| Update Type | `tau` | `target_update_interval` | Behavior |
|-------------|-------|--------------------------|----------|
| Soft | 0.005 | 1 | Continuous smooth updates every step |
| Hard | 1.0 | 1000 | Full copy every 1000 steps |

**Sources:** [sac.py:101-102](), [utils.py:22-28]()

## Model Persistence

The SAC agent provides checkpoint saving and loading functionality for model persistence.

### Saving Checkpoints

The `save_checkpoint()` method [sac.py:107-117]() saves all network parameters and optimizer states:

```python
def save_checkpoint(self, env_name, suffix="", ckpt_path=None):
    if ckpt_path is None:
        ckpt_path = "checkpoints/sac_checkpoint_{}_{}".format(env_name, suffix)
    torch.save({
        'policy_state_dict': self.policy.state_dict(),
        'critic_state_dict': self.critic.state_dict(),
        'critic_target_state_dict': self.critic_target.state_dict(),
        'critic_optimizer_state_dict': self.critic_optim.state_dict(),
        'policy_optimizer_state_dict': self.policy_optim.state_dict()
    }, ckpt_path)
```

**Saved Components:**
- Policy network parameters
- Critic network parameters (including both Q1 and Q2)
- Target critic parameters
- Critic optimizer state (Adam momentum buffers)
- Policy optimizer state

### Loading Checkpoints

The `load_checkpoint()` method [sac.py:120-137]() restores a saved checkpoint:

| Parameter | Purpose |
|-----------|---------|
| `ckpt_path` | Path to the checkpoint file |
| `evaluate` | If True, sets networks to eval mode; if False, sets to train mode |

The method restores all network parameters and optimizer states, then sets the appropriate mode (training or evaluation) for all networks.

For checkpoint usage in the training pipeline, see [Model Persistence](#4.4).

**Sources:** [sac.py:107-137]()

## Algorithm Variants

The SAC class supports multiple algorithmic variants based on initialization parameters:

```mermaid
graph LR
    subgraph "Configuration Space"
        PolicyType["policy_type<br/>args.policy"]
        Tau["tau<br/>args.tau"]
        Interval["target_update_interval<br/>args.target_update_interval"]
        AutoTune["automatic_entropy_tuning<br/>args.automatic_entropy_tuning"]
    end
    
    subgraph "Variant 1: Standard SAC"
        V1Policy["GaussianPolicy"]
        V1Update["Soft Updates<br/>tau=0.005, interval=1"]
        V1Entropy["Auto-tuned α"]
    end
    
    subgraph "Variant 2: SAC Hard Updates"
        V2Policy["GaussianPolicy"]
        V2Update["Hard Updates<br/>tau=1.0, interval=1000"]
        V2Entropy["Fixed or auto-tuned α"]
    end
    
    subgraph "Variant 3: Deterministic SAC"
        V3Policy["DeterministicPolicy"]
        V3Update["Hard Updates<br/>tau=1.0, interval=1000"]
        V3Entropy["α = 0 (disabled)"]
    end
    
    PolicyType -->|Gaussian| V1Policy
    PolicyType -->|Gaussian| V2Policy
    PolicyType -->|Deterministic| V3Policy
    
    Tau --> V1Update
    Interval --> V1Update
    Tau --> V2Update
    Interval --> V2Update
    Tau --> V3Update
    Interval --> V3Update
```

### Variant Comparison

| Variant | Policy Type | Target Updates | Entropy | Use Case |
|---------|-------------|----------------|---------|----------|
| Standard SAC | Gaussian | Soft (τ=0.005) | Auto-tuned | Default, best for most tasks |
| SAC Hard Updates | Gaussian | Hard (every 1000 steps) | Fixed or auto-tuned | Alternative stability approach |
| Deterministic SAC | Deterministic | Hard (every 1000 steps) | Disabled (α=0) | Similar to TD3/DDPG |

The variant is determined by the combination of:
- `args.policy`: "Gaussian" or "Deterministic" [sac.py:16]()
- `args.tau`: Controls blend rate [sac.py:13]()
- `args.target_update_interval`: Steps between updates [sac.py:17]()
- `args.automatic_entropy_tuning`: Enables adaptive entropy [sac.py:18]()

For detailed configuration options and their effects, see [Configuration and Variants](#8).

**Sources:** [sac.py:10-42](), [sac.py:101-102]()

## Integration with Training Loop

The SAC agent integrates into the main training loop as follows:

```mermaid
sequenceDiagram
    participant Main as main.py
    participant SAC as SAC Agent
    participant Memory as ReplayMemory
    participant Env as Gym Environment
    
    Main->>SAC: __init__(num_inputs, action_space, args)
    Note over SAC: Initialize networks, optimizers
    
    loop Training Episode
        Main->>Env: reset()
        Env->>Main: state
        
        loop Episode Steps
            Main->>SAC: select_action(state, evaluate=False)
            SAC->>Main: action
            Main->>Env: step(action)
            Env->>Main: next_state, reward, done
            Main->>Memory: push(state, action, reward, next_state, done)
            
            alt len(memory) > batch_size
                Main->>SAC: update_parameters(memory, batch_size, updates)
                SAC->>Memory: sample(batch_size)
                Memory->>SAC: batch
                Note over SAC: Update critics<br/>Update policy<br/>Update α (if enabled)<br/>Update targets
                SAC->>Main: losses (qf1, qf2, policy, alpha, alpha_value)
            end
        end
    end
    
    Main->>SAC: save_checkpoint(env_name, suffix)
    Note over SAC: Save all networks + optimizers
```

The main training loop (see [Main Training Loop](#3)) creates the SAC agent during initialization, calls `select_action()` for action selection, and calls `update_parameters()` to perform learning updates using batches sampled from replay memory.

**Sources:** [sac.py:1-138]()

---

