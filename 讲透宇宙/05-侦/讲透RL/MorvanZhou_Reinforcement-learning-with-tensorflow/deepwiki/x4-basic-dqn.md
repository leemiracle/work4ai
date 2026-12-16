<!-- source: DeepWiki mcp.deepwiki.com · repo MorvanZhou/Reinforcement-learning-with-tensorflow · extra page Basic DQN · fetched 2026-11-13 -->

# Basic DQN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/5_Deep_Q_Network/maze_env.py](contents/5_Deep_Q_Network/maze_env.py)
- [contents/6_OpenAI_gym/RL_brain.py](contents/6_OpenAI_gym/RL_brain.py)

</details>



This page documents the basic Deep Q-Network (DQN) implementation in the repository. DQN is a fundamental value-based reinforcement learning algorithm that uses neural networks to approximate the Q-value function, allowing it to handle high-dimensional state spaces that would be infeasible with traditional tabular methods.

For information about advanced variants of DQN, see [Double DQN](#2.2.2), [Dueling DQN](#2.2.3), and [Prioritized Experience Replay DQN](#2.2.4).

## Algorithm Overview

DQN combines Q-learning with deep neural networks to learn an optimal policy. The algorithm addresses two major challenges in reinforcement learning:

1. **Function approximation**: Using neural networks to estimate Q-values instead of maintaining a table
2. **Training stability**: Using experience replay and a target network to stabilize learning

```mermaid
flowchart TB
    subgraph "DQN Algorithm Flow"
        Start("Initialize networks and\nmemory buffer") --> Loop("For each episode")
        Loop --> Observe("Observe initial state s")
        Observe --> ActionLoop("For each step in episode")
        ActionLoop --> SelectAction("Select action a using ε-greedy policy")
        SelectAction --> ExecuteAction("Execute action a in environment")
        ExecuteAction --> Observe2("Observe reward r and new state s'")
        Observe2 --> Store("Store transition (s,a,r,s') in memory")
        Store --> Sample("Sample random batch from memory")
        Sample --> CalculateTarget("Calculate target Q-values using target network")
        CalculateTarget --> UpdateEval("Update evaluation network")
        UpdateEval --> UpdateTarget("Periodically update target network")
        UpdateTarget --> NextStep("s = s'")
        NextStep --> CheckEpisodeEnd{{"Episode\nended?"}}
        CheckEpisodeEnd --> |"No"| ActionLoop
        CheckEpisodeEnd --> |"Yes"| Loop
    end
```

Sources: [contents/6_OpenAI_gym/RL_brain.py]()

## Implementation Architecture

The implementation consists of a `DeepQNetwork` class with several core components:

```mermaid
classDiagram
    class "DeepQNetwork" {
        +int n_actions
        +int n_features
        +float learning_rate
        +float reward_decay
        +float epsilon
        +int memory_size
        +int batch_size
        +numpy.array memory
        +_build_net()
        +store_transition()
        +choose_action()
        +learn()
    }
    
    class "Evaluation Network" {
        +input: state
        +output: Q-values
        +trainable parameters
    }
    
    class "Target Network" {
        +input: next_state
        +output: target Q-values
        +periodically updated
    }
    
    class "Experience Memory" {
        +store transitions
        +sample batch
    }
    
    "DeepQNetwork" --> "Evaluation Network"
    "DeepQNetwork" --> "Target Network"
    "DeepQNetwork" --> "Experience Memory"
```

Sources: [contents/6_OpenAI_gym/RL_brain.py:19-65]()

## Key Components

### Neural Network Architecture

The implementation uses two identical neural networks:

1. **Evaluation Network**: Used for action selection and is continuously updated
2. **Target Network**: Used for calculating target Q-values, updated periodically to stabilize training

Each network consists of:
- An input layer with size equal to the number of state features
- A hidden layer with 10 neurons and ReLU activation
- An output layer with size equal to the number of possible actions

```mermaid
flowchart LR
    subgraph "Neural Network Architecture"
        Input["Input Layer\n(state features)"] --> Hidden["Hidden Layer\n(10 neurons, ReLU)"]
        Hidden --> Output["Output Layer\n(Q-values for each action)"]
    end
```

Sources: [contents/6_OpenAI_gym/RL_brain.py:66-109]()

### Experience Replay

Experience replay is a crucial component of DQN that helps break correlations between consecutive samples and improves learning stability.

```mermaid
flowchart TD
    subgraph "Experience Replay Mechanism"
        StoreExp["store_transition(s,a,r,s')"] --> Memory[("Memory Buffer\n(size=memory_size)")]
        Memory --> Sample["Sample random batch"]
        Sample --> Learning["Update networks"]
    end
```

- The memory buffer stores transitions as `(s, a, r, s')` tuples
- During learning, random batches are sampled from this buffer
- The memory is implemented as a fixed-size numpy array that overwrites old experiences when full

Sources: [contents/6_OpenAI_gym/RL_brain.py:111-121](), [contents/6_OpenAI_gym/RL_brain.py:141-146]()

### Action Selection (ε-greedy Policy)

The algorithm uses an ε-greedy policy for action selection:

- With probability ε: choose the action with the highest predicted Q-value
- With probability 1-ε: choose a random action
- The value of ε gradually increases from an initial value to `epsilon_max`

Sources: [contents/6_OpenAI_gym/RL_brain.py:123-133](), [contents/6_OpenAI_gym/RL_brain.py:196-198]()

### Learning Process

The learning process occurs after collecting enough experiences:

1. Every `replace_target_iter` steps, copy the evaluation network weights to the target network
2. Sample a batch of transitions from the memory
3. Calculate the target Q-values using the Bellman equation:
   ```
   Q(s,a) = r + γ * max Q(s',a')
   ```
4. Update the evaluation network to minimize the squared error between predicted and target Q-values

```mermaid
flowchart TB
    subgraph "DQN Learning Process"
        Start("Learn step") --> CheckReplace{"learn_step_counter %\nreplace_target_iter == 0?"}
        CheckReplace --> |"Yes"| UpdateTarget["Update target network\nwith eval network params"]
        CheckReplace --> |"No"| SampleBatch["Sample batch from memory"]
        UpdateTarget --> SampleBatch
        SampleBatch --> Forward["Forward pass through\neval and target networks"]
        Forward --> CalculateTarget["Calculate target Q-values:\nQ(s,a) = r + γ * max Q(s',a')"]
        CalculateTarget --> UpdateEval["Update eval network\nthrough backpropagation"]
        UpdateEval --> IncreaseEpsilon["Increase epsilon if needed"]
        IncreaseEpsilon --> End("End learn step")
    end
```

Sources: [contents/6_OpenAI_gym/RL_brain.py:135-198]()

## Implementation Details

### Network Initialization

The neural networks are built using TensorFlow with separate collections for the evaluation and target networks:

- `eval_net_params`: Parameters for the evaluation network
- `target_net_params`: Parameters for the target network

This separation allows for easily copying parameters from one network to the other during training.

Sources: [contents/6_OpenAI_gym/RL_brain.py:66-109]()

### Experience Storage

Transitions are stored in a fixed-size memory buffer implemented as a numpy array. When the buffer is full, new experiences overwrite the oldest ones.

```python
# Memory structure:
# [s0, s1, ..., sn, a, r, s0', s1', ..., sn']
# Where s is the state with n features, a is the action,
# r is the reward, and s' is the next state
```

Sources: [contents/6_OpenAI_gym/RL_brain.py:111-121]()

### Q-Value Calculation

The implementation uses the standard Q-learning update rule with a discount factor (gamma):

| Component | Description |
|-----------|-------------|
| Current state (s) | Input to the evaluation network |
| Action (a) | The action taken from state s |
| Reward (r) | Immediate reward received |
| Next state (s') | Input to the target network |
| Q(s,a) | Q-value for taking action a in state s (from evaluation network) |
| max Q(s',a') | Maximum Q-value for next state (from target network) |
| Target Q-value | r + γ * max Q(s',a') |

Sources: [contents/6_OpenAI_gym/RL_brain.py:147-163]()

### Loss Function and Optimization

The algorithm uses mean squared error loss between predicted and target Q-values:

```
loss = mean((Q_target - Q_eval)²)
```

This loss is then minimized using the RMSProp optimizer.

Sources: [contents/6_OpenAI_gym/RL_brain.py:88-91](), [contents/6_OpenAI_gym/RL_brain.py:190-194]()

## Example Environment: Maze

The repository includes a maze environment for testing the DQN algorithm. The environment consists of:

- A red rectangle representing the agent
- Black rectangles representing "hell" (negative reward)
- A yellow circle representing "paradise" (positive reward)
- Empty spaces representing the ground (neutral)

The agent can move in four directions (up, down, left, right) and receives rewards based on its position.

```mermaid
flowchart LR
    subgraph "DQN-Environment Interaction"
        Agent["DeepQNetwork Agent"] -->|"choose_action(s)"| Action["Action (0-3)"]
        Action -->|"step(action)"| Environment["Maze Environment"]
        Environment -->|"Returns (s', r, done)"| Transition["(s, a, r, s')"]
        Transition -->|"store_transition()"| Agent
        Agent -->|"learn()"| Agent
    end
```

Sources: [contents/5_Deep_Q_Network/maze_env.py:27-129]()

## Practical Usage

To use the DQN implementation:

1. Initialize the environment and get its state and action dimensions
2. Create a `DeepQNetwork` instance with the appropriate parameters
3. For each episode:
   - Reset the environment
   - For each step until the episode ends:
     - Choose an action using the DQN
     - Execute the action in the environment
     - Store the transition
     - Periodically call the `learn()` method
     - Update the current state

The algorithm records the cost history during training, which can be visualized using the `plot_cost()` method.

Sources: [contents/6_OpenAI_gym/RL_brain.py:199-205]()

---

