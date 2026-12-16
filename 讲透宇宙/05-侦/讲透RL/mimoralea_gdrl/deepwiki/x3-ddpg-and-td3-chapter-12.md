<!-- source: DeepWiki mcp.deepwiki.com · repo mimoralea/gdrl · extra page DDPG and TD3 (Chapter 12) · fetched 2026-11-13 -->

# DDPG and TD3 (Chapter 12)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



## Purpose and Scope

This page documents the implementation of **Deep Deterministic Policy Gradient (DDPG)** and **Twin Delayed DDPG (TD3)** algorithms, which are actor-critic methods designed for continuous action spaces. These algorithms combine policy gradient methods (actor) with value function approximation (critic) to learn deterministic policies for environments with continuous control.

For policy gradient methods with stochastic policies (REINFORCE, VPG), see [4.2.1](#4.2.1). For asynchronous actor-critic methods (A3C, A2C), see [4.2.2](#4.2.2). For other advanced methods (SAC, PPO), see [4.2.4](#4.2.4).

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:1-10]()

---

## Algorithm Overview

DDPG and TD3 are **off-policy** actor-critic algorithms that learn deterministic policies for continuous action spaces. Unlike stochastic policy methods, these algorithms directly output actions rather than probability distributions. Both use experience replay and target networks for stability.

```mermaid
graph TB
    subgraph "DDPG Architecture"
        Actor["Actor Network<br/>(FCDP)<br/>π(s)→a"]
        Critic["Critic Network<br/>(FCQV)<br/>Q(s,a)→value"]
        TargetActor["Target Actor<br/>π'(s)"]
        TargetCritic["Target Critic<br/>Q'(s,a)"]
        
        State[State s] --> Actor
        State --> Critic
        Actor -->|action a| Critic
        
        Actor -.->|soft update τ| TargetActor
        Critic -.->|soft update τ| TargetCritic
        
        NextState[Next State s'] --> TargetActor
        TargetActor -->|a'| TargetCritic
        TargetCritic -->|Q'| TDTarget["TD Target<br/>r + γQ'(s',a')"]
        
        Critic -->|Q(s,a)| Loss["TD Error<br/>(Q-Target)²"]
        TDTarget --> Loss
        
        Loss -->|∇θ_Q| UpdateCritic[Update Critic]
        Critic --> PolicyGrad["Policy Gradient<br/>∇θ_μ Q(s,μ(s))"]
        PolicyGrad -->|maximize Q| UpdateActor[Update Actor]
    end
    
    subgraph "Experience Flow"
        Env[Environment] -->|s,r,s',done| ReplayBuffer[ReplayBuffer]
        Actor -->|action + noise| Env
        ReplayBuffer -->|sample batch| Loss
    end
    
    style Actor fill:#f9f9f9
    style Critic fill:#f9f9f9
    style TargetActor fill:#e8e8e8
    style TargetCritic fill:#e8e8e8
```

**Key characteristics**:

| Feature | DDPG | TD3 |
|---------|------|-----|
| **Policy Type** | Deterministic | Deterministic |
| **Action Space** | Continuous | Continuous |
| **Learning** | Off-policy | Off-policy |
| **Critic Networks** | Single Q-network | Twin Q-networks (Double Q-learning) |
| **Policy Updates** | Every step | Delayed (every d steps) |
| **Target Noise** | None | Smoothing noise on target actions |
| **Experience Replay** | Yes | Yes |

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:298-299](), [notebooks/chapter_12/chapter-12.ipynb:536-625]()

---

## Network Architectures

### Critic Network (FCQV)

The `FCQV` (Fully Connected Q-Value) network implements the critic, which estimates the action-value function Q(s,a). It takes both state and action as inputs and outputs a scalar Q-value.

```mermaid
graph LR
    subgraph "FCQV Architecture"
        StateInput["State Input<br/>nS dimensions"] --> InputLayer["Linear Layer<br/>nS → hidden[0]"]
        InputLayer --> Activation1["ReLU"]
        
        ActionInput["Action Input<br/>nA dimensions"] --> Concat["Concatenate"]
        Activation1 --> Concat
        
        Concat --> Hidden1["Hidden Layer 1<br/>hidden[0]+nA → hidden[1]"]
        Hidden1 --> Activation2["ReLU"]
        Activation2 --> Hidden2["Hidden Layer 2<br/>hidden[1] → hidden[2]"]
        Hidden2 --> Activation3["ReLU"]
        Activation3 --> OutputLayer["Output Layer<br/>hidden[-1] → 1"]
        
        OutputLayer --> QValue["Q(s,a)<br/>scalar value"]
    end
    
    style StateInput fill:#f9f9f9
    style ActionInput fill:#f9f9f9
    style QValue fill:#e8e8e8
```

**Key implementation details**:

- **Action injection**: Action is concatenated after the first hidden layer [notebooks/chapter_12/chapter-12.ipynb:349-351]()
- **Device management**: Automatically moves to GPU if available [notebooks/chapter_12/chapter-12.ipynb:326-330]()
- **Batch processing**: `load` method converts numpy experiences to GPU tensors [notebooks/chapter_12/chapter-12.ipynb:355-362]()

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:307-363]()

---

### Actor Network (FCDP)

The `FCDP` (Fully Connected Deterministic Policy) network implements the actor, which maps states directly to continuous actions. It outputs actions in the environment's action space bounds.

```mermaid
graph LR
    subgraph "FCDP Architecture"
        StateInput["State Input<br/>nS dimensions"] --> InputLayer["Linear Layer<br/>nS → hidden[0]"]
        InputLayer --> Act1["ReLU"]
        Act1 --> Hidden1["Hidden Layer<br/>hidden[0] → hidden[1]"]
        Hidden1 --> Act2["ReLU"]
        Act2 --> OutputLayer["Output Layer<br/>hidden[-1] → nA"]
        OutputLayer --> Tanh["tanh Activation"]
        Tanh --> Rescale["Rescale to<br/>[env_min, env_max]"]
        Rescale --> Action["Action a<br/>nA dimensions"]
    end
    
    style StateInput fill:#f9f9f9
    style Action fill:#e8e8e8
```

**Action rescaling**: The network uses `tanh` activation and rescales output to environment bounds:

$$\text{action} = \frac{(\tanh(x) - \tanh(-\infty)) \cdot (\text{env\_max} - \text{env\_min})}{\tanh(\infty) - \tanh(-\infty)} + \text{env\_min}$$

This ensures actions always fall within valid bounds `[env_min, env_max]` [notebooks/chapter_12/chapter-12.ipynb:404-409]().

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:371-428]()

---

## Exploration Strategies

### NormalNoiseStrategy

`NormalNoiseStrategy` adds Gaussian noise to actions for exploration during training. This is crucial for DDPG since the policy is deterministic.

```mermaid
graph LR
    State[State s] --> Actor["Actor π(s)"]
    Actor --> GreedyAction["Greedy Action<br/>a = π(s)"]
    NoiseScale["Noise Scale<br/>ε × action_bounds"] --> GaussianNoise["N(0, σ²)"]
    GaussianNoise --> Noise["Noise δ"]
    GreedyAction --> Add["a + δ"]
    Noise --> Add
    Add --> Clip["Clip to bounds<br/>[low, high]"]
    Clip --> NoisyAction["Noisy Action"]
    
    style GreedyAction fill:#f9f9f9
    style NoisyAction fill:#e8e8e8
```

**Key features**:
- **Exploration ratio**: `exploration_noise_ratio` controls noise magnitude (default 0.1) [notebooks/chapter_12/chapter-12.ipynb:508-510]()
- **Warmup phase**: Can use maximum exploration during warmup [notebooks/chapter_12/chapter-12.ipynb:514-517]()
- **Noise tracking**: `ratio_noise_injected` tracks exploration amount [notebooks/chapter_12/chapter-12.ipynb:526]()

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:507-528]()

---

### GreedyStrategy

`GreedyStrategy` selects actions deterministically without noise, used during evaluation.

**Implementation**: Directly queries the actor network and clips to bounds [notebooks/chapter_12/chapter-12.ipynb:488-499]().

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:488-499]()

---

## DDPG Agent Implementation

### Class Structure and Initialization

```mermaid
graph TB
    subgraph "DDPG Class Components"
        Init["__init__<br/>Initialize hyperparameters"] --> Models["Create 4 Networks:<br/>online_policy_model<br/>target_policy_model<br/>online_value_model<br/>target_value_model"]
        
        Models --> Optimizers["Create Optimizers:<br/>policy_optimizer<br/>value_optimizer"]
        
        Init --> Buffer["replay_buffer_fn<br/>ReplayBuffer"]
        Init --> Strategies["Strategies:<br/>training_strategy_fn<br/>evaluation_strategy_fn"]
        
        Init --> Hyperparams["Hyperparameters:<br/>n_warmup_batches<br/>update_target_every_steps<br/>tau (soft update)"]
    end
    
    subgraph "Training Components"
        InteractionStep["interaction_step<br/>Collect experience"] --> Store["Store in<br/>ReplayBuffer"]
        Store --> Sample["Sample batch"]
        Sample --> OptimizeModel["optimize_model<br/>Update networks"]
        OptimizeModel --> UpdateNetworks["update_networks<br/>Soft update targets"]
    end
    
    Models --> InteractionStep
    Buffer --> Store
    
    style Init fill:#f9f9f9
    style OptimizeModel fill:#e8e8e8
```

The `DDPG` class constructor accepts function factories for models, optimizers, and strategies, enabling flexible configuration [notebooks/chapter_12/chapter-12.ipynb:536-569]().

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:536-569]()

---

### Experience Replay Buffer

The `ReplayBuffer` stores transitions and samples minibatches for off-policy learning.

| Component | Type | Purpose |
|-----------|------|---------|
| `ss_mem` | `np.ndarray[max_size]` | State storage |
| `as_mem` | `np.ndarray[max_size]` | Action storage |
| `rs_mem` | `np.ndarray[max_size]` | Reward storage |
| `ps_mem` | `np.ndarray[max_size]` | Next state storage |
| `ds_mem` | `np.ndarray[max_size]` | Terminal flag storage |

**Circular buffer**: Uses modulo indexing for efficient memory reuse [notebooks/chapter_12/chapter-12.ipynb:459-463]().

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:436-480]()

---

### Optimization Process

The `optimize_model` method performs one step of gradient descent on both critic and actor networks.

```mermaid
graph TB
    subgraph "Critic Update"
        Experiences["Sampled Batch<br/>(s,a,r,s',done)"] --> TargetAction["Target Action<br/>a' = π'(s')"]
        TargetAction --> TargetQ["Target Q-value<br/>Q'(s',a')"]
        TargetQ --> TDTarget["TD Target<br/>y = r + γQ'(s',a')(1-done)"]
        
        Experiences --> CurrentQ["Current Q-value<br/>Q(s,a)"]
        CurrentQ --> TDError["TD Error<br/>δ = Q(s,a) - y"]
        TDTarget --> TDError
        
        TDError --> ValueLoss["Value Loss<br/>½δ²"]
        ValueLoss --> GradQ["∇θ_Q L"]
        GradQ --> ClipQ["Clip Gradients<br/>max_grad_norm"]
        ClipQ --> UpdateQ["Update Critic θ_Q"]
    end
    
    subgraph "Actor Update"
        States["States s"] --> PolicyAction["Policy Action<br/>a = π(s)"]
        PolicyAction --> QValue["Q-value<br/>Q(s,π(s))"]
        QValue --> PolicyLoss["Policy Loss<br/>-mean(Q(s,π(s)))"]
        PolicyLoss --> GradPi["∇θ_π L"]
        GradPi --> ClipPi["Clip Gradients<br/>max_grad_norm"]
        ClipPi --> UpdatePi["Update Actor θ_π"]
    end
    
    style ValueLoss fill:#f9f9f9
    style PolicyLoss fill:#f9f9f9
```

**Critic update steps**:
1. Compute target actions from target actor: `argmax_a_q_sp = target_policy_model(next_states)` [notebooks/chapter_12/chapter-12.ipynb:575]()
2. Compute target Q-values: `max_a_q_sp = target_value_model(next_states, argmax_a_q_sp)` [notebooks/chapter_12/chapter-12.ipynb:576]()
3. Compute TD target: `target_q_sa = rewards + gamma * max_a_q_sp * (1 - is_terminals)` [notebooks/chapter_12/chapter-12.ipynb:577]()
4. Compute current Q: `q_sa = online_value_model(states, actions)` [notebooks/chapter_12/chapter-12.ipynb:578]()
5. Minimize squared TD error [notebooks/chapter_12/chapter-12.ipynb:579-585]()

**Actor update steps**:
1. Compute policy actions: `argmax_a_q_s = online_policy_model(states)` [notebooks/chapter_12/chapter-12.ipynb:587]()
2. Evaluate Q-values: `max_a_q_s = online_value_model(states, argmax_a_q_s)` [notebooks/chapter_12/chapter-12.ipynb:588]()
3. Maximize Q-values (minimize negative): `policy_loss = -max_a_q_s.mean()` [notebooks/chapter_12/chapter-12.ipynb:589]()
4. Apply gradient clipping [notebooks/chapter_12/chapter-12.ipynb:592-594]()

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:571-594]()

---

### Target Network Updates

DDPG uses **soft updates** (Polyak averaging) to slowly track online networks, providing stable learning targets.

$$\theta' \leftarrow \tau \theta + (1-\tau)\theta'$$

Where:
- $\theta'$ = target network parameters
- $\theta$ = online network parameters  
- $\tau$ = soft update coefficient (typically 0.001-0.01)

```mermaid
graph LR
    OnlineValue["Online Value<br/>Network θ_Q"] -->|τ weight| Mix1["Weighted Mix"]
    TargetValue["Target Value<br/>Network θ'_Q"] -->|"(1-τ) weight"| Mix1
    Mix1 --> UpdateTarget1["Update θ'_Q"]
    
    OnlinePolicy["Online Policy<br/>Network θ_π"] -->|τ weight| Mix2["Weighted Mix"]
    TargetPolicy["Target Policy<br/>Network θ'_π"] -->|"(1-τ) weight"| Mix2
    Mix2 --> UpdateTarget2["Update θ'_π"]
    
    style OnlineValue fill:#f9f9f9
    style OnlinePolicy fill:#f9f9f9
```

The `update_networks` method performs this soft update for both value and policy networks [notebooks/chapter_12/chapter-12.ipynb:611-625]().

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:611-625]()

---

### Training Loop

The `train` method implements the main training loop with warmup, exploration, optimization, and evaluation phases.

```mermaid
graph TB
    Start[Initialize] --> CreateEnv["Create Environment<br/>Set seeds"]
    CreateEnv --> CreateNetworks["Create Networks:<br/>online + target<br/>policy + value"]
    CreateNetworks --> InitBuffer["Initialize ReplayBuffer<br/>and Strategies"]
    
    InitBuffer --> EpisodeLoop{Episode Loop}
    
    EpisodeLoop -->|episode < max| ResetEnv["Reset Environment"]
    ResetEnv --> StepLoop{Step Loop}
    
    StepLoop -->|not done| InteractionStep["interaction_step<br/>Select action with noise<br/>Execute in environment<br/>Store experience"]
    InteractionStep --> CheckWarmup{Warmup<br/>Complete?}
    CheckWarmup -->|yes| OptimizeModel["optimize_model<br/>Sample batch<br/>Update networks"]
    CheckWarmup -->|no| StepLoop
    OptimizeModel --> CheckUpdate{Update<br/>Target?}
    CheckUpdate -->|"every N steps"| SoftUpdate["update_networks<br/>Soft update targets"]
    CheckUpdate -->|no| StepLoop
    SoftUpdate --> StepLoop
    
    StepLoop -->|done| Evaluate["Evaluate Policy<br/>Greedy strategy"]
    Evaluate --> SaveCheckpoint["Save Checkpoint"]
    SaveCheckpoint --> CheckGoal{Goal<br/>Reached?}
    CheckGoal -->|no| EpisodeLoop
    CheckGoal -->|yes| FinalEval["Final Evaluation"]
    EpisodeLoop -->|max reached| FinalEval
    FinalEval --> End[Return Results]
    
    style InteractionStep fill:#f9f9f9
    style OptimizeModel fill:#e8e8e8
```

**Key phases**:

1. **Warmup**: Collect `n_warmup_batches × batch_size` experiences with maximum exploration before training [notebooks/chapter_12/chapter-12.ipynb:597-600]()

2. **Interaction**: Execute action with exploration noise, handle truncation vs. failure termination [notebooks/chapter_12/chapter-12.ipynb:596-609]()

3. **Optimization**: Sample batch, optimize both networks every step [notebooks/chapter_12/chapter-12.ipynb:571-594]()

4. **Target updates**: Soft update target networks every `update_target_every_steps` [notebooks/chapter_12/chapter-12.ipynb:611-625]()

5. **Evaluation**: Periodic greedy evaluation for monitoring progress

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:627-onwards]()

---

## TD3 Improvements

TD3 (Twin Delayed DDPG) addresses overestimation bias and instability in DDPG through three key modifications:

```mermaid
graph TB
    subgraph "TD3 Enhancements"
        Twin["Twin Critic Networks<br/>Q1(s,a) and Q2(s,a)<br/>Take minimum for targets"]
        Delayed["Delayed Policy Updates<br/>Update actor every d steps<br/>Update critics every step"]
        TargetNoise["Target Policy Smoothing<br/>Add noise to target actions<br/>Clip to bounds"]
    end
    
    subgraph "Problem Addressed"
        Twin --> P1["Overestimation Bias<br/>Critic overestimates<br/>Q-values"]
        Delayed --> P2["High Variance<br/>Frequent policy updates<br/>destabilize learning"]
        TargetNoise --> P3["Exploiting Errors<br/>Policy exploits<br/>critic mistakes"]
    end
    
    style Twin fill:#f9f9f9
    style Delayed fill:#f9f9f9
    style TargetNoise fill:#f9f9f9
```

### 1. Clipped Double Q-Learning

Use two critic networks and take the minimum Q-value for computing targets:

$$y = r + \gamma \min_{i=1,2} Q'_i(s', a')$$

This reduces overestimation by being conservative with value estimates.

### 2. Delayed Policy Updates

Update the actor and target networks less frequently than the critic (e.g., every 2-3 critic updates):
- Reduces error propagation from critic to actor
- Allows critic to stabilize before policy changes

### 3. Target Policy Smoothing

Add noise to target actions to make learning more robust to critic errors:

$$a' = \pi'(s') + \epsilon, \quad \epsilon \sim \text{clip}(\mathcal{N}(0, \sigma), -c, c)$$

This smooths the Q-function, making it harder for the policy to exploit narrow peaks.

**Sources**: Based on TD3 algorithm improvements (implementation details would be in truncated portion of [notebooks/chapter_12/chapter-12.ipynb]())

---

## Implementation Patterns

### Environment Compatibility

Both DDPG and TD3 work with continuous control environments through PyBullet integration:

- **PyBullet environments**: Imported via `import pybullet_envs` [notebooks/chapter_12/chapter-12.ipynb:79]()
- **Rendering wrapper**: `RenderUint8` converts render output to uint8 format [notebooks/chapter_12/chapter-12.ipynb:284-292]()

### GPU Acceleration

Networks automatically use GPU when available:
```python
device = "cuda:0" if torch.cuda.is_available() else "cpu"
self.device = torch.device(device)
```

### Truncation vs. Failure

The `interaction_step` method distinguishes between episode truncation (time limit) and true failure:

```python
is_truncated = 'TimeLimit.truncated' in info and info['TimeLimit.truncated']
is_failure = is_terminal and not is_truncated
```

This ensures the agent only learns to avoid true failures, not time limits [notebooks/chapter_12/chapter-12.ipynb:602-604]().

### Checkpoint Management

Similar to other agents, DDPG/TD3 provide:
- `save_checkpoint`: Save model weights [notebooks/chapter_12/chapter-12.ipynb:606-609]()
- `get_cleaned_checkpoints`: Keep subset of checkpoints
- `demo_last`: Visualize final policy
- `demo_progression`: Show learning progression

For details on these common patterns, see [7.2](#7.2).

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:284-292](), [notebooks/chapter_12/chapter-12.ipynb:596-609](), [notebooks/chapter_12/chapter-12.ipynb:326-330]()

---

