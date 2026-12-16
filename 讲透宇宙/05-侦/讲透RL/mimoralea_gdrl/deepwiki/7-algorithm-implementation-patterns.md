<!-- source: DeepWiki mcp.deepwiki.com · repo mimoralea/gdrl · page 7 Algorithm Implementation Patterns · fetched 2026-11-13 -->

# Algorithm Implementation Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_05/chapter-05.ipynb](notebooks/chapter_05/chapter-05.ipynb)
- [notebooks/chapter_06/chapter-06.ipynb](notebooks/chapter_06/chapter-06.ipynb)
- [notebooks/chapter_07/chapter-07.ipynb](notebooks/chapter_07/chapter-07.ipynb)
- [notebooks/chapter_08/chapter-08.ipynb](notebooks/chapter_08/chapter-08.ipynb)
- [notebooks/chapter_09/chapter-09.ipynb](notebooks/chapter_09/chapter-09.ipynb)
- [notebooks/chapter_10/chapter-10.ipynb](notebooks/chapter_10/chapter-10.ipynb)
- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



## Purpose and Scope

This document describes common implementation patterns used across all reinforcement learning algorithms in the codebase, from classical tabular methods (Chapters 5-7) to deep RL implementations (Chapters 8-12). It provides a reference for understanding the structural conventions and design patterns that enable consistent, maintainable algorithm implementations.

For environment setup and wrappers, see [Environment Wrappers and Utilities](#6). For specific algorithm implementations, see [Classical Reinforcement Learning](#3) for tabular methods and [Deep Reinforcement Learning](#4) for neural network-based approaches.

---

## Common Structural Elements

All algorithm implementations in this codebase follow consistent organizational patterns regardless of whether they use tabular representations or neural networks.

### Configuration and Setup

Every algorithm implementation begins with standard imports and configuration:

```python
LEAVE_PRINT_EVERY_N_SECS  # Progress reporting interval
ERASE_LINE                # Terminal control for clean output
EPS                       # Numerical stability epsilon
BEEP                      # Audio notification on completion
RESULTS_DIR               # Base directory for saving results
SEEDS                     # Standard random seeds for reproducibility
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:93-99](), [notebooks/chapter_11/chapter-11.ipynb:98-104](), [notebooks/chapter_12/chapter-12.ipynb:102-108]()

### Environment Factory Pattern

All implementations use the `get_make_env_fn` factory function to create environments with consistent configuration:

| Parameter | Purpose |
|-----------|---------|
| `env_name` | Gym environment identifier |
| `seed` | Random seed for reproducibility |
| `render` | Rendering mode |
| `record` | Whether to record videos |
| `unwrapped` | Access to unwrapped environment |
| `monitor_mode` | Gym Monitor configuration |
| `inner_wrappers` | Wrappers applied before Monitor |
| `outer_wrappers` | Wrappers applied after Monitor |

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:149-176](), [notebooks/chapter_11/chapter-11.ipynb:154-181]()

---

## Training Loop Structure

### Episode-Based Training Loop

Most algorithms follow an episode-based training pattern with periodic evaluation and checkpointing.

```mermaid
graph TB
    Start["Training Start"] --> InitAgent["Initialize Agent<br/>(model, optimizer, buffer)"]
    InitAgent --> EpisodeLoop["Episode Loop<br/>(e = 0 to n_episodes)"]
    
    EpisodeLoop --> ResetEnv["env.reset()"]
    ResetEnv --> StepLoop["Step Loop<br/>(until done)"]
    
    StepLoop --> SelectAction["agent.select_action(state)"]
    SelectAction --> EnvStep["env.step(action)"]
    EnvStep --> StoreExp["Store Experience<br/>(buffer or trajectory)"]
    StoreExp --> UpdateState["state = next_state"]
    UpdateState --> CheckDone{"done?"}
    
    CheckDone -->|No| StepLoop
    CheckDone -->|Yes| Optimize["optimize_model()"]
    
    Optimize --> UpdateTarget["Update Target Networks<br/>(if applicable)"]
    UpdateTarget --> TrackMetrics["Track Metrics<br/>(rewards, returns, duration)"]
    
    TrackMetrics --> CheckEval{"e % eval_freq == 0?"}
    CheckEval -->|Yes| Evaluate["evaluate()<br/>Record Performance"]
    CheckEval -->|No| CheckSave
    Evaluate --> CheckSave{"e % save_freq == 0?"}
    
    CheckSave -->|Yes| SaveCheckpoint["save_checkpoint()"]
    CheckSave -->|No| CheckComplete
    SaveCheckpoint --> CheckComplete{"e < n_episodes?"}
    
    CheckComplete -->|Yes| EpisodeLoop
    CheckComplete -->|No| End["Training Complete"]
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:1-300](), [notebooks/chapter_11/chapter-11.ipynb:1-300]()

### Core Training Methods

#### Interaction Step Pattern

The `interaction_step` method encapsulates the agent-environment interaction cycle:

```python
def interaction_step(self, state, env):
    """
    Returns: (state, action, reward, next_state, done)
    """
    action = self.training_strategy.select_action(...)
    next_state, reward, done, _ = env.step(action)
    self.replay_buffer.store((state, action, reward, next_state, done))
    return next_state, reward, done
```

This pattern appears in all deep RL agents (DQN, DDQN, DDPG, etc.) and provides a consistent interface for stepping through episodes.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:280-350](), [notebooks/chapter_10/chapter-10.ipynb:280-350]()

#### Optimization Pattern

The `optimize_model` method implements the learning update and follows a consistent structure:

1. Check if sufficient experiences are available
2. Sample batch from replay buffer (for off-policy) or use collected trajectory (for on-policy)
3. Compute loss (TD error, policy gradient, actor-critic loss)
4. Backpropagate and update parameters
5. Return loss for tracking

```mermaid
graph LR
    CheckBuffer["Check Buffer<br/>len(buffer) > batch_size"] --> Sample["Sample Batch<br/>experiences = buffer.sample()"]
    Sample --> ComputeLoss["Compute Loss<br/>(TD error, PG loss, etc.)"]
    ComputeLoss --> Backward["optimizer.zero_grad()<br/>loss.backward()"]
    Backward --> ClipGrad["Gradient Clipping<br/>(optional)"]
    ClipGrad --> Update["optimizer.step()"]
    Update --> ReturnLoss["return loss.item()"]
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:350-450](), [notebooks/chapter_11/chapter-11.ipynb:350-450]()

### Tabular vs Deep RL Loop Differences

| Aspect | Tabular Methods | Deep RL Methods |
|--------|----------------|-----------------|
| **State Representation** | Direct indexing `Q[s][a]` | Neural network `model.forward(state)` |
| **Update Mechanism** | In-place value updates | Gradient descent via backpropagation |
| **Experience Storage** | Episode trajectories or online | Replay buffer (off-policy) or trajectories (on-policy) |
| **Convergence Tracking** | RMSE vs optimal values | Loss curves and performance metrics |
| **Target Updates** | Not applicable | Periodic target network synchronization |

**Sources:** [notebooks/chapter_06/chapter-06.ipynb:1-500](), [notebooks/chapter_09/chapter-09.ipynb:1-500]()

---

## Model Checkpointing and Evaluation

### Checkpoint Management

All deep RL implementations use a consistent checkpointing pattern with the following structure:

```mermaid
graph TB
    SaveCall["save_checkpoint(episode)"] --> CreateDict["Build Checkpoint Dict"]
    
    CreateDict --> AddModel["model_state_dict:<br/>online_model.state_dict()"]
    CreateDict --> AddOptim["optimizer_state_dict:<br/>optimizer.state_dict()"]
    CreateDict --> AddReplay["replay_buffer:<br/>buffer state"]
    CreateDict --> AddMetrics["metrics:<br/>episode_rewards, etc."]
    
    AddModel --> SaveFile["torch.save(checkpoint,<br/>f'checkpoint_dir/model.{ep}.tar')"]
    AddOptim --> SaveFile
    AddReplay --> SaveFile
    AddMetrics --> SaveFile
    
    SaveFile --> CleanOld["get_cleaned_checkpoints()<br/>Remove old checkpoints"]
    CleanOld --> KeepRecent["Keep only recent<br/>+ periodic milestones"]
```

**Checkpoint Dictionary Structure:**
```python
checkpoint = {
    'episode': episode,
    'model_state_dict': self.online_model.state_dict(),
    'optimizer_state_dict': self.optimizer.state_dict(),
    'replay_buffer': self.replay_buffer,
    # Additional algorithm-specific state
}
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:450-550](), [notebooks/chapter_10/chapter-10.ipynb:450-550]()

### Checkpoint Cleaning Strategy

The `get_cleaned_checkpoints` function implements an intelligent retention policy:

```python
def get_cleaned_checkpoints(checkpoint_dir, n_checkpoints=4):
    """
    Keep:
    - The most recent checkpoint (always)
    - Evenly distributed historical checkpoints
    
    Returns: List of checkpoint paths to keep
    """
```

This ensures:
- Recent progress is preserved for continuation
- Long-term training trajectory is visible
- Disk space is managed efficiently

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:550-600]()

### Evaluation Pattern

The `evaluate` method provides consistent performance assessment:

```mermaid
graph LR
    EvalStart["evaluate(env, n_episodes)"] --> DisableExplore["Disable Exploration<br/>(greedy/deterministic)"]
    DisableExplore --> RunEpisodes["Run n_episodes"]
    RunEpisodes --> CollectMetrics["Collect Metrics:<br/>- Total rewards<br/>- Episode lengths<br/>- Success rates"]
    CollectMetrics --> ComputeStats["Compute Statistics:<br/>- Mean<br/>- Std<br/>- Min/Max"]
    ComputeStats --> EnableExplore["Re-enable Exploration"]
    EnableExplore --> ReturnResults["return eval_metrics"]
```

**Key Properties:**
- Uses deterministic/greedy action selection (no exploration)
- Runs multiple episodes for statistical validity
- Returns aggregate statistics (mean, std)
- Temporarily disables training-mode behaviors

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:600-700]()

### Demonstration and Visualization

Two methods provide visual feedback on agent performance:

#### `demo_last`
Records the most recently trained agent:
```python
def demo_last(self, env, n_episodes=1):
    """Records video of the final agent"""
    env = self.make_env_fn(record=True)
    # Run episodes with recording enabled
```

#### `demo_progression`
Shows learning progression by loading historical checkpoints:
```python
def demo_progression(self, env, checkpoints):
    """Records videos at different training stages"""
    for checkpoint_path in checkpoints:
        self.online_model.load_state_dict(...)
        # Record episodes at this stage
```

Both methods use `get_gif_html` or `get_videos_html` to embed results in notebooks.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:700-800](), [notebooks/chapter_11/chapter-11.ipynb:700-800]()

---

## Network Update Strategies

### Target Network Pattern

Deep RL algorithms that use target networks (DQN, DDQN, Dueling DQN, DDPG, TD3, SAC) maintain separate online and target networks to stabilize learning.

```mermaid
graph TB
    subgraph OnlineNetwork["Online Network"]
        Online["online_model"]
        OnlineOpt["optimizer"]
    end
    
    subgraph TargetNetwork["Target Network"]
        Target["target_model"]
    end
    
    Experience["Experience Sampling"] --> ComputeLoss["Compute TD Target:<br/>r + γ * target_model(s')"]
    ComputeLoss --> UpdateOnline["Update online_model<br/>via gradient descent"]
    
    UpdateOnline --> CheckUpdate{"episode %<br/>target_update_freq == 0"}
    
    CheckUpdate -->|Yes Hard Update| HardUpdate["target_model.load_state_dict(<br/>online_model.state_dict())"]
    CheckUpdate -->|Yes Soft Update| SoftUpdate["θ_target = τ*θ_online +<br/>(1-τ)*θ_target"]
    
    CheckUpdate -->|No| Continue["Continue Training"]
    HardUpdate --> Continue
    SoftUpdate --> Continue
```

### Hard Update (DQN Family)

Used in DQN, DDQN, and Dueling DQN implementations:

```python
class DQN:
    def __init__(self, ..., target_update_freq=10):
        self.online_model = FCQ(...)
        self.target_model = FCQ(...)
        self.target_update_freq = target_update_freq
        
    def optimize_model(self, experiences):
        # ... compute loss using target_model ...
        
        if self.episode % self.target_update_freq == 0:
            self.target_model.load_state_dict(
                self.online_model.state_dict()
            )
```

**Characteristics:**
- Complete parameter replacement at intervals
- `target_update_freq` typically 10-100 episodes
- Provides stability but creates discontinuities

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:280-400](), [notebooks/chapter_10/chapter-10.ipynb:280-400]()

### Soft Update (Actor-Critic Algorithms)

Used in DDPG, TD3, and SAC implementations:

```python
class DDPG:
    def __init__(self, ..., tau=0.005):
        self.online_q_net = FCQV(...)
        self.target_q_net = FCQV(...)
        self.tau = tau
        
    def update_target_networks(self):
        """Polyak averaging"""
        for target, online in zip(
            self.target_q_net.parameters(),
            self.online_q_net.parameters()
        ):
            target.data.copy_(
                self.tau * online.data + 
                (1.0 - self.tau) * target.data
            )
```

**Characteristics:**
- Gradual parameter blending every step
- `tau` typically 0.001-0.01 (1% to 10% online, 90% to 99% target)
- Smooth learning curves without discontinuities
- More stable for continuous control

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:400-500]()

### Update Strategy Comparison

| Algorithm | Update Type | Frequency | Tau/Freq Value | Use Case |
|-----------|-------------|-----------|----------------|----------|
| DQN | Hard | Every N episodes | freq=10 | Discrete action spaces |
| DDQN | Hard | Every N episodes | freq=10 | Discrete, reduces overestimation |
| Dueling DQN | Hard | Every N episodes | freq=10 | Discrete, complex state values |
| DDPG | Soft | Every step | tau=0.005 | Continuous control |
| TD3 | Soft | Every step | tau=0.005 | Continuous, stabilized |
| SAC | Soft | Every step | tau=0.005 | Continuous, entropy regularized |

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:1-100](), [notebooks/chapter_10/chapter-10.ipynb:1-100](), [notebooks/chapter_12/chapter-12.ipynb:1-100]()

### Parameter Synchronization Methods

```mermaid
graph LR
    subgraph HardUpdateMethod["Hard Update (DQN)"]
        HardSource["online_model.state_dict()"]
        HardTarget["target_model"]
        HardSource -->|"load_state_dict()"| HardTarget
    end
    
    subgraph SoftUpdateMethod["Soft Update (DDPG)"]
        SoftOnline["online_params"]
        SoftTarget["target_params"]
        SoftCalc["θ_new = τ*θ_online +<br/>(1-τ)*θ_target"]
        SoftOnline --> SoftCalc
        SoftTarget --> SoftCalc
        SoftCalc -->|"data.copy_()"| SoftTarget
    end
```

**Implementation Details:**

Hard update implementation:
```python
# Complete replacement
self.target_model.load_state_dict(
    self.online_model.state_dict()
)
```

Soft update implementation:
```python
# Polyak averaging for each parameter
for target_param, online_param in zip(
    target_network.parameters(), 
    online_network.parameters()
):
    target_param.data.copy_(
        tau * online_param.data + 
        (1 - tau) * target_param.data
    )
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:350-400](), [notebooks/chapter_12/chapter-12.ipynb:450-500]()

---

## Metrics Tracking and Persistence

### Metrics Collection Pattern

All implementations track performance metrics during training:

```python
# Episode-level tracking
episode_rewards = []      # Total reward per episode
episode_durations = []    # Steps per episode
episode_losses = []       # Average loss per episode

# Aggregate statistics
max_rewards = []          # Maximum achieved reward
mean_rewards = []         # Moving average rewards
success_rates = []        # Task-specific success metrics
```

### Results Persistence

Training results are saved as NumPy arrays in standardized locations:

```
results/
├── dqn/
│   ├── max_rt.npy       # Maximum returns
│   ├── mean_rt.npy      # Mean returns
│   └── mean_sec.npy     # Mean durations (seconds)
├── ddqn/
│   ├── max_rt.npy
│   └── ...
├── per/
│   ├── max_rt.npy
│   └── ...
└── ddpg/
    ├── max_rt.npy
    └── ...
```

**Naming Convention:**
- `max_rt` - Maximum return (cumulative reward)
- `mean_rt` - Mean return
- `min_rt` - Minimum return
- `mean_sec` - Mean episode duration in seconds
- `max_sec` - Maximum duration
- `min_sec` - Minimum duration

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:800-900](), [notebooks/chapter_10/chapter-10.ipynb:800-900]()

### Loading Results for Analysis

Separate analysis notebooks load these results for comparative visualization:

```python
# Load results from multiple algorithms
dqn_results = np.load('results/dqn/max_rt.npy')
ddqn_results = np.load('results/ddqn/max_rt.npy')
per_results = np.load('results/per/max_rt.npy')

# Plot comparative learning curves
plt.plot(dqn_results, label='DQN')
plt.plot(ddqn_results, label='Double DQN')
plt.plot(per_results, label='PER')
```

This separation of training and analysis enables:
- Iterative analysis without re-training
- Cross-algorithm comparisons
- Reproducible research workflows

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:900-1000](), [notebooks/chapter_10/chapter-10.ipynb:900-1000]()

---

## Code Organization Patterns

### Neural Network Architecture Pattern

All neural network models follow a consistent structure:

```python
class FCQ(nn.Module):
    def __init__(self, input_dim, output_dim, hidden_dims=(32,32), 
                 activation_fc=F.relu):
        super(FCQ, self).__init__()
        
        # Store configuration
        self.activation_fc = activation_fc
        
        # Build layers
        self.input_layer = nn.Linear(input_dim, hidden_dims[0])
        self.hidden_layers = nn.ModuleList([...])
        self.output_layer = nn.Linear(hidden_dims[-1], output_dim)
        
        # Device management
        self.device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
        self.to(self.device)
    
    def _format(self, state):
        """Convert numpy/list to tensor on correct device"""
        ...
    
    def forward(self, state):
        """Forward pass through network"""
        x = self._format(state)
        x = self.activation_fc(self.input_layer(x))
        for layer in self.hidden_layers:
            x = self.activation_fc(layer(x))
        return self.output_layer(x)
```

**Key Components:**
- `__init__`: Network architecture definition
- `_format`: Input preprocessing and device placement
- `forward`: Forward propagation
- `device`: Automatic GPU/CPU selection

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:278-330](), [notebooks/chapter_10/chapter-10.ipynb:283-335]()

### Action Selection Strategy Pattern

Exploration strategies are encapsulated in separate classes:

```python
class EGreedyStrategy:
    def __init__(self, epsilon=0.1):
        self.epsilon = epsilon
    
    def select_action(self, model, state):
        if np.random.rand() < self.epsilon:
            return random.choice(actions)  # Explore
        else:
            return model(state).argmax()    # Exploit
```

Common strategies implemented:
- `GreedyStrategy` - Pure exploitation
- `EGreedyStrategy` - ε-greedy with fixed epsilon
- `EGreedyLinearStrategy` - Linear epsilon decay
- `EGreedyExpStrategy` - Exponential epsilon decay
- `SoftMaxStrategy` - Boltzmann exploration
- `NormalNoiseStrategy` - Gaussian noise for continuous actions
- `OrnsteinUhlenbeckNoiseStrategy` - Temporally correlated noise

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:330-450](), [notebooks/chapter_12/chapter-12.ipynb:330-450]()

### Replay Buffer Pattern

Off-policy algorithms use replay buffers with a standard interface:

```python
class ReplayBuffer:
    def __init__(self, max_size=10000):
        self.buffer = deque(maxlen=max_size)
    
    def store(self, experience):
        """Add experience tuple"""
        self.buffer.append(experience)
    
    def sample(self, batch_size):
        """Sample random batch"""
        return random.sample(self.buffer, batch_size)
    
    def __len__(self):
        return len(self.buffer)
```

Specialized versions:
- `PrioritizedReplayBuffer` - Importance-based sampling (PER)
- Standard `ReplayBuffer` - Uniform random sampling

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:450-550](), [notebooks/chapter_10/chapter-10.ipynb:450-550]()

---

## Summary

The codebase demonstrates consistent implementation patterns across all algorithms:

1. **Training Structure**: Episode-based loops with `interaction_step` and `optimize_model` methods
2. **Checkpointing**: Standardized checkpoint dictionaries with intelligent retention policies
3. **Evaluation**: Separate deterministic evaluation with statistical aggregation
4. **Network Updates**: Hard updates for DQN family, soft updates for actor-critic methods
5. **Metrics**: Consistent tracking and persistence in `results/` directory
6. **Code Organization**: Modular networks, strategies, and buffers with clear interfaces

These patterns enable:
- Easy algorithm comparison and experimentation
- Reproducible research with consistent seeding
- Efficient debugging through standardized structures
- Clean separation of training and analysis phases

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:1-1000](), [notebooks/chapter_10/chapter-10.ipynb:1-1000](), [notebooks/chapter_11/chapter-11.ipynb:1-1000](), [notebooks/chapter_12/chapter-12.ipynb:1-1000]()

---

