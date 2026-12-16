<!-- source: DeepWiki mcp.deepwiki.com · repo keon/deep-q-learning · page 3 System Architecture · fetched 2026-12-07 -->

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

