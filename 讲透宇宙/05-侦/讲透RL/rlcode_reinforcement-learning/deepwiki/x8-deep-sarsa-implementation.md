<!-- source: DeepWiki mcp.deepwiki.com · repo rlcode/reinforcement-learning · extra page Deep SARSA Implementation · fetched 2026-12-07 -->

# Deep SARSA Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py](1-grid-world/6-deep-sarsa/deep_sarsa_agent.py)
- [1-grid-world/6-deep-sarsa/environment.py](1-grid-world/6-deep-sarsa/environment.py)
- [1-grid-world/6-deep-sarsa/save_graph/deep_sarsa_trained.png](1-grid-world/6-deep-sarsa/save_graph/deep_sarsa_trained.png)
- [1-grid-world/6-deep-sarsa/save_model/deep_sarsa_trained.h5](1-grid-world/6-deep-sarsa/save_model/deep_sarsa_trained.h5)
- [1-grid-world/7-reinforce/environment.py](1-grid-world/7-reinforce/environment.py)
- [1-grid-world/7-reinforce/reinforce_agent.py](1-grid-world/7-reinforce/reinforce_agent.py)
- [1-grid-world/7-reinforce/save_graph/reinforce_trained.png](1-grid-world/7-reinforce/save_graph/reinforce_trained.png)

</details>



This page documents the Deep SARSA implementation for the Grid World environment found in the repository. Deep SARSA extends the standard SARSA algorithm by utilizing a neural network to approximate the Q-function, making it suitable for environments with large state spaces where a tabular approach would be impractical.

For information about the basic tabular SARSA implementation, see [SARSA Implementation](#4.2).

## Overview of Deep SARSA

Deep SARSA combines the on-policy TD learning approach of SARSA with neural network function approximation. Unlike traditional SARSA that maintains a table of Q-values for each state-action pair, Deep SARSA uses a neural network to estimate these values, enabling it to generalize across similar states and handle larger state spaces.

The key characteristics of Deep SARSA include:

- **On-policy learning**: Updates are based on actions actually taken by the current policy
- **Neural network function approximation**: Uses a neural network to estimate Q-values
- **Epsilon-greedy exploration**: Balances exploration and exploitation using a decaying epsilon value

```mermaid
graph TD
    subgraph "Deep SARSA Algorithm"
        A["Initialize neural network Q(s,a)"] --> B["Observe state s"]
        B --> C["Select action a using ε-greedy policy"]
        C --> D["Take action a, observe r, s'"]
        D --> E["Select next action a' using ε-greedy policy"]
        E --> F["Update Q-network: target = r + γQ(s',a')"]
        F --> G["s ← s', a ← a'"]
        G --> |"Until episode ends"| B
    end
```

Sources: [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py:57-75]()

## Implementation Architecture

The Deep SARSA implementation consists of two main components:

1. **Environment (Env)**: A 5x5 grid world with obstacles and a goal
2. **Agent (DeepSARSAgent)**: The Deep SARSA agent that learns to navigate the environment

### Agent Architecture

```mermaid
classDiagram
    class DeepSARSAgent {
        -action_space[0,1,2,3,4]
        -action_size
        -state_size
        -discount_factor
        -learning_rate
        -epsilon
        -epsilon_decay
        -epsilon_min
        -model
        +build_model()
        +get_action(state)
        +train_model(state, action, reward, next_state, next_action, done)
    }
    
    class NeuralNetwork {
        +Sequential model
        +Dense(30, input_dim=15, activation='relu')
        +Dense(30, activation='relu')
        +Dense(action_size, activation='linear')
        +compile(loss='mse', optimizer=Adam)
    }
    
    DeepSARSAgent -- NeuralNetwork : uses
```

Sources: [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py:13-45]()

### Neural Network Architecture

The Deep SARSA agent uses a neural network to approximate the Q-function. The network architecture consists of:

- **Input layer**: 15 units (state size)
- **First hidden layer**: 30 units with ReLU activation
- **Second hidden layer**: 30 units with ReLU activation
- **Output layer**: 5 units (action size) with linear activation

```mermaid
graph LR
    subgraph "Neural Network Architecture"
        I["Input Layer (15)"] --> H1["Hidden Layer 1 (30) ReLU"]
        H1 --> H2["Hidden Layer 2 (30) ReLU"]
        H2 --> O["Output Layer (5) Linear"]
    end
```

The neural network is compiled with:
- **Loss function**: Mean Squared Error (MSE)
- **Optimizer**: Adam with learning rate of 0.001

Sources: [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py:36-44]()

## Environment

The Grid World environment is a 5x5 grid where:
- The agent starts at position (0,0)
- There are obstacles at positions (0,1), (1,2), and (2,3)
- The goal is at position (4,4)
- The agent can move in four directions (up, down, left, right) or stay in place

```mermaid
graph TD
    subgraph "Grid World Environment"
        A["Agent-Environment Interaction"]
        B["Env.step(action)"] -- "Returns next_state, reward, done" --> C["Agent"]
        C -- "Selects action" --> B
    end
```

Sources: [1-grid-world/6-deep-sarsa/environment.py:14-240]()

## Algorithm Implementation

The Deep SARSA algorithm is implemented in the `DeepSARSAgent` class. The main training loop follows these steps:

1. **Initialize** a neural network Q(s,a) with random weights
2. **For each episode**:
   - Get initial state s
   - Choose action a from s using epsilon-greedy policy
   - **For each step of the episode**:
     - Take action a, observe reward r and next state s'
     - Choose next action a' from s' using epsilon-greedy policy
     - Calculate target Q-value: `target = r + discount_factor * Q(s',a')`
     - Update Q-network by minimizing loss between predicted and target Q-values
     - Update state and action: s = s', a = a'
     - If s' is terminal, end the episode

The key implementation details include:

### Action Selection (Epsilon-Greedy Policy)

The agent selects actions using an epsilon-greedy policy, which balances exploration and exploitation:

```mermaid
flowchart TD
    A["get_action(state)"] --> B{"Random < epsilon?"}
    B -- "Yes (Explore)" --> C["Choose random action"]
    B -- "No (Exploit)" --> D["Predict Q-values with model"]
    D --> E["Choose action with highest Q-value"]
    C --> F["Return selected action"]
    E --> F
```

Sources: [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py:46-55]()

### Q-Network Update

The Q-network is updated using the SARSA update rule:

```mermaid
flowchart LR
    A["Current Q-value: Q(s,a)"] --> B["Target Q-value"]
    C["Reward (r)"] --> B
    D["Discounted next Q-value: γQ(s',a')"] --> B
    B -- "Loss = (Target - Current)²" --> E["Update network weights"]
```

Sources: [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py:57-75]()

## Training Process

The agent is trained for 1000 episodes. During each episode:

1. The environment is reset to its initial state
2. For each step in the episode:
   - The agent selects an action using epsilon-greedy policy
   - The environment returns the next state, reward, and done flag
   - The agent selects the next action using the same policy
   - The agent updates its Q-network
   - The episode ends when the agent reaches the goal or a maximum number of steps is reached

```mermaid
sequenceDiagram
    participant Agent as DeepSARSAgent
    participant Env as Environment

    loop For each episode
        Env->>Agent: Initial state
        loop Until episode ends
            Agent->>Agent: Select action (epsilon-greedy)
            Agent->>Env: Take action
            Env->>Agent: Return next_state, reward, done
            Agent->>Agent: Select next_action (epsilon-greedy)
            Agent->>Agent: Update Q-network
            alt if done
                Env->>Agent: End episode
            end
        end
    end
```

Sources: [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py:78-118]()

## Key Parameters

The Deep SARSA implementation uses the following parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `discount_factor` | 0.99 | Weight for future rewards (gamma) |
| `learning_rate` | 0.001 | Learning rate for the neural network |
| `epsilon` | 1.0 | Initial exploration rate |
| `epsilon_decay` | 0.9999 | Rate at which epsilon decreases |
| `epsilon_min` | 0.01 | Minimum exploration rate |
| `state_size` | 15 | Size of the state representation |
| `action_size` | 5 | Number of possible actions |
| `episodes` | 1000 | Total number of training episodes |

Sources: [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py:10-28]()

## Code Structure

The implementation consists of two main files:

1. **deep_sarsa_agent.py**: Implements the Deep SARSA agent with a neural network to approximate the Q-function
   - `DeepSARSAgent` class: Contains methods for building the model, selecting actions, and updating the network
   - Training loop: Handles the interaction between the agent and environment

2. **environment.py**: Implements the Grid World environment
   - `Env` class: Manages the grid world state, actions, rewards, and visualization
   - Provides methods for resetting the environment, taking actions, and getting the current state

```mermaid
graph TD
    subgraph "Deep SARSA Code Structure"
        A["main()"] --> B["Create Environment"]
        A --> C["Create DeepSARSAgent"]
        A --> D["Training Loop"]
        
        D --> E["Get action"]
        D --> F["Take step in environment"]
        D --> G["Get next action"]
        D --> H["Train model"]
        
        C --> I["build_model()"]
        C --> E
        C --> G
        C --> H
        
        B --> F
    end
```

Sources: 
- [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py:1-118]()
- [1-grid-world/6-deep-sarsa/environment.py:1-240]()

## Comparison with Other Methods

Deep SARSA differs from other reinforcement learning methods implemented in the repository in several ways:

```mermaid
graph TD
    A["Reinforcement Learning Methods"] --> B["Value-Based Methods"]
    A --> C["Policy-Based Methods"]
    
    B --> D["Tabular Methods"]
    B --> E["Function Approximation"]
    
    D --> F["SARSA"]
    D --> G["Q-Learning"]
    
    E --> H["Deep SARSA"]
    E --> I["DQN"]
    
    C --> J["REINFORCE"]
    C --> K["Actor-Critic"]
    
    F -- "Add neural network" --> H
    G -- "Add neural network" --> I
    
    H -- "On-policy" --- F
    I -- "Off-policy" --- G
```

The key differences between Deep SARSA and other methods are:

| Method | Type | Update Rule | Policy | Function Approximation |
|--------|------|-------------|--------|------------------------|
| SARSA | Value-based | On-policy | Epsilon-greedy | Tabular |
| Deep SARSA | Value-based | On-policy | Epsilon-greedy | Neural Network |
| Q-Learning | Value-based | Off-policy | Epsilon-greedy | Tabular |
| DQN | Value-based | Off-policy | Epsilon-greedy | Neural Network |
| REINFORCE | Policy-based | On-policy | Stochastic Policy | Neural Network |

Sources: 
- [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py:1-118]()
- [1-grid-world/7-reinforce/reinforce_agent.py:1-130]()

## Conclusion

Deep SARSA extends the classical SARSA algorithm by using a neural network to approximate the Q-function, allowing it to handle larger state spaces through generalization. This implementation for the Grid World environment demonstrates:

1. How to use a neural network as a function approximator in reinforcement learning
2. The implementation of an on-policy temporal difference learning method
3. The trade-off between exploration and exploitation using an epsilon-greedy policy

The code structure follows a clean agent-environment interaction pattern, making it a good foundation for understanding more complex deep reinforcement learning algorithms.

---

