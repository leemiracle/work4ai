<!-- source: DeepWiki mcp.deepwiki.com · repo sweetice/Deep-reinforcement-learning-with-pytorch · page 3 Deep Q-Networks (DQN) · fetched 2026-12-07 -->

# Deep Q-Networks (DQN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Char01 DQN/DQN.py](Char01 DQN/DQN.py)
- [Char01 DQN/DQN_CartPole-v0.py](Char01 DQN/DQN_CartPole-v0.py)
- [Char01 DQN/DQN_MountainCar-v0.py](Char01 DQN/DQN_MountainCar-v0.py)
- [Char01 DQN/naiveDQN.py](Char01 DQN/naiveDQN.py)

</details>



## Purpose and Scope

This document explains the Deep Q-Network (DQN) implementations in the repository. DQN represents a significant advancement over conventional reinforcement learning algorithms by using neural networks to approximate Q-values, enabling agents to learn in environments with continuous state spaces. This page covers the common architecture, implementation details, and variations of DQN implemented in this repository. For information about specific environment implementations, see [DQN for CartPole](#3.1) and [DQN for MountainCar](#3.2).

## DQN Architecture Overview

DQN extends traditional Q-learning by replacing the discrete Q-table with a neural network. The repository implements several key innovations that made DQN successful:

1. **Neural network function approximation**: Use of deep networks to estimate Q-values
2. **Experience replay**: Storage and sampling of past experiences to break correlations
3. **Target network**: Separate network for generating target values to stabilize training
4. **Epsilon-greedy exploration**: Balance between exploration and exploitation

### Core Components Diagram

```mermaid
flowchart TD
    subgraph "DQN_Agent["DQN Agent (DQN class)"]
        eval["eval_net (Q-Network)"]
        target["target_net (Target Network)"]
        memory["memory (Experience Replay)"]
        choose_action["choose_action() method"]
        store_transition["store_transition() method"]
        learn["learn() method"]
    end
    
    env["Environment (gym)"]
    
    env -->|"state"| choose_action
    choose_action -->|"action"| env
    env -->|"reward, next_state"| store_transition
    store_transition -->|"store (s,a,r,s')"| memory
    memory -->|"sample batch"| learn
    learn -->|"update"| eval
    eval -.->|"copy weights every\nQ_NETWORK_ITERATION"| target
```

Sources: [Char01 DQN/DQN.py:42-99](), [Char01 DQN/DQN_CartPole-v0.py:42-98](), [Char01 DQN/naiveDQN.py:41-98]()

## Neural Network Architecture

All DQN implementations in this repository use a similar neural network architecture for function approximation, with minor variations:

```mermaid
flowchart LR
    input["Input Layer\n(NUM_STATES)"] --> fc1["fc1\n(Linear 50)"]
    fc1 --> relu1["ReLU"]
    relu1 --> fc2["fc2\n(Linear 30)"]
    fc2 --> relu2["ReLU"]
    relu2 --> out["out\n(Linear NUM_ACTIONS)"]
```

Sources: [Char01 DQN/DQN.py:23-40](), [Char01 DQN/naiveDQN.py:22-39](), [Char01 DQN/DQN_CartPole-v0.py:31-40]()

## Key Mechanisms

### Experience Replay

Experience replay stores transitions as tuples of `(state, action, reward, next_state)` in a fixed-size memory buffer. When the agent learns, it samples random batches from this buffer, breaking the correlation between consecutive experiences and improving training stability.

```mermaid
flowchart LR
    subgraph "Memory Buffer (np.zeros array)"
        t1["Transition 1"]
        t2["Transition 2"]
        t3["..."]
        tn["Transition N"]
    end
    
    agent["DQN Agent"] --> |"store_transition()"| t2
    t1 -.->|"random sampling"| batch["Batch for Training"]
    t2 -.->|"random sampling"| batch
    tn -.->|"random sampling"| batch
    batch -->|"learn()"| agent
```

Sources: [Char01 DQN/DQN.py:69-73](), [Char01 DQN/naiveDQN.py:68-72]()

### Target Network

The target network is a copy of the evaluation network that gets updated less frequently. This separation stabilizes training by providing a consistent target for the Bellman equation updates.

```python
# Update target network periodically
if self.learn_step_counter % Q_NETWORK_ITERATION == 0:
    self.target_net.load_state_dict(self.eval_net.state_dict())
```

Sources: [Char01 DQN/DQN.py:79-80](), [Char01 DQN/naiveDQN.py:78-79]()

### Action Selection

All implementations use an epsilon-greedy policy for action selection:

```mermaid
flowchart TD
    start["Choose Action"] --> random{"Random <= EPSILON?"}
    random -->|"Yes (Exploitation)"| eval["Use eval_net\nto get best action"]
    random -->|"No (Exploration)"| randact["Choose random action"]
    eval --> finish["Return action"]
    randact --> finish
```

Sources: [Char01 DQN/DQN.py:57-66](), [Char01 DQN/naiveDQN.py:56-65](), [Char01 DQN/DQN_CartPole-v0.py:60-67]()

## Implementation Details

### DQN Class

The `DQN` class is the core implementation that manages:
- Neural network models (evaluation and target)
- Experience replay buffer
- Action selection policy
- Learning algorithm

This table compares the key attributes across implementations:

| Component | DQN.py | DQN_CartPole-v0.py | naiveDQN.py |
|-----------|--------|-------------------|-------------|
| Buffer size | 2000 | 8000 | 20000 |
| Batch size | 128 | 256 | 128 |
| Learning rate | 0.01 | 1e-3 | 0.01 |
| Gamma (discount) | 0.9 | 0.995 | 0.9 |
| Target update | Every 100 steps | Every 100 steps | Every 100 steps |
| Exploration rate | 0.9 | 0.9 (varies) | 0.9 |

Sources: [Char01 DQN/DQN.py:10-15](), [Char01 DQN/naiveDQN.py:10-15](), [Char01 DQN/DQN_CartPole-v0.py:44-49]()

### Learning Algorithm

The `learn()` method implements the DQN update algorithm:

```mermaid
sequenceDiagram
    participant DQN
    participant Memory
    participant EvalNet as eval_net
    participant TargetNet as target_net
    
    Note over DQN: learn() called
    
    alt every Q_NETWORK_ITERATION steps
        DQN->>TargetNet: Copy weights from eval_net
    end
    
    DQN->>Memory: Sample batch of transitions
    DQN->>EvalNet: Forward current states
    EvalNet->>DQN: Current Q-values
    DQN->>TargetNet: Forward next states
    TargetNet->>DQN: Next Q-values
    
    Note over DQN: Compute target Q-values using Bellman equation
    Note over DQN: q_target = batch_reward + GAMMA * q_next.max(1)[0]
    
    DQN->>DQN: Compute loss between q_eval and q_target
    DQN->>EvalNet: Update weights with backpropagation
```

Sources: [Char01 DQN/DQN.py:76-99](), [Char01 DQN/naiveDQN.py:75-98]()

## Implementation Variants

The repository contains several DQN variants tailored to different environments:

### Common Implementation (naiveDQN.py)

The `naiveDQN.py` file contains a basic DQN implementation that serves as a foundation. As noted in the file's first comment, this implementation has limitations because "the reward is always 1", which doesn't provide informative learning signals.

Sources: [Char01 DQN/naiveDQN.py:1-2]()

### CartPole Implementation (DQN.py)

`DQN.py` extends the naive implementation by adding a custom reward function for the CartPole environment:

```python
def reward_func(env, x, x_dot, theta, theta_dot):
    r1 = (env.x_threshold - abs(x))/env.x_threshold - 0.5
    r2 = (env.theta_threshold_radians - abs(theta)) / env.theta_threshold_radians - 0.5
    reward = r1 + r2
    return reward
```

This provides a more informative reward signal that encourages the agent to keep the pole balanced.

Sources: [Char01 DQN/DQN.py:101-105]()

### Enhanced CartPole Implementation (DQN_CartPole-v0.py)

`DQN_CartPole-v0.py` further extends the implementation with:
1. TensorBoard visualization for monitoring training progress
2. More sophisticated batch sampling using PyTorch's `BatchSampler` and `SubsetRandomSampler`
3. Reward normalization for improved training stability

```python
# Reward normalization
reward = (reward - reward.mean()) / (reward.std() + 1e-7)
```

Sources: [Char01 DQN/DQN_CartPole-v0.py:82]()

### MountainCar Implementation (DQN_MountainCar-v0.py)

The MountainCar implementation follows the same core structure as the CartPole implementations but is adapted for the different dynamics of the MountainCar environment. The main differences are in the environment initialization and hyperparameters.

Sources: [Char01 DQN/DQN_MountainCar-v0.py:23-27]()

## Training Process

The training loop is similar across all implementations:

```mermaid
sequenceDiagram
    participant Environment
    participant Agent
    participant Memory
    participant Networks
    
    loop for each episode
        Environment->>Environment: Reset environment
        Environment->>Agent: Initial state
        
        loop until episode ends or max steps
            Agent->>Agent: choose_action() (epsilon-greedy)
            Agent->>Environment: Take action
            Environment->>Agent: next_state, reward, done
            Agent->>Memory: store_transition()
            
            alt Memory has enough samples
                Agent->>Networks: learn()
            end
            
            Agent->>Agent: state = next_state
            alt episode is done
                Note over Agent, Environment: Break inner loop
            end
        end
        
        alt Visualization enabled
            Agent->>Agent: Update plots/logs
        end
    end
```

Sources: [Char01 DQN/DQN.py:107-143](), [Char01 DQN/DQN_CartPole-v0.py:99-118](), [Char01 DQN/DQN_MountainCar-v0.py:99-118]()

## Usage Example

To train a DQN agent on the CartPole environment, you can run:

```bash
python Char01\ DQN/DQN.py
```

The training process will display the environment and plot the accumulated rewards. For the enhanced CartPole implementation with TensorBoard visualization, run:

```bash
python Char01\ DQN/DQN_CartPole-v0.py
```

Then view the training metrics using TensorBoard:

```bash
tensorboard --logdir=./DQN/logs
```

Sources: [Char01 DQN/DQN.py:142-143](), [Char01 DQN/DQN_CartPole-v0.py:119-120]()

## Summary

The DQN implementations in this repository demonstrate how to apply deep reinforcement learning to classical control problems. They showcase the key innovations that made DQN successful:
- Neural network function approximation
- Experience replay
- Target networks
- Epsilon-greedy exploration

These implementations provide a foundation for understanding and extending DQN to more complex environments and problems.

---

