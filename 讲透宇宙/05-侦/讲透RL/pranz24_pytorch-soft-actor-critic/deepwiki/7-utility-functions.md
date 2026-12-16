<!-- source: DeepWiki mcp.deepwiki.com · repo pranz24/pytorch-soft-actor-critic · page 7 Utility Functions · fetched 2026-12-07 -->

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sac.py](sac.py)
- [utils.py](utils.py)

</details>



## Purpose and Scope

This page documents the utility functions provided in [utils.py:1-29](). These are low-level helper functions that support the SAC agent's operation, primarily focused on target network updates and numerical stability. The utilities module provides essential operations used during the training loop but does not contain agent logic or neural network definitions.

For information about how these utilities are used within the SAC agent, see [SAC Agent](#4). For details on the neural network models that are updated using these functions, see [Neural Network Models](#5).

**Sources:** [utils.py:1-29](), [sac.py:1-139]()

---

## Overview

The `utils.py` module contains four core functions organized into two categories:

| Category | Function | Primary Use |
|----------|----------|-------------|
| **Target Network Updates** | `soft_update(target, source, tau)` | Continuous blending of target network parameters |
| | `hard_update(target, source)` | Direct copying of network parameters |
| **Numerical Stability** | `create_log_gaussian(mean, log_std, t)` | Compute log probability of Gaussian distribution |
| | `logsumexp(inputs, dim, keepdim)` | Numerically stable log-sum-exp operation |

The target network update functions are critical to the SAC algorithm's stability and are invoked during every training update. The numerical stability functions support mathematical operations in policy networks, though they are not directly called by the current implementation.

**Sources:** [utils.py:1-29]()

---

## Target Network Update Functions

Target networks are a key component of off-policy reinforcement learning algorithms. The SAC agent maintains a separate target Q-network (`critic_target`) that is updated more slowly than the main Q-network (`critic`) to provide stable learning targets.

### Function Architecture

```mermaid
graph TB
    subgraph "SAC Agent Networks"
        Critic["critic<br/>(QNetwork)"]
        CriticTarget["critic_target<br/>(QNetwork)"]
    end
    
    subgraph "Update Functions (utils.py)"
        SoftUpdate["soft_update(target, source, tau)<br/>Line 22-24"]
        HardUpdate["hard_update(target, source)<br/>Line 26-28"]
    end
    
    subgraph "Update Parameters"
        Tau["tau parameter<br/>(e.g., 0.005)"]
        Interval["target_update_interval<br/>(e.g., 1 or 1000)"]
    end
    
    Critic -->|"source parameters"| SoftUpdate
    CriticTarget -->|"target parameters"| SoftUpdate
    Tau -->|"blending coefficient"| SoftUpdate
    SoftUpdate -->|"θ' ← τθ + (1-τ)θ'"| CriticTarget
    
    Critic -->|"source parameters"| HardUpdate
    CriticTarget -->|"target parameters"| HardUpdate
    HardUpdate -->|"θ' ← θ"| CriticTarget
    
    Interval -.controls.-> SoftUpdate
    Interval -.controls.-> HardUpdate
```

**Sources:** [utils.py:22-28](), [sac.py:101-102](), [sac.py:26]()

### soft_update

The `soft_update` function performs exponential moving average updates of target network parameters, gradually blending the target network weights toward the current network weights.

**Function signature:**
```python
soft_update(target, source, tau)
```

**Implementation:** [utils.py:22-24]()

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `target` | `torch.nn.Module` | The target network to be updated |
| `source` | `torch.nn.Module` | The source network providing updated parameters |
| `tau` | `float` | Blending coefficient in range (0, 1), typically 0.001-0.01 |

**Update Rule:**

For each parameter pair:
```
θ_target ← (1 - τ) * θ_target + τ * θ_source
```

This smoothly interpolates between the old target parameters and the new source parameters, where smaller `tau` values result in slower updates.

**Usage in SAC:**

The SAC agent calls `soft_update` conditionally based on the update counter:

[sac.py:101-102]()
```python
if updates % self.target_update_interval == 0:
    soft_update(self.critic_target, self.critic, self.tau)
```

**Typical Configuration:**
- Standard SAC: `tau=0.005`, `target_update_interval=1` (update every step)
- Hard update variant: Not used when using hard updates

**Sources:** [utils.py:22-24](), [sac.py:101-102]()

### hard_update

The `hard_update` function performs a complete parameter copy from the source network to the target network, replacing all target parameters at once.

**Function signature:**
```python
hard_update(target, source)
```

**Implementation:** [utils.py:26-28]()

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `target` | `torch.nn.Module` | The target network to be updated |
| `source` | `torch.nn.Module` | The source network providing parameters to copy |

**Update Rule:**

For each parameter pair:
```
θ_target ← θ_source
```

This creates an exact copy of the source network parameters in the target network.

**Usage in SAC:**

1. **Initialization:** [sac.py:26]()
   ```python
   hard_update(self.critic_target, self.critic)
   ```
   Called once during SAC agent initialization to synchronize the target network with the critic.

2. **Periodic Updates (Variant):** When using `tau=1.0` and a larger `target_update_interval` (e.g., 1000), the conditional update at [sac.py:101-102]() effectively performs hard updates periodically:
   ```python
   if updates % self.target_update_interval == 0:
       soft_update(self.critic_target, self.critic, self.tau)  # With tau=1.0, this is a hard update
   ```

**Sources:** [utils.py:26-28](), [sac.py:26](), [sac.py:101-102]()

### Update Strategy Comparison

```mermaid
graph LR
    subgraph "Soft Update Strategy"
        S1["Update Counter"] -->|"Every step"| S2["soft_update"]
        S2 -->|"τ = 0.005"| S3["Smooth blend<br/>θ' ← 0.995θ' + 0.005θ"]
    end
    
    subgraph "Hard Update Strategy"
        H1["Update Counter"] -->|"Every 1000 steps"| H2["soft_update<br/>(with τ=1.0)"]
        H2 -->|"τ = 1.0"| H3["Complete copy<br/>θ' ← θ"]
    end
```

| Strategy | `tau` | `target_update_interval` | Behavior | Use Case |
|----------|-------|-------------------------|----------|----------|
| **Continuous Soft Updates** | 0.001-0.01 | 1 | Smooth, gradual updates every step | Standard SAC, improved stability |
| **Periodic Hard Updates** | 1.0 | 100-1000 | Sudden, complete replacement | Similar to TD3/DDPG, reduced computation |

**Sources:** [sac.py:12-13](), [sac.py:17](), [sac.py:101-102]()

---

## Numerical Stability Functions

These functions provide numerically stable implementations of mathematical operations used in probabilistic computations. While defined in the utilities module, they are not directly invoked by the current SAC implementation but are available for use in policy network implementations or extensions.

### create_log_gaussian

Computes the log probability of a value under a Gaussian (normal) distribution with given mean and log standard deviation.

**Function signature:**
```python
create_log_gaussian(mean, log_std, t)
```

**Implementation:** [utils.py:4-10]()

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `mean` | `torch.Tensor` | Mean of the Gaussian distribution |
| `log_std` | `torch.Tensor` | Log of the standard deviation |
| `t` | `torch.Tensor` | Value(s) to evaluate probability at |

**Mathematical Operation:**

Computes: log p(t | μ, σ) = -0.5 * [(t - μ) / σ]² - log σ - 0.5 * log(2π) * dim

**Key Features:**
- Uses log space for numerical stability (avoids underflow)
- Accepts log of standard deviation directly (common in neural networks)
- Vectorized for batch processing

**Sources:** [utils.py:4-10]()

### logsumexp

Computes the logarithm of the sum of exponentials in a numerically stable manner.

**Function signature:**
```python
logsumexp(inputs, dim=None, keepdim=False)
```

**Implementation:** [utils.py:12-20]()

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `inputs` | `torch.Tensor` | Input tensor |
| `dim` | `int` or `None` | Dimension along which to compute (default: flatten all) |
| `keepdim` | `bool` | Whether to retain the reduced dimension |

**Mathematical Operation:**

Computes: log(Σᵢ exp(xᵢ)) = max(x) + log(Σᵢ exp(xᵢ - max(x)))

**Numerical Stability:**
The standard computation `log(sum(exp(inputs)))` can overflow or underflow. By subtracting the maximum value before exponentiation and adding it back after the logarithm, this function avoids numerical issues:

```
log(Σ exp(x)) = log(Σ exp(x - max(x)) * exp(max(x)))
               = max(x) + log(Σ exp(x - max(x)))
```

**Sources:** [utils.py:12-20]()

---

## Integration with SAC Training Loop

The following diagram illustrates how the utility functions integrate into the SAC agent's training flow:

```mermaid
sequenceDiagram
    participant Init as "SAC.__init__"
    participant Update as "SAC.update_parameters"
    participant Critic as "critic (QNetwork)"
    participant Target as "critic_target (QNetwork)"
    participant Utils as "utils.py"
    
    Note over Init,Utils: Initialization Phase
    Init->>Critic: Create QNetwork
    Init->>Target: Create QNetwork (copy architecture)
    Init->>Utils: hard_update(target, critic)
    Utils->>Target: θ_target ← θ_critic
    
    Note over Init,Utils: Training Loop (每 update)
    Update->>Critic: Compute Q-values, gradients
    Update->>Critic: optimizer.step() updates parameters
    
    alt updates % target_update_interval == 0
        Note over Update,Utils: Conditional Target Update
        Update->>Utils: soft_update(target, critic, tau)
        Utils->>Target: θ_target ← (1-τ)θ_target + τθ_critic
    end
    
    Note over Update,Target: Target used for next iteration
    Update->>Target: Compute stable Q-value targets
```

**Sources:** [sac.py:22-26](), [sac.py:52-104]()

### Usage Patterns

**Initialization Pattern:**
```python
# Create networks
self.critic = QNetwork(...)
self.critic_target = QNetwork(...)

# Synchronize target with source
hard_update(self.critic_target, self.critic)
```
[sac.py:22-26]()

**Training Loop Pattern:**
```python
# Update critic network
critic_optim.step()

# Conditionally update target network
if updates % self.target_update_interval == 0:
    soft_update(self.critic_target, self.critic, self.tau)
```
[sac.py:72-74](), [sac.py:101-102]()

**Sources:** [sac.py:22-26](), [sac.py:52-104]()

---

## Configuration Impact

The behavior of target network updates is controlled by command-line arguments that are passed to the SAC agent:

| Argument | Default | Effect on Utils |
|----------|---------|-----------------|
| `--tau` | 0.005 | Controls blending coefficient in `soft_update` |
| `--target_update_interval` | 1 | Controls frequency of target network updates |

**Configuration Scenarios:**

```mermaid
graph TD
    Config["Command-line Arguments"]
    
    Config -->|"--tau 0.005<br/>--target_update_interval 1"| V1["Standard SAC<br/>Frequent soft updates"]
    Config -->|"--tau 1.0<br/>--target_update_interval 1000"| V2["Hard Update Variant<br/>Periodic full copy"]
    
    V1 -->|"Every step"| SU1["soft_update called<br/>Small changes accumulated"]
    V2 -->|"Every 1000 steps"| SU2["soft_update acts as hard_update<br/>Large periodic changes"]
    
    SU1 --> R1["More stable<br/>Higher computational cost"]
    SU2 --> R2["Less stable<br/>Lower computational cost"]
```

For more information on how these configurations affect different SAC variants, see [SAC Variants](#8.2).

**Sources:** [sac.py:12-13](), [sac.py:17](), [sac.py:101-102]()

---

## Implementation Details

### Parameter Iteration

Both update functions iterate through paired parameters using Python's `zip` function:

```python
for target_param, param in zip(target.parameters(), source.parameters()):
    # Update operation
```

This pattern assumes:
- Both networks have identical architectures
- Parameters are returned in the same order
- All parameters should be updated (no selective updating)

**Sources:** [utils.py:23-24](), [utils.py:27-28]()

### In-Place Operations

Both functions use in-place tensor operations (`.data.copy_()`) to modify parameters directly without creating new tensors:

```python
target_param.data.copy_(new_value)
```

This approach:
- Avoids unnecessary memory allocation
- Preserves gradient computation graphs
- Operates efficiently on GPU tensors

**Sources:** [utils.py:24](), [utils.py:28]()

### No Return Values

Neither update function returns a value. They modify the target network's parameters in-place as a side effect.

**Sources:** [utils.py:22-28]()

---

## Summary

The utility functions provide essential low-level operations for the SAC algorithm:

- **`soft_update`**: Enables smooth target network updates for stable learning (most commonly used)
- **`hard_update`**: Provides initialization and periodic synchronization of target networks
- **`create_log_gaussian`**: Supports numerically stable probability computations
- **`logsumexp`**: Provides overflow-safe log-sum-exp operations

The target network update functions are invoked hundreds of thousands of times during a typical training run, making their efficiency and correctness critical to the SAC algorithm's performance. The choice between soft and hard update strategies significantly impacts training stability and computational cost.

**Sources:** [utils.py:1-29](), [sac.py:1-139]()

---

