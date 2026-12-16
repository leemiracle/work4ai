<!-- source: DeepWiki mcp.deepwiki.com · repo MorvanZhou/Reinforcement-learning-with-tensorflow · extra page Double DQN · fetched 2026-11-13 -->

# Double DQN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/5.1_Double_DQN/RL_brain.py](contents/5.1_Double_DQN/RL_brain.py)

</details>



Double DQN is an improved variant of the basic Deep Q-Network algorithm that addresses the overestimation bias problem in standard Q-learning. This page describes the implementation of Double DQN in this repository, its key components, and how it differs from the basic DQN algorithm. For information about the basic DQN implementation, see [Basic DQN](#2.2.1).

## Purpose and Overview

Double DQN was introduced in the paper ["Deep Reinforcement Learning with Double Q-learning"](https://arxiv.org/abs/1509.06461) by van Hasselt et al. It addresses a fundamental issue in Q-learning where the max operation in the standard Q-learning update can lead to overestimation of Q-values. This implementation provides:

- A complete Double DQN implementation using TensorFlow
- The ability to switch between standard DQN and Double DQN for comparison
- A neural network architecture for Q-value approximation
- Experience replay mechanism for improved learning stability

## Double DQN vs Standard DQN

The key difference between Double DQN and standard DQN lies in how the target Q-values are calculated during the learning process:

```mermaid
graph TD
    subgraph "Standard DQN"
        A1["Current State"] --> B1["Evaluation Network"]
        C1["Next State"] --> D1["Target Network"]
        D1 --> E1["Max Q-Value Selection"]
        E1 --> F1["Q-Target Calculation"]
    end
    
    subgraph "Double DQN"
        A2["Current State"] --> B2["Evaluation Network"]
        C2["Next State"] --> D2["Target Network"]
        C2 --> B2'["Evaluation Network"]
        B2' --> E2["Action Selection\n(argmax)"]
        E2 --> D2
        D2 --> F2["Q-Value for Selected Action"]
        F2 --> G2["Q-Target Calculation"]
    end
```

Sources: [contents/5.1_Double_DQN/RL_brain.py:144-150]()

## Implementation Architecture

The Double DQN implementation follows this architecture:

```mermaid
classDiagram
    class DoubleDQN {
        -n_actions
        -n_features
        -learning_rate
        -gamma
        -epsilon
        -replace_target_iter
        -memory_size
        -batch_size
        -double_q
        -memory
        -learn_step_counter
        +__init__()
        +_build_net()
        +store_transition()
        +choose_action()
        +learn()
    }
    
    DoubleDQN --> "Evaluation Network" : updates
    DoubleDQN --> "Target Network" : periodically copies from eval net
    DoubleDQN --> "Experience Memory" : stores transitions
```

Sources: [contents/5.1_Double_DQN/RL_brain.py:18-33]()

## Network Architecture

The Double DQN implementation uses two identical neural networks:

```mermaid
graph TD
    subgraph "Network Architecture"
        A["Input Layer\n(n_features)"] --> B["Hidden Layer\n(20 units, ReLU)"]
        B --> C["Output Layer\n(n_actions)"]
    end
    
    subgraph "Twin Networks"
        D["Evaluation Network\n(q_eval)"] --- E["Target Network\n(q_next)"]
        F["Parameter Copy\n(every replace_target_iter steps)"] --> E
    end
```

Sources: [contents/5.1_Double_DQN/RL_brain.py:63-96]()

## Core Components

### Initialization and Parameters

The `DoubleDQN` class is initialized with several parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| n_actions | required | Number of possible actions |
| n_features | required | Number of state features |
| learning_rate | 0.005 | Learning rate for the optimizer |
| reward_decay | 0.9 | Discount factor (gamma) |
| e_greedy | 0.9 | Maximum exploration probability |
| replace_target_iter | 200 | Steps between target network updates |
| memory_size | 3000 | Size of experience replay buffer |
| batch_size | 32 | Minibatch size for training |
| e_greedy_increment | None | Increment for epsilon after each learning step |
| double_q | True | Flag to use Double DQN (True) or standard DQN (False) |

Sources: [contents/5.1_Double_DQN/RL_brain.py:18-45]()

### Network Construction

The `_build_net()` method creates two identical neural networks:

1. **Evaluation Network** (`q_eval`): Used for action selection and updated through training
2. **Target Network** (`q_next`): Used for calculating target Q-values, updated periodically

Both networks consist of two fully connected layers:
- Input layer: Size of state features
- Hidden layer: 20 neurons with ReLU activation
- Output layer: Size of action space (Q-values for each action)

Sources: [contents/5.1_Double_DQN/RL_brain.py:63-96]()

### Experience Storage and Replay

The implementation uses experience replay to store transitions and sample them for training:

```mermaid
graph LR
    A["Agent Interaction"] --> B["store_transition(s, a, r, s_)"]
    B --> C["Memory Buffer\n(size: memory_size)"]
    D["learn()"] --> E["Sample Batch\n(size: batch_size)"]
    C --> E
    E --> F["Network Update"]
```

Sources: [contents/5.1_Double_DQN/RL_brain.py:98-104](), [contents/5.1_Double_DQN/RL_brain.py:126-130]()

### Action Selection

Action selection uses an epsilon-greedy approach:

```mermaid
graph TD
    A["Observation"] --> B["Forward Pass\nthrough q_eval"]
    B --> C{"Random < epsilon?"}
    C -->|"Yes"| D["Select action with\nmax Q-value"]
    C -->|"No"| E["Select random action"]
    D --> F["Return action"]
    E --> F
```

Sources: [contents/5.1_Double_DQN/RL_brain.py:106-119]()

## Learning Process

The learning process is the core of the Double DQN implementation and occurs in the `learn()` method:

1. **Periodically update target network** (every `replace_target_iter` steps)
2. **Sample batch** from experience replay memory
3. **Calculate Q-values**:
   - Get Q-values for next states from both networks
   - For Double DQN: 
     - Select actions using evaluation network
     - Get Q-values for those actions from target network
   - For standard DQN:
     - Simply take max Q-value from target network
4. **Calculate target Q-values** using the Bellman equation
5. **Update evaluation network** using mean squared error loss

```mermaid
graph TD
    A["Start learn()"] --> B{"learn_step_counter %\nreplace_target_iter == 0?"}
    B -->|"Yes"| C["Update Target Network"]
    B -->|"No"| D["Sample Batch from Memory"]
    C --> D
    D --> E["Get q_next and q_eval4next"]
    E --> F{"double_q == True?"}
    F -->|"Yes"| G["max_act4next = argmax(q_eval4next)\nselected_q_next = q_next[batch_index, max_act4next]"]
    F -->|"No"| H["selected_q_next = max(q_next)"]
    G --> I["Calculate q_target"]
    H --> I
    I --> J["Update q_eval Network"]
    J --> K["Update epsilon"]
    K --> L["Increment learn_step_counter"]
```

Sources: [contents/5.1_Double_DQN/RL_brain.py:121-158]()

The key Double DQN implementation is in the Q-value selection:

```python
if self.double_q:
    # Double DQN: Select action using evaluation net, get value from target net
    max_act4next = np.argmax(q_eval4next, axis=1)
    selected_q_next = q_next[batch_index, max_act4next]
else:
    # Natural DQN: Simply take maximum Q-value from target network
    selected_q_next = np.max(q_next, axis=1)
```

Sources: [contents/5.1_Double_DQN/RL_brain.py:144-148]()

## Usage Example

To use the Double DQN implementation:

1. **Initialize** the agent with appropriate parameters
2. **Interact** with the environment in a loop:
   - Choose actions using `choose_action()`
   - Execute actions in the environment
   - Store transitions using `store_transition()`
   - Periodically call `learn()`

The implementation allows easy switching between Double DQN and standard DQN by setting the `double_q` parameter to `True` or `False`, respectively.

Sources: [contents/5.1_Double_DQN/RL_brain.py:18-33]()

## Advantages of Double DQN

Double DQN offers several advantages over standard DQN:

1. **Reduced Overestimation Bias**: By decoupling action selection and evaluation, Double DQN reduces the overestimation of Q-values
2. **More Stable Learning**: The more accurate Q-value estimates lead to more stable and reliable learning
3. **Improved Performance**: Often achieves better final performance in many environments

Double DQN serves as a foundation for more advanced DQN variants such as [Dueling DQN](#2.2.3) and [Prioritized Experience Replay DQN](#2.2.4), which build upon its improvements to address other aspects of DQN learning.

---

