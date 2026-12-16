<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page Value Networks · fetched 2026-12-07 -->

# Value Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/networks/common.py](deep_rl_zoo/networks/common.py)
- [deep_rl_zoo/networks/curiosity.py](deep_rl_zoo/networks/curiosity.py)
- [deep_rl_zoo/networks/policy.py](deep_rl_zoo/networks/policy.py)

</details>



## Purpose and Scope

This document describes the value network architectures implemented in [deep_rl_zoo/networks/value.py]() for value-based reinforcement learning algorithms. Value networks estimate action-value functions Q(s,a) or state-value functions V(s) used by Q-learning algorithms such as DQN, R2D2, and distributional methods.

For policy network architectures used by actor-critic methods, see [Policy Networks](#2.2.1). For intrinsic motivation networks, see [Curiosity Networks](#2.2.3). For the algorithms that use these networks, see [Value-Based Algorithms](#3).

**Sources:** High-level system diagrams, [deep_rl_zoo/networks/common.py:1-166]()

## Overview

Value networks serve as function approximators for Q-learning algorithms. Unlike policy networks that output action probabilities, value networks output estimates of expected cumulative reward:

| Network Type | Output | Used By |
|--------------|--------|---------|
| Q-Network | Q(s,a) for each action a | DQN, Double DQN, Prioritized DQN |
| Recurrent Q-Network | Q(s,a) with hidden state | DRQN, R2D2 |
| Distributional Q-Network | Distribution over returns Z(s,a) | C51, QR-DQN, IQN |
| Multi-Policy Q-Network | Multiple Q-functions | NGU, Agent57 |

All value-based algorithms in the repository use a target network mechanism for stability, where a slowly-updated copy of the network provides bootstrapped targets during learning.

**Sources:** High-level system diagrams, Diagram 4 (Network Architecture Hierarchy)

## Network Architecture Hierarchy

```mermaid
graph TB
    subgraph "Common Components"
        NatureCNN["NatureCnnBackboneNet<br/>(common.py)"]
        NoisyLinear["NoisyLinear<br/>(common.py)"]
        Utils["calc_conv2d_output<br/>initialize_weights"]
    end
    
    subgraph "Basic Value Networks"
        DqnMLP["DqnMlpNet<br/>Input: state vector<br/>Output: Q-values [action_dim]"]
        DqnCNN["DqnConvNet<br/>Input: image state<br/>Output: Q-values [action_dim]"]
    end
    
    subgraph "Recurrent Value Networks"
        DRQN["DrqnConvNet<br/>+ LSTM for partial observability<br/>Maintains hidden state"]
        R2D2["R2d2DqnConvNet<br/>+ LSTM with burn-in<br/>+ Sequence handling"]
    end
    
    subgraph "Distributional Value Networks"
        C51["C51DqnNet<br/>Output: Categorical dist<br/>Fixed support atoms"]
        QRDQN["QRDqnNet<br/>Output: Quantile values<br/>Fixed quantile locations"]
        IQN["IqnNet<br/>Output: Implicit quantiles<br/>Continuous sampling"]
    end
    
    subgraph "Multi-Policy Networks"
        NGU["NguDqnConvNet<br/>+ LSTM + multi-policy<br/>+ Intrinsic reward handling"]
        Agent57["Agent57Conv2dNet<br/>Separate ext/int Q-networks<br/>Policy family support"]
    end
    
    NatureCNN --> DqnCNN
    NatureCNN --> DRQN
    NatureCNN --> R2D2
    NatureCNN --> C51
    NatureCNN --> QRDQN
    NatureCNN --> IQN
    NatureCNN --> NGU
    NatureCNN --> Agent57
    
    NoisyLinear -.->|"Used for exploration"| C51
    NoisyLinear -.->|"Used for exploration"| QRDQN
    NoisyLinear -.->|"Used for exploration"| IQN
```

**Diagram: Value Network Type Hierarchy and Shared Components**

**Sources:** Diagram 4 (Network Architecture Hierarchy), [deep_rl_zoo/networks/common.py:45-72]()

## Basic Q-Networks

Basic Q-networks map states to Q-values for each action using either fully-connected or convolutional architectures.

### DqnMlpNet Architecture

For vector-based state spaces (classic control environments):

```mermaid
graph LR
    Input["State Vector<br/>[batch, state_dim]"]
    
    subgraph "Feature Extraction"
        FC1["Linear(state_dim, 128)"]
        ReLU1["ReLU"]
        FC2["Linear(128, 128)"]
        ReLU2["ReLU"]
    end
    
    subgraph "Q-Value Head"
        QHead["Linear(128, action_dim)"]
    end
    
    Output["Q-Values<br/>[batch, action_dim]"]
    
    Input --> FC1 --> ReLU1 --> FC2 --> ReLU2 --> QHead --> Output
```

**Diagram: DqnMlpNet Forward Pass Structure**

**Key characteristics:**
- Simple feed-forward architecture with 2-3 hidden layers
- ReLU activations between layers
- Final layer outputs raw Q-values (no activation)
- Used by DQN, Double DQN on CartPole, LunarLander

**Sources:** Diagram 4, [deep_rl_zoo/networks/common.py:34-43]()

### DqnConvNet Architecture

For image-based state spaces (Atari games):

```mermaid
graph TB
    Input["Image State<br/>[batch, C, H, W]<br/>C=4 stacked frames"]
    Normalize["Normalize: x/255.0"]
    
    subgraph "NatureCnnBackboneNet"
        Conv1["Conv2d(C, 32, 8x8, stride=4)"]
        ReLU1["ReLU"]
        Conv2["Conv2d(32, 64, 4x4, stride=2)"]
        ReLU2["ReLU"]
        Conv3["Conv2d(64, 64, 3x3, stride=1)"]
        ReLU3["ReLU"]
        Flatten["Flatten"]
    end
    
    subgraph "Q-Value Head"
        FC1["Linear(3136, 512)"]
        ReLU4["ReLU"]
        QHead["Linear(512, action_dim)"]
    end
    
    Output["Q-Values<br/>[batch, action_dim]"]
    
    Input --> Normalize --> Conv1 --> ReLU1 --> Conv2 --> ReLU2
    Conv2 --> Conv3 --> ReLU3 --> Flatten --> FC1 --> ReLU4 --> QHead --> Output
```

**Diagram: DqnConvNet Architecture Using Nature CNN Backbone**

**Key characteristics:**
- Uses `NatureCnnBackboneNet` from [deep_rl_zoo/networks/common.py:45-72]() for feature extraction
- Processes 84x84 grayscale images (typically 4 stacked frames)
- Conv layers progressively reduce spatial dimensions
- Fully-connected head maps features to Q-values
- Weight initialization using Kaiming uniform

**Sources:** [deep_rl_zoo/networks/common.py:45-72](), Diagram 4

## Recurrent Q-Networks

Recurrent architectures use LSTM layers to maintain temporal context, enabling learning in partially observable environments.

### DrqnConvNet Architecture

```mermaid
graph TB
    State_t["State s_t<br/>[batch, C, H, W]"]
    Hidden_tm1["Hidden State h_{t-1}<br/>[num_layers, batch, hidden_dim]"]
    
    subgraph "Convolutional Feature Extraction"
        CNN["NatureCnnBackboneNet<br/>Conv layers"]
        Features["Features<br/>[batch, 3136]"]
    end
    
    subgraph "Recurrent Core"
        LSTM["LSTM(3136, hidden_size)"]
        Hidden_t["Hidden State h_t"]
    end
    
    subgraph "Q-Value Head"
        QNet["Linear layers"]
        QValues["Q-Values<br/>[batch, action_dim]"]
    end
    
    State_t --> CNN --> Features
    Features --> LSTM
    Hidden_tm1 --> LSTM
    LSTM --> Hidden_t
    LSTM --> QNet --> QValues
```

**Diagram: DRQN Architecture with Recurrent Processing**

**Key characteristics:**
- Maintains LSTM hidden state across time steps
- Resets hidden state at episode boundaries
- Handles sequences of variable length
- Used for partially observable Markov decision processes (POMDPs)

**Sources:** Diagram 4, [deep_rl_zoo/networks/common.py:45-72]()

### R2d2DqnConvNet Architecture

R2D2 extends DRQN with additional features for distributed training:

| Feature | DRQN | R2D2 |
|---------|------|------|
| LSTM | ✓ | ✓ |
| Burn-in mechanism | ✗ | ✓ |
| Stored sequences | Single transitions | Full sequences |
| Prioritized replay | ✗ | ✓ |
| Distributed actors | ✗ | ✓ |
| Value function rescaling | ✗ | ✓ |

**Burn-in mechanism:** R2D2 stores sequences with extra "burn-in" steps at the beginning. During training, the first K steps are used to warm up the LSTM hidden state without contributing to the loss, improving learning stability.

**Sequence storage:** Unlike DRQN which stores individual transitions, R2D2 stores complete sequences with their initial hidden states, enabling more accurate recurrent updates.

**Sources:** Diagram 3 (Distributed Actor-Learner Architecture), Diagram 6 (Algorithm Comparison Matrix)

## Distributional Q-Networks

Distributional methods model the full distribution of returns rather than just the expected value, providing richer learning signals.

### C51DqnNet Architecture

C51 represents the return distribution as a categorical distribution over fixed support atoms:

```mermaid
graph TB
    Input["State s<br/>[batch, state_shape]"]
    
    subgraph "Feature Extraction"
        Backbone["NatureCnnBackboneNet<br/>or MLP layers"]
        Features["Features [batch, feat_dim]"]
    end
    
    subgraph "Distributional Head"
        DistHead["Linear(feat_dim, action_dim × num_atoms)"]
        Reshape["Reshape to<br/>[batch, action_dim, num_atoms]"]
        Softmax["Softmax over atoms"]
    end
    
    Output["Distribution Z(s,a)<br/>[batch, action_dim, num_atoms]<br/>Probabilities over atoms"]
    
    Input --> Backbone --> Features --> DistHead --> Reshape --> Softmax --> Output
    
    Support["Support: z = [V_min, V_max]<br/>num_atoms equally-spaced values<br/>Typically: V_min=-10, V_max=10, atoms=51"]
```

**Diagram: C51 Categorical Distribution Network**

**Key characteristics:**
- Fixed support: `z_i = V_min + i * (V_max - V_min) / (num_atoms - 1)` for i=0,...,50
- Outputs probability distribution p(z|s,a) for each action
- Loss function: cross-entropy between projected target distribution and predicted distribution
- Projection step required during Bellman update to map rewards onto support

**Sources:** Diagram 4, Section 3.3.1 reference

### QRDqnNet Architecture

Quantile Regression DQN models the distribution using fixed quantile fractions:

```mermaid
graph TB
    Input["State s"]
    
    subgraph "Feature Network"
        CNN["CNN/MLP<br/>Feature extraction"]
        Features["Features [batch, feat_dim]"]
    end
    
    subgraph "Quantile Head"
        QHead["Linear(feat_dim, action_dim × num_quantiles)"]
        Reshape["Reshape<br/>[batch, action_dim, num_quantiles]"]
    end
    
    Output["Quantile Values θ_τ(s,a)<br/>[batch, action_dim, N]"]
    
    QuantileLocs["Quantile Locations τ<br/>Fixed: τ_i = (i+0.5)/N<br/>Typically: N=200"]
    
    Input --> CNN --> Features --> QHead --> Reshape --> Output
    QuantileLocs -.->|"Fixed locations"| Output
```

**Diagram: QR-DQN Quantile Regression Network**

**Comparison with C51:**

| Aspect | C51 | QR-DQN |
|--------|-----|--------|
| Support | Fixed atoms z_i | Learned quantile values θ_τ |
| Locations | Fixed probabilities | Fixed quantile fractions τ_i |
| Output | Probabilities p_i | Quantile values θ_i |
| Loss | Cross-entropy | Quantile Huber loss |

**Sources:** Diagram 4, Diagram 6 (Algorithm Comparison Matrix)

### IqnNet Architecture

Implicit Quantile Networks extend QR-DQN by sampling quantile fractions continuously:

```mermaid
graph TB
    Input["State s<br/>[batch, state_shape]"]
    Tau["Sampled τ ~ U(0,1)<br/>[batch, num_samples]"]
    
    subgraph "State Embedding"
        StateNet["CNN/MLP<br/>State features"]
        StateEmbed["φ(s)<br/>[batch, embed_dim]"]
    end
    
    subgraph "Quantile Embedding"
        CosEmbed["Cosine Embedding<br/>cos(π·i·τ) for i=1..64"]
        TauNet["Linear(64, embed_dim)"]
        TauEmbed["ψ(τ)<br/>[batch, num_samples, embed_dim]"]
    end
    
    subgraph "Merge and Output"
        Multiply["Element-wise multiply<br/>φ(s) ⊙ ψ(τ)"]
        QHead["Linear(embed_dim, action_dim)"]
    end
    
    Output["Z_τ(s,a)<br/>[batch, num_samples, action_dim]<br/>Quantile values at sampled τ"]
    
    Input --> StateNet --> StateEmbed
    Tau --> CosEmbed --> TauNet --> TauEmbed
    StateEmbed --> Multiply
    TauEmbed --> Multiply
    Multiply --> QHead --> Output
```

**Diagram: IQN Architecture with Continuous Quantile Sampling**

**Key innovations:**
- **Continuous τ sampling:** Can evaluate distribution at any quantile fraction
- **Cosine embedding:** Encodes τ using `Σ cos(π·i·τ)` for i=1 to 64
- **Element-wise multiplication:** Combines state and quantile embeddings
- **Risk-sensitive policies:** Can compute CVaR or other risk measures by sampling specific τ ranges

**Sources:** Diagram 4, Section 3.3.3 reference

## Multi-Policy and Advanced Networks

### NguDqnConvNet Architecture

NGU (Never Give Up) uses a Q-network that supports multiple policies and intrinsic rewards:

```mermaid
graph TB
    State["State s<br/>[T, B, C, H, W]"]
    Hidden["LSTM Hidden h_{t-1}"]
    PolicyIdx["Policy Index β_j<br/>j ∈ {0,...,N-1}"]
    
    subgraph "Feature Extraction"
        CNN["NatureCnnBackboneNet"]
        Features["Features"]
    end
    
    subgraph "Recurrent Core"
        LSTM["LSTM Layer<br/>Maintains temporal context"]
        HiddenOut["Updated hidden state"]
    end
    
    subgraph "Multi-Policy Q-Head"
        PolicyEmbed["Policy embedding<br/>β_j → one-hot → linear"]
        Concat["Concatenate<br/>LSTM output + policy embedding"]
        QNet["Q-value network"]
    end
    
    Output["Q_β(s,a)<br/>[T, B, action_dim]<br/>Q-values for policy β_j"]
    
    State --> CNN --> Features --> LSTM
    Hidden --> LSTM --> HiddenOut
    LSTM --> Concat
    PolicyIdx --> PolicyEmbed --> Concat
    Concat --> QNet --> Output
```

**Diagram: NGU Multi-Policy Q-Network Architecture**

**Key characteristics:**
- **Policy family:** N different policies (typically N=32) with different intrinsic reward scales
- **LSTM for memory:** Handles episodic and lifelong novelty
- **Policy conditioning:** Q-network conditioned on policy index β_j
- **Dual reward handling:** Combines extrinsic and intrinsic rewards with policy-specific weighting

**Sources:** Diagram 4, Section 5.3 reference

### Agent57Conv2dNet Architecture

Agent57 extends NGU with separate Q-networks for extrinsic and intrinsic rewards:

```mermaid
graph TB
    State["State s"]
    PolicyParams["Policy Parameters<br/>(β_j, γ_j)"]
    
    subgraph "Shared CNN Backbone"
        CNN["NatureCnnBackboneNet"]
        SharedFeatures["Shared features"]
    end
    
    subgraph "Extrinsic Q-Network"
        LSTM_ext["LSTM for extrinsic"]
        Q_ext["Q_ext(s,a)<br/>Extrinsic Q-values"]
    end
    
    subgraph "Intrinsic Q-Network"
        LSTM_int["LSTM for intrinsic"]
        Q_int["Q_int(s,a)<br/>Intrinsic Q-values"]
    end
    
    subgraph "Adaptive Combination"
        Transform["Transformed Bellman:<br/>h(Q_ext + β·h^(-1)(Q_int))"]
        Combined["Combined Q-values"]
    end
    
    State --> CNN --> SharedFeatures
    SharedFeatures --> LSTM_ext --> Q_ext
    SharedFeatures --> LSTM_int --> Q_int
    Q_ext --> Transform
    Q_int --> Transform
    PolicyParams --> Transform
    Transform --> Combined
```

**Diagram: Agent57 Dual Q-Network Architecture with Transformed Bellman Operator**

**Key differences from NGU:**

| Feature | NGU | Agent57 |
|---------|-----|---------|
| Q-networks | Single Q(s,a) | Separate Q_ext and Q_int |
| Reward combination | Linear sum | Transformed Bellman |
| Policy selection | Random | UCB meta-controller |
| Discount factor γ | Fixed per policy | Adaptive per policy |

**Transformed Bellman operator:** Agent57 uses `h(Q_ext + β·h^(-1)(Q_int))` where h(x) is a value transformation (e.g., signed square root) that improves learning stability with varying reward scales.

**Sources:** Diagram 4, Section 5.4 reference

## Common Components

### NatureCnnBackboneNet

The standard convolutional backbone used across most image-based value networks:

```python
# From deep_rl_zoo/networks/common.py:45-72
class NatureCnnBackboneNet(nn.Module):
    """DQN Nature paper conv2d layers backbone"""
    
    def __init__(self, state_dim: tuple):
        # Computes output dimensions after convolutions
        c, h, w = state_dim
        h, w = calc_conv2d_output((h, w), 8, 4)  # After conv1
        h, w = calc_conv2d_output((h, w), 4, 2)  # After conv2
        h, w = calc_conv2d_output((h, w), 3, 1)  # After conv3
        
        self.out_features = 64 * h * w  # Typically 3136 for 84x84 input
        
        self.net = nn.Sequential(
            nn.Conv2d(c, 32, kernel_size=8, stride=4),  # 84x84 -> 20x20
            nn.ReLU(),
            nn.Conv2d(32, 64, kernel_size=4, stride=2), # 20x20 -> 9x9
            nn.ReLU(),
            nn.Conv2d(64, 64, kernel_size=3, stride=1), # 9x9 -> 7x7
            nn.ReLU(),
            nn.Flatten(),  # Output: [batch, 64*7*7] = [batch, 3136]
        )
```

**Design rationale:**
- **Progressive downsampling:** Large strides in early layers efficiently reduce spatial dimensions
- **Channel expansion:** 32 → 64 → 64 increases representational capacity
- **Fixed architecture:** Same CNN used across DQN, C51, R2D2, etc. for consistency
- **Output size:** 3136-dimensional feature vector for 84x84 input (4-frame stack)

**Sources:** [deep_rl_zoo/networks/common.py:45-72]()

### NoisyLinear Layers

Noisy networks add learned parametric noise to weights for exploration:

```python
# From deep_rl_zoo/networks/common.py:117-166
class NoisyLinear(nn.Module):
    """Factorized NoisyLinear layer with bias"""
    
    def __init__(self, in_features, out_features, std_init=0.5):
        # Weight = μ + σ ⊙ ε
        self.weight_mu = nn.Parameter(torch.empty(out_features, in_features))
        self.weight_sigma = nn.Parameter(torch.empty(out_features, in_features))
        self.register_buffer('weight_epsilon', torch.empty(out_features, in_features))
        
    def forward(self, x):
        if self.training:
            weight = self.weight_mu + self.weight_sigma.mul(self.weight_epsilon)
            bias = self.bias_mu + self.bias_sigma.mul(self.bias_epsilon)
        else:
            weight = self.weight_mu  # No noise during evaluation
            bias = self.bias_mu
        return F.linear(x, weight, bias)
```

**Usage in value networks:**
- Replaces standard `nn.Linear` layers in Q-value heads
- Used by Rainbow, IQN for state-dependent exploration
- Noise is resampled after each gradient update via `reset_noise()`
- Eliminates need for ε-greedy exploration

**Sources:** [deep_rl_zoo/networks/common.py:117-166]()

## Network Input and Output Patterns

### Standard Q-Network Interface

All value networks follow a consistent input/output pattern:

| Network Type | Input Shape | Output Shape | Output Meaning |
|--------------|-------------|--------------|----------------|
| DqnMlpNet | `[batch, state_dim]` | `[batch, action_dim]` | Q-values |
| DqnConvNet | `[batch, C, H, W]` | `[batch, action_dim]` | Q-values |
| DrqnConvNet | `[batch, C, H, W]` + hidden | `[batch, action_dim]` + hidden | Q-values + LSTM state |
| R2d2DqnConvNet | `[T, B, C, H, W]` + hidden | `[T, B, action_dim]` + hidden | Sequence Q-values |
| C51DqnNet | `[batch, state_shape]` | `[batch, action_dim, num_atoms]` | Distribution probabilities |
| QRDqnNet | `[batch, state_shape]` | `[batch, action_dim, N]` | Quantile values |
| IqnNet | `[batch, state_shape]` + τ | `[batch, K, action_dim]` | Sampled quantiles |

**Convention notes:**
- `T` = time/sequence length, `B` = batch size
- States are normalized to [0, 1] for CNN inputs: `x.float() / 255.0`
- No activation on final layer output (raw Q-values or distribution parameters)
- Hidden states for recurrent networks are tuples: `(h, c)` for LSTM

**Sources:** Diagram 4, [deep_rl_zoo/networks/common.py:1-166]()

## Comparison with Policy Networks

Value networks and policy networks serve different purposes in RL:

| Aspect | Value Networks | Policy Networks (Critics) |
|--------|----------------|---------------------------|
| **Purpose** | Estimate Q(s,a) for Q-learning | Estimate V(s) for policy gradient |
| **Output** | Q-value per action | Single value (state-value) |
| **Output dim** | `[batch, action_dim]` | `[batch, 1]` |
| **Used by** | DQN, R2D2, C51, IQN, etc. | A2C, PPO, IMPALA, SAC |
| **Target network** | Yes (slow-updated copy) | No (bootstrapping from same network) |
| **Exploration** | ε-greedy or noisy networks | Stochastic policy sampling |
| **Off-policy** | Yes (uses replay buffer) | Varies (PPO on-policy, SAC off-policy) |

**Note on terminology:** "Critic" in actor-critic methods estimates V(s), not Q(s,a). These are implemented in [deep_rl_zoo/networks/policy.py]() (e.g., `CriticMlpNet`, `CriticConvNet`). This page covers Q-networks for value-based methods.

**Sources:** [deep_rl_zoo/networks/policy.py:87-104](), Diagram 4, Diagram 6

## Network Initialization and Training

### Weight Initialization

Value networks use different initialization strategies depending on architecture:

```python
# Standard Kaiming initialization for DQN variants
# From deep_rl_zoo/networks/common.py:34-43
def initialize_weights(net: nn.Module):
    for module in net.modules():
        if isinstance(module, (nn.Conv2d, nn.Linear)):
            nn.init.kaiming_uniform_(module.weight, nonlinearity='relu')
            if module.bias is not None:
                nn.init.zeros_(module.bias)

# Orthogonal initialization for distributional/exploration methods
# Used in C51, QR-DQN, IQN, RND-based networks
for layer in network.modules():
    if isinstance(layer, (nn.Conv2d, nn.Linear)):
        nn.init.orthogonal_(layer.weight, gain=np.sqrt(2))
        layer.bias.data.zero_()
```

**Initialization strategy by algorithm:**
- **DQN family:** Kaiming uniform (default for ReLU networks)
- **Distributional RL:** Orthogonal initialization with gain
- **R2D2, NGU, Agent57:** Orthogonal for stable recurrent training
- **NoisyLinear:** Specialized initialization for μ and σ parameters

**Sources:** [deep_rl_zoo/networks/common.py:34-43](), [deep_rl_zoo/networks/policy.py:713-724]()

### Target Network Updates

All value-based methods maintain a target network θ^- for computing TD targets:

```python
# Periodic hard update (DQN)
if step % target_update_period == 0:
    target_network.load_state_dict(online_network.state_dict())

# Soft update with Polyak averaging (not commonly used in discrete action spaces)
for target_param, online_param in zip(target_network.parameters(), online_network.parameters()):
    target_param.data.copy_(tau * online_param.data + (1 - tau) * target_param.data)
```

**Update frequencies by algorithm:**
- **DQN, C51, QR-DQN:** Every 8,000-10,000 steps (hard update)
- **R2D2:** Every 2,500 learner updates
- **Agent57:** Every 400 learner updates (faster for exploration)

**Sources:** Diagram 5 (Data Flow Through Training System), Section 3.1 reference

## Usage Examples

### Creating a Basic DQN Network

```python
import torch.nn as nn
from deep_rl_zoo.networks.value import DqnConvNet

# For Atari (84x84 grayscale, 4-frame stack)
state_dim = (4, 84, 84)  # (channels, height, width)
action_dim = 18  # Pong has 18 actions (reduced from original)

network = DqnConvNet(state_dim=state_dim, action_dim=action_dim)

# Forward pass
import torch
states = torch.randn(32, 4, 84, 84)  # Batch of 32 states
q_values = network(states)  # Output: [32, 18]

# Action selection
actions = q_values.argmax(dim=-1)  # Greedy action selection
```

### Creating a Distributional Network (C51)

```python
from deep_rl_zoo.networks.value import C51DqnNet

# Categorical DQN with 51 atoms
num_atoms = 51
v_min, v_max = -10.0, 10.0

network = C51DqnNet(
    state_dim=(4, 84, 84),
    action_dim=18,
    num_atoms=num_atoms,
    v_min=v_min,
    v_max=v_max
)

# Forward pass returns distribution
states = torch.randn(32, 4, 84, 84)
distributions = network(states)  # Output: [32, 18, 51]

# Compute expected Q-values for action selection
support = torch.linspace(v_min, v_max, num_atoms)
q_values = (distributions * support).sum(dim=-1)  # [32, 18]
```

### Creating a Recurrent Network (R2D2)

```python
from deep_rl_zoo.networks.value import R2d2DqnConvNet

network = R2d2DqnConvNet(
    state_dim=(4, 84, 84),
    action_dim=18,
    lstm_hidden_size=512
)

# Sequence processing
T, B = 80, 32  # 80 timesteps, batch size 32
states = torch.randn(T, B, 4, 84, 84)

# Initialize hidden state
hidden = network.get_initial_hidden_state(batch_size=B)

# Forward pass with sequences
q_values, new_hidden = network(states, hidden)  # Output: [80, 32, 18]
```

**Sources:** Section 3 (Value-Based Algorithms) references

## Integration with Training Pipeline

Value networks integrate with the training system through the agent and learner components:

```mermaid
graph TB
    subgraph "Network Creation"
        CreateNet["Create online & target networks<br/>from value.py"]
        InitWeights["Initialize weights<br/>common.initialize_weights()"]
        CopyTarget["Copy to target network"]
    end
    
    subgraph "Agent Interaction"
        GetState["Receive state from environment"]
        Forward["network.forward(state)"]
        QValues["Q-values [batch, action_dim]"]
        SelectAction["ε-greedy or greedy action selection"]
        StoreTransition["Store (s, a, r, s') in replay buffer"]
    end
    
    subgraph "Learning Update"
        SampleBatch["Sample batch from replay<br/>uniform or prioritized"]
        ComputeTarget["Compute TD target:<br/>r + γ·max_a' Q_target(s', a')"]
        ComputeLoss["Compute loss:<br/>Huber or MSE or distributional"]
        Backward["Backward pass + optimizer.step()"]
        UpdateTarget["Periodically update target network"]
    end
    
    CreateNet --> InitWeights --> CopyTarget
    
    CopyTarget --> GetState
    GetState --> Forward --> QValues --> SelectAction --> StoreTransition
    
    StoreTransition --> SampleBatch
    SampleBatch --> ComputeTarget
    ComputeTarget --> ComputeLoss
    ComputeLoss --> Backward
    Backward --> UpdateTarget --> ComputeTarget
```

**Diagram: Value Network Integration in Training Loop**

**Key integration points:**
1. **Network instantiation:** Created in agent `__init__()` based on algorithm type
2. **Action selection:** Online network forward pass for ε-greedy policy
3. **Target computation:** Target network provides bootstrap values
4. **Loss computation:** Algorithm-specific (DQN loss, C51 cross-entropy, quantile Huber)
5. **Parameter updates:** Gradients flow only through online network
6. **Target sync:** Periodic copy from online to target network

**Sources:** Diagram 5 (Data Flow Through Training System), Diagram 2 (Training Pipeline Architecture)

---

This document has provided a comprehensive overview of value network architectures in the Deep RL Zoo codebase. For algorithm-specific implementations, refer to [Value-Based Algorithms](#3). For policy gradient methods that use critic networks, see [Policy Networks](#2.2.1).

---

