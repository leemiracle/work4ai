<!-- source: DeepWiki mcp.deepwiki.com · repo eriklindernoren/ML-From-Scratch · page 5 Reinforcement Learning · fetched 2026-11-19 -->

# Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mlfromscratch/examples/gradient_boosting_classifier.py](mlfromscratch/examples/gradient_boosting_classifier.py)
- [mlfromscratch/examples/xgboost.py](mlfromscratch/examples/xgboost.py)
- [mlfromscratch/reinforcement_learning/deep_q_network.py](mlfromscratch/reinforcement_learning/deep_q_network.py)
- [mlfromscratch/unsupervised_learning/genetic_algorithm.py](mlfromscratch/unsupervised_learning/genetic_algorithm.py)

</details>



This document provides a technical overview of the reinforcement learning implementations in the ML-From-Scratch repository. This page focuses specifically on the Deep Q-Network (DQN) implementation, the primary reinforcement learning algorithm in the repository. For information about other machine learning paradigms, see [Supervised Learning](#3) or [Unsupervised Learning](#4).

## Overview of Reinforcement Learning

Reinforcement Learning (RL) is a machine learning paradigm where an agent learns to make decisions by interacting with an environment. The agent receives rewards or penalties based on its actions and learns to maximize cumulative rewards over time.

```mermaid
flowchart LR
    subgraph "Reinforcement Learning Process"
        A["Agent"] -->|"Action"| E["Environment"]
        E -->|"State"| A
        E -->|"Reward"| A
    end
```

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:8-27]()

## Deep Q-Network Implementation

The repository implements a Deep Q-Network (DQN), a reinforcement learning algorithm that combines Q-learning with deep neural networks. The DQN implementation is located in the `deep_q_network.py` file.

### Architecture and Components

The `DeepQNetwork` class is the main implementation of the DQN algorithm in the repository.

```mermaid
classDiagram
    class DeepQNetwork {
        +epsilon: float
        +gamma: float
        +decay_rate: float
        +min_epsilon: float
        +memory_size: int
        +memory: list
        +env: gym.Env
        +n_states: int
        +n_actions: int
        +model: NeuralNetwork
        +set_model(model)
        -_select_action(state)
        -_memorize(state, action, reward, new_state, done)
        -_construct_training_set(replay)
        +train(n_epochs, batch_size)
        +play(n_epochs)
    }
```

The architecture includes:

1. **Environment Interface**: Uses OpenAI Gym for environment interaction
2. **Memory Replay Buffer**: Stores past experiences for batch learning
3. **Neural Network Model**: Predicts Q-values for state-action pairs
4. **Exploration Strategy**: Implements epsilon-greedy policy

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:8-27](), [mlfromscratch/reinforcement_learning/deep_q_network.py:28-42]()

### DQN Learning Process

The DQN algorithm learns using the following process:

```mermaid
flowchart TD
    subgraph "DQN Learning Algorithm"
        A["Initialize environment<br>and memory buffer"] --> B["Select action<br>using ε-greedy policy"]
        B --> C["Execute action<br>in environment"]
        C --> D["Observe reward<br>and next state"]
        D --> E["Store experience<br>in memory buffer"]
        E --> F["Sample random batch<br>from memory"]
        F --> G["Predict current Q-values<br>and next state Q-values"]
        G --> H["Update Q-values<br>using Bellman equation"]
        H --> I["Train neural network<br>on updated Q-values"]
        I --> J["Decay epsilon value"]
        J --> K{"End of episode?"}
        K -->|"No"| B
        K -->|"Yes"| L{"End of training?"}
        L -->|"No"| B
        L -->|"Yes"| M["Finish training"]
    end
```

Key methods in the implementation:

1. **`_select_action`**: Implements epsilon-greedy policy for action selection
2. **`_memorize`**: Stores experiences in memory buffer
3. **`_construct_training_set`**: Builds training data from experiences
4. **`train`**: Main training loop that orchestrates the learning process

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:44-52](), [mlfromscratch/reinforcement_learning/deep_q_network.py:54-58](), [mlfromscratch/reinforcement_learning/deep_q_network.py:60-87](), [mlfromscratch/reinforcement_learning/deep_q_network.py:89-130]()

### Q-Value Calculation

The core of the DQN algorithm is the Q-value update, which follows the Bellman equation:

```
Q(s,a) = r + γ * max(Q(s',a'))
```

Where:
- `Q(s,a)` is the expected utility of taking action `a` in state `s`
- `r` is the immediate reward
- `γ` (gamma) is the discount factor for future rewards
- `max(Q(s',a'))` is the maximum expected utility from the next state `s'`

In the implementation, this update is performed in the `_construct_training_set` method:

```mermaid
flowchart LR
    subgraph "Q-Value Update Process"
        A["Current state Q-values"] --> B["Select target Q-value<br>for executed action"]
        C["Reward"] --> D["Calculate target:<br>reward + gamma * max(next_Q)"]
        E["Next state Q-values"] --> D
        D --> F["Update target Q-value"]
        B --> F
        F --> G["Train neural network<br>on updated targets"]
    end
```

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:60-87]()

### Memory Replay Mechanism

The DQN uses experience replay to improve learning stability and efficiency:

```mermaid
flowchart TD
    subgraph "Experience Replay Mechanism"
        A["Agent interacts<br>with environment"] --> B["Store experience tuple<br>(s, a, r, s', done)<br>in memory buffer"]
        B --> C["If memory exceeds size limit,<br>remove oldest experience"]
        D["Training phase"] --> E["Sample random batch<br>from memory buffer"]
        E --> F["Construct training data<br>from sampled experiences"]
        F --> G["Train neural network<br>on batch data"]
    end
```

The experience replay breaks the correlation between consecutive training samples, helping to stabilize the learning process.

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:54-58]()

## Usage Example

The DQN implementation can be used to solve reinforcement learning problems like the CartPole environment from OpenAI Gym.

```mermaid
flowchart LR
    subgraph "DQN Usage Example"
        A["Initialize DQN"] --> B["Set neural network model"]
        B --> C["Train agent"]
        C --> D["Test agent performance"]
    end
```

Example usage from the repository:

```python
# Create DQN agent
dqn = DeepQNetwork(env_name='CartPole-v1', epsilon=1.0, gamma=0.9)

# Set neural network model
dqn.set_model(some_neural_network_model)

# Train the agent
dqn.train(n_epochs=500, batch_size=32)

# Watch the trained agent perform
dqn.play(n_epochs=10)
```

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:28-144](), [README.md:147-168]()

## Implementation Details

### Parameters

The DQN implementation uses several parameters to control the learning process:

| Parameter | Description |
|-----------|-------------|
| `env_name` | Name of the OpenAI Gym environment |
| `epsilon` | Initial exploration rate for epsilon-greedy policy |
| `gamma` | Discount factor for future rewards |
| `decay_rate` | Rate at which epsilon decays during training |
| `min_epsilon` | Minimum value for epsilon |
| `memory_size` | Maximum size of the experience replay buffer |

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:9-27](), [mlfromscratch/reinforcement_learning/deep_q_network.py:28-35]()

### Code Structure

The DQN implementation is organized into the following components:

1. **Initialization**: Set up the agent with environment and learning parameters
2. **Model Configuration**: Set the neural network architecture for Q-value prediction
3. **Action Selection**: Choose actions using epsilon-greedy policy
4. **Memory Management**: Store and retrieve experiences
5. **Training**: Update Q-values and train the neural network
6. **Evaluation**: Test the trained agent

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:8-144]()

## Integration with Deep Learning Framework

The DQN implementation integrates with the repository's deep learning framework. The neural network model used for Q-value prediction is constructed using the framework's components.

```mermaid
flowchart TD
    subgraph "Repository Architecture"
        A["Reinforcement Learning"] --> B["DeepQNetwork"]
        C["Deep Learning"] --> D["Neural Network"]
        D --> E["Layers"]
        D --> F["Loss Functions"]
        D --> G["Optimizers"]
        B --> D
    end
```

When using the DQN, you can define a neural network model with the appropriate architecture for the problem. The model is passed to the DQN using the `set_model` method.

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:41-42](), [README.md:306-307]()

## Practical Example: CartPole Environment

The DQN implementation is demonstrated using the CartPole-v1 environment from OpenAI Gym.

### CartPole Problem Description

In the CartPole environment:
- A pole is attached to a cart moving along a track
- The agent must balance the pole by applying forces to the cart
- Actions: Push the cart left or right
- States: Cart position, velocity, pole angle, and angular velocity
- Reward: +1 for each timestep the pole remains upright
- Episode ends when pole angle exceeds a threshold or cart moves out of bounds

### DQN Configuration for CartPole

```mermaid
flowchart TD
    subgraph "DQN Configuration for CartPole"
        A["Environment: CartPole-v1"] --> B["State Space: 4 dimensions<br>(cart position, velocity,<br>pole angle, angular velocity)"]
        A --> C["Action Space: 2 actions<br>(push left, push right)"]
        D["Neural Network Model"] --> E["Input Layer: 4 neurons"]
        D --> F["Hidden Layer: 64 neurons<br>with ReLU activation"]
        D --> G["Output Layer: 2 neurons<br>(Q-values for each action)"]
    end
```

Sources: [README.md:147-168](), [mlfromscratch/reinforcement_learning/deep_q_network.py:37-39]()

## Performance and Limitations

### Performance

- The DQN implementation can successfully learn to balance the CartPole after several hundred training episodes
- Learning is affected by the neural network architecture, hyperparameters, and random initialization

### Limitations

1. **Limited to discrete action spaces**: The current implementation only supports environments with discrete action spaces
2. **Simple neural network architecture**: The example shows a basic neural network; complex environments might require more sophisticated architectures
3. **Single algorithm implementation**: The repository only implements the original DQN algorithm, not more recent variants like Double DQN, Dueling DQN, or Prioritized Experience Replay

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:8-144](), [README.md:306-307]()

## Conclusion

The reinforcement learning implementation in ML-From-Scratch provides a clean, understandable implementation of the Deep Q-Network algorithm. It demonstrates the core concepts of reinforcement learning, including:

1. Agent-environment interaction
2. Value function approximation with neural networks
3. Experience replay for stable learning
4. Exploration-exploitation balance with epsilon-greedy policy

The implementation is designed for educational purposes, prioritizing clarity and understandability over computational efficiency.

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:8-27](), [README.md:3-7]()

---

