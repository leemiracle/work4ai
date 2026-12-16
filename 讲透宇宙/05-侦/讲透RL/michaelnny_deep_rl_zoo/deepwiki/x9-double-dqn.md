<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page Double DQN · fetched 2026-12-07 -->

# Double DQN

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



This page documents the Double DQN algorithm implementation in Deep RL Zoo. Double DQN is a variant of DQN that reduces overestimation bias in Q-learning by decoupling action selection from action evaluation during the TD target computation.

For the basic DQN implementation without double Q-learning, see [DQN Implementation](#3.1.1). For prioritized experience replay combined with Double Q-learning, see [Prioritized DQN](#3.1.3).

---

## Overview

Double DQN addresses a fundamental problem in standard Q-learning: the max operator used for computing TD targets can lead to systematic overestimation of action values. This occurs because the same network is used both to select actions and to evaluate them, introducing a positive bias in the value estimates.

The Double DQN algorithm solves this by using the online network to select actions and the target network to evaluate them. This decoupling significantly reduces overestimation bias while maintaining the same network architecture and training infrastructure as standard DQN.

**Key Features:**
- Reduces Q-value overestimation bias
- Uses identical network architecture to DQN
- Minimal code changes from standard DQN (only loss computation differs)
- Supports both CNN-based (Atari) and MLP-based (classic control) environments
- Compatible with uniform experience replay

**Sources:** [deep_rl_zoo/double_dqn/run_classic.py:16-17](), [deep_rl_zoo/double_dqn/run_atari.py:16-17]()

---

## Algorithm Description

### The Overestimation Problem in DQN

Standard DQN computes TD targets as:

```
y_t = r_t + γ * max_a' Q_target(s_{t+1}, a')
```

This uses the maximum Q-value from the target network, which can lead to overestimation because:
1. The max operator inherently introduces positive bias when estimates are noisy
2. The same network both selects the best action and evaluates it

### Double Q-Learning Solution

Double DQN modifies the target computation to decouple action selection from evaluation:

```
a* = argmax_a' Q_online(s_{t+1}, a')          # Select action using online network
y_t = r_t + γ * Q_target(s_{t+1}, a*)        # Evaluate using target network
```

This two-step process ensures that even if the online network overestimates an action's value, the target network provides an independent evaluation, reducing systematic bias.

**Sources:** Deep Reinforcement Learning with Double Q-learning paper (referenced in [deep_rl_zoo/double_dqn/run_classic.py:16-17]())

---

## Implementation Architecture

### System Components

```mermaid
graph TB
    subgraph "Entry Points"
        RunAtari["run_atari.py<br/>Double DQN for Atari"]
        RunClassic["run_classic.py<br/>Double DQN for Classic Control"]
    end
    
    subgraph "Agent Layer"
        DoubleDqnAgent["agent.DoubleDqn<br/>Core algorithm implementation"]
        TransAccum["TransitionAccumulator<br/>Builds complete transitions"]
    end
    
    subgraph "Networks"
        DqnConvNet["DqnConvNet<br/>CNN for Atari"]
        DqnMlpNet["DqnMlpNet<br/>MLP for Classic Control"]
        OnlineNet["Online Network<br/>Action selection"]
        TargetNet["Target Network<br/>Action evaluation"]
    end
    
    subgraph "Experience Replay"
        UniformReplay["UniformReplay<br/>Random sampling"]
    end
    
    subgraph "Training Infrastructure"
        MainLoop["main_loop.run_single_thread_training_iterations"]
        Optimizer["torch.optim.Adam"]
        EpsilonSchedule["LinearSchedule<br/>Exploration decay"]
    end
    
    subgraph "Evaluation"
        EvalActor["EpsilonGreedyActor<br/>Greedy policy evaluation"]
    end
    
    RunAtari --> DoubleDqnAgent
    RunClassic --> DoubleDqnAgent
    
    DoubleDqnAgent --> TransAccum
    DoubleDqnAgent --> OnlineNet
    DoubleDqnAgent --> TargetNet
    DoubleDqnAgent --> UniformReplay
    
    OnlineNet -.uses architecture.-> DqnConvNet
    OnlineNet -.uses architecture.-> DqnMlpNet
    TargetNet -.uses architecture.-> DqnConvNet
    TargetNet -.uses architecture.-> DqnMlpNet
    
    DoubleDqnAgent --> Optimizer
    DoubleDqnAgent --> EpsilonSchedule
    
    RunAtari --> MainLoop
    RunClassic --> MainLoop
    
    MainLoop --> DoubleDqnAgent
    MainLoop --> EvalActor
    
    EvalActor --> OnlineNet
```

**Sources:** [deep_rl_zoo/double_dqn/run_classic.py:1-179](), [deep_rl_zoo/double_dqn/run_atari.py:1-220]()

---

## Core Components

### Agent Class: `DoubleDqn`

The `DoubleDqn` agent class implements the double Q-learning update rule. It inherits the same structure as the standard `Dqn` agent but modifies the loss computation.

**Key Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `network` | `torch.nn.Module` | Q-network (online network) |
| `optimizer` | `torch.optim.Optimizer` | Network optimizer (typically Adam) |
| `replay` | `UniformReplay` | Experience replay buffer |
| `exploration_epsilon` | `LinearSchedule` | ε-greedy exploration schedule |
| `batch_size` | `int` | Minibatch size for updates |
| `min_replay_size` | `int` | Minimum replay size before learning |
| `learn_interval` | `int` | Steps between parameter updates |
| `target_net_update_interval` | `int` | Steps between target network updates |
| `discount` | `float` | Discount factor γ |
| `clip_grad` | `bool` | Whether to clip gradients |
| `max_grad_norm` | `float` | Maximum gradient norm for clipping |

**Sources:** [deep_rl_zoo/double_dqn/run_classic.py:127-143](), [deep_rl_zoo/double_dqn/run_atari.py:170-186]()

### Network Architectures

Double DQN uses the same network architectures as standard DQN:

**For Classic Control (`DqnMlpNet`):**
- Input: State vector (e.g., 4-dimensional for CartPole)
- Hidden layers: Two fully connected layers with ReLU activation
- Output: Q-values for each action

**For Atari (`DqnConvNet`):**
- Input: Stacked frames (4 × 84 × 84)
- Feature extractor: `NatureCnnBackboneNet` (3 convolutional layers)
- Output head: Fully connected layer producing Q-values

**Sources:** [deep_rl_zoo/double_dqn/run_classic.py:105-111](), [deep_rl_zoo/double_dqn/run_atari.py:127-132]()

### Double Q-Learning Update

The key algorithmic difference from standard DQN is in the TD target computation:

```mermaid
graph LR
    subgraph "Standard DQN"
        S1["s_{t+1}"]
        Target1["Target Network"]
        Max1["max_a Q(s_{t+1}, a)"]
        
        S1 --> Target1
        Target1 --> Max1
    end
    
    subgraph "Double DQN"
        S2["s_{t+1}"]
        Online["Online Network"]
        ArgMax["argmax_a Q(s_{t+1}, a)"]
        Target2["Target Network"]
        Eval["Q(s_{t+1}, a*)"]
        
        S2 --> Online
        Online --> ArgMax
        S2 --> Target2
        ArgMax --> Target2
        Target2 --> Eval
    end
```

**Implementation Steps:**
1. **Action Selection:** Use online network to find best action: `a* = argmax_a Q_online(s_{t+1}, a)`
2. **Action Evaluation:** Use target network to evaluate selected action: `Q_target(s_{t+1}, a*)`
3. **TD Target:** Compute `y_t = r_t + γ * Q_target(s_{t+1}, a*)` (or just `r_t` if terminal)
4. **Loss:** Compute MSE or Huber loss between `Q_online(s_t, a_t)` and `y_t`

**Sources:** Algorithm described in paper referenced in [deep_rl_zoo/double_dqn/run_classic.py:16-17]()

---

## Training Workflow

### Data Flow

```mermaid
graph TD
    subgraph "Environment Interaction"
        Env["Environment<br/>CartPole/Atari"]
        State["Observe s_t"]
        SelectAction["ε-greedy Action Selection<br/>Online Network"]
        Execute["Execute a_t"]
        Transition["Receive (s_t, a_t, r_t, s_{t+1}, done)"]
    end
    
    subgraph "Experience Storage"
        Accum["TransitionAccumulator<br/>Build complete transition"]
        Replay["UniformReplay<br/>Store transition"]
    end
    
    subgraph "Learning (every learn_interval steps)"
        Sample["Sample batch_size transitions"]
        ComputeTarget["Compute Double Q Targets<br/>1. a* = argmax Q_online(s_{t+1}, a)<br/>2. y = r + γ Q_target(s_{t+1}, a*)"]
        ComputeLoss["Compute Loss<br/>MSE(Q_online(s_t, a_t), y)"]
        Backward["Backward Pass"]
        OptStep["Optimizer Step<br/>Update online network"]
        UpdateTarget["Update Target Network<br/>Every target_net_update_interval"]
    end
    
    Env --> State
    State --> SelectAction
    SelectAction --> Execute
    Execute --> Env
    Env --> Transition
    
    Transition --> Accum
    Accum --> Replay
    
    Replay --> Sample
    Sample --> ComputeTarget
    ComputeTarget --> ComputeLoss
    ComputeLoss --> Backward
    Backward --> OptStep
    OptStep --> UpdateTarget
    UpdateTarget -.periodic.-> SelectAction
```

**Sources:** [deep_rl_zoo/double_dqn/run_classic.py:127-174]()

### Training Loop

The training process uses the single-threaded training loop from the core infrastructure:

1. **Initialization:**
   - Create environment with preprocessing wrappers
   - Initialize Q-network and target network (identical architectures)
   - Initialize optimizer, replay buffer, and exploration schedule
   - Initialize checkpoint for saving/loading

2. **Training Iterations:**
   - Run `num_train_steps` environment steps per iteration
   - Collect transitions using ε-greedy policy
   - Store transitions in replay buffer
   - Update network every `learn_interval` steps (when replay size ≥ `min_replay_size`)
   - Update target network every `target_net_update_interval` updates

3. **Evaluation:**
   - Run `num_eval_steps` with ε-greedy policy (low ε = 0.01)
   - Track episode returns and statistics
   - Log to TensorBoard and CSV

**Sources:** [deep_rl_zoo/double_dqn/run_classic.py:158-174]()

---

## Usage Examples

### Classic Control (CartPole)

```python
# Entry point: deep_rl_zoo/double_dqn/run_classic.py

# Key setup code:
# 1. Create environment
train_env = gym_env.create_classic_environment(
    env_name='CartPole-v1',
    seed=random_state.randint(1, 2**10)
)

# 2. Create network
network = DqnMlpNet(state_dim=state_dim, action_dim=action_dim)
optimizer = torch.optim.Adam(network.parameters(), lr=0.0005)

# 3. Create exploration schedule
exploration_epsilon_schedule = LinearSchedule(
    begin_t=10000,
    decay_steps=100000,
    begin_value=1.0,
    end_value=0.05
)

# 4. Create replay buffer
replay = replay_lib.UniformReplay(
    capacity=100000,
    structure=replay_lib.TransitionStructure,
    random_state=random_state
)

# 5. Create agent
train_agent = agent.DoubleDqn(
    network=network,
    optimizer=optimizer,
    transition_accumulator=replay_lib.TransitionAccumulator(),
    replay=replay,
    exploration_epsilon=exploration_epsilon_schedule,
    batch_size=64,
    min_replay_size=10000,
    learn_interval=2,
    target_net_update_interval=100,
    discount=0.99,
    clip_grad=False,
    max_grad_norm=0.5,
    action_dim=action_dim,
    random_state=random_state,
    device=runtime_device
)

# 6. Run training
main_loop.run_single_thread_training_iterations(
    num_iterations=2,
    num_train_steps=500000,
    num_eval_steps=20000,
    train_agent=train_agent,
    train_env=train_env,
    eval_agent=eval_agent,
    eval_env=eval_env,
    checkpoint=checkpoint,
    csv_file='./logs/double_dqn_classic_results.csv',
    use_tensorboard=True
)
```

**Command Line:**
```bash
python -m deep_rl_zoo.double_dqn.run_classic \
    --environment_name=CartPole-v1 \
    --learning_rate=0.0005 \
    --batch_size=64 \
    --num_iterations=2 \
    --num_train_steps=500000
```

**Sources:** [deep_rl_zoo/double_dqn/run_classic.py:75-174]()

### Atari Games

```python
# Entry point: deep_rl_zoo/double_dqn/run_atari.py

# Key differences from classic control:

# 1. Environment with Atari-specific preprocessing
train_env = gym_env.create_atari_environment(
    env_name='Pong',
    frame_height=84,
    frame_width=84,
    frame_skip=4,
    frame_stack=4,
    max_episode_steps=108000,
    noop_max=30,
    terminal_on_life_loss=True
)

# 2. CNN-based network
network = DqnConvNet(state_dim=state_dim, action_dim=action_dim)

# 3. State compression for replay (optional)
encoder = lambda transition: transition._replace(
    s_tm1=replay_lib.compress_array(transition.s_tm1),
    s_t=replay_lib.compress_array(transition.s_t)
)
decoder = lambda transition: transition._replace(
    s_tm1=replay_lib.uncompress_array(transition.s_tm1),
    s_t=replay_lib.uncompress_array(transition.s_t)
)

replay = replay_lib.UniformReplay(
    capacity=1000000,
    structure=replay_lib.TransitionStructure,
    random_state=random_state,
    encoder=encoder,
    decoder=decoder
)

# 4. Agent configuration (similar structure)
train_agent = agent.DoubleDqn(
    network=network,
    optimizer=optimizer,
    # ... other parameters similar to classic control
    learn_interval=4,  # Different interval for Atari
    target_net_update_interval=2500
)
```

**Command Line:**
```bash
python -m deep_rl_zoo.double_dqn.run_atari \
    --environment_name=Pong \
    --learning_rate=0.00025 \
    --batch_size=32 \
    --replay_capacity=1000000 \
    --num_iterations=100 \
    --num_train_steps=500000
```

**Sources:** [deep_rl_zoo/double_dqn/run_atari.py:85-215]()

---

## Hyperparameter Configuration

### Default Hyperparameters

| Hyperparameter | Classic Control | Atari | Description |
|----------------|----------------|-------|-------------|
| `learning_rate` | 0.0005 | 0.00025 | Adam optimizer learning rate |
| `batch_size` | 64 | 32 | Minibatch size for updates |
| `replay_capacity` | 100,000 | 1,000,000 | Maximum replay buffer size |
| `min_replay_size` | 10,000 | 50,000 | Minimum size before learning |
| `learn_interval` | 2 | 4 | Steps between updates |
| `target_net_update_interval` | 100 | 2,500 | Updates between target sync |
| `discount` | 0.99 | 0.99 | Discount factor γ |
| `exploration_epsilon_begin` | 1.0 | 1.0 | Initial ε for ε-greedy |
| `exploration_epsilon_end` | 0.05 | 0.01 | Final ε after decay |
| `exploration_epsilon_decay_step` | 100,000 | 1,000,000 | Steps to decay ε |
| `clip_grad` | False | False | Whether to clip gradients |

**Sources:** [deep_rl_zoo/double_dqn/run_classic.py:36-72](), [deep_rl_zoo/double_dqn/run_atari.py:36-82]()

---

## Comparison with Standard DQN

### Algorithmic Differences

```mermaid
graph TB
    subgraph "DQN Target Computation"
        DQN_State["Next State s_{t+1}"]
        DQN_Target["Target Network"]
        DQN_Max["max_a' Q_target(s_{t+1}, a')"]
        DQN_TDTarget["TD Target: r_t + γ * max_a' Q_target(s_{t+1}, a')"]
        
        DQN_State --> DQN_Target
        DQN_Target --> DQN_Max
        DQN_Max --> DQN_TDTarget
    end
    
    subgraph "Double DQN Target Computation"
        DDQN_State["Next State s_{t+1}"]
        DDQN_Online["Online Network"]
        DDQN_ArgMax["argmax_a' Q_online(s_{t+1}, a')"]
        DDQN_Target["Target Network"]
        DDQN_Eval["Q_target(s_{t+1}, a*)"]
        DDQN_TDTarget["TD Target: r_t + γ * Q_target(s_{t+1}, a*)"]
        
        DDQN_State --> DDQN_Online
        DDQN_Online --> DDQN_ArgMax
        DDQN_State --> DDQN_Target
        DDQN_ArgMax --> DDQN_Target
        DDQN_Target --> DDQN_Eval
        DDQN_Eval --> DDQN_TDTarget
    end
```

### Comparison Table

| Aspect | DQN | Double DQN |
|--------|-----|------------|
| **Action Selection** | Target network | Online network |
| **Action Evaluation** | Target network | Target network |
| **Overestimation Bias** | High | Reduced |
| **Network Architecture** | Same | Same |
| **Replay Buffer** | UniformReplay | UniformReplay |
| **Training Mode** | Single-threaded | Single-threaded |
| **Code Changes** | Baseline | Minimal (loss only) |
| **Computational Cost** | Baseline | ~Same (one extra forward pass) |

**Sources:** Comparison based on [deep_rl_zoo/dqn/run_classic.py:1-176]() and [deep_rl_zoo/double_dqn/run_classic.py:1-179]()

### When to Use Double DQN

**Use Double DQN when:**
- Standard DQN exhibits overestimation (observable in logged Q-values)
- Environment has many actions (more susceptible to overestimation)
- Seeking more stable value estimates
- No significant computational overhead is acceptable

**Use Standard DQN when:**
- Overestimation is not a problem
- Maximum simplicity is desired
- Comparing against original DQN baseline

**Sources:** General algorithmic considerations

---

## Integration with Core Infrastructure

Double DQN seamlessly integrates with the Deep RL Zoo infrastructure:

### Training Loop Integration

```mermaid
graph LR
    EntryPoint["run_classic.py<br/>or run_atari.py"]
    MainLoop["main_loop.run_single_thread_training_iterations"]
    AgentStep["agent.DoubleDqn.step()"]
    EnvStep["Environment.step()"]
    Tracking["trackers.py<br/>Statistics logging"]
    Checkpoint["checkpoint.py<br/>Model saving"]
    
    EntryPoint --> MainLoop
    MainLoop --> AgentStep
    AgentStep --> EnvStep
    EnvStep --> AgentStep
    MainLoop --> Tracking
    MainLoop --> Checkpoint
```

**Sources:** [deep_rl_zoo/double_dqn/run_classic.py:158-174]()

### Evaluation

Evaluation uses the `EpsilonGreedyActor` from the greedy actors module:

```python
eval_agent = greedy_actors.EpsilonGreedyActor(
    network=network,
    exploration_epsilon=0.01,  # Low epsilon for evaluation
    random_state=random_state,
    device=runtime_device,
    name='Double-Q-greedy'
)
```

The evaluation agent uses the same online network but with a fixed low exploration rate to measure policy performance without excessive exploration.

**Sources:** [deep_rl_zoo/double_dqn/run_classic.py:145-152]()

---

## File Structure

The Double DQN implementation follows the standard Deep RL Zoo organization:

```
deep_rl_zoo/
├── double_dqn/
│   ├── agent.py                    # DoubleDqn agent class
│   ├── run_atari.py               # Entry point for Atari
│   └── run_classic.py             # Entry point for classic control
├── networks/
│   └── value.py                   # DqnConvNet, DqnMlpNet
├── replay.py                      # UniformReplay
├── main_loop.py                   # Training orchestration
├── gym_env.py                     # Environment creation
├── greedy_actors.py               # EpsilonGreedyActor
├── checkpoint.py                  # Model checkpointing
└── schedule.py                    # LinearSchedule
```

**Sources:** File organization inferred from imports in [deep_rl_zoo/double_dqn/run_classic.py:25-33]()

---

## Summary

Double DQN is a simple but effective modification of DQN that reduces overestimation bias in Q-learning. The implementation in Deep RL Zoo:

- **Maintains compatibility** with standard DQN infrastructure and networks
- **Requires minimal code changes** (only the TD target computation differs)
- **Supports both environments** (Atari with CNNs, classic control with MLPs)
- **Uses single-threaded training** via `run_single_thread_training_iterations`
- **Integrates seamlessly** with replay buffers, checkpointing, and monitoring

The key algorithmic innovation—decoupling action selection from evaluation—provides more accurate value estimates without additional architectural complexity.

**Sources:** [deep_rl_zoo/double_dqn/run_classic.py:1-179](), [deep_rl_zoo/double_dqn/run_atari.py:1-220]()

---

