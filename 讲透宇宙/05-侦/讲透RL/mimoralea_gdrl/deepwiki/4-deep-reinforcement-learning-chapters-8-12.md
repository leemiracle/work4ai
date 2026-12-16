<!-- source: DeepWiki mcp.deepwiki.com · repo mimoralea/gdrl · page 4 Deep Reinforcement Learning (Chapters 8-12) · fetched 2026-11-13 -->

# Deep Reinforcement Learning (Chapters 8-12)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [notebooks/chapter_08/chapter-08.ipynb](notebooks/chapter_08/chapter-08.ipynb)
- [notebooks/chapter_09/chapter-09.ipynb](notebooks/chapter_09/chapter-09.ipynb)
- [notebooks/chapter_10/chapter-10.ipynb](notebooks/chapter_10/chapter-10.ipynb)
- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



## Purpose and Scope

This section documents the deep reinforcement learning implementations in Chapters 8-12, which use neural networks for function approximation to solve RL problems with large or continuous state spaces. The material covers value-based methods (DQN family), policy gradient methods (REINFORCE, VPG), and advanced actor-critic algorithms (A3C, A2C, DDPG, TD3, SAC, PPO).

For tabular RL methods without function approximation, see [Classical Reinforcement Learning (Chapters 2-7)](#3). For environment setup and dependencies, see [Environment Setup](#2). For results management and analysis, see [Results and Data Management](#5).

---

## Overview: Deep RL Architecture and Workflow

Deep RL agents in this codebase follow a consistent architectural pattern that separates concerns between neural network models, exploration strategies, experience storage, and training orchestration. The following diagram illustrates the core components and their relationships.

```mermaid
graph TB
    subgraph "Agent Classes"
        NFQ["NFQ<br/>(Chapter 8)"]
        DQN["DQN<br/>(Chapter 9)"]
        DDQN["DDQN<br/>(Chapter 9)"]
        DuelingDDQN["DuelingDDQN<br/>(Chapter 10)"]
        REINFORCE["REINFORCE<br/>(Chapter 11)"]
        VPG["VPG<br/>(Chapter 11)"]
        A3C["A3C<br/>(Chapter 11)"]
        DDPG["DDPG<br/>(Chapter 12)"]
        TD3["TD3<br/>(Chapter 12)"]
        SAC["SAC<br/>(Chapter 12)"]
        PPO["PPO<br/>(Chapter 12)"]
    end
    
    subgraph "Neural Network Models"
        FCQ["FCQ<br/>Fully Connected Q-Network"]
        FCDuelingQ["FCDuelingQ<br/>Dueling Architecture"]
        FCDAP["FCDAP<br/>Discrete Action Policy"]
        FCDP["FCDP<br/>Deterministic Policy"]
        FCQV["FCQV<br/>Q-Value Critic"]
    end
    
    subgraph "Exploration Strategies"
        Greedy["GreedyStrategy"]
        EGreedy["EGreedyStrategy"]
        EGreedyLinear["EGreedyLinearStrategy"]
        EGreedyExp["EGreedyExpStrategy"]
        SoftMax["SoftMaxStrategy"]
        NormalNoise["NormalNoiseStrategy"]
    end
    
    subgraph "Experience Storage"
        ReplayBuffer["ReplayBuffer<br/>uniform sampling"]
        PER["PrioritizedReplayBuffer<br/>importance sampling"]
    end
    
    NFQ --> FCQ
    NFQ -.-> EGreedy
    
    DQN --> FCQ
    DQN --> ReplayBuffer
    DQN -.-> EGreedyLinear
    DQN -.-> EGreedyExp
    
    DDQN --> FCQ
    DDQN --> ReplayBuffer
    
    DuelingDDQN --> FCDuelingQ
    DuelingDDQN --> PER
    
    REINFORCE --> FCDAP
    VPG --> FCDAP
    A3C --> FCDAP
    
    DDPG --> FCDP
    DDPG --> FCQV
    DDPG --> ReplayBuffer
    DDPG -.-> NormalNoise
    
    TD3 --> FCDP
    TD3 --> FCQV
    
    SAC --> FCDP
    SAC --> FCQV
    
    PPO --> FCDAP
    
    style NFQ fill:#f9f9f9
    style DQN fill:#f9f9f9
    style DDQN fill:#f9f9f9
    style REINFORCE fill:#f9f9f9
    style DDPG fill:#f9f9f9
```

**Sources:** [README.md:108-141](), [notebooks/chapter_08/chapter-08.ipynb:305-609](), [notebooks/chapter_09/chapter-09.ipynb:282-334](), [notebooks/chapter_11/chapter-11.ipynb:342-609](), [notebooks/chapter_12/chapter-12.ipynb:307-428]()

---

## Training Loop and Interaction Flow

All deep RL agents share a common training loop structure that orchestrates environment interaction, experience collection, model optimization, and periodic evaluation. The following diagram shows the standard execution flow.

```mermaid
graph LR
    subgraph "Initialization"
        InitEnv["env = make_env_fn()"]
        InitModel["online_model = value_model_fn(nS, nA)"]
        InitOptimizer["optimizer = optimizer_fn(model, lr)"]
        InitStrategy["strategy = strategy_fn()"]
        InitBuffer["buffer = ReplayBuffer() (if used)"]
    end
    
    subgraph "Episode Loop"
        Reset["state = env.reset()"]
        InteractionStep["interaction_step(state, env)"]
        StoreExp["buffer.store() or experiences.append()"]
        OptimizeModel["optimize_model(experiences)"]
        CheckTerminal{"is_terminal?"}
    end
    
    subgraph "interaction_step Details"
        SelectAction["action = strategy.select_action(model, state)"]
        EnvStep["new_state, reward, done, info = env.step(action)"]
        TrackMetrics["episode_reward += reward<br/>episode_timestep += 1"]
    end
    
    subgraph "optimize_model Details"
        LoadBatch["states, actions, rewards, next_states, dones = experiences"]
        ComputeTargets["target_q = rewards + gamma * max_q(next_states)"]
        ComputeLoss["loss = (q_values - target_q)^2"]
        Backward["loss.backward()"]
        OptimizerStep["optimizer.step()"]
    end
    
    subgraph "Evaluation & Checkpointing"
        Evaluate["evaluate(model, eval_env, n_episodes)"]
        SaveCheckpoint["save_checkpoint(episode, model)"]
        CheckGoal{"reached goal?"}
    end
    
    InitEnv --> InitModel --> InitOptimizer --> InitStrategy --> InitBuffer
    InitBuffer --> Reset
    Reset --> InteractionStep
    InteractionStep --> SelectAction
    SelectAction --> EnvStep
    EnvStep --> TrackMetrics
    TrackMetrics --> StoreExp
    StoreExp --> CheckTerminal
    CheckTerminal -->|No| InteractionStep
    CheckTerminal -->|Yes| OptimizeModel
    OptimizeModel --> Evaluate
    Evaluate --> SaveCheckpoint
    SaveCheckpoint --> CheckGoal
    CheckGoal -->|No| Reset
    CheckGoal -->|Yes| End["Training Complete"]
    
    style InteractionStep fill:#f0f0f0
    style OptimizeModel fill:#f0f0f0
    style Evaluate fill:#f0f0f0
```

**Sources:** [notebooks/chapter_08/chapter-08.ipynb:449-502](), [notebooks/chapter_09/chapter-09.ipynb:39-116](), [notebooks/chapter_11/chapter-11.ipynb:432-538]()

---

## Value-Based Deep RL (Chapters 8-10)

Value-based deep RL methods use neural networks to approximate Q-value functions. This section covers NFQ (Chapter 8), DQN and Double DQN (Chapter 9), and improvements including Dueling DQN and Prioritized Experience Replay (Chapter 10).

### Neural Network Architectures for Value Functions

#### FCQ: Fully Connected Q-Network

The `FCQ` class implements a standard fully connected neural network for approximating action-value functions Q(s, a). It outputs Q-values for all actions given a state.

| Component | Description |
|-----------|-------------|
| **Input** | State vector of dimension `input_dim` |
| **Hidden Layers** | Configurable fully connected layers with ReLU activation |
| **Output** | Q-values for each action (dimension `output_dim`) |
| **Device Management** | Automatically uses GPU if available (`cuda:0`) |

```python
# Architecture: state -> fc1 -> relu -> fc2 -> relu -> ... -> output
# Example: (4,) -> 32 -> 32 -> 2 for CartPole
```

**Key Methods:**
- `forward(state)`: Computes Q-values for all actions
- `_format(state)`: Converts numpy arrays to PyTorch tensors on correct device
- `load(experiences)`: Batch loads replay buffer experiences to device

**Sources:** [notebooks/chapter_08/chapter-08.ipynb:305-356](), [notebooks/chapter_09/chapter-09.ipynb:282-334](), [notebooks/chapter_10/chapter-10.ipynb:283-335]()

#### FCDuelingQ: Dueling Network Architecture

`FCDuelingQ` implements the Dueling DQN architecture, which decomposes Q-values into state value V(s) and advantage function A(s,a): Q(s,a) = V(s) + (A(s,a) - mean(A(s,·))).

```mermaid
graph LR
    Input["State<br/>input_dim"] --> SharedLayers["Shared FC Layers<br/>hidden_dims[0:split]"]
    SharedLayers --> ValueStream["Value Stream<br/>hidden_dims[split:]"]
    SharedLayers --> AdvantageStream["Advantage Stream<br/>hidden_dims[split:]"]
    ValueStream --> ValueOutput["V(s)<br/>output: 1"]
    AdvantageStream --> AdvantageOutput["A(s,a)<br/>output: nA"]
    ValueOutput --> Combine["Q(s,a) = V(s) + A(s,a) - mean(A)"]
    AdvantageOutput --> Combine
    Combine --> QValues["Q-values<br/>output_dim"]
    
    style Combine fill:#f0f0f0
```

The advantage of this architecture is that it can learn which states are valuable independent of the action, improving learning efficiency when many actions have similar values.

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:1-100]() (implementation details in cells after line 335)

### DQN: Deep Q-Networks

The `DQN` class implements the foundational Deep Q-Network algorithm with experience replay and a separate target network for stable learning.

#### Core Components

```mermaid
graph TB
    subgraph "DQN Architecture"
        OnlineModel["online_model<br/>FCQ(nS, nA)"]
        TargetModel["target_model<br/>FCQ(nS, nA)"]
        Buffer["replay_buffer<br/>ReplayBuffer(max_size, batch_size)"]
        Strategy["training_strategy<br/>EGreedyExpStrategy"]
    end
    
    subgraph "Training Cycle"
        Sample["sample from buffer"]
        ComputeTarget["target_q = r + gamma * target_model.max(s')"]
        ComputeQ["q = online_model(s)[a]"]
        Loss["loss = MSE(q, target_q)"]
        Update["optimizer.step()"]
        SyncTarget["update_network(target_model, online_model, tau)"]
    end
    
    OnlineModel --> ComputeQ
    TargetModel --> ComputeTarget
    Buffer --> Sample
    Sample --> ComputeTarget
    Sample --> ComputeQ
    ComputeQ --> Loss
    ComputeTarget --> Loss
    Loss --> Update
    Update --> OnlineModel
    OnlineModel -.->|periodically| SyncTarget
    SyncTarget -.-> TargetModel
    
    style Loss fill:#f0f0f0
    style SyncTarget fill:#f0f0f0
```

#### Key Methods

| Method | Purpose | Location |
|--------|---------|----------|
| `optimize_model()` | Samples batch, computes TD error, updates online network | Implementation in notebooks |
| `interaction_step(state, env)` | Selects action, executes in env, stores experience | Shared pattern across agents |
| `update_network(target, online, tau)` | Soft or hard update of target network | Parameter synchronization |
| `train()` | Main training loop with episode management | Standard training interface |

**Target Network Updates:**
- **Hard Update** (τ=1.0): `target_params = online_params` every N steps
- **Soft Update** (τ<1.0): `target_params = τ * online_params + (1-τ) * target_params` every step

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:1-50](), [README.md:113-118]()

### Double DQN: Addressing Overestimation Bias

`DDQN` improves upon DQN by decoupling action selection from action evaluation to reduce overestimation of Q-values. The key difference is in target computation:

**DQN:** `target = r + γ * max_a Q_target(s', a)`

**DDQN:** `target = r + γ * Q_target(s', argmax_a Q_online(s', a))`

The online network selects the action, but the target network evaluates it. This simple change significantly improves stability and performance.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:1-50](), [README.md:113-118]()

### Dueling DDQN and Prioritized Experience Replay

Chapter 10 introduces two major improvements: the Dueling architecture (covered above) and Prioritized Experience Replay (PER).

#### Prioritized Experience Replay

Instead of uniform sampling from the replay buffer, PER samples experiences based on their TD error magnitude, focusing learning on more "surprising" transitions.

**PrioritizedReplayBuffer Key Features:**
- **Priority Calculation:** `priority = |TD_error| + ε` where ε prevents zero priorities
- **Sampling:** Probability ∝ priority^α (α controls prioritization strength)
- **Importance Sampling Weights:** `weight = (N * P(i))^(-β)` corrects for bias
- **Priority Updates:** After each optimization, update priorities based on new TD errors

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| α (alpha) | 0.6 | Controls how much prioritization to use (0=uniform, 1=greedy) |
| β (beta) | 0.4→1.0 | Anneals from 0.4 to 1.0 to correct importance sampling bias |
| ε (epsilon) | 1e-5 | Small constant to ensure non-zero priorities |

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:1-100](), [README.md:119-124]()

### Action Selection Strategies

Deep RL agents use various exploration strategies during training. All strategies implement a `select_action(model, state)` method.

```mermaid
graph TB
    Strategy["Strategy Base"]
    
    Greedy["GreedyStrategy<br/>action = argmax Q(s,a)"]
    EGreedy["EGreedyStrategy<br/>epsilon-greedy with fixed ε"]
    EGreedyLinear["EGreedyLinearStrategy<br/>ε decays linearly"]
    EGreedyExp["EGreedyExpStrategy<br/>ε decays exponentially"]
    SoftMax["SoftMaxStrategy<br/>Boltzmann exploration"]
    NormalNoise["NormalNoiseStrategy<br/>Gaussian noise (continuous)"]
    
    Strategy -.-> Greedy
    Strategy -.-> EGreedy
    Strategy -.-> EGreedyLinear
    Strategy -.-> EGreedyExp
    Strategy -.-> SoftMax
    Strategy -.-> NormalNoise
    
    Greedy --> DiscreteActions["For Discrete Actions"]
    EGreedy --> DiscreteActions
    EGreedyLinear --> DiscreteActions
    EGreedyExp --> DiscreteActions
    SoftMax --> DiscreteActions
    NormalNoise --> ContinuousActions["For Continuous Actions"]
```

#### Strategy Implementations

**GreedyStrategy** [notebooks/chapter_09/chapter-09.ipynb:342-350]()
- Pure exploitation: always select best action
- Used during evaluation

**EGreedyStrategy** [notebooks/chapter_09/chapter-09.ipynb:358-375]()
- With probability ε: random action
- With probability 1-ε: best action
- Fixed epsilon throughout training

**EGreedyLinearStrategy** [notebooks/chapter_10/chapter-10.ipynb:384-413]()
- ε linearly decays: `ε = (init_ε - min_ε) * (1 - t/max_steps) + min_ε`
- Gradual shift from exploration to exploitation

**EGreedyExpStrategy** [notebooks/chapter_10/chapter-10.ipynb:421-450]()
- ε decays exponentially using pre-computed schedule
- Faster initial decay, slower later

**SoftMaxStrategy** [notebooks/chapter_10/chapter-10.ipynb:458-493]()
- Samples actions proportionally to `exp(Q(s,a) / temperature)`
- Temperature decays to anneal exploration

**NormalNoiseStrategy** [notebooks/chapter_12/chapter-12.ipynb:507-520]()
- For continuous actions: `action = μ(s) + N(0, σ²)`
- Used with deterministic policy gradients (DDPG, TD3)

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:342-375](), [notebooks/chapter_10/chapter-10.ipynb:384-493](), [notebooks/chapter_12/chapter-12.ipynb:507-520]()

### Replay Buffer Implementation

The `ReplayBuffer` class stores and samples experience tuples `(s, a, r, s', done)` for off-policy learning.

#### Structure and Usage

```mermaid
graph TB
    subgraph "ReplayBuffer Storage"
        SSMem["ss_mem: np.ndarray[max_size]<br/>stores states"]
        ASMem["as_mem: np.ndarray[max_size]<br/>stores actions"]
        RSMem["rs_mem: np.ndarray[max_size]<br/>stores rewards"]
        PSMem["ps_mem: np.ndarray[max_size]<br/>stores next_states"]
        DSMem["ds_mem: np.ndarray[max_size]<br/>stores dones"]
    end
    
    subgraph "Operations"
        Store["store(s, a, r, s', done)<br/>circular buffer overwrites"]
        Sample["sample(batch_size)<br/>uniform random sampling"]
        Len["__len__()<br/>returns current size"]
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
    
    Sample --> BatchExperiences["batch experiences<br/>returned as numpy arrays"]
```

**Key Features:**
- **Circular Buffer:** Oldest experiences overwritten when full
- **Random Sampling:** Breaks temporal correlations
- **Vectorized Returns:** Returns stacked numpy arrays for efficiency

**Initialization:**
```python
buffer = ReplayBuffer(max_size=100000, batch_size=64)
buffer.store((state, action, reward, next_state, done))
experiences = buffer.sample()  # Returns tuple of 5 numpy arrays
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:1-100]() (cells implementing ReplayBuffer), [notebooks/chapter_12/chapter-12.ipynb:436-480]()

---

## Policy-Based Deep RL (Chapters 11-12)

Policy-based methods directly parameterize and optimize the policy π(a|s) using neural networks, rather than learning Q-values. This section covers policy gradient methods (REINFORCE, VPG) and actor-critic algorithms (A3C, A2C, DDPG, TD3, SAC, PPO).

### Policy Network Architectures

#### FCDAP: Fully Connected Discrete Action Policy

`FCDAP` implements a stochastic policy for discrete action spaces, outputting logits that parameterize a categorical distribution.

```mermaid
graph LR
    State["State<br/>input_dim"] --> InputLayer["Linear(input_dim, hidden[0])"]
    InputLayer --> Activation1["ReLU"]
    Activation1 --> HiddenLayers["Hidden Layers<br/>with ReLU"]
    HiddenLayers --> OutputLayer["Linear(hidden[-1], nA)"]
    OutputLayer --> Logits["Logits<br/>unbounded real values"]
    Logits --> CategoricalDist["Categorical Distribution<br/>softmax(logits)"]
    CategoricalDist --> SampleAction["action ~ π(·|s)"]
    CategoricalDist --> LogProb["log π(a|s)"]
    CategoricalDist --> Entropy["H(π(·|s))"]
    
    style CategoricalDist fill:#f0f0f0
```

**Key Methods:**
- `forward(state)`: Returns logits for all actions
- `full_pass(state)`: Samples action and returns `(action, is_exploratory, log_prob, entropy)`
- `select_action(state)`: Samples action from policy
- `select_greedy_action(state)`: Returns argmax of policy

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:342-391]()

#### FCDP: Fully Connected Deterministic Policy

`FCDP` implements a deterministic policy μ(s) for continuous action spaces, used in DDPG and TD3. It outputs continuous actions directly.

**Architecture Details:**
- Output layer uses `tanh` activation
- Actions rescaled from [-1, 1] to environment bounds [env_min, env_max]
- Rescaling: `action = (tanh_output - nn_min) * (env_max - env_min) / (nn_max - nn_min) + env_min`

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:371-428]()

#### FCQV: Fully Connected Q-Value Critic

`FCQV` is a critic network for actor-critic methods, taking both state and action as input to output Q(s, a).

```mermaid
graph LR
    State["State<br/>input_dim"] --> InputLayer["Linear(input_dim, hidden[0])"]
    InputLayer --> Activation1["ReLU"]
    Action["Action<br/>output_dim"] --> Concatenate["Concatenate"]
    Activation1 --> Concatenate
    Concatenate --> Hidden["Hidden Layers"]
    Hidden --> Output["Linear(hidden[-1], 1)"]
    Output --> QValue["Q(s, a)"]
    
    style Concatenate fill:#f0f0f0
```

Action is concatenated after the first hidden layer, allowing the network to learn action-dependent features.

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:307-363]()

### REINFORCE: Monte Carlo Policy Gradient

`REINFORCE` is the fundamental policy gradient algorithm that uses complete episode returns to update the policy.

#### Algorithm Structure

```mermaid
graph TB
    subgraph "Episode Rollout"
        Init["Initialize episode"]
        SelectAction["action, log_prob ~ π(·|s)"]
        EnvStep["s', r, done = env.step(a)"]
        Store["store (s, a, r, log_prob)"]
        CheckDone{"done?"}
    end
    
    subgraph "Optimization"
        ComputeReturns["G_t = Σ γ^k * r_{t+k}<br/>for all t"]
        ComputeLoss["loss = -Σ G_t * log π(a_t|s_t)"]
        Backward["loss.backward()"]
        Update["optimizer.step()"]
    end
    
    Init --> SelectAction
    SelectAction --> EnvStep
    EnvStep --> Store
    Store --> CheckDone
    CheckDone -->|No| SelectAction
    CheckDone -->|Yes| ComputeReturns
    ComputeReturns --> ComputeLoss
    ComputeLoss --> Backward
    Backward --> Update
    
    style ComputeReturns fill:#f0f0f0
    style ComputeLoss fill:#f0f0f0
```

**Key Characteristics:**
- **Monte Carlo:** Uses complete episode returns (high variance, unbiased)
- **On-Policy:** Learns from actions sampled from current policy
- **No Critic:** Directly uses returns as "rewards-to-go"

**Implementation:** The `optimize_model()` method computes discounted returns and performs gradient ascent:

```python
# Compute discounted returns
discounts = np.logspace(0, T, num=T, base=gamma, endpoint=False)
returns = [np.sum(discounts[:T-t] * rewards[t:]) for t in range(T)]

# Policy gradient: -E[G_t * log π(a_t|s_t)]
policy_loss = -(discounts * returns * log_probs).mean()
```

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:399-609](), [README.md:125-134]()

### VPG: Vanilla Policy Gradient with Baseline

VPG improves REINFORCE by using a value function baseline to reduce variance while maintaining unbiasedness:

**REINFORCE gradient:** ∇J = E[G_t * ∇ log π(a_t|s_t)]

**VPG gradient:** ∇J = E[(G_t - V(s_t)) * ∇ log π(a_t|s_t)]

The baseline V(s_t) reduces variance without introducing bias because E[V(s_t) * ∇ log π(a_t|s_t)] = 0.

**Sources:** [README.md:125-134]()

### Actor-Critic Methods

Actor-critic methods combine policy gradients (actor) with value function approximation (critic). The critic evaluates actions, and the actor improves the policy based on critic feedback.

#### A3C: Asynchronous Advantage Actor-Critic

A3C uses multiple parallel workers to collect experience asynchronously, with each worker updating shared global networks.

**Key Features:**
- **Advantage Function:** A(s, a) = Q(s, a) - V(s) ≈ r + γV(s') - V(s)
- **Asynchronous Updates:** Multiple environments in parallel
- **Entropy Regularization:** Encourages exploration

#### A2C: Advantage Actor-Critic (Synchronous)

A2C is a synchronous variant of A3C where all workers finish their rollouts before updating, providing more stable gradients.

#### GAE: Generalized Advantage Estimation

GAE provides a way to trade off bias and variance in advantage estimation:

A^GAE(γ, λ) = Σ (γλ)^k δ_{t+k} where δ_t = r_t + γV(s_{t+1}) - V(s_t)

**Sources:** [README.md:125-134]()

### DDPG: Deep Deterministic Policy Gradient

DDPG extends DQN to continuous action spaces by learning a deterministic policy μ(s) and using a critic Q(s, a) to guide policy improvement.

#### Architecture

```mermaid
graph TB
    subgraph "Actor Networks"
        OnlineActor["online_policy_model<br/>FCDP(nS, action_bounds)"]
        TargetActor["target_policy_model<br/>FCDP(nS, action_bounds)"]
    end
    
    subgraph "Critic Networks"
        OnlineCritic["online_value_model<br/>FCQV(nS + nA, 1)"]
        TargetCritic["target_value_model<br/>FCQV(nS + nA, 1)"]
    end
    
    subgraph "Training"
        State["state s"]
        Action["a = μ(s) + noise"]
        QValue["Q(s, a)"]
        
        State --> OnlineActor
        OnlineActor --> Action
        State --> OnlineCritic
        Action --> OnlineCritic
        OnlineCritic --> QValue
        
        CriticLoss["critic_loss = MSE(Q(s,a), r + γQ'(s', μ'(s')))"]
        ActorLoss["actor_loss = -mean(Q(s, μ(s)))"]
    end
    
    OnlineActor -.->|soft update| TargetActor
    OnlineCritic -.->|soft update| TargetCritic
    
    QValue --> CriticLoss
    QValue --> ActorLoss
    
    style CriticLoss fill:#f0f0f0
    style ActorLoss fill:#f0f0f0
```

**Key Concepts:**
- **Deterministic Policy Gradient:** ∇J ≈ E[∇_a Q(s,a)|_{a=μ(s)} * ∇_θ μ(s)]
- **Exploration:** Add Gaussian noise to actions during training
- **Target Networks:** Both actor and critic have target networks for stability
- **Soft Updates:** τ = 0.001 typically, smoothly tracking online networks

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:1-100](), [README.md:135-141]()

### TD3: Twin Delayed DDPG

TD3 improves DDPG with three key modifications:

| Modification | Purpose | Implementation |
|--------------|---------|----------------|
| **Twin Critics** | Use two critics, take minimum to reduce overestimation | `Q = min(Q1(s,a), Q2(s,a))` |
| **Delayed Policy Updates** | Update actor less frequently than critic | Update policy every `d` critic updates |
| **Target Policy Smoothing** | Add noise to target actions for regularization | `a' = clip(μ'(s') + noise, bounds)` |

These changes significantly improve stability and performance over DDPG, especially in challenging continuous control tasks.

**Sources:** [README.md:135-141]()

### SAC: Soft Actor-Critic

SAC maximizes both expected return and entropy, encouraging exploration:

J(π) = E[Σ r_t + α H(π(·|s_t))]

where H is entropy and α controls the exploration-exploitation trade-off.

**Key Features:**
- **Entropy Maximization:** Built into objective, automatic exploration
- **Off-Policy:** Uses replay buffer for sample efficiency
- **Stochastic Policy:** Outputs distribution even for continuous actions
- **Auto-Tuning α:** Can learn temperature parameter automatically

**Sources:** [README.md:135-141]()

### PPO: Proximal Policy Optimization

PPO constrains policy updates to a "trust region" to prevent destructive large updates:

L^CLIP(θ) = E[min(r_t(θ) Â_t, clip(r_t(θ), 1-ε, 1+ε) Â_t)]

where r_t(θ) = π_θ(a|s) / π_{θ_old}(a|s) is the probability ratio.

**Key Advantages:**
- **Simple Implementation:** No complex trust region calculations
- **Stable:** Prevents large policy changes
- **Sample Efficient:** Can reuse same data for multiple optimization epochs
- **Robust:** Works well across many environments

**Sources:** [README.md:135-141]()

---

## Environment Wrappers for Deep RL

Deep RL experiments use custom environment wrappers to modify reward structures for better learning dynamics.

### Custom CartPole Wrappers

```mermaid
graph LR
    BaseEnv["gym.make('CartPole-v1')"]
    
    BaseEnv --> Standard["Standard Wrapper<br/>reward = 1 per timestep"]
    BaseEnv --> Discounted["DiscountedCartPole<br/>reward = 0 normally, -1 on failure"]
    BaseEnv --> MC["MCCartPole<br/>reward = 0 normally, 500 on success"]
    
    Standard --> UseCase1["DQN, DDQN<br/>maximize timesteps"]
    Discounted --> UseCase2["NFQ<br/>minimize failures"]
    MC --> UseCase3["REINFORCE, VPG<br/>reach max steps"]
    
    style Discounted fill:#f9f9f9
    style MC fill:#f9f9f9
```

**DiscountedCartPole** [notebooks/chapter_11/chapter-11.ipynb:287-301]()
- Assigns reward of -1 when pole falls, 0 otherwise
- Encourages minimizing failures rather than maximizing time
- Used with value-based methods like NFQ

**MCCartPole** [notebooks/chapter_11/chapter-11.ipynb:309-327]()
- Assigns reward of 500 if episode ends successfully, 0 on failure
- Matches Monte Carlo return structure
- Used with REINFORCE and policy gradient methods

**RenderUint8** [notebooks/chapter_12/chapter-12.ipynb:284-292]()
- Converts rendered frames to uint8 format
- Required for video recording in PyBullet environments
- Simple wrapper for visualization compatibility

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:287-327](), [notebooks/chapter_12/chapter-12.ipynb:284-292]()

---

## Training Infrastructure and Utilities

All deep RL agents share common infrastructure for training management, evaluation, and result persistence.

### Common Training Interface

Every agent class implements a standard `train()` method signature:

```python
def train(self, make_env_fn, make_env_kargs, seed, gamma, 
          max_minutes, max_episodes, goal_mean_100_reward):
    # Returns: (result_array, final_eval_score, training_time, wallclock_time)
```

**Parameters:**
| Parameter | Purpose |
|-----------|---------|
| `make_env_fn` | Factory function for creating environments |
| `make_env_kargs` | Keyword arguments for environment creation |
| `seed` | Random seed for reproducibility |
| `gamma` | Discount factor |
| `max_minutes` | Maximum training wall-clock time |
| `max_episodes` | Maximum episodes before stopping |
| `goal_mean_100_reward` | Target performance (stops when achieved) |

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:432-538]()

### Evaluation and Checkpointing

#### evaluate() Method

```python
def evaluate(self, eval_policy_model, eval_env, n_episodes=1, greedy=True):
    # Returns: (mean_reward, std_reward)
```

Runs the trained policy without exploration for `n_episodes` to assess true performance.

#### Checkpointing Strategy

```mermaid
graph TB
    SaveAll["Save checkpoint every episode<br/>model.{episode}.tar"]
    Accumulate["Accumulate all checkpoints"]
    CleanUp["get_cleaned_checkpoints(n=5)"]
    Select["Select n evenly-spaced checkpoints"]
    Delete["Delete intermediate checkpoints"]
    Keep["Keep final checkpoint set"]
    
    SaveAll --> Accumulate
    Accumulate --> CleanUp
    CleanUp --> Select
    Select --> Delete
    Delete --> Keep
    
    style CleanUp fill:#f0f0f0
```

**Methods:**
- `save_checkpoint(episode, model)`: Saves model state dict to temporary directory
- `get_cleaned_checkpoints(n=5)`: Keeps only n evenly-spaced checkpoints, deletes rest
- `demo_last(n_episodes=3)`: Visualizes final trained policy
- `demo_progression(max_n_videos=5)`: Shows policy improvement over training

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:555-609]()

### Environment Factory Pattern

The `get_make_env_fn()` factory enables flexible environment configuration with wrappers and monitoring:

```python
make_env_fn, make_env_kargs = get_make_env_fn(env_name='CartPole-v1')
env = make_env_fn(
    **make_env_kargs, 
    seed=42, 
    render=True, 
    record=True,
    monitor_mode='evaluation',
    inner_wrappers=[DiscountedCartPole],
    outer_wrappers=[Monitor]
)
```

**Wrapper Application Order:**
1. Base environment created
2. Inner wrappers applied (modify environment dynamics)
3. Monitor wrapper applied (for video recording)
4. Outer wrappers applied (final transformations)

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:149-176](), [notebooks/chapter_11/chapter-11.ipynb:154-181]()

### Video Recording and Visualization

#### get_gif_html() Function

Converts recorded MP4 videos to GIFs and generates HTML for Jupyter display:

```python
html = get_gif_html(
    env_videos=env.videos,  # List of (video_path, meta_path) tuples
    title='Agent Progression',
    subtitle_eps=[0, 250, 500, 750],  # Episode labels
    max_n_videos=4
)
display(HTML(data=html))
```

**Processing Pipeline:**
1. MP4 → ffmpeg → PPM frames
2. PPM frames → ImageMagick convert → optimized GIF
3. GIF → base64 encoding → HTML img tag

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:216-267](), [notebooks/chapter_11/chapter-11.ipynb:221-272]()

---

## Hyperparameters and Configuration Patterns

Deep RL algorithms have many hyperparameters. The notebooks demonstrate common configuration patterns for each algorithm family.

### Value-Based Method Configurations

| Algorithm | Learning Rate | Batch Size | Buffer Size | Target Update | Exploration |
|-----------|--------------|------------|-------------|---------------|-------------|
| **NFQ** | 0.001 | 64 | Episode-based | N/A | ε=0.1 |
| **DQN** | 0.001 | 64 | 100,000 | Every 10 episodes | ε: 1.0→0.01 (exp) |
| **DDQN** | 0.001 | 64 | 100,000 | Every 10 episodes | ε: 1.0→0.01 (exp) |
| **Dueling DDQN** | 0.0001 | 64 | 100,000 | τ=0.001 (soft) | ε: 1.0→0.01 (exp) |
| **PER** | 0.0001 | 64 | 100,000 | τ=0.001 (soft) | ε: 1.0→0.01 (exp) |

### Policy-Based Method Configurations

| Algorithm | Actor LR | Critic LR | Hidden Dims | γ | Special Parameters |
|-----------|----------|-----------|-------------|---|--------------------|
| **REINFORCE** | 0.0005 | N/A | (128, 64) | 1.0 | N/A |
| **VPG** | 0.0005 | 0.001 | (128, 64) | 0.99 | N/A |
| **A3C** | 0.0005 | 0.001 | (128, 64) | 0.99 | n_workers=8 |
| **DDPG** | 0.0001 | 0.001 | (400, 300) | 0.99 | τ=0.001, noise_σ=0.1 |
| **TD3** | 0.0001 | 0.001 | (400, 300) | 0.99 | τ=0.005, policy_delay=2 |
| **SAC** | 0.0003 | 0.0003 | (256, 256) | 0.99 | α=0.2 (auto-tune) |
| **PPO** | 0.0003 | 0.0003 | (64, 64) | 0.99 | ε_clip=0.2, epochs=10 |

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:1-100](), [notebooks/chapter_11/chapter-11.ipynb:669-698](), [notebooks/chapter_12/chapter-12.ipynb:1-200]()

---

## Results Organization

Deep RL experiments save results to the `notebooks/results/` directory, organized by algorithm:

```
notebooks/results/
├── dqn/
│   ├── max_rt.npy
│   ├── mean_rt.npy
│   └── min_rt.npy
├── ddqn/
│   ├── max_rt.npy
│   └── ...
├── per/
├── ddpg/
└── dueling_ddqn/
```

**Metric Files:**
- `max_rt.npy`: Maximum return across seeds
- `mean_rt.npy`: Mean return across seeds
- `min_rt.npy`: Minimum return across seeds
- Similar files for other metrics (timesteps, evaluation scores)

For detailed information on results analysis and visualization, see [Results and Data Management](#5).

**Sources:** [notebooks/results/ddqn/](), [notebooks/results/per/](), [README.md:97-98]()

---

