<!-- source: DeepWiki mcp.deepwiki.com · repo ghliu/pytorch-ddpg · page 3 Core DDPG Components · fetched 2026-12-07 -->

# Core DDPG Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ddpg.py](ddpg.py)
- [memory.py](memory.py)
- [model.py](model.py)
- [random_process.py](random_process.py)

</details>



This document covers the four fundamental algorithmic components that implement the Deep Deterministic Policy Gradient (DDPG) reinforcement learning algorithm in this PyTorch implementation. These components work together to enable continuous control learning through actor-critic methods with experience replay and exploration noise.

For information about the training process and orchestration, see [Training and Evaluation](#5). For details about environment interfacing, see [Environment Interface](#4).

## Component Overview

The DDPG algorithm is implemented through four core components, each contained in its own module:

| Component | Module | Primary Classes | Purpose |
|-----------|---------|----------------|---------|
| DDPG Agent | `ddpg.py` | `DDPG` | Main algorithm orchestrator and policy updates |
| Neural Networks | `model.py` | `Actor`, `Critic` | Policy and value function approximation |
| Experience Replay | `memory.py` | `SequentialMemory`, `RingBuffer` | Experience storage and sampling |
| Exploration Noise | `random_process.py` | `OrnsteinUhlenbeckProcess` | Continuous action space exploration |

```mermaid
graph TB
    subgraph "DDPG Agent Core"
        DDPG["DDPG"]
        UPDATE_POLICY["update_policy()"]
        SELECT_ACTION["select_action()"]
        OBSERVE["observe()"]
    end
    
    subgraph "Neural Networks"
        ACTOR["Actor"]
        CRITIC["Critic"] 
        ACTOR_TARGET["Actor Target"]
        CRITIC_TARGET["Critic Target"]
    end
    
    subgraph "Experience Replay"
        SEQUENTIAL_MEMORY["SequentialMemory"]
        RING_BUFFER["RingBuffer"]
        SAMPLE_AND_SPLIT["sample_and_split()"]
    end
    
    subgraph "Exploration"
        OU_PROCESS["OrnsteinUhlenbeckProcess"]
        SAMPLE["sample()"]
        RESET_STATES["reset_states()"]
    end
    
    DDPG --> ACTOR
    DDPG --> CRITIC
    DDPG --> ACTOR_TARGET
    DDPG --> CRITIC_TARGET
    DDPG --> SEQUENTIAL_MEMORY
    DDPG --> OU_PROCESS
    
    UPDATE_POLICY --> SAMPLE_AND_SPLIT
    SELECT_ACTION --> SAMPLE
    OBSERVE --> SEQUENTIAL_MEMORY
    
    SEQUENTIAL_MEMORY --> RING_BUFFER
```

**Sources:** [ddpg.py:1-167](), [model.py:1-61](), [memory.py:1-268](), [random_process.py:1-49]()

## DDPG Agent Implementation

The `DDPG` class in [ddpg.py:17-167]() serves as the central coordinator that orchestrates all components. It maintains both online and target networks, handles the training loop, and manages the interaction between components.

### Key Architecture Elements

```mermaid
graph TB
    subgraph "DDPG Class Structure"
        INIT["__init__()"]
        UPDATE["update_policy()"]
        SELECT["select_action()"]
        OBSERVE_METHOD["observe()"]
        RESET_METHOD["reset()"]
        SAVE_LOAD["save_model() / load_weights()"]
    end
    
    subgraph "Network Management"
        ACTOR_NET["self.actor"]
        CRITIC_NET["self.critic"]
        ACTOR_TGT["self.actor_target"]
        CRITIC_TGT["self.critic_target"]
        ACTOR_OPT["self.actor_optim"]
        CRITIC_OPT["self.critic_optim"]
    end
    
    subgraph "Learning Components"
        MEMORY_COMP["self.memory"]
        RANDOM_PROC["self.random_process"]
        BATCH_SIZE["self.batch_size"]
        TAU["self.tau"]
        DISCOUNT["self.discount"]
    end
    
    INIT --> ACTOR_NET
    INIT --> CRITIC_NET
    INIT --> ACTOR_TGT
    INIT --> CRITIC_TGT
    INIT --> MEMORY_COMP
    INIT --> RANDOM_PROC
    
    UPDATE --> ACTOR_OPT
    UPDATE --> CRITIC_OPT
    SELECT --> RANDOM_PROC
    OBSERVE_METHOD --> MEMORY_COMP
```

### Core Methods

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `__init__()` | Component initialization | Network creation, optimizer setup, memory allocation |
| `update_policy()` | DDPG learning step | Critic update, actor update, target network soft updates |
| `select_action()` | Action selection | Policy evaluation, noise addition, epsilon decay |
| `observe()` | Experience storage | Memory buffer management, state tracking |
| `reset()` | Episode initialization | State reset, noise process reset |

The policy update mechanism implements the core DDPG algorithm through critic loss minimization and policy gradient ascent [ddpg.py:62-100]().

**Sources:** [ddpg.py:17-167]()

## Neural Network Models

The `model.py` module defines the Actor and Critic networks using PyTorch's `nn.Module`. Both networks use fan-in initialization and specific architectural patterns suited for continuous control.

### Actor Network Architecture

```mermaid
graph LR
    INPUT["Input States<br/>(nb_states)"] --> FC1["fc1<br/>Linear(nb_states, hidden1)"]
    FC1 --> RELU1["ReLU"]
    RELU1 --> FC2["fc2<br/>Linear(hidden1, hidden2)"] 
    FC2 --> RELU2["ReLU"]
    RELU2 --> FC3["fc3<br/>Linear(hidden2, nb_actions)"]
    FC3 --> TANH["Tanh"]
    TANH --> OUTPUT["Actions<br/>[-1, 1]"]
```

### Critic Network Architecture

```mermaid
graph LR
    STATE_INPUT["States<br/>(nb_states)"] --> FC1_C["fc1<br/>Linear(nb_states, hidden1)"]
    FC1_C --> RELU1_C["ReLU"]
    
    ACTION_INPUT["Actions<br/>(nb_actions)"] --> CONCAT["Concatenate"]
    RELU1_C --> CONCAT
    
    CONCAT --> FC2_C["fc2<br/>Linear(hidden1+nb_actions, hidden2)"]
    FC2_C --> RELU2_C["ReLU"]
    RELU2_C --> FC3_C["fc3<br/>Linear(hidden2, 1)"]
    FC3_C --> Q_VALUE["Q-Value"]
```

### Network Configuration

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `hidden1` | 400 | First hidden layer size |
| `hidden2` | 300 | Second hidden layer size |
| `init_w` | 3e-3 | Final layer weight initialization range |

The networks use fan-in initialization [model.py:10-13]() for hidden layers and uniform initialization for output layers [model.py:25-28](), [model.py:48-51]().

**Sources:** [model.py:15-61]()

## Experience Replay System

The experience replay mechanism uses a `SequentialMemory` class that stores experiences in ring buffers for efficient memory management and sampling.

### Memory Architecture

```mermaid
graph TB
    subgraph "SequentialMemory"
        SEQUENTIAL["SequentialMemory<br/>(limit, window_length)"]
        SAMPLE_METHOD["sample()"]
        SAMPLE_SPLIT["sample_and_split()"]
        APPEND_METHOD["append()"]
    end
    
    subgraph "Ring Buffer Storage"
        OBSERVATIONS["observations<br/>RingBuffer"]
        ACTIONS["actions<br/>RingBuffer"] 
        REWARDS["rewards<br/>RingBuffer"]
        TERMINALS["terminals<br/>RingBuffer"]
    end
    
    subgraph "Experience Structure"
        EXPERIENCE["Experience<br/>namedtuple"]
        STATE0["state0"]
        ACTION["action"]
        REWARD["reward"]
        STATE1["state1"] 
        TERMINAL1["terminal1"]
    end
    
    SEQUENTIAL --> OBSERVATIONS
    SEQUENTIAL --> ACTIONS
    SEQUENTIAL --> REWARDS
    SEQUENTIAL --> TERMINALS
    
    SAMPLE_METHOD --> EXPERIENCE
    EXPERIENCE --> STATE0
    EXPERIENCE --> ACTION
    EXPERIENCE --> REWARD
    EXPERIENCE --> STATE1
    EXPERIENCE --> TERMINAL1
```

### Key Operations

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `append()` | Store experience | Adds to ring buffers [memory.py:207-216]() |
| `sample()` | Batch sampling | Random index selection, experience construction [memory.py:129-180]() |
| `sample_and_split()` | DDPG-ready batches | Returns separated state, action, reward, terminal batches [memory.py:182-204]() |

The `RingBuffer` class [memory.py:36-62]() provides efficient circular buffer storage with O(1) append operations and automatic overwriting of old experiences.

**Sources:** [memory.py:116-226](), [memory.py:36-62](), [memory.py:12-33]()

## Exploration Strategy

The exploration component implements the Ornstein-Uhlenbeck process for generating temporally correlated noise suitable for continuous control tasks.

### Noise Process Implementation

```mermaid
graph LR
    subgraph "OrnsteinUhlenbeckProcess"
        INIT_OU["__init__()<br/>(theta, mu, sigma, dt, size)"]
        SAMPLE_OU["sample()"]
        RESET_OU["reset_states()"]
        X_PREV["x_prev"]
    end
    
    subgraph "Process Parameters"
        THETA["theta<br/>(mean reversion)"]
        MU["mu<br/>(long-term mean)"] 
        SIGMA["sigma<br/>(volatility)"]
        DT["dt<br/>(time step)"]
    end
    
    subgraph "Annealing"
        ANNEALED["AnnealedGaussianProcess"]
        CURRENT_SIGMA["current_sigma"]
        N_STEPS["n_steps"]
    end
    
    INIT_OU --> THETA
    INIT_OU --> MU
    INIT_OU --> SIGMA
    INIT_OU --> DT
    
    SAMPLE_OU --> X_PREV
    SAMPLE_OU --> CURRENT_SIGMA
    
    RESET_OU --> X_PREV
    
    OrnsteinUhlenbeckProcess --> ANNEALED
    ANNEALED --> N_STEPS
```

### Process Equation

The Ornstein-Uhlenbeck process generates noise according to the stochastic differential equation implemented in [random_process.py:42-46]():

```
x_t = x_{t-1} + θ(μ - x_{t-1})dt + σ√dt * N(0,1)
```

Where the parameters control the noise characteristics for effective exploration in continuous action spaces.

**Sources:** [random_process.py:32-49](), [random_process.py:10-29]()

## Component Interactions

The core components interact through well-defined interfaces during the DDPG training process:

```mermaid
sequenceDiagram
    participant Agent as "DDPG Agent"
    participant Actor as "Actor Network"
    participant Critic as "Critic Network"
    participant Memory as "SequentialMemory"
    participant Noise as "OrnsteinUhlenbeckProcess"
    
    Agent->>Actor: select_action(state)
    Actor->>Agent: policy_action
    Agent->>Noise: sample()
    Noise->>Agent: exploration_noise
    Agent->>Agent: action = policy + noise
    
    Note over Agent: Environment interaction
    
    Agent->>Memory: observe(reward, next_state, done)
    Memory->>Memory: append experience
    
    Agent->>Memory: sample_and_split(batch_size)
    Memory->>Agent: state_batch, action_batch, reward_batch
    
    Agent->>Critic: forward(states, actions)
    Critic->>Agent: q_values
    Agent->>Actor: forward(states)  
    Actor->>Agent: policy_actions
    Agent->>Critic: forward(states, policy_actions)
    Critic->>Agent: policy_q_values
    
    Agent->>Agent: update_policy()
```

This interaction pattern enables the DDPG agent to learn continuous control policies through the coordinated operation of all four core components.

**Sources:** [ddpg.py:62-100](), [ddpg.py:124-135](), [ddpg.py:114-117]()

---

