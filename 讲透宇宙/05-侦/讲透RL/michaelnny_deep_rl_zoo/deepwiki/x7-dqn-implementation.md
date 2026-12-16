<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page DQN Implementation · fetched 2026-12-07 -->

# DQN Implementation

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

This page documents the basic Deep Q-Network (DQN) implementation from the paper "Human Level Control Through Deep Reinforcement Learning" ([Nature 2015](http://www.nature.com/articles/nature14236)). DQN is a value-based reinforcement learning algorithm that combines Q-learning with deep neural networks to learn policies for environments with high-dimensional state spaces.

This page covers:
- Basic DQN algorithm with target networks and uniform replay buffer
- Support for both Atari (image-based) and Classic Control (vector-based) environments
- Single-threaded training architecture
- Network architectures and hyperparameter configurations

For information about DQN variants, see:
- Double DQN: [3.1.2](#3.1.2)
- Prioritized DQN: [3.1.3](#3.1.3)

For recurrent Q-learning variants, see:
- DRQN: [3.2.1](#3.2.1)
- R2D2: [3.2.2](#3.2.2)

---

## System Architecture

The DQN implementation follows a modular design with separate components for environment interaction, neural network approximation, experience storage, and training orchestration.

```mermaid
graph TB
    subgraph "Entry Points"
        RunAtari["run_atari.py<br/>main()"]
        RunClassic["run_classic.py<br/>main()"]
    end
    
    subgraph "Environment Layer"
        AtariEnv["gym_env.create_atari_environment()<br/>Frame stack=4, Height=84, Width=84"]
        ClassicEnv["gym_env.create_classic_environment()<br/>CartPole, LunarLander, etc."]
    end
    
    subgraph "Network Layer"
        DqnConvNet["DqnConvNet<br/>CNN for Atari images"]
        DqnMlpNet["DqnMlpNet<br/>MLP for vector states"]
        AdamOpt["torch.optim.Adam<br/>lr=0.00025 (Atari)<br/>lr=0.0005 (Classic)"]
    end
    
    subgraph "Agent Layer"
        DqnAgent["agent.Dqn<br/>Training Agent"]
        EpsilonGreedy["greedy_actors.EpsilonGreedyActor<br/>Evaluation Agent"]
        
        TransAccum["replay_lib.TransitionAccumulator<br/>Builds transitions"]
        UniformReplay["replay_lib.UniformReplay<br/>Capacity: 1M (Atari), 100K (Classic)"]
        EpsilonSchedule["LinearSchedule<br/>exploration_epsilon<br/>1.0 → 0.01 over 1M steps"]
    end
    
    subgraph "Training Orchestration"
        MainLoop["main_loop.run_single_thread_training_iterations<br/>Sequential training"]
        Checkpoint["PyTorchCheckpoint<br/>Save/load network state"]
    end
    
    RunAtari --> AtariEnv
    RunClassic --> ClassicEnv
    
    AtariEnv --> DqnConvNet
    ClassicEnv --> DqnMlpNet
    
    DqnConvNet --> DqnAgent
    DqnMlpNet --> DqnAgent
    AdamOpt --> DqnAgent
    
    TransAccum --> DqnAgent
    UniformReplay --> DqnAgent
    EpsilonSchedule --> DqnAgent
    
    DqnConvNet --> EpsilonGreedy
    DqnMlpNet --> EpsilonGreedy
    
    RunAtari --> MainLoop
    RunClassic --> MainLoop
    
    DqnAgent --> MainLoop
    EpsilonGreedy --> MainLoop
    
    MainLoop --> Checkpoint
```

**Diagram: DQN system architecture showing component relationships**

Sources: [deep_rl_zoo/dqn/run_atari.py:85-219](), [deep_rl_zoo/dqn/run_classic.py:74-175]()

---

## Core Algorithm Components

### Agent Class: `agent.Dqn`

The `agent.Dqn` class implements the DQN training algorithm with the following key responsibilities:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| **Q-Network** | Approximates Q-values Q(s,a) | `DqnConvNet` or `DqnMlpNet` |
| **Target Network** | Stabilizes learning targets | Updated every 2500 steps (Atari) |
| **Experience Replay** | Stores and samples transitions | `UniformReplay`, 1M capacity (Atari) |
| **Epsilon-Greedy** | Explores environment | Linear decay: 1.0 → 0.01 |
| **Optimizer** | Updates network weights | Adam, lr=0.00025 (Atari) |
| **Loss Function** | MSE or Huber loss | Bellman error minimization |

The agent is instantiated in the training scripts as follows:

**Atari Configuration:**
```python
train_agent = agent.Dqn(
    network=network,                              # DqnConvNet
    optimizer=optimizer,                          # Adam
    transition_accumulator=replay_lib.TransitionAccumulator(),
    replay=replay,                                # UniformReplay
    exploration_epsilon=exploration_epsilon_schedule,
    batch_size=32,
    min_replay_size=50000,
    learn_interval=4,                             # Update every 4 agent steps
    target_net_update_interval=2500,              # Update target every 2500 updates
    discount=0.99,
    clip_grad=False,                              # Gradient clipping off by default
    max_grad_norm=10.0,
    action_dim=action_dim,
    random_state=random_state,
    device=runtime_device,
)
```

Sources: [deep_rl_zoo/dqn/run_atari.py:170-186]()

**Classic Control Configuration:**
```python
train_agent = agent.Dqn(
    network=network,                              # DqnMlpNet
    optimizer=optimizer,                          # Adam
    transition_accumulator=replay_lib.TransitionAccumulator(),
    replay=replay,                                # UniformReplay
    exploration_epsilon=exploration_epsilon_schedule,
    batch_size=64,
    min_replay_size=10000,
    learn_interval=2,                             # Update every 2 agent steps
    target_net_update_interval=100,               # Update target every 100 updates
    discount=0.99,
    clip_grad=False,
    max_grad_norm=0.5,
    action_dim=action_dim,
    random_state=random_state,
    device=runtime_device,
)
```

Sources: [deep_rl_zoo/dqn/run_classic.py:126-142]()

---

## Neural Network Architectures

DQN uses different network architectures depending on the observation space.

### Atari: `DqnConvNet`

For Atari games with image observations (4 × 84 × 84 grayscale frames):

```mermaid
graph LR
    Input["Input<br/>(4, 84, 84)<br/>Stacked frames"]
    Conv1["Conv2d<br/>32 filters, 8×8<br/>stride 4"]
    Conv2["Conv2d<br/>64 filters, 4×4<br/>stride 2"]
    Conv3["Conv2d<br/>64 filters, 3×3<br/>stride 1"]
    Flatten["Flatten<br/>3136 features"]
    FC1["Linear<br/>512 units<br/>ReLU"]
    FC2["Linear<br/>action_dim units<br/>Q-values"]
    
    Input --> Conv1
    Conv1 --> Conv2
    Conv2 --> Conv3
    Conv3 --> Flatten
    Flatten --> FC1
    FC1 --> FC2
```

**Diagram: DqnConvNet architecture for Atari environments**

The network outputs raw Q-values for each action. The network is instantiated as:

```python
network = DqnConvNet(state_dim=state_dim, action_dim=action_dim)
```

Where `state_dim` is the shape `(4, 84, 84)` for 4 stacked frames.

Sources: [deep_rl_zoo/dqn/run_atari.py:127-132]()

### Classic Control: `DqnMlpNet`

For classic control tasks with vector observations (e.g., CartPole with 4-dimensional state):

```mermaid
graph LR
    Input["Input<br/>state_dim<br/>Vector observation"]
    FC1["Linear<br/>512 units<br/>ReLU"]
    FC2["Linear<br/>512 units<br/>ReLU"]
    FC3["Linear<br/>action_dim units<br/>Q-values"]
    
    Input --> FC1
    FC1 --> FC2
    FC2 --> FC3
```

**Diagram: DqnMlpNet architecture for classic control environments**

The network is instantiated as:

```python
network = DqnMlpNet(state_dim=state_dim, action_dim=action_dim)
```

Where `state_dim` is the vector dimension (e.g., 4 for CartPole).

Sources: [deep_rl_zoo/dqn/run_classic.py:104-110]()

---

## Training Data Flow

The DQN training process follows a standard Q-learning pattern with experience replay and target networks.

```mermaid
graph TB
    subgraph "Environment Interaction"
        Observe["Observe state s_t"]
        Network["Q-Network forward pass<br/>Q(s_t, a) for all a"]
        EpsilonGreedy["ε-greedy action selection<br/>ε = LinearSchedule(t)"]
        Execute["Execute action a_t"]
        Reward["Receive r_t, s_t+1, done"]
    end
    
    subgraph "Experience Storage"
        Accumulator["TransitionAccumulator<br/>Build (s_t, a_t, r_t, s_t+1, done)"]
        Replay["UniformReplay.add()<br/>Store transition"]
    end
    
    subgraph "Learning Update (every learn_interval steps)"
        CheckSize{"len(replay) ><br/>min_replay_size?"}
        Sample["UniformReplay.sample(batch_size)<br/>Random batch sampling"]
        ComputeTarget["Compute target:<br/>y = r + γ * max_a' Q_target(s', a')"]
        ComputeLoss["Compute loss:<br/>L = MSE(Q(s,a), y)"]
        Backward["Backward pass<br/>optimizer.step()"]
        UpdateCounter["Increment update_t"]
    end
    
    subgraph "Target Network Update"
        CheckUpdate{"update_t %<br/>target_net_update_interval<br/>== 0?"}
        CopyWeights["Copy Q-network weights<br/>to target network"]
    end
    
    Observe --> Network
    Network --> EpsilonGreedy
    EpsilonGreedy --> Execute
    Execute --> Reward
    Reward --> Accumulator
    Accumulator --> Replay
    
    Replay --> CheckSize
    CheckSize -->|No| Observe
    CheckSize -->|Yes| Sample
    Sample --> ComputeTarget
    ComputeTarget --> ComputeLoss
    ComputeLoss --> Backward
    Backward --> UpdateCounter
    
    UpdateCounter --> CheckUpdate
    CheckUpdate -->|Yes| CopyWeights
    CheckUpdate -->|No| Observe
    CopyWeights --> Observe
```

**Diagram: DQN training data flow and learning loop**

Sources: [deep_rl_zoo/dqn/run_atari.py:170-186](), [deep_rl_zoo/dqn/run_classic.py:126-142]()

---

## Environment Setup

### Atari Environment Preprocessing

DQN for Atari applies extensive preprocessing to raw environment observations:

```python
def environment_builder():
    return gym_env.create_atari_environment(
        env_name=FLAGS.environment_name,          # e.g., 'Pong', 'Breakout'
        frame_height=84,
        frame_width=84,
        frame_skip=4,                             # Skip 4 frames, action repeat
        frame_stack=4,                            # Stack 4 consecutive frames
        max_episode_steps=108000,
        seed=random_state.randint(1, 2**10),
        noop_max=30,                              # Random no-ops at start
        terminal_on_life_loss=True,               # Treat life loss as terminal
    )
```

The preprocessing pipeline includes:
- **Frame skip**: Action is repeated for 4 frames
- **Grayscale conversion**: RGB → single channel
- **Resize**: Original resolution → 84×84 pixels
- **Frame stacking**: Last 4 frames stacked as input
- **NoOp reset**: Random 1-30 no-op actions at episode start
- **Life loss handling**: Episode terminates when agent loses a life

Result: Input state shape is `(4, 84, 84)` representing 4 grayscale frames.

Sources: [deep_rl_zoo/dqn/run_atari.py:99-110](), [deep_rl_zoo/dqn/run_atari.py:122-135]()

### Classic Control Environment Setup

For classic control tasks (CartPole, LunarLander), minimal preprocessing is applied:

```python
def environment_builder():
    return gym_env.create_classic_environment(
        env_name=FLAGS.environment_name,          # e.g., 'CartPole-v1'
        seed=random_state.randint(1, 2**10),
    )
```

The environment returns raw vector observations (e.g., 4-dimensional state for CartPole).

Sources: [deep_rl_zoo/dqn/run_classic.py:88-92]()

---

## Experience Replay

DQN uses uniform random sampling from a replay buffer to break temporal correlations in training data.

### Uniform Replay Buffer

The `UniformReplay` class stores transitions and samples uniformly:

```python
replay = replay_lib.UniformReplay(
    capacity=FLAGS.replay_capacity,               # 1M for Atari, 100K for Classic
    structure=replay_lib.TransitionStructure,     # (s_tm1, a_tm1, r_t, s_t, done)
    random_state=random_state,
    encoder=encoder,                              # Optional compression
    decoder=decoder,
)
```

### State Compression (Atari Only)

For Atari, states are compressed to reduce memory usage:

```python
if FLAGS.compress_state:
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
```

This uses lossless compression to store image frames, reducing memory by ~10x.

Sources: [deep_rl_zoo/dqn/run_atari.py:143-167]()

### Transition Accumulator

The `TransitionAccumulator` builds complete transitions from step data:

```python
transition_accumulator = replay_lib.TransitionAccumulator()
```

It handles edge cases like episode boundaries and ensures transitions are properly formatted before storage.

Sources: [deep_rl_zoo/dqn/run_atari.py:173](), [deep_rl_zoo/dqn/run_classic.py:129]()

---

## Exploration Strategy

DQN uses ε-greedy exploration with linear annealing.

### Epsilon Schedule

```python
exploration_epsilon_schedule = LinearSchedule(
    begin_t=int(FLAGS.min_replay_size),           # Start decay after replay fills
    decay_steps=int(FLAGS.exploration_epsilon_decay_step),
    begin_value=FLAGS.exploration_epsilon_begin_value,  # 1.0
    end_value=FLAGS.exploration_epsilon_end_value,      # 0.01
)
```

| Parameter | Atari | Classic Control |
|-----------|-------|-----------------|
| Begin value | 1.0 | 1.0 |
| End value | 0.01 | 0.05 |
| Decay steps | 1,000,000 | 100,000 |
| Start decay at | 50,000 steps | 10,000 steps |

The schedule returns `ε(t)` which is used for action selection:
- With probability `ε(t)`: select random action
- With probability `1 - ε(t)`: select `argmax_a Q(s,a)`

Sources: [deep_rl_zoo/dqn/run_atari.py:135-140](), [deep_rl_zoo/dqn/run_classic.py:113-118]()

---

## Target Network Mechanism

DQN maintains two networks to stabilize learning:

1. **Online Q-Network**: Updated every learning step
2. **Target Q-Network**: Updated periodically by copying online network weights

```mermaid
graph LR
    Online["Online Q-Network<br/>θ"]
    Target["Target Q-Network<br/>θ⁻"]
    
    Online -->|"Every target_net_update_interval<br/>parameter updates"| Target
    
    Action["Action Selection:<br/>a = argmax_a Q(s,a; θ)"]
    TargetCalc["Target Calculation:<br/>y = r + γ max_a' Q(s',a'; θ⁻)"]
    
    Online --> Action
    Target --> TargetCalc
```

**Diagram: Target network update mechanism**

| Configuration | Atari | Classic Control |
|---------------|-------|-----------------|
| Update interval | 2500 parameter updates | 100 parameter updates |
| Copy method | Hard copy (full weight copy) | Hard copy (full weight copy) |

The target network is updated in the agent's learning step when:
```
update_counter % target_net_update_interval == 0
```

This reduces oscillations and improves training stability.

Sources: [deep_rl_zoo/dqn/run_atari.py:67-71](), [deep_rl_zoo/dqn/run_classic.py:56-60]()

---

## Training Loop Orchestration

DQN uses single-threaded training via `main_loop.run_single_thread_training_iterations`.

### Training Iterations

```python
main_loop.run_single_thread_training_iterations(
    num_iterations=FLAGS.num_iterations,          # 100 for Atari
    num_train_steps=FLAGS.num_train_steps,        # 500K per iteration
    num_eval_steps=FLAGS.num_eval_steps,          # 20K per iteration
    train_agent=train_agent,                      # agent.Dqn
    train_env=train_env,
    eval_agent=eval_agent,                        # EpsilonGreedyActor
    eval_env=eval_env,
    checkpoint=checkpoint,
    csv_file=FLAGS.results_csv_path,
    use_tensorboard=FLAGS.use_tensorboard,
    tag=FLAGS.tag,
    debug_screenshots_interval=FLAGS.debug_screenshots_interval,
)
```

### Iteration Structure

Each iteration consists of:

1. **Training Phase** (`num_train_steps`):
   - Agent interacts with environment
   - Transitions stored in replay buffer
   - Network updated every `learn_interval` steps
   - Target network updated every `target_net_update_interval` updates

2. **Evaluation Phase** (`num_eval_steps`):
   - Greedy policy evaluation (ε = 0.01)
   - Statistics collected (episode returns, lengths)
   - No learning updates

3. **Checkpointing**:
   - Network weights saved
   - Allows resuming training or deployment

Sources: [deep_rl_zoo/dqn/run_atari.py:202-215](), [deep_rl_zoo/dqn/run_classic.py:158-171]()

---

## Evaluation Agent

The evaluation agent uses a near-greedy policy with fixed ε.

```python
eval_agent = greedy_actors.EpsilonGreedyActor(
    network=network,                              # Shared with training agent
    exploration_epsilon=FLAGS.eval_exploration_epsilon,  # 0.01
    random_state=random_state,
    device=runtime_device,
    name='DQN-greedy',
)
```

The evaluation agent:
- Shares the same network as the training agent
- Uses fixed ε = 0.01 (slight exploration)
- Does not perform learning updates
- Used only during evaluation phases

Sources: [deep_rl_zoo/dqn/run_atari.py:189-195](), [deep_rl_zoo/dqn/run_classic.py:145-151]()

---

## Hyperparameter Configuration

### Atari Configuration

| Hyperparameter | Value | Description |
|----------------|-------|-------------|
| `replay_capacity` | 1,000,000 | Maximum transitions in replay buffer |
| `min_replay_size` | 50,000 | Start learning after this many transitions |
| `batch_size` | 32 | Transitions per gradient update |
| `learning_rate` | 0.00025 | Adam optimizer learning rate |
| `discount` | 0.99 | Discount factor γ |
| `learn_interval` | 4 | Update network every 4 agent steps |
| `target_net_update_interval` | 2500 | Copy to target network every 2500 updates |
| `exploration_epsilon_begin` | 1.0 | Initial exploration rate |
| `exploration_epsilon_end` | 0.01 | Final exploration rate |
| `exploration_epsilon_decay` | 1,000,000 | Steps to decay exploration |
| `clip_grad` | False | Gradient clipping disabled |
| `num_iterations` | 100 | Number of training iterations |
| `num_train_steps` | 500,000 | Environment steps per iteration |
| `num_eval_steps` | 20,000 | Evaluation steps per iteration |

Sources: [deep_rl_zoo/dqn/run_atari.py:36-82]()

### Classic Control Configuration

| Hyperparameter | Value | Description |
|----------------|-------|-------------|
| `replay_capacity` | 100,000 | Maximum transitions in replay buffer |
| `min_replay_size` | 10,000 | Start learning after this many transitions |
| `batch_size` | 64 | Transitions per gradient update |
| `learning_rate` | 0.0005 | Adam optimizer learning rate |
| `discount` | 0.99 | Discount factor γ |
| `learn_interval` | 2 | Update network every 2 agent steps |
| `target_net_update_interval` | 100 | Copy to target network every 100 updates |
| `exploration_epsilon_begin` | 1.0 | Initial exploration rate |
| `exploration_epsilon_end` | 0.05 | Final exploration rate |
| `exploration_epsilon_decay` | 100,000 | Steps to decay exploration |
| `clip_grad` | False | Gradient clipping disabled |
| `num_iterations` | 2 | Number of training iterations |
| `num_train_steps` | 500,000 | Environment steps per iteration |
| `num_eval_steps` | 20,000 | Evaluation steps per iteration |

Sources: [deep_rl_zoo/dqn/run_classic.py:35-71]()

---

## Checkpointing and Model Persistence

The checkpoint system saves and loads network weights for recovery and deployment.

```python
checkpoint = PyTorchCheckpoint(
    environment_name=FLAGS.environment_name,
    agent_name='DQN',
    save_dir=FLAGS.checkpoint_dir                 # './checkpoints'
)
checkpoint.register_pair(('network', network))
```

Checkpoint functionality:
- **Saving**: Network state dict saved periodically during training
- **Loading**: Can restore training from saved checkpoint
- **Evaluation**: Load trained weights for evaluation or deployment
- **Format**: PyTorch state dictionaries (.pt files)

The checkpoint system is integrated into the training loop and automatically saves at the end of each iteration.

Sources: [deep_rl_zoo/dqn/run_atari.py:198-199](), [deep_rl_zoo/dqn/run_classic.py:154-155]()

---

## Key Implementation Details

### Learning Frequency

DQN does not learn at every environment step:

```python
learn_interval=4  # Atari
learn_interval=2  # Classic Control
```

This means the network is updated every 4 agent steps for Atari and every 2 steps for classic control. This reduces computational cost while maintaining sample efficiency.

### Replay Buffer Warmup

Learning does not begin until the replay buffer contains sufficient experiences:

```python
min_replay_size=50000  # Atari
min_replay_size=10000  # Classic Control
```

This ensures diverse initial experiences before learning starts.

### Gradient Clipping

By default, gradient clipping is disabled for standard DQN:

```python
clip_grad=False
```

However, the infrastructure supports gradient clipping via the `max_grad_norm` parameter if needed for stability.

Sources: [deep_rl_zoo/dqn/run_atari.py:46-47](), [deep_rl_zoo/dqn/run_classic.py:44-45]()

---

## Usage Examples

### Training DQN on Atari

```bash
python -m deep_rl_zoo.dqn.run_atari \
    --environment_name=Pong \
    --num_iterations=100 \
    --num_train_steps=500000 \
    --replay_capacity=1000000 \
    --batch_size=32 \
    --learning_rate=0.00025 \
    --target_net_update_interval=2500 \
    --seed=1
```

### Training DQN on Classic Control

```bash
python -m deep_rl_zoo.dqn.run_classic \
    --environment_name=CartPole-v1 \
    --num_iterations=2 \
    --num_train_steps=500000 \
    --replay_capacity=100000 \
    --batch_size=64 \
    --learning_rate=0.0005 \
    --target_net_update_interval=100 \
    --seed=1
```

Sources: [deep_rl_zoo/dqn/run_atari.py:218-219](), [deep_rl_zoo/dqn/run_classic.py:174-175]()

---

## Comparison with Other Value-Based Algorithms

The basic DQN implementation serves as the foundation for more advanced variants:

| Feature | DQN | Double DQN | Prioritized DQN |
|---------|-----|------------|-----------------|
| Target Network | ✓ | ✓ | ✓ |
| Experience Replay | Uniform | Uniform | Prioritized |
| Q-value Estimation | Single network | Separate action selection and evaluation | Single network |
| Sampling Strategy | Random | Random | TD-error weighted |
| Importance Sampling | ✗ | ✗ | ✓ |
| Complexity | Low | Low | Medium |

For details on variants, see:
- Double DQN reduces overestimation bias: [3.1.2](#3.1.2)
- Prioritized DQN improves sample efficiency: [3.1.3](#3.1.3)

Sources: [deep_rl_zoo/dqn/run_atari.py](), [deep_rl_zoo/double_dqn/run_classic.py](), [deep_rl_zoo/prioritized_dqn/run_classic.py]()

---

