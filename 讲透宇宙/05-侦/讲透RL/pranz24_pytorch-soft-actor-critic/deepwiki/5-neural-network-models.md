<!-- source: DeepWiki mcp.deepwiki.com · repo pranz24/pytorch-soft-actor-critic · page 5 Neural Network Models · fetched 2026-12-07 -->

# Neural Network Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.py](model.py)
- [sac.py](sac.py)

</details>



## Purpose and Scope

This page documents the neural network architectures defined in [model.py](). The implementation provides four distinct network types that serve as function approximators in the Soft Actor-Critic algorithm:

- **ValueNetwork**: State value function V(s) (legacy, not used in current SAC implementation)
- **QNetwork**: Dual Q-functions Q₁(s,a) and Q₂(s,a) for action-value estimation
- **GaussianPolicy**: Stochastic policy π(a|s) with entropy regularization
- **DeterministicPolicy**: Deterministic policy μ(s) with exploration noise

For details on how the SAC agent instantiates and updates these networks, see [SAC Agent](#4). For training loop integration, see [Main Training Loop](#3). For the update strategies (soft/hard target updates), see [Utility Functions](#7).

## Architecture Overview

All networks share a common design pattern: two hidden layers with ReLU activations and Xavier uniform weight initialization. They differ in their inputs, outputs, and specific architectural choices based on their role in the SAC algorithm.

**Network Type Hierarchy and Usage**

```mermaid
graph TB
    subgraph "model.py"
        VN["ValueNetwork<br/>(lines 17-31)<br/>Not used in current SAC"]
        QN["QNetwork<br/>(lines 34-61)<br/>Dual Q-functions"]
        GP["GaussianPolicy<br/>(lines 64-111)<br/>Stochastic policy"]
        DP["DeterministicPolicy<br/>(lines 114-152)<br/>Deterministic policy"]
    end
    
    subgraph "SAC Agent Instantiation (sac.py)"
        Critic["self.critic = QNetwork(...)<br/>(line 22)"]
        CriticTarget["self.critic_target = QNetwork(...)<br/>(line 25)"]
        PolicyG["self.policy = GaussianPolicy(...)<br/>(line 35)<br/>if policy_type == 'Gaussian'"]
        PolicyD["self.policy = DeterministicPolicy(...)<br/>(line 41)<br/>else"]
    end
    
    QN -.instantiated as.-> Critic
    QN -.instantiated as.-> CriticTarget
    GP -.instantiated as.-> PolicyG
    DP -.instantiated as.-> PolicyD
    
    Critic -->|"forward(state, action)"| Q1Q2["Returns: (Q1, Q2)"]
    PolicyG -->|"sample(state)"| GOut["Returns: (action, log_prob, mean)"]
    PolicyD -->|"sample(state)"| DOut["Returns: (action, 0, mean)"]
```

Sources: [model.py:1-153](), [sac.py:22-42]()

## Network Input/Output Specifications

| Network | Input Dimensions | Output Dimensions | Purpose |
|---------|-----------------|-------------------|---------|
| `ValueNetwork` | `num_inputs` (state dim) | 1 (scalar value) | State value V(s) estimation |
| `QNetwork` | `num_inputs + num_actions` | 2 scalars (Q₁, Q₂) | Action-value Q(s,a) estimation with dual networks |
| `GaussianPolicy` | `num_inputs` (state dim) | `num_actions` (mean, log_std) | Stochastic action distribution π(a\|s) |
| `DeterministicPolicy` | `num_inputs` (state dim) | `num_actions` (deterministic action) | Deterministic policy μ(s) |

Sources: [model.py:17-152]()

## Common Network Architecture Pattern

All networks follow a shared architectural template with minor variations:

```mermaid
graph LR
    Input["Input Layer<br/>(state or state-action)"]
    H1["Hidden Layer 1<br/>Linear + ReLU<br/>hidden_dim units"]
    H2["Hidden Layer 2<br/>Linear + ReLU<br/>hidden_dim units"]
    Output["Output Layer<br/>Linear (no activation)<br/>task-specific dim"]
    
    Input --> H1
    H1 --> H2
    H2 --> Output
    
    Init["weights_init_<br/>(lines 11-14)<br/>Xavier uniform initialization"]
    Init -.applies to.-> H1
    Init -.applies to.-> H2
    Init -.applies to.-> Output
```

The `hidden_dim` parameter (typically 256) controls network capacity and is passed as `args.hidden_size` during instantiation.

Sources: [model.py:11-14](), [model.py:21-30](), [model.py:38-48](), [model.py:68-72](), [model.py:117-120]()

## QNetwork: Dual Q-Function Architecture

The `QNetwork` class implements two independent Q-functions within a single `nn.Module` to reduce overestimation bias, a key component of SAC.

**Dual Q-Function Structure**

```mermaid
graph TB
    subgraph "QNetwork forward pass"
        StateAction["Input: torch.cat([state, action], dim=1)<br/>(line 51)"]
        
        subgraph "Q1 Network"
            L1["self.linear1<br/>(input+action → hidden)"]
            L2["self.linear2<br/>(hidden → hidden)"]
            L3["self.linear3<br/>(hidden → 1)"]
        end
        
        subgraph "Q2 Network"
            L4["self.linear4<br/>(input+action → hidden)"]
            L5["self.linear5<br/>(hidden → hidden)"]
            L6["self.linear6<br/>(hidden → 1)"]
        end
        
        StateAction --> L1
        StateAction --> L4
        L1 --> L2
        L2 --> L3
        L4 --> L5
        L5 --> L6
        
        L3 --> Q1["x1 (Q1 value)"]
        L6 --> Q2["x2 (Q2 value)"]
    end
    
    Q1 --> Return["return x1, x2<br/>(line 61)"]
    Q2 --> Return
```

**Key Implementation Details:**
- **Input concatenation**: State and action tensors are concatenated along dimension 1 [model.py:51]()
- **Independent networks**: Q1 uses `linear1-3`, Q2 uses `linear4-6` [model.py:38-46]()
- **ReLU activations**: Applied to both hidden layers [model.py:53-54, 57-58]()
- **No output activation**: Raw Q-value estimates for MSE loss computation

**Usage in SAC:**
```python
# Critic update (sac.py:67)
qf1, qf2 = self.critic(state_batch, action_batch)

# Target Q-value computation (sac.py:64)
qf1_next_target, qf2_next_target = self.critic_target(next_state_batch, next_state_action)
min_qf_next_target = torch.min(qf1_next_target, qf2_next_target)  # Take minimum to reduce bias
```

Sources: [model.py:34-61](), [sac.py:64-70]()

## GaussianPolicy: Stochastic Policy with Reparameterization

The `GaussianPolicy` implements a stochastic policy that outputs a Gaussian distribution over actions, enabling entropy-regularized exploration.

**Architecture and Sampling Flow**

```mermaid
graph TB
    State["Input: state tensor"]
    
    subgraph "forward method (lines 86-92)"
        L1["self.linear1 + ReLU"]
        L2["self.linear2 + ReLU"]
        Mean["self.mean_linear<br/>(outputs mean)"]
        LogStd["self.log_std_linear<br/>(outputs log_std)"]
        Clamp["torch.clamp(log_std,<br/>LOG_SIG_MIN, LOG_SIG_MAX)<br/>(line 91)"]
    end
    
    subgraph "sample method (lines 94-106)"
        Std["std = log_std.exp()"]
        Normal["normal = Normal(mean, std)<br/>(line 97)"]
        Rsample["x_t = normal.rsample()<br/>reparameterization trick<br/>(line 98)"]
        Tanh["y_t = torch.tanh(x_t)<br/>(line 99)"]
        Scale["action = y_t * action_scale + action_bias<br/>(line 100)"]
        LogProb["Compute log_prob with<br/>change-of-variables correction<br/>(lines 101-104)"]
    end
    
    State --> L1
    L1 --> L2
    L2 --> Mean
    L2 --> LogStd
    LogStd --> Clamp
    
    Mean --> Std
    Clamp --> Std
    Std --> Normal
    Normal --> Rsample
    Rsample --> Tanh
    Tanh --> Scale
    Rsample --> LogProb
    Tanh --> LogProb
    
    Scale --> Output["Returns:<br/>(action, log_prob, mean)"]
    LogProb --> Output
```

**Critical Implementation Details:**

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| **Log std clamping** | Prevents numerical instability by bounding variance | [model.py:91]() `torch.clamp(log_std, min=-20, max=2)` |
| **Reparameterization trick** | `rsample()` enables gradient flow through sampling | [model.py:98]() `x_t = normal.rsample()` |
| **Tanh squashing** | Bounds actions to finite range before rescaling | [model.py:99]() `y_t = torch.tanh(x_t)` |
| **Action rescaling** | Maps from [-1, 1] to environment's action bounds | [model.py:100]() using `action_scale` and `action_bias` |
| **Log probability correction** | Accounts for tanh transformation in entropy computation | [model.py:103]() `log_prob -= torch.log(action_scale * (1 - y_t.pow(2)) + epsilon)` |

**Action Space Rescaling:**

The policy learns in a normalized [-1, 1] action space and rescales to the environment's bounds:

```python
# Computed in __init__ (lines 81-84)
action_scale = (action_space.high - action_space.low) / 2.0
action_bias = (action_space.high + action_space.low) / 2.0

# Applied in sample (line 100)
action = tanh(x_t) * action_scale + action_bias
```

Sources: [model.py:64-111](), [sac.py:35-36, 47-49, 63, 76]()

## DeterministicPolicy: Exploration via Action Noise

The `DeterministicPolicy` provides a deterministic mapping from states to actions, adding Gaussian noise for exploration. This policy type is used when `--policy Deterministic` is specified.

**Architecture and Sampling**

```mermaid
graph TB
    State["Input: state tensor"]
    
    subgraph "forward method (lines 135-139)"
        L1["self.linear1 + ReLU"]
        L2["self.linear2 + ReLU"]
        MeanLayer["self.mean layer"]
        Tanh["torch.tanh(...)"]
        Rescale["* action_scale + action_bias<br/>(line 138)"]
    end
    
    subgraph "sample method (lines 141-146)"
        Forward["mean = self.forward(state)<br/>(line 142)"]
        Noise["noise = self.noise.normal_(0, 0.1)<br/>(line 143)"]
        Clip["noise.clamp(-0.25, 0.25)<br/>(line 144)"]
        Add["action = mean + noise<br/>(line 145)"]
    end
    
    State --> L1
    L1 --> L2
    L2 --> MeanLayer
    MeanLayer --> Tanh
    Tanh --> Rescale
    
    Rescale --> Forward
    Forward --> Add
    Noise --> Clip
    Clip --> Add
    
    Add --> Output["Returns:<br/>(action, 0, mean)<br/>log_prob is 0 for deterministic<br/>(line 146)"]
```

**Key Differences from GaussianPolicy:**

| Aspect | GaussianPolicy | DeterministicPolicy |
|--------|----------------|---------------------|
| **Exploration** | Inherent via stochastic sampling | External via added noise |
| **Entropy term** | Non-zero, used in loss | Zero (α = 0 in SAC) [sac.py:39]() |
| **Output distribution** | Gaussian with learned std | Deterministic + clipped noise |
| **Log probability** | Computed with change-of-variables | Returns `torch.tensor(0.)` [model.py:146]() |
| **Noise generation** | Reparameterized sampling | `self.noise.normal_(0., std=0.1)` [model.py:143]() |
| **Noise bounds** | Controlled by learned std | Hard clipped to [-0.25, 0.25] [model.py:144]() |

**Noise Mechanism:**
- Noise tensor initialized in `__init__`: `self.noise = torch.Tensor(num_actions)` [model.py:121]()
- Sampling generates noise in-place: `noise.normal_(0., std=0.1)` [model.py:143]()
- Clipping prevents extreme exploration: `noise.clamp(-0.25, 0.25)` [model.py:144]()

Sources: [model.py:114-152](), [sac.py:38-42]()

## Weight Initialization Strategy

All networks apply the `weights_init_` function during construction via `self.apply(weights_init_)`.

**Initialization Function**

```python
# model.py:11-14
def weights_init_(m):
    if isinstance(m, nn.Linear):
        torch.nn.init.xavier_uniform_(m.weight, gain=1)
        torch.nn.init.constant_(m.bias, 0)
```

**Application in Each Network:**

```mermaid
graph LR
    subgraph "Network Construction"
        VN["ValueNetwork.__init__"]
        QN["QNetwork.__init__"]
        GP["GaussianPolicy.__init__"]
        DP["DeterministicPolicy.__init__"]
    end
    
    subgraph "Weight Initialization"
        Apply["self.apply(weights_init_)"]
        Xavier["Xavier uniform for weights<br/>gain=1"]
        Zero["Constant 0 for biases"]
    end
    
    VN --> Apply
    QN --> Apply
    GP --> Apply
    DP --> Apply
    
    Apply --> Xavier
    Apply --> Zero
```

**Rationale:**
- **Xavier uniform initialization**: Maintains variance of activations across layers, preventing vanishing/exploding gradients
- **Zero bias initialization**: Standard practice, allows network to learn bias values from data
- **Gain of 1**: Appropriate for ReLU activations (though gain=√2 is sometimes used for ReLU)

Applied at lines: [model.py:25]() (ValueNetwork), [model.py:48]() (QNetwork), [model.py:74]() (GaussianPolicy), [model.py:123]() (DeterministicPolicy)

Sources: [model.py:11-14](), [model.py:25](), [model.py:48](), [model.py:74](), [model.py:123]()

## Network Device Management

Both policy network types override the `to(device)` method to ensure action rescaling parameters are moved to the correct device (CPU/CUDA).

**Device Transfer for GaussianPolicy**

```python
# model.py:108-111
def to(self, device):
    self.action_scale = self.action_scale.to(device)
    self.action_bias = self.action_bias.to(device)
    return super(GaussianPolicy, self).to(device)
```

**Device Transfer for DeterministicPolicy**

```python
# model.py:148-152
def to(self, device):
    self.action_scale = self.action_scale.to(device)
    self.action_bias = self.action_bias.to(device)
    self.noise = self.noise.to(device)
    return super(DeterministicPolicy, self).to(device)
```

**Why This Is Necessary:**
- `action_scale` and `action_bias` are created as regular `torch.Tensor` or `torch.FloatTensor` objects, not `nn.Parameter`
- They are not automatically moved by PyTorch when `.to(device)` is called on the module
- The noise tensor in `DeterministicPolicy` also requires explicit device transfer
- SAC agent calls `.to(device=self.device)` after instantiation [sac.py:22, 25, 35, 41]()

Sources: [model.py:108-111](), [model.py:148-152](), [sac.py:20-42]()

## Constants and Numerical Stability

Several module-level constants ensure numerical stability during training:

| Constant | Value | Purpose | Usage |
|----------|-------|---------|-------|
| `LOG_SIG_MAX` | 2 | Upper bound for log standard deviation | Prevents extreme variance in GaussianPolicy [model.py:91]() |
| `LOG_SIG_MIN` | -20 | Lower bound for log standard deviation | Prevents numerical underflow in GaussianPolicy [model.py:91]() |
| `epsilon` | 1e-6 | Small constant for numerical stability | Added to log probability correction to avoid log(0) [model.py:103]() |

**Log Standard Deviation Bounds:**
- `exp(LOG_SIG_MIN) = exp(-20) ≈ 2e-9`: Minimum standard deviation
- `exp(LOG_SIG_MAX) = exp(2) ≈ 7.4`: Maximum standard deviation
- Range chosen to prevent both near-deterministic policies and excessively random exploration

**Epsilon in Change-of-Variables:**
```python
# model.py:103
log_prob -= torch.log(self.action_scale * (1 - y_t.pow(2)) + epsilon)
```
The `epsilon` term prevents `log(0)` when `tanh(x_t)` approaches ±1.

Sources: [model.py:6-8](), [model.py:91](), [model.py:103]()

## Integration with SAC Agent

The following diagram shows how the SAC agent instantiates and uses these network models during training:

```mermaid
graph TB
    subgraph "SAC.__init__ (sac.py:10-42)"
        Args["Input: num_inputs, action_space, args"]
        
        CreateCritic["self.critic = QNetwork(<br/>num_inputs, action_dim, hidden_size)<br/>.to(device)<br/>(line 22)"]
        CreateTarget["self.critic_target = QNetwork(...)<br/>.to(device)<br/>(line 25)"]
        HardUpdate["hard_update(self.critic_target, self.critic)<br/>(line 26)"]
        
        PolicyBranch{"args.policy ==<br/>'Gaussian'?"}
        CreateGP["self.policy = GaussianPolicy(...)<br/>.to(device)<br/>(line 35)"]
        CreateDP["self.policy = DeterministicPolicy(...)<br/>.to(device)<br/>(line 41)"]
    end
    
    subgraph "Training Usage"
        SelectAction["select_action(state)<br/>→ policy.sample(state)<br/>(lines 44-50)"]
        UpdateParams["update_parameters(memory, batch_size)<br/>(lines 52-104)"]
        
        CriticForward["critic.forward(state, action)<br/>→ (Q1, Q2)<br/>(line 67)"]
        TargetForward["critic_target.forward(...)<br/>→ (Q1_target, Q2_target)<br/>(line 64)"]
        PolicySample["policy.sample(state)<br/>→ (action, log_prob, mean)<br/>(lines 63, 76)"]
    end
    
    Args --> CreateCritic
    Args --> CreateTarget
    CreateCritic --> HardUpdate
    CreateTarget --> HardUpdate
    
    Args --> PolicyBranch
    PolicyBranch -->|Yes| CreateGP
    PolicyBranch -->|No| CreateDP
    
    CreateCritic --> CriticForward
    CreateTarget --> TargetForward
    CreateGP --> PolicySample
    CreateDP --> PolicySample
    
    SelectAction --> PolicySample
    UpdateParams --> CriticForward
    UpdateParams --> TargetForward
    UpdateParams --> PolicySample
```

**Key Instantiation Parameters:**
- `num_inputs`: State dimension from environment
- `action_space.shape[0]`: Action dimension from environment
- `args.hidden_size`: Hidden layer dimension (default 256)
- `action_space`: OpenAI Gym action space object for rescaling bounds

**Network Roles:**
- `self.critic`: Primary Q-network, updated every training step
- `self.critic_target`: Target Q-network, soft-updated periodically for stability
- `self.policy`: Either Gaussian (stochastic) or Deterministic, selected via `args.policy`

Sources: [sac.py:10-42](), [sac.py:44-50](), [sac.py:52-104]()

## Summary

The four network architectures in `model.py` provide the function approximation foundation for the SAC algorithm:

1. **QNetwork**: Dual Q-functions reduce overestimation bias, implemented as parallel networks in a single module
2. **GaussianPolicy**: Stochastic policy with reparameterization trick enables gradient-based entropy maximization
3. **DeterministicPolicy**: Deterministic policy with exploration noise, similar to DDPG/TD3 approaches
4. **ValueNetwork**: Legacy implementation, not used in modern SAC (which uses Q-functions directly)

All networks share a consistent 2-hidden-layer architecture with Xavier initialization, making the codebase modular and maintainable. The policy networks handle action space rescaling automatically, allowing the learning algorithm to operate in normalized action spaces.

For detailed explanations of value/Q-network usage, see [Value and Q-Networks](#5.1). For policy network internals, see [Policy Networks](#5.2). For initialization details, see [Weight Initialization](#5.3).

Sources: [model.py:1-153](), [sac.py:1-139]()

---

