<!-- source: DeepWiki mcp.deepwiki.com · repo fangvv/UAV-DDPG · extra page DDPG Variants · fetched 2026-12-07 -->

# DDPG Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DDPG/DDPG_without_behavior_noise/ddpg_algo.py](DDPG/DDPG_without_behavior_noise/ddpg_algo.py)
- [DDPG/DDPG_without_state_normalization/ddpg_algo.py](DDPG/DDPG_without_state_normalization/ddpg_algo.py)
- [DDPG/ddpg_algo.py](DDPG/ddpg_algo.py)

</details>



## Overview

This document examines the different variants of Deep Deterministic Policy Gradient (DDPG) algorithm implemented in the UAV-DDPG repository. The repository contains three main DDPG implementations that differ in their use of exploration noise and state normalization techniques. For information about the basic DDPG implementation and its core architecture, see [DDPG (Deep Deterministic Policy Gradient)](#3.1).

Sources: [DDPG/ddpg_algo.py](), [DDPG/DDPG_without_behavior_noise/ddpg_algo.py](), [DDPG/DDPG_without_state_normalization/ddpg_algo.py]()

## Implemented Variants

The repository implements three DDPG variants:

1. **Standard DDPG**: Implements both exploration noise and state normalization
2. **DDPG without Behavior Noise**: Removes the exploration noise component
3. **DDPG without State Normalization**: Removes the state normalization component

The following table summarizes the key differences between these variants:

| Variant | File Path | Exploration Noise | State Normalization |
|---------|-----------|-------------------|---------------------|
| Standard DDPG | `DDPG/ddpg_algo.py` | Yes (`var = 0.01`) | Yes (via `StateNormalization` class) |
| Without Behavior Noise | `DDPG/DDPG_without_behavior_noise/ddpg_algo.py` | No (`var = 0`) | Yes (via `StateNormalization` class) |
| Without State Normalization | `DDPG/DDPG_without_state_normalization/ddpg_algo.py` | Yes (`var = 0.01`) | No (direct state input) |

Sources: [DDPG/ddpg_algo.py:162-165](), [DDPG/DDPG_without_behavior_noise/ddpg_algo.py:162-165](), [DDPG/DDPG_without_state_normalization/ddpg_algo.py:162-165]()

## Variant Architectures

### Architecture Comparison

```mermaid
flowchart TD
    subgraph "Standard DDPG"
        S1["Raw State"] --> SN1["State Normalization"]
        SN1 --> AN1["Actor Network"]
        AN1 --> A1["Action"]
        A1 --> EN1["Exploration Noise\n(var = 0.01)"]
        EN1 --> FA1["Final Action"]
        FA1 --> ENV1["UAV Environment"]
    end
    
    subgraph "DDPG without Behavior Noise"
        S2["Raw State"] --> SN2["State Normalization"]
        SN2 --> AN2["Actor Network"]
        AN2 --> A2["Action"]
        A2 --> EN2["No Exploration Noise\n(var = 0)"]
        EN2 --> FA2["Final Action"]
        FA2 --> ENV2["UAV Environment"]
    end
    
    subgraph "DDPG without State Normalization"
        S3["Raw State"] --> AN3["Actor Network"]
        AN3 --> A3["Action"]
        A3 --> EN3["Exploration Noise\n(var = 0.01)"]
        EN3 --> FA3["Final Action"]
        FA3 --> ENV3["UAV Environment"]
    end
```

Sources: [DDPG/ddpg_algo.py:173-176](), [DDPG/DDPG_without_behavior_noise/ddpg_algo.py:173-176](), [DDPG/DDPG_without_state_normalization/ddpg_algo.py:173-176]()

### Code Differences in Training Loop

```mermaid
flowchart LR
    subgraph "Standard DDPG"
        S1["Training Loop"] --> NS1["Normalize State\ns_normal.state_normal(s)"]
        NS1 --> CA1["Choose Action\nddpg.choose_action()"]
        CA1 --> AN1["Add Noise\nnp.random.normal(a, var)"]
        AN1 --> ST1["Store Transition with\nNormalized States"]
    end
    
    subgraph "Without Behavior Noise"
        S2["Training Loop"] --> NS2["Normalize State\ns_normal.state_normal(s)"]
        NS2 --> CA2["Choose Action\nddpg.choose_action()"]
        CA2 --> AN2["No Noise\n(var = 0)"]
        AN2 --> ST2["Store Transition with\nNormalized States"]
    end
    
    subgraph "Without State Normalization"
        S3["Training Loop"] --> CA3["Choose Action\nwith Raw State\nddpg.choose_action(s)"]
        CA3 --> AN3["Add Noise\nnp.random.normal(a, var)"]
        AN3 --> ST3["Store Transition with\nRaw States"]
    end
```

Sources: [DDPG/ddpg_algo.py:173-184](), [DDPG/DDPG_without_behavior_noise/ddpg_algo.py:173-184](), [DDPG/DDPG_without_state_normalization/ddpg_algo.py:173-184]()

## Role of Behavior Noise

### Purpose of Exploration Noise

In reinforcement learning, exploration is crucial for discovering optimal policies. In the standard DDPG implementation, Gaussian noise is added to the action outputs to encourage exploration of the state-action space:

```python
a = np.clip(np.random.normal(a, var), *a_bound)
```

where `var` controls the amount of noise added.

### DDPG without Behavior Noise

The variant without behavior noise (`DDPG/DDPG_without_behavior_noise/ddpg_algo.py`) sets `var = 0`, effectively disabling exploration noise:

```python
var = 0  # control exploration
```

While the line that adds noise still exists in the code, setting `var = 0` means no randomness is introduced, and the agent follows a purely exploitative policy based on its current knowledge.

```mermaid
flowchart TD
    subgraph "Standard DDPG (var = 0.01)"
        AD1["Action Determination"] --> A1["Deterministic Action from Actor"]
        A1 --> N1["Add Gaussian Noise\n(Exploration)"]
        N1 --> E1["Execute Action in Environment"]
    end
    
    subgraph "DDPG without Noise (var = 0)"
        AD2["Action Determination"] --> A2["Deterministic Action from Actor"]
        A2 --> N2["No Noise Added\n(Pure Exploitation)"]
        N2 --> E2["Execute Action in Environment"]
    end
```

Sources: [DDPG/ddpg_algo.py:162-175](), [DDPG/DDPG_without_behavior_noise/ddpg_algo.py:162-175]()

## Role of State Normalization

### Purpose of State Normalization

State normalization is a technique used to standardize the range of state variables. This helps with neural network training by:
- Preventing features with large ranges from dominating the learning process
- Speeding up convergence during training
- Improving stability of neural network updates

The standard DDPG implementation uses the `StateNormalization` class to normalize states before feeding them to the networks.

### DDPG without State Normalization

The variant without state normalization (`DDPG/DDPG_without_state_normalization/ddpg_algo.py`) does not import the `StateNormalization` class (line 19 is commented out) and feeds raw states directly to the actor and critic networks:

```python
# From standard DDPG
a = ddpg.choose_action(s_normal.state_normal(s))
ddpg.store_transition(s_normal.state_normal(s), a, r, s_normal.state_normal(s_))

# From DDPG without state normalization
a = ddpg.choose_action(s)
ddpg.store_transition(s, a, r, s_)
```

```mermaid
flowchart TD
    subgraph "Standard DDPG"
        RS1["Raw State"] --> SN1["StateNormalization\nstate_normal() Method"]
        SN1 --> NS1["Normalized State\n(values in [-1,1] range)"]
        NS1 --> NN1["Neural Networks"]
    end
    
    subgraph "DDPG without State Normalization"
        RS2["Raw State"] --> NN2["Neural Networks"]
    end
```

Sources: [DDPG/ddpg_algo.py:165-184](), [DDPG/DDPG_without_state_normalization/ddpg_algo.py:165-184]()

## Implementation Details

All three variants share the same core DDPG implementation. The key differences exist only in the training loop and initialization:

1. **Neural Network Architecture**: All variants use identical actor and critic network architectures with three hidden layers:
   - Actor: 400 → 300 → 10 → action dimension
   - Critic: 400 → 300 → 10 → 1

2. **Experience Replay Buffer**: All variants use the same experience replay mechanism with a capacity of 10,000 transitions and a batch size of 64 for training.

3. **Target Network Updates**: All implementations use the same soft update mechanism with τ = 0.01 for target network updates.

```mermaid
flowchart TD
    S["State Input"] --> |"With/without\nnormalization"| AN["Actor Network"]
    S --> |"With/without\nnormalization"| CN["Critic Network"]
    
    subgraph "Actor Network Architecture"
        A1["Dense(400, relu6)"] --> A2["Dense(300, relu6)"]
        A2 --> A3["Dense(10, relu)"]
        A3 --> A4["Dense(a_dim, tanh)"]
        A4 --> A5["Scale to action bounds"]
    end
    
    subgraph "Critic Network Architecture"
        C1["Dense(400, relu6)"] --> C2["Dense(300, relu6)"]
        C2 --> C3["Dense(10, relu)"]
        C3 --> C4["Dense(1, linear)"]
    end
    
    AN --> |"Produces action"| A["Action"]
    A --> |"With/without\nnoise"| EA["Executed Action"]
    
    S --> |"With/without\nnormalization"| ER["Experience Replay\nBuffer (10,000)"]
    A --> ER
    R["Reward"] --> ER
    NS["Next State"] --> |"With/without\nnormalization"| ER
    
    ER --> |"Batch(64)"| TN["Training Neural Networks"]
```

Sources: [DDPG/ddpg_algo.py:129-146](), [DDPG/DDPG_without_behavior_noise/ddpg_algo.py:129-146](), [DDPG/DDPG_without_state_normalization/ddpg_algo.py:129-146]()

## Performance Implications

### Behavioral Noise Impact

- **With Behavior Noise**: Encourages exploration, potentially finding better policies but with slower convergence and more variance in performance.
- **Without Behavior Noise**: Focuses on exploitation of current knowledge, leading to faster convergence to local optima but may miss global optima due to lack of exploration.

### State Normalization Impact

- **With State Normalization**: Improves training stability and convergence speed, especially when state features have vastly different scales.
- **Without State Normalization**: May suffer from slower or unstable training when state features have different scales, but requires less preprocessing of states.

## Use Cases for Different Variants

| Variant | Recommended Use Case |
|---------|---------------------|
| Standard DDPG | General purpose usage with unknown domains; balances exploration and stability |
| Without Behavior Noise | When the environment is well-understood and exploration is less critical; fine-tuning an already-trained policy |
| Without State Normalization | When state features are already similarly scaled; when computational efficiency is prioritized over training stability |

Sources: [DDPG/ddpg_algo.py](), [DDPG/DDPG_without_behavior_noise/ddpg_algo.py](), [DDPG/DDPG_without_state_normalization/ddpg_algo.py]()

---

