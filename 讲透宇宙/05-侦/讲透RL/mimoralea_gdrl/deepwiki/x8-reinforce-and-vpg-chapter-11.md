<!-- source: DeepWiki mcp.deepwiki.com · repo mimoralea/gdrl · extra page REINFORCE and VPG (Chapter 11) · fetched 2026-11-13 -->

# REINFORCE and VPG (Chapter 11)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



## Purpose and Scope

This page documents the implementation of policy gradient methods introduced in Chapter 11 of Grokking Deep Reinforcement Learning. It covers:

- **REINFORCE**: The foundational Monte Carlo policy gradient algorithm
- **VPG (Vanilla Policy Gradient)**: REINFORCE with value function baselines to reduce variance
- **Actor-Critic foundations**: Establishing the groundwork for advanced methods

The focus is on discrete action spaces using stochastic policies. For continuous action control methods (DDPG, TD3, SAC) and advanced actor-critic algorithms (A3C, A2C, PPO), see [4.2.2](#4.2.2) and [4.2.3](#4.2.3), [4.2.4](#4.2.4).

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:1-10]()

---

## Algorithm Overview

Policy gradient methods directly parameterize and optimize the policy π(a|s;θ) without requiring a value function. The fundamental insight is to maximize expected return by adjusting policy parameters in the direction that increases the probability of actions that yield higher returns.

```mermaid
graph TB
    subgraph "Policy Gradient Family"
        PG["Policy Gradient<br/>Methods"]
        PG --> REINFORCE["REINFORCE<br/>(Monte Carlo)"]
        PG --> VPG["VPG<br/>(with baseline)"]
        PG --> AC["Actor-Critic<br/>(with critic)"]
        
        REINFORCE -->|"add baseline"| VPG
        VPG -->|"bootstrap value"| AC
        AC -->|"async/sync variants"| Advanced["A3C, A2C, GAE"]
    end
    
    subgraph "Key Components"
        Policy["Policy Network<br/>π(a|s;θ)"]
        Returns["Returns<br/>G_t"]
        LogProb["Log Probabilities<br/>log π(a|s;θ)"]
        Baseline["Baseline<br/>b(s)"]
    end
    
    REINFORCE --> Policy
    REINFORCE --> Returns
    REINFORCE --> LogProb
    VPG --> Baseline
    
    style REINFORCE fill:#f9f9f9
    style VPG fill:#f9f9f9
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:9-10]()

---

## REINFORCE Algorithm

REINFORCE is a Monte Carlo policy gradient algorithm that updates the policy after complete episode rollouts. The policy gradient theorem provides an unbiased estimate of the gradient by weighting log probabilities with observed returns.

### Core Principle

The policy gradient objective is:

∇J(θ) = E[∑_t γ^t G_t ∇log π(a_t|s_t;θ)]

Where G_t is the discounted return from timestep t, computed as the sum of all future rewards.

```mermaid
graph LR
    subgraph "REINFORCE Update Cycle"
        Rollout["Episode Rollout<br/>Collect trajectory"]
        Rollout --> Compute["Compute Returns<br/>G_t for all t"]
        Compute --> Weight["Weight by Discounts<br/>γ^t"]
        Weight --> Gradient["Policy Gradient<br/>∇log π * G_t"]
        Gradient --> Update["Update θ<br/>θ ← θ + α∇J"]
        Update --> Rollout
    end
    
    subgraph "Data Flow"
        States["states"]
        Actions["actions"]
        Rewards["rewards"]
        LogProbabilities["log_probabilities"]
        Returns["returns"]
        
        States --> Actions
        Actions --> Rewards
        Actions --> LogProbabilities
        Rewards --> Returns
        LogProbabilities --> Gradient
        Returns --> Gradient
    end
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:405-417]()

---

## Policy Network Architecture

### FCDAP Class

The `FCDAP` (Fully Connected Discrete Action Policy) class implements a neural network that outputs a categorical distribution over discrete actions.

```mermaid
graph TB
    subgraph "FCDAP Network Structure"
        Input["Input Layer<br/>nn.Linear(input_dim, hidden[0])"]
        Input --> Hidden1["Hidden Layers<br/>nn.ModuleList()"]
        Hidden1 --> Output["Output Layer<br/>nn.Linear(hidden[-1], output_dim)"]
        Output --> Logits["Logits<br/>(unnormalized)"]
        Logits --> Categorical["Categorical Distribution<br/>torch.distributions.Categorical"]
        Categorical --> Sample["Sample Action<br/>dist.sample()"]
        Categorical --> LogProb["Log Probability<br/>dist.log_prob(action)"]
        Categorical --> Entropy["Entropy<br/>dist.entropy()"]
    end
    
    subgraph "Forward Pass Methods"
        Forward["forward(state)<br/>→ logits"]
        FullPass["full_pass(state)<br/>→ action, is_exploratory,<br/>logpa, entropy"]
        SelectAction["select_action(state)<br/>→ action"]
        SelectGreedy["select_greedy_action(state)<br/>→ greedy_action"]
    end
    
    Logits --> Forward
    Sample --> FullPass
    Sample --> SelectAction
    Logits --> SelectGreedy
```

**Architecture Details**:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Input Layer | `nn.Linear(input_dim, hidden_dims[0])` | State embedding |
| Hidden Layers | `nn.ModuleList()` with ReLU activation | Feature extraction |
| Output Layer | `nn.Linear(hidden_dims[-1], output_dim)` | Action logits |
| Distribution | `torch.distributions.Categorical(logits=logits)` | Stochastic policy |

**Key Methods**:

- **`_format(state)`** [notebooks/chapter_11/chapter-11.ipynb:358-364](): Converts state to torch.Tensor
- **`forward(state)`** [notebooks/chapter_11/chapter-11.ipynb:366-371](): Computes action logits
- **`full_pass(state)`** [notebooks/chapter_11/chapter-11.ipynb:373-380](): Returns action, exploration flag, log probability, and entropy for training
- **`select_action(state)`** [notebooks/chapter_11/chapter-11.ipynb:382-386](): Samples action from policy
- **`select_greedy_action(state)`** [notebooks/chapter_11/chapter-11.ipynb:388-390](): Returns argmax action for evaluation

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:342-391]()

---

## REINFORCE Class Implementation

The `REINFORCE` class orchestrates the complete training pipeline, from environment interaction to policy optimization.

```mermaid
graph TB
    subgraph "REINFORCE Class Architecture"
        Init["__init__()<br/>policy_model_fn,<br/>policy_optimizer_fn,<br/>policy_optimizer_lr"]
        
        Train["train()<br/>Main training loop"]
        InteractionStep["interaction_step()<br/>Agent-environment interaction"]
        OptimizeModel["optimize_model()<br/>Policy gradient update"]
        Evaluate["evaluate()<br/>Performance assessment"]
        
        Init --> Train
        Train --> InteractionStep
        Train --> OptimizeModel
        Train --> Evaluate
    end
    
    subgraph "Episode Data Storage"
        EpisodeReward["episode_reward[]"]
        EpisodeTimestep["episode_timestep[]"]
        EpisodeExploration["episode_exploration[]"]
        EpisodeSeconds["episode_seconds[]"]
        EvaluationScores["evaluation_scores[]"]
        
        Logpas["logpas[]<br/>Log probabilities"]
        Rewards["rewards[]<br/>Per-step rewards"]
    end
    
    InteractionStep --> Logpas
    InteractionStep --> Rewards
    InteractionStep --> EpisodeReward
    InteractionStep --> EpisodeTimestep
    
    OptimizeModel --> Logpas
    OptimizeModel --> Rewards
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:399-609]()

### Monte Carlo Return Computation

The algorithm computes discounted returns for each timestep in the trajectory using numpy operations for efficiency.

```mermaid
graph LR
    subgraph "Return Calculation"
        T["Episode Length T"]
        Gamma["Discount Factor γ"]
        RewardsArray["Rewards Array<br/>[r_0, r_1, ..., r_T-1]"]
        
        T --> Discounts["Discount Powers<br/>[1, γ, γ², ..., γ^(T-1)]"]
        Discounts --> Returns["Returns G_t<br/>Σ_{k=t}^{T-1} γ^(k-t) r_k"]
        RewardsArray --> Returns
        
        Returns --> TorchTensor["torch.FloatTensor"]
    end
    
    subgraph "Implementation"
        LogSpace["np.logspace(0, T, num=T,<br/>base=gamma, endpoint=False)"]
        SumRewards["np.sum(discounts[:T-t] * rewards[t:])"]
        
        LogSpace --> Discounts
        SumRewards --> Returns
    end
```

**Code implementation**:
```python
T = len(self.rewards)
discounts = np.logspace(0, T, num=T, base=self.gamma, endpoint=False)
returns = np.array([np.sum(discounts[:T-t] * self.rewards[t:]) for t in range(T)])
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:406-411]()

### Policy Gradient Update

The policy loss is computed as the negative expected return (since we maximize by minimizing negative loss).

**Loss Formulation**:
```python
policy_loss = -(discounts * returns * self.logpas).mean()
```

This implements: -E[γ^t G_t log π(a_t|s_t)]

| Component | Shape | Purpose |
|-----------|-------|---------|
| `discounts` | (T, 1) | Discount factors γ^t |
| `returns` | (T, 1) | Monte Carlo returns G_t |
| `logpas` | (T, 1) | Log probabilities log π(a_t\|s_t) |
| Element-wise product | (T, 1) | Weighted policy gradient |
| `.mean()` | scalar | Average over trajectory |

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:410-417]()

---

## Training Loop Workflow

```mermaid
graph TB
    subgraph "Training Loop - train() method"
        Initialize["Initialize Environment<br/>Set seeds, create policy model"]
        
        EpisodeLoop["For episode = 1 to max_episodes"]
        Reset["env.reset()"]
        StepLoop["For step in count()"]
        
        InteractionStep["interaction_step(state, env)<br/>- select action from policy<br/>- step environment<br/>- store logpa and reward"]
        
        CheckTerminal{"is_terminal?"}
        
        OptimizeModel["optimize_model()<br/>- compute returns<br/>- compute policy gradient<br/>- update policy parameters"]
        
        Evaluate["evaluate(policy_model, env)<br/>Greedy evaluation"]
        
        SaveCheckpoint["save_checkpoint(episode, model)"]
        
        CheckGoal{"Training<br/>complete?"}
        
        Initialize --> EpisodeLoop
        EpisodeLoop --> Reset
        Reset --> StepLoop
        StepLoop --> InteractionStep
        InteractionStep --> CheckTerminal
        CheckTerminal -->|No| StepLoop
        CheckTerminal -->|Yes| OptimizeModel
        OptimizeModel --> Evaluate
        Evaluate --> SaveCheckpoint
        SaveCheckpoint --> CheckGoal
        CheckGoal -->|No| EpisodeLoop
        CheckGoal -->|Yes| FinalEval["Final Evaluation<br/>100 episodes"]
    end
    
    subgraph "Termination Conditions"
        MaxMinutes["reached_max_minutes"]
        MaxEpisodes["reached_max_episodes"]
        GoalReward["reached_goal_mean_reward"]
        
        MaxMinutes --> CheckGoal
        MaxEpisodes --> CheckGoal
        GoalReward --> CheckGoal
    end
```

**Training configuration** (from experiment runs):
- Environment: `CartPole-v1`
- Policy network: `FCDAP(nS, nA, hidden_dims=(128,64))`
- Optimizer: `Adam(lr=0.0005)`
- Discount factor: `gamma=1.00`
- Goal: `mean_100_reward >= 475`
- Max episodes: `10000`

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:432-538](), [notebooks/chapter_11/chapter-11.ipynb:668-699]()

---

## Interaction Step Details

The `interaction_step()` method handles the agent-environment interaction loop, collecting the trajectory data needed for policy updates.

```mermaid
graph TB
    subgraph "interaction_step Flow"
        Input["Input: state, env"]
        
        FullPass["policy_model.full_pass(state)<br/>→ action, is_exploratory,<br/>logpa, entropy"]
        
        EnvStep["env.step(action)<br/>→ new_state, reward,<br/>is_terminal, info"]
        
        Store["Store trajectory data:<br/>- self.logpas.append(logpa)<br/>- self.rewards.append(reward)"]
        
        UpdateMetrics["Update episode metrics:<br/>- episode_reward[-1] += reward<br/>- episode_timestep[-1] += 1<br/>- episode_exploration[-1] += is_exploratory"]
        
        Return["Return: new_state, is_terminal"]
        
        Input --> FullPass
        FullPass --> EnvStep
        EnvStep --> Store
        Store --> UpdateMetrics
        UpdateMetrics --> Return
    end
    
    subgraph "Data Accumulated Per Episode"
        LogPas["self.logpas<br/>List of log probabilities"]
        Rewards["self.rewards<br/>List of rewards"]
        
        Store --> LogPas
        Store --> Rewards
    end
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:419-430]()

---

## VPG (Vanilla Policy Gradient)

VPG extends REINFORCE by introducing a value function baseline to reduce gradient variance without introducing bias. While the notebook primarily demonstrates REINFORCE, VPG is the natural progression toward actor-critic methods.

### Baseline Reduction

The policy gradient with baseline becomes:

∇J(θ) = E[∑_t γ^t (G_t - b(s_t)) ∇log π(a_t|s_t;θ)]

Where b(s_t) is typically a learned value function V(s_t;w).

**Advantages**:
1. **Variance Reduction**: Subtracting baseline reduces gradient variance
2. **Unbiased**: E[b(s) ∇log π] = 0, so gradient expectation unchanged
3. **Faster Learning**: Lower variance enables more stable updates

```mermaid
graph TB
    subgraph "REINFORCE vs VPG"
        REINFORCE_Grad["REINFORCE Gradient:<br/>∇J = E[G_t ∇log π(a_t|s_t)]"]
        
        VPG_Grad["VPG Gradient:<br/>∇J = E[(G_t - V(s_t)) ∇log π(a_t|s_t)]"]
        
        Advantage["Advantage Function:<br/>A(s_t, a_t) = G_t - V(s_t)"]
        
        REINFORCE_Grad -->|"add baseline"| VPG_Grad
        VPG_Grad --> Advantage
    end
    
    subgraph "Components"
        Returns["Returns G_t<br/>(REINFORCE)"]
        ValueFunction["Value Function V(s;w)<br/>(VPG baseline)"]
        AdvantageEst["Advantage Estimate<br/>A = G_t - V(s_t)"]
        
        Returns --> AdvantageEst
        ValueFunction --> AdvantageEst
    end
    
    subgraph "Progression to Actor-Critic"
        VPG_Grad --> BootstrapValue["Bootstrap with V(s_t+1)<br/>instead of Monte Carlo"]
        BootstrapValue --> AC["Actor-Critic Methods<br/>A3C, A2C, GAE"]
    end
```

**VPG modification to REINFORCE**:
```python
# REINFORCE (implemented)
policy_loss = -(discounts * returns * self.logpas).mean()

# VPG (conceptual)
# advantages = returns - value_model(states)
# policy_loss = -(discounts * advantages * self.logpas).mean()
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:9]()

---

## Environment Wrappers

Chapter 11 introduces custom Gym wrappers for CartPole to modify reward structures for different learning objectives.

### DiscountedCartPole Wrapper

Modifies CartPole rewards to penalize failures, making the agent optimize for episode length.

```mermaid
graph LR
    subgraph "DiscountedCartPole Wrapper"
        Step["step(action)"]
        EnvStep["env.step(action)<br/>→ o, r, d, info"]
        
        CheckFail{"Pole fell or<br/>cart out of bounds?"}
        
        SetReward["Set reward:<br/>r = -1 if failed<br/>r = 0 otherwise"]
        
        Return["Return: o, r, d, info"]
        
        Step --> EnvStep
        EnvStep --> CheckFail
        CheckFail --> SetReward
        SetReward --> Return
    end
    
    subgraph "Failure Conditions"
        XThreshold["|x| > x_threshold"]
        ThetaThreshold["|θ| > θ_threshold_radians"]
        
        XThreshold --> CheckFail
        ThetaThreshold --> CheckFail
    end
```

**Implementation**:
- Original CartPole: +1 reward per timestep
- DiscountedCartPole: 0 reward per step, -1 penalty for terminal failure
- Effect: Encourages maximizing episode length through negative reward avoidance

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:287-300]()

### MCCartPole Wrapper

Designed for Monte Carlo algorithms, provides sparse terminal rewards based on success or failure.

```mermaid
graph TB
    subgraph "MCCartPole Wrapper"
        Step["step(action)"]
        EnvStep["env.step(action)"]
        
        CheckDone{"Episode<br/>done?"}
        
        CheckPole{"Pole fell?"}
        
        SetFailure["r = 0<br/>(failure)"]
        SetSuccess["r = max_episode_steps<br/>(success)"]
        
        Step --> EnvStep
        EnvStep --> CheckDone
        CheckDone -->|Yes| CheckPole
        CheckDone -->|No| Return["Return: o, r, d, info"]
        CheckPole -->|Yes| SetFailure
        CheckPole -->|No| SetSuccess
        SetFailure --> Return
        SetSuccess --> Return
    end
```

**Reward Structure**:

| Condition | Reward | Purpose |
|-----------|--------|---------|
| Step continues | Original reward | Default behavior |
| Episode ends (failure) | 0 | No credit for partial success |
| Episode ends (success) | `max_episode_steps` (typically 500) | Large terminal reward |

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:309-327]()

---

## Evaluation and Checkpointing

### Evaluation Method

The `evaluate()` method assesses policy performance using greedy action selection over multiple episodes.

```mermaid
graph LR
    subgraph "evaluate() Method"
        Input["Input:<br/>eval_policy_model,<br/>eval_env,<br/>n_episodes=1,<br/>greedy=True"]
        
        EpisodeLoop["For n_episodes"]
        Reset["eval_env.reset()"]
        
        SelectAction{"greedy?"}
        GreedyAction["select_greedy_action(s)"]
        StochasticAction["select_action(s)"]
        
        Step["eval_env.step(a)"]
        Accumulate["Accumulate reward"]
        
        CheckDone{"done?"}
        
        Stats["Compute statistics:<br/>mean(rewards),<br/>std(rewards)"]
        
        Input --> EpisodeLoop
        EpisodeLoop --> Reset
        Reset --> SelectAction
        SelectAction -->|Yes| GreedyAction
        SelectAction -->|No| StochasticAction
        GreedyAction --> Step
        StochasticAction --> Step
        Step --> Accumulate
        Accumulate --> CheckDone
        CheckDone -->|No| SelectAction
        CheckDone -->|Yes| Stats
    end
```

**Key features**:
- **Greedy evaluation** (default): Uses `select_greedy_action()` for deterministic performance assessment
- **Stochastic evaluation**: Uses `select_action()` to test policy distribution
- Returns mean and standard deviation of episode returns

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:540-553]()

### Checkpoint Management

```mermaid
graph TB
    subgraph "Checkpoint Workflow"
        SaveCheckpoint["save_checkpoint(episode_idx, model)<br/>Save every episode"]
        
        GetCleaned["get_cleaned_checkpoints(n_checkpoints=5)<br/>Retain representative checkpoints"]
        
        DemoLast["demo_last()<br/>Visualize fully-trained agent"]
        
        DemoProgression["demo_progression()<br/>Show learning progression"]
        
        SaveCheckpoint -->|"End of training"| GetCleaned
        GetCleaned --> DemoLast
        GetCleaned --> DemoProgression
    end
    
    subgraph "Checkpoint Selection Strategy"
        AllCheckpoints["All checkpoints:<br/>model.0.tar, model.1.tar, ...,<br/>model.N.tar"]
        
        LinearSample["np.linspace(1, N+1, n_checkpoints)<br/>Evenly spaced episodes"]
        
        KeepSelected["Keep selected checkpoints"]
        DeleteRest["Delete others"]
        
        AllCheckpoints --> LinearSample
        LinearSample --> KeepSelected
        LinearSample --> DeleteRest
    end
```

**Checkpoint storage**:
- Location: `tempfile.mkdtemp()` (temporary directory)
- Naming: `model.{episode_idx}.tar`
- Content: `model.state_dict()` (policy network parameters)

**Cleanup strategy**:
- Keeps 5 evenly-spaced checkpoints by default
- Uses `np.linspace()` to select representative episodes
- Deletes intermediate checkpoints to save storage

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:555-573](), [notebooks/chapter_11/chapter-11.ipynb:606-608]()

---

## Demonstration and Visualization

### Demo Methods

The REINFORCE agent provides methods to visualize learned behaviors through video recording and GIF generation.

```mermaid
graph TB
    subgraph "demo_last() - Fully Trained Agent"
        LoadLast["Load last checkpoint:<br/>checkpoint_paths[last_ep]"]
        CreateEnv["Create evaluation env<br/>with monitor_mode='evaluation'<br/>and record=True"]
        Evaluate["evaluate(policy_model, env,<br/>n_episodes=3)"]
        Convert["get_gif_html(env.videos)"]
        Display["Return HTML for display"]
        
        LoadLast --> CreateEnv
        CreateEnv --> Evaluate
        Evaluate --> Convert
        Convert --> Display
    end
    
    subgraph "demo_progression() - Learning Trajectory"
        LoadAll["Load all cleaned checkpoints"]
        EvalEach["For each checkpoint:<br/>- Load model weights<br/>- evaluate(n_episodes=1)"]
        ConvertAll["get_gif_html(env.videos,<br/>subtitle_eps=checkpoint_idxs)"]
        DisplayAll["Return HTML showing progression"]
        
        LoadAll --> EvalEach
        EvalEach --> ConvertAll
        ConvertAll --> DisplayAll
    end
```

**Video recording configuration**:
- Uses Gym's `wrappers.Monitor` with `video_callable=lambda e_idx: record`
- Saves to temporary directory
- Converts MP4 to GIF for inline notebook display

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:575-604]()

---

## Experiment Results

The notebook demonstrates REINFORCE training on CartPole-v1 over 5 random seeds. Here's a summary of typical training progression:

### Training Metrics

| Metric | Description | Tracked Variable |
|--------|-------------|------------------|
| `ts` | Total timesteps | `np.sum(episode_timestep)` |
| `ar 10` | Average reward (10 episodes) | `np.mean(episode_reward[-10:])` |
| `ar 100` | Average reward (100 episodes) | `np.mean(episode_reward[-100:])` |
| `ex 100` | Exploration ratio (100 episodes) | `np.mean(episode_exploration[-100:] / episode_timestep[-100:])` |
| `ev` | Evaluation score | `np.mean(evaluation_scores[-100:])` |

**Example training output**:
```
el 00:01:29, ep 0681, ts 112224, ar 10 303.8±132.4, 100 397.9±106.0, ex 100 0.3±0.0, ev 475.1±057.4
--> reached_goal_mean_reward ✓
Training complete.
Final evaluation score 497.59±9.90 in 71.56s training time, 94.82s wall-clock time.
```

**Convergence characteristics**:
- Typical convergence: 600-950 episodes
- Average timesteps to solve: 90,000-160,000
- Training time: 65-105 seconds (wall-clock)
- Final performance: ~495-500 (near-perfect on CartPole-v1)

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:620-664]()

---

## Key Differences from Value-Based Methods

| Aspect | Value-Based (DQN) | Policy Gradient (REINFORCE) |
|--------|-------------------|----------------------------|
| **What is learned** | Action-value function Q(s,a) | Policy π(a\|s;θ) |
| **Action selection** | ε-greedy on Q-values | Sample from policy distribution |
| **Optimization** | TD error minimization | Policy gradient ascent |
| **Experience reuse** | Replay buffer (off-policy) | Episode rollouts (on-policy) |
| **Convergence** | Can diverge with function approximation | Guaranteed to converge to local optimum |
| **Sample efficiency** | High (replay buffer) | Low (on-policy, single-use) |
| **Stochastic policies** | Requires additional mechanisms | Natural representation |
| **Continuous actions** | Difficult (requires discretization) | Natural with appropriate distributions |

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:1-10](), [notebooks/chapter_09/chapter-09.ipynb:1-10]()

---

## Connection to Advanced Methods

REINFORCE and VPG establish the foundation for more sophisticated algorithms covered in subsequent sections:

```mermaid
graph LR
    subgraph "Chapter 11 Foundations"
        REINFORCE["REINFORCE<br/>Monte Carlo returns"]
        VPG["VPG<br/>Value baseline"]
    end
    
    subgraph "Chapter 11 Actor-Critic"
        A3C["A3C<br/>Asynchronous parallel training"]
        GAE["GAE<br/>Generalized advantage estimation"]
        A2C["A2C<br/>Synchronous parallel training"]
    end
    
    subgraph "Chapter 12 Advanced"
        PPO["PPO<br/>Trust region optimization"]
        DDPG["DDPG<br/>Continuous control"]
        TD3["TD3<br/>Twin delayed critics"]
        SAC["SAC<br/>Maximum entropy"]
    end
    
    REINFORCE --> VPG
    VPG --> A3C
    VPG --> GAE
    A3C --> A2C
    GAE --> A2C
    A2C --> PPO
    VPG --> DDPG
    DDPG --> TD3
    A2C --> SAC
```

**Progression paths**:
1. **Variance reduction**: REINFORCE → VPG (baseline) → GAE (temporal baseline)
2. **Bootstrapping**: Monte Carlo returns → TD-style value bootstrapping
3. **Parallelization**: Single agent → A3C (async) → A2C (sync)
4. **Continuous control**: Discrete actions → Deterministic policies (DDPG, TD3)
5. **Exploration**: Stochastic policies → Maximum entropy (SAC)
6. **Stability**: Unconstrained updates → Trust regions (PPO)

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:9](), [notebooks/chapter_12/chapter-12.ipynb:9]()

---

## Summary

REINFORCE and VPG represent the fundamental building blocks of modern policy gradient methods:

**REINFORCE strengths**:
- Simple, intuitive algorithm
- Provably convergent to local optimum
- Direct policy optimization
- Natural stochastic policy representation

**REINFORCE limitations**:
- High variance in gradient estimates
- Poor sample efficiency (on-policy, Monte Carlo)
- Requires complete episode rollouts
- Can be slow to converge

**VPG improvements**:
- Reduced gradient variance through baselines
- Maintains unbiased gradient estimates
- Foundation for actor-critic architectures
- Enables more stable learning

The implementations in [notebooks/chapter_11/chapter-11.ipynb]() provide complete, working examples that demonstrate these concepts on CartPole-v1, establishing the groundwork for understanding advanced actor-critic methods like A3C, A2C, GAE, and the continuous control algorithms in Chapter 12.

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:1-699]()

---

