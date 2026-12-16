<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page Prioritized DQN · fetched 2026-12-07 -->

# Prioritized DQN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/double_dqn/run_classic.py](deep_rl_zoo/double_dqn/run_classic.py)
- [deep_rl_zoo/dqn/run_classic.py](deep_rl_zoo/dqn/run_classic.py)
- [deep_rl_zoo/drqn/run_classic.py](deep_rl_zoo/drqn/run_classic.py)
- [deep_rl_zoo/iqn/run_classic.py](deep_rl_zoo/iqn/run_classic.py)
- [deep_rl_zoo/prioritized_dqn/run_classic.py](deep_rl_zoo/prioritized_dqn/run_classic.py)
- [deep_rl_zoo/qr_dqn/run_classic.py](deep_rl_zoo/qr_dqn/run_classic.py)

</details>



This document describes the Prioritized DQN implementation, which extends the basic DQN algorithm with prioritized experience replay. This mechanism samples important transitions more frequently during training, improving sample efficiency and convergence speed.

For the basic DQN implementation without prioritization, see [DQN Implementation](#3.1.1). For Double Q-learning modifications, see [Double DQN](#3.1.2). For recurrent variants, see [DRQN](#3.2.1) and [R2D2](#3.2.2).

## Purpose and Scope

Prioritized DQN implements the algorithm from the paper "Prioritized Experience Replay" (Schaul et al., 2015). The core innovation is replacing uniform random sampling from the replay buffer with prioritized sampling based on the magnitude of TD-errors. Transitions with higher TD-errors are sampled more frequently, as they provide more learning signal. To correct for the bias introduced by non-uniform sampling, importance sampling weights are applied during the loss calculation.

This implementation supports both Atari environments and classic control tasks. The algorithm uses single-threaded training (unlike distributed algorithms such as R2D2).

Sources: [deep_rl_zoo/prioritized_dqn/run_classic.py:15-17]()

## Algorithm Overview

The key difference between Prioritized DQN and standard DQN is in how experience is sampled from the replay buffer:

| Component | Standard DQN | Prioritized DQN |
|-----------|-------------|-----------------|
| Sampling Strategy | Uniform random | Priority-based with TD-error |
| Replay Buffer | `UniformReplay` | `PrioritizedReplay` |
| Bias Correction | Not needed | Importance sampling weights |
| Priority Updates | N/A | After each learning step |
| Additional Hyperparameters | None | `priority_exponent`, `importance_sampling_exponent` |

### Priority-Based Sampling

Transitions are assigned priorities based on their TD-error magnitude:

```
priority = |TD-error|^α + ε
```

Where `α` (priority_exponent) controls how much prioritization is used, and `ε` is a small constant to ensure non-zero probabilities.

The sampling probability for transition `i` is:

```
P(i) = priority_i^α / Σ_k priority_k^α
```

Sources: [deep_rl_zoo/prioritized_dqn/run_classic.py:51-52]()

## System Architecture

```mermaid
graph TB
    subgraph "Training Entry Point"
        RunScript["run_classic.py<br/>run_atari.py"]
    end
    
    subgraph "Agent Components"
        Agent["agent.PrioritizedDqn"]
        Network["DqnMlpNet or DqnConvNet"]
        TargetNet["Target Network<br/>(copy of main network)"]
        Optimizer["torch.optim.Adam"]
    end
    
    subgraph "Experience Management"
        TransAcc["TransitionAccumulator"]
        PrioReplay["PrioritizedReplay<br/>(not UniformReplay)"]
        
        PrioCalc["Priority Calculation<br/>TD-error magnitude"]
        ISWeights["Importance Sampling Weights<br/>β schedule"]
    end
    
    subgraph "Exploration"
        EpsilonSchedule["LinearSchedule<br/>epsilon decay"]
        EpsilonGreedy["ε-greedy policy"]
    end
    
    subgraph "Training Loop"
        MainLoop["main_loop.run_single_thread_training_iterations"]
        EnvStep["Environment Step"]
        LearnStep["Learning Step<br/>(every learn_interval)"]
        UpdatePriorities["Update Transition Priorities<br/>(based on new TD-errors)"]
    end
    
    RunScript --> Agent
    RunScript --> Network
    RunScript --> PrioReplay
    RunScript --> MainLoop
    
    Agent --> Network
    Agent --> TargetNet
    Agent --> Optimizer
    Agent --> TransAcc
    Agent --> PrioReplay
    Agent --> EpsilonSchedule
    
    TransAcc --> PrioReplay
    PrioReplay --> PrioCalc
    PrioReplay --> ISWeights
    
    EpsilonSchedule --> EpsilonGreedy
    
    MainLoop --> EnvStep
    EnvStep --> TransAcc
    EnvStep --> EpsilonGreedy
    MainLoop --> LearnStep
    LearnStep --> PrioReplay
    LearnStep --> ISWeights
    LearnStep --> Agent
    LearnStep --> UpdatePriorities
    UpdatePriorities --> PrioReplay
```

Sources: [deep_rl_zoo/prioritized_dqn/run_classic.py:80-195]()

## Key Components

### PrioritizedReplay Buffer

The `PrioritizedReplay` class replaces `UniformReplay` used in standard DQN. It maintains priorities for each stored transition and samples according to these priorities.

**Instantiation in run_classic.py:**

```python
replay = replay_lib.PrioritizedReplay(
    capacity=FLAGS.replay_capacity,
    structure=replay_lib.TransitionStructure,
    priority_exponent=FLAGS.priority_exponent,
    importance_sampling_exponent=importance_sampling_exponent_schedule,
    normalize_weights=FLAGS.normalize_weights,
    random_state=random_state,
)
```

**Key Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `capacity` | 100000 | Maximum number of transitions to store |
| `priority_exponent` (α) | 0.6 | Controls prioritization strength (0 = uniform, 1 = fully prioritized) |
| `importance_sampling_exponent` (β) | 0.4 → 1.0 | Anneals from initial to 1.0 over training |
| `normalize_weights` | True | Whether to normalize importance sampling weights |

Sources: [deep_rl_zoo/prioritized_dqn/run_classic.py:134-141]()

### Importance Sampling Schedule

To correct for the bias introduced by non-uniform sampling, importance sampling weights are applied:

```
weight_i = (N * P(i))^(-β) / max_j weight_j
```

The exponent `β` starts at a low value (typically 0.4) and linearly anneals to 1.0 over the course of training. This gradual annealing allows the agent to benefit from prioritization early while reducing bias later.

**Schedule Definition:**

```python
importance_sampling_exponent_schedule = LinearSchedule(
    begin_t=int(FLAGS.min_replay_size),
    end_t=(FLAGS.num_iterations * int(FLAGS.num_train_steps)),
    begin_value=FLAGS.importance_sampling_exponent_begin_value,  # 0.4
    end_value=FLAGS.importance_sampling_exponent_end_value,      # 1.0
)
```

Sources: [deep_rl_zoo/prioritized_dqn/run_classic.py:128-133](), [deep_rl_zoo/prioritized_dqn/run_classic.py:52-54]()

### PrioritizedDqn Agent

The agent class `agent.PrioritizedDqn` handles the learning loop with priority updates.

**Agent Instantiation:**

```python
train_agent = agent.PrioritizedDqn(
    network=network,
    optimizer=optimizer,
    transition_accumulator=replay_lib.TransitionAccumulator(),
    replay=replay,
    exploration_epsilon=exploration_epsilon_schedule,
    batch_size=FLAGS.batch_size,
    min_replay_size=FLAGS.min_replay_size,
    learn_interval=FLAGS.learn_interval,
    target_net_update_interval=FLAGS.target_net_update_interval,
    discount=FLAGS.discount,
    clip_grad=FLAGS.clip_grad,
    max_grad_norm=FLAGS.max_grad_norm,
    action_dim=action_dim,
    random_state=random_state,
    device=runtime_device,
)
```

The agent differs from standard DQN in that it:
1. Computes TD-errors during learning
2. Updates priorities in the replay buffer based on these TD-errors
3. Applies importance sampling weights to the loss

Sources: [deep_rl_zoo/prioritized_dqn/run_classic.py:144-160]()

## Training Data Flow

```mermaid
graph TD
    subgraph "Step 1: Experience Collection"
        Obs["Observe state s_t"]
        Forward["Network forward pass"]
        Action["Select action a_t<br/>ε-greedy"]
        Execute["Execute in environment"]
        Transition["Create (s_t, a_t, r_t, s_t+1, done)"]
    end
    
    subgraph "Step 2: Storage with Initial Priority"
        Store["Store in PrioritizedReplay"]
        InitPrio["Assign max priority<br/>(for new transitions)"]
    end
    
    subgraph "Step 3: Prioritized Sampling"
        CheckSize{"Replay size ><br/>min_replay_size?"}
        CheckInterval{"Step % learn_interval<br/>== 0?"}
        Sample["Sample batch<br/>with priorities P(i)"]
        ISWeights["Compute importance<br/>sampling weights w_i"]
    end
    
    subgraph "Step 4: Learning Update"
        ComputeQ["Compute Q(s_t, a_t)"]
        ComputeTarget["Compute target<br/>r + γ max_a' Q_target(s_t+1, a')"]
        TDError["Compute TD-error<br/>δ = target - Q(s_t, a_t)"]
        WeightedLoss["Apply IS weights<br/>loss = w_i * δ^2"]
        Backward["Backward pass"]
        OptStep["Optimizer step"]
    end
    
    subgraph "Step 5: Priority Update"
        NewPrio["New priority = |δ|^α"]
        UpdateReplay["Update priorities<br/>in PrioritizedReplay"]
    end
    
    subgraph "Step 6: Target Network Update"
        CheckTarget{"Update counter %<br/>target_net_update_interval<br/>== 0?"}
        CopyWeights["Copy main network<br/>to target network"]
    end
    
    Obs --> Forward
    Forward --> Action
    Action --> Execute
    Execute --> Transition
    Transition --> Store
    Store --> InitPrio
    
    InitPrio --> CheckSize
    CheckSize -->|"No"| Obs
    CheckSize -->|"Yes"| CheckInterval
    CheckInterval -->|"No"| Obs
    CheckInterval -->|"Yes"| Sample
    Sample --> ISWeights
    
    ISWeights --> ComputeQ
    ComputeQ --> ComputeTarget
    ComputeTarget --> TDError
    TDError --> WeightedLoss
    WeightedLoss --> Backward
    Backward --> OptStep
    
    OptStep --> NewPrio
    NewPrio --> UpdateReplay
    
    UpdateReplay --> CheckTarget
    CheckTarget -->|"No"| Obs
    CheckTarget -->|"Yes"| CopyWeights
    CopyWeights --> Obs
```

Sources: [deep_rl_zoo/prioritized_dqn/run_classic.py:144-160](), [deep_rl_zoo/prioritized_dqn/run_classic.py:178-191]()

## Network Architecture

Prioritized DQN uses the same network architectures as standard DQN:

- **Classic Control:** `DqnMlpNet` - Multi-layer perceptron for vector observations
- **Atari:** `DqnConvNet` - Convolutional network with NatureCNN backbone

The network outputs Q-values for each action. No architectural changes are required for prioritization.

**Example Network Setup (Classic Control):**

```python
network = DqnMlpNet(state_dim=state_dim, action_dim=action_dim)
optimizer = torch.optim.Adam(network.parameters(), lr=FLAGS.learning_rate)
```

Sources: [deep_rl_zoo/prioritized_dqn/run_classic.py:110-111]()

## Configuration

### Prioritization-Specific Flags

| Flag | Default | Description |
|------|---------|-------------|
| `priority_exponent` | 0.6 | Priority exponent α used in prioritized replay |
| `importance_sampling_exponent_begin_value` | 0.4 | Initial importance sampling exponent β |
| `importance_sampling_exponent_end_value` | 1.0 | Final importance sampling exponent β |
| `normalize_weights` | True | Normalize sampling weights in prioritized replay |

### Standard DQN Flags

| Flag | Default | Description |
|------|---------|-------------|
| `replay_capacity` | 100000 | Maximum replay buffer size |
| `min_replay_size` | 10000 | Minimum transitions before learning starts |
| `batch_size` | 64 | Batch size for learning updates |
| `learning_rate` | 0.0005 | Adam optimizer learning rate |
| `discount` | 0.99 | Discount factor γ |
| `learn_interval` | 2 | Steps between learning updates |
| `target_net_update_interval` | 100 | Learning steps between target network updates |
| `exploration_epsilon_begin_value` | 1.0 | Initial ε for ε-greedy |
| `exploration_epsilon_end_value` | 0.05 | Final ε for ε-greedy |
| `exploration_epsilon_decay_step` | 100000 | Steps to decay ε |

Sources: [deep_rl_zoo/prioritized_dqn/run_classic.py:36-67]()

## Usage

### Training on Classic Control

```bash
python -m deep_rl_zoo.prioritized_dqn.run_classic \
    --environment_name=CartPole-v1 \
    --num_iterations=2 \
    --num_train_steps=500000 \
    --num_eval_steps=20000 \
    --priority_exponent=0.6 \
    --importance_sampling_exponent_begin_value=0.4 \
    --importance_sampling_exponent_end_value=1.0
```

### Training on Atari

For Atari environments, use the corresponding `run_atari.py` script with similar flags and prioritization parameters.

Sources: [deep_rl_zoo/prioritized_dqn/run_classic.py:80-195]()

## Comparison with Related Algorithms

```mermaid
graph LR
    subgraph "DQN Family Comparison"
        DQN["DQN<br/>✓ Uniform replay<br/>✓ Target network<br/>○ No prioritization"]
        
        DoubleDQN["Double DQN<br/>✓ Uniform replay<br/>✓ Target network<br/>✓ Double Q-learning<br/>○ No prioritization"]
        
        PrioDQN["Prioritized DQN<br/>✓ Prioritized replay<br/>✓ Target network<br/>✓ Importance sampling<br/>○ Standard Q-learning"]
        
        PrioDoubleDQN["Combined<br/>✓ Prioritized replay<br/>✓ Target network<br/>✓ Double Q-learning<br/>✓ Importance sampling"]
    end
    
    DQN -->|"Add priority-based<br/>sampling"| PrioDQN
    DQN -->|"Add double<br/>Q-learning"| DoubleDQN
    DoubleDQN -->|"Add priority-based<br/>sampling"| PrioDoubleDQN
    PrioDQN -->|"Add double<br/>Q-learning"| PrioDoubleDQN
```

**Key Differences:**

- **vs. DQN:** Adds prioritized sampling and importance sampling correction
- **vs. Double DQN:** Uses prioritization instead of double Q-learning (orthogonal improvements)
- **vs. DRQN:** No recurrent components; cannot handle partial observability
- **vs. C51/QR-DQN/IQN:** These distributional methods also use prioritized replay but model distributions instead of point estimates

Sources: [deep_rl_zoo/prioritized_dqn/run_classic.py:15-17](), [deep_rl_zoo/dqn/run_classic.py:15-16](), [deep_rl_zoo/double_dqn/run_classic.py:15-17]()

## Evaluation

The evaluation agent uses the same `EpsilonGreedyActor` as standard DQN with a small fixed exploration rate:

```python
eval_agent = greedy_actors.EpsilonGreedyActor(
    network=network,
    exploration_epsilon=FLAGS.eval_exploration_epsilon,  # typically 0.01
    random_state=random_state,
    device=runtime_device,
    name='PER-DQN-greedy',
)
```

During evaluation, the agent acts greedily (or nearly greedily) without collecting experience for training. The prioritized replay buffer is not used during evaluation.

Sources: [deep_rl_zoo/prioritized_dqn/run_classic.py:163-169]()

## Implementation Notes

### Priority Assignment for New Transitions

New transitions are assigned the maximum current priority in the buffer to ensure they are sampled at least once before their true TD-error is computed.

### Importance Sampling Weight Normalization

When `normalize_weights=True`, importance sampling weights are divided by the maximum weight in the batch. This ensures the weights only scale down the gradient updates, never up, which improves stability.

### Replay Structure

The implementation uses `replay_lib.TransitionStructure` which stores complete transitions:
- State (`s_t`)
- Action (`a_t`)
- Reward (`r_t`)
- Next state (`s_t+1`)
- Terminal flag (`done`)

Priorities are maintained separately in the `PrioritizedReplay` buffer and updated after each learning step.

Sources: [deep_rl_zoo/prioritized_dqn/run_classic.py:134-141]()

## Training Pipeline

```mermaid
graph TB
    subgraph "Initialization"
        SetupEnv["Create environment<br/>gym_env.create_classic_environment"]
        SetupNet["Initialize DqnMlpNet"]
        SetupOpt["Initialize Adam optimizer"]
        SetupReplay["Initialize PrioritizedReplay<br/>with α and β schedules"]
        SetupAgent["Initialize PrioritizedDqn agent"]
    end
    
    subgraph "Training Iterations"
        TrainPhase["Training Phase<br/>(num_train_steps)"]
        EvalPhase["Evaluation Phase<br/>(num_eval_steps)"]
        SaveCheckpoint["Save checkpoint"]
        LogMetrics["Log metrics to TensorBoard/CSV"]
    end
    
    subgraph "Within Training Phase"
        AgentStep["agent.step(timestep)"]
        StoreTransition["Store transition"]
        CheckLearn{"Should learn?<br/>(interval & replay size)"}
        SampleBatch["Sample prioritized batch"]
        ComputeLoss["Compute weighted loss"]
        UpdateParams["Update parameters"]
        UpdatePrios["Update priorities"]
        UpdateTarget{"Update target?"}
    end
    
    SetupEnv --> SetupNet
    SetupNet --> SetupOpt
    SetupOpt --> SetupReplay
    SetupReplay --> SetupAgent
    
    SetupAgent --> TrainPhase
    TrainPhase --> EvalPhase
    EvalPhase --> SaveCheckpoint
    SaveCheckpoint --> LogMetrics
    LogMetrics -->|"Next iteration"| TrainPhase
    
    TrainPhase --> AgentStep
    AgentStep --> StoreTransition
    StoreTransition --> CheckLearn
    CheckLearn -->|"No"| AgentStep
    CheckLearn -->|"Yes"| SampleBatch
    SampleBatch --> ComputeLoss
    ComputeLoss --> UpdateParams
    UpdateParams --> UpdatePrios
    UpdatePrios --> UpdateTarget
    UpdateTarget -->|"Next step"| AgentStep
```

Sources: [deep_rl_zoo/prioritized_dqn/run_classic.py:80-195]()

## Checkpointing and Model Persistence

The implementation uses `PyTorchCheckpoint` to save and restore model weights:

```python
checkpoint = PyTorchCheckpoint(
    environment_name=FLAGS.environment_name, 
    agent_name='PER-DQN', 
    save_dir=FLAGS.checkpoint_dir
)
checkpoint.register_pair(('network', network))
```

Only the main network is checkpointed. The target network is reconstructed by copying the main network's parameters after loading.

Sources: [deep_rl_zoo/prioritized_dqn/run_classic.py:172-175]()

---

