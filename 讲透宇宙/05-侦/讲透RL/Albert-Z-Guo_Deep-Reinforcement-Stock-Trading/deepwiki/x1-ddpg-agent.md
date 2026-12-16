<!-- source: DeepWiki mcp.deepwiki.com · repo Albert-Z-Guo/Deep-Reinforcement-Stock-Trading · extra page DDPG Agent · fetched 2026-11-13 -->

# DDPG Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/DDPG.py](agents/DDPG.py)

</details>



## Purpose and Scope

This document covers the Deep Deterministic Policy Gradient (DDPG) agent implementation for the stock trading system. The DDPG agent uses an actor-critic architecture with continuous action spaces adapted for discrete trading actions (hold, buy, sell). 

For information about other reinforcement learning agents in the system, see [DQN Agent](#3.1.1) and [DDQN Agent](#3.1.3). For general RL agent interfaces and training procedures, see [Training System](#4).

## Architecture Overview

The DDPG agent implements the Deep Deterministic Policy Gradient algorithm with the following key components:

- **Actor Network**: Learns the policy mapping from states to actions
- **Critic Network**: Learns the Q-function for state-action value estimation  
- **Target Networks**: Stabilized versions of both actor and critic networks
- **Experience Replay**: Buffer for storing and sampling past experiences
- **Exploration Strategy**: Ornstein-Uhlenbeck noise for action exploration

```mermaid
graph TB
    subgraph "DDPG Agent Components"
        AGENT[Agent<br/>Portfolio + DDPG Logic]
        ACTOR[ActorNetwork<br/>Policy Learning]
        CRITIC[CriticNetwork<br/>Value Learning]
        NOISE[OUNoise<br/>Exploration Strategy]
        MEMORY[Experience Buffer<br/>deque maxlen=100]
    end
    
    subgraph "Target Networks"
        TARGET_ACTOR[Target Actor<br/>Stable Policy]
        TARGET_CRITIC[Target Critic<br/>Stable Q-values]
    end
    
    subgraph "Training Flow"
        STATE[State Input<br/>13 dimensions]
        ACTION[Action Output<br/>3 dimensions]
        REWARD[Reward Signal]
        REPLAY[Experience Replay<br/>Batch Size: 90]
    end
    
    AGENT --> ACTOR
    AGENT --> CRITIC
    AGENT --> NOISE
    AGENT --> MEMORY
    
    ACTOR --> TARGET_ACTOR
    CRITIC --> TARGET_CRITIC
    
    STATE --> ACTOR
    ACTOR --> ACTION
    NOISE --> ACTION
    ACTION --> REWARD
    REWARD --> MEMORY
    MEMORY --> REPLAY
    
    REPLAY --> ACTOR
    REPLAY --> CRITIC
    REPLAY --> TARGET_ACTOR
    REPLAY --> TARGET_CRITIC
```

**Sources:** [agents/DDPG.py:131-194]()

## Network Architectures

### Actor Network

The `ActorNetwork` class implements the policy network that maps states to action probabilities:

| Component | Specification |
|-----------|---------------|
| Input Layer | State size dimensions |
| Hidden Layer 1 | 24 units, ReLU activation |
| Hidden Layer 2 | 48 units, ReLU activation |
| Hidden Layer 3 | 24 units, ReLU activation |
| Output Layer | 3 units, Softmax activation |

```mermaid
graph LR
    subgraph "Actor Network Architecture"
        INPUT[State Input<br/>state_size dims]
        H1[Dense Layer<br/>24 units, ReLU]
        H2[Dense Layer<br/>48 units, ReLU]
        H3[Dense Layer<br/>24 units, ReLU]
        OUTPUT[Action Output<br/>3 units, Softmax]
    end
    
    subgraph "Training Components"
        POLICY_GRAD[Policy Gradients<br/>∂Q/∂a * ∂a/∂θ]
        ADAM_OPT[Adam Optimizer<br/>lr=0.001]
        TARGET_UPDATE[Target Network<br/>Soft Update τ=0.001]
    end
    
    INPUT --> H1
    H1 --> H2
    H2 --> H3
    H3 --> OUTPUT
    
    OUTPUT --> POLICY_GRAD
    POLICY_GRAD --> ADAM_OPT
    ADAM_OPT --> TARGET_UPDATE
```

**Sources:** [agents/DDPG.py:28-65]()

### Critic Network

The `CriticNetwork` class implements the Q-function that evaluates state-action pairs:

| Component | Specification |
|-----------|---------------|
| State Input | State size dimensions |
| Action Input | 3 dimensions (action probabilities) |
| Concatenation | States + Actions |
| Hidden Layer 1 | 24 units, ReLU activation |
| Hidden Layer 2 | 48 units, ReLU activation |
| Hidden Layer 3 | 24 units, ReLU activation |
| Output Layer | 3 units, ReLU activation |

```mermaid
graph TB
    subgraph "Critic Network Architecture"
        STATE_IN[State Input<br/>state_size dims]
        ACTION_IN[Action Input<br/>3 dims]
        CONCAT[Concatenate<br/>States + Actions]
        C1[Dense Layer<br/>24 units, ReLU]
        C2[Dense Layer<br/>48 units, ReLU]
        C3[Dense Layer<br/>24 units, ReLU]
        Q_OUT[Q-Value Output<br/>3 units, ReLU]
    end
    
    subgraph "Gradient Computation"
        ACTION_GRADS[Action Gradients<br/>∂Q/∂a]
        MSE_LOSS[MSE Loss<br/>Q-Learning Update]
    end
    
    STATE_IN --> CONCAT
    ACTION_IN --> CONCAT
    CONCAT --> C1
    C1 --> C2
    C2 --> C3
    C3 --> Q_OUT
    
    Q_OUT --> ACTION_GRADS
    Q_OUT --> MSE_LOSS
```

**Sources:** [agents/DDPG.py:67-102]()

## Exploration Strategy

### Ornstein-Uhlenbeck Noise

The `OUNoise` class implements temporally correlated noise for exploration:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `mu` | 0.0 | Mean reversion level |
| `theta` | 0.15 | Mean reversion speed |
| `max_sigma` | 0.3 | Maximum noise intensity |
| `min_sigma` | 0.3 | Minimum noise intensity |
| `decay_period` | 100000 | Noise decay period |

The noise evolution follows the stochastic differential equation:
```
dx = θ(μ - x)dt + σdW
```

**Sources:** [agents/DDPG.py:105-129]()

## Training Process

### Experience Replay

The training process uses experience replay with the following steps:

```mermaid
graph TD
    subgraph "Experience Collection"
        STATE[Current State]
        ACTOR_PREDICT[Actor Prediction<br/>actor.model.predict]
        NOISE_ADD[Add OU Noise<br/>noise.get_actions]
        ACTION[Final Action]
        EXECUTE[Execute Trade]
        REWARD[Calculate Reward]
        NEXT_STATE[Next State]
        STORE[Store Experience<br/>memory.append]
    end
    
    subgraph "Batch Learning"
        SAMPLE[Sample Mini-batch<br/>buffer_size=90]
        COMPUTE_Y[Compute Target<br/>y = r + γQ_target]
        UPDATE_CRITIC[Update Critic<br/>train_on_batch]
        COMPUTE_GRADS[Compute Action Gradients<br/>critic.gradients]
        UPDATE_ACTOR[Update Actor<br/>actor.train]
        UPDATE_TARGETS[Update Target Networks<br/>soft update τ=0.001]
    end
    
    STATE --> ACTOR_PREDICT
    ACTOR_PREDICT --> NOISE_ADD
    NOISE_ADD --> ACTION
    ACTION --> EXECUTE
    EXECUTE --> REWARD
    REWARD --> NEXT_STATE
    NEXT_STATE --> STORE
    
    STORE --> SAMPLE
    SAMPLE --> COMPUTE_Y
    COMPUTE_Y --> UPDATE_CRITIC
    UPDATE_CRITIC --> COMPUTE_GRADS
    COMPUTE_GRADS --> UPDATE_ACTOR
    UPDATE_ACTOR --> UPDATE_TARGETS
```

**Sources:** [agents/DDPG.py:166-194]()

## Key Hyperparameters

| Parameter | Value | Location | Purpose |
|-----------|-------|----------|---------|
| `gamma` | 0.95 | [agents/DDPG.py:140]() | Discount factor |
| `tau` | 0.001 | [agents/DDPG.py:143]() | Target network update rate |
| `learning_rate_actor` | 0.001 | [agents/DDPG.py:144]() | Actor network learning rate |
| `learning_rate_critic` | 0.001 | [agents/DDPG.py:145]() | Critic network learning rate |
| `buffer_size` | 90 | [agents/DDPG.py:138]() | Experience replay batch size |
| `memory_size` | 100 | [agents/DDPG.py:137]() | Maximum memory buffer size |

## Agent Interface

### Core Methods

The `Agent` class provides the following key methods:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `act(state, t)` | Select action for given state | `state`: current state, `t`: timestep |
| `remember(state, actions, reward, next_state, done)` | Store experience | Experience tuple |
| `experience_replay()` | Perform batch learning | None |
| `reset()` | Reset agent and noise | None |

### Action Selection

```mermaid
graph LR
    subgraph "Action Selection Process"
        INPUT_STATE[Input State<br/>13 dimensions]
        ACTOR_FORWARD[Actor Forward Pass<br/>actor.model.predict]
        NOISE_CHECK{Training Mode?}
        ADD_NOISE[Add OU Noise<br/>noise.get_actions]
        FINAL_ACTION[Final Action<br/>3 probabilities]
    end
    
    INPUT_STATE --> ACTOR_FORWARD
    ACTOR_FORWARD --> NOISE_CHECK
    NOISE_CHECK -->|Yes| ADD_NOISE
    NOISE_CHECK -->|No| FINAL_ACTION
    ADD_NOISE --> FINAL_ACTION
```

**Sources:** [agents/DDPG.py:160-164]()

## Implementation Notes

### TensorFlow Configuration

The implementation uses TensorFlow 1.x compatibility mode with specific GPU configuration:

```python
# Tensorflow GPU configuration
config = tf.compat.v1.ConfigProto()
config.gpu_options.allow_growth = True
sess = tf.compat.v1.Session(config=config)
tf.compat.v1.keras.backend.set_session(sess)
tf.compat.v1.disable_eager_execution()
```

### Portfolio Integration

The `Agent` class inherits from `Portfolio`, providing integrated portfolio management capabilities including balance tracking, inventory management, and performance metrics.

**Sources:** [agents/DDPG.py:13-18](), [agents/DDPG.py:131-133]()

---

