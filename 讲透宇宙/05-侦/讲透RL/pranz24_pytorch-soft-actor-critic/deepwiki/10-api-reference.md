<!-- source: DeepWiki mcp.deepwiki.com · repo pranz24/pytorch-soft-actor-critic · page 10 API Reference · fetched 2026-12-07 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.py](model.py)
- [replay_memory.py](replay_memory.py)
- [sac.py](sac.py)
- [utils.py](utils.py)

</details>



This page provides a comprehensive reference for all classes, methods, and functions in the PyTorch Soft Actor-Critic implementation. Each entry includes method signatures, parameters, and return types for quick lookup during development. For detailed explanations of how these components work together, see [Main Training Loop](#3), [SAC Agent](#4), [Neural Network Models](#5), [Replay Memory](#6), and [Utility Functions](#7).

## Core Components Overview

The codebase consists of four primary modules, each containing specific classes and functions:

```mermaid
graph TB
    subgraph sac_py["sac.py"]
        SAC["SAC<br/>Main RL Agent"]
    end
    
    subgraph model_py["model.py"]
        VN["ValueNetwork<br/>State Value Function"]
        QN["QNetwork<br/>Dual Q-Functions"]
        GP["GaussianPolicy<br/>Stochastic Policy"]
        DP["DeterministicPolicy<br/>Deterministic Policy"]
        WI["weights_init_<br/>Initialization Function"]
    end
    
    subgraph replay_py["replay_memory.py"]
        RM["ReplayMemory<br/>Experience Buffer"]
    end
    
    subgraph utils_py["utils.py"]
        SU["soft_update"]
        HU["hard_update"]
        CLG["create_log_gaussian"]
        LSE["logsumexp"]
    end
    
    SAC -->|uses| QN
    SAC -->|uses| GP
    SAC -->|uses| DP
    SAC -->|uses| SU
    SAC -->|uses| HU
    SAC -->|samples from| RM
    
    VN -.applies.-> WI
    QN -.applies.-> WI
    GP -.applies.-> WI
    DP -.applies.-> WI
```

**Sources:** [sac.py:1-139](), [model.py:1-153](), [replay_memory.py:1-44](), [utils.py:1-29]()

## SAC Class

The `SAC` class implements the Soft Actor-Critic algorithm and is the main entry point for agent interactions.

**Location:** [sac.py:9-138]()

### Constructor

```python
SAC(num_inputs, action_space, args)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_inputs` | int | Dimensionality of the state space |
| `action_space` | gym.Space | OpenAI Gym action space object |
| `args` | argparse.Namespace | Configuration arguments containing hyperparameters |

**Key Arguments from `args`:**

| Argument | Type | Description |
|----------|------|-------------|
| `gamma` | float | Discount factor for future rewards |
| `tau` | float | Target network update coefficient |
| `alpha` | float | Entropy regularization coefficient |
| `policy` | str | Policy type: "Gaussian" or "Deterministic" |
| `target_update_interval` | int | Steps between target network updates |
| `automatic_entropy_tuning` | bool | Enable automatic entropy coefficient tuning |
| `hidden_size` | int | Hidden layer dimensions for networks |
| `lr` | float | Learning rate for all optimizers |
| `cuda` | bool | Enable CUDA GPU acceleration |

**Initialized Attributes:**

```mermaid
graph LR
    subgraph SAC_Instance["SAC Instance"]
        critic["self.critic<br/>QNetwork"]
        critic_target["self.critic_target<br/>QNetwork"]
        policy["self.policy<br/>GaussianPolicy or<br/>DeterministicPolicy"]
        critic_optim["self.critic_optim<br/>Adam"]
        policy_optim["self.policy_optim<br/>Adam"]
        log_alpha["self.log_alpha<br/>torch.Tensor<br/>(if auto-tuning)"]
        alpha_optim["self.alpha_optim<br/>Adam<br/>(if auto-tuning)"]
    end
    
    critic -.soft/hard update.-> critic_target
```

**Sources:** [sac.py:10-42]()

### Methods

#### select_action

```python
select_action(state, evaluate=False) -> np.ndarray
```

Selects an action given the current state.

| Parameter | Type | Description |
|-----------|------|-------------|
| `state` | np.ndarray | Current environment state |
| `evaluate` | bool | If True, use deterministic action; if False, sample stochastically |

| Returns | Type | Description |
|---------|------|-------------|
| action | np.ndarray | Action to execute, shape `(action_dim,)` |

**Behavior:**
- When `evaluate=False`: Returns stochastic sample from policy
- When `evaluate=True`: Returns mean action (deterministic)

**Sources:** [sac.py:44-50]()

#### update_parameters

```python
update_parameters(memory, batch_size, updates) -> Tuple[float, float, float, float, float]
```

Performs one gradient update step on critic and policy networks.

| Parameter | Type | Description |
|-----------|------|-------------|
| `memory` | ReplayMemory | Experience replay buffer |
| `batch_size` | int | Number of transitions to sample |
| `updates` | int | Current update iteration count |

| Returns | Type | Description |
|---------|------|-------------|
| qf1_loss | float | Q-function 1 loss value |
| qf2_loss | float | Q-function 2 loss value |
| policy_loss | float | Policy loss value |
| alpha_loss | float | Entropy coefficient loss (0 if not auto-tuning) |
| alpha_value | float | Current entropy coefficient value |

**Update Sequence:**
1. Sample batch from replay memory
2. Compute critic targets using target networks
3. Update critics to minimize MSE loss
4. Update policy to maximize Q-value minus entropy
5. Update alpha if automatic entropy tuning enabled
6. Soft update target networks if `updates % target_update_interval == 0`

**Sources:** [sac.py:52-104]()

#### save_checkpoint

```python
save_checkpoint(env_name, suffix="", ckpt_path=None) -> None
```

Saves all network parameters and optimizer states to disk.

| Parameter | Type | Description |
|-----------|------|-------------|
| `env_name` | str | Environment name for checkpoint filename |
| `suffix` | str | Optional suffix for checkpoint filename |
| `ckpt_path` | str | Optional explicit path; overrides env_name/suffix |

**Saved State Dictionary Keys:**
- `policy_state_dict`
- `critic_state_dict`
- `critic_target_state_dict`
- `critic_optimizer_state_dict`
- `policy_optimizer_state_dict`

**Default Path:** `checkpoints/sac_checkpoint_{env_name}_{suffix}`

**Sources:** [sac.py:107-117]()

#### load_checkpoint

```python
load_checkpoint(ckpt_path, evaluate=False) -> None
```

Loads network parameters and optimizer states from disk.

| Parameter | Type | Description |
|-----------|------|-------------|
| `ckpt_path` | str | Path to checkpoint file |
| `evaluate` | bool | If True, set networks to eval mode; if False, training mode |

**Sources:** [sac.py:120-137]()

## Neural Network Models

All neural network models inherit from `torch.nn.Module` and implement three-layer fully-connected architectures.

**Location:** [model.py:1-153]()

### ValueNetwork

A state value function approximator V(s). **Note:** This class is defined but not currently used in the SAC implementation.

```python
ValueNetwork(num_inputs, hidden_dim)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_inputs` | int | State dimension |
| `hidden_dim` | int | Hidden layer size |

**Architecture:**
- Input: state vector
- Hidden layers: ReLU activations
- Output: scalar value

**Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `forward` | `forward(state) -> torch.Tensor` | Computes V(state) |

**Sources:** [model.py:17-31]()

### QNetwork

Dual Q-function approximator implementing Q₁(s, a) and Q₂(s, a).

```python
QNetwork(num_inputs, num_actions, hidden_dim)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_inputs` | int | State dimension |
| `num_actions` | int | Action dimension |
| `hidden_dim` | int | Hidden layer size |

**Architecture:**

```mermaid
graph LR
    Input["state + action<br/>concatenated"]
    
    subgraph Q1["Q₁ Network"]
        L1["Linear(state+action, hidden)"]
        L2["Linear(hidden, hidden)"]
        L3["Linear(hidden, 1)"]
    end
    
    subgraph Q2["Q₂ Network"]
        L4["Linear(state+action, hidden)"]
        L5["Linear(hidden, hidden)"]
        L6["Linear(hidden, 1)"]
    end
    
    Input --> L1
    Input --> L4
    L1 --> L2
    L2 --> L3
    L4 --> L5
    L5 --> L6
    L3 --> Out1["Q₁ value"]
    L6 --> Out2["Q₂ value"]
```

**Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `forward` | `forward(state, action) -> Tuple[torch.Tensor, torch.Tensor]` | Returns (Q₁, Q₂) values |

**Sources:** [model.py:34-61]()

### GaussianPolicy

Stochastic policy network using a diagonal Gaussian distribution.

```python
GaussianPolicy(num_inputs, num_actions, hidden_dim, action_space=None)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_inputs` | int | State dimension |
| `num_actions` | int | Action dimension |
| `hidden_dim` | int | Hidden layer size |
| `action_space` | gym.Space | Action space for rescaling (optional) |

**Architecture:**
- Shared hidden layers with ReLU activations
- Separate output heads for mean and log_std
- Action rescaling based on action space bounds

**Constants:**

| Constant | Value | Purpose |
|----------|-------|---------|
| `LOG_SIG_MAX` | 2 | Maximum log standard deviation |
| `LOG_SIG_MIN` | -20 | Minimum log standard deviation |
| `epsilon` | 1e-6 | Numerical stability constant |

**Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `forward` | `forward(state) -> Tuple[torch.Tensor, torch.Tensor]` | Returns (mean, log_std) |
| `sample` | `sample(state) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]` | Returns (action, log_prob, mean_action) |
| `to` | `to(device) -> GaussianPolicy` | Moves model and action rescaling tensors to device |

**sample() Return Values:**

| Return | Description |
|--------|-------------|
| `action` | Reparameterized sample: tanh(μ + σ⊙ε) rescaled to action bounds |
| `log_prob` | Log probability with change-of-variables correction for tanh |
| `mean_action` | Mean action: tanh(μ) rescaled to action bounds |

**Sources:** [model.py:64-111]()

### DeterministicPolicy

Deterministic policy network with additive Gaussian noise for exploration.

```python
DeterministicPolicy(num_inputs, num_actions, hidden_dim, action_space=None)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_inputs` | int | State dimension |
| `num_actions` | int | Action dimension |
| `hidden_dim` | int | Hidden layer size |
| `action_space` | gym.Space | Action space for rescaling (optional) |

**Architecture:**
- Hidden layers with ReLU activations
- Deterministic mean output with tanh activation
- Noise tensor for exploration: N(0, 0.1) clipped to [-0.25, 0.25]

**Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `forward` | `forward(state) -> torch.Tensor` | Returns deterministic action |
| `sample` | `sample(state) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]` | Returns (action+noise, zero, mean_action) |
| `to` | `to(device) -> DeterministicPolicy` | Moves model, noise, and rescaling tensors to device |

**sample() Return Values:**

| Return | Description |
|--------|-------------|
| `action` | Mean action plus clipped Gaussian noise |
| `log_prob` | Always returns 0 (placeholder for API compatibility) |
| `mean_action` | Deterministic mean action without noise |

**Sources:** [model.py:114-152]()

### weights_init_

Xavier uniform initialization function for neural network weights.

```python
weights_init_(m) -> None
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `m` | nn.Module | Module to initialize |

**Behavior:**
- Applies Xavier uniform initialization to `nn.Linear` layers with gain=1
- Initializes biases to zero

**Usage:** Called with `model.apply(weights_init_)` during network construction

**Sources:** [model.py:11-14]()

## ReplayMemory Class

Circular buffer for storing and sampling experience transitions.

**Location:** [replay_memory.py:6-43]()

### Constructor

```python
ReplayMemory(capacity, seed)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `capacity` | int | Maximum number of transitions to store |
| `seed` | int | Random seed for reproducible sampling |

**Internal State:**

```mermaid
graph LR
    Buffer["self.buffer<br/>List of transitions"]
    Position["self.position<br/>Current write index"]
    Capacity["self.capacity<br/>Maximum size"]
    
    Position -->|wraps at| Capacity
    Buffer -->|grows until| Capacity
```

**Sources:** [replay_memory.py:7-11]()

### Methods

#### push

```python
push(state, action, reward, next_state, done) -> None
```

Stores a transition in the replay buffer using circular indexing.

| Parameter | Type | Description |
|-----------|------|-------------|
| `state` | np.ndarray | Current state |
| `action` | np.ndarray | Action taken |
| `reward` | float | Reward received |
| `next_state` | np.ndarray | Resulting state |
| `done` | bool | Episode termination flag |

**Sources:** [replay_memory.py:13-17]()

#### sample

```python
sample(batch_size) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]
```

Randomly samples a batch of transitions without replacement.

| Parameter | Type | Description |
|-----------|------|-------------|
| `batch_size` | int | Number of transitions to sample |

| Returns | Type | Shape | Description |
|---------|------|-------|-------------|
| `state` | np.ndarray | `(batch_size, state_dim)` | States |
| `action` | np.ndarray | `(batch_size, action_dim)` | Actions |
| `reward` | np.ndarray | `(batch_size,)` | Rewards |
| `next_state` | np.ndarray | `(batch_size, state_dim)` | Next states |
| `done` | np.ndarray | `(batch_size,)` | Done flags |

**Sources:** [replay_memory.py:19-22]()

#### \_\_len\_\_

```python
__len__() -> int
```

Returns the current number of transitions stored in the buffer.

**Sources:** [replay_memory.py:24-25]()

#### save_buffer

```python
save_buffer(env_name, suffix="", save_path=None) -> None
```

Serializes the buffer to disk using pickle.

| Parameter | Type | Description |
|-----------|------|-------------|
| `env_name` | str | Environment name for filename |
| `suffix` | str | Optional filename suffix |
| `save_path` | str | Explicit path (overrides env_name/suffix) |

**Default Path:** `checkpoints/sac_buffer_{env_name}_{suffix}`

**Sources:** [replay_memory.py:27-36]()

#### load_buffer

```python
load_buffer(save_path) -> None
```

Deserializes the buffer from disk and restores the position index.

| Parameter | Type | Description |
|-----------|------|-------------|
| `save_path` | str | Path to serialized buffer file |

**Sources:** [replay_memory.py:38-43]()

## Utility Functions

Low-level helper functions for network updates and numerical operations.

**Location:** [utils.py:1-29]()

### Network Update Functions

#### soft_update

```python
soft_update(target, source, tau) -> None
```

Polyak averaging for smooth target network updates.

| Parameter | Type | Description |
|-----------|------|-------------|
| `target` | nn.Module | Target network to update |
| `source` | nn.Module | Source network to copy from |
| `tau` | float | Interpolation coefficient (0 to 1) |

**Formula:** `θ_target ← (1 - τ)θ_target + τθ_source`

**Typical Usage:** Called with `tau=0.005` every training step for continuous updates.

**Sources:** [utils.py:22-24]()

#### hard_update

```python
hard_update(target, source) -> None
```

Direct parameter copy for periodic target network updates.

| Parameter | Type | Description |
|-----------|------|-------------|
| `target` | nn.Module | Target network to update |
| `source` | nn.Module | Source network to copy from |

**Formula:** `θ_target ← θ_source`

**Typical Usage:** 
- Initial target network synchronization
- Periodic updates with `tau=1.0` every N steps

**Sources:** [utils.py:26-28]()

### Numerical Stability Functions

#### create_log_gaussian

```python
create_log_gaussian(mean, log_std, t) -> torch.Tensor
```

Computes log probability of a Gaussian distribution.

| Parameter | Type | Description |
|-----------|------|-------------|
| `mean` | torch.Tensor | Mean of the distribution |
| `log_std` | torch.Tensor | Log standard deviation |
| `t` | torch.Tensor | Sample point to evaluate |

| Returns | Type | Description |
|---------|------|-------------|
| log_p | torch.Tensor | Log probability log p(t) |

**Note:** This function is defined but not currently used in the main SAC implementation.

**Sources:** [utils.py:4-10]()

#### logsumexp

```python
logsumexp(inputs, dim=None, keepdim=False) -> torch.Tensor
```

Numerically stable computation of log(sum(exp(inputs))).

| Parameter | Type | Description |
|-----------|------|-------------|
| `inputs` | torch.Tensor | Input tensor |
| `dim` | int | Dimension along which to sum (optional) |
| `keepdim` | bool | Whether to retain the reduced dimension |

**Formula:** `log(Σ exp(x)) = max(x) + log(Σ exp(x - max(x)))`

**Note:** This function is defined but not currently used in the main SAC implementation.

**Sources:** [utils.py:12-20]()

## Class Relationship Summary

The following diagram shows how the major classes interact during training:

```mermaid
graph TB
    Main["main.py<br/>Training Script"]
    
    subgraph SAC_Agent["SAC Instance"]
        SelectAction["select_action()"]
        UpdateParams["update_parameters()"]
        SaveCkpt["save_checkpoint()"]
        LoadCkpt["load_checkpoint()"]
    end
    
    subgraph Networks["Neural Networks"]
        Policy["GaussianPolicy or<br/>DeterministicPolicy"]
        Critic["QNetwork<br/>(dual Q-functions)"]
        CriticTarget["QNetwork<br/>(target networks)"]
    end
    
    subgraph Buffer["ReplayMemory"]
        Push["push()"]
        Sample["sample()"]
        SaveBuf["save_buffer()"]
    end
    
    subgraph Utils["Utility Functions"]
        SoftUpd["soft_update()"]
        HardUpd["hard_update()"]
    end
    
    Main -->|"calls"| SelectAction
    Main -->|"calls"| UpdateParams
    Main -->|"calls"| Push
    
    SelectAction -->|"forward pass"| Policy
    UpdateParams -->|"samples batch"| Sample
    UpdateParams -->|"gradient updates"| Policy
    UpdateParams -->|"gradient updates"| Critic
    UpdateParams -->|"target sync"| SoftUpd
    
    SoftUpd -->|"updates"| CriticTarget
    HardUpd -->|"initializes"| CriticTarget
    
    SaveCkpt -.persists.-> Policy
    SaveCkpt -.persists.-> Critic
    SaveCkpt -.persists.-> CriticTarget
    LoadCkpt -.restores.-> Policy
    LoadCkpt -.restores.-> Critic
    LoadCkpt -.restores.-> CriticTarget
    
    SaveBuf -.persists.-> Buffer
```

**Sources:** [sac.py:1-139](), [model.py:1-153](), [replay_memory.py:1-44](), [utils.py:1-29]()

---

