<!-- source: DeepWiki mcp.deepwiki.com · repo mimoralea/gdrl · extra page Actor-Critic Methods (Chapter 11) · fetched 2026-11-13 -->

# Actor-Critic Methods (Chapter 11)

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

This page documents the actor-critic methods implemented in Chapter 11 of the repository, specifically covering:

- **A3C (Asynchronous Advantage Actor-Critic)**: Parallel actor-learners that asynchronously update a shared model
- **GAE (Generalized Advantage Estimation)**: A technique for computing advantages with bias-variance tradeoff control
- **A2C (Synchronous Advantage Actor-Critic)**: A synchronous variant of A3C with coordinated updates

For pure policy gradient methods (REINFORCE and VPG), see [4.2.1](#4.2.1). For advanced actor-critic methods (DDPG, TD3, SAC, PPO), see [4.2.3](#4.2.3) and [4.2.4](#4.2.4).

**Sources**: [README.md:125-133](), [notebooks/chapter_11/chapter-11.ipynb:1-10]()

---

## Actor-Critic Architecture Overview

Actor-critic methods combine two components to learn optimal policies:

```mermaid
graph TB
    subgraph "Actor-Critic Architecture"
        State[("State s")]
        Actor["Actor Network<br/>(Policy π)"]
        Critic["Critic Network<br/>(Value Function V)"]
        Action[("Action a")]
        Reward[("Reward r")]
        NextState[("Next State s'")]
        
        State -->|"forward pass"| Actor
        State -->|"forward pass"| Critic
        Actor -->|"samples action"| Action
        Action -->|"env.step(a)"| Env["Environment"]
        Env -->|"returns"| Reward
        Env -->|"returns"| NextState
        
        Critic -->|"V(s)"| Advantage["Advantage Estimation<br/>A(s,a) = r + γV(s') - V(s)"]
        Reward --> Advantage
        NextState -->|"forward pass"| CriticNext["Critic Network"]
        CriticNext -->|"V(s')"| Advantage
        
        Advantage -->|"policy loss"| ActorUpdate["Actor Optimizer<br/>∇θ log π(a|s) A(s,a)"]
        Advantage -->|"value loss"| CriticUpdate["Critic Optimizer<br/>(V(s) - target)²"]
        
        ActorUpdate -->|"updates"| Actor
        CriticUpdate -->|"updates"| Critic
    end
    
    style Actor fill:#f9f9f9
    style Critic fill:#f9f9f9
    style Advantage fill:#f0f0f0
```

**Key Differences from Pure Policy Gradients:**

| Aspect | REINFORCE/VPG | Actor-Critic |
|--------|---------------|--------------|
| Return Estimation | Monte Carlo (full episode) | Bootstrapping (TD learning) |
| Variance | High | Lower |
| Bias | None | Some (from value approximation) |
| Update Frequency | End of episode | Every step |
| Sample Efficiency | Lower | Higher |

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:1-700](), [README.md:125-133]()

---

## Network Architecture Components

### FCDAP: Fully Connected Discrete Action Policy

The actor network for discrete action spaces uses stochastic policies with categorical distributions.

```mermaid
graph LR
    subgraph "FCDAP Network"
        Input["State Input<br/>(nS dims)"]
        InputLayer["nn.Linear<br/>(nS → hidden[0])"]
        Act1["activation_fc<br/>(ReLU)"]
        Hidden["Hidden Layers<br/>(hidden[i] → hidden[i+1])"]
        Output["nn.Linear<br/>(hidden[-1] → nA)"]
        
        Logits["Logits<br/>(action scores)"]
        Dist["Categorical<br/>Distribution"]
        Sample["Sample Action"]
        LogProb["Log Probability<br/>log π(a|s)"]
        Entropy["Entropy<br/>H(π)"]
        
        Input --> InputLayer
        InputLayer --> Act1
        Act1 --> Hidden
        Hidden --> Output
        Output --> Logits
        Logits --> Dist
        Dist --> Sample
        Dist --> LogProb
        Dist --> Entropy
    end
    
    style FCDAP fill:#f9f9f9
```

**Implementation Details:**

The `FCDAP` class ([notebooks/chapter_11/chapter-11.ipynb:342-391]()) provides:

- **`forward(state)`**: Returns logits for action probabilities
- **`full_pass(state)`**: Returns `(action, is_exploratory, log_prob, entropy)`
  - Samples action from categorical distribution
  - Computes log probability for gradient calculation
  - Computes entropy for exploration bonus
- **`select_action(state)`**: Samples action for evaluation
- **`select_greedy_action(state)`**: Returns argmax action

**Key Parameters:**
- `input_dim`: State space dimensionality
- `output_dim`: Number of discrete actions
- `hidden_dims=(32, 32)`: Hidden layer sizes
- `activation_fc=F.relu`: Activation function

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:342-391]()

---

## A3C: Asynchronous Advantage Actor-Critic

A3C uses multiple parallel workers that asynchronously interact with separate environment instances and update a shared model.

### Architecture

```mermaid
graph TB
    subgraph "Shared Model"
        SharedActor["Shared Actor<br/>Parameters θ"]
        SharedCritic["Shared Critic<br/>Parameters w"]
    end
    
    subgraph "Worker 1"
        W1Actor["Local Actor Copy<br/>θ₁"]
        W1Critic["Local Critic Copy<br/>w₁"]
        W1Env["Environment 1"]
        W1Grad["Compute Gradients<br/>∇θ₁, ∇w₁"]
    end
    
    subgraph "Worker 2"
        W2Actor["Local Actor Copy<br/>θ₂"]
        W2Critic["Local Critic Copy<br/>w₂"]
        W2Env["Environment 2"]
        W2Grad["Compute Gradients<br/>∇θ₂, ∇w₂"]
    end
    
    subgraph "Worker N"
        WNActor["Local Actor Copy<br/>θₙ"]
        WNCritic["Local Critic Copy<br/>wₙ"]
        WNEnv["Environment N"]
        WNGrad["Compute Gradients<br/>∇θₙ, ∇wₙ"]
    end
    
    SharedActor -.->|"copy parameters"| W1Actor
    SharedActor -.->|"copy parameters"| W2Actor
    SharedActor -.->|"copy parameters"| WNActor
    
    SharedCritic -.->|"copy parameters"| W1Critic
    SharedCritic -.->|"copy parameters"| W2Critic
    SharedCritic -.->|"copy parameters"| WNCritic
    
    W1Grad -->|"async update"| SharedActor
    W1Grad -->|"async update"| SharedCritic
    W2Grad -->|"async update"| SharedActor
    W2Grad -->|"async update"| SharedCritic
    WNGrad -->|"async update"| SharedActor
    WNGrad -->|"async update"| SharedCritic
    
    W1Actor --> W1Env
    W2Actor --> W2Env
    WNActor --> WNEnv
```

### Training Process

```mermaid
sequenceDiagram
    participant Worker as Worker Thread
    participant LocalModel as Local Model Copy
    participant SharedModel as Shared Model
    participant Env as Environment
    
    Worker->>SharedModel: Copy parameters (θ, w)
    SharedModel-->>LocalModel: θ, w
    
    loop For t_max steps or until terminal
        Worker->>LocalModel: Get action a = π(s; θ)
        Worker->>Env: Execute action a
        Env-->>Worker: Observe (s', r, done)
        Worker->>Worker: Store (s, a, r)
    end
    
    Worker->>Worker: Compute n-step returns<br/>R = Σ γⁱr_i + γⁿV(s')
    Worker->>Worker: Compute advantages<br/>A = R - V(s)
    Worker->>Worker: Compute gradients<br/>∇θ, ∇w
    
    Worker->>SharedModel: Async update with gradients
    SharedModel-->>Worker: Updated parameters
```

### Key Features

| Feature | Description |
|---------|-------------|
| **Parallelization** | Multiple workers explore simultaneously with different random seeds |
| **Async Updates** | Workers update shared model without waiting for synchronization |
| **Local Rollouts** | Each worker collects `t_max` steps before updating |
| **Advantage Estimation** | Uses n-step TD advantage: `A(s,a) = Σγⁱr_i + γⁿV(s') - V(s)` |
| **Entropy Bonus** | Adds entropy term to policy loss for exploration |

**Sources**: [README.md:131](), [notebooks/chapter_11/chapter-11.ipynb:1-700]()

---

## Generalized Advantage Estimation (GAE)

GAE provides a method to estimate advantages with explicit bias-variance tradeoff control via parameter λ.

### GAE Formula

The GAE advantage estimator combines multiple n-step advantages:

```
A^GAE(λ)(s_t, a_t) = Σ(γλ)ⁱ δ_{t+i}
```

where TD errors are:
```
δ_t = r_t + γV(s_{t+1}) - V(s_t)
```

### Bias-Variance Tradeoff

```mermaid
graph LR
    subgraph "GAE Parameter λ"
        Lambda0["λ = 0<br/>1-step TD<br/>Low variance, High bias"]
        LambdaMid["λ ∈ (0,1)<br/>GAE<br/>Balanced"]
        Lambda1["λ = 1<br/>Monte Carlo<br/>High variance, Low bias"]
    end
    
    Lambda0 -.->|"increasing λ"| LambdaMid
    LambdaMid -.->|"increasing λ"| Lambda1
```

### Implementation Pattern

```mermaid
graph TB
    Rollout["Collect Episode<br/>Trajectory"]
    ComputeDeltas["Compute TD Errors<br/>δ_t = r_t + γV(s_{t+1}) - V(s_t)"]
    ComputeGAE["Compute GAE<br/>A_t = Σ(γλ)ⁱ δ_{t+i}"]
    ComputeReturns["Compute Returns<br/>R_t = A_t + V(s_t)"]
    
    PolicyLoss["Policy Loss<br/>-Σ log π(a_t|s_t) A_t"]
    ValueLoss["Value Loss<br/>Σ (V(s_t) - R_t)²"]
    
    Rollout --> ComputeDeltas
    ComputeDeltas --> ComputeGAE
    ComputeGAE --> ComputeReturns
    
    ComputeGAE --> PolicyLoss
    ComputeReturns --> ValueLoss
    
    PolicyLoss --> Update["Update Actor"]
    ValueLoss --> Update2["Update Critic"]
```

**Key Parameters:**

| Parameter | Typical Value | Effect |
|-----------|---------------|--------|
| `gamma (γ)` | 0.99 | Discount factor for future rewards |
| `lambda (λ)` | 0.95 | GAE parameter controlling bias-variance |
| Higher λ | → 1.0 | Lower bias, higher variance |
| Lower λ | → 0.0 | Higher bias, lower variance |

**Sources**: [README.md:132](), [notebooks/chapter_11/chapter-11.ipynb:1-700]()

---

## A2C: Synchronous Advantage Actor-Critic

A2C is a synchronous variant of A3C that coordinates worker updates to stabilize training.

### Architecture Comparison

```mermaid
graph TB
    subgraph "A3C - Asynchronous"
        A3C_Workers["Multiple Workers<br/>async updates"]
        A3C_Shared["Shared Model"]
        A3C_Workers -->|"independent timing"| A3C_Shared
    end
    
    subgraph "A2C - Synchronous"
        A2C_Workers["Multiple Workers<br/>parallel rollouts"]
        A2C_Wait["Synchronization<br/>Barrier"]
        A2C_Batch["Batch Gradients"]
        A2C_Shared["Shared Model"]
        
        A2C_Workers -->|"wait for all"| A2C_Wait
        A2C_Wait --> A2C_Batch
        A2C_Batch -->|"single update"| A2C_Shared
    end
    
    style A3C_Workers fill:#f9f9f9
    style A2C_Workers fill:#f9f9f9
```

### Training Loop Structure

```mermaid
graph TB
    Init["Initialize Shared Model<br/>and N Workers"]
    
    subgraph "Parallel Rollout Phase"
        W1["Worker 1<br/>Collect k steps"]
        W2["Worker 2<br/>Collect k steps"]
        WN["Worker N<br/>Collect k steps"]
    end
    
    Sync["Synchronization Barrier<br/>Wait for all workers"]
    
    subgraph "Update Phase"
        Concat["Concatenate All<br/>Worker Experiences"]
        CompAdv["Compute Advantages<br/>using GAE or n-step"]
        CompGrad["Compute Gradients<br/>from all experiences"]
        ApplyGrad["Apply Single<br/>Gradient Update"]
    end
    
    Init --> W1
    Init --> W2
    Init --> WN
    
    W1 --> Sync
    W2 --> Sync
    WN --> Sync
    
    Sync --> Concat
    Concat --> CompAdv
    CompAdv --> CompGrad
    CompGrad --> ApplyGrad
    
    ApplyGrad -.->|"next iteration"| W1
    ApplyGrad -.->|"next iteration"| W2
    ApplyGrad -.->|"next iteration"| WN
```

### Key Differences from A3C

| Aspect | A3C | A2C |
|--------|-----|-----|
| **Updates** | Asynchronous, independent | Synchronous, coordinated |
| **Gradient Application** | Multiple small updates | Single batched update |
| **Stability** | Can have stale gradients | More stable, consistent |
| **Throughput** | Higher (no waiting) | Lower (synchronization overhead) |
| **GPU Utilization** | Lower (async nature) | Higher (batched operations) |
| **Reproducibility** | Harder (race conditions) | Easier (deterministic) |

**Sources**: [README.md:133](), [notebooks/chapter_11/chapter-11.ipynb:1-700]()

---

## Common Training Components

### Environment Wrappers

The chapter uses custom reward shaping wrappers for CartPole:

#### DiscountedCartPole

```mermaid
graph LR
    Original["CartPole-v1<br/>r = +1 per step"]
    Wrapper["DiscountedCartPole"]
    Modified["r = -1 if pole fell<br/>r = 0 otherwise"]
    
    Original --> Wrapper
    Wrapper --> Modified
```

Modifies rewards to: `r = -1` when pole falls, `r = 0` otherwise. This encourages longer episodes through negative rewards for failure.

**Implementation**: [notebooks/chapter_11/chapter-11.ipynb:287-301]()

#### MCCartPole

```mermaid
graph LR
    Original["CartPole-v1<br/>r = +1 per step"]
    Wrapper["MCCartPole"]
    Modified["r = 0 if pole fell<br/>r = max_steps if success"]
    
    Original --> Wrapper
    Wrapper --> Modified
```

Provides sparse rewards: `r = 0` if episode ends in failure, `r = max_episode_steps` if successful. Suitable for Monte Carlo learning.

**Implementation**: [notebooks/chapter_11/chapter-11.ipynb:309-327]()

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:278-327]()

---

## Loss Functions and Optimization

### Policy Loss (Actor)

The actor is optimized using the policy gradient with advantage weighting:

```
L_policy = -E[log π(a|s; θ) * A(s,a) + β * H(π)]
```

Where:
- `log π(a|s; θ)`: Log probability of selected action
- `A(s,a)`: Advantage estimate (from GAE or n-step)
- `H(π)`: Entropy of policy (for exploration)
- `β`: Entropy coefficient (typically 0.01)

### Value Loss (Critic)

The critic is trained using mean squared error:

```
L_value = E[(V(s; w) - R)²]
```

Where:
- `V(s; w)`: Predicted state value
- `R`: Target return (from n-step or GAE)

### Code Mapping

```mermaid
graph TB
    subgraph "Training Step Components"
        InteractionStep["interaction_step(state, env)"]
        OptimizeModel["optimize_model()"]
        Evaluate["evaluate(policy_model, env)"]
        SaveCheckpoint["save_checkpoint(episode, model)"]
    end
    
    subgraph "Model Components"
        FullPass["policy_model.full_pass(state)"]
        Forward["value_model.forward(state)"]
    end
    
    subgraph "Loss Computation"
        PolicyLoss["policy_loss = -(discounts * returns * logpas).mean()"]
        ValueLoss["value_loss = (V(s) - target)²"]
    end
    
    InteractionStep -->|"collect experience"| OptimizeModel
    OptimizeModel -->|"uses"| FullPass
    OptimizeModel -->|"computes"| PolicyLoss
    OptimizeModel -->|"computes"| ValueLoss
    
    PolicyLoss -->|"backward()"| PolicyOptim["policy_optimizer.step()"]
    ValueLoss -->|"backward()"| ValueOptim["value_optimizer.step()"]
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:399-609]()

---

## Training Loop Pattern

The base training pattern used across actor-critic methods:

```mermaid
graph TB
    Start["Initialize Environment<br/>Models, Optimizers"]
    
    subgraph "Episode Loop"
        Reset["env.reset()"]
        
        subgraph "Step Loop"
            GetAction["Get action from policy<br/>a, log_p, entropy = policy.full_pass(s)"]
            EnvStep["Execute: s', r, done = env.step(a)"]
            Store["Store experience<br/>(s, a, r, log_p)"]
            CheckDone{"Terminal<br/>state?"}
        end
        
        Optimize["optimize_model()<br/>Compute advantages<br/>Update actor & critic"]
        EvalStep["evaluate(policy_model, env)"]
        SaveCkpt["save_checkpoint(model)"]
    end
    
    CheckGoal{"Reached<br/>goal?"}
    
    Start --> Reset
    Reset --> GetAction
    GetAction --> EnvStep
    EnvStep --> Store
    Store --> CheckDone
    CheckDone -->|"No"| GetAction
    CheckDone -->|"Yes"| Optimize
    Optimize --> EvalStep
    EvalStep --> SaveCkpt
    SaveCkpt --> CheckGoal
    CheckGoal -->|"No"| Reset
    CheckGoal -->|"Yes"| End["Training Complete"]
```

### Key Training Loop Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `train()` | Main training loop coordinator | [notebooks/chapter_11/chapter-11.ipynb:432-538]() |
| `interaction_step()` | Single environment step with action selection | [notebooks/chapter_11/chapter-11.ipynb:419-430]() |
| `optimize_model()` | Compute gradients and update networks | [notebooks/chapter_11/chapter-11.ipynb:405-417]() |
| `evaluate()` | Evaluate policy without exploration | [notebooks/chapter_11/chapter-11.ipynb:540-553]() |
| `save_checkpoint()` | Persist model weights | [notebooks/chapter_11/chapter-11.ipynb:606-608]() |

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:399-609]()

---

## Hyperparameters and Configuration

### Typical Settings for CartPole-v1

```python
environment_settings = {
    'env_name': 'CartPole-v1',
    'gamma': 1.00,                    # Discount factor
    'max_minutes': 10,                # Training time limit
    'max_episodes': 10000,            # Episode limit
    'goal_mean_100_reward': 475       # Success threshold
}

# Actor network
policy_model_fn = lambda nS, nA: FCDAP(nS, nA, hidden_dims=(128, 64))
policy_optimizer_lr = 0.0005

# For A3C/A2C
n_workers = 4                         # Number of parallel workers
t_max = 5                             # Steps per worker rollout
lambda_gae = 0.95                     # GAE lambda parameter
entropy_coef = 0.01                   # Entropy bonus weight
```

### Performance Metrics Tracked

| Metric | Description | Variable Name |
|--------|-------------|---------------|
| Episode Reward | Total reward per episode | `episode_reward` |
| Episode Timesteps | Steps taken in episode | `episode_timestep` |
| Evaluation Score | Mean reward over evaluation episodes | `evaluation_scores` |
| Exploration Ratio | Proportion of exploratory actions | `episode_exploration` |
| Training Time | Cumulative training seconds | `training_time` |

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:668-698](), [README.md:125-133]()

---

## Utility Functions

### Environment Factory

```mermaid
graph LR
    GetMakeEnv["get_make_env_fn(**kargs)"]
    MakeEnv["make_env_fn()"]
    
    GymMake["gym.make(env_name)"]
    Seed["env.seed(seed)"]
    Wrappers["Apply inner/outer wrappers"]
    Monitor["gym.wrappers.Monitor<br/>for video recording"]
    
    GetMakeEnv -->|"returns"| MakeEnv
    MakeEnv --> GymMake
    GymMake --> Seed
    Seed --> Wrappers
    Wrappers --> Monitor
    Monitor --> FinalEnv["Configured Environment"]
```

The `get_make_env_fn` factory function ([notebooks/chapter_11/chapter-11.ipynb:154-181]()) creates environment constructors with:
- Seed control for reproducibility
- Render mode configuration
- Video recording setup
- Wrapper chains (inner and outer)
- Monitor integration for tracking

### Visualization Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `get_videos_html()` | Generate HTML video player embeds | [notebooks/chapter_11/chapter-11.ipynb:189-213]() |
| `get_gif_html()` | Convert videos to GIFs and embed | [notebooks/chapter_11/chapter-11.ipynb:221-272]() |
| `demo_last()` | Show final trained agent performance | [notebooks/chapter_11/chapter-11.ipynb:575-588]() |
| `demo_progression()` | Show agent improvement over training | [notebooks/chapter_11/chapter-11.ipynb:590-604]() |

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:154-272](), [notebooks/chapter_11/chapter-11.ipynb:575-604]()

---

## Code Organization Summary

### Main Classes and Their Roles

```mermaid
graph TB
    subgraph "Network Architectures"
        FCDAP["FCDAP<br/>Discrete Action Policy<br/>for Actor"]
        FCQV["FCQV<br/>State-Action Value<br/>for Critic"]
    end
    
    subgraph "Algorithm Implementations"
        REINFORCE["REINFORCE<br/>Pure Policy Gradient"]
        VPG["VPG<br/>Policy Gradient + Baseline"]
        A3C["A3C<br/>Async Actor-Critic"]
        A2C["A2C<br/>Sync Actor-Critic"]
    end
    
    subgraph "Environment Wrappers"
        DiscountedCP["DiscountedCartPole<br/>Negative rewards"]
        MCCP["MCCartPole<br/>Sparse rewards"]
    end
    
    subgraph "Utilities"
        MakeEnv["get_make_env_fn<br/>Environment factory"]
        Visualize["get_gif_html<br/>Visualization"]
    end
    
    FCDAP -.->|"used by"| REINFORCE
    FCDAP -.->|"used by"| VPG
    FCDAP -.->|"actor in"| A3C
    FCDAP -.->|"actor in"| A2C
    
    FCQV -.->|"critic in"| A3C
    FCQV -.->|"critic in"| A2C
    
    DiscountedCP -.->|"shapes rewards"| A3C
    MCCP -.->|"shapes rewards"| REINFORCE
```

### File Structure

```
notebooks/chapter_11/
├── chapter-11.ipynb           # Main implementation notebook
│   ├── Environment setup      # Lines 1-107
│   ├── Plotting config       # Lines 109-146
│   ├── Utility functions     # Lines 154-272
│   ├── Cart Pole wrappers    # Lines 278-327
│   ├── FCDAP network         # Lines 342-391
│   ├── REINFORCE class       # Lines 399-609
│   ├── VPG implementation    # (Further in notebook)
│   ├── A3C implementation    # (Further in notebook)
│   ├── GAE implementation    # (Further in notebook)
│   └── A2C implementation    # (Further in notebook)
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:1-700](), [README.md:125-133]()

---

