<!-- source: DeepWiki mcp.deepwiki.com · repo sweetice/Deep-reinforcement-learning-with-pytorch · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Char00 Conventional Algorithms/Q-learning.py](Char00 Conventional Algorithms/Q-learning.py)
- [Char00 Conventional Algorithms/Sarsa.py](Char00 Conventional Algorithms/Sarsa.py)
- [Char01 DQN/DQN.py](Char01 DQN/DQN.py)
- [Char01 DQN/naiveDQN.py](Char01 DQN/naiveDQN.py)

</details>



## Purpose and Scope

The Deep Reinforcement Learning with PyTorch repository provides implementations of reinforcement learning algorithms ranging from conventional tabular methods to deep reinforcement learning approaches. This repository serves as an educational resource for understanding the progression from basic reinforcement learning techniques to more advanced neural network-based implementations using PyTorch.

For detailed information about specific algorithm implementations, refer to [Conventional Algorithms](#2) and [Deep Q-Networks (DQN)](#3).

## Repository Structure

The repository is organized into chapters, each focusing on a specific category of reinforcement learning algorithms:

```mermaid
flowchart TD
    repo["Deep Reinforcement Learning with PyTorch"]
    conventional["Char00 Conventional Algorithms"]
    dqn["Char01 DQN"]
    
    repo --> conventional
    repo --> dqn
    
    conventional --> q_learning["Q-learning.py"]
    conventional --> sarsa["Sarsa.py"]
    conventional --> gridworld["gridworld.py"]
    
    dqn --> dqn_cartpole["DQN.py (CartPole)"]
    dqn --> dqn_cartpolev0["DQN_CartPole-v0.py"]
    dqn --> dqn_mountaincar["DQN_MountainCar-v0.py"]
    dqn --> naive_dqn["naiveDQN.py"]
    dqn --> mountaincarv1["DQN_mountain_car_v1.py"]
```

Sources: 
- [Char00 Conventional Algorithms/Q-learning.py]()
- [Char00 Conventional Algorithms/Sarsa.py]()
- [Char01 DQN/DQN.py]()
- [Char01 DQN/naiveDQN.py]()

## Algorithm Progression

The repository demonstrates the evolution of reinforcement learning techniques:

1. **Conventional Tabular Methods** - Algorithms that store value functions in tabular format
   - Q-learning - Off-policy temporal difference learning algorithm
   - SARSA (State-Action-Reward-State-Action) - On-policy temporal difference learning algorithm

2. **Deep Reinforcement Learning** - Methods that use neural networks to approximate value functions
   - Deep Q-Networks (DQN) - Deep learning extension of Q-learning with experience replay and target networks
   - DQN variants for different environments (CartPole, MountainCar)

```mermaid
flowchart LR
    subgraph "Algorithmic Progression"
        direction LR
        tabular["Tabular Methods"]
        deep["Deep Methods"]
        
        tabular --> deep
        
        subgraph "Tabular Implementations"
            q["Q-learning<br>Q-learning.py"]
            sarsa["SARSA<br>Sarsa.py"]
        end
        
        subgraph "Deep Implementations"
            naive["Basic DQN<br>naiveDQN.py"]
            cartpole["DQN CartPole<br>DQN.py"]
            mountain["DQN MountainCar<br>DQN_MountainCar-v0.py"]
        end
        
        q --> naive
        sarsa --> q
    end
```

Sources:
- [Char00 Conventional Algorithms/Q-learning.py]()
- [Char00 Conventional Algorithms/Sarsa.py]()
- [Char01 DQN/naiveDQN.py]()
- [Char01 DQN/DQN.py]()

## Core Components

Across all implementations, several core components and patterns are consistently used:

```mermaid
graph TD
    subgraph "Reinforcement Learning Architecture"
        agent["Agent"]
        env["Environment"]
        policy["Policy"]
        value["Value Function"]
        memory["Experience Memory"]
        
        agent -- "action" --> env
        env -- "state, reward" --> agent
        agent -- "uses" --> policy
        agent -- "updates" --> value
        agent -- "stores in" --> memory
        
        subgraph "Tabular Implementation"
            q_table["Q-table<br>q_table in Q-learning.py"]
            eps_greedy_tab["Epsilon-Greedy<br>choose_action() in Q-learning.py"]
        end
        
        subgraph "Deep Implementation"
            neural_net["Neural Network<br>Net class in DQN.py"]
            target_net["Target Network<br>target_net in DQN class"]
            replay["Replay Buffer<br>memory in DQN class"]
            eps_greedy_deep["Epsilon-Greedy<br>choose_action() in DQN class"]
        end
        
        value --- q_table
        value --- neural_net
        policy --- eps_greedy_tab
        policy --- eps_greedy_deep
        memory --- replay
        neural_net --- target_net
    end
```

Sources:
- [Char00 Conventional Algorithms/Q-learning.py:14-20]()
- [Char00 Conventional Algorithms/Q-learning.py:22-29]()
- [Char01 DQN/DQN.py:22-40]()
- [Char01 DQN/DQN.py:45-46]()
- [Char01 DQN/DQN.py:49-50]()
- [Char01 DQN/DQN.py:57-65]()

### Common Elements Across Implementations

| Component | Tabular Implementation | Deep Implementation |
|-----------|------------------------|---------------------|
| **Value Function** | Q-table (pandas DataFrame) | Neural network (PyTorch) |
| **Policy** | Epsilon-greedy with Q-table lookup | Epsilon-greedy with network forward pass |
| **Learning Process** | Direct update of Q-values | Gradient-based optimization of neural network |
| **Exploration** | Epsilon parameter (`EPSILION=0.9`) | Epsilon parameter (`EPISILO=0.9`) |
| **Memory** | None (online updates) | Experience replay buffer |

Sources:
- [Char00 Conventional Algorithms/Q-learning.py:6-12]()
- [Char01 DQN/DQN.py:10-15]()

## Environments

The implementations utilize different environments:

1. **Custom Grid Environment** for conventional algorithms
   - A 1D grid world used by both Q-learning and SARSA implementations
   - Terminal state at the end of the grid
   - Actions: move left or right

2. **OpenAI Gym Environments** for DQN implementations
   - CartPole-v0: Balance a pole on a moving cart
   - MountainCar-v0: Drive a car up a mountain

```mermaid
graph TD
    subgraph "Environments"
        grid["GridWorld<br>get_env_feedback() in Q-learning.py/Sarsa.py"]
        openai["OpenAI Gym Environments<br>gym.make() in DQN.py"]
        
        openai --> cartpole["CartPole-v0<br>env = gym.make('CartPole-v0')"]
        openai --> mountain["MountainCar-v0"]
        
        grid -- "Uses" --> custom_env["Custom Environment Logic<br>update_env()"]
        cartpole -- "Uses" --> gym_env["Standard Gym Interface<br>env.step(), env.reset()"]
        mountain -- "Uses" --> gym_env
    end
```

Sources:
- [Char00 Conventional Algorithms/Q-learning.py:31-46]()
- [Char00 Conventional Algorithms/Q-learning.py:48-59]()
- [Char01 DQN/DQN.py:17-18]()
- [Char01 DQN/DQN.py:119-120]()

## DQN Architecture

The DQN implementation features several key components that extend beyond conventional tabular methods:

```mermaid
flowchart TD
    subgraph "DQN Implementation"
        dqn_class["DQN Class"]
        eval_net["Evaluation Network<br>eval_net"]
        target_net["Target Network<br>target_net"]
        memory_buffer["Replay Buffer<br>memory"]
        
        dqn_class --> eval_net
        dqn_class --> target_net
        dqn_class --> memory_buffer
        
        dqn_class --> choose_action["choose_action()<br>Epsilon-greedy policy"]
        dqn_class --> store_transition["store_transition()<br>Memory management"]
        dqn_class --> learn["learn()<br>Network update"]
        
        choose_action -- "Uses" --> eval_net
        learn -- "Updates" --> eval_net
        learn -- "Periodically copies to" --> target_net
        store_transition -- "Adds to" --> memory_buffer
        learn -- "Samples from" --> memory_buffer
    end
```

Sources:
- [Char01 DQN/DQN.py:42-99]()
- [Char01 DQN/naiveDQN.py:41-98]()

## Implementation Notes

### Target Network Update Frequency
In the DQN implementation, the target network is updated periodically to stabilize learning:

```python
if self.learn_step_counter % Q_NETWORK_ITERATION == 0:
    self.target_net.load_state_dict(self.eval_net.state_dict())
```

This update occurs every `Q_NETWORK_ITERATION=100` steps, preventing the moving target problem common in DQN implementations.

Sources:
- [Char01 DQN/DQN.py:78-80]()

### Experience Replay
DQN implementations use experience replay to break correlations between consecutive samples:

```python
def store_transition(self, state, action, reward, next_state):
    transition = np.hstack((state, [action, reward], next_state))
    index = self.memory_counter % MEMORY_CAPACITY
    self.memory[index, :] = transition
    self.memory_counter += 1
```

This enables random sampling of past experiences during the learning phase, improving stability and efficiency.

Sources:
- [Char01 DQN/DQN.py:69-73]()

## Conclusion

This repository provides a comprehensive progression from basic tabular reinforcement learning methods to deep reinforcement learning implementations. By structuring the code into distinct chapters and maintaining consistent patterns across implementations, it offers an educational resource for understanding both the theoretical foundations and practical implementations of reinforcement learning algorithms.

For more detailed information about specific implementations, refer to the dedicated pages for [Conventional Algorithms](#2) and [Deep Q-Networks (DQN)](#3).

---

