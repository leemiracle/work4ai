<!-- source: DeepWiki mcp.deepwiki.com · repo fangvv/UAV-DDPG · page 4 State Normalization · fetched 2026-12-07 -->

# State Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Actor Critc/state_normalization.py](Actor Critc/state_normalization.py)
- [DDPG/DDPG_without_behavior_noise/state_normalization.py](DDPG/DDPG_without_behavior_noise/state_normalization.py)
- [DDPG/state_normalization.py](DDPG/state_normalization.py)
- [DQN/state_normalization.py](DQN/state_normalization.py)

</details>



## Purpose and Scope

The `StateNormalization` class is a critical utility component in the UAV-DDPG codebase that standardizes the various state features of the UAV environment to a common scale before they are fed into neural networks. This preprocessing step is essential because the state components naturally have vastly different numerical ranges:

- UAV battery levels: 0-500,000 units
- Spatial coordinates: 0-100 units
- Task sizes: 0-60+ MB (millions of bytes)

Without normalization, neural networks would struggle to learn effectively because larger-value features would dominate the training process, potentially ignoring important smaller-scale features.

For information about how normalized states are used in specific algorithms, see [DDPG (Deep Deterministic Policy Gradient)](#3.1) and [DQN (Deep Q-Network)](#3.2).

Sources: [DDPG/state_normalization.py](), [DQN/state_normalization.py](), [Actor Critc/state_normalization.py]()

## Implementation Overview

### Class Structure

The state normalization functionality is implemented through the `StateNormalization` class, with variants in different algorithm directories.

```mermaid
classDiagram
    class StateNormalization {
        +numpy.ndarray high_state
        +numpy.ndarray low_state
        +__init__()
        +state_normal(state): numpy.ndarray
    }
```

This class maintains upper (`high_state`) and lower (`low_state`) bounds for each state dimension and provides a `state_normal()` method to normalize state vectors based on these bounds.

Sources: [Actor Critc/state_normalization.py:4-13](), [DDPG/state_normalization.py:5-22](), [DQN/state_normalization.py:8-26]()

## State Components and Normalization Bounds

The state vector in the UAV environment contains the following components, each with their own normalization bounds:

| State Component | Description | Original Range | Normalized Range |
|-----------------|-------------|----------------|------------------|
| UAV Battery | Remaining battery power | 0-500,000 | 0-1 |
| UAV Location (x,y) | Spatial coordinates of UAV | 0-ground_length/width | 0-1 |
| Remaining Task Size | Sum of all remaining tasks | 0-60×1048576 bytes | 0-1 |
| UE Locations | Coordinates for each UE (x,y pairs) | 0-ground_length | 0-1 |
| UE Task Sizes | Computation task size for each UE | 0-2,621,440 bytes | 0-1 |
| UE Block Flags | Binary indicators for line-of-sight blockage | 0-1 | 0-1 |

The exact dimension of the state vector depends on the number of User Equipment (UE) units (`M`) in the environment, with the total dimension being `4 + 4×M` (4 UAV state components + 4 components per UE).

```mermaid
graph TD
    subgraph "StateNormalization.high_state Structure"
        StateVector["Complete State Vector"] --> UAVState["UAV State [0-3]"]
        StateVector --> UELocations["UE Locations [4 to 4+2×M-1]"]
        StateVector --> UETaskSizes["UE Task Sizes [4+2×M to 4+3×M-1]"]
        StateVector --> BlockFlags["UE Block Flags [4+3×M to 4+4×M-1]"]
        
        UAVState --> Battery["Battery"]
        UAVState --> UAVx["UAV x-coord"]
        UAVState --> UAVy["UAV y-coord"]
        UAVState --> TotalTask["Total Remaining Task"]
    end
```

Sources: [DDPG/state_normalization.py:9-13](), [DQN/state_normalization.py:10-14]()

## Normalization Process

The normalization process transforms each state component from its original range to a [0,1] range using the formula:

```
normalized_state = state / (high_state - low_state)
```

Since `low_state` is typically all zeros (except in some DQN implementations), the formula often simplifies to:

```
normalized_state = state / high_state
```

```mermaid
flowchart LR
    UAVEnv["UAVEnv.step()"] -->|"Raw State"| StateNormal["StateNormalization.state_normal()"]
    StateNormal --> NormalizedState["Normalized State [0-1]"]
    
    HighState["self.high_state"] --> StateNormal
    LowState["self.low_state"] --> StateNormal
```

The normalized state is then used as input to the neural networks in the reinforcement learning algorithms.

Sources: [Actor Critc/state_normalization.py:12-13](), [DDPG/state_normalization.py:21-22](), [DQN/state_normalization.py:22-26]()

## Implementation Variations

There are several implementations of the `StateNormalization` class across different algorithm directories. The key differences are in how they initialize normalization bounds and process states.

### Initialization Approaches

1. **Hard-coded Bounds** (Actor-Critic):
   ```python
   self.high_state = np.array([500000, 100, 100, 60 * 1048576, 100, 100, ..., 1, 1, 1, 1])
   self.low_state = np.zeros(20)
   ```

2. **Dynamic Bounds from Environment** (DDPG, DQN):
   ```python
   env = UAVEnv()
   M = env.M
   self.high_state = np.array([5e5, env.ground_length, env.ground_width, 100 * 1048576])
   self.high_state = np.append(self.high_state, np.ones(M * 2) * env.ground_length)
   self.high_state = np.append(self.high_state, np.ones(M) * 2621440)
   self.high_state = np.append(self.high_state, np.ones(M))
   ```

The dynamic approach provides greater flexibility when environment parameters change.

Sources: [Actor Critc/state_normalization.py:6-10](), [DDPG/state_normalization.py:6-19]()

### Normalization Method Differences

While most implementations use the same basic normalization formula, the DQN implementation adds a preprocessing step for task sizes:

```python
def state_normal(self, state):
    state[len(state) - 2 * M: len(state) - M] -= 2621440  # Adjust task sizes
    res = state / (self.high_state - self.low_state)
    return res
```

This adjustment suggests that task sizes in the DQN implementation have a different baseline value.

Sources: [DQN/state_normalization.py:22-26]()

## Integration with Reinforcement Learning Pipeline

State normalization is integrated into the reinforcement learning workflow as a preprocessing step:

```mermaid
flowchart TD
    Env["UAVEnv"] -->|"Raw State s_t"| StateNorm["StateNormalization.state_normal()"]
    StateNorm -->|"Normalized State"| Agent["RL Agent (DDPG/DQN/AC)"]
    Agent -->|"Action a_t"| Env
    Env -->|"Reward r_t"| Agent
    Env -->|"Raw Next State s_{t+1}"| StateNorm2["StateNormalization.state_normal()"]
    StateNorm2 -->|"Normalized Next State"| Agent
```

The normalization occurs before any neural network operations, ensuring that all inputs to the networks are on a consistent scale, which is critical for effective training.

Sources: [DDPG/state_normalization.py](), [DQN/state_normalization.py](), [Actor Critc/state_normalization.py]()

## Impact on Training Performance

State normalization has significant impacts on the performance of reinforcement learning algorithms:

| Aspect | Without Normalization | With Normalization |
|--------|----------------------|-------------------|
| Gradient Updates | Often dominated by features with large scales | Balanced across all features |
| Convergence Speed | Typically slower | Faster |
| Training Stability | More prone to divergence | More stable |
| Hyperparameter Sensitivity | Higher | Lower |

The repository includes a DDPG implementation variant without state normalization (`DDPG_without_normalization`), likely for comparative performance analysis.

## Conclusion

The `StateNormalization` class is a critical utility component in the UAV-DDPG codebase that enables effective training of reinforcement learning algorithms. By standardizing state components to a common scale, it ensures that all aspects of the system state are properly considered during neural network training, leading to improved learning performance and more robust models.

---

