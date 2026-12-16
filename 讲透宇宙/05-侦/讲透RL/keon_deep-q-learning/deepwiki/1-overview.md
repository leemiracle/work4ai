<!-- source: DeepWiki mcp.deepwiki.com · repo keon/deep-q-learning · page 1 Overview · fetched 2026-12-07 -->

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

