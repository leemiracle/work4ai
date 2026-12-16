<!-- source: DeepWiki mcp.deepwiki.com · repo keon/deep-q-learning · page 2 Core Algorithm Implementations · fetched 2026-12-07 -->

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

