<!-- source: DeepWiki mcp.deepwiki.com · repo kaymen99/Robot-arm-control-with-RL · page 3 Neural Networks · fetched 2026-12-07 -->

# Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [utils/networks.py](utils/networks.py)

</details>



This document provides detailed documentation of the neural network architectures used in the robot arm control system. The neural networks form the core function approximation components for both the DDPG and TD3 reinforcement learning agents.

For information about how these networks are used within the RL agents, see [RL Agents](#4). For training procedures that utilize these networks, see [Training](#6).

## Purpose and Architecture Overview

The system implements two primary neural network classes that serve as function approximators in the actor-critic reinforcement learning framework:

- **ActorNetwork**: Approximates the policy function π(s) that maps states to continuous actions
- **CriticNetwork**: Approximates the Q-function Q(s,a) that estimates the value of state-action pairs

Both networks are implemented using TensorFlow/Keras and follow a deep feedforward architecture with multiple fully connected layers.

```mermaid
graph TB
    subgraph "ActorNetwork"
        A_Input["State Input<br/>(observation + goals)"]
        A_FC1["Dense Layer 1<br/>512 units, ReLU"]
        A_FC2["Dense Layer 2<br/>256 units, ReLU"]
        A_FC3["Dense Layer 3<br/>256 units, ReLU"]
        A_Output["Output Layer<br/>n_actions units, tanh"]
        
        A_Input --> A_FC1
        A_FC1 --> A_FC2
        A_FC2 --> A_FC3
        A_FC3 --> A_Output
    end
    
    subgraph "CriticNetwork"
        C_StateInput["State Input"]
        C_ActionInput["Action Input"]
        C_Concat["Concatenate<br/>State + Action"]
        C_FC1["Dense Layer 1<br/>512 units, ReLU"]
        C_FC2["Dense Layer 2<br/>256 units, ReLU"]
        C_FC3["Dense Layer 3<br/>256 units, ReLU"]
        C_Output["Output Layer<br/>1 unit, linear"]
        
        C_StateInput --> C_Concat
        C_ActionInput --> C_Concat
        C_Concat --> C_FC1
        C_FC1 --> C_FC2
        C_FC2 --> C_FC3
        C_FC3 --> C_Output
    end
```

**Sources:** [utils/networks.py:6-46]()

## ActorNetwork Implementation

The `ActorNetwork` class implements the policy network that learns to map states to continuous actions for robot arm control.

### Architecture Details

| Layer | Units | Activation | Purpose |
|-------|-------|------------|---------|
| Input | Variable | - | State representation (observation + goals) |
| Dense 1 | 512 | ReLU | Feature extraction |
| Dense 2 | 256 | ReLU | Feature refinement |
| Dense 3 | 256 | ReLU | Action preparation |
| Output | n_actions | tanh | Continuous action output |

### Key Implementation Features

- **Continuous Action Output**: Uses `tanh` activation to bound actions to [-1, 1] range
- **TensorFlow Function Decoration**: The `call` method is decorated with `@tf.function` for performance optimization
- **Checkpoint Management**: Automatically creates checkpoint directories and manages model saving paths
- **Configurable Action Space**: The number of output neurons (`n_actions`) adapts to the environment's action space

```mermaid
graph LR
    subgraph "ActorNetwork Forward Pass"
        State["state"] --> Layer1["self.layer1(state)"]
        Layer1 --> Layer2["self.layer2(action)"]
        Layer2 --> Layer3["self.layer3(action)"]
        Layer3 --> Pi["self.pi(action)"]
        Pi --> Output["Continuous Actions<br/>Range: [-1, 1]"]
    end
```

**Sources:** [utils/networks.py:6-25]()

## CriticNetwork Implementation

The `CriticNetwork` class implements the value function network that estimates Q-values for state-action pairs.

### Architecture Details

| Layer | Units | Activation | Purpose |
|-------|-------|------------|---------|
| Input | Variable | - | Concatenated state and action |
| Dense 1 | 512 | ReLU | State-action feature extraction |
| Dense 2 | 256 | ReLU | Value function approximation |
| Dense 3 | 256 | ReLU | Q-value refinement |
| Output | 1 | None (linear) | Q-value estimation |

### Key Implementation Features

- **State-Action Concatenation**: Combines state and action inputs using `tf.concat([state, action], axis=1)`
- **Linear Output**: No activation function on the output layer allows unrestricted Q-value estimation
- **Single Q-value Output**: Returns a scalar Q-value for the given state-action pair
- **Shared Architecture**: Used by both DDPG and TD3 agents (TD3 uses twin critics)

```mermaid
graph LR
    subgraph "CriticNetwork Forward Pass"
        StateInput["state"] --> Concat["tf.concat([state, action], axis=1)"]
        ActionInput["action"] --> Concat
        Concat --> Layer1["self.layer1(concat)"]
        Layer1 --> Layer2["self.layer2(value)"]
        Layer2 --> Layer3["self.layer3(value)"]
        Layer3 --> Q["self.q(value)"]
        Q --> Output["Q-value<br/>(scalar)"]
    end
```

**Sources:** [utils/networks.py:27-46]()

## Integration with RL Agents

The neural networks integrate seamlessly with both DDPG and TD3 agents through a consistent interface:

```mermaid
graph TB
    subgraph "DDPG Agent Usage"
        DDPG_Actor["ActorNetwork<br/>Policy Network"]
        DDPG_Critic["CriticNetwork<br/>Value Network"]
        DDPG_TargetActor["ActorNetwork<br/>Target Policy"]
        DDPG_TargetCritic["CriticNetwork<br/>Target Value"]
    end
    
    subgraph "TD3 Agent Usage"
        TD3_Actor["ActorNetwork<br/>Policy Network"]
        TD3_Critic1["CriticNetwork<br/>Critic 1"]
        TD3_Critic2["CriticNetwork<br/>Critic 2"]
        TD3_TargetActor["ActorNetwork<br/>Target Policy"]
        TD3_TargetCritic1["CriticNetwork<br/>Target Critic 1"]
        TD3_TargetCritic2["CriticNetwork<br/>Target Critic 2"]
    end
    
    subgraph "Network Classes"
        ActorClass["ActorNetwork Class"]
        CriticClass["CriticNetwork Class"]
    end
    
    ActorClass --> DDPG_Actor
    ActorClass --> DDPG_TargetActor
    ActorClass --> TD3_Actor
    ActorClass --> TD3_TargetActor
    
    CriticClass --> DDPG_Critic
    CriticClass --> DDPG_TargetCritic
    CriticClass --> TD3_Critic1
    CriticClass --> TD3_Critic2
    CriticClass --> TD3_TargetCritic1
    CriticClass --> TD3_TargetCritic2
```

**Sources:** [utils/networks.py:6-46](), [README.md:19-22]()

## Model Management and Checkpoints

Both network classes include built-in checkpoint management functionality:

### Checkpoint Directory Structure
- Default checkpoint directory: `ckp/`
- Model-specific subdirectories created automatically
- Checkpoint files saved with `.h5` extension

### Checkpoint File Naming Convention
- Format: `{checkpoints_dir}{model}/{name}.h5`
- Example: `ckp/ddpg/actor.h5`, `ckp/td3/critic1.h5`

The checkpoint system enables:
- **Model Persistence**: Save trained network weights
- **Resume Training**: Load previously trained models
- **Model Deployment**: Export trained networks for evaluation

**Sources:** [utils/networks.py:7-11](), [utils/networks.py:28-32]()

## Technical Implementation Details

### TensorFlow Function Optimization
Both networks use the `@tf.function` decorator on their `call` methods to enable:
- **Graph Compilation**: Converts Python functions to TensorFlow computational graphs
- **Performance Optimization**: Reduces overhead during training and inference
- **Memory Efficiency**: Optimized memory usage during forward passes

### Network Initialization
- **Layer Definitions**: All layers are defined in the `__init__` method
- **Automatic Directory Creation**: Checkpoint directories are created if they don't exist
- **Flexible Configuration**: Networks accept model names and checkpoint paths as parameters

### Data Flow Characteristics
- **Actor Network**: State → Actions (continuous values in [-1, 1])
- **Critic Network**: State + Action → Q-value (unbounded scalar)
- **Batch Processing**: Both networks support batch processing for efficient training

**Sources:** [utils/networks.py:18-19](), [utils/networks.py:39-40]()

---

