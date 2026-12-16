<!-- source: DeepWiki mcp.deepwiki.com · repo Paulescu/hands-on-rl · page 4 Cart Pole Environment (Q-Learning) · fetched 2026-12-07 -->

# Cart Pole Environment (Q-Learning)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03_cart_pole/README.md](03_cart_pole/README.md)
- [03_cart_pole/requirements.txt](03_cart_pole/requirements.txt)
- [03_cart_pole/src/q_agent.py](03_cart_pole/src/q_agent.py)
- [03_cart_pole/src/utils.py](03_cart_pole/src/utils.py)

</details>



## Purpose and Scope

This document describes the implementation of Q-Learning for the Cart Pole environment, an environment where function approximation becomes necessary for the first time in our reinforcement learning journey. The Cart Pole environment serves as a transition from basic tabular methods (as seen in [Taxi Environment (Q-Learning)](#2)) to function approximation techniques that will form the foundation of deep reinforcement learning.

This section covers:
- The Cart Pole environment and its characteristics
- Parametric Q-Learning with linear function approximation
- Deep Q-Learning with neural networks
- Hyperparameter optimization for deep Q-learning agents

For implementation details of the neural network foundations, see [Neural Network Foundations](#4.1).

## Cart Pole Environment Overview

The Cart Pole environment is a classic control problem from OpenAI Gym where a pole is attached to a cart moving along a frictionless track. The goal is to balance the pole upright by applying forces to the cart.

```mermaid
graph TD
    subgraph "CartPole-v1 Environment"
        CP["Cart Pole Env"] --> |"state[4]"| A["Agent"]
        A --> |"action ∈ {0,1}"| CP
        CP --> |"reward, done"| A
    end
    
    subgraph "State Vector"
        S1["Cart Position"]
        S2["Cart Velocity"]
        S3["Pole Angle"]
        S4["Pole Angular Velocity"]
    end
    
    subgraph "Action Space"
        A1["0: Push Left"]
        A2["1: Push Right"]
    end
```

Sources: [03_cart_pole/src/utils.py:46-57](), [03_cart_pole/README.md:24-25]()

### Environment Properties

| Property | Value | Description |
|----------|-------|-------------|
| State Space | 4-dimensional continuous | Cart position, cart velocity, pole angle, pole angular velocity |
| Action Space | 2 discrete actions | 0: Push left, 1: Push right |
| Reward | +1 per step | Agent receives a reward of 1 for each timestep the pole remains upright |
| Episode Termination | After 500 steps or when pole falls | Episode ends when pole angle > 15° or cart position > 2.4 |
| Success | Keeping pole upright for 500 steps | Maximum episode length indicates a successfully balanced pole |

Sources: [03_cart_pole/src/utils.py:95-97]()

## Q-Learning with Function Approximation

For the Cart Pole environment, traditional tabular Q-learning becomes impractical due to the continuous state space. This section introduces two methods of function approximation:

```mermaid
graph TD
    subgraph "Function Approximation Methods"
        Q["Q-Learning"]
        LFA["Linear Function Approximation"]
        DQN["Deep Q-Network"]
        
        Q --> LFA
        Q --> DQN
        
        LFA --> |"Parametric Q-Learning"| PQ["QAgent with Linear Model"]
        DQN --> |"Deep Q-Learning"| DQ["QAgent with Neural Network"]
    end
```

Sources: [03_cart_pole/README.md:17-25](), [03_cart_pole/src/q_agent.py:1-10]()

## QAgent Architecture

The core component of both parametric and deep Q-learning implementations is the `QAgent` class, which handles interactions with the environment, learning, and policy execution.

```mermaid
classDiagram
    class QAgent {
        +env: gym.Env
        +q_net: nn.Module
        +target_q_net: nn.Module
        +memory: AgentMemory
        +act(state, epsilon): int
        +observe(state, action, reward, next_state, done): None
        +replay(): None
        +save_to_disk(path): None
        +load_from_disk(env, path): QAgent
    }
    
    class AgentMemory {
        +push(state, action, reward, next_state, done): None
        +sample(batch_size): Batch
    }
    
    QAgent --> AgentMemory: uses
```

Sources: [03_cart_pole/src/q_agent.py:42-353]()

### Key Components

1. **Main Networks**:
   - `q_net`: The primary Q-network that estimates action values
   - `target_q_net`: A separate network with the same architecture as `q_net` but updated less frequently for training stability

2. **Experience Replay**:
   - `memory`: Buffer that stores transitions (state, action, reward, next_state, done) for batch learning
   - Helps break correlations between consecutive samples and improves learning stability

3. **Exploration Strategy**:
   - Epsilon-greedy policy with annealing epsilon
   - Balances exploration and exploitation throughout training

4. **State Preprocessing**:
   - Optional state normalization to improve learning
   - Handles reshaping and device placement for tensor operations

Sources: [03_cart_pole/src/q_agent.py:92-146]()

## Learning Process

The Q-Learning process in the Cart Pole environment follows a specific flow:

```mermaid
sequenceDiagram
    participant Env as CartPole Environment
    participant Agent as QAgent
    participant Memory as Experience Memory
    participant QNet as Q Network
    participant Target as Target Q Network
    
    Env->>Agent: state
    Agent->>QNet: Forward pass(state)
    QNet->>Agent: Q values
    Agent->>Env: action (epsilon-greedy)
    Env->>Agent: next_state, reward, done
    Agent->>Memory: store(state, action, reward, next_state, done)
    
    loop Every freq_steps_train steps
        Agent->>Memory: sample batch
        Memory->>Agent: experiences
        Agent->>QNet: update parameters
        
        opt Every freq_steps_update_target steps
            Agent->>Target: copy parameters from QNet
        end
    end
```

Sources: [03_cart_pole/src/q_agent.py:215-313]()

### Learning Algorithm

The core learning algorithm implemented in the `replay()` method uses the following steps:

1. Sample a batch of experiences from memory
2. Compute current Q-values for the sampled states
3. Compute target Q-values using the target network and TD learning
4. Calculate MSE loss between current and target Q-values
5. Update the Q-network parameters through backpropagation

The TD target formula used is:
```
target_q_values = (1 - done_batch) * next_q_values * discount_factor + reward_batch
```

Sources: [03_cart_pole/src/q_agent.py:256-313]()

## Parametric Q-Learning

Parametric Q-Learning uses a linear model to approximate the Q-function.

### Linear Model Implementation

The linear model maps the 4-dimensional state to 2 Q-values (one for each action) using a simple linear transformation. This is the simplest form of function approximation but can be effective for the Cart Pole problem.

```mermaid
graph LR
    subgraph "Linear Q-Agent"
        I["Input Layer (4)"] --> L["Linear Layer"]
        L --> O["Output Layer (2)"]
    end
```

Sources: [03_cart_pole/README.md:84-89](), [03_cart_pole/src/q_agent.py:169-186]()

## Deep Q-Learning

Deep Q-Learning extends parametric Q-Learning by using a neural network to approximate the Q-function.

### Neural Network Implementation

The neural network architecture is flexible, allowing for different numbers and sizes of hidden layers specified through hyperparameters.

```mermaid
graph LR
    subgraph "Deep Q-Network Architecture"
        I["Input Layer (4)"] --> H1["Hidden Layer 1"]
        H1 --> H2["Hidden Layer 2"]
        H2 --> O["Output Layer (2)"]
    end
```

Sources: [03_cart_pole/README.md:91-95](), [03_cart_pole/src/q_agent.py:166-186]()

### Deep Q-Learning Enhancements

The deep Q-learning implementation includes several enhancements for stability:

1. **Experience Replay Buffer**:
   - Stores transitions to break temporal correlations
   - Samples random batches for training

2. **Target Network**:
   - Separate network with identical architecture but updated less frequently
   - Provides stable targets for Q-learning updates

3. **Gradient Clipping**:
   - Prevents large parameter updates that could destabilize learning
   - Controlled by `max_grad_norm` hyperparameter

4. **Warm-up Period**:
   - Training starts only after collecting sufficient experiences
   - Ensures diverse samples for initial batches

Sources: [03_cart_pole/src/q_agent.py:92-146](), [03_cart_pole/src/q_agent.py:256-313]()

## Hyperparameter System

The Cart Pole implementation includes a sophisticated hyperparameter system that allows for customization of various aspects of the learning process.

```mermaid
graph TD
    subgraph "Hyperparameter Categories"
        HP["Hyperparameters"]
        
        HP --> |"Learning"| LHP["Learning Hyperparameters"]
        HP --> |"Exploration"| EHP["Exploration Hyperparameters"]
        HP --> |"Memory"| MHP["Memory Hyperparameters"]
        HP --> |"Network"| NHP["Network Hyperparameters"]
        
        LHP --> LR["learning_rate"]
        LHP --> DF["discount_factor"]
        LHP --> MG["max_grad_norm"]
        
        EHP --> ES["epsilon_start"]
        EHP --> EE["epsilon_end"]
        EHP --> ED["steps_epsilon_decay"]
        
        MHP --> BS["batch_size"]
        MHP --> MS["memory_size"]
        MHP --> WU["n_steps_warm_up_memory"]
        
        NHP --> HL["nn_hidden_layers"]
        NHP --> FTU["freq_steps_update_target"]
        NHP --> FT["freq_steps_train"]
    end
```

Sources: [03_cart_pole/src/q_agent.py:149-164](), [03_cart_pole/src/q_agent.py:356-389]()

### Key Hyperparameters

| Category | Hyperparameter | Purpose |
|----------|----------------|---------|
| Learning | `learning_rate` | Controls the step size in parameter updates |
| Learning | `discount_factor` | Determines the importance of future rewards |
| Learning | `max_grad_norm` | Limits gradient magnitude to prevent instability |
| Exploration | `epsilon_start` | Initial exploration rate for epsilon-greedy policy |
| Exploration | `epsilon_end` | Final exploration rate after annealing |
| Exploration | `steps_epsilon_decay` | Number of steps over which to anneal epsilon |
| Memory | `batch_size` | Number of experiences used in each training step |
| Memory | `memory_size` | Maximum number of experiences stored in replay buffer |
| Memory | `n_steps_warm_up_memory` | Experiences to collect before starting training |
| Network | `nn_hidden_layers` | Sizes of hidden layers in the neural network |
| Network | `freq_steps_update_target` | Frequency of target network updates |
| Network | `freq_steps_train` | Frequency of training updates |

Sources: [03_cart_pole/src/q_agent.py:65-90](), [03_cart_pole/src/q_agent.py:149-164]()

## Training System

The training system orchestrates the agent's learning process and evaluation.

```mermaid
graph LR
    subgraph "Training System"
        T["train()"] --> A["QAgent"]
        A --> |"act()"| CP["CartPole-v1"]
        CP --> |"step()"| A
        A --> |"observe()"| M["AgentMemory"]
        A --> |"replay()"| U["Model Updates"]
        T --> |"Logging"| TB["TensorBoard"]
    end
```

Sources: [03_cart_pole/src/q_agent.py:435-447]()

### Training and Evaluation

The training process includes:

1. **Environment Interaction**:
   - Agent observes state, selects action using epsilon-greedy policy
   - Environment transitions to new state, provides reward

2. **Learning Updates**:
   - Agent stores experiences in memory
   - Periodically samples batches for Q-network updates
   - Updates target network at specified intervals

3. **Evaluation**:
   - Periodically evaluates policy performance
   - Tracks success rate (percentage of episodes reaching max steps)

4. **Monitoring**:
   - TensorBoard integration for tracking loss, rewards, and other metrics
   - Model saving and checkpointing

Sources: [03_cart_pole/src/q_agent.py:311-313](), [03_cart_pole/src/q_agent.py:435-447]()

## Agent Persistence

The system includes mechanisms for saving and loading agents, allowing for:

1. **Model Persistence**:
   - Saves Q-network parameters to disk
   - Stores hyperparameters in JSON format
   - Maintains state normalization statistics

2. **Agent Recovery**:
   - Loads saved models and hyperparameters
   - Reconstructs agent state for evaluation or further training

Sources: [03_cart_pole/src/q_agent.py:314-353]()

## Integration with Other Systems

```mermaid
graph TD
    subgraph "System Integration"
        CP["CartPole-v1"] --> QA["QAgent"]
        QA --> TB["TensorBoard Logging"]
        QA --> MP["Model Persistence"]
        QA --> HPO["Hyperparameter Optimization"]
        
        TB --> VIZ["Visualization"]
        HPO --> OPT["Optuna"]
        OPT --> MLB["MLflow Tracking"]
    end
```

Sources: [03_cart_pole/README.md:97-99]()

The Cart Pole Q-Learning implementation is designed to integrate with:

1. **TensorBoard** for experiment tracking and visualization
2. **Hyperparameter optimization** systems (covered in detail in [Hyperparameter Optimization](#4.4))
3. **Google Colab** for cloud-based training (covered in [Google Colab Integration](#4.5))

This modular approach allows for flexible experimentation and scaling of reinforcement learning models for the Cart Pole environment.

---

