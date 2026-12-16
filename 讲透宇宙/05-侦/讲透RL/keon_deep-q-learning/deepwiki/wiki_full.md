# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ddqn.py](ddqn.py)
- [dqn.py](dqn.py)

</details>



## Purpose and Scope

This document provides an overview of the deep-q-learning repository, a reinforcement learning framework that implements Deep Q-Network (DQN) algorithms for educational purposes. The repository demonstrates two primary algorithm variants: basic DQN and Double DQN (DDQN), both designed to solve the CartPole-v1 control problem from OpenAI Gym.

The framework serves as a minimal implementation for learning Deep Q-Learning concepts, with the entire DQN implementation contained in under 100 lines of code. For detailed documentation of specific algorithm implementations, see [Core Algorithm Implementations](#2). For information about development setup and dependencies, see [Development Setup](#6).

Sources: [README.md:1-23]()

## Repository Structure and File Organization

The repository follows a simple structure focused on algorithm comparison and educational clarity:

### Repository File Architecture

```mermaid
graph TB
    subgraph "Algorithm_Implementations"
        DQN_PY["dqn.py<br/>Basic DQN<br/>1000 episodes"]
        DDQN_PY["ddqn.py<br/>Double DQN<br/>5000 episodes"]
    end
    
    subgraph "Shared_Components"
        DQN_AGENT["DQNAgent class<br/>state_size, action_size<br/>memory, gamma, epsilon"]
        NEURAL_NET["_build_model()<br/>Sequential model<br/>Dense layers"]
        EXPERIENCE["memorize()<br/>act()<br/>replay()"]
    end
    
    subgraph "Environment_Integration"
        CARTPOLE["CartPole-v1<br/>gym.make()"]
        TRAINING_LOOP["Training loop<br/>EPISODES constant"]
    end
    
    subgraph "Persistence"
        MODEL_SAVE["load() / save()<br/>.h5 model files"]
    end
    
    subgraph "Documentation"
        README_MD["README.md<br/>Blog article reference"]
    end
    
    DQN_PY --> DQN_AGENT
    DDQN_PY --> DQN_AGENT
    DQN_AGENT --> NEURAL_NET
    DQN_AGENT --> EXPERIENCE
    DQN_PY --> CARTPOLE
    DDQN_PY --> CARTPOLE
    DQN_PY --> TRAINING_LOOP
    DDQN_PY --> TRAINING_LOOP
    DQN_AGENT --> MODEL_SAVE
    README_MD -.-> DQN_PY
```

Sources: [dqn.py:10-90](), [ddqn.py:13-123](), [README.md:1-23]()

## Core System Architecture

The framework implements a standard Deep Q-Learning architecture with experience replay and epsilon-greedy exploration. Both implementations share the same fundamental `DQNAgent` class structure but differ in their Q-value update mechanisms.

### DQNAgent Class Architecture

```mermaid
graph TB
    subgraph "DQNAgent_Class"
        INIT["__init__()<br/>state_size: int<br/>action_size: int<br/>memory: deque(maxlen=2000)"]
        
        subgraph "Hyperparameters"
            GAMMA["gamma: 0.95<br/>discount rate"]
            EPSILON["epsilon: 1.0 -> 0.01<br/>exploration rate"]
            LEARNING_RATE["learning_rate: 0.001"]
        end
        
        subgraph "Neural_Network"
            BUILD_MODEL["_build_model()<br/>Sequential()<br/>Dense(24, relu)<br/>Dense(24, relu)<br/>Dense(action_size, linear)"]
            MODEL["model: Keras model"]
            TARGET_MODEL["target_model<br/>(DDQN only)"]
        end
        
        subgraph "Core_Methods"
            MEMORIZE["memorize()<br/>store experience tuples"]
            ACT["act()<br/>epsilon-greedy policy"]
            REPLAY["replay()<br/>batch training"]
            SAVE_LOAD["save() / load()<br/>model persistence"]
        end
        
        subgraph "DDQN_Extensions"
            UPDATE_TARGET["update_target_model()<br/>copy weights"]
            HUBER_LOSS["_huber_loss()<br/>robust loss function"]
        end
    end
    
    INIT --> GAMMA
    INIT --> EPSILON
    INIT --> LEARNING_RATE
    INIT --> BUILD_MODEL
    BUILD_MODEL --> MODEL
    BUILD_MODEL --> TARGET_MODEL
    
    MODEL --> ACT
    MODEL --> REPLAY
    MODEL --> SAVE_LOAD
    TARGET_MODEL --> UPDATE_TARGET
    BUILD_MODEL --> HUBER_LOSS
```

Sources: [dqn.py:12-32](), [ddqn.py:15-52]()

## Algorithm Implementation Comparison

The repository provides two distinct implementations that demonstrate the evolution from basic DQN to more stable Double DQN:

| Component | DQN Implementation | DDQN Implementation |
|-----------|-------------------|---------------------|
| **File** | `dqn.py` | `ddqn.py` |
| **Episodes** | `EPISODES = 1000` | `EPISODES = 5000` |
| **Loss Function** | MSE (`loss='mse'`) | Huber Loss (`_huber_loss()`) |
| **Target Network** | Single network | Separate `target_model` |
| **Q-Value Update** | Direct prediction | Target network prediction |
| **Epsilon Decay** | `0.995` | `0.99` |
| **Reward Shaping** | Simple penalty (`-10`) | Complex calculation (`r1 + r2`) |
| **Training Stability** | Unstable (noted in README) | Stable |

Sources: [dqn.py:10](), [ddqn.py:13](), [dqn.py:30-31](), [ddqn.py:50-51](), [dqn.py:20](), [ddqn.py:23](), [dqn.py:79](), [ddqn.py:106-109](), [README.md:21-22]()

## Training Pipeline and Environment Integration

Both implementations follow the same high-level training structure but with different stability mechanisms:

### Training Flow Architecture

```mermaid
flowchart TD
    subgraph "Environment_Setup"
        ENV_MAKE["gym.make('CartPole-v1')"]
        STATE_SIZE["state_size = env.observation_space.shape[0]"]
        ACTION_SIZE["action_size = env.action_space.n"]
    end
    
    subgraph "Agent_Initialization"
        AGENT_INIT["agent = DQNAgent(state_size, action_size)"]
        BATCH_SIZE["batch_size = 32"]
    end
    
    subgraph "Episode_Loop"
        EPISODE_RANGE["for e in range(EPISODES)"]
        ENV_RESET["state = env.reset()"]
        STATE_RESHAPE["np.reshape(state, [1, state_size])"]
    end
    
    subgraph "Step_Loop"
        TIME_RANGE["for time in range(500)"]
        AGENT_ACT["action = agent.act(state)"]
        ENV_STEP["next_state, reward, done, _ = env.step(action)"]
        REWARD_PROCESS["reward processing"]
        MEMORIZE_CALL["agent.memorize()"]
        REPLAY_CALL["agent.replay(batch_size)"]
    end
    
    subgraph "DDQN_Specific"
        UPDATE_TARGET_CALL["agent.update_target_model()"]
    end
    
    ENV_MAKE --> STATE_SIZE
    STATE_SIZE --> ACTION_SIZE
    ACTION_SIZE --> AGENT_INIT
    AGENT_INIT --> EPISODE_RANGE
    EPISODE_RANGE --> ENV_RESET
    ENV_RESET --> STATE_RESHAPE
    STATE_RESHAPE --> TIME_RANGE
    TIME_RANGE --> AGENT_ACT
    AGENT_ACT --> ENV_STEP
    ENV_STEP --> REWARD_PROCESS
    REWARD_PROCESS --> MEMORIZE_CALL
    MEMORIZE_CALL --> REPLAY_CALL
    REPLAY_CALL -.-> UPDATE_TARGET_CALL
```

Sources: [dqn.py:63-90](), [ddqn.py:89-123]()

## Key Technical Characteristics

The framework demonstrates several important Deep Q-Learning concepts:

**Experience Replay**: Both implementations use a `deque(maxlen=2000)` to store and sample experience tuples for training stability.

**Epsilon-Greedy Exploration**: Progressive exploration reduction from `epsilon = 1.0` to `epsilon_min = 0.01` with different decay rates.

**Neural Network Architecture**: Consistent 2-layer fully connected network with 24 hidden units and ReLU activation.

**Model Persistence**: Built-in `load()` and `save()` methods for model checkpoint management.

**CartPole Environment**: Standardized use of `CartPole-v1` enabling direct algorithm comparison.

The DDQN implementation addresses the overestimation bias inherent in basic DQN through target network stabilization and improved loss functions, making it suitable for longer training runs (5000 vs 1000 episodes).

Sources: [dqn.py:16](), [ddqn.py:19](), [dqn.py:18-20](), [ddqn.py:21-23](), [dqn.py:26-29](), [ddqn.py:44-49](), [dqn.py:56-60](), [ddqn.py:82-86]()

---

# Page: Core Algorithm Implementations

# Core Algorithm Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ddqn.py](ddqn.py)
- [dqn.py](dqn.py)
- [dqn_batch.py](dqn_batch.py)

</details>



This document provides a comprehensive overview of the three Deep Q-Learning algorithm implementations in the repository. It covers the architectural design, shared components, and key differences between the basic DQN, Double DQN (DDQN), and batch processing variants. For detailed information about individual implementations, see [DQN Implementation](#2.1), [DDQN Implementation](#2.2), and [DQN Batch Variant](#2.3). For environment integration details, see [Training and Environment Integration](#4).

## Algorithm Overview and Comparison

The repository contains three distinct implementations of Deep Q-Learning algorithms, each with specific architectural choices and optimizations:

| Implementation | File | Primary Features | Training Episodes | Loss Function |
|---|---|---|---|---|
| Basic DQN | `dqn.py` | Single network, standard replay | 1000 | MSE |
| Double DQN | `ddqn.py` | Target network, Huber loss | 5000 | Huber |
| Batch DQN | `dqn_batch.py` | Batch processing, loss monitoring | 1000 | MSE |

### Algorithm Relationship Diagram

```mermaid
graph TB
    subgraph "Core Algorithm Family"
        DQN["DQNAgent (dqn.py)"]
        DDQN["DQNAgent (ddqn.py)"]
        BATCH["DQNAgent (dqn_batch.py)"]
    end
    
    subgraph "Shared Components"
        AGENT_CLASS["DQNAgent Class"]
        MEMORY["deque Memory Buffer"]
        NEURAL_NET["Sequential Neural Network"]
        REPLAY["Experience Replay"]
    end
    
    subgraph "Key Differentiators"
        SINGLE["Single Network"]
        TARGET["Target Network"]
        BATCH_PROC["Batch Processing"]
        HUBER["Huber Loss"]
        MSE["MSE Loss"]
        MONITORING["Loss Monitoring"]
    end
    
    DQN --> AGENT_CLASS
    DDQN --> AGENT_CLASS
    BATCH --> AGENT_CLASS
    
    AGENT_CLASS --> MEMORY
    AGENT_CLASS --> NEURAL_NET
    AGENT_CLASS --> REPLAY
    
    DQN --> SINGLE
    DQN --> MSE
    
    DDQN --> TARGET
    DDQN --> HUBER
    
    BATCH --> BATCH_PROC
    BATCH --> MSE
    BATCH --> MONITORING
```

Sources: [dqn.py:12-22](), [ddqn.py:15-27](), [dqn_batch.py:12-22]()

## Shared Component Architecture

All three implementations share a common `DQNAgent` class structure with consistent core components:

### DQNAgent Class Structure

```mermaid
classDiagram
    class DQNAgent {
        +state_size: int
        +action_size: int
        +memory: deque
        +gamma: float
        +epsilon: float
        +epsilon_min: float
        +epsilon_decay: float
        +learning_rate: float
        +model: Sequential
        +target_model: Sequential
        
        +__init__(state_size, action_size)
        +_build_model() Sequential
        +memorize(state, action, reward, next_state, done)
        +act(state) int
        +replay(batch_size)
        +load(name)
        +save(name)
        +update_target_model()
        +_huber_loss(y_true, y_pred, clip_delta)
    }
    
    class Sequential {
        +add(layer)
        +compile(loss, optimizer)
        +predict(input)
        +fit(X, y, epochs, verbose)
    }
    
    class deque {
        +maxlen: int
        +append(item)
        +sample(batch_size)
    }
    
    DQNAgent --> Sequential : uses
    DQNAgent --> deque : contains
```

Sources: [dqn.py:12-33](), [ddqn.py:15-52](), [dqn_batch.py:12-32]()

### Neural Network Architecture

All implementations use identical neural network architectures with consistent layer configurations:

```mermaid
graph LR
    INPUT["Input Layer<br/>state_size dimensions"]
    HIDDEN1["Dense Layer 1<br/>24 neurons, ReLU"]
    HIDDEN2["Dense Layer 2<br/>24 neurons, ReLU"]
    OUTPUT["Output Layer<br/>action_size neurons, Linear"]
    
    INPUT --> HIDDEN1
    HIDDEN1 --> HIDDEN2
    HIDDEN2 --> OUTPUT
```

The `_build_model()` method creates this architecture consistently across all implementations at [dqn.py:24-32](), [ddqn.py:44-52](), [dqn_batch.py:24-32]().

Sources: [dqn.py:24-32](), [ddqn.py:44-52](), [dqn_batch.py:24-32]()

## Training Pipeline Architecture

### Core Training Flow

```mermaid
flowchart TD
    ENV_STATE["env.reset()"]
    RESHAPE["np.reshape(state, [1, state_size])"]
    ACT_METHOD["agent.act(state)"]
    ENV_STEP["env.step(action)"]
    MEMORIZE["agent.memorize()"]
    REPLAY_CHECK{"len(memory) > batch_size"}
    REPLAY_METHOD["agent.replay(batch_size)"]
    EPISODE_END{"done == True"}
    TARGET_UPDATE["agent.update_target_model()"]
    
    ENV_STATE --> RESHAPE
    RESHAPE --> ACT_METHOD
    ACT_METHOD --> ENV_STEP
    ENV_STEP --> MEMORIZE
    MEMORIZE --> REPLAY_CHECK
    REPLAY_CHECK -->|Yes| REPLAY_METHOD
    REPLAY_CHECK -->|No| ACT_METHOD
    REPLAY_METHOD --> EPISODE_END
    EPISODE_END -->|No| ACT_METHOD
    EPISODE_END -->|Yes| TARGET_UPDATE
```

Sources: [dqn.py:72-88](), [ddqn.py:98-121](), [dqn_batch.py:79-99]()

### Action Selection Strategy

The `act()` method implements epsilon-greedy exploration across all implementations:

```mermaid
graph TD
    START["act(state)"]
    EPSILON_CHECK{"random.rand() <= epsilon"}
    RANDOM_ACTION["random.randrange(action_size)"]
    PREDICT["model.predict(state)"]
    ARGMAX["np.argmax(act_values[0])"]
    
    START --> EPSILON_CHECK
    EPSILON_CHECK -->|True| RANDOM_ACTION
    EPSILON_CHECK -->|False| PREDICT
    PREDICT --> ARGMAX
```

Sources: [dqn.py:37-41](), [ddqn.py:61-65](), [dqn_batch.py:37-41]()

## Key Implementation Differences

### DQN vs DDQN Architecture Comparison

```mermaid
graph TB
    subgraph "Basic DQN (dqn.py)"
        DQN_MODEL["model: Sequential"]
        DQN_PREDICT["model.predict(next_state)"]
        DQN_TARGET["target = reward + gamma * max(Q_values)"]
    end
    
    subgraph "Double DQN (ddqn.py)"
        DDQN_MODEL["model: Sequential"]
        DDQN_TARGET_MODEL["target_model: Sequential"]
        DDQN_PREDICT["target_model.predict(next_state)"]
        DDQN_TARGET_CALC["target = reward + gamma * max(target_Q)"]
        DDQN_UPDATE["update_target_model()"]
    end
    
    subgraph "Batch DQN (dqn_batch.py)"
        BATCH_MODEL["model: Sequential"]
        BATCH_STATES["states = []"]
        BATCH_TARGETS["targets_f = []"]
        BATCH_FIT["model.fit(np.array(states), np.array(targets_f))"]
        BATCH_LOSS["return loss"]
    end
```

Sources: [dqn.py:43-54](), [ddqn.py:67-81](), [dqn_batch.py:43-61]()

### Training Parameters Comparison

| Parameter | DQN | DDQN | Batch DQN |
|---|---|---|---|
| `EPISODES` | 1000 | 5000 | 1000 |
| `epsilon_decay` | 0.995 | 0.99 | 0.995 |
| Loss Function | MSE | Huber | MSE |
| Target Network | No | Yes | No |
| Batch Processing | Sequential | Sequential | Vectorized |

Sources: [dqn.py:10,20](), [ddqn.py:13,23](), [dqn_batch.py:10,20]()

### Replay Method Variations

The `replay()` method implementations differ significantly:

**Basic DQN**: Individual sample processing at [dqn.py:43-54]()
**Double DQN**: Target network utilization with Huber loss at [ddqn.py:67-81]()
**Batch DQN**: Vectorized batch processing with loss tracking at [dqn_batch.py:43-61]()

### Loss Function Implementation

The DDQN implementation includes a custom Huber loss function:

```mermaid
graph TD
    HUBER_INPUT["_huber_loss(y_true, y_pred, clip_delta=1.0)"]
    ERROR_CALC["error = y_true - y_pred"]
    CONDITION{"abs(error) <= clip_delta"}
    SQUARED["squared_loss = 0.5 * error²"]
    QUADRATIC["quadratic_loss = 0.5 * clip_delta² + clip_delta * (abs(error) - clip_delta)"]
    RETURN["return mean(tf.where(condition, squared_loss, quadratic_loss))"]
    
    HUBER_INPUT --> ERROR_CALC
    ERROR_CALC --> CONDITION
    CONDITION -->|True| SQUARED
    CONDITION -->|False| QUADRATIC
    SQUARED --> RETURN
    QUADRATIC --> RETURN
```

Sources: [ddqn.py:35-42]()

---

# Page: DQN Implementation

# DQN Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dqn.py](dqn.py)

</details>



## Purpose and Scope

This document covers the basic Deep Q-Network (DQN) implementation found in [dqn.py](). This implementation provides a foundational Q-learning agent that uses a neural network to approximate Q-values for reinforcement learning tasks. The implementation includes core DQN features such as experience replay, epsilon-greedy exploration, and neural network-based value function approximation.

For information about the improved Double DQN variant that addresses overestimation bias, see [DDQN Implementation](#2.2). For the batch-processing focused variant, see [DQN Batch Variant](#2.3).

## Agent Architecture

The DQN implementation centers around the `DQNAgent` class, which encapsulates all the core functionality needed for deep reinforcement learning.

### DQNAgent Class Structure

```mermaid
classDiagram
    class DQNAgent {
        +int state_size
        +int action_size
        +deque memory
        +float gamma
        +float epsilon
        +float epsilon_min
        +float epsilon_decay
        +float learning_rate
        +Sequential model
        +__init__(state_size, action_size)
        +_build_model() Sequential
        +memorize(state, action, reward, next_state, done)
        +act(state) int
        +replay(batch_size)
        +load(name)
        +save(name)
    }
    
    class Sequential {
        +predict(state)
        +fit(state, target_f, epochs, verbose)
        +load_weights(name)
        +save_weights(name)
    }
    
    class deque {
        +append(experience)
        +maxlen: 2000
    }
    
    DQNAgent --> Sequential : "uses"
    DQNAgent --> deque : "contains"
```

**Sources:** [dqn.py:12-22]()

The agent initialization establishes key hyperparameters that control learning behavior:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `gamma` | 0.95 | Discount rate for future rewards |
| `epsilon` | 1.0 | Initial exploration rate |
| `epsilon_min` | 0.01 | Minimum exploration rate |
| `epsilon_decay` | 0.995 | Exploration decay per episode |
| `learning_rate` | 0.001 | Neural network learning rate |
| `memory` maxlen | 2000 | Experience replay buffer size |

**Sources:** [dqn.py:16-21]()

## Neural Network Model

The neural network architecture implements a simple feedforward network for Q-value approximation.

### Network Architecture

```mermaid
graph TD
    Input["Input Layer<br/>state_size dimensions"] --> Hidden1["Dense Layer 1<br/>24 neurons<br/>ReLU activation"]
    Hidden1 --> Hidden2["Dense Layer 2<br/>24 neurons<br/>ReLU activation"]
    Hidden2 --> Output["Output Layer<br/>action_size neurons<br/>Linear activation"]
    
    subgraph "Configuration"
        Loss["Loss Function: MSE"]
        Optimizer["Optimizer: Adam<br/>lr=0.001"]
    end
    
    Output --> Loss
    Loss --> Optimizer
```

**Sources:** [dqn.py:24-32]()

The `_build_model()` method constructs this architecture using Keras Sequential API. The network takes state observations as input and outputs Q-values for each possible action. The linear activation in the output layer allows for unbounded Q-value estimates.

**Sources:** [dqn.py:24-32]()

## Experience Replay System

Experience replay is implemented through the `memory` deque and the `replay()` method, providing stable learning by breaking correlation between consecutive experiences.

### Experience Storage and Sampling

```mermaid
flowchart LR
    Experience["Experience Tuple<br/>(state, action, reward, next_state, done)"] --> Memory["deque memory<br/>maxlen=2000"]
    Memory --> Sample["random.sample()<br/>batch_size=32"]
    Sample --> Minibatch["Training Minibatch"]
    
    subgraph "Memory Management"
        FIFO["First In, First Out<br/>Automatic Overflow"]
    end
    
    Memory --> FIFO
```

**Sources:** [dqn.py:34-35](), [dqn.py:43-44]()

The `memorize()` method stores experience tuples containing the full state transition information needed for Q-learning updates. The circular buffer automatically discards old experiences when the maximum capacity is reached.

**Sources:** [dqn.py:34-35]()

### Training Process

The `replay()` method implements the core Q-learning update using sampled experiences:

1. **Target Calculation**: For non-terminal states, the target is `reward + gamma * max(Q(next_state))`. For terminal states, the target is just the reward.
2. **Q-Value Update**: The target Q-value for the taken action is updated while keeping other action values unchanged.
3. **Network Training**: The model is trained on the modified target vector using a single epoch.

**Sources:** [dqn.py:43-54]()

## Action Selection Strategy

The agent uses epsilon-greedy exploration to balance exploration and exploitation.

### Epsilon-Greedy Implementation

```mermaid
flowchart TD
    State["Current State"] --> Random{"Random < epsilon?"}
    Random -->|Yes| Explore["Random Action<br/>random.randrange(action_size)"]
    Random -->|No| Exploit["Greedy Action<br/>argmax(model.predict(state))"]
    
    Explore --> Action["Selected Action"]
    Exploit --> Action
    
    subgraph "Epsilon Decay"
        EpsilonUpdate["epsilon *= epsilon_decay<br/>if epsilon > epsilon_min"]
    end
    
    Action --> EpsilonUpdate
```

**Sources:** [dqn.py:37-41](), [dqn.py:53-54]()

The `act()` method implements this strategy by comparing a random number to the current epsilon value. Epsilon decays after each replay step, gradually shifting from exploration to exploitation as training progresses.

**Sources:** [dqn.py:37-41]()

## Training Loop

The main training loop integrates environment interaction with agent learning.

### Episode Structure

```mermaid
sequenceDiagram
    participant Env as "gym.make('CartPole-v1')"
    participant Agent as "DQNAgent"
    participant Memory as "agent.memory"
    
    loop Episodes (1000)
        Env->>Agent: reset() -> initial_state
        loop Time Steps (max 500)
            Agent->>Agent: act(state) -> action
            Agent->>Env: step(action)
            Env->>Agent: next_state, reward, done
            Agent->>Memory: memorize(transition)
            alt Memory Size > batch_size
                Agent->>Agent: replay(batch_size)
            end
            alt done
                break Episode Complete
            end
        end
    end
```

**Sources:** [dqn.py:72-88](), [dqn.py:10]()

### Key Training Parameters

| Parameter | Value | Location |
|-----------|-------|----------|
| `EPISODES` | 1000 | [dqn.py:10]() |
| `batch_size` | 32 | [dqn.py:70]() |
| Max time steps | 500 | [dqn.py:75]() |
| Terminal reward penalty | -10 | [dqn.py:79]() |

**Sources:** [dqn.py:10](), [dqn.py:70](), [dqn.py:75](), [dqn.py:79]()

The training loop applies a negative reward (-10) for terminal states to encourage longer episodes. Experience replay only begins once the memory buffer contains more experiences than the batch size.

## Model Persistence

The implementation provides simple model persistence through weight saving and loading.

### Persistence Methods

```mermaid
graph LR
    subgraph "Save Operations"
        ModelWeights["model.save_weights(name)"] --> HDF5File["*.h5 file"]
    end
    
    subgraph "Load Operations"
        HDF5Load["*.h5 file"] --> LoadWeights["model.load_weights(name)"]
    end
    
    Agent["DQNAgent"] --> ModelWeights
    LoadWeights --> Agent
```

**Sources:** [dqn.py:56-60]()

The `save()` and `load()` methods wrap Keras model weight persistence functionality. The commented code in the main execution block suggests periodic saving every 10 episodes and loading pre-trained weights.

**Sources:** [dqn.py:56-60](), [dqn.py:68](), [dqn.py:89-90]()

## Usage and Configuration

### Environment Setup

The implementation is configured for the CartPole-v1 environment with automatic state and action space detection:

```python
env = gym.make('CartPole-v1')
state_size = env.observation_space.shape[0]  # 4 for CartPole
action_size = env.action_space.n             # 2 for CartPole
```

**Sources:** [dqn.py:64-66]()

### State Preprocessing

States are reshaped for neural network compatibility using `np.reshape(state, [1, state_size])` to create batch dimensions expected by Keras models.

**Sources:** [dqn.py:74](), [dqn.py:80]()

This basic DQN implementation provides a foundation for understanding deep reinforcement learning concepts, though it may suffer from overestimation bias that the DDQN variant addresses.

---

# Page: DDQN Implementation

# DDQN Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ddqn.py](ddqn.py)

</details>



This document covers the Double Deep Q-Network (DDQN) algorithm implementation found in [ddqn.py](). The DDQN implementation addresses stability issues present in the basic DQN algorithm by utilizing a target network architecture and improved loss functions. For information about the basic DQN implementation, see [DQN Implementation](#2.1). For batch processing variants, see [DQN Batch Variant](#2.3).

## Architecture Overview

The DDQN implementation enhances the standard DQN approach through key architectural improvements: dual neural networks, Huber loss optimization, and stabilized target updates. The implementation maintains the same external interface as the basic DQN while providing superior training stability.

**DDQN Core Architecture**
```mermaid
graph TB
    subgraph "DQNAgent Class (ddqn.py)"
        AGENT[DQNAgent]
        MAIN["model (main network)"]
        TARGET["target_model (target network)"]
        MEMORY["memory (deque)"]
        PARAMS["hyperparameters"]
    end
    
    subgraph "Neural Network Architecture"
        INPUT["Input Layer (state_size)"]
        HIDDEN1["Dense Layer 1 (24 neurons, ReLU)"]
        HIDDEN2["Dense Layer 2 (24 neurons, ReLU)"]
        OUTPUT["Output Layer (action_size, Linear)"]
    end
    
    subgraph "Loss and Optimization"
        HUBER["_huber_loss()"]
        ADAM["Adam Optimizer"]
    end
    
    AGENT --> MAIN
    AGENT --> TARGET
    AGENT --> MEMORY
    AGENT --> PARAMS
    
    MAIN --> INPUT
    TARGET --> INPUT
    INPUT --> HIDDEN1
    HIDDEN1 --> HIDDEN2
    HIDDEN2 --> OUTPUT
    
    MAIN --> HUBER
    TARGET --> HUBER
    HUBER --> ADAM
```

Sources: [ddqn.py:15-27](), [ddqn.py:44-52]()

## DQNAgent Class Structure

The `DQNAgent` class serves as the central component implementing the DDQN algorithm. Despite its name, this class in [ddqn.py]() implements Double DQN functionality rather than basic DQN.

### Initialization Parameters

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `state_size` | Constructor arg | Dimensionality of environment state space |
| `action_size` | Constructor arg | Number of possible actions |
| `gamma` | 0.95 | Discount factor for future rewards |
| `epsilon` | 1.0 | Initial exploration rate |
| `epsilon_min` | 0.01 | Minimum exploration rate |
| `epsilon_decay` | 0.99 | Exploration rate decay factor |
| `learning_rate` | 0.001 | Neural network learning rate |

### Dual Network Architecture

The key innovation of DDQN is the separation of action selection and value estimation through two networks:

**Dual Network System**
```mermaid
graph LR
    STATE["Current State"]
    
    subgraph "Main Network (model)"
        MAIN_NET["Neural Network"]
        ACTION_SELECT["Action Selection"]
    end
    
    subgraph "Target Network (target_model)"
        TARGET_NET["Neural Network (frozen)"]
        VALUE_EST["Value Estimation"]
    end
    
    subgraph "Training Process"
        REPLAY["Experience Replay"]
        UPDATE["Target Update"]
    end
    
    STATE --> MAIN_NET
    STATE --> TARGET_NET
    
    MAIN_NET --> ACTION_SELECT
    TARGET_NET --> VALUE_EST
    
    ACTION_SELECT --> REPLAY
    VALUE_EST --> REPLAY
    
    REPLAY --> MAIN_NET
    UPDATE --> TARGET_NET
```

Sources: [ddqn.py:25-27](), [ddqn.py:54-56]()

## Huber Loss Implementation

The DDQN implementation uses Huber loss instead of mean squared error, providing better gradient stability during training. The `_huber_loss` method implements a custom loss function that combines the benefits of both L1 and L2 losses.

### Huber Loss Function Behavior

The Huber loss function switches between quadratic and linear loss based on the error magnitude:

```mermaid
graph TD
    ERROR["error = y_true - y_pred"]
    CONDITION["abs(error) <= clip_delta?"]
    SQUARED["squared_loss = 0.5 * error²"]
    QUADRATIC["quadratic_loss = 0.5 * clip_delta² + clip_delta * (abs(error) - clip_delta)"]
    RESULT["Return mean loss"]
    
    ERROR --> CONDITION
    CONDITION -->|Yes| SQUARED
    CONDITION -->|No| QUADRATIC
    SQUARED --> RESULT
    QUADRATIC --> RESULT
```

Sources: [ddqn.py:35-42]()

## Core Methods

### Action Selection (`act`)

The `act` method implements epsilon-greedy action selection using the main network:

- Explores randomly with probability `epsilon`
- Exploits by selecting action with highest Q-value prediction
- Uses `model.predict()` for Q-value estimation

Sources: [ddqn.py:61-65]()

### Experience Storage (`memorize`)

The `memorize` method stores experience tuples in a replay buffer:
- Maintains a deque with maximum length of 2000 experiences
- Stores `(state, action, reward, next_state, done)` tuples
- Enables experience replay for stable learning

Sources: [ddqn.py:58-59]()

### Target Network Updates (`update_target_model`)

The `update_target_model` method synchronizes the target network with the main network:
- Copies all weights from `model` to `target_model`
- Called after each episode completion
- Provides stable targets for Q-learning updates

Sources: [ddqn.py:54-56](), [ddqn.py:115]()

## Training Process

### Experience Replay (`replay`)

The `replay` method implements the core DDQN learning algorithm with target network stabilization:

**DDQN Replay Process**
```mermaid
graph TD
    SAMPLE["Sample minibatch from memory"]
    PREDICT["Predict Q-values with main model"]
    
    subgraph "Target Calculation"
        DONE_CHECK["Episode done?"]
        IMMEDIATE["target = reward"]
        TARGET_PRED["Predict next Q-values with target_model"]
        BELLMAN["target = reward + gamma * max(target_Q)"]
    end
    
    FIT["Fit model with updated targets"]
    EPSILON["Decay epsilon"]
    
    SAMPLE --> PREDICT
    PREDICT --> DONE_CHECK
    DONE_CHECK -->|Yes| IMMEDIATE
    DONE_CHECK -->|No| TARGET_PRED
    TARGET_PRED --> BELLMAN
    IMMEDIATE --> FIT
    BELLMAN --> FIT
    FIT --> EPSILON
```

### Key DDQN Improvements

The implementation demonstrates several improvements over basic DQN:

1. **Target Network Stabilization**: Line [ddqn.py:75]() uses `target_model.predict()` instead of `model.predict()` for next state values
2. **Periodic Target Updates**: Target network weights are updated after each episode [ddqn.py:115]()
3. **Huber Loss**: More stable gradients compared to MSE loss [ddqn.py:50]()

Sources: [ddqn.py:67-81]()

## Training Loop Integration

### Environment Integration

The main training loop demonstrates integration with OpenAI Gym's CartPole-v1 environment:

- **State Processing**: States are reshaped to `[1, state_size]` format for neural network input
- **Custom Reward Shaping**: Implements distance-based reward calculation for CartPole
- **Episode Management**: Handles episode termination and agent memory updates

### Custom Reward Function

The implementation includes a custom reward shaping mechanism for CartPole:

```python
r1 = (env.x_threshold - abs(x)) / env.x_threshold - 0.8
r2 = (env.theta_threshold_radians - abs(theta)) / env.theta_threshold_radians - 0.5
reward = r1 + r2
```

This reward structure encourages the agent to maintain the cart position and pole angle within acceptable bounds.

Sources: [ddqn.py:106-109]()

## Model Persistence

The `DQNAgent` class provides methods for saving and loading trained models:

- `save(name)`: Saves model weights to specified file path
- `load(name)`: Loads model weights from specified file path
- Integration with `.h5` file format for Keras model persistence

Sources: [ddqn.py:82-86]()

## Configuration and Hyperparameters

The implementation uses the following key configuration values:

- **Training Episodes**: 5000 episodes maximum [ddqn.py:13]()
- **Batch Size**: 32 experiences per training step [ddqn.py:96]()
- **Memory Buffer**: 2000 experience capacity [ddqn.py:19]()
- **Network Architecture**: Two hidden layers with 24 neurons each [ddqn.py:47-48]()

Sources: [ddqn.py:13](), [ddqn.py:96](), [ddqn.py:19](), [ddqn.py:47-48]()

---

# Page: DQN Batch Variant

# DQN Batch Variant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dqn_batch.py](dqn_batch.py)

</details>



This document covers the batch-processing focused Deep Q-Network implementation found in `dqn_batch.py`. This variant emphasizes explicit batch handling during training, with enhanced loss tracking and logging capabilities. For the basic DQN implementation, see [DQN Implementation](#2.1). For the improved Double DQN approach, see [DDQN Implementation](#2.2).

## Purpose and Architecture

The DQN Batch Variant implements a Deep Q-Network agent with explicit batch processing mechanisms. Unlike standard DQN implementations that may train on individual experiences, this variant accumulates training data into arrays and performs batch training with comprehensive loss monitoring.

The implementation centers around the `DQNAgent` class, which provides the core reinforcement learning functionality with specialized batch handling in the experience replay mechanism.

### DQNAgent Class Structure

```mermaid
classDiagram
    class DQNAgent {
        +state_size: int
        +action_size: int
        +memory: deque
        +gamma: float
        +epsilon: float
        +epsilon_min: float
        +epsilon_decay: float
        +learning_rate: float
        +model: Sequential
        +_build_model() Sequential
        +memorize(state, action, reward, next_state, done)
        +act(state) int
        +replay(batch_size) float
        +load(name)
        +save(name)
    }
    
    class Sequential {
        +add(layer)
        +compile(loss, optimizer)
        +predict(input)
        +fit(x, y, epochs, verbose)
        +load_weights(filepath)
        +save_weights(filepath)
    }
    
    class deque {
        +maxlen: int
        +append(item)
    }
    
    DQNAgent --> Sequential : "contains"
    DQNAgent --> deque : "uses for memory"
```

Sources: [dqn_batch.py:12-67]()

## Batch Processing Mechanism

The defining characteristic of this variant is its explicit batch processing approach in the `replay` method. This method demonstrates a clear separation between experience sampling, target computation, and batch training.

### Replay Method Flow

```mermaid
flowchart TD
    Start["`replay(batch_size) called`"]
    Sample["`random.sample(memory, batch_size)`"]
    InitArrays["`states = [], targets_f = []`"]
    
    LoopStart["`For each (state, action, reward, next_state, done)`"]
    ComputeTarget["`target = reward + gamma * max(Q(next_state))`"]
    PredictCurrent["`target_f = model.predict(state)`"]
    UpdateTarget["`target_f[0][action] = target`"]
    AppendArrays["`states.append(state[0])`<br/>`targets_f.append(target_f[0])`"]
    
    BatchFit["`model.fit(np.array(states), np.array(targets_f))`"]
    TrackLoss["`loss = history.history['loss'][0]`"]
    DecayEpsilon["`epsilon *= epsilon_decay`"]
    ReturnLoss["`return loss`"]
    
    Start --> Sample
    Sample --> InitArrays
    InitArrays --> LoopStart
    LoopStart --> ComputeTarget
    ComputeTarget --> PredictCurrent
    PredictCurrent --> UpdateTarget
    UpdateTarget --> AppendArrays
    AppendArrays --> LoopStart
    LoopStart --> BatchFit
    BatchFit --> TrackLoss
    TrackLoss --> DecayEpsilon
    DecayEpsilon --> ReturnLoss
```

Sources: [dqn_batch.py:43-61]()

## Key Implementation Details

### Neural Network Architecture

The agent uses a simple feedforward neural network with the following structure:

| Layer | Neurons | Activation | Input Dimension |
|-------|---------|------------|-----------------|
| Hidden Layer 1 | 24 | ReLU | state_size |
| Hidden Layer 2 | 24 | ReLU | 24 |
| Output Layer | action_size | Linear | 24 |

The network is compiled with Mean Squared Error loss and Adam optimizer with a learning rate of 0.001.

Sources: [dqn_batch.py:24-32]()

### Hyperparameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `EPISODES` | 1000 | Total training episodes |
| `memory maxlen` | 2000 | Experience replay buffer size |
| `gamma` | 0.95 | Discount factor |
| `epsilon` | 1.0 → 0.01 | Exploration rate (start → minimum) |
| `epsilon_decay` | 0.995 | Exploration decay rate |
| `learning_rate` | 0.001 | Neural network learning rate |
| `batch_size` | 32 | Training batch size |

Sources: [dqn_batch.py:10-21](), [dqn_batch.py:77]()

## Training Loop and Logging

The training implementation includes enhanced logging capabilities that distinguish this variant from basic DQN implementations.

### Training Process Flow

```mermaid
flowchart TD
    InitEnv["`env = gym.make('CartPole-v1')`"]
    CreateAgent["`agent = DQNAgent(state_size, action_size)`"]
    
    EpisodeLoop["`for e in range(EPISODES)`"]
    ResetEnv["`state = env.reset()`"]
    ReshapeState["`state = np.reshape(state, [1, state_size])`"]
    
    TimeLoop["`for time in range(500)`"]
    SelectAction["`action = agent.act(state)`"]
    StepEnv["`next_state, reward, done, _ = env.step(action)`"]
    ModifyReward["`reward = reward if not done else -10`"]
    StoreMemory["`agent.memorize(state, action, reward, next_state, done)`"]
    
    CheckMemory{"`len(agent.memory) > batch_size`"}
    DoReplay["`loss = agent.replay(batch_size)`"]
    LogLoss{"`time % 10 == 0`"}
    PrintLoss["`print loss info`"]
    
    CheckDone{"`done`"}
    PrintEpisode["`print episode info`"]
    
    InitEnv --> CreateAgent
    CreateAgent --> EpisodeLoop
    EpisodeLoop --> ResetEnv
    ResetEnv --> ReshapeState
    ReshapeState --> TimeLoop
    TimeLoop --> SelectAction
    SelectAction --> StepEnv
    StepEnv --> ModifyReward
    ModifyReward --> StoreMemory
    StoreMemory --> CheckMemory
    CheckMemory -->|Yes| DoReplay
    CheckMemory -->|No| CheckDone
    DoReplay --> LogLoss
    LogLoss -->|Yes| PrintLoss
    LogLoss -->|No| CheckDone
    PrintLoss --> CheckDone
    CheckDone -->|Yes| PrintEpisode
    CheckDone -->|No| TimeLoop
    PrintEpisode --> EpisodeLoop
```

Sources: [dqn_batch.py:70-102]()

### Logging Features

The batch variant implements two types of logging:

1. **Episode Completion Logging**: Reports episode number, final score, and current epsilon value
2. **Training Loss Logging**: Reports loss every 10 timesteps during training, providing detailed insight into learning progress

The loss tracking is enabled by the explicit return of training loss from the `replay` method, which captures the loss value from the Keras training history.

Sources: [dqn_batch.py:91-99]()

## Distinctive Characteristics

### Batch Processing Approach

The key differentiator of this implementation is the explicit batch accumulation in the `replay` method:

1. **Array Collection**: States and targets are collected into separate arrays during batch processing
2. **Single Training Call**: All batch data is passed to `model.fit()` in a single call
3. **Loss Tracking**: Training loss is captured and returned for logging purposes

This approach provides clearer separation between data preparation and model training phases compared to implementations that might train on individual experiences.

### Enhanced Observability

The implementation includes comprehensive logging at both the episode and timestep levels, enabling detailed monitoring of:
- Training progress through loss values
- Exploration behavior through epsilon tracking  
- Episode performance through score reporting

Sources: [dqn_batch.py:43-61](), [dqn_batch.py:91-99]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ddqn.py](ddqn.py)
- [dqn.py](dqn.py)
- [requirements.txt](requirements.txt)

</details>



This document describes the overall system architecture of the deep-q-learning framework, including component relationships, data flow patterns, and how the different algorithm implementations interact within the system. The architecture encompasses two primary Deep Q-Learning implementations with shared core components and standardized interfaces.

For detailed information about individual algorithm implementations, see [Core Algorithm Implementations](#2). For environment setup and dependencies, see [Development Setup](#6).

## Core System Components

The system is built around a modular architecture with three primary algorithm implementations sharing common architectural patterns:

```mermaid
graph TB
    subgraph "Agent Implementations"
        DQNAgent_dqn["DQNAgent (dqn.py)"]
        DQNAgent_ddqn["DQNAgent (ddqn.py)"]
        DQNAgent_batch["DQNAgent (dqn_batch.py)"]
    end
    
    subgraph "Core Components"
        NN_Model["Sequential Neural Network"]
        Memory_Buffer["deque Memory Buffer"]
        Epsilon_Policy["Epsilon-Greedy Policy"]
        Experience_Replay["Experience Replay System"]
    end
    
    subgraph "Environment Interface"
        CartPole_Env["CartPole-v1 Environment"]
        State_Space["observation_space"]
        Action_Space["action_space"]
    end
    
    subgraph "Persistence Layer"
        Model_Weights["Model Weight Files (.h5)"]
        Load_Save["load()/save() Methods"]
    end
    
    DQNAgent_dqn --> NN_Model
    DQNAgent_ddqn --> NN_Model
    DQNAgent_batch --> NN_Model
    
    DQNAgent_dqn --> Memory_Buffer
    DQNAgent_ddqn --> Memory_Buffer
    DQNAgent_batch --> Memory_Buffer
    
    DQNAgent_dqn --> Epsilon_Policy
    DQNAgent_ddqn --> Epsilon_Policy
    DQNAgent_batch --> Epsilon_Policy
    
    DQNAgent_dqn --> Experience_Replay
    DQNAgent_ddqn --> Experience_Replay
    DQNAgent_batch --> Experience_Replay
    
    DQNAgent_dqn --> CartPole_Env
    DQNAgent_ddqn --> CartPole_Env
    DQNAgent_batch --> CartPole_Env
    
    CartPole_Env --> State_Space
    CartPole_Env --> Action_Space
    
    DQNAgent_dqn --> Load_Save
    DQNAgent_ddqn --> Load_Save
    DQNAgent_batch --> Load_Save
    
    Load_Save --> Model_Weights
```

**Sources:** [dqn.py:12-22](), [ddqn.py:15-27](), [requirements.txt:1-4]()

## Agent Class Architecture

All implementations share a common `DQNAgent` class structure with consistent method signatures and architectural patterns:

```mermaid
classDiagram
    class DQNAgent {
        +int state_size
        +int action_size
        +deque memory
        +float gamma
        +float epsilon
        +float epsilon_min
        +float epsilon_decay
        +float learning_rate
        +Sequential model
        +Sequential target_model
        +__init__(state_size, action_size)
        +_build_model() Sequential
        +memorize(state, action, reward, next_state, done)
        +act(state) int
        +replay(batch_size)
        +load(name)
        +save(name)
        +update_target_model()
        +_huber_loss(y_true, y_pred, clip_delta)
    }
    
    class Sequential {
        +Dense layers
        +compile(loss, optimizer)
        +predict(state)
        +fit(state, target, epochs, verbose)
        +load_weights(name)
        +save_weights(name)
        +get_weights()
        +set_weights(weights)
    }
    
    class deque {
        +maxlen: 2000
        +append(experience)
        +sample(batch_size)
    }
    
    DQNAgent --> Sequential : model
    DQNAgent --> Sequential : target_model
    DQNAgent --> deque : memory
```

**Key architectural differences between implementations:**

| Component | DQN Implementation | DDQN Implementation |
|-----------|-------------------|---------------------|
| Target Network | Single `model` | `model` + `target_model` |
| Loss Function | MSE loss | Huber loss with `_huber_loss()` |
| Q-Value Updates | Direct model prediction | Target model for stability |
| Update Frequency | Every replay | Target model sync per episode |

**Sources:** [dqn.py:12-32](), [ddqn.py:15-52]()

## Training Pipeline and Data Flow

The training pipeline follows a consistent pattern across all implementations with specific data flow between components:

```mermaid
flowchart TD
    subgraph "Environment Interaction Loop"
        ENV_Reset["env.reset()"] --> State_Reshape["np.reshape(state, [1, state_size])"]
        State_Reshape --> Agent_Act["agent.act(state)"]
        Agent_Act --> ENV_Step["env.step(action)"]
        ENV_Step --> Reward_Engineering["Reward Processing"]
        Reward_Engineering --> Agent_Memorize["agent.memorize()"]
        Agent_Memorize --> Memory_Check["len(memory) > batch_size"]
        Memory_Check -->|Yes| Agent_Replay["agent.replay(batch_size)"]
        Memory_Check -->|No| State_Update["state = next_state"]
        Agent_Replay --> State_Update
        State_Update --> Agent_Act
        ENV_Step -->|done=True| Episode_End["Episode Complete"]
    end
    
    subgraph "Agent Internal Processing"
        Agent_Act --> Epsilon_Check["np.random.rand() <= epsilon"]
        Epsilon_Check -->|Yes| Random_Action["random.randrange(action_size)"]
        Epsilon_Check -->|No| Model_Predict["model.predict(state)"]
        Model_Predict --> ArgMax["np.argmax(act_values[0])"]
    end
    
    subgraph "Experience Replay System"
        Agent_Replay --> Sample_Memory["random.sample(memory, batch_size)"]
        Sample_Memory --> Target_Calculation["Target Q-Value Calculation"]
        Target_Calculation --> Model_Fit["model.fit(state, target)"]
        Model_Fit --> Epsilon_Decay["epsilon *= epsilon_decay"]
    end
    
    subgraph "DDQN Specific Components"
        Episode_End --> Target_Update["agent.update_target_model()"]
        Target_Calculation --> Target_Model_Predict["target_model.predict()"]
    end
```

**Sources:** [dqn.py:63-90](), [ddqn.py:89-123]()

## Implementation Variant Comparison

The system provides three distinct implementations with different architectural characteristics:

```mermaid
graph LR
    subgraph "DQN Basic (dqn.py)"
        DQN_Model["Single Neural Network"]
        DQN_Loss["MSE Loss Function"]
        DQN_Episodes["EPISODES = 1000"]
        DQN_Decay["epsilon_decay = 0.995"]
        DQN_Reward["Reward = -10 on done"]
    end
    
    subgraph "DDQN Enhanced (ddqn.py)"
        DDQN_Model["Dual Network Architecture"]
        DDQN_Target["target_model"]
        DDQN_Loss["Huber Loss Function"]
        DDQN_Episodes["EPISODES = 5000"]
        DDQN_Decay["epsilon_decay = 0.99"]
        DDQN_Reward["Custom Reward Engineering"]
        DDQN_Update["update_target_model()"]
    end
    
    subgraph "Shared Infrastructure"
        Keras_Sequential["Sequential Model"]
        Dense_Layers["Dense(24) + Dense(24) + Dense(action_size)"]
        Adam_Optimizer["Adam(lr=0.001)"]
        Memory_Deque["deque(maxlen=2000)"]
        CartPole_v1["CartPole-v1"]
    end
    
    DQN_Model --> Keras_Sequential
    DDQN_Model --> Keras_Sequential
    DDQN_Target --> Keras_Sequential
    
    DQN_Model --> Dense_Layers
    DDQN_Model --> Dense_Layers
    DDQN_Target --> Dense_Layers
    
    DQN_Loss --> Adam_Optimizer
    DDQN_Loss --> Adam_Optimizer
    
    DQN_Model --> Memory_Deque
    DDQN_Model --> Memory_Deque
    
    DQN_Model --> CartPole_v1
    DDQN_Model --> CartPole_v1
```

**Key Architectural Distinctions:**

| Feature | DQN | DDQN |
|---------|-----|------|
| Network Architecture | Single `self.model` | `self.model` + `self.target_model` |
| Target Updates | Immediate | Synchronized via `update_target_model()` |
| Loss Function | `loss='mse'` | `loss=self._huber_loss` |
| Stability Mechanism | None | Target network prevents moving targets |
| Training Episodes | 1000 | 5000 |
| Epsilon Decay Rate | 0.995 | 0.99 |

**Sources:** [dqn.py:10-32](), [ddqn.py:13-56]()

## Component Interaction Patterns

The system follows consistent interaction patterns between major components:

| Interaction | Method/Function | Input | Output |
|-------------|-----------------|-------|--------|
| Environment Interface | `env.reset()`, `env.step()` | action | state, reward, done |
| Action Selection | `agent.act(state)` | state array | action index |
| Experience Storage | `agent.memorize()` | (s,a,r,s',done) tuple | None (side effect) |
| Learning Process | `agent.replay(batch_size)` | batch size | None (model update) |
| Model Persistence | `agent.save()`/`agent.load()` | filename | None/model weights |

The modular design allows for easy experimentation with different algorithm variants while maintaining consistent interfaces across implementations.

**Sources:** [dqn.py:34-60](), [ddqn.py:58-86]()

---

# Page: Training and Environment Integration

# Training and Environment Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ddqn.py](ddqn.py)
- [dqn.py](dqn.py)

</details>



This document covers how DQN and DDQN agents interact with OpenAI Gym environments during training, including the training loop structure, state/action handling, reward systems, and episode management. For information about the underlying agent architectures and neural network implementations, see [Core Algorithm Implementations](#2). For details about model saving and loading during training, see [Model Persistence and Checkpoints](#5).

## Environment Configuration

Both DQN and DDQN implementations use the CartPole-v1 environment from OpenAI Gym as their training environment. The environment setup follows a consistent pattern across implementations.

### CartPole-v1 Environment Setup

The environment initialization extracts key parameters that define the agent's interaction space:

| Parameter | Description | Code Reference |
|-----------|-------------|----------------|
| `state_size` | Observation space dimensions (4 for CartPole) | `env.observation_space.shape[0]` |
| `action_size` | Available discrete actions (2 for CartPole) | `env.action_space.n` |
| Environment Instance | CartPole-v1 gym environment | `gym.make('CartPole-v1')` |

**Environment State Space (CartPole-v1):**
- Cart position (x)
- Cart velocity (x_dot) 
- Pole angle (theta)
- Pole angular velocity (theta_dot)

**Environment Action Space:**
- Action 0: Push cart left
- Action 1: Push cart right

Sources: [dqn.py:64-66](), [ddqn.py:90-92]()

## Training Loop Architecture

The training process follows a nested loop structure with episode-level and timestep-level processing. The architecture differs between DQN and DDQN implementations in terms of episode count and target model management.

### Training Loop Structure

```mermaid
graph TD
    Start["Training Start"] --> EpisodeLoop["Episode Loop"]
    EpisodeLoop --> ResetEnv["env.reset()"]
    ResetEnv --> ReshapeState["Reshape state for NN input"]
    ReshapeState --> TimeLoop["Timestep Loop (max 500)"]
    
    TimeLoop --> AgentAct["agent.act(state)"]
    AgentAct --> EnvStep["env.step(action)"]
    EnvStep --> ProcessReward["Process reward signal"]
    ProcessReward --> Memorize["agent.memorize()"]
    Memorize --> CheckDone{"Episode done?"}
    
    CheckDone -->|No| CheckMemory{"Memory > batch_size?"}
    CheckMemory -->|Yes| Replay["agent.replay(batch_size)"]
    CheckMemory -->|No| UpdateState["state = next_state"]
    Replay --> UpdateState
    UpdateState --> TimeLoop
    
    CheckDone -->|Yes| EpisodeEnd["Episode End Processing"]
    EpisodeEnd --> UpdateTarget{"DDQN: Update target model"}
    UpdateTarget --> PrintStats["Print episode statistics"]
    PrintStats --> CheckComplete{"All episodes done?"}
    
    CheckComplete -->|No| EpisodeLoop
    CheckComplete -->|Yes| TrainingEnd["Training Complete"]
```

### Episode Configuration

| Implementation | Episodes | Batch Size | Max Timesteps |
|----------------|----------|------------|---------------|
| DQN | 1000 | 32 | 500 |
| DDQN | 5000 | 32 | 500 |

Sources: [dqn.py:10,70,75](), [ddqn.py:13,96,101]()

## State and Action Processing

### State Handling

Both implementations process environment states consistently to match neural network input requirements:

```mermaid
graph LR
    EnvState["Environment State<br/>(4-dimensional array)"] --> Reshape["np.reshape(state, [1, state_size])"]
    Reshape --> NNInput["Neural Network Input<br/>(1, 4) shape"]
    NNInput --> AgentAct["agent.act()"]
    AgentAct --> ActionValue["Action Selection<br/>(0 or 1)"]
```

State reshaping occurs at two points:
- Initial state after `env.reset()`: [dqn.py:74](), [ddqn.py:100]()
- Next state after `env.step()`: [dqn.py:80](), [ddqn.py:111]()

### Action Selection Process

The `DQNAgent.act()` method implements epsilon-greedy action selection:

1. **Exploration**: Random action if `random.rand() <= epsilon`
2. **Exploitation**: Action with highest Q-value from neural network prediction

Sources: [dqn.py:37-41](), [ddqn.py:61-65]()

## Reward Systems

The implementations use different reward shaping strategies to guide agent learning.

### DQN Reward System

DQN uses simple binary reward modification:
- Standard environment reward when episode continues
- Penalty of -10 when episode terminates early

```python
reward = reward if not done else -10
```

### DDQN Custom Reward Function

DDQN implements a sophisticated reward function based on cart position and pole angle:

```mermaid
graph TD
    NextState["next_state from env.step()"] --> ExtractComponents["Extract x, x_dot, theta, theta_dot"]
    ExtractComponents --> CalcR1["r1 = (x_threshold - abs(x)) / x_threshold - 0.8"]
    ExtractComponents --> CalcR2["r2 = (theta_threshold - abs(theta)) / theta_threshold - 0.5"]
    CalcR1 --> CombineRewards["reward = r1 + r2"]
    CalcR2 --> CombineRewards
    CombineRewards --> MemorizeExperience["Store in experience buffer"]
```

**DDQN Reward Components:**
- `r1`: Cart position reward (closer to center = higher reward)
- `r2`: Pole angle reward (more vertical = higher reward)
- Uses environment thresholds: `env.x_threshold`, `env.theta_threshold_radians`

Sources: [dqn.py:79](), [ddqn.py:106-109]()

## Experience Management and Replay

### Memory Storage

Both implementations store experiences using the same tuple structure:
```
(state, action, reward, next_state, done)
```

The `memorize()` method adds experiences to a deque with maximum length of 2000.

### Replay Training

Experience replay occurs when memory buffer exceeds batch size:

```mermaid
graph TD
    CheckMemory{"len(agent.memory) > batch_size"} -->|Yes| SampleBatch["random.sample(memory, batch_size)"]
    SampleBatch --> ProcessExperiences["Process each experience tuple"]
    ProcessExperiences --> UpdateModel["model.fit() for each sample"]
    UpdateModel --> DecayEpsilon["Decay epsilon if > epsilon_min"]
    CheckMemory -->|No| ContinueTraining["Continue training loop"]
```

**Replay Timing:**
- Occurs every timestep when sufficient memory available
- Batch size: 32 experiences per replay session

Sources: [dqn.py:87-88](), [ddqn.py:119-120]()

## DDQN Target Model Management

DDQN includes additional target model synchronization that occurs at episode boundaries:

### Target Model Update Process

```mermaid
graph LR
    EpisodeDone["Episode Complete"] --> UpdateTarget["agent.update_target_model()"]
    UpdateTarget --> CopyWeights["target_model.set_weights(model.get_weights())"]
    CopyWeights --> NextEpisode["Start Next Episode"]
```

**Target Model Functions:**
- `update_target_model()`: Copies main model weights to target model
- Called once per episode completion in DDQN training loop

Sources: [ddqn.py:115](), [ddqn.py:54-56]()

## Training Statistics and Monitoring

Both implementations provide episode-level training statistics during execution:

**Logged Information:**
- Current episode number and total episodes
- Episode score (timesteps survived)
- Current epsilon value (exploration rate)

**Output Format:**
```
episode: {current}/{total}, score: {timesteps}, e: {epsilon:.2f}
```

Sources: [dqn.py:84-85](), [ddqn.py:116-117]()

---

# Page: Model Persistence and Checkpoints

# Model Persistence and Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ddqn.py](ddqn.py)
- [save/cartpole-ddqn.h5](save/cartpole-ddqn.h5)
- [save/cartpole-dqn.h5](save/cartpole-dqn.h5)

</details>



This document covers the model persistence and checkpoint system in the deep-q-learning framework. It explains how trained neural network models are saved to disk and restored for continued training or inference, focusing on the storage formats, save/load mechanisms, and file management patterns used by the DQN agents.

For information about the core DQN and DDQN implementations, see [Core Algorithm Implementations](#2). For details about the neural network architecture, see [System Architecture](#3).

## Persistence Architecture Overview

The model persistence system provides a simple interface for saving and loading trained neural network weights through the `DQNAgent` class. The system uses Keras/TensorFlow's HDF5 format for storing model checkpoints.

```mermaid
graph TB
    subgraph "Runtime Environment"
        AGENT["DQNAgent"]
        MODEL["self.model (Sequential)"]
        TARGET["self.target_model (Sequential)"]
    end
    
    subgraph "Persistence Layer"
        SAVE_DIR["save/ directory"]
        DQN_FILE["cartpole-dqn.h5"]
        DDQN_FILE["cartpole-ddqn.h5"]
    end
    
    subgraph "Agent Methods"
        SAVE_METHOD["save(name)"]
        LOAD_METHOD["load(name)"]
    end
    
    AGENT --> MODEL
    AGENT --> TARGET
    AGENT --> SAVE_METHOD
    AGENT --> LOAD_METHOD
    
    SAVE_METHOD -->|"model.save_weights()"| DQN_FILE
    SAVE_METHOD -->|"model.save_weights()"| DDQN_FILE
    LOAD_METHOD -->|"model.load_weights()"| DQN_FILE
    LOAD_METHOD -->|"model.load_weights()"| DDQN_FILE
    
    DQN_FILE --> SAVE_DIR
    DDQN_FILE --> SAVE_DIR
```

**Sources:** [ddqn.py:82-86](), [save/cartpole-ddqn.h5](), [save/cartpole-dqn.h5]()

## DQNAgent Save/Load Interface

The `DQNAgent` class provides two methods for model persistence that wrap Keras model weight management:

### Save Method
```python
def save(self, name):
    self.model.save_weights(name)
```

### Load Method  
```python
def load(self, name):
    self.model.load_weights(name)
```

```mermaid
sequenceDiagram
    participant User
    participant DQNAgent
    participant KerasModel
    participant FileSystem
    
    Note over User,FileSystem: Save Operation
    User->>DQNAgent: save("./save/cartpole-ddqn.h5")
    DQNAgent->>KerasModel: model.save_weights(name)
    KerasModel->>FileSystem: Write HDF5 file
    FileSystem-->>KerasModel: Success
    KerasModel-->>DQNAgent: Return
    DQNAgent-->>User: Return
    
    Note over User,FileSystem: Load Operation  
    User->>DQNAgent: load("./save/cartpole-ddqn.h5")
    DQNAgent->>KerasModel: model.load_weights(name)
    KerasModel->>FileSystem: Read HDF5 file
    FileSystem-->>KerasModel: Weight data
    KerasModel-->>DQNAgent: Weights loaded
    DQNAgent-->>User: Return
```

**Sources:** [ddqn.py:82-86]()

## Checkpoint File Structure

The saved model files use HDF5 format with the following structure:

| Component | Description | Example Values |
|-----------|-------------|----------------|
| **Backend** | Deep learning framework | `tensorflow` |
| **Keras Version** | Version of Keras used | `2.0.6` |
| **Layer Names** | Neural network layer identifiers | `dense_1`, `dense_2`, `dense_3` |
| **Weight Names** | Parameter tensor identifiers | `dense_1/kernel:0`, `dense_1/bias:0` |
| **Weight Data** | Actual parameter values | Float32 arrays |

### Layer Architecture in Checkpoints

```mermaid
graph LR
    subgraph "Saved Model Structure"
        LAYER1["dense_1"]
        LAYER2["dense_2"] 
        LAYER3["dense_3"]
        
        subgraph "dense_1 weights"
            K1["kernel:0 (4x24)"]
            B1["bias:0 (24,)"]
        end
        
        subgraph "dense_2 weights"
            K2["kernel:0 (24x24)"]
            B2["bias:0 (24,)"]
        end
        
        subgraph "dense_3 weights"
            K3["kernel:0 (24x2)"]
            B3["bias:0 (2,)"]
        end
    end
    
    LAYER1 --> K1
    LAYER1 --> B1
    LAYER2 --> K2
    LAYER2 --> B2
    LAYER3 --> K3
    LAYER3 --> B3
```

**Sources:** [save/cartpole-ddqn.h5](), [save/cartpole-dqn.h5]()

## Usage Patterns in Training Loop

The framework demonstrates checkpoint usage patterns in the main training loop:

### Commented Load Pattern
```python
# agent.load("./save/cartpole-ddqn.h5")
```

### Commented Periodic Save Pattern  
```python
# if e % 10 == 0:
#     agent.save("./save/cartpole-ddqn.h5")
```

```mermaid
graph TB
    START["Training Start"]
    LOAD_CHECK{"Load existing\ncheckpoint?"}
    LOAD["agent.load(checkpoint_path)"]
    TRAIN_LOOP["Training Episode Loop"]
    EPISODE_CHECK{"Episode % 10 == 0?"}
    SAVE["agent.save(checkpoint_path)"]
    CONTINUE["Continue Training"]
    END["Training Complete"]
    
    START --> LOAD_CHECK
    LOAD_CHECK -->|"Yes"| LOAD
    LOAD_CHECK -->|"No"| TRAIN_LOOP
    LOAD --> TRAIN_LOOP
    TRAIN_LOOP --> EPISODE_CHECK
    EPISODE_CHECK -->|"Yes"| SAVE
    EPISODE_CHECK -->|"No"| CONTINUE
    SAVE --> CONTINUE
    CONTINUE --> TRAIN_LOOP
    TRAIN_LOOP --> END
```

**Sources:** [ddqn.py:94](), [ddqn.py:121-122]()

## File Management

### Existing Checkpoint Files

The repository includes pre-trained model checkpoints:

| File | Algorithm | Size | Purpose |
|------|-----------|------|---------|
| `save/cartpole-ddqn.h5` | Double DQN | ~1.11KB | Pre-trained DDQN weights |
| `save/cartpole-dqn.h5` | Basic DQN | ~1.11KB | Pre-trained DQN weights |

### Save Directory Structure
```
save/
├── cartpole-dqn.h5      # Basic DQN checkpoint
└── cartpole-ddqn.h5     # Double DQN checkpoint
```

## Model State Persistence Scope

### What is Saved
- Neural network weights (`model.get_weights()`)
- Network architecture metadata
- Layer configuration
- Parameter tensors (kernels and biases)

### What is NOT Saved
- Experience replay buffer (`self.memory`)
- Exploration parameters (`self.epsilon`)
- Training hyperparameters (`self.gamma`, `self.learning_rate`)
- Target network weights (`self.target_model`)
- Training state (episode count, optimizer state)

```mermaid
graph LR
    subgraph "DQNAgent State"
        subgraph "Persisted"
            MODEL_WEIGHTS["model weights"]
            ARCH["network architecture"]
        end
        
        subgraph "Not Persisted"
            MEMORY["experience buffer"]
            EPSILON["exploration rate"]
            PARAMS["hyperparameters"]
            TARGET_WEIGHTS["target_model weights"]
            TRAINING_STATE["training state"]
        end
    end
    
    subgraph "Checkpoint File"
        HDF5["*.h5 file"]
    end
    
    MODEL_WEIGHTS --> HDF5
    ARCH --> HDF5
```

**Sources:** [ddqn.py:19-27](), [ddqn.py:82-86]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a high-level overview of the development environment setup for the deep-q-learning framework. It covers the project structure, development workflow, and essential configuration files needed to work with the codebase.

For detailed information about specific Python dependencies and their roles, see [Dependencies and Requirements](#6.1). For comprehensive development environment configuration including IDE setup and toolchain details, see [Development Environment Configuration](#6.2).

## Project Structure Overview

The development environment is organized around the core algorithm implementations and supporting infrastructure files. The following diagram shows the key files and directories that define the development setup:

### Development File Organization

```mermaid
graph TD
    subgraph "Project Root"
        REQ["requirements.txt<br/>Python Dependencies"]
        GIT[".gitignore<br/>Version Control Rules"]
        LIC["LICENSE<br/>MIT License"]
    end
    
    subgraph "Core Implementation Files"
        DQN["dqn.py<br/>Basic DQN Algorithm"]
        DDQN["ddqn.py<br/>Double DQN Algorithm"] 
        BATCH["dqn_batch.py<br/>Batch DQN Variant"]
    end
    
    subgraph "Model Persistence"
        DQN_MODEL["cartpole-dqn.h5<br/>Trained DQN Model"]
        DDQN_MODEL["cartpole-ddqn.h5<br/>Trained DDQN Model"]
    end
    
    subgraph "Ignored Development Files"
        PYCACHE["__pycache__/<br/>Python Bytecode"]
        VENV["venv/<br/>Virtual Environment"]
        VSCODE[".vscode/<br/>IDE Configuration"]
    end
    
    REQ --> DQN
    REQ --> DDQN  
    REQ --> BATCH
    
    GIT -.-> PYCACHE
    GIT -.-> VENV
    GIT -.-> VSCODE
    
    DQN --> DQN_MODEL
    DDQN --> DDQN_MODEL
```

**Sources:** [.gitignore:1-91](), [requirements.txt:1-5](), [LICENSE:1-22]()

## Development Workflow Integration

The development setup supports a machine learning workflow that includes dependency management, code development, model training, and version control. The following diagram illustrates how the setup files integrate with the development process:

### Development Process Flow

```mermaid
flowchart LR
    subgraph "Environment Setup"
        SETUP_VENV["Create Virtual Environment<br/>python -m venv venv/"]
        INSTALL_DEPS["Install Dependencies<br/>pip install -r requirements.txt"]
    end
    
    subgraph "Core Dependencies"
        NUMPY["numpy<br/>Numerical Computing"]
        KERAS["keras<br/>Neural Network API"]
        GYM["gym<br/>OpenAI Environment"]
        TENSORFLOW["tensorflow<br/>ML Framework"]
    end
    
    subgraph "Development Files"
        ALGO_DEV["Algorithm Development<br/>dqn.py, ddqn.py, dqn_batch.py"]
        MODEL_SAVE["Model Persistence<br/>*.h5 files"]
    end
    
    subgraph "Version Control"
        GIT_IGNORE[".gitignore<br/>Excludes venv/, __pycache__/, .vscode/"]
        LICENSE_FILE["LICENSE<br/>MIT License Terms"]
    end
    
    SETUP_VENV --> INSTALL_DEPS
    INSTALL_DEPS --> NUMPY
    INSTALL_DEPS --> KERAS
    INSTALL_DEPS --> GYM
    INSTALL_DEPS --> TENSORFLOW
    
    NUMPY --> ALGO_DEV
    KERAS --> ALGO_DEV
    GYM --> ALGO_DEV
    TENSORFLOW --> ALGO_DEV
    
    ALGO_DEV --> MODEL_SAVE
    
    GIT_IGNORE -.-> SETUP_VENV
    LICENSE_FILE -.-> ALGO_DEV
```

**Sources:** [requirements.txt:1-4](), [.gitignore:11,82-83,91]()

## Essential Configuration Files

The development setup relies on three key configuration files that define the environment:

| File | Purpose | Key Contents |
|------|---------|--------------|
| `requirements.txt` | Python package dependencies | `numpy`, `keras`, `gym`, `tensorflow` |
| `.gitignore` | Version control exclusions | Virtual environments, bytecode, IDE files |
| `LICENSE` | Legal framework | MIT License for open source distribution |

### Python Dependencies

The [requirements.txt:1-4]() file specifies the minimal set of dependencies needed for the reinforcement learning framework:

- **numpy**: Numerical computing foundation
- **keras**: High-level neural network API
- **gym**: OpenAI Gym environment interface  
- **tensorflow**: Machine learning framework backend

### Development File Exclusions

The [.gitignore:1-91]() file excludes several categories of development artifacts:

- **Python artifacts**: `__pycache__/`, `*.pyc`, `*.pyo` files [.gitignore:2-4]()
- **Virtual environments**: `env/`, `venv/`, `ENV/` directories [.gitignore:11,82-83]()
- **IDE configurations**: `.vscode/`, `.spyderproject`, `.ropeproject` [.gitignore:86,88,91]()
- **Distribution files**: `build/`, `dist/`, `*.egg-info/` [.gitignore:12,15,23]()

## Setup Process Overview

The development environment setup follows a standard Python ML project pattern:

1. **Environment Isolation**: Create virtual environment to isolate dependencies
2. **Dependency Installation**: Install required packages from `requirements.txt`
3. **Development Tools**: Configure IDE and development toolchain
4. **Algorithm Development**: Implement and test DQN variants
5. **Model Training**: Train agents and save model checkpoints

For detailed step-by-step instructions on dependency installation and version management, see [Dependencies and Requirements](#6.1). For comprehensive environment configuration including recommended IDE settings and development tools, see [Development Environment Configuration](#6.2).

**Sources:** [.gitignore:1-91](), [requirements.txt:1-5](), [LICENSE:1-22]()

---

# Page: Dependencies and Requirements

# Dependencies and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)

</details>



This document explains the Python package dependencies required to run the deep-q-learning framework and their specific roles within the system. This covers the external libraries and their integration points with the DQN and DDQN implementations.

For information about development environment configuration and IDE setup, see [Development Environment Configuration](#6.2). For details about the core algorithm implementations that use these dependencies, see [Core Algorithm Implementations](#2).

## Core Dependencies Overview

The deep-q-learning framework requires four essential Python packages as defined in the project's requirements specification. These dependencies provide the foundational capabilities for neural network computation, reinforcement learning environments, and numerical operations.

| Package | Purpose | Primary Usage |
|---------|---------|---------------|
| `tensorflow` | Deep learning framework | Neural network backend for Q-value approximation |
| `keras` | High-level neural network API | Model definition and training interface |
| `gym` | Reinforcement learning environments | CartPole-v1 environment interface |  
| `numpy` | Numerical computing | Array operations and data manipulation |

Sources: [requirements.txt:1-4]()

## Dependency Architecture

The following diagram illustrates how the external dependencies integrate with the core algorithm implementations:

### Dependency Integration Map

```mermaid
graph TB
    subgraph requirements["requirements.txt Dependencies"]
        numpy["numpy"]
        keras["keras"] 
        gym["gym"]
        tensorflow["tensorflow"]
    end
    
    subgraph core_files["Core Implementation Files"]
        dqn_py["dqn.py"]
        ddqn_py["ddqn.py"] 
        dqn_batch_py["dqn_batch.py"]
    end
    
    subgraph models["Saved Model Files"]
        dqn_h5["cartpole-dqn.h5"]
        ddqn_h5["cartpole-ddqn.h5"]
    end
    
    subgraph environment["Environment Interface"]
        cartpole["CartPole-v1"]
    end
    
    tensorflow --> keras
    keras --> dqn_py
    keras --> ddqn_py
    keras --> dqn_batch_py
    
    numpy --> dqn_py
    numpy --> ddqn_py  
    numpy --> dqn_batch_py
    
    gym --> cartpole
    cartpole --> dqn_py
    cartpole --> ddqn_py
    cartpole --> dqn_batch_py
    
    dqn_py --> dqn_h5
    ddqn_py --> ddqn_h5
```

Sources: [requirements.txt:1-4]()

## Detailed Package Analysis

### TensorFlow and Keras Integration

`tensorflow` serves as the computational backend while `keras` provides the high-level API for neural network construction. Within the DQN implementations, Keras is used to define the neural network architecture that approximates Q-values for state-action pairs.

The integration pattern involves:
- Model definition using Keras Sequential API
- Loss function implementation for Q-learning updates  
- Optimizer configuration for gradient descent
- Model compilation and training execution

### OpenAI Gym Environment Interface

`gym` provides the standardized reinforcement learning environment interface. The framework specifically targets the `CartPole-v1` environment, which offers:
- Discrete action space with two possible actions
- Continuous observation space with four state variables
- Episode termination conditions and reward structure
- Environment reset and step functionality

### NumPy Data Processing

`numpy` handles all numerical array operations throughout the system, including:
- State observation processing and normalization
- Experience replay buffer management
- Batch data preparation for neural network training
- Q-value target calculations and updates

Sources: [requirements.txt:1-4]()

## Dependency Usage Patterns

The following diagram shows the layered dependency architecture and data flow patterns:

### System Dependency Stack

```mermaid
graph TD
    subgraph application_layer["Application Layer"]
        DQNAgent["DQNAgent Class"]
        DDQNAgent["DDQNAgent Class"] 
        experience_replay["Experience Replay Buffer"]
    end
    
    subgraph framework_layer["Framework Layer"]
        keras_model["keras.Sequential"]
        keras_optimizers["keras.optimizers"]
        keras_losses["keras.losses"]
        gym_env["gym.make('CartPole-v1')"]
    end
    
    subgraph computation_layer["Computation Layer"]
        tensorflow_backend["tensorflow Backend"]
        numpy_arrays["numpy Arrays"]
        numpy_random["numpy.random"]
    end
    
    subgraph system_layer["System Layer"]
        python_runtime["Python Runtime"]
    end
    
    DQNAgent --> keras_model
    DQNAgent --> gym_env
    DDQNAgent --> keras_model  
    DDQNAgent --> gym_env
    experience_replay --> numpy_arrays
    
    keras_model --> tensorflow_backend
    keras_optimizers --> tensorflow_backend
    keras_losses --> tensorflow_backend
    gym_env --> numpy_arrays
    
    numpy_arrays --> python_runtime
    numpy_random --> python_runtime
    tensorflow_backend --> python_runtime
```

Sources: [requirements.txt:1-4]()

## Version Compatibility Considerations

The requirements specification does not pin specific versions of the dependencies, allowing for flexibility in the installation environment. However, this framework was designed with compatibility expectations for:

- TensorFlow 2.x series for eager execution support
- Keras as integrated within TensorFlow (tf.keras)
- OpenAI Gym classic control environments
- NumPy with standard array broadcasting capabilities

The absence of version pinning in the requirements file allows the system to adapt to various development environments while maintaining functional compatibility across the dependency stack.

Sources: [requirements.txt:1-4]()

---

# Page: Development Environment Configuration

# Development Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This document covers the development environment setup and configuration for the deep-q-learning repository, including version control patterns, IDE configuration, and development workflow recommendations. For information about package dependencies and requirements, see [Dependencies and Requirements](#6.1).

## Purpose and Scope

This page documents the development toolchain configuration, file exclusion patterns, and recommended development environment setup. It focuses on the practical aspects of setting up a productive development environment for working with the Deep Q-Learning implementations, including version control hygiene, IDE integration, and environment isolation strategies.

## Version Control Configuration

The repository uses Git with a comprehensive `.gitignore` configuration that excludes development artifacts, temporary files, and environment-specific content from version control.

### Python Development Artifacts

The version control configuration excludes standard Python development artifacts to maintain a clean repository:

| Category | Patterns | Purpose |
|----------|----------|---------|
| Bytecode | `__pycache__/`, `*.py[cod]`, `*$py.class` | Exclude compiled Python files |
| Extensions | `*.so` | Exclude compiled C extensions |
| Distribution | `build/`, `dist/`, `*.egg-info/` | Exclude packaging artifacts |

**Development Environment Exclusions**
```mermaid
graph TB
    subgraph "Version Control Exclusions"
        PYTHON["Python Artifacts<br/>__pycache__/<br/>*.py[cod]<br/>*$py.class"]
        
        VENV["Virtual Environments<br/>env/<br/>venv/<br/>ENV/"]
        
        IDE["IDE Configuration<br/>.vscode/<br/>.spyderproject<br/>.ropeproject"]
        
        TESTING["Testing Artifacts<br/>htmlcov/<br/>.coverage<br/>.cache"]
        
        DIST["Distribution<br/>build/<br/>dist/<br/>*.egg-info/"]
        
        ENV_FILES["Environment Files<br/>.env<br/>.python-version"]
    end
    
    subgraph "Repository Clean State"
        CLEAN["Clean Git Status<br/>Only Source Code<br/>Configuration Files<br/>Documentation"]
    end
    
    PYTHON -.-> CLEAN
    VENV -.-> CLEAN
    IDE -.-> CLEAN
    TESTING -.-> CLEAN
    DIST -.-> CLEAN
    ENV_FILES -.-> CLEAN
```

Sources: [.gitignore:1-91]()

### Environment and Configuration Exclusions

The configuration excludes environment-specific files and directories:

- **Virtual Environments**: [.gitignore:11]() excludes `env/`, [.gitignore:82-83]() excludes `venv/` and `ENV/`
- **Environment Variables**: [.gitignore:79]() excludes `.env` files
- **Python Version**: [.gitignore:73]() excludes `.python-version` files

Sources: [.gitignore:11](), [.gitignore:73](), [.gitignore:79](), [.gitignore:82-83]()

## IDE and Editor Configuration

### Supported Development Environments

The repository configuration indicates support for multiple development environments through specific exclusion patterns:

| IDE/Editor | Exclusion Pattern | Configuration Files |
|------------|-------------------|-------------------|
| Visual Studio Code | `.vscode/` | Workspace settings, extensions |
| Spyder | `.spyderproject` | Project configuration |
| Rope (Python refactoring) | `.ropeproject` | Refactoring settings |

**IDE Integration Architecture**
```mermaid
graph LR
    subgraph "Development Environment"
        VSCODE[".vscode/<br/>VS Code Configuration"]
        SPYDER[".spyderproject<br/>Spyder Project"]
        ROPE[".ropeproject<br/>Rope Refactoring"]
    end
    
    subgraph "Project Files"
        PYTHON["Python Source<br/>dqn.py<br/>ddqn.py<br/>dqn_batch.py"]
        MODELS["Model Files<br/>*.h5"]
        DOCS["Documentation<br/>README.md"]
    end
    
    subgraph "Excluded from VCS"
        GITIGNORE[".gitignore<br/>Exclusion Rules"]
    end
    
    VSCODE -.-> PYTHON
    SPYDER -.-> PYTHON
    ROPE -.-> PYTHON
    
    GITIGNORE --> VSCODE
    GITIGNORE --> SPYDER
    GITIGNORE --> ROPE
```

Sources: [.gitignore:91](), [.gitignore:86](), [.gitignore:89]()

### Recommended IDE Configuration

For optimal development experience with this Deep Q-Learning framework:

1. **Python Language Server**: Configure for TensorFlow/Keras support
2. **Linting**: Enable pylint or flake8 for code quality
3. **Debugging**: Set up debugging for OpenAI Gym environments
4. **Extension Recommendations**: TensorFlow, Jupyter support

Sources: [.gitignore:86-91]()

## Environment Isolation Strategy

### Virtual Environment Management

The configuration supports multiple virtual environment approaches:

**Environment Isolation Patterns**
```mermaid
graph TB
    subgraph "Virtual Environment Options"
        VENV_DIR["venv/<br/>Standard venv"]
        ENV_DIR["env/<br/>Alternative naming"]
        ENV_VAR["ENV/<br/>Uppercase variant"]
    end
    
    subgraph "Python Environment"
        PYTHON_VER[".python-version<br/>pyenv version"]
        ENV_VARS[".env<br/>Environment variables"]
    end
    
    subgraph "Development Dependencies"
        REQUIREMENTS["requirements.txt<br/>tensorflow<br/>keras<br/>gym<br/>numpy"]
    end
    
    subgraph "Excluded Artifacts"
        CACHE["__pycache__/<br/>Compiled bytecode"]
        COVERAGE[".coverage<br/>Test coverage"]
    end
    
    VENV_DIR --> REQUIREMENTS
    ENV_DIR --> REQUIREMENTS
    ENV_VAR --> REQUIREMENTS
    
    PYTHON_VER -.-> VENV_DIR
    ENV_VARS -.-> VENV_DIR
    
    REQUIREMENTS --> CACHE
    REQUIREMENTS --> COVERAGE
```

Sources: [.gitignore:11](), [.gitignore:73](), [.gitignore:79](), [.gitignore:82-83]()

### Environment Setup Workflow

The typical development environment setup follows this pattern:

1. **Environment Creation**: Create isolated Python environment using `venv/`, `env/`, or `ENV/` directories
2. **Dependency Installation**: Install packages from `requirements.txt` 
3. **IDE Configuration**: Set up project-specific IDE settings
4. **Version Control**: Ensure environment artifacts are excluded via `.gitignore`

Sources: [.gitignore:11](), [.gitignore:82-83]()

## Testing and Coverage Configuration

### Testing Infrastructure Exclusions

The configuration excludes testing and coverage artifacts to maintain repository cleanliness:

- **Coverage Reports**: [.gitignore:38-46]() excludes `htmlcov/`, `.coverage*`, coverage XML files
- **Test Caches**: [.gitignore:42]() excludes `.cache` directory
- **Test Results**: [.gitignore:43]() excludes `nosetests.xml`

| Testing Tool | Excluded Patterns | Purpose |
|--------------|-------------------|---------|
| Coverage.py | `.coverage`, `.coverage.*`, `htmlcov/` | Test coverage data |
| pytest | `.cache`, `.hypothesis/` | Test cache and hypothesis data |
| nose | `nosetests.xml` | Test results |
| tox | `.tox/` | Multi-environment testing |

Sources: [.gitignore:38-46]()

## Development Workflow Integration

### Package Management Exclusions

The configuration excludes package management artifacts:

- **pip Logs**: [.gitignore:34-35]() excludes `pip-log.txt` and `pip-delete-this-directory.txt`
- **Distribution**: [.gitignore:12-25]() excludes build directories and egg files
- **Installation**: [.gitignore:24]() excludes `.installed.cfg`

Sources: [.gitignore:12-25](), [.gitignore:34-35]()

### Documentation and Build Exclusions

Development-time documentation builds are excluded:

- **Sphinx Documentation**: [.gitignore:64]() excludes `docs/_build/`
- **PyBuilder**: [.gitignore:67]() excludes `target/` directory

Sources: [.gitignore:64](), [.gitignore:67]()

## Licensing and Legal

The repository operates under the MIT License, providing permissive terms for usage, modification, and distribution. The license grants broad permissions while requiring attribution and disclaimer of warranties.

Sources: [LICENSE:1-22]()

---

# Page: Assets and Documentation

# Assets and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/animation.gif](assets/animation.gif)

</details>



This page documents the visual assets, documentation files, and supplementary materials that support the deep-q-learning framework. It covers the main documentation structure, visual demonstration materials, and external resources that help users understand and utilize the reinforcement learning implementations.

For information about the actual algorithm implementations, see [Core Algorithm Implementations](#2). For development setup instructions, see [Development Setup](#6).

## Documentation Structure

The primary documentation is contained in the main `README.md` file, which serves as the entry point for users exploring the repository. This documentation provides an overview of the framework's purpose, implementation details, and usage guidance.

### Main Documentation File

The `README.md` file contains:
- Project introduction and purpose statement
- Visual demonstration through embedded animations
- Implementation overview covering both DQN and DDQN variants
- References to external blog articles and tutorials
- Technical notes about implementation improvements and stability

**Documentation Asset Organization**
```mermaid
graph TB
    subgraph "Documentation Assets"
        README["README.md<br/>Primary Documentation"]
        BLOG["External Blog Article<br/>keon.io/deep-q-learning/"]
        
        subgraph "Visual Assets Directory"
            ANIM["animation.gif<br/>Training Demonstration"]
            RL_IMG["rl.png<br/>Reinforcement Learning Diagram"]
        end
    end
    
    subgraph "Code Implementations"
        DQN_PY["dqn.py<br/>Basic DQN Implementation"]
        DDQN_PY["ddqn.py<br/>Double DQN Implementation"]
    end
    
    README --> ANIM
    README --> BLOG
    README --> DQN_PY
    README --> DDQN_PY
    
    BLOG --> DQN_PY
```

Sources: [README.md:1-23]()

### Documentation Content Coverage

The documentation structure maps directly to the codebase implementations:

| Documentation Element | Code Reference | Purpose |
|----------------------|----------------|---------|
| Main introduction | N/A | Project overview and context |
| Animation embedding | `./assets/animation.gif` | Visual training demonstration |
| DQN explanation | `dqn.py` | Basic implementation coverage |
| DDQN mention | `ddqn.py` | Stability improvements reference |
| Blog article link | External resource | Detailed DQN explanation |

Sources: [README.md:7-12](), [README.md:21-22]()

## Visual Assets

The repository includes visual demonstration materials that help users understand the reinforcement learning training process and results.

### Asset Directory Structure

**Visual Asset Integration Flow**
```mermaid
flowchart LR
    subgraph "Assets Directory"
        ANIM_FILE["animation.gif<br/>Training Animation"]
        RL_DIAGRAM["rl.png<br/>RL Concept Diagram"]
    end
    
    subgraph "Documentation Integration"
        README_EMBED["README.md Line 7<br/>![animation](./assets/animation.gif)"]
    end
    
    subgraph "User Experience"
        GITHUB_RENDER["GitHub README Display<br/>Embedded Animation"]
        CONCEPT_VIS["Conceptual Understanding<br/>RL Visualization"]
    end
    
    ANIM_FILE --> README_EMBED
    README_EMBED --> GITHUB_RENDER
    RL_DIAGRAM --> CONCEPT_VIS
```

Sources: [README.md:7]()

### Animation Asset Usage

The `animation.gif` file is embedded directly in the main documentation to provide immediate visual feedback about the training process. This animation demonstrates:
- Agent interaction with the CartPole environment
- Learning progression over training episodes
- Visual representation of the reinforcement learning process in action

The asset is referenced using relative path syntax: `./assets/animation.gif`, indicating it resides in an `assets` subdirectory of the repository root.

Sources: [README.md:7]()

## External Documentation References

The documentation includes references to external resources that provide deeper technical explanations of the implementations.

### Blog Article Integration

The main `README.md` references an external blog article that provides detailed explanation of the `dqn.py` implementation:

```
The explanation for the `dqn.py` code is covered in the blog article
https://keon.io/deep-q-learning/
```

This creates a two-tier documentation structure:
1. **Repository documentation**: Quick overview and usage
2. **External detailed explanation**: In-depth technical coverage

**Documentation Reference Mapping**
```mermaid
graph TD
    subgraph "Repository Documentation"
        README_MAIN["README.md<br/>Repository Overview"]
        DQN_FILE["dqn.py<br/>Implementation Code"]
        DDQN_FILE["ddqn.py<br/>Enhanced Implementation"]
    end
    
    subgraph "External Resources"
        BLOG_ARTICLE["keon.io/deep-q-learning/<br/>Detailed DQN Explanation"]
        FUTURE_DDQN["Future DDQN Article<br/>Mentioned but not published"]
    end
    
    README_MAIN --> BLOG_ARTICLE
    README_MAIN --> DQN_FILE
    README_MAIN --> DDQN_FILE
    
    BLOG_ARTICLE --> DQN_FILE
    FUTURE_DDQN -.-> DDQN_FILE
    
    README_MAIN -.->|"References"| BLOG_ARTICLE
    README_MAIN -.->|"Plans for"| FUTURE_DDQN
```

Sources: [README.md:11-12](), [README.md:21-22]()

## Documentation Maintenance Notes

The documentation includes several maintenance and improvement notes that indicate the repository's evolution:

### Implementation Improvements

The `README.md` documents specific improvements made to the codebase:
- Addition of `load` and `save` functions for model persistence convenience
- Replacement of memory list with `deque` for memory management optimization
- Stability improvements in `ddqn.py` to address training instability in `dqn.py`

### Future Documentation Plans

The documentation indicates planned expansion:
- Reference to future DDQN article coverage
- Acknowledgment of training stability issues and their resolution

**Documentation Evolution Timeline**
```mermaid
timeline
    title "Documentation and Implementation Evolution"
    
    section "Initial Implementation"
        "Basic DQN" : "dqn.py implementation"
                   : "Blog article coverage"
    
    section "Improvements"
        "Code Enhancements" : "load/save functions added"
                           : "deque memory implementation"
    
    section "Stability Fixes"
        "DDQN Implementation" : "ddqn.py created"
                             : "Training stability improved"
    
    section "Documentation Plans"
        "Future Coverage" : "DDQN article planned"
                         : "Complete documentation set"
```

Sources: [README.md:15-18](), [README.md:21-22]()

## Asset File Organization

The documentation suggests a standard asset organization pattern typical of educational repositories:

| Asset Type | Location | Purpose | Integration Method |
|------------|----------|---------|-------------------|
| Training animations | `./assets/animation.gif` | Visual demonstration | Markdown embedding |
| Concept diagrams | `./assets/rl.png` | Educational visualization | Direct reference |
| Documentation | `README.md` | Primary user interface | Repository root |
| External resources | Blog articles | Detailed explanations | URL references |

This organization supports both immediate user engagement through visual assets and comprehensive learning through layered documentation approaches.

Sources: [README.md:7]()