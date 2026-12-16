<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page IQN (Implicit Quantile Networks) · fetched 2026-12-07 -->

# IQN (Implicit Quantile Networks)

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



**Purpose**: This page documents the Implicit Quantile Networks (IQN) algorithm implementation, a distributional reinforcement learning method that learns continuous quantile functions by sampling quantile locations (tau values) at each forward pass. IQN extends the distributional RL paradigm by removing the restriction of fixed quantile locations used in QR-DQN.

**Scope**: This page covers IQN-specific components including the implicit quantile network architecture with tau embeddings, the quantile Huber loss, continuous tau sampling strategy, and the complete training pipeline. For other distributional methods, see [C51 DQN](#3.3.1) and [QR-DQN](#3.3.2). For basic DQN concepts, see [DQN Implementation](#3.1.1).

**Related Algorithms**: IQN is part of the distributional RL family. It builds upon QR-DQN by replacing fixed quantile locations with continuous sampling, enabling more flexible distribution approximation and improved sample efficiency.

---

## Algorithm Overview

IQN represents the return distribution by parameterizing a continuous quantile function Z(τ) where τ ∈ [0,1] represents quantile locations. Unlike QR-DQN which uses fixed quantiles (e.g., 0.1, 0.2, ..., 0.9), IQN samples tau values uniformly from [0,1] at each forward pass, allowing the network to learn the entire quantile function implicitly.

The key innovation is the **tau embedding layer** that transforms sampled tau values into a latent representation, which is then combined with state features to produce quantile-specific Q-value estimates. This approach provides:

1. **Flexible distribution approximation**: Can represent any quantile without pre-defining locations
2. **Risk-sensitive policies**: Can extract specific quantiles (e.g., pessimistic τ=0.1 or optimistic τ=0.9)
3. **Improved sample efficiency**: Shares representations across all quantile locations

```mermaid
graph TB
    subgraph "Distributional RL Evolution"
        C51["C51 DQN<br/>Fixed support locations<br/>Categorical distribution"]
        QRDQN["QR-DQN<br/>Fixed quantile locations<br/>Uniform quantiles"]
        IQN["IQN<br/>Continuous tau sampling<br/>Implicit quantile function"]
        
        C51 --> QRDQN
        QRDQN --> IQN
    end
    
    subgraph "IQN Key Components"
        TauSampling["Tau Sampling<br/>τ ~ U[0,1]"]
        TauEmbedding["Tau Embedding<br/>φ(τ) = cos(π*i*τ)"]
        QuantileNet["Quantile Network<br/>Z(s,a,τ) = f(φ_state, φ_tau)"]
        QuantileLoss["Quantile Huber Loss<br/>ρ_κ(u) asymmetric"]
        
        TauSampling --> TauEmbedding
        TauEmbedding --> QuantileNet
        QuantileNet --> QuantileLoss
    end
    
    IQN -.implements.-> TauSampling
    IQN -.implements.-> TauEmbedding
    IQN -.implements.-> QuantileNet
    IQN -.implements.-> QuantileLoss
```

**Sources**: [deep_rl_zoo/iqn/run_classic.py:15-17](), [deep_rl_zoo/iqn/run_classic.py:57-59]()

### Core Algorithm Characteristics

| Feature | IQN Implementation |
|---------|-------------------|
| **Distribution Type** | Continuous quantile function Z(s,a,τ) |
| **Tau Sampling** | Uniform random sampling τ ~ U[0,1] |
| **Tau Embedding** | Cosine basis functions: φ(τ) = ReLU(Σ cos(πiτ)w_i) |
| **Loss Function** | Quantile Huber loss with asymmetric weighting |
| **Replay Buffer** | Prioritized experience replay |
| **Action Selection** | ε-greedy on mean of sampled quantiles |
| **Training Mode** | Single-threaded (off-policy) |
| **Target Network** | Periodic hard updates |

**Sources**: [deep_rl_zoo/iqn/run_classic.py:52-59]()

---

## Network Architecture

The IQN network architecture consists of three main components: state feature extraction, tau embedding, and quantile value computation. The critical innovation is the tau embedding layer that allows the network to handle continuous quantile locations.

### Architecture Components

```mermaid
graph LR
    subgraph "Input Layer"
        State["State Input<br/>s_t"]
        TauSamples["Tau Samples<br/>τ ~ U[0,1]<br/>shape: [batch, num_taus]"]
    end
    
    subgraph "Feature Extraction"
        StateNet["State Network<br/>MLP or CNN<br/>→ φ_state"]
        TauEmbed["Tau Embedding<br/>cos(π*i*τ) basis<br/>→ φ_tau"]
    end
    
    subgraph "Quantile Network"
        Combine["Element-wise Product<br/>φ_state ⊗ φ_tau"]
        QuantileHead["Quantile Head<br/>Linear layers<br/>→ Z(s,a,τ)"]
    end
    
    subgraph "Output Layer"
        QDist["Q Distribution<br/>shape: [batch, num_taus, actions]"]
        QValues["Q Values<br/>Mean over taus<br/>shape: [batch, actions]"]
    end
    
    State --> StateNet
    TauSamples --> TauEmbed
    
    StateNet --> Combine
    TauEmbed --> Combine
    
    Combine --> QuantileHead
    
    QuantileHead --> QDist
    QDist --> QValues
```

**Sources**: [deep_rl_zoo/iqn/run_classic.py:115-127]()

### Network Class Structure

For **Classic Control** (MLP-based):
- **Network Class**: `IqnMlpNet` from [deep_rl_zoo/networks/value.py]()
- **Input**: State vector (e.g., 4-dim for CartPole)
- **Output**: Named tuple with `q_dist`, `q_values`, `taus`

For **Atari** (CNN-based):
- **Network Class**: `IqnConvNet` from [deep_rl_zoo/networks/value.py]()
- **Input**: Stacked frames (84x84x4)
- **Backbone**: `NatureCnnBackboneNet` for feature extraction

```mermaid
graph TB
    subgraph "IqnMlpNet Architecture"
        StateInput["State Input<br/>shape: [batch, state_dim]"]
        
        MLP1["MLP Layers<br/>Linear(state_dim, 512)<br/>ReLU<br/>Linear(512, latent_dim)"]
        
        TauInput["Tau Input<br/>shape: [batch, num_taus]"]
        
        TauEmbed["Tau Embedding<br/>cos_embedding(tau)<br/>Linear(tau_latent_dim, latent_dim)"]
        
        Product["Element-wise Product<br/>φ_state ⊗ φ_tau<br/>shape: [batch, num_taus, latent_dim]"]
        
        QuantileLayer["Quantile Layers<br/>Linear(latent_dim, 512)<br/>ReLU<br/>Linear(512, action_dim)"]
        
        Output["Output<br/>q_dist: [batch, num_taus, actions]<br/>q_values: [batch, actions]<br/>taus: [batch, num_taus]"]
    end
    
    StateInput --> MLP1
    TauInput --> TauEmbed
    
    MLP1 --> Product
    TauEmbed --> Product
    
    Product --> QuantileLayer
    QuantileLayer --> Output
```

**Sources**: [deep_rl_zoo/iqn/run_classic.py:115-127]()

### Tau Embedding Mechanism

The tau embedding transforms quantile locations τ ∈ [0,1] into a fixed-dimensional representation using cosine basis functions:

**Mathematical Form**:
```
φ(τ) = ReLU(Σ_{i=0}^{n-1} cos(πiτ) * w_i + b)
```

Where:
- `n` is `tau_latent_dim` (default 64)
- `w_i` and `b` are learned parameters
- The cosine basis provides periodic features that can represent any function via Fourier decomposition

**Implementation Details**:
- Tau values sampled uniformly: `τ ~ U(0, 1)`
- Embedding dimension: configurable via `tau_latent_dim` flag (default 64)
- Combined with state features via element-wise product (Hadamard product)

**Sources**: [deep_rl_zoo/iqn/run_classic.py:58]()

---

## Agent Implementation

The IQN agent (`Iqn` class) implements the complete training logic including tau sampling, quantile Huber loss computation, and target network updates.

### Agent Class Structure

```mermaid
graph TB
    subgraph "Iqn Agent Components"
        Agent["Iqn Agent<br/>deep_rl_zoo.iqn.agent"]
        
        OnlineNet["Online Network<br/>IqnMlpNet / IqnConvNet"]
        TargetNet["Target Network<br/>Periodic copy of online"]
        
        Optimizer["Optimizer<br/>torch.optim.Adam"]
        
        Replay["PrioritizedReplay<br/>TD-error priority"]
        
        Accumulator["TransitionAccumulator<br/>Build transitions"]
        
        EpsilonSchedule["Exploration Epsilon<br/>LinearSchedule"]
    end
    
    subgraph "Agent Methods"
        Step["step(timestep, is_training)<br/>- Sample tau_policy<br/>- Compute Q(s,a,τ)<br/>- ε-greedy action"]
        
        Learn["_learn()<br/>- Sample batch + taus<br/>- Compute quantile loss<br/>- Update network<br/>- Update priorities"]
        
        Reset["reset()<br/>- Reset statistics"]
    end
    
    Agent --> OnlineNet
    Agent --> TargetNet
    Agent --> Optimizer
    Agent --> Replay
    Agent --> Accumulator
    Agent --> EpsilonSchedule
    
    Agent --> Step
    Agent --> Learn
    Agent --> Reset
```

**Sources**: [deep_rl_zoo/iqn/run_classic.py:155-173]()

### Key Agent Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `network` | `IqnMlpNet` / `IqnConvNet` | Online quantile network | Required |
| `optimizer` | `torch.optim.Optimizer` | Network optimizer | Adam |
| `replay` | `PrioritizedReplay` | Experience replay buffer | Required |
| `batch_size` | int | Training batch size | 64 |
| `min_replay_size` | int | Minimum replay size before learning | 10000 |
| `learn_interval` | int | Steps between network updates | 2 |
| `target_net_update_interval` | int | Steps between target updates | 100 |
| `discount` | float | Discount factor γ | 0.99 |
| `huber_param` | float | Huber loss threshold κ | 1.0 |
| `tau_samples_policy` | int | Tau samples for action selection | 64 |
| `clip_grad` | bool | Enable gradient clipping | False |
| `max_grad_norm` | float | Max gradient norm | 0.5 |

**Sources**: [deep_rl_zoo/iqn/run_classic.py:155-173]()

---

## Training Process

The IQN training process follows the standard off-policy Q-learning pattern with distributional updates. The key difference is the continuous tau sampling at each forward pass.

### Training Loop Overview

```mermaid
graph TB
    subgraph "Training Iteration"
        EnvStep["Environment Step<br/>observe s_t"]
        
        SampleTau["Sample Tau Policy<br/>τ_policy ~ U[0,1]<br/>num_samples = tau_samples_policy"]
        
        Forward["Network Forward<br/>Q(s_t, ·, τ_policy)<br/>Mean over taus → Q-values"]
        
        ActionSelect["ε-Greedy Action<br/>a_t = argmax Q or random"]
        
        Execute["Execute a_t<br/>receive r_t, s_t+1, done"]
        
        Store["Store Transition<br/>(s_t, a_t, r_t, s_t+1, done)<br/>in PrioritizedReplay"]
        
        CheckLearn{{"learn_interval<br/>reached?"}}
        
        SampleBatch["Sample Batch<br/>from replay<br/>with priorities"]
        
        SampleTauLoss["Sample Taus<br/>τ, τ' ~ U[0,1]<br/>for loss computation"]
        
        ComputeLoss["Compute Loss<br/>Quantile Huber Loss<br/>L = Σ ρ_κ^τ(δ)"]
        
        Backward["Backward Pass<br/>optimizer.step()"]
        
        UpdatePriorities["Update Priorities<br/>TD-error → priorities"]
        
        UpdateTarget{{"target_update<br/>interval?"}}
        
        CopyTarget["Copy Online → Target<br/>Hard update"]
    end
    
    EnvStep --> SampleTau
    SampleTau --> Forward
    Forward --> ActionSelect
    ActionSelect --> Execute
    Execute --> Store
    Store --> CheckLearn
    
    CheckLearn -->|Yes| SampleBatch
    CheckLearn -->|No| EnvStep
    
    SampleBatch --> SampleTauLoss
    SampleTauLoss --> ComputeLoss
    ComputeLoss --> Backward
    Backward --> UpdatePriorities
    UpdatePriorities --> UpdateTarget
    
    UpdateTarget -->|Yes| CopyTarget
    UpdateTarget -->|No| EnvStep
    CopyTarget --> EnvStep
```

**Sources**: [deep_rl_zoo/iqn/run_classic.py:189-201]()

### Quantile Huber Loss

The IQN loss function is a quantile regression loss using asymmetric Huber penalties:

**Formula**:
```
L(θ) = E_τ,τ' [ ρ_κ^τ(δ_τ,τ') ]

where:
δ_τ,τ' = r + γ * Z_θ'(s', a*', τ') - Z_θ(s, a, τ)
ρ_κ^τ(u) = |τ - I{u < 0}| * L_κ(u)
L_κ(u) = Huber loss with threshold κ
```

**Properties**:
- **Asymmetric**: Penalizes over/under-estimation differently based on τ
- **Smooth**: Uses Huber loss instead of absolute value for stability
- **Double sampling**: Samples both current taus (τ) and next-state taus (τ')

**Implementation Steps**:
1. Sample batch of transitions from prioritized replay
2. Sample N tau values uniformly: `τ ~ U[0,1]`
3. Sample M tau values for targets: `τ' ~ U[0,1]`
4. Compute quantile distributions: `Z(s,a,τ)` for all actions
5. Compute target quantiles: `r + γ * Z_target(s', a*, τ')`
6. Compute pairwise Bellman errors: `δ_i,j` for all tau pairs
7. Apply asymmetric Huber weighting: `ρ_κ^τ(δ)`
8. Average over all tau samples and actions

**Sources**: [deep_rl_zoo/iqn/run_classic.py:57]()

---

## Action Selection and Evaluation

### Training-Time Action Selection

During training, the agent uses ε-greedy exploration based on the mean Q-value across sampled quantiles:

```mermaid
graph LR
    State["Current State s_t"]
    
    SampleTau["Sample Taus<br/>τ ~ U[0,1]<br/>n = tau_samples_policy"]
    
    Forward["Network Forward<br/>Z(s_t, a, τ)<br/>for all actions a"]
    
    Mean["Mean Q-values<br/>Q(s_t, a) = E_τ[Z(s_t, a, τ)]"]
    
    EpsilonGreedy["ε-Greedy<br/>Random with prob ε<br/>argmax Q with prob 1-ε"]
    
    Action["Selected Action a_t"]
    
    State --> SampleTau
    SampleTau --> Forward
    Forward --> Mean
    Mean --> EpsilonGreedy
    EpsilonGreedy --> Action
```

**Sources**: [deep_rl_zoo/iqn/run_classic.py:59](), [deep_rl_zoo/iqn/run_classic.py:176-182]()

### Evaluation Actor

For evaluation, a specialized greedy actor `IqnEpsilonGreedyActor` is used:

**Class**: `IqnEpsilonGreedyActor` from [deep_rl_zoo/greedy_actors.py]()

**Key Differences from Training**:
- Fixed low epsilon (default 0.01) for near-greedy behavior
- Consistent tau sampling for reproducible evaluation
- No replay buffer interaction
- No network updates

**Sources**: [deep_rl_zoo/iqn/run_classic.py:176-182]()

---

## Comparison with Other Distributional Methods

### Algorithmic Comparison

| Feature | C51 | QR-DQN | IQN |
|---------|-----|--------|-----|
| **Distribution Representation** | Categorical | Quantiles | Implicit Quantiles |
| **Support/Quantile Locations** | Fixed support | Fixed quantiles | Sampled taus |
| **Number of Parameters** | N atoms | N quantiles | Continuous |
| **Forward Pass Input** | State only | State only | State + tau samples |
| **Loss Function** | Cross-entropy | Quantile regression | Quantile Huber |
| **Flexibility** | Low (fixed support) | Medium (fixed quantiles) | High (continuous) |
| **Computational Cost** | Low | Medium | Medium-High |
| **Risk Sensitivity** | Limited | Moderate | High |

**Sources**: [deep_rl_zoo/iqn/run_classic.py:15-17]()

### Code Structure Comparison

```mermaid
graph TB
    subgraph "C51 DQN"
        C51Net["C51DqnNet<br/>Output: atom probabilities<br/>shape: [batch, atoms, actions]"]
        C51Loss["Categorical Loss<br/>Cross-entropy projection"]
    end
    
    subgraph "QR-DQN"
        QRNet["QRDqnNet<br/>Output: fixed quantiles<br/>shape: [batch, quantiles, actions]"]
        QRLoss["Quantile Regression Loss<br/>Fixed τ locations"]
    end
    
    subgraph "IQN"
        IQNNet["IqnNet<br/>Input: state + tau samples<br/>Output: sampled quantiles<br/>shape: [batch, taus, actions]"]
        IQNLoss["Quantile Huber Loss<br/>Continuous τ ~ U[0,1]"]
    end
    
    C51Net -.evolution.-> QRNet
    QRNet -.evolution.-> IQNNet
    
    C51Loss -.evolution.-> QRLoss
    QRLoss -.evolution.-> IQNLoss
```

**Sources**: [deep_rl_zoo/iqn/run_classic.py:26](), [deep_rl_zoo/qr_dqn/run_classic.py:26]()

---

## Configuration and Hyperparameters

### Entry Point Scripts

**Classic Control**: [deep_rl_zoo/iqn/run_classic.py]()
- Environments: CartPole-v1, LunarLander-v2, MountainCar-v0, Acrobot-v1
- Network: `IqnMlpNet`
- Default training steps: 500k per iteration

**Atari**: [deep_rl_zoo/iqn/run_atari.py]()
- Environments: Atari games (Pong, Breakout, etc.)
- Network: `IqnConvNet` with `NatureCnnBackboneNet`
- Default training steps: varies by game

**Sources**: [deep_rl_zoo/iqn/run_classic.py:37-82]()

### Key Configuration Flags

#### IQN-Specific Parameters

```python
# Tau embedding dimension
flags.DEFINE_integer('tau_latent_dim', 64, 'Embedding layer dimension.')

# Number of tau samples for policy
flags.DEFINE_integer('tau_samples_policy', 64, 'Number of samples when choosing actions.')

# Huber loss parameter
flags.DEFINE_float('huber_param', 1.0, 'Huber loss parameter κ.')
```

**Sources**: [deep_rl_zoo/iqn/run_classic.py:57-59]()

#### Prioritized Replay Parameters

```python
# Priority exponent (α)
flags.DEFINE_float('priority_exponent', 0.6, 'Priority exponent in prioritized replay.')

# Importance sampling exponent (β)
flags.DEFINE_float('importance_sampling_exponent_begin_value', 0.4, 'IS exponent begin value.')
flags.DEFINE_float('importance_sampling_exponent_end_value', 1.0, 'IS exponent end value.')

# Weight normalization
flags.DEFINE_bool('normalize_weights', True, 'Normalize sampling weights.')
```

**Sources**: [deep_rl_zoo/iqn/run_classic.py:52-55]()

#### Training Parameters

```python
# Replay configuration
flags.DEFINE_integer('replay_capacity', 100000, 'Maximum replay size.')
flags.DEFINE_integer('min_replay_size', 10000, 'Minimum replay size before learning.')
flags.DEFINE_integer('batch_size', 64, 'Batch size for training.')

# Learning rates and schedules
flags.DEFINE_float('learning_rate', 0.0001, 'Learning rate.')
flags.DEFINE_float('discount', 0.99, 'Discount factor γ.')

# Update frequencies
flags.DEFINE_integer('learn_interval', 2, 'Steps between network updates.')
flags.DEFINE_integer('target_net_update_interval', 100, 'Steps between target updates.')
```

**Sources**: [deep_rl_zoo/iqn/run_classic.py:42-71]()

### Recommended Hyperparameter Tuning

| Parameter | Classic Control | Atari | Notes |
|-----------|----------------|-------|-------|
| `tau_latent_dim` | 64 | 64 | Higher = more expressive tau embedding |
| `tau_samples_policy` | 32-64 | 64 | Higher = more stable Q-values, slower |
| `huber_param` | 1.0 | 1.0 | Balance between L1 and L2 loss |
| `learning_rate` | 0.0001 | 0.00005 | Lower for Atari stability |
| `batch_size` | 64 | 32 | Limited by memory |
| `num_quantiles` (training) | 8-64 | 64 | Sampled each iteration |
| `target_net_update_interval` | 100 | 2500 | Relative to batch updates |

**Sources**: [deep_rl_zoo/iqn/run_classic.py:42-71]()

---

## Integration with Training Infrastructure

### Single-Thread Training Mode

IQN uses the standard single-thread training loop for both Classic Control and Atari:

```mermaid
graph LR
    Main["main() function<br/>run_classic.py"]
    
    CreateEnv["Environment Setup<br/>create_classic_environment()"]
    
    CreateNet["Network Setup<br/>IqnMlpNet + Adam optimizer"]
    
    CreateReplay["Replay Setup<br/>PrioritizedReplay"]
    
    CreateAgent["Agent Setup<br/>Iqn agent instance"]
    
    CreateEval["Eval Setup<br/>IqnEpsilonGreedyActor"]
    
    TrainLoop["Training Loop<br/>run_single_thread_training_iterations()"]
    
    Main --> CreateEnv
    CreateEnv --> CreateNet
    CreateNet --> CreateReplay
    CreateReplay --> CreateAgent
    CreateAgent --> CreateEval
    CreateEval --> TrainLoop
```

**Sources**: [deep_rl_zoo/iqn/run_classic.py:85-206]()

### Checkpoint Management

```python
# Setup checkpoint
checkpoint = PyTorchCheckpoint(
    environment_name=FLAGS.environment_name,
    agent_name='IQN',
    save_dir=FLAGS.checkpoint_dir
)
checkpoint.register_pair(('network', network))
```

The checkpoint system saves:
- Online network parameters
- Training iteration number
- Environment configuration

**Sources**: [deep_rl_zoo/iqn/run_classic.py:185-186]()

### Statistics Tracking

IQN tracks the following metrics via the training loop:
- Episode returns and lengths
- Training loss values
- Exploration epsilon values
- Learning rate
- Replay buffer size
- Step rate (steps/second)

All metrics are logged to:
- **TensorBoard**: Real-time visualization
- **CSV file**: Persistent storage

**Sources**: [deep_rl_zoo/iqn/run_classic.py:189-201]()

---

## Implementation Files Reference

### Core Components

| Component | File Path |
|-----------|-----------|
| **Agent Implementation** | [deep_rl_zoo/iqn/agent.py]() |
| **MLP Network** | [deep_rl_zoo/networks/value.py]() → `IqnMlpNet` |
| **CNN Network** | [deep_rl_zoo/networks/value.py]() → `IqnConvNet` |
| **Greedy Actor** | [deep_rl_zoo/greedy_actors.py]() → `IqnEpsilonGreedyActor` |
| **Classic Control Entry** | [deep_rl_zoo/iqn/run_classic.py]() |
| **Atari Entry** | [deep_rl_zoo/iqn/run_atari.py]() |

### Supporting Infrastructure

| Component | File Path |
|-----------|-----------|
| **Prioritized Replay** | [deep_rl_zoo/replay.py]() → `PrioritizedReplay` |
| **Transition Accumulator** | [deep_rl_zoo/replay.py]() → `TransitionAccumulator` |
| **Linear Schedule** | [deep_rl_zoo/schedule.py]() → `LinearSchedule` |
| **Training Loop** | [deep_rl_zoo/main_loop.py]() → `run_single_thread_training_iterations` |
| **Environment Creation** | [deep_rl_zoo/gym_env.py]() → `create_classic_environment`, `create_atari_environment` |
| **Checkpoint** | [deep_rl_zoo/checkpoint.py]() → `PyTorchCheckpoint` |

**Sources**: [deep_rl_zoo/iqn/run_classic.py:25-33]()

---

