<!-- source: DeepWiki mcp.deepwiki.com · repo rlcode/reinforcement-learning · extra page Double DQN for CartPole · fetched 2026-12-07 -->

# Double DQN for CartPole

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [2-cartpole/1-dqn/cartpole_dqn.py](2-cartpole/1-dqn/cartpole_dqn.py)
- [2-cartpole/2-double-dqn/cartpole_ddqn.py](2-cartpole/2-double-dqn/cartpole_ddqn.py)
- [2-cartpole/5-a3c/cartpole_a3c.py](2-cartpole/5-a3c/cartpole_a3c.py)
- [3-atari/1-breakout/breakout_ddqn.py](3-atari/1-breakout/breakout_ddqn.py)
- [3-atari/1-breakout/breakout_dqn.py](3-atari/1-breakout/breakout_dqn.py)
- [3-atari/1-breakout/breakout_dueling_ddqn.py](3-atari/1-breakout/breakout_dueling_ddqn.py)
- [3-atari/1-breakout/save_model/breakout_dqn.h5](3-atari/1-breakout/save_model/breakout_dqn.h5)

</details>



## Purpose

This document explains the implementation of Double Deep Q-Network (Double DQN) for the CartPole environment in the reinforcement learning repository. Double DQN is an enhancement of the standard DQN algorithm that addresses the problem of Q-value overestimation. For details on the basic DQN implementation, see [DQN for CartPole](#5.1).

## Double DQN Algorithm Overview

Double DQN improves upon standard DQN by decoupling action selection from action evaluation when computing target Q-values. This modification helps reduce the positive bias in Q-value estimates that occurs in standard DQN, leading to more stable and efficient learning.

### Key Difference from Standard DQN

The core innovation of Double DQN lies in how target Q-values are calculated:

| Algorithm | Target Q-value Calculation |
|-----------|----------------------------|
| Standard DQN | Q_target = r + γ × max_a Q_target(s', a) |
| Double DQN | Q_target = r + γ × Q_target(s', argmax_a Q_main(s', a)) |

In Double DQN, the main network selects the best action, while the target network evaluates that action's value. This separation mitigates overestimation bias.

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:97-112]()
- [2-cartpole/1-dqn/cartpole_dqn.py:98-107]()

### Double DQN vs. Standard DQN Target Calculation

```mermaid
graph TD
    subgraph "Double DQN"
        A1["Next State (s')"] --> B1["Main Network"]
        A1 --> C1["Target Network"]
        B1 --> D1["Action Selection\nargmax_a Q_main(s',a)"]
        D1 --> E1["Best Action a*"]
        C1 --> F1["Action Evaluation\nQ_target(s',a*)"]
        E1 --> F1
        F1 --> G1["Target = r + γ × Q_target(s',a*)"]
    end
    
    subgraph "Standard DQN"
        A2["Next State (s')"] --> C2["Target Network"]
        C2 --> D2["Both Selection & Evaluation\nmax_a Q_target(s',a)"]
        D2 --> G2["Target = r + γ × max_a Q_target(s',a)"]
    end
```

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:101-112]()
- [2-cartpole/1-dqn/cartpole_dqn.py:101-107]()

## CartPole Environment

CartPole is a classic control problem from OpenAI Gym where the agent must balance a pole attached to a cart by moving the cart horizontally.

### Environment Specifications

- **State space**: 4 continuous values
  - Cart Position: [-2.4, 2.4]
  - Cart Velocity
  - Pole Angle: [-12°, 12°] 
  - Pole Angular Velocity

- **Action space**: 2 discrete actions (push left or right)
- **Reward**: +1 for each timestep the pole remains upright
- **Episode termination**: 
  - Pole angle exceeds ±12°
  - Cart position exceeds ±2.4
  - Episode length reaches 500 timesteps

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:120-125]()

## DoubleDQNAgent Implementation

The `DoubleDQNAgent` class implements the Double DQN algorithm for the CartPole environment.

### Agent Architecture

```mermaid
graph TD
    A["DoubleDQNAgent"] --> B["Main Network (model)"]
    A --> C["Target Network (target_model)"]
    A --> D["Replay Memory (deque)"]
    
    B -- "get_action()" --> E["ε-greedy Policy"]
    E --> F["Environment Interaction"]
    F --> G["Experience (s,a,r,s',done)"]
    G --> D
    D -- "train_model()" --> B
    B -- "update_target_model()" --> C
    
    subgraph "Model Architecture"
        B1["Input Layer (4)"] --> B2["Hidden Layer 1 (24)"] 
        B2 --> B3["Hidden Layer 2 (24)"]
        B3 --> B4["Output Layer (2)"]
    end
```

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:17-46]()

### Neural Network Model

The agent uses a neural network with two hidden layers:

```mermaid
graph LR
    A["Input Layer\nState (4)"] --> B["Hidden Layer 1\n24 neurons, ReLU"]
    B --> C["Hidden Layer 2\n24 neurons, ReLU"]
    C --> D["Output Layer\nQ-values (2), Linear"]
```

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:49-59]()

### Hyperparameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `discount_factor` | 0.99 | Future reward discount rate |
| `learning_rate` | 0.001 | Neural network optimizer learning rate |
| `epsilon` | 1.0 (initial) | Exploration rate |
| `epsilon_decay` | 0.999 | Decay factor for exploration rate |
| `epsilon_min` | 0.01 | Minimum exploration rate |
| `batch_size` | 64 | Training batch size |
| `train_start` | 1000 | Minimum memory size before training begins |
| `memory` | deque(maxlen=2000) | Experience replay buffer capacity |

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:26-35]()

### Core Methods

#### Action Selection

The `get_action()` method implements an epsilon-greedy policy:
- With probability ε, choose a random action
- Otherwise, choose the action with the highest Q-value from the main network

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:66-71]()

#### Experience Storage

The `append_sample()` method stores experiences in the replay memory and decreases the exploration rate.

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:74-77]()

#### Double DQN Update

The core Double DQN logic is implemented in the `train_model()` method:

1. Sample a mini-batch from replay memory
2. Get Q-values for current states from the main network
3. Get Q-values for next states from both main and target networks
4. For each sample:
   - For terminal states, target = reward
   - For non-terminal states:
     - Choose best action using main network: `a = np.argmax(target_next[i])`
     - Evaluate action using target network: `target_val[i][a]`
     - Set target: `reward[i] + discount_factor * target_val[i][a]`
5. Update main network weights using the calculated targets

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:80-117]()

#### Target Network Update

The `update_target_model()` method copies weights from the main network to the target network, ensuring stability in the target values.

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:62-63]()
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:157]()

### Training Process

```mermaid
sequenceDiagram
    participant E as CartPole Environment
    participant A as DoubleDQNAgent
    
    Note over A: Initialize networks and memory
    
    loop For each episode
        E->>A: Initial state
        
        loop Until done
            A->>A: Select action using epsilon-greedy
            A->>E: Execute action
            E->>A: Return next_state, reward, done
            A->>A: append_sample(state, action, reward, next_state, done)
            A->>A: train_model()
            Note over A: Update state = next_state
        end
        
        A->>A: update_target_model()
        A->>A: Plot learning curve
        Note over A: Check stopping criterion
    end
```

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:131-175]()

## Performance Evaluation

The agent's performance is evaluated based on:
- Episode score (time steps before failure, max 500)
- Running average of scores (training stops when 10-episode average exceeds 490)
- Memory length
- Exploration rate (epsilon)

A score of 500 indicates optimal performance (pole balanced for the maximum episode length).

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py:158-171]()

## Comparison to Other DQN Variants

This CartPole Double DQN implementation serves as a foundation for more complex DQN variants in the repository, including:

1. The breakout implementations that use convolutional networks for processing image input
2. Dueling DQN, which further improves upon Double DQN by separating state value and action advantage estimation

Sources:
- [3-atari/1-breakout/breakout_ddqn.py:139-147]()
- [3-atari/1-breakout/breakout_dueling_ddqn.py:152-160]()

## Implementation Details

### Main Components

The `cartpole_ddqn.py` file contains:

1. `DoubleDQNAgent` class:
   - Network construction
   - Action selection logic
   - Experience replay mechanism
   - Double DQN update rule
   - Target network synchronization

2. Main execution code:
   - Environment setup
   - Agent initialization
   - Training loop
   - Performance tracking and visualization
   - Model saving

Sources:
- [2-cartpole/2-double-dqn/cartpole_ddqn.py]()

## Conclusion

Double DQN addresses a fundamental limitation of standard DQN by decoupling action selection from action evaluation. This implementation for the CartPole environment demonstrates how this relatively simple modification can lead to more stable learning and better performance. The code structure follows best practices for reinforcement learning implementations, with clear separation between agent logic, environment interaction, and training procedures.

---

