<!-- source: DeepWiki mcp.deepwiki.com · repo Lizhi-sjtu/MARL-code-pytorch · page 6 QMIX and VDN: Value Decomposition Methods · fetched 2026-12-07 -->

# QMIX and VDN: Value Decomposition Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3.QMIX_VDN_SMAC/README.md](3.QMIX_VDN_SMAC/README.md)

</details>



## Purpose and Scope

This document covers the implementation and architecture of QMIX (Monotonic Value Function Factorization) and VDN (Value Decomposition Networks), two value-based multi-agent reinforcement learning algorithms that decompose the global Q-function into agent-specific Q-values. Both algorithms are implemented in the `3.QMIX_VDN_SMAC` directory and are designed for discrete action spaces in the StarCraft Multi-Agent Challenge (SMAC) environment.

For information about the SMAC environment itself, see [SMAC: StarCraft Multi-Agent Challenge](#3.2). For other multi-agent algorithms in this repository, see [MAPPO](#4) and [MADDPG/MATD3](#5).

**Sources:** [3.QMIX_VDN_SMAC/README.md:1-31]()

---

## Theoretical Foundation

### The Credit Assignment Problem

In cooperative multi-agent reinforcement learning, agents receive a shared team reward but must learn individual policies. The fundamental challenge is **credit assignment**: determining each agent's contribution to the team's success or failure. Value decomposition methods address this by learning individual value functions that can be combined to represent the global team value.

### Centralized Training with Decentralized Execution (CTDE)

Both QMIX and VDN follow the CTDE paradigm:
- **Centralized Training:** During training, a mixing component uses global state information to coordinate agent learning
- **Decentralized Execution:** During execution, each agent selects actions based only on its individual observations using its local Q-network

This approach enables coordination during learning while maintaining scalability during deployment.

**Sources:** [3.QMIX_VDN_SMAC/README.md:1-31]()

---

## Value Decomposition Approaches

### Core Concept

Value decomposition methods represent the joint action-value function Q_tot as a function of individual agent Q-values:

```
Q_tot(τ, u) = f(Q_1(o_1, u_1), Q_2(o_2, u_2), ..., Q_n(o_n, u_n), s)
```

Where:
- `τ` is the joint action-observation history
- `u` is the joint action
- `Q_i` is the individual Q-function for agent i
- `o_i` is the observation for agent i
- `u_i` is the action for agent i
- `s` is the global state (used during training)
- `f` is the mixing function (different for QMIX and VDN)

### Diagram: Value Decomposition Architecture Pattern

```mermaid
graph TB
    subgraph "Individual Agents"
        O1["Agent 1 Observation<br/>(o_1)"]
        O2["Agent 2 Observation<br/>(o_2)"]
        On["Agent n Observation<br/>(o_n)"]
        
        Q1["Q-Network 1<br/>Q_1(o_1, u_1)"]
        Q2["Q-Network 2<br/>Q_2(o_2, u_2)"]
        Qn["Q-Network n<br/>Q_n(o_n, u_n)"]
        
        A1["Action u_1"]
        A2["Action u_2"]
        An["Action u_n"]
    end
    
    subgraph "Centralized Component"
        GlobalState["Global State (s)<br/>Used only during training"]
        MixingFunction["Mixing Function f<br/>QMIX: Monotonic mixing network<br/>VDN: Simple summation"]
        Qtot["Q_tot(τ, u)<br/>Global Q-value"]
    end
    
    subgraph "Learning"
        Loss["TD Loss<br/>L = (Q_tot - target)²"]
        Target["Target: r + γ max Q_tot(τ', u')"]
    end
    
    O1 --> Q1
    O2 --> Q2
    On --> Qn
    
    Q1 --> |"Q_1"| MixingFunction
    Q2 --> |"Q_2"| MixingFunction
    Qn --> |"Q_n"| MixingFunction
    GlobalState --> MixingFunction
    
    MixingFunction --> Qtot
    
    Q1 -.-> |"argmax"| A1
    Q2 -.-> |"argmax"| A2
    Qn -.-> |"argmax"| An
    
    Qtot --> Loss
    Target --> Loss
```

**Sources:** [3.QMIX_VDN_SMAC/README.md:1-31]()

---

## QMIX: Monotonic Value Function Factorization

### Key Innovation

QMIX imposes a **monotonicity constraint** on the mixing function, ensuring that:

```
∂Q_tot / ∂Q_i ≥ 0  for all i
```

This constraint guarantees that:
1. The global optimal action corresponds to each agent selecting its individual optimal action
2. Decentralized execution is consistent with centralized training
3. Individual gradient updates move toward better joint policies

### Mixing Network Architecture

QMIX uses a feed-forward neural network with hypernetworks to enforce monotonicity:

| Component | Role | Constraint |
|-----------|------|------------|
| **Agent Q-Networks** | Compute individual Q-values from local observations | Standard Q-network |
| **Hypernetworks** | Generate weights for mixing network from global state | Absolute value activation ensures non-negative weights |
| **Mixing Network** | Combines Q_i values into Q_tot | Non-negative weights guarantee monotonicity |

The mixing network parameters are generated dynamically from the global state, allowing the mixing function to adapt based on the current state of the environment.

**Sources:** [3.QMIX_VDN_SMAC/README.md:27]()

---

## VDN: Value Decomposition Networks

### Additive Decomposition

VDN takes a simpler approach by using **additive decomposition**:

```
Q_tot(τ, u) = Σ Q_i(o_i, u_i)
```

This is equivalent to QMIX with a linear mixing function where all weights are 1.

### Advantages and Limitations

| Aspect | VDN Characteristic |
|--------|-------------------|
| **Simplicity** | No mixing network needed, just sum individual Q-values |
| **Monotonicity** | Automatically satisfied (summation is monotonic) |
| **Expressiveness** | Limited - cannot represent non-linear value factorizations |
| **Computational Cost** | Lower than QMIX (no hypernetworks) |
| **Performance** | Generally lower than QMIX on complex tasks |

VDN serves as a strong baseline and is effective when the joint value function can be approximately represented as a sum of individual utilities.

**Sources:** [3.QMIX_VDN_SMAC/README.md:28]()

---

## Implementation Overview

### Directory Structure and Algorithm Selection

The implementation is located in `3.QMIX_VDN_SMAC/` with a unified codebase that supports both algorithms through a configuration parameter:

```python
# In QMIX_SMAC_main.py
algorithm = 'QMIX'  # or 'VDN'
```

Setting `algorithm='QMIX'` activates the monotonic mixing network, while `algorithm='VDN'` uses simple summation for value decomposition.

**Sources:** [3.QMIX_VDN_SMAC/README.md:5-7]()

### SMAC Environment Integration

The implementation is specifically designed for SMAC environments, supporting three maps:

| env_index | Map Name | Description |
|-----------|----------|-------------|
| 0 | `'3m'` | 3 Marines vs 3 Marines |
| 1 | `'8m'` | 8 Marines vs 8 Marines |
| 2 | `'2s_3z'` | 2 Stalkers + 3 Zealots vs enemy units |

These maps provide varying levels of complexity for evaluating value decomposition methods.

**Sources:** [3.QMIX_VDN_SMAC/README.md:9-13]()

---

## Architecture Components

### Diagram: QMIX/VDN Code Architecture

```mermaid
graph TB
    subgraph "Main Entry Point"
        Main["QMIX_SMAC_main.py<br/>- Environment setup<br/>- Training loop<br/>- Algorithm selection"]
    end
    
    subgraph "Agent Components"
        AgentNetwork["Agent Q-Networks<br/>- Input: local observations<br/>- Output: Q-values per action<br/>- One network per agent type"]
    end
    
    subgraph "QMIX-Specific"
        HyperNet["Hypernetworks<br/>- Input: global state<br/>- Output: mixing net weights<br/>- Absolute value activation"]
        MixNet["Mixing Network<br/>- Input: individual Q-values<br/>- Output: Q_tot<br/>- Non-negative weights"]
    end
    
    subgraph "VDN-Specific"
        Summation["Summation Layer<br/>Q_tot = Σ Q_i"]
    end
    
    subgraph "Training Infrastructure"
        ReplayBuf["Replay Buffer<br/>- Stores transitions<br/>- Samples batches<br/>- Episode-based storage"]
        TargetNet["Target Networks<br/>- Stabilize training<br/>- Periodic updates"]
    end
    
    subgraph "SMAC Interface"
        SMACEnv["SMAC Environment<br/>- State/observation provision<br/>- Reward calculation<br/>- Episode termination"]
    end
    
    Main --> |"algorithm='QMIX'"| HyperNet
    Main --> |"algorithm='VDN'"| Summation
    Main --> AgentNetwork
    Main --> ReplayBuf
    Main --> SMACEnv
    
    AgentNetwork --> |"Q_i values"| MixNet
    AgentNetwork --> |"Q_i values"| Summation
    
    HyperNet --> MixNet
    
    MixNet --> |"Q_tot"| TargetNet
    Summation --> |"Q_tot"| TargetNet
    
    SMACEnv --> |"observations, state"| AgentNetwork
    SMACEnv --> |"state"| HyperNet
    SMACEnv --> |"transitions"| ReplayBuf
```

**Sources:** [3.QMIX_VDN_SMAC/README.md:1-31]()

### Individual Q-Networks

Each agent (or agent type in heterogeneous scenarios) has its own Q-network:

**Input Space:**
- Local observations from the agent's perspective
- SMAC provides partially observable observations for each unit
- Observation includes: own features, ally features (within range), enemy features (within range), terrain features

**Output Space:**
- Q-values for each available action
- Action space includes: move in 4 directions, attack enemy units, stop, no-op
- Network outputs Q(o_i, u_i) for all possible actions u_i

**Network Architecture Pattern:**
- Typically uses multi-layer perceptrons (MLPs)
- ReLU activations
- Processes high-dimensional observation vectors

**Sources:** [3.QMIX_VDN_SMAC/README.md:1-31]()

### Mixing Network (QMIX)

The QMIX mixing network combines individual Q-values while maintaining monotonicity:

**Hypernetwork Component:**
1. Takes global state as input
2. Generates weights for the mixing network
3. Applies absolute value or exponential activation to ensure non-negative weights
4. Produces both weights and biases for mixing network layers

**Mixing Network Component:**
1. Single hidden layer or multi-layer architecture
2. Uses hypernetwork-generated weights (all non-negative)
3. Combines individual Q-values: `hidden = Σ(w_i * Q_i) + b`
4. Final layer produces scalar Q_tot
5. Monotonicity guaranteed by non-negative weight constraint

**Sources:** [3.QMIX_VDN_SMAC/README.md:27]()

---

## Training Process

### Off-Policy Learning with Experience Replay

Both QMIX and VDN use off-policy learning, allowing efficient sample reuse:

```mermaid
graph LR
    subgraph "Episode Collection"
        Init["Initialize episode"]
        Step["Execute actions<br/>with ε-greedy"]
        Store["Store transition<br/>in replay buffer"]
        Term["Episode terminates"]
    end
    
    subgraph "Training Step"
        Sample["Sample batch<br/>from buffer"]
        Forward["Forward pass:<br/>Q_tot from Q_i"]
        Target["Compute TD target:<br/>r + γ max Q_tot'"]
        Loss["Compute TD loss"]
        Backward["Backpropagate<br/>through mixing"]
        Update["Update networks"]
    end
    
    Init --> Step
    Step --> Store
    Store --> |"continue"| Step
    Store --> |"done"| Term
    
    Term -.-> Sample
    Sample --> Forward
    Forward --> Target
    Target --> Loss
    Loss --> Backward
    Backward --> Update
    Update -.-> |"next episode"| Init
```

**Sources:** [3.QMIX_VDN_SMAC/README.md:1-31]()

### Training Algorithm Flow

The training process follows standard off-policy Q-learning with value decomposition:

1. **Episode Collection Phase:**
   - Each agent observes local observation `o_i`
   - Agent Q-networks compute Q-values: `Q_i(o_i, ·)`
   - Actions selected using ε-greedy exploration: `u_i = argmax Q_i` with probability 1-ε, random otherwise
   - Environment executes joint action `u = (u_1, ..., u_n)`
   - Transition `(o, u, r, o')` stored in replay buffer

2. **Training Phase:**
   - Sample batch of transitions from replay buffer
   - Compute current Q_tot using mixing network (QMIX) or summation (VDN)
   - Compute target Q_tot using target networks: `y = r + γ max_u' Q_tot'(o', u')`
   - Calculate TD loss: `L = (Q_tot - y)²`
   - Backpropagate through mixing network and individual Q-networks
   - Update all network parameters

3. **Target Network Updates:**
   - Maintain separate target networks for stability
   - Periodically copy parameters from online networks to target networks
   - Update frequency is a hyperparameter (e.g., every 200 episodes)

**Sources:** [3.QMIX_VDN_SMAC/README.md:1-31]()

### Comparison: QMIX vs VDN Training

| Aspect | QMIX | VDN |
|--------|------|-----|
| **Forward Pass Complexity** | Higher (hypernetwork + mixing network) | Lower (simple summation) |
| **Gradient Flow** | Through mixing network to individual Q-networks | Direct from sum to individual Q-networks |
| **State Dependency** | Mixing function depends on global state | No state dependency in mixing |
| **Expressiveness** | Can represent complex value factorizations | Limited to additive factorizations |
| **Training Stability** | More parameters, potentially less stable | Fewer parameters, generally more stable |
| **Computational Cost** | ~2-3x higher than VDN | Baseline cost |

**Sources:** [3.QMIX_VDN_SMAC/README.md:1-31]()

---

## Usage and Configuration

### Running the Implementation

The main entry point is `QMIX_SMAC_main.py`:

```python
# Execute directly in IDE or command line
python QMIX_SMAC_main.py
```

**Sources:** [3.QMIX_VDN_SMAC/README.md:5]()

### Key Configuration Parameters

**Algorithm Selection:**
```python
algorithm = 'QMIX'  # Use QMIX with monotonic mixing
algorithm = 'VDN'   # Use VDN with additive decomposition
```

**Environment Selection:**
```python
env_index = 0  # '3m' - Simple scenario
env_index = 1  # '8m' - Medium complexity
env_index = 2  # '2s_3z' - Heterogeneous units
```

**Sources:** [3.QMIX_VDN_SMAC/README.md:6-13]()

### Training Parameters

Common hyperparameters for both algorithms:

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| **Batch Size** | 32 episodes | Number of episodes sampled from replay buffer |
| **Learning Rate** | 0.0005 | Adam optimizer learning rate |
| **Gamma (γ)** | 0.99 | Discount factor for future rewards |
| **Epsilon Start** | 1.0 | Initial exploration probability |
| **Epsilon Decay** | Gradual | Decay schedule for ε-greedy |
| **Epsilon Min** | 0.05 | Minimum exploration probability |
| **Target Update Interval** | 200 episodes | Frequency of target network updates |
| **Buffer Size** | 5000 episodes | Replay buffer capacity |

**Sources:** [3.QMIX_VDN_SMAC/README.md:1-31]()

---

## Requirements and Dependencies

### System Requirements

The implementation requires the following dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| **Python** | 3.7.9 | Runtime environment |
| **NumPy** | 1.19.4 | Numerical operations |
| **PyTorch** | 1.12.0 | Neural network implementation |
| **TensorBoard** | 0.6.0 | Training visualization |
| **SMAC** | Latest | StarCraft II environment interface |

**Sources:** [3.QMIX_VDN_SMAC/README.md:15-20]()

### SMAC Installation

SMAC requires StarCraft II to be installed. Follow the installation guide at: [https://github.com/oxwhirl/smac](https://github.com/oxwhirl/smac)

**Sources:** [3.QMIX_VDN_SMAC/README.md:20]()

---

## Performance and Results

### Training Results

The implementation includes training results demonstrating the performance of both algorithms across different SMAC maps. Training curves show:

- **Win Rate**: Percentage of episodes won against built-in AI
- **Episode Reward**: Cumulative reward per episode
- **Training Efficiency**: Episodes required to reach target performance

Results indicate that QMIX generally achieves higher win rates on complex maps (e.g., `'2s_3z'`) compared to VDN, while both algorithms perform similarly on simpler maps (e.g., `'3m'`).

**Sources:** [3.QMIX_VDN_SMAC/README.md:23-24]()

---

## References and Related Work

### Original Papers

1. **QMIX**: Rashid T, Samvelyan M, Schroeder C, et al. "Qmix: Monotonic value function factorisation for deep multi-agent reinforcement learning." International Conference on Machine Learning. PMLR, 2018: 4295-4304.

2. **VDN**: Sunehag P, Lever G, Gruslys A, et al. "Value-decomposition networks for cooperative multi-agent learning." arXiv preprint arXiv:1706.05296, 2017.

### Implementation References

The implementation draws inspiration from:
- [EPyMARL](https://github.com/uoe-agents/epymarl) - Extended Python MARL framework
- [StarCraft MARL implementations](https://github.com/starry-sky6688/StarCraft)

**Sources:** [3.QMIX_VDN_SMAC/README.md:26-30]()

---

## Comparison with Other MARL Approaches

### Value Decomposition vs Policy Gradient

| Aspect | QMIX/VDN | MAPPO (See [#4](#4)) |
|--------|----------|---------------------|
| **Learning Type** | Off-policy value-based | On-policy policy gradient |
| **Sample Efficiency** | Higher (experience replay) | Lower (on-policy data only) |
| **Action Space** | Discrete only | Discrete or continuous |
| **Credit Assignment** | Explicit value decomposition | Implicit through centralized critic |
| **Stability** | Q-learning with target networks | PPO clipping for stability |

### Value Decomposition vs Actor-Critic

| Aspect | QMIX/VDN | MADDPG/MATD3 (See [#5](#5)) |
|--------|----------|---------------------------|
| **Action Space** | Discrete | Continuous |
| **Environment** | SMAC | MPE |
| **Network Components** | Q-networks + mixing | Actor + centralized critics |
| **Execution** | Argmax over Q-values | Direct policy output |
| **Coordination** | Through mixing network | Through centralized critic |

**Sources:** [3.QMIX_VDN_SMAC/README.md:1-31]()

---

