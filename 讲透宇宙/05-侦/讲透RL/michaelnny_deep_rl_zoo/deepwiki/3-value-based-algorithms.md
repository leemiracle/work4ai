<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · page 3 Value-Based Algorithms · fetched 2026-12-07 -->

# Value-Based Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/c51_dqn/run_atari.py](deep_rl_zoo/c51_dqn/run_atari.py)
- [deep_rl_zoo/double_dqn/run_classic.py](deep_rl_zoo/double_dqn/run_classic.py)
- [deep_rl_zoo/dqn/run_atari.py](deep_rl_zoo/dqn/run_atari.py)
- [deep_rl_zoo/dqn/run_classic.py](deep_rl_zoo/dqn/run_classic.py)
- [deep_rl_zoo/drqn/run_atari.py](deep_rl_zoo/drqn/run_atari.py)
- [deep_rl_zoo/drqn/run_classic.py](deep_rl_zoo/drqn/run_classic.py)
- [deep_rl_zoo/iqn/run_classic.py](deep_rl_zoo/iqn/run_classic.py)
- [deep_rl_zoo/prioritized_dqn/run_classic.py](deep_rl_zoo/prioritized_dqn/run_classic.py)
- [deep_rl_zoo/qr_dqn/run_classic.py](deep_rl_zoo/qr_dqn/run_classic.py)

</details>



## Purpose and Scope

This document introduces value-based reinforcement learning algorithms implemented in Deep RL Zoo. Value-based methods learn action-value functions (Q-functions) that estimate the expected return for taking each action in a given state. These algorithms form the foundation for many modern RL approaches and include DQN, its variants, recurrent extensions, and distributional methods.

This page covers the common infrastructure, design patterns, and high-level architecture shared across all value-based algorithms. For detailed documentation on specific algorithm families, see:
- [DQN and Variants](#3.1) - DQN, Double DQN, Prioritized DQN
- [Recurrent Q-Learning](#3.2) - DRQN, R2D2
- [Distributional RL Algorithms](#3.3) - C51, QR-DQN, IQN

For policy-based approaches (REINFORCE, A2C, PPO, IMPALA), see [Policy-Based Algorithms](#4). For exploration-enhanced variants (NGU, Agent57), see [Exploration-Enhanced Algorithms](#5).

---

## Value-Based Learning Overview

Value-based algorithms learn to estimate Q-values Q(s,a) representing the expected cumulative reward from taking action *a* in state *s* and following the optimal policy thereafter. The agent selects actions by choosing the action with the highest Q-value (greedy policy), often with ε-greedy exploration.

### Key Characteristics

| Characteristic | Value-Based | Policy-Based |
|---|---|---|
| **What is learned** | Q-function Q(s,a) | Policy π(a\|s) |
| **Action selection** | argmax_a Q(s,a) | Sample from π(a\|s) |
| **Learning objective** | Bellman equation | Policy gradient |
| **Experience replay** | Yes (off-policy) | No (on-policy, typically) |
| **Sample efficiency** | High | Lower |
| **Action space** | Discrete only | Discrete or continuous |

**Sources:** [deep_rl_zoo/dqn/agent.py](), [deep_rl_zoo/networks/value.py]()

---

## Core Components Architecture

```mermaid
graph TB
    subgraph "Algorithm Module (e.g., dqn/)"
        RunScript["run_atari.py / run_classic.py<br/>Entry point with FLAGS"]
        AgentClass["agent.Dqn / agent.DoubleDqn<br/>Agent implementation"]
    end
    
    subgraph "Network Module (networks/value.py)"
        DqnMlpNet["DqnMlpNet<br/>Q-network for vector states"]
        DqnConvNet["DqnConvNet<br/>Q-network for image states"]
        DrqnConvNet["DrqnConvNet<br/>+LSTM for recurrence"]
        C51DqnConvNet["C51DqnConvNet<br/>Categorical distribution"]
        QRDqnMlpNet["QRDqnMlpNet<br/>Quantile regression"]
        IqnMlpNet["IqnMlpNet<br/>Implicit quantiles"]
    end
    
    subgraph "Experience Replay (replay.py)"
        UniformReplay["UniformReplay<br/>Random sampling"]
        PrioritizedReplay["PrioritizedReplay<br/>TD-error weighted sampling"]
        TransitionAccumulator["TransitionAccumulator<br/>Builds complete transitions"]
        TransitionStructure["TransitionStructure<br/>s_tm1, a_tm1, r_t, s_t, done"]
    end
    
    subgraph "Training Orchestration (main_loop.py)"
        SingleThread["run_single_thread_training_iterations<br/>Sequential training"]
        ParallelThread["run_parallel_training_iterations<br/>Actor-learner distributed"]
    end
    
    subgraph "Evaluation (greedy_actors.py)"
        EpsilonGreedyActor["EpsilonGreedyActor<br/>Deterministic policy"]
        DrqnEpsilonGreedyActor["DrqnEpsilonGreedyActor<br/>+LSTM hidden state"]
        IqnEpsilonGreedyActor["IqnEpsilonGreedyActor<br/>+quantile sampling"]
    end
    
    subgraph "Support Systems"
        Schedule["LinearSchedule<br/>Epsilon decay"]
        Checkpoint["PyTorchCheckpoint<br/>Save/load networks"]
        GymEnv["gym_env.create_atari_environment<br/>gym_env.create_classic_environment"]
    end
    
    RunScript --> AgentClass
    RunScript --> DqnMlpNet
    RunScript --> DqnConvNet
    RunScript --> SingleThread
    
    AgentClass --> DqnMlpNet
    AgentClass --> DqnConvNet
    AgentClass --> UniformReplay
    AgentClass --> PrioritizedReplay
    AgentClass --> TransitionAccumulator
    
    SingleThread --> AgentClass
    SingleThread --> EpsilonGreedyActor
    SingleThread --> GymEnv
    
    AgentClass --> Schedule
    RunScript --> Checkpoint
    
    style AgentClass fill:#ffcccc
    style DqnMlpNet fill:#ccccff
    style UniformReplay fill:#ccffcc
```

**Diagram: Value-Based Algorithm Component Architecture**

This diagram shows the modular design where algorithm implementations (agent classes) compose network architectures, replay buffers, and training orchestration. Each algorithm variant can swap components while maintaining the same interfaces.

**Sources:** [deep_rl_zoo/dqn/run_atari.py:1-220](), [deep_rl_zoo/dqn/agent.py](), [deep_rl_zoo/networks/value.py](), [deep_rl_zoo/replay.py]()

---

## Training Pipeline

### Single-Thread Training Flow

Most value-based algorithms use single-threaded training where the agent alternates between environment interaction and network updates:

```mermaid
graph LR
    subgraph "Environment Interaction"
        Observe["Observe s_t"]
        Forward["network(s_t)<br/>.q_values"]
        Select["epsilon_greedy(Q)<br/>Select action a_t"]
        Execute["env.step(a_t)"]
        Store["accumulator.step<br/>transition"]
    end
    
    subgraph "Learning Update"
        Check{"step_t %<br/>learn_interval<br/>== 0?"}
        Sample["replay.sample<br/>(batch_size)"]
        Compute["compute_loss<br/>Bellman TD error"]
        Backward["optimizer.step"]
        UpdateTarget{"update_t %<br/>target_interval<br/>== 0?"}
        CopyWeights["target_net.load_state_dict<br/>(online_net)"]
    end
    
    Observe --> Forward
    Forward --> Select
    Select --> Execute
    Execute --> Store
    Store --> Check
    
    Check -->|Yes| Sample
    Sample --> Compute
    Compute --> Backward
    Backward --> UpdateTarget
    UpdateTarget -->|Yes| CopyWeights
    CopyWeights --> Observe
    UpdateTarget -->|No| Observe
    Check -->|No| Observe
```

**Diagram: Single-Thread Training Pipeline**

The agent performs environment steps and accumulates transitions. Every `learn_interval` steps, it samples a batch from replay and performs a learning update. The target network is periodically synchronized from the online network.

**Sources:** [deep_rl_zoo/dqn/run_atari.py:85-220](), [deep_rl_zoo/main_loop.py]()

---

## Agent Class Structure

All value-based agents follow a common interface pattern:

```mermaid
classDiagram
    class Agent {
        +step(timestep) action
        +reset() None
        +statistics dict
    }
    
    class Dqn {
        -network DqnConvNet
        -target_network DqnConvNet
        -optimizer Adam
        -replay UniformReplay
        -transition_accumulator TransitionAccumulator
        -exploration_epsilon LinearSchedule
        +step(timestep) action
        +reset() None
        -_compute_loss(transitions) loss
        -_update_target_network() None
    }
    
    class DoubleDqn {
        -network DqnConvNet
        -target_network DqnConvNet
        +_compute_loss(transitions) loss
    }
    
    class PrioritizedDqn {
        -replay PrioritizedReplay
        +_compute_loss(transitions) loss, priorities
    }
    
    class Drqn {
        -network DrqnConvNet
        -hidden_state tensor
        -unroll_length int
        +step(timestep) action
        +reset() None
    }
    
    Agent <|-- Dqn
    Dqn <|-- DoubleDqn
    Dqn <|-- PrioritizedDqn
    Dqn <|-- Drqn
```

**Diagram: Agent Class Hierarchy**

All agents implement the `Agent` interface with `step()`, `reset()`, and `statistics` properties. Base `Dqn` contains common logic for Q-learning with target networks. Variants override `_compute_loss()` to implement specific algorithmic improvements.

**Sources:** [deep_rl_zoo/dqn/agent.py](), [deep_rl_zoo/double_dqn/agent.py](), [deep_rl_zoo/prioritized_dqn/agent.py](), [deep_rl_zoo/drqn/agent.py]()

---

## Algorithm Categories

The repository implements three main categories of value-based algorithms:

### DQN and Variants

Basic Q-learning algorithms that learn point estimates of Q-values:

| Algorithm | Key Feature | Replay Type | Network |
|---|---|---|---|
| **DQN** | Target network stability | UniformReplay | DqnMlpNet / DqnConvNet |
| **Double DQN** | Reduces overestimation bias | UniformReplay | DqnMlpNet / DqnConvNet |
| **Prioritized DQN** | Prioritizes important transitions | PrioritizedReplay | DqnMlpNet / DqnConvNet |

**Implementation Files:**
- [deep_rl_zoo/dqn/]()
- [deep_rl_zoo/double_dqn/]()
- [deep_rl_zoo/prioritized_dqn/]()

See [DQN and Variants](#3.1) for detailed documentation.

### Recurrent Q-Learning

Handles partial observability using recurrent networks:

| Algorithm | Key Feature | Network | Training Mode |
|---|---|---|---|
| **DRQN** | LSTM for memory | DrqnConvNet | Single-thread |
| **R2D2** | Distributed + burn-in + prioritized replay | R2d2DqnConvNet | Distributed actor-learner |

**Implementation Files:**
- [deep_rl_zoo/drqn/]()
- [deep_rl_zoo/r2d2/]()

See [Recurrent Q-Learning](#3.2) for detailed documentation.

### Distributional RL

Models the full distribution of returns rather than expected values:

| Algorithm | Distribution Type | Loss Function | Network |
|---|---|---|---|
| **C51** | Categorical (fixed support) | Cross-entropy | C51DqnConvNet |
| **QR-DQN** | Quantile (fixed locations) | Quantile Huber | QRDqnMlpNet / QRDqnConvNet |
| **IQN** | Implicit quantile (continuous) | Quantile Huber | IqnMlpNet / IqnConvNet |

**Implementation Files:**
- [deep_rl_zoo/c51_dqn/]()
- [deep_rl_zoo/qr_dqn/]()
- [deep_rl_zoo/iqn/]()

See [Distributional RL Algorithms](#3.3) for detailed documentation.

**Sources:** [deep_rl_zoo/dqn/run_atari.py:1-50](), [deep_rl_zoo/c51_dqn/run_atari.py:15-18](), [deep_rl_zoo/drqn/run_atari.py:15-18]()

---

## Common Implementation Patterns

### Target Network Pattern

All value-based algorithms use a target network to stabilize learning:

```python
# Initialize online and target networks (identical architectures)
network = DqnConvNet(state_dim=state_dim, action_dim=action_dim)
target_network = DqnConvNet(state_dim=state_dim, action_dim=action_dim)
target_network.load_state_dict(network.state_dict())

# During learning
q_values = network(states).q_values
target_q_values = target_network(next_states).q_values

# Periodic synchronization
if update_count % target_net_update_interval == 0:
    target_network.load_state_dict(network.state_dict())
```

**Sources:** [deep_rl_zoo/dqn/agent.py]()

### Epsilon-Greedy Exploration

Action selection uses ε-greedy policy with linear decay:

```python
# Create epsilon schedule
exploration_epsilon_schedule = LinearSchedule(
    begin_t=int(min_replay_size),
    decay_steps=int(exploration_epsilon_decay_step),
    begin_value=1.0,  # Pure random exploration initially
    end_value=0.01    # 99% greedy after decay
)

# During training
epsilon = exploration_epsilon_schedule(timestep)
if random.random() < epsilon:
    action = random.choice(range(action_dim))  # Explore
else:
    action = torch.argmax(q_values)  # Exploit
```

**Sources:** [deep_rl_zoo/dqn/run_atari.py:135-154](), [deep_rl_zoo/schedule.py]()

### Experience Replay Structure

All algorithms use the same transition structure:

```python
TransitionStructure = collections.namedtuple(
    'TransitionStructure',
    's_tm1, a_tm1, r_t, s_t, done'
)

# Building transitions
transition_accumulator = TransitionAccumulator()
transition_accumulator.step(timestep, action)
if timestep.last():
    transitions = transition_accumulator.get()
    for transition in transitions:
        replay.add(transition)
```

**Sources:** [deep_rl_zoo/replay.py](), [deep_rl_zoo/dqn/run_atari.py:199]()

---

## Network Architectures

### MLP Networks (Classic Control)

For low-dimensional vector observations (CartPole, LunarLander):

```mermaid
graph LR
    Input["state vector<br/>(state_dim,)"]
    FC1["Linear(state_dim, 512)"]
    ReLU1["ReLU"]
    FC2["Linear(512, 512)"]
    ReLU2["ReLU"]
    Output["Linear(512, action_dim)"]
    QValues["Q-values<br/>(action_dim,)"]
    
    Input --> FC1
    FC1 --> ReLU1
    ReLU1 --> FC2
    FC2 --> ReLU2
    ReLU2 --> Output
    Output --> QValues
```

**Diagram: DqnMlpNet Architecture**

**Sources:** [deep_rl_zoo/networks/value.py:DqnMlpNet]()

### CNN Networks (Atari)

For high-dimensional image observations (Atari games):

```mermaid
graph LR
    Input["stacked frames<br/>(4, 84, 84)"]
    Backbone["NatureCnnBackboneNet<br/>Conv2d layers"]
    Features["features<br/>(3136,)"]
    FC["Linear(3136, 512)"]
    ReLU["ReLU"]
    Output["Linear(512, action_dim)"]
    QValues["Q-values<br/>(action_dim,)"]
    
    Input --> Backbone
    Backbone --> Features
    Features --> FC
    FC --> ReLU
    ReLU --> Output
    Output --> QValues
```

**Diagram: DqnConvNet Architecture**

The `NatureCnnBackboneNet` implements the standard 3-layer CNN from the original DQN paper:
- Conv2d(4, 32, kernel_size=8, stride=4)
- Conv2d(32, 64, kernel_size=4, stride=2)
- Conv2d(64, 64, kernel_size=3, stride=1)

**Sources:** [deep_rl_zoo/networks/value.py:DqnConvNet](), [deep_rl_zoo/networks/value.py:NatureCnnBackboneNet]()

---

## Environment Setup

### Atari Environment Configuration

```python
def create_atari_environment(
    env_name='Pong',
    frame_height=84,
    frame_width=84,
    frame_skip=4,
    frame_stack=4,
    max_episode_steps=108000,
    seed=1,
    noop_max=30,
    terminal_on_life_loss=True
)
```

Key preprocessing steps:
1. **NoopResetEnv** - Random no-op actions at reset for stochasticity
2. **MaxAndSkipEnv** - Frame skipping with max pooling
3. **EpisodicLifeEnv** - Treat life loss as episode end
4. **FireResetEnv** - Press FIRE on reset for games requiring it
5. **ResizeAndGrayscaleEnv** - Convert to 84×84 grayscale
6. **FrameStackEnv** - Stack last 4 frames

**Sources:** [deep_rl_zoo/gym_env.py:create_atari_environment](), [deep_rl_zoo/dqn/run_atari.py:99-120]()

### Classic Control Configuration

```python
def create_classic_environment(
    env_name='CartPole-v1',
    seed=1,
    obscure_epsilon=0.0  # For DRQN: induce partial observability
)
```

Simpler preprocessing:
1. **ClipRewardEnv** - Clip rewards to [-1, 1] (optional)
2. **ObscureObservationEnv** - Randomly zero observations (for DRQN)

**Sources:** [deep_rl_zoo/gym_env.py:create_classic_environment](), [deep_rl_zoo/dqn/run_classic.py:88-92]()

---

## Training Configuration

### Standard Hyperparameters

Typical configuration for DQN on Atari:

| Parameter | Value | Purpose |
|---|---|---|
| `replay_capacity` | 1,000,000 | Maximum transitions stored |
| `min_replay_size` | 50,000 | Warmup period before learning |
| `batch_size` | 32 | Samples per update |
| `learning_rate` | 0.00025 | Adam optimizer LR |
| `discount` | 0.99 | Discount factor γ |
| `learn_interval` | 4 | Steps between updates |
| `target_net_update_interval` | 2,500 | Updates between target sync |
| `exploration_epsilon_begin_value` | 1.0 | Initial exploration rate |
| `exploration_epsilon_end_value` | 0.01 | Final exploration rate |
| `exploration_epsilon_decay_step` | 1,000,000 | Steps to decay epsilon |

**Sources:** [deep_rl_zoo/dqn/run_atari.py:36-82]()

### Prioritized Replay Configuration

Additional parameters for prioritized experience replay:

| Parameter | Value | Purpose |
|---|---|---|
| `priority_exponent` | 0.6 | Controls prioritization strength (α) |
| `importance_sampling_exponent_begin_value` | 0.4 | Initial IS correction (β) |
| `importance_sampling_exponent_end_value` | 1.0 | Final IS correction |
| `normalize_weights` | True | Normalize importance weights |

**Sources:** [deep_rl_zoo/prioritized_dqn/run_classic.py:51-54](), [deep_rl_zoo/c51_dqn/run_atari.py:57-60]()

---

## Loss Functions

### Standard DQN Loss

```python
def _compute_loss(transitions):
    # Q(s,a) from online network
    q_values = network(transitions.s_tm1).q_values
    q_values_selected = q_values.gather(1, transitions.a_tm1)
    
    # Target: r + γ * max_a' Q_target(s', a')
    with torch.no_grad():
        target_q_values = target_network(transitions.s_t).q_values
        target_q_values_max = target_q_values.max(dim=1, keepdim=True).values
        target = transitions.r_t + discount * target_q_values_max * (1 - transitions.done)
    
    # MSE or Huber loss
    loss = F.smooth_l1_loss(q_values_selected, target)
    return loss
```

**Sources:** [deep_rl_zoo/dqn/agent.py]()

### Double DQN Loss

```python
def _compute_loss(transitions):
    # Select action using online network
    online_q_values = network(transitions.s_t).q_values
    best_actions = online_q_values.argmax(dim=1, keepdim=True)
    
    # Evaluate using target network (decoupled selection and evaluation)
    target_q_values = target_network(transitions.s_t).q_values
    target_q_values_selected = target_q_values.gather(1, best_actions)
    
    target = transitions.r_t + discount * target_q_values_selected * (1 - transitions.done)
    
    # Rest is same as DQN
    ...
```

This decoupling reduces overestimation bias by separating action selection from value estimation.

**Sources:** [deep_rl_zoo/double_dqn/agent.py]()

---

## State Compression

For memory efficiency, Atari frames can be compressed before storing in replay:

```python
if compress_state:
    def encoder(transition):
        return transition._replace(
            s_tm1=replay_lib.compress_array(transition.s_tm1),
            s_t=replay_lib.compress_array(transition.s_t),
        )
    
    def decoder(transition):
        return transition._replace(
            s_tm1=replay_lib.uncompress_array(transition.s_tm1),
            s_t=replay_lib.uncompress_array(transition.s_t),
        )
else:
    encoder = None
    decoder = None

replay = UniformReplay(
    capacity=replay_capacity,
    structure=TransitionStructure,
    encoder=encoder,
    decoder=decoder,
)
```

Compression uses PNG encoding to reduce memory footprint by ~10x for Atari images.

**Sources:** [deep_rl_zoo/dqn/run_atari.py:143-167](), [deep_rl_zoo/replay.py:compress_array, uncompress_array]()

---

## Evaluation

### Greedy Actor Pattern

Evaluation uses a separate actor with fixed low epsilon:

```python
eval_agent = greedy_actors.EpsilonGreedyActor(
    network=network,  # Shared network with training agent
    exploration_epsilon=0.01,  # Fixed low exploration
    random_state=random_state,
    device=runtime_device,
    name='DQN-greedy'
)

# Evaluation loop
eval_agent.reset()
for eval_step in range(num_eval_steps):
    action = eval_agent.step(timestep)
    timestep = eval_env.step(action)
```

The evaluator does not update the network or store transitions, only measures performance.

**Sources:** [deep_rl_zoo/dqn/run_atari.py:189-195](), [deep_rl_zoo/greedy_actors.py:EpsilonGreedyActor]()

### Recurrent Actor Pattern

DRQN and R2D2 require maintaining LSTM hidden states:

```python
eval_agent = greedy_actors.DrqnEpsilonGreedyActor(
    network=network,
    exploration_epsilon=0.01,
    random_state=random_state,
    device=runtime_device,
)

# Reset hidden state at episode start
eval_agent.reset()  # Initializes hidden state to zeros
```

**Sources:** [deep_rl_zoo/drqn/run_atari.py:193-198](), [deep_rl_zoo/greedy_actors.py:DrqnEpsilonGreedyActor]()

---

## Checkpointing

All algorithms support model checkpointing:

```python
checkpoint = PyTorchCheckpoint(
    environment_name='Pong',
    agent_name='DQN',
    save_dir='./checkpoints'
)
checkpoint.register_pair(('network', network))

# Automatic saving/loading handled by main_loop
main_loop.run_single_thread_training_iterations(
    checkpoint=checkpoint,
    ...
)
```

Checkpoints save:
- Network state_dict
- Optimizer state_dict
- Training iteration number
- Random number generator states

**Sources:** [deep_rl_zoo/dqn/run_atari.py:198-199](), [deep_rl_zoo/checkpoint.py:PyTorchCheckpoint]()

---

## Running Experiments

### Training on Atari

```bash
python -m deep_rl_zoo.dqn.run_atari \
    --environment_name=Pong \
    --num_iterations=100 \
    --num_train_steps=500000 \
    --num_eval_steps=20000 \
    --use_tensorboard=True
```

### Training on Classic Control

```bash
python -m deep_rl_zoo.dqn.run_classic \
    --environment_name=CartPole-v1 \
    --num_iterations=2 \
    --num_train_steps=500000 \
    --num_eval_steps=20000
```

### Command-Line Flags

All value-based algorithms support consistent command-line configuration through `absl.flags`:

| Flag Category | Examples |
|---|---|
| **Environment** | `--environment_name`, `--environment_height`, `--environment_width` |
| **Network** | `--learning_rate`, `--clip_grad`, `--max_grad_norm` |
| **Replay** | `--replay_capacity`, `--min_replay_size`, `--batch_size` |
| **Exploration** | `--exploration_epsilon_begin_value`, `--exploration_epsilon_decay_step` |
| **Training** | `--num_iterations`, `--num_train_steps`, `--learn_interval` |
| **Logging** | `--use_tensorboard`, `--results_csv_path`, `--checkpoint_dir` |

**Sources:** [deep_rl_zoo/dqn/run_atari.py:36-82](), [deep_rl_zoo/dqn/run_classic.py:36-71]()

---

## Summary

Value-based algorithms in Deep RL Zoo share a consistent architecture:

1. **Modular Design**: Agents compose networks, replay buffers, and schedules
2. **Network Separation**: MLP for Classic Control, CNN for Atari
3. **Replay Buffers**: Uniform or Prioritized experience replay
4. **Target Networks**: Stabilize learning through periodic synchronization
5. **Epsilon-Greedy**: Linear decay from exploration to exploitation
6. **Single-Thread Default**: Most algorithms use sequential training
7. **Consistent Interfaces**: All agents implement `step()`, `reset()`, `statistics`

For specific algorithm details:
- [DQN and Variants](#3.1) - Basic Q-learning improvements
- [Recurrent Q-Learning](#3.2) - Memory for partial observability
- [Distributional RL Algorithms](#3.3) - Distribution-based value estimation

**Sources:** All files in [deep_rl_zoo/dqn/](), [deep_rl_zoo/double_dqn/](), [deep_rl_zoo/prioritized_dqn/](), [deep_rl_zoo/drqn/](), [deep_rl_zoo/c51_dqn/](), [deep_rl_zoo/qr_dqn/](), [deep_rl_zoo/iqn/]()

---

