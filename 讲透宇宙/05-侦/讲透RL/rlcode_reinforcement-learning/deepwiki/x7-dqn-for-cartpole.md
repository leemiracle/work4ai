<!-- source: DeepWiki mcp.deepwiki.com · repo rlcode/reinforcement-learning · extra page DQN for CartPole · fetched 2026-12-07 -->

# DQN for CartPole

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document explains the implementation of Deep Q-Network (DQN) for the CartPole environment in the reinforcement learning repository. It covers the algorithm structure, neural network architecture, training process, and implementation details. For information about the enhanced Double DQN implementation, see [Double DQN for CartPole](#5.2).

DQN represents a significant advancement in reinforcement learning by applying deep neural networks to approximate Q-values, allowing agents to learn in environments with continuous state spaces that would be impractical for traditional tabular Q-learning methods.

## DQN Algorithm Overview

Deep Q-Network combines Q-learning with deep neural networks to approximate the Q-value function. The CartPole DQN implementation demonstrates this approach in a classic control problem, where the agent must learn to balance a pole upright on a moving cart.

### Key DQN Components

```mermaid
graph TD
    subgraph "DQN Architecture"
        QL["Q-Learning Algorithm"]
        DNN["Deep Neural Network"]
        ER["Experience Replay"]
        TN["Target Network"]
    end
    
    QL --> DNN
    DNN --> ER
    ER --> TN
    TN --> QL
    
    subgraph "Improvements over Q-Learning"
        DNN -.- FA["Function Approximation"]
        ER -.- ST["Stable Training"]
        TN -.- SL["Stabilize Learning Targets"]
    end
```

Sources:
- 2-cartpole/1-dqn

### DQN Agent-Environment Interaction

```mermaid
flowchart LR
    subgraph "DQN Agent"
        QN["Q-Network"]
        TN["Target Network"]
        RM["Replay Memory"]
    end
    
    ENV["CartPole Environment"] -- "State s_t" --> QN
    QN -- "Q(s_t, a)" --> AS["Action Selection (ε-greedy)"]
    AS -- "Action a_t" --> ENV
    ENV -- "Reward r_t, Next State s_t+1" --> RM
    RM -- "Sample (s_t, a_t, r_t, s_t+1)" --> QN
    QN -- "Update Weights" --> QN
    QN -- "Copy Weights\nPeriodically" --> TN
    TN -- "Generate Target Q-values" --> QN
```

Sources:
- 2-cartpole/1-dqn

## Implementation Details

### Code Organization

The DQN implementation for CartPole is structured with a primary agent class that handles state processing, action selection, learning, and model management.

```mermaid
classDiagram
    class DQNAgent {
        +model
        +target_model
        +memory
        +gamma
        +epsilon
        +epsilon_decay
        +epsilon_min
        +learning_rate
        +get_action(state)
        +append_sample(state, action, reward, next_state, done)
        +train_model()
        +update_target_model()
        +build_model()
    }
    
    class Environment {
        +reset()
        +step(action)
        +render()
    }
    
    class ReplayBuffer {
        +append(state, action, reward, next_state, done)
        +sample(batch_size)
        +size()
    }
    
    DQNAgent --> ReplayBuffer : uses
    DQNAgent --> Environment : interacts with
```

Sources:
- 2-cartpole/1-dqn

### Neural Network Architecture

The DQN implementation uses a neural network to approximate the Q-function:

```mermaid
graph TD
    I["Input Layer\n(State: 4 dimensions)"] --> H1["Hidden Layer 1\n(Dense, 24 neurons)"]
    H1 --> H2["Hidden Layer 2\n(Dense, 24 neurons)"]
    H2 --> O["Output Layer\n(2 neurons, one per action)"]
```

Sources:
- 2-cartpole/1-dqn

## Training Process

### Experience Replay

The DQN agent employs experience replay to break correlations between sequential experiences:

```mermaid
flowchart TD
    A["Agent interacts with environment"] --> B["Store experience\n(s_t, a_t, r_t, s_t+1, done_t)"]
    B --> C["Replay Buffer"]
    C --> D["Sample random batch\nof experiences"]
    D --> E["Calculate target Q-values\nusing target network"]
    E --> F["Update Q-network\nvia gradient descent"]
    F --> G["Periodically update\ntarget network weights"]
    G --> A
```

Sources:
- 2-cartpole/1-dqn

### Training Algorithm

The training process follows this pseudocode:

1. Initialize replay memory D to capacity N
2. Initialize Q-network with random weights
3. Initialize target network with same weights as Q-network
4. For each episode:
   - Initialize state s_1
   - For each time step t:
     - Select action a_t using epsilon-greedy policy
     - Execute action a_t, observe reward r_t and next state s_{t+1}
     - Store experience (s_t, a_t, r_t, s_{t+1}, done) in replay memory
     - Sample random mini-batch from replay memory
     - Set target y_j = r_j + γ * max_a' Q'(s_{j+1}, a') (or r_j if terminal)
     - Perform gradient descent step on (y_j - Q(s_j, a_j))²
     - Every C steps, update target network weights

### Hyperparameters

The CartPole DQN implementation uses the following hyperparameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Learning Rate | ~0.001 | Controls neural network update step size |
| Discount Factor (γ) | ~0.99 | Determines importance of future rewards |
| Initial Epsilon | ~1.0 | Starting exploration rate |
| Epsilon Decay | ~0.999 | Rate at which exploration decreases |
| Minimum Epsilon | ~0.01 | Lower bound for exploration rate |
| Replay Memory Size | ~2000 | Number of experiences stored in memory |
| Batch Size | ~32 | Number of experiences sampled for each update |
| Target Update Frequency | ~100 | How often target network is updated |

Sources:
- 2-cartpole/1-dqn

## Evaluation and Performance

### Success Criteria

The CartPole environment is considered solved when the agent achieves an average reward of 195 or more over 100 consecutive episodes.

### Learning Curve

Learning progress typically follows this pattern:

```mermaid
gantt
    title DQN Learning Progress for CartPole
    dateFormat X
    axisFormat %d
    
    section Training Phases
    Initial Exploration (mostly random actions) :a1, 0, 50
    Rapid Learning                              :a2, 50, 100
    Fine-Tuning                                 :a3, 150, 50
    Convergence                                 :a4, 200, 100
    
    section Performance Metrics
    Episode Length      :milestone, m1, 250, 0
    Reward per Episode  :milestone, m2, 250, 0
```

Sources:
- 2-cartpole/1-dqn

## Relationship to Other Implementations

The DQN for CartPole serves as a foundational implementation that is extended by other algorithms in the repository:

```mermaid
graph TD
    DQN["DQN\n(Current Implementation)"] --> DDQN["Double DQN\n(Addresses overestimation bias)"]
    DQN --> PG["Policy Gradient\n(Direct policy optimization)"]
    DQN --> AC["Actor-Critic\n(Combines value and policy methods)"]
    AC --> A3C["A3C\n(Parallel actor-critics)"]
    
    classDef current font-weight:bold, font-style:italic
    class DQN current
```

Sources:
- 2-cartpole/1-dqn
- 2-cartpole/2-double-dqn
- 2-cartpole/3-reinforce
- 2-cartpole/4-actor-critic
- 2-cartpole/5-a3c

## Key Implementation Challenges

1. **Stabilizing Learning**: Using target networks and experience replay to prevent oscillations and divergence
2. **Exploration vs. Exploitation**: Managing the epsilon-greedy policy to ensure adequate exploration
3. **Neural Network Design**: Creating an appropriate network architecture for the state space
4. **Hyperparameter Tuning**: Finding optimal values for learning rate, discount factor, etc.

## Conclusion

The DQN implementation for CartPole demonstrates the transition from tabular methods to deep reinforcement learning approaches. By using a neural network to approximate the Q-function, DQN can effectively learn in environments with continuous state spaces like CartPole. This implementation serves as a stepping stone to more advanced algorithms such as Double DQN, Policy Gradient methods, and Actor-Critic architectures.

---

