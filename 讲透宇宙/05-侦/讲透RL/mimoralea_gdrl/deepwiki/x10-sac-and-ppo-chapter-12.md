<!-- source: DeepWiki mcp.deepwiki.com · repo mimoralea/gdrl · extra page SAC and PPO (Chapter 12) · fetched 2026-11-13 -->

# SAC and PPO (Chapter 12)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



## Purpose and Scope

This page documents the implementation of two advanced actor-critic algorithms in Chapter 12: **Soft Actor-Critic (SAC)** and **Proximal Policy Optimization (PPO)**. These algorithms represent state-of-the-art policy-based deep reinforcement learning methods that improve upon the approaches covered in Chapter 11.

SAC combines off-policy learning with maximum entropy reinforcement learning, making it highly sample-efficient and robust. PPO uses on-policy learning with a clipped surrogate objective to ensure stable policy updates through trust region constraints.

For foundational actor-critic methods (REINFORCE, VPG, A3C, A2C), see [4.2.2](#4.2.2). For deterministic policy gradients (DDPG, TD3), see [4.2.3](#4.2.3). For policy network architectures, see [4.2.5](#4.2.5).

**Sources:** [README.md:134-141](), [notebooks/chapter_12/chapter-12.ipynb:1-10]()

---

## Algorithm Overview

Both SAC and PPO address critical challenges in policy gradient methods but take fundamentally different approaches:

| Aspect | SAC | PPO |
|--------|-----|-----|
| **Learning Type** | Off-policy | On-policy |
| **Policy Type** | Stochastic (Gaussian for continuous) | Stochastic |
| **Key Innovation** | Maximum entropy objective | Clipped surrogate objective |
| **Sample Efficiency** | High (uses replay buffer) | Moderate (uses episode rollouts) |
| **Stability** | High (entropy regularization) | High (trust region constraint) |
| **Primary Use Case** | Continuous control tasks | Both discrete and continuous |

### SAC Objectives

SAC maximizes both expected return and policy entropy:

$$J(\pi) = \mathbb{E}_{\tau \sim \pi} \left[\sum_t \gamma^t (r(s_t, a_t) + \alpha \mathcal{H}(\pi(\cdot|s_t)))\right]$$

where $\alpha$ is the temperature parameter controlling exploration.

### PPO Objectives

PPO constrains policy updates using a clipped probability ratio:

$$J^{CLIP}(\theta) = \mathbb{E}_t \left[\min(r_t(\theta) \hat{A}_t, \text{clip}(r_t(\theta), 1-\epsilon, 1+\epsilon) \hat{A}_t)\right]$$

where $r_t(\theta) = \frac{\pi_\theta(a_t|s_t)}{\pi_{\theta_{old}}(a_t|s_t)}$ is the probability ratio.

**Sources:** [README.md:137-141](), [notebooks/chapter_12/chapter-12.ipynb:9]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Chapter 12 Advanced Actor-Critic"
        DDPG["DDPG<br/>(Deterministic)"]
        TD3["TD3<br/>(Twin Delayed)"]
        SAC["SAC<br/>(Entropy-Regularized)"]
        PPO["PPO<br/>(Clipped Objective)"]
    end
    
    subgraph "Shared Components"
        FCQV["FCQV<br/>Critic Network"]
        FCDP["FCDP<br/>Deterministic Policy"]
        FCDAP["FCDAP<br/>Stochastic Policy"]
        ReplayBuffer["ReplayBuffer<br/>Experience Storage"]
        Strategies["Action Strategies<br/>Greedy, NormalNoise"]
    end
    
    subgraph "Training Infrastructure"
        EnvFactory["get_make_env_fn<br/>Environment Factory"]
        Checkpoint["save_checkpoint<br/>Model Persistence"]
        Evaluate["evaluate<br/>Policy Evaluation"]
        Demo["demo_last, demo_progression<br/>Visualization"]
    end
    
    DDPG --> FCQV
    DDPG --> FCDP
    DDPG --> ReplayBuffer
    DDPG --> Strategies
    
    TD3 --> FCQV
    TD3 --> FCDP
    TD3 --> ReplayBuffer
    
    SAC --> FCQV
    SAC --> FCDAP
    SAC --> ReplayBuffer
    
    PPO --> FCQV
    PPO --> FCDAP
    
    DDPG --> EnvFactory
    SAC --> EnvFactory
    PPO --> EnvFactory
    
    DDPG --> Checkpoint
    SAC --> Checkpoint
    PPO --> Checkpoint
    
    DDPG --> Evaluate
    SAC --> Evaluate
    PPO --> Evaluate
    
    DDPG --> Demo
    SAC --> Demo
    PPO --> Demo
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:1-817](), [notebooks/chapter_11/chapter-11.ipynb:342-391]()

---

## Neural Network Architectures

### Critic Network: FCQV

The `FCQV` (Fully Connected Q-Value) network serves as the critic for value-based actor-critic methods. It concatenates state and action inputs to predict Q-values.

**Architecture:**
- **Input Layer:** Processes state observations
- **Action Injection:** Action concatenated after first hidden layer
- **Hidden Layers:** Configurable depth with activation functions
- **Output Layer:** Single Q-value prediction

**Key Implementation Details:**

```
Class: FCQV
Location: notebooks/chapter_12/chapter-12.ipynb:307-363

Methods:
  - __init__(input_dim, output_dim, hidden_dims, activation_fc)
  - _format(state, action): Converts inputs to tensors
  - forward(state, action): Returns Q(s,a)
  - load(experiences): Batch loads from replay buffer
```

The network automatically moves to GPU if available using `torch.cuda.is_available()` [notebooks/chapter_12/chapter-12.ipynb:327-330]().

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:307-363]()

### Stochastic Policy Networks

For SAC and PPO, stochastic policies are required. The `FCDAP` class from Chapter 11 implements discrete action policies:

**Architecture for Discrete Actions:**
- **Input Layer:** State observations
- **Hidden Layers:** Fully connected with ReLU activation
- **Output Layer:** Logits over action space
- **Distribution:** Categorical distribution for sampling

**Key Methods:**

```
Class: FCDAP
Location: notebooks/chapter_11/chapter-11.ipynb:342-391

Methods:
  - forward(state): Returns action logits
  - full_pass(state): Returns (action, is_exploratory, log_prob, entropy)
  - select_action(state): Samples action from distribution
  - select_greedy_action(state): Returns argmax action
```

The `full_pass` method [notebooks/chapter_11/chapter-11.ipynb:373-380]() is crucial for policy gradient methods as it returns:
- Sampled action
- Exploration flag
- Log probability of action (for gradient computation)
- Entropy (for SAC's entropy bonus)

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:342-391]()

### Continuous Policy Networks

For continuous control tasks, SAC requires a stochastic policy that outputs Gaussian distributions. This typically extends the `FCDP` architecture:

**Expected Architecture for SAC:**
- **Mean Network:** Outputs mean actions
- **Log-Std Network:** Outputs log standard deviations
- **Reparameterization Trick:** Enables backpropagation through sampling
- **Action Bounds:** Enforces environment action limits via tanh squashing

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:371-428]()

---

## Replay Buffer for Off-Policy Learning

SAC uses off-policy learning with experience replay, sharing the same buffer implementation as DDPG.

```mermaid
graph LR
    subgraph "ReplayBuffer Implementation"
        Store["store(s,a,r,s',d)"]
        Sample["sample(batch_size)"]
        
        SSMem["ss_mem<br/>States"]
        ASMem["as_mem<br/>Actions"]
        RSMem["rs_mem<br/>Rewards"]
        PSMem["ps_mem<br/>Next States"]
        DSMem["ds_mem<br/>Dones"]
    end
    
    Store --> SSMem
    Store --> ASMem
    Store --> RSMem
    Store --> PSMem
    Store --> DSMem
    
    SSMem --> Sample
    ASMem --> Sample
    RSMem --> Sample
    PSMem --> Sample
    DSMem --> Sample
    
    Sample --> Batch["Batched<br/>Experiences"]
```

**Implementation Details:**

| Attribute | Purpose |
|-----------|---------|
| `max_size` | Maximum buffer capacity (default: 10000) |
| `batch_size` | Number of samples per batch (default: 64) |
| `_idx` | Current write position (circular buffer) |
| `size` | Current number of stored experiences |

The buffer uses NumPy arrays with `dtype=np.ndarray` to store variable-sized experiences [notebooks/chapter_12/chapter-12.ipynb:440-444]().

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:436-480]()

---

## Action Selection Strategies

### GreedyStrategy

Used during evaluation for deterministic action selection:

```
Class: GreedyStrategy
Location: notebooks/chapter_12/chapter-12.ipynb:488-499

select_action(model, state):
  - Runs forward pass without gradients
  - Clips action to environment bounds
  - Returns reshaped action
```

### NormalNoiseStrategy

Used during SAC training for exploration:

```
Class: NormalNoiseStrategy  
Location: notebooks/chapter_12/chapter-12.ipynb:507-528

Parameters:
  - exploration_noise_ratio: Scale of Gaussian noise (default: 0.1)
  
select_action(model, state, max_exploration):
  - Computes greedy action from model
  - Adds Gaussian noise scaled by exploration_noise_ratio
  - Clips to environment bounds
  - Tracks ratio_noise_injected for logging
```

The `max_exploration` flag enables full-scale noise for initial warm-up phases [notebooks/chapter_12/chapter-12.ipynb:514-517]().

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:488-528]()

---

## SAC Algorithm Implementation

While the full SAC implementation is not visible in the provided excerpts, we can infer its structure from the DDPG pattern and SAC's algorithmic requirements.

### Expected SAC Class Structure

```mermaid
graph TB
    subgraph "SAC Components"
        PolicyNet["Online Policy Network<br/>π_θ (stochastic)"]
        Q1Net["Q-Network 1<br/>Q_φ1"]
        Q2Net["Q-Network 2<br/>Q_φ2"]
        TargetQ1["Target Q1<br/>Q_φ1'"]
        TargetQ2["Target Q2<br/>Q_φ2'"]
        AlphaParam["Temperature α<br/>(learnable or fixed)"]
    end
    
    subgraph "Training Loop"
        Sample["Sample batch<br/>from replay buffer"]
        ComputeQ["Compute Q-targets<br/>with entropy bonus"]
        UpdateQ["Update Q-networks<br/>minimize MSE"]
        UpdatePolicy["Update policy<br/>maximize Q + entropy"]
        UpdateAlpha["Update α<br/>match target entropy"]
        SoftUpdate["Soft update<br/>target networks"]
    end
    
    Sample --> ComputeQ
    ComputeQ --> UpdateQ
    UpdateQ --> UpdatePolicy
    UpdatePolicy --> UpdateAlpha
    UpdateAlpha --> SoftUpdate
    
    Q1Net --> UpdateQ
    Q2Net --> UpdateQ
    PolicyNet --> UpdatePolicy
    AlphaParam --> ComputeQ
    AlphaParam --> UpdatePolicy
```

### Key SAC Characteristics

**Twin Q-Networks:** SAC uses two Q-networks to mitigate overestimation bias, similar to TD3. The minimum of the two Q-values is used for policy updates:

$$Q_{target} = r + \gamma \min_{i=1,2} Q_{\phi_i'}(s', a') - \alpha \log \pi_\theta(a'|s')$$

**Entropy-Regularized Objective:** The policy maximizes both expected return and entropy:

$$\nabla_\theta J(\theta) = \nabla_\theta \log \pi_\theta(a|s) (Q(s,a) - \alpha \log \pi_\theta(a|s) - V(s))$$

**Automatic Temperature Tuning:** The temperature parameter $\alpha$ can be learned to maintain a target entropy level, ensuring consistent exploration throughout training.

**Sources:** [README.md:137-141](), [notebooks/chapter_12/chapter-12.ipynb:536-817]() (pattern inference from DDPG)

---

## PPO Algorithm Implementation

PPO differs fundamentally from SAC by using on-policy learning without a replay buffer.

### Expected PPO Class Structure

```mermaid
graph TB
    subgraph "PPO Components"
        PolicyNet["Policy Network<br/>π_θ"]
        ValueNet["Value Network<br/>V_φ"]
        OldPolicy["Old Policy<br/>π_θ_old"]
    end
    
    subgraph "Episode Collection"
        Rollout["Collect trajectories<br/>using π_θ"]
        ComputeAdv["Compute advantages<br/>GAE or n-step returns"]
        NormAdv["Normalize advantages"]
    end
    
    subgraph "PPO Update"
        ComputeRatio["Compute ratio<br/>π_θ / π_θ_old"]
        ClipRatio["Clip ratio<br/>[1-ε, 1+ε]"]
        MinObj["Take minimum<br/>conservative update"]
        UpdatePolicy["Update policy<br/>multiple epochs"]
        UpdateValue["Update value<br/>MSE loss"]
    end
    
    PolicyNet --> Rollout
    Rollout --> ComputeAdv
    ComputeAdv --> NormAdv
    NormAdv --> ComputeRatio
    ComputeRatio --> ClipRatio
    ClipRatio --> MinObj
    MinObj --> UpdatePolicy
    UpdatePolicy --> OldPolicy
    ComputeAdv --> UpdateValue
```

### Key PPO Characteristics

**Clipped Objective:** PPO prevents large policy updates by clipping the probability ratio:

$$L^{CLIP}(\theta) = \mathbb{E}_t[\min(r_t(\theta)\hat{A}_t, \text{clip}(r_t(\theta), 1-\epsilon, 1+\epsilon)\hat{A}_t)]$$

where $r_t(\theta) = \frac{\pi_\theta(a_t|s_t)}{\pi_{\theta_{old}}(a_t|s_t)}$ and typical $\epsilon = 0.2$.

**Multiple Epochs:** PPO reuses collected experience for multiple gradient update epochs (typically 3-10), improving sample efficiency while maintaining stability through clipping.

**Generalized Advantage Estimation (GAE):** PPO typically uses GAE from Chapter 11 to compute advantage estimates with reduced variance:

$$\hat{A}_t^{GAE} = \sum_{l=0}^{\infty} (\gamma \lambda)^l \delta_{t+l}$$

where $\delta_t = r_t + \gamma V(s_{t+1}) - V(s_t)$ is the TD error.

**Sources:** [README.md:137-141](), [notebooks/chapter_11/chapter-11.ipynb:1-609]() (GAE implementation)

---

## Training Loop Patterns

### Common Training Structure

Both SAC and PPO follow the standard training pattern established in earlier chapters:

```
def train(self, make_env_fn, make_env_kargs, seed, gamma,
          max_minutes, max_episodes, goal_mean_100_reward):
    
    1. Initialize environment and set seeds
    2. Create policy and value networks
    3. Initialize optimizers
    4. Create replay buffer (SAC) or rollout storage (PPO)
    5. Training loop:
        a. Collect experience (interaction_step or rollout)
        b. Optimize model(s)
        c. Update target networks (SAC) or old policy (PPO)
        d. Evaluate and checkpoint
        e. Check termination conditions
    6. Final evaluation and cleanup
```

**Implementation Pattern:**

```
Core Methods (both SAC and PPO):
  - train(): Main training loop
  - interaction_step(): Environment interaction (SAC)
  - optimize_model(): Gradient updates
  - evaluate(): Policy evaluation without exploration
  - save_checkpoint(): Model persistence
  - get_cleaned_checkpoints(): Manages checkpoint files
  - demo_last(): Visualizes fully-trained agent
  - demo_progression(): Shows learning progression
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:627-817](), [notebooks/chapter_11/chapter-11.ipynb:432-609]()

### SAC-Specific Training Details

```
SAC Training Loop:
  - Warmup phase: Fill replay buffer with exploration
  - Sample batch from replay buffer
  - Update both Q-networks to minimize Bellman error
  - Update policy to maximize Q-value and entropy
  - Optionally update temperature parameter α
  - Soft update target networks (τ typically 0.005)
  - Log exploration ratio (noise injection)
```

Typical hyperparameters for SAC on continuous control:
- Replay buffer size: 100,000 - 1,000,000
- Batch size: 256
- Target update frequency: Every step (τ=0.005)
- Initial temperature: 0.2 (auto-tuned)

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:627-749]() (DDPG pattern, SAC follows similar structure)

### PPO-Specific Training Details

```
PPO Training Loop:
  - Collect N steps of experience (typically 2048-4096)
  - Compute returns and advantages using GAE
  - Normalize advantages (mean 0, std 1)
  - Multiple optimization epochs (3-10):
      - Shuffle data into minibatches
      - Compute clipped policy loss
      - Compute value function loss
      - Update networks
  - Replace old policy with current policy
  - Evaluate and checkpoint
```

Typical hyperparameters for PPO:
- Steps per rollout: 2048
- Minibatch size: 64
- Optimization epochs: 10
- Clip epsilon: 0.2
- GAE lambda: 0.95

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:432-538]() (foundational patterns)

---

## Optimization and Network Updates

### SAC Network Updates

SAC maintains separate optimizers for policy, Q-networks, and optionally temperature:

```
Typical SAC Update Sequence:
  1. Critic Update:
     - Sample next actions from current policy
     - Compute target Q-values with entropy bonus
     - Update Q1 and Q2 to minimize MSE
     - Gradient clipping (optional)
  
  2. Actor Update:
     - Sample actions from current policy
     - Compute Q-values for sampled actions
     - Maximize Q + α * entropy
     - Gradient clipping (optional)
  
  3. Temperature Update (if auto-tuned):
     - Compute policy entropy
     - Adjust α to match target entropy
  
  4. Target Network Update:
     - Polyak averaging: θ' ← τθ + (1-τ)θ'
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:571-625]() (DDPG update pattern)

### PPO Network Updates

PPO uses a different update strategy optimized for on-policy learning:

```
Typical PPO Update Sequence:
  1. Compute advantages for collected trajectories
  
  2. For multiple epochs:
     a. Shuffle experiences
     b. For each minibatch:
        - Compute probability ratio
        - Compute clipped objective
        - Compute value loss
        - Compute entropy bonus (optional)
        - Combined loss: L_CLIP - c1*L_VF + c2*H
        - Single backward pass
        - Gradient clipping (typically max_norm=0.5)
  
  3. Update old policy to current policy
```

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:405-418]() (optimization pattern)

---

## Environment Interaction

### Environment Factory

Both algorithms use the standard `get_make_env_fn` factory:

```
Function: get_make_env_fn
Location: notebooks/chapter_12/chapter-12.ipynb:158-185

Creates environment factory with options:
  - env_name: Gym environment ID
  - seed: Random seed for reproducibility  
  - render: Rendering mode
  - record: Whether to record videos
  - unwrapped: Access unwrapped environment
  - monitor_mode: 'training' or 'evaluation'
  - inner_wrappers: Applied before Monitor
  - outer_wrappers: Applied after Monitor
```

For continuous control, the `RenderUint8` wrapper [notebooks/chapter_12/chapter-12.ipynb:284-292]() ensures proper video encoding for PyBullet environments.

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:158-185](), [notebooks/chapter_12/chapter-12.ipynb:284-292]()

### Interaction Step Methods

**SAC Interaction** (off-policy):
```
def interaction_step(self, state, env):
    - Check warmup phase
    - Select action using training_strategy
    - Execute action in environment
    - Store experience in replay buffer
    - Handle time limit vs failure termination
    - Update episode statistics
    - Return new_state, is_terminal
```

**PPO Interaction** (on-policy):
```
def collect_rollout(self, env, n_steps):
    - Reset episode if needed
    - For n_steps:
        - Select action from current policy
        - Execute action in environment
        - Store (s,a,r,logp,v,done) in rollout buffer
        - Update state
    - Return complete trajectories
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:596-609](), [notebooks/chapter_11/chapter-11.ipynb:419-430]()

---

## Evaluation and Visualization

Both algorithms share evaluation and demonstration infrastructure:

### Evaluation Method

```
def evaluate(self, eval_policy_model, eval_env, n_episodes=1):
    - Run policy without exploration
    - Use evaluation_strategy (greedy or deterministic)
    - Collect episode returns
    - Return mean and std of returns
```

Called after each training episode for progress tracking [notebooks/chapter_12/chapter-12.ipynb:693]().

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:751-761]()

### Checkpointing

```
def save_checkpoint(self, episode_idx, model):
    - Saves model.state_dict() as .tar file
    - Named: model.{episode_idx}.tar
    - Stored in checkpoint_dir

def get_cleaned_checkpoints(self, n_checkpoints=4):
    - Keeps n_checkpoints evenly spaced
    - Deletes intermediate checkpoints
    - Returns dict mapping episode_idx to path
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:763-781](), [notebooks/chapter_12/chapter-12.ipynb:814-816]()

### Demonstration Methods

```
def demo_last(self, title, n_episodes=2, max_n_videos=2):
    - Loads final checkpoint
    - Evaluates in recorded environment
    - Converts videos to GIF format
    - Returns HTML for notebook display

def demo_progression(self, title, max_n_videos=4):
    - Loads checkpoints at different training stages
    - Evaluates each checkpoint
    - Shows learning progression as GIFs
    - Returns HTML visualization
```

Both methods use `get_gif_html` [notebooks/chapter_12/chapter-12.ipynb:225-276]() to create embedded visualizations.

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:783-816](), [notebooks/chapter_12/chapter-12.ipynb:225-276]()

---

## Comparison with Other Methods

### Algorithm Positioning

```mermaid
graph TB
    subgraph "Chapter 11: Foundations"
        REINFORCE["REINFORCE<br/>Basic PG"]
        VPG["VPG<br/>With Baseline"]
        A2C["A2C<br/>Advantage Actor-Critic"]
    end
    
    subgraph "Chapter 12: Continuous Control"
        DDPG["DDPG<br/>Deterministic"]
        TD3["TD3<br/>Twin Delayed"]
    end
    
    subgraph "Chapter 12: Advanced"
        SAC["SAC<br/>Entropy-Regularized<br/>Off-Policy"]
        PPO["PPO<br/>Trust Region<br/>On-Policy"]
    end
    
    REINFORCE --> VPG
    VPG --> A2C
    A2C --> PPO
    
    DDPG --> TD3
    TD3 --> SAC
    
    A2C -.->|"Stochastic<br/>Policies"| SAC
    DDPG -.->|"Continuous<br/>Actions"| PPO
```

### Key Differences

| Algorithm | Policy Type | Learning | Sample Efficiency | Stability | Hyperparameter Sensitivity |
|-----------|-------------|----------|-------------------|-----------|---------------------------|
| REINFORCE | Stochastic | On-policy | Low | Low | High |
| A2C | Stochastic | On-policy | Low | Medium | Medium |
| DDPG | Deterministic | Off-policy | High | Medium | High |
| TD3 | Deterministic | Off-policy | High | High | Medium |
| **SAC** | Stochastic | Off-policy | **Very High** | **Very High** | **Low** |
| **PPO** | Stochastic | On-policy | Medium | **Very High** | **Low** |

### When to Use Each

**Use SAC when:**
- Sample efficiency is critical
- Continuous action spaces
- Robust exploration is needed
- Off-policy learning is acceptable

**Use PPO when:**
- Stability is paramount
- Discrete or continuous actions
- On-policy data is available
- Simpler hyperparameter tuning is desired
- Parallel environment rollouts are possible

**Sources:** [README.md:125-141](), [notebooks/chapter_12/chapter-12.ipynb:1-10]()

---

## Training Results Structure

Both algorithms save training results in the same format as DDPG:

```
Result Array Shape: (max_episodes, 5)
Columns:
  0: total_step - Cumulative environment steps
  1: mean_100_reward - Mean reward over last 100 episodes
  2: mean_100_eval_score - Mean evaluation score over last 100 episodes
  3: training_time - Cumulative training time (seconds)
  4: wallclock_elapsed - Total elapsed time (seconds)
```

Debug output during training:
```
Format: "el {elapsed}, ep {episode:04d}, ts {total_step:07d}, 
         ar 10 {mean_10_reward:05.1f}±{std_10_reward:05.1f},
         100 {mean_100_reward:05.1f}±{std_100_reward:05.1f},
         ex 100 {mean_100_exp:02.1f}±{std_100_exp:02.1f},
         ev {mean_100_eval:05.1f}±{std_100_eval:05.1f}"
```

Training terminates when:
- `reached_max_minutes`: Wall-clock time exceeds limit
- `reached_max_episodes`: Episode count reaches limit
- `reached_goal_mean_reward`: Target performance achieved (✓)

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:662-749]()

---

## Usage Example Pattern

While complete SAC/PPO training code is not visible in the excerpts, the pattern follows DDPG:

```python
# Environment settings
environment_settings = {
    'env_name': 'Pendulum-v0',  # or PyBullet environments
    'gamma': 0.99,
    'max_minutes': 20,
    'max_episodes': 500,
    'goal_mean_100_reward': -150
}

# Model functions (SAC/PPO would use stochastic policies)
policy_model_fn = lambda nS, bounds: FCDP(nS, bounds, hidden_dims=(256,256))
value_model_fn = lambda nS, nA: FCQV(nS, nA, hidden_dims=(256,256))

# Optimizers
policy_optimizer_fn = lambda net, lr: optim.Adam(net.parameters(), lr=lr)
value_optimizer_fn = lambda net, lr: optim.Adam(net.parameters(), lr=lr)

# Strategies
training_strategy_fn = lambda bounds: NormalNoiseStrategy(bounds, 0.1)
evaluation_strategy_fn = lambda bounds: GreedyStrategy(bounds)

# Create and train agent
agent = SAC(...)  # or PPO(...)
result, final_score, train_time, wall_time = agent.train(
    make_env_fn, make_env_kargs, seed, gamma,
    max_minutes, max_episodes, goal_mean_100_reward)
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:865-896]()

---

