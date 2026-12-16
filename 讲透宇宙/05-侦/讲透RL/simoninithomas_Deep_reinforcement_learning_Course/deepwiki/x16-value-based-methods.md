<!-- source: DeepWiki mcp.deepwiki.com · repo simoninithomas/Deep_reinforcement_learning_Course · extra page Value-Based Methods · fetched 2026-12-07 -->

# Value-Based Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb](Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb)
- [Dueling Double DQN with PER and fixed-q targets/assets/Preview.png](Dueling Double DQN with PER and fixed-q targets/assets/Preview.png)
- [Dueling Double DQN with PER and fixed-q targets/assets/doom.gif](Dueling Double DQN with PER and fixed-q targets/assets/doom.gif)
- [Dueling Double DQN with PER and fixed-q targets/assets/stack.png](Dueling Double DQN with PER and fixed-q targets/assets/stack.png)
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.cfg](Dueling Double DQN with PER and fixed-q targets/deadly_corridor.cfg)
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.wad](Dueling Double DQN with PER and fixed-q targets/deadly_corridor.wad)
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor_testing.cfg](Dueling Double DQN with PER and fixed-q targets/deadly_corridor_testing.cfg)
- [Dueling Double DQN with PER and fixed-q targets/models/models link.txt](Dueling Double DQN with PER and fixed-q targets/models/models link.txt)

</details>



This page provides an overview of value-based reinforcement learning methods implemented in the Deep Reinforcement Learning Course repository. Value-based methods estimate the expected return (value) of taking certain actions in certain states and derive policies based on these value estimates. This page focuses on Deep Q-Networks (DQN) and its improvements as implemented in the repository, particularly Dueling Double DQN with Prioritized Experience Replay (DDDQN with PER).

For information about policy gradient methods, see [Policy Gradient Methods](#2).

## Value-Based Methods Overview

Value-based methods in reinforcement learning focus on estimating state-value functions (V(s)) or action-value functions (Q(s,a)) to determine optimal policies. Unlike policy gradient methods that directly learn policy functions, value-based methods derive policies by selecting actions that maximize the estimated value.

### Hierarchy of Value-Based Methods

```mermaid
graph TD
    subgraph "Value-Based Methods"
        QL["Q-Learning"] --> DQN["Deep Q-Network"]
        DQN --> DDQN["Double DQN"]
        DDQN --> DuelDQN["Dueling DQN"]
        DuelDQN --> DDDQNPER["Dueling Double DQN with PER and Fixed Q-targets"]
    end
    
    subgraph "Key Improvements"
        EXP["Experience Replay"] --- DQN
        FQT["Fixed Q-Targets"] --- DQN
        DOUBLE["Double Learning"] --- DDQN
        DUEL["Value/Advantage Separation"] --- DuelDQN
        PER["Prioritized Experience Replay"] --- DDDQNPER
    end
```

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:3-73]()

## Deep Q-Network (DQN)

Deep Q-Network (DQN) combines traditional Q-learning with deep neural networks to approximate the action-value function in complex state spaces. The implementation in this repository focuses on two key innovations from the original DQN paper:

1. **Experience Replay**: Storing and randomly sampling previous experiences to break correlations between sequential samples
2. **Fixed Q-targets**: Using a separate network for generating target values to stabilize training

### DQN Improvements

The repository implements several important improvements over the basic DQN algorithm:

| Improvement | Description | Problem Addressed |
|-------------|-------------|-------------------|
| Double DQN | Uses two networks for action selection and evaluation | Reduces overestimation bias |
| Dueling DQN | Separates value and advantage estimation | Better estimation of state values |
| Prioritized Experience Replay | Samples important transitions more frequently | More efficient learning from important experiences |
| Fixed Q-targets | Periodically updates target network | Stabilizes training |

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:62-73](), [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:327-357]()

## Dueling Double DQN with PER

The repository implements a state-of-the-art value-based method that combines multiple improvements to DQN: Dueling architecture, Double Q-learning, Prioritized Experience Replay, and fixed Q-targets.

### Neural Network Architecture

The Dueling DQN architecture separates the estimation of state values and action advantages, allowing the network to learn which states are valuable without having to learn the effect of each action in each state.

```mermaid
graph TD
    subgraph "DDDQNNet Architecture"
        INPUT["Input State<br>(100x120x4)"] --> CONV1["Conv1<br>32 filters, 8x8, stride 4"]
        CONV1 --> ELU1["ELU Activation"]
        ELU1 --> CONV2["Conv2<br>64 filters, 4x4, stride 2"]
        CONV2 --> ELU2["ELU Activation"]
        ELU2 --> CONV3["Conv3<br>128 filters, 4x4, stride 2"]
        CONV3 --> ELU3["ELU Activation"]
        ELU3 --> FLAT["Flatten Layer"]
        
        FLAT --> SPLIT["Split into Two Streams"]
        
        SPLIT --> VFC["Value Stream<br>Fully Connected 512"]
        SPLIT --> AFC["Advantage Stream<br>Fully Connected 512"]
        
        VFC --> VOUT["Value Output<br>Fully Connected 1"]
        AFC --> AOUT["Advantage Output<br>Fully Connected 7"]
        
        VOUT --> COMBINE["Combining Layer<br>Q(s,a) = V(s) + (A(s,a) - mean(A(s)))"]
        AOUT --> COMBINE
        
        COMBINE --> OUTPUT["Q-Values Output"]
    end
```

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:383-499]()

### Prioritized Experience Replay

The implementation uses a custom SumTree data structure for efficient sampling of experiences based on their priority (TD error). This allows the agent to learn more efficiently by focusing on experiences from which it can learn the most.

```mermaid
graph TD
    subgraph "Prioritized Experience Replay"
        MEM["Memory Class"] --> STORE["Store Experience<br>with max priority"]
        MEM --> SAMPLE["Sample Batch<br>based on priorities"]
        MEM --> UPDATE["Update Priorities<br>based on TD error"]
        
        STORE --> TREE["SumTree Data Structure"]
        SAMPLE --> TREE
        UPDATE --> TREE
        
        TREE --> CALC["Calculate Sampling<br>Probabilities"]
        TREE --> WEIGHT["Calculate Importance<br>Sampling Weights"]
        
        subgraph "SumTree Structure"
            ROOT["Root Node<br>(Sum of all priorities)"]
            PARENT["Parent Nodes<br>(Sum of children)"]
            LEAF["Leaf Nodes<br>(Priority values)"]
            DATA["Data Array<br>(Experiences)"]
            
            ROOT --> PARENT
            PARENT --> LEAF
            LEAF --> DATA
        end
    end
```

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:559-787]()

## Training Process

The training process for the Dueling Double DQN with PER involves several key steps:

```mermaid
flowchart TD
    subgraph "Training Process"
        INIT["Initialize Networks<br>DQNetwork & TargetNetwork"] --> PRE["Pretraining Phase<br>Fill memory with random experiences"]
        PRE --> TRAIN["Training Loop"]
        
        TRAIN --> EXP["Step 1: Take action<br>using epsilon-greedy"]
        EXP --> STORE["Step 2: Store experience<br>in PER memory"]
        STORE --> SAMPLE["Step 3: Sample batch<br>based on priorities"]
        SAMPLE --> FEED["Step 4: Feed batch to<br>DQNetwork"]
        FEED --> LOSS["Step 5: Calculate loss<br>with importance sampling weights"]
        LOSS --> BACK["Step 6: Backpropagate<br>and update weights"]
        BACK --> UPDATE["Step 7: Update priorities<br>based on TD error"]
        UPDATE --> TAU["Step 8: Every tau steps<br>update target network"]
        TAU --> DECAY["Step 9: Decay exploration<br>probability"]
        DECAY --> NEXT["Step 10: Move to<br>next state"]
        NEXT --> REPEAT["Repeat until<br>convergence"]
    end
```

### Key Hyperparameters

The implementation uses the following hyperparameters for training:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Learning rate | 0.00025 | Rate at which network weights are updated |
| Gamma | 0.95 | Discount factor for future rewards |
| Epsilon start | 1.0 | Initial exploration probability |
| Epsilon end | 0.01 | Final exploration probability |
| Epsilon decay | 0.00005 | Rate of decay for exploration probability |
| Batch size | 64 | Number of experiences used for training at once |
| Memory size | 100,000 | Number of experiences stored in memory |
| Target update frequency (tau) | 10,000 | Steps between target network updates |

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:327-357]()

## Environment: Doom Deadly Corridor

The implementation uses the Doom "Deadly Corridor" scenario as the testing environment. In this scenario, the agent needs to navigate a corridor with enemies on both sides and reach a green vest at the end of the corridor.

### Environment Configuration

The environment is configured through the `deadly_corridor.cfg` file with the following key settings:

| Setting | Value | Description |
|---------|-------|-------------|
| Screen resolution | 160x120 | Size of the game screen |
| Screen format | GRAY8 | Grayscale format (reduces complexity) |
| Available actions | 7 | Move left/right, turn left/right, move forward/backward, attack |
| Episode timeout | 2100 | Maximum number of steps per episode |
| Death penalty | 100 | Penalty for dying |
| Reward | Change in distance to vest | Proportional to agent's progress toward the vest |

### Frame Preprocessing

Before being fed to the neural network, frames are preprocessed to reduce complexity:

1. **Cropping**: Remove parts with no useful information
2. **Resizing**: Resize to 100x120 pixels
3. **Normalization**: Normalize pixel values to [0,1]
4. **Frame stacking**: Stack 4 consecutive frames to capture motion

```mermaid
graph LR
    subgraph "Frame Preprocessing Pipeline"
        RAW["Raw Frame<br>160x120"] --> CROP["Crop Frame<br>Remove irrelevant parts"]
        CROP --> NORM["Normalize Pixels<br>Scale to [0,1]"]
        NORM --> RESIZE["Resize<br>to 100x120"]
        RESIZE --> STACK["Stack 4 Frames<br>Final shape: 100x120x4"]
    end
```

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:235-247](), [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:278-307](), [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.cfg:1-44]()

## Implementation Components

The implementation consists of the following key components:

```mermaid
graph TD
    subgraph "Implementation Components"
        ENV["Environment<br>Doom Deadly Corridor"] --> PREPROC["Frame Preprocessing<br>Crop, Resize, Normalize, Stack"]
        PREPROC --> DQNET["DQNetwork<br>Dueling Architecture"]
        DQNET --> TRAIN["Training Process<br>Double Q-learning"]
        
        MEM["Memory<br>Prioritized Experience Replay"] --> TRAIN
        TARGET["TargetNetwork<br>Fixed Q-targets"] --> TRAIN
        
        TRAIN --> POLICY["Policy<br>Epsilon-greedy with decay"]
        POLICY --> ACTION["Action Selection"]
        ACTION --> ENV
    end
```

### Class Structure

The implementation is organized around the following key classes and functions:

| Component | Role |
|-----------|------|
| `DDDQNNet` | Neural network class with dueling architecture for both main and target networks |
| `SumTree` | Data structure for efficient prioritized sampling |
| `Memory` | Class that manages experience storage and prioritized sampling |
| `preprocess_frame` | Function that processes raw frames for the network |
| `stack_frames` | Function that stacks multiple frames to capture motion |
| `create_environment` | Function that initializes the Doom environment |

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:383-499](), [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:559-787]()

## Results and Comparison

After training, the Dueling Double DQN with PER agent learns to navigate the corridor, avoiding or killing enemies to reach the vest. The implementation demonstrates how combining multiple improvements to the basic DQN algorithm results in more stable and efficient learning.

The repository documentation notes that this implementation requires approximately 3 hours of training on CPU or 2 days on GPU to achieve optimal performance.

Compared to policy gradient methods (like REINFORCE, A2C, and PPO), value-based methods like DDDQN with PER can be more sample-efficient but may struggle with continuous action spaces. For tasks with discrete action spaces like the Doom environment, value-based methods offer a powerful approach.

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:7-15]()

## Summary

The Dueling Double DQN with PER implementation in this repository represents a state-of-the-art value-based method that combines multiple improvements to the basic DQN algorithm:

1. **Dueling architecture**: Separates value and advantage estimation
2. **Double Q-learning**: Reduces overestimation bias
3. **Prioritized Experience Replay**: Focuses learning on important experiences
4. **Fixed Q-targets**: Stabilizes training

These improvements result in more stable and efficient learning, allowing the agent to successfully learn complex behaviors in challenging environments like the Doom Deadly Corridor scenario.

---

