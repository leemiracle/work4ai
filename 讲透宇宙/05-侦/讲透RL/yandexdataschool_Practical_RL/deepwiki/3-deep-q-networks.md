<!-- source: DeepWiki mcp.deepwiki.com · repo yandexdataschool/Practical_RL · page 3 Deep Q-Networks · fetched 2026-12-07 -->

# Deep Q-Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week01_intro/deep_crossentropy_method.ipynb](week01_intro/deep_crossentropy_method.ipynb)
- [week04_approx_rl/homework_pytorch_debug.ipynb](week04_approx_rl/homework_pytorch_debug.ipynb)
- [week04_approx_rl/homework_pytorch_main.ipynb](week04_approx_rl/homework_pytorch_main.ipynb)
- [week04_approx_rl/homework_tf.ipynb](week04_approx_rl/homework_tf.ipynb)
- [week04_approx_rl/seminar_pytorch.ipynb](week04_approx_rl/seminar_pytorch.ipynb)
- [week04_approx_rl/seminar_tf.ipynb](week04_approx_rl/seminar_tf.ipynb)
- [week06_policy_based/reinforce_pytorch.ipynb](week06_policy_based/reinforce_pytorch.ipynb)
- [week06_policy_based/reinforce_tensorflow.ipynb](week06_policy_based/reinforce_tensorflow.ipynb)
- [week08_pomdp/practice_pytorch.ipynb](week08_pomdp/practice_pytorch.ipynb)
- [week08_pomdp/practice_tensorflow.ipynb](week08_pomdp/practice_tensorflow.ipynb)

</details>



Deep Q-Networks (DQN) is a fundamental algorithm in deep reinforcement learning that combines Q-learning with deep neural networks. This page documents the implementation of DQN in the Practical_RL repository, focusing on its application to Atari games like Breakout. For simpler environments using approximate Q-learning, see [Approximate RL Concepts](#2.3).

## DQN Overview

Deep Q-Networks (DQN) is an algorithm developed by DeepMind that achieved human-level performance on Atari games using only raw pixels as input. DQN's key innovations include:

1. Using convolutional neural networks to approximate the Q-function from high-dimensional sensory inputs
2. Experience replay for stable and efficient learning
3. Target networks to reduce correlation between target and predicted Q-values

The implementation in this repository demonstrates these concepts applied to classic Atari games.

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:8-19]()

## Algorithm Components

```mermaid
flowchart TD
    subgraph "DQN Algorithm Components"
        A["Input Processing"] --> B["Q-Network"]
        B --> C["Action Selection"]
        C --> D["Experience Collection"]
        D --> E["Replay Buffer"]
        E --> F["Batch Sampling"]
        F --> G["Loss Computation"]
        G --> H["Network Update"]
        H --> B
        
        I["Target Network"] --> G
        B -- "Periodic Copy" --> I
    end
```

### Environment Preprocessing

Before feeding game frames to the neural network, several preprocessing steps are applied:

1. **Image Conversion**: RGB frames are converted to grayscale and resized to 84×84 pixels
2. **Frame Stacking**: 4 consecutive frames are stacked to provide temporal information
3. **Specific Game Wrappers**:
   - `EpisodicLifeEnv`: Makes each game life a separate episode
   - `FireResetEnv`: Automatically fires to start the game
   - `FrameStackObservation`: Efficiently stacks frames using LazyFrames for memory optimization

The preprocessing pipeline reduces input dimensionality while preserving essential information for learning.

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:343-362](), [week04_approx_rl/homework_pytorch_main.ipynb:384-402](), [week04_approx_rl/homework_pytorch_main.ipynb:410-432]()

### Network Architecture

```mermaid
flowchart TD
    subgraph "Dueling DQN Architecture"
        A["Input State<br>(4×84×84)"] --> B["InputScaler"]
        B --> C["Convolutional<br>Backbone"]
        C --> D["GradScaler"]
        D --> E["Feature Vector"]
        
        E --> F["Value Stream"]
        E --> G["Advantage Stream"]
        
        F --> H["V(s)"]
        G --> I["A(s,a)"]
        
        H --> J["Q-Value Combination"]
        I --> J
        
        J -->|"Q(s,a) = V(s) + A(s,a) - mean(A(s,a'))"| K["Final Q-Values"]
    end
```

The implementation uses a **Dueling DQN** architecture, which separates the estimation of state value and action advantages:

1. **Convolutional Backbone**: Processes visual input through convolutional layers
2. **Value Stream**: Estimates the value of being in a state regardless of actions
3. **Advantage Stream**: Estimates the advantage of each action relative to others
4. **Combined Q-Value**: Q(s,a) = V(s) + A(s,a) - mean(A(s,a'))

This architecture helps learn which states are valuable without having to learn the effect of each action for each state.

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:556-574](), [week04_approx_rl/homework_pytorch_main.ipynb:622-648](), [week04_approx_rl/homework_pytorch_main.ipynb:700-748]()

### Experience Replay

```mermaid
flowchart TD
    subgraph "Experience Replay Mechanism"
        A["Agent Interaction"] -->|"(s, a, r, s', done)"| B["Replay Buffer"]
        B -->|"Random Sample"| C["Batch of Experiences"]
        C --> D["Network Training"]
        D --> A
    end
```

Experience replay is a crucial component that:

1. Stores transitions (state, action, reward, next_state, done) in a buffer
2. Randomly samples batches for training, breaking temporal correlations
3. Enables more efficient use of experiences through multiple updates
4. Improves stability by reducing correlations between consecutive training samples

The implementation uses a `ReplayBuffer` class that manages a fixed-size buffer of experiences.

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:912-929](), [week04_approx_rl/homework_pytorch_main.ipynb:966-1050]()

### Target Networks

Target networks stabilize the training process by keeping a separate copy of the Q-network that is updated less frequently. When computing the target Q-values, the target network is used instead of the online network, which prevents the "moving target" problem.

The target network's parameters are periodically updated by copying from the online network. This implementation performs a direct copy of parameters rather than using soft updates.

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:1300-1309]()

## Training Process

```mermaid
flowchart TD
    subgraph "DQN Training Loop"
        A["Initialize Networks"] --> B["Fill Replay Buffer<br>with Random Actions"]
        B --> C["Main Training Loop"]
        
        subgraph "Main Training Loop"
            D["Collect Experiences<br>with ε-greedy Policy"] --> E["Sample Batch<br>from Replay Buffer"]
            E --> F["Compute TD Loss"]
            F --> G["Update Network<br>Parameters"]
            G --> H["Periodically Update<br>Target Network"]
            H --> D
        end
        
        C --> I["Evaluate Agent<br>Performance"]
    end
```

The training process follows these steps:

1. **Initialization**:
   - Initialize the online and target networks
   - Fill the replay buffer with initial random experiences

2. **Training Loop**:
   - Collect experiences using ε-greedy policy
   - Sample random batches from replay buffer
   - Compute TD loss between target and predicted Q-values
   - Update network parameters using gradient descent
   - Periodically update target network
   - Decay exploration rate (ε) over time

3. **TD Loss Computation**:
   - Predict Q-values for current states
   - Predict next-state Q-values using target network
   - Compute target Q-values: r + γ·max(Q(s',a'))
   - Calculate mean squared error between target and predicted Q-values

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:1194-1238](), [week04_approx_rl/homework_pytorch_main.ipynb:1244-1337](), [week04_approx_rl/homework_pytorch_main.ipynb:1375-1419]()

## Agent Implementation

The `DQNAgent` class encapsulates the model and policy:

1. **Q-Network**: Neural network that approximates the Q-function
2. **ε-greedy Policy**: Balances exploration and exploitation
   - With probability ε: select random action
   - With probability 1-ε: select action with highest Q-value
3. **Forward Pass**: Computes Q-values for given states
4. **Action Selection**: Samples actions based on computed Q-values

The agent's exploration rate (ε) typically starts high and decreases over time as the agent learns more accurate Q-values.

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:794-840](), [week04_approx_rl/homework_pytorch_main.ipynb:862-867]()

## Evaluation and Analysis

DQN performance is evaluated using several metrics:

1. **Mean Reward**: Average reward per episode
2. **TD Loss**: The temporal difference loss during training
3. **Initial State Value**: Maximum Q-value for the initial state
4. **Gradient Norm**: Magnitude of parameter updates

These metrics provide insights into the learning progress and can help identify issues with the training process.

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:1338-1347](), [week04_approx_rl/homework_pytorch_main.ipynb:1348-1374]()

## Implementation Details

### Key Classes and Functions

| Component | Class/Function | Description |
|-----------|---------------|-------------|
| Network Architecture | `ConvBackbone` | Convolutional layers for processing visual input |
|  | `DuelingDqnHead` | Implements value and advantage streams |
|  | `DQNetworkDueling` | Combines network components with scaling |
| Agent | `DQNAgent` | Implements policy and Q-value computation |
| Experience Collection | `play_and_record` | Collects transitions through environment interaction |
| Storage | `ReplayBuffer` | Stores and samples transitions for training |
| Training | `compute_td_loss` | Calculates loss for network updates |

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:622-648](), [week04_approx_rl/homework_pytorch_main.ipynb:700-748](), [week04_approx_rl/homework_pytorch_main.ipynb:794-840](), [week04_approx_rl/homework_pytorch_main.ipynb:966-1050]()

### Optimizations and Enhancements

The implementation includes several optimizations:

1. **Memory Efficiency**:
   - Uses `LazyFrames` to avoid redundant storage of frames
   - Stores observations as uint8 rather than float32

2. **Input Preprocessing**:
   - Grayscale conversion and resizing reduce input dimensionality
   - Frame stacking provides temporal information

3. **Gradient Stability**:
   - `GradScaler` scales gradients for more stable training
   - Target networks reduce moving target problem

4. **Dueling Architecture**:
   - Separates value and advantage estimation for more efficient learning

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:700-738](), [week04_approx_rl/homework_pytorch_main.ipynb:410-466]()

## Extensions and Variations

The DQN algorithm has several extensions and variations that improve upon the original:

1. **Double DQN**: Uses online network to select actions and target network to evaluate them, reducing overestimation bias
2. **Prioritized Experience Replay**: Samples transitions based on TD error magnitude
3. **Dueling DQN**: Separates state value and advantage estimations (implemented in this codebase)
4. **Rainbow DQN**: Combines multiple improvements including the above plus distributional RL and noisy networks

The implementation in this repository focuses on Dueling DQN but allows for incorporating additional enhancements.

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:556-574](), [week04_approx_rl/homework_pytorch_main.ipynb:14-19]()

## References

The implementation is based on several key papers in deep reinforcement learning:

1. Original DQN paper (2013): https://arxiv.org/pdf/1312.5602.pdf
2. Nature DQN paper (2015): https://web.stanford.edu/class/psych209/Readings/MnihEtAlHassibis15NatureControlDeepRL.pdf
3. Rainbow DQN paper (2017): https://arxiv.org/pdf/1710.02298.pdf

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:14-19]()

---

