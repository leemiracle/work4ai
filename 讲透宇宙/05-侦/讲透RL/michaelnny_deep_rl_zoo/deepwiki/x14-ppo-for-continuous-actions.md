<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page PPO for Continuous Actions · fetched 2026-12-07 -->

# PPO for Continuous Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/greedy_actors.py](deep_rl_zoo/greedy_actors.py)
- [deep_rl_zoo/ppo/agent.py](deep_rl_zoo/ppo/agent.py)
- [deep_rl_zoo/ppo/run_continuous.py](deep_rl_zoo/ppo/run_continuous.py)

</details>



## Purpose and Scope

This page documents the implementation of Proximal Policy Optimization (PPO) for continuous action spaces in the Deep RL Zoo codebase. Continuous action spaces are used in robotic control tasks like Humanoid, HalfCheetah, and Walker2d, where actions are continuous-valued vectors rather than discrete indices.

For PPO on discrete action spaces (Atari games, CartPole), see [PPO for Discrete Actions](#4.1.1). For the general PPO algorithm overview and core concepts like clipped surrogate objective and GAE, see [PPO](#4.1).

**Key Topics Covered:**
- Gaussian policy networks for continuous actions
- Separate policy and critic network architecture
- Action sampling from Normal distributions
- Log probability computation for vector-valued actions
- Training pipeline for continuous control environments

---

## Overview

PPO for continuous actions uses a Gaussian (Normal) policy to represent actions as continuous vectors, rather than sampling from a categorical distribution. The key modification is replacing discrete action logits with mean (`μ`) and standard deviation (`σ`) parameters that define a multivariate Normal distribution over the action space.

The continuous PPO implementation maintains the same core algorithm as discrete PPO—clipped surrogate objective, GAE advantages, and distributed actor-learner architecture—but adapts the network structure and action sampling mechanism for continuous control.

**Core Algorithm Flow:**

```mermaid
graph TB
    Env["Continuous Control Environment<br/>(Humanoid-v4, HalfCheetah-v4, etc.)"]
    Actor["GaussianActor<br/>Samples actions from N(μ, σ)"]
    Learner["GaussianLearner<br/>Optimizes policy and value networks"]
    
    PolicyNet["GaussianActorMlpNet<br/>Outputs: μ, σ"]
    CriticNet["GaussianCriticMlpNet<br/>Outputs: V(s)"]
    
    Storage["On-Policy Storage<br/>Stores (s, a, log_prob, r, s')"]
    
    Env -->|"Observation s_t"| Actor
    Actor -->|"Samples a_t ~ N(μ, σ)"| PolicyNet
    PolicyNet -->|"μ_t, σ_t"| Actor
    Actor -->|"Execute a_t"| Env
    Env -->|"r_t, s_t+1"| Actor
    Actor -->|"Unroll sequences"| Storage
    Storage -->|"Compute returns & GAE"| Learner
    Learner -->|"Update θ_policy"| PolicyNet
    Learner -->|"Update θ_critic"| CriticNet
    Learner -->|"Sync parameters"| Actor
```

Sources: [deep_rl_zoo/ppo/agent.py:424-723](), [deep_rl_zoo/ppo/run_continuous.py:1-204]()

---

## Key Differences from Discrete PPO

The continuous action implementation differs from discrete PPO in several fundamental ways:

| Aspect | Discrete PPO | Continuous PPO |
|--------|--------------|----------------|
| **Action Distribution** | Categorical(logits) | Normal(μ, σ) |
| **Action Output** | Single integer index | Vector of continuous values |
| **Policy Network Output** | Logits for each action | Mean (μ) and std dev (σ) per action dimension |
| **Network Architecture** | Combined ActorCriticNet | Separate GaussianActorMlpNet and GaussianCriticMlpNet |
| **Log Probability** | Single value from categorical | Sum over action dimensions |
| **Optimizer** | Single optimizer for combined network | Separate optimizers for policy and critic |
| **Update Process** | Single backward pass | Two separate backward passes |

**Architecture Comparison:**

```mermaid
graph LR
    subgraph "Discrete PPO"
        S1["State s"]
        Net1["ActorCriticNet"]
        Logits["π_logits"]
        Value1["V(s)"]
        
        S1 --> Net1
        Net1 --> Logits
        Net1 --> Value1
    end
    
    subgraph "Continuous PPO"
        S2["State s"]
        PolicyNet["GaussianActorMlpNet"]
        CriticNet["GaussianCriticMlpNet"]
        Mu["μ (mean)"]
        Sigma["σ (std dev)"]
        Value2["V(s)"]
        
        S2 --> PolicyNet
        S2 --> CriticNet
        PolicyNet --> Mu
        PolicyNet --> Sigma
        CriticNet --> Value2
    end
```

Sources: [deep_rl_zoo/ppo/agent.py:50-161](), [deep_rl_zoo/ppo/agent.py:424-723]()

---

## Architecture Components

### GaussianActor

The `GaussianActor` class extends the base `Actor` class to handle continuous action spaces. It samples actions from a multivariate Normal distribution.

**Class: `GaussianActor`**

```mermaid
classDiagram
    class Actor {
        +_policy_network
        +_device
        +_unroll_length
        +step(timestep)
        +reset()
        +act(timestep)
        -_choose_action(timestep)
        -_update_actor_network()
    }
    
    class GaussianActor {
        -_choose_action(timestep)
    }
    
    Actor <|-- GaussianActor
    
    note for GaussianActor "Overrides action selection<br/>to sample from Normal distribution"
```

**Action Selection Process** [deep_rl_zoo/ppo/agent.py:427-437]():

1. **Forward Pass**: Pass state `s_t` through `GaussianActorMlpNet`
2. **Output Extraction**: Network returns `pi_mu` and `pi_sigma`
3. **Distribution Creation**: Create `Normal(mu, sigma)` distribution
4. **Sampling**: Sample action `a_t ~ N(μ, σ)`
5. **Log Probability**: Compute `log_prob(a_t)` and sum over action dimensions

The key difference is in line 435: `logprob_a_t = pi_dist_t.log_prob(a_t).sum(axis=-1)`, which sums log probabilities across all action dimensions to get a scalar value for the entire action vector.

Sources: [deep_rl_zoo/ppo/agent.py:424-438]()

---

### GaussianLearner

The `GaussianLearner` maintains separate policy and critic networks with independent optimizers, unlike discrete PPO which uses a combined network.

**Class Structure:**

```mermaid
graph TB
    GL["GaussianLearner"]
    
    PN["_policy_network<br/>GaussianActorMlpNet"]
    PO["_policy_optimizer<br/>Adam"]
    
    CN["_critic_network<br/>GaussianCriticMlpNet"]
    CO["_critic_optimizer<br/>Adam"]
    
    Storage["_storage<br/>List of transitions"]
    
    GL --> PN
    GL --> PO
    GL --> CN
    GL --> CO
    GL --> Storage
    
    UPN["_update_policy_network()"]
    UVN["_update_value_network()"]
    
    GL --> UPN
    GL --> UVN
    
    UPN --> PN
    UPN --> PO
    UVN --> CN
    UVN --> CO
```

**Key Methods:**

| Method | Purpose | Lines |
|--------|---------|-------|
| `step()` | Triggers learning when enough data collected | 520-530 |
| `received_item_from_queue()` | Processes transitions from actors | 536-547 |
| `_learn()` | Orchestrates K update epochs | 553-570 |
| `_update_policy_network()` | Updates policy with clipped objective | 572-584 |
| `_update_value_network()` | Updates critic with MSE loss | 586-598 |
| `_calc_policy_loss()` | Computes policy gradient loss + entropy | 600-647 |
| `_calc_value_loss()` | Computes state-value loss | 649-672 |
| `_compute_returns_and_advantages()` | Computes GAE advantages | 674-705 |

Sources: [deep_rl_zoo/ppo/agent.py:440-723]()

---

### Network Architectures

**Gaussian Policy Network** [deep_rl_zoo/networks/policy.py]():

```mermaid
graph LR
    Input["State Vector<br/>[batch, state_dim]"]
    
    Hidden1["Linear Layer<br/>state_dim → hidden_size"]
    Tanh1["Tanh Activation"]
    
    Hidden2["Linear Layer<br/>hidden_size → hidden_size"]
    Tanh2["Tanh Activation"]
    
    MuHead["Linear Layer<br/>hidden_size → action_dim"]
    TanhMu["Tanh Activation"]
    
    SigmaHead["Linear Layer<br/>hidden_size → action_dim"]
    SoftplusSigma["Softplus Activation"]
    
    Mu["μ (mean)<br/>[batch, action_dim]"]
    Sigma["σ (std dev)<br/>[batch, action_dim]"]
    
    Input --> Hidden1 --> Tanh1 --> Hidden2 --> Tanh2
    Tanh2 --> MuHead --> TanhMu --> Mu
    Tanh2 --> SigmaHead --> SoftplusSigma --> Sigma
```

The policy network outputs two separate heads:
- **Mean (μ)**: Passed through Tanh to bound actions
- **Standard Deviation (σ)**: Passed through Softplus to ensure positivity

**Gaussian Critic Network** [deep_rl_zoo/networks/policy.py]():

```mermaid
graph LR
    Input["State Vector<br/>[batch, state_dim]"]
    
    Hidden1["Linear Layer<br/>state_dim → hidden_size"]
    Tanh1["Tanh Activation"]
    
    Hidden2["Linear Layer<br/>hidden_size → hidden_size"]
    Tanh2["Tanh Activation"]
    
    Output["Linear Layer<br/>hidden_size → 1"]
    
    Value["V(s)<br/>[batch, 1]"]
    
    Input --> Hidden1 --> Tanh1 --> Hidden2 --> Tanh2 --> Output --> Value
```

The critic is a standard MLP that estimates state values for GAE computation.

Sources: [deep_rl_zoo/networks/policy.py](), [deep_rl_zoo/ppo/run_continuous.py:109-113]()

---

## Training Pipeline

### Distributed Actor-Learner Architecture

Continuous PPO uses the same distributed architecture as discrete PPO, with multiple actors collecting experience in parallel and a central learner performing updates.

```mermaid
graph TB
    subgraph "Main Process"
        Main["main()<br/>run_continuous.py"]
        MainLoop["main_loop.run_parallel_training_iterations()"]
    end
    
    subgraph "Actor Processes"
        A1["GaussianActor 0<br/>Env: Humanoid-v4"]
        A2["GaussianActor 1<br/>Env: Humanoid-v4"]
        AN["GaussianActor N-1<br/>Env: Humanoid-v4"]
        
        PN1["Local Policy Network Copy"]
        PN2["Local Policy Network Copy"]
        PNN["Local Policy Network Copy"]
        
        A1 --> PN1
        A2 --> PN2
        AN --> PNN
    end
    
    subgraph "Learner Process"
        GL["GaussianLearner"]
        MasterPolicy["Master Policy Network"]
        MasterCritic["Master Critic Network"]
        
        GL --> MasterPolicy
        GL --> MasterCritic
    end
    
    subgraph "Communication"
        Queue["multiprocessing.Queue<br/>Transition batches"]
        Params["manager.dict<br/>{'policy_network': state_dict}"]
    end
    
    Main --> MainLoop
    MainLoop --> A1
    MainLoop --> A2
    MainLoop --> AN
    MainLoop --> GL
    
    PN1 -->|"Collect unroll"| Queue
    PN2 -->|"Collect unroll"| Queue
    PNN -->|"Collect unroll"| Queue
    
    Queue --> GL
    
    MasterPolicy -->|"Update params"| Params
    Params -.->|"Sync periodically"| PN1
    Params -.->|"Sync periodically"| PN2
    Params -.->|"Sync periodically"| PNN
```

Sources: [deep_rl_zoo/ppo/run_continuous.py:79-197](), [deep_rl_zoo/main_loop.py]()

---

### Data Collection and Processing

**Actor Collection Process** [deep_rl_zoo/ppo/agent.py:96-124]():

Each actor collects unroll sequences of length `unroll_length` (typically 1024 steps):

```mermaid
sequenceDiagram
    participant Env
    participant Actor as GaussianActor
    participant Network as PolicyNetwork
    participant Queue as Data Queue
    
    loop Until unroll_length reached
        Env->>Actor: timestep (s_t, r_t, done)
        Actor->>Network: Forward(s_t)
        Network->>Actor: μ_t, σ_t
        Actor->>Actor: Sample a_t ~ N(μ_t, σ_t)
        Actor->>Actor: Compute log_prob(a_t)
        Actor->>Env: Execute a_t
        Actor->>Actor: Store (s_t, a_t, log_prob, r_t, s_t+1, done)
    end
    
    Actor->>Queue: Send unroll sequence
    Actor->>Actor: Sync network weights from learner
```

**Learner Processing** [deep_rl_zoo/ppo/agent.py:536-547]():

When learner receives unroll sequences:

1. **Unpack Transitions**: Extract `s_t, a_t, logprob_a_t, r_t, s_tp1, done_tp1`
2. **Compute Returns**: Use critic network to estimate values
3. **Compute GAE Advantages**: Apply truncated GAE formula [deep_rl_zoo/ppo/agent.py:674-705]()
4. **Store Processed Data**: Keep `(s_t, a_t, logprob_a_t, returns_t, advantage_t)` for training

Sources: [deep_rl_zoo/ppo/agent.py:536-547](), [deep_rl_zoo/ppo/agent.py:674-705]()

---

### Loss Computation

The continuous PPO learner computes losses separately for policy and value networks.

**Policy Loss** [deep_rl_zoo/ppo/agent.py:600-647]():

```mermaid
graph TB
    Input["Batch: (s_t, a_t, behavior_logprob_a_t, advantage_t)"]
    
    Forward["PolicyNetwork(s_t)<br/>→ μ_t, σ_t"]
    Dist["Create Normal(μ_t, σ_t)"]
    
    LogProb["Compute log_prob(a_t)<br/>Sum over action dims"]
    Ratio["ratio = exp(log_prob - behavior_logprob)"]
    
    ClipLoss["ClippedSurrogateLoss<br/>min(ratio·A, clip(ratio, 1-ε, 1+ε)·A)"]
    Entropy["Entropy = -Σ p log p"]
    
    TotalLoss["Loss = -(policy_loss + α·entropy)"]
    
    Input --> Forward
    Forward --> Dist
    Dist --> LogProb
    LogProb --> Ratio
    Ratio --> ClipLoss
    Dist --> Entropy
    ClipLoss --> TotalLoss
    Entropy --> TotalLoss
```

**Key Implementation Details:**

Line 628: `pi_logprob_a_t = pi_dist_t.log_prob(a_t).sum(axis=-1)`
- Computes log probability for each action dimension
- Sums to get total log probability for the action vector

Line 629: `ratio = torch.exp(pi_logprob_a_t - behavior_logprob_a_t)`
- Importance sampling ratio between current and behavior policy

Line 633: `policy_loss = rl.clipped_surrogate_gradient_loss(ratio, advantage_t, self.clip_epsilon).loss`
- Applies PPO's clipped objective

**Value Loss** [deep_rl_zoo/ppo/agent.py:649-672]():

```mermaid
graph TB
    Input["Batch: (s_t, returns_t)"]
    Forward["CriticNetwork(s_t)<br/>→ V_t"]
    MSE["MSE Loss<br/>(returns_t - V_t)²"]
    Mean["Mean over batch"]
    
    Input --> Forward
    Forward --> MSE
    MSE --> Mean
```

Line 664: `value_loss = rl.value_loss(returns_t, v_t).loss`
- Simple MSE between predicted values and computed returns

Sources: [deep_rl_zoo/ppo/agent.py:600-647](), [deep_rl_zoo/ppo/agent.py:649-672]()

---

### Update Procedure

The learner performs K update epochs (typically 4) over collected data [deep_rl_zoo/ppo/agent.py:553-570]():

```mermaid
graph TD
    Start["Collected total_unroll_length transitions"]
    
    EpochLoop["For k in range(update_k)"]
    ShuffleBatch["Shuffle and split into mini-batches<br/>batch_size = min(512, total_unroll_length/4)"]
    
    PolicyUpdate["Update Policy Network:<br/>1. Compute policy loss<br/>2. Backward pass<br/>3. Clip gradients<br/>4. Optimizer step"]
    
    ValueUpdate["Update Value Network:<br/>1. Compute value loss<br/>2. Backward pass<br/>3. Clip gradients<br/>4. Optimizer step"]
    
    NextBatch{More batches?}
    NextEpoch{More epochs?}
    
    SyncParams["Sync policy parameters<br/>to shared_params dict"]
    End["Discard old samples"]
    
    Start --> EpochLoop
    EpochLoop --> ShuffleBatch
    ShuffleBatch --> PolicyUpdate
    PolicyUpdate --> ValueUpdate
    ValueUpdate --> NextBatch
    NextBatch -->|Yes| PolicyUpdate
    NextBatch -->|No| NextEpoch
    NextEpoch -->|Yes| EpochLoop
    NextEpoch -->|No| SyncParams
    SyncParams --> End
```

**Important Implementation Notes:**

1. **Separate Optimizers**: Policy and critic use independent Adam optimizers [deep_rl_zoo/ppo/run_continuous.py:110-113]()
2. **Gradient Clipping**: Both networks apply gradient norm clipping [deep_rl_zoo/ppo/agent.py:577-582, 591-596]()
3. **Batch Processing**: Data shuffled and split into mini-batches each epoch [deep_rl_zoo/ppo/agent.py:559]()
4. **Parameter Sync**: Only policy parameters synced to actors (not critic) [deep_rl_zoo/ppo/agent.py:568]()

Sources: [deep_rl_zoo/ppo/agent.py:553-570](), [deep_rl_zoo/ppo/agent.py:572-598]()

---

## Evaluation

The `GaussianPolicyGreedyActor` is used for deterministic evaluation during training.

**Evaluation Actor** [deep_rl_zoo/greedy_actors.py:561-571]():

```mermaid
graph LR
    Timestep["Evaluation Timestep"]
    Network["Policy Network<br/>in eval mode"]
    Sample["Sample a_t ~ N(μ, σ)"]
    Action["Execute action"]
    
    Timestep --> Network
    Network -->|"μ, σ"| Sample
    Sample --> Action
```

Unlike training actors that explore, the evaluation actor:
- Uses the master policy network directly (no local copies)
- Samples from the learned distribution (not greedy mean)
- Runs on CPU to avoid GPU contention with learner

The evaluation runs periodically during training to measure policy performance on `num_eval_steps` steps [deep_rl_zoo/ppo/run_continuous.py:185-197]().

Sources: [deep_rl_zoo/greedy_actors.py:561-571](), [deep_rl_zoo/ppo/run_continuous.py:171-175]()

---

## Configuration and Usage

### Running Continuous PPO

**Command Line Example:**

```bash
python -m deep_rl_zoo.ppo.run_continuous \
  --environment_name=Humanoid-v4 \
  --num_actors=8 \
  --unroll_length=1024 \
  --update_k=4 \
  --learning_rate=0.0003 \
  --baseline_learning_rate=0.0003 \
  --discount=0.99 \
  --gae_lambda=0.95 \
  --entropy_coef=0.0025 \
  --clip_epsilon_begin_value=0.12 \
  --clip_epsilon_end_value=0.02 \
  --hidden_size=64 \
  --num_iterations=1 \
  --num_train_steps=5000000 \
  --seed=1
```

### Key Hyperparameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `environment_name` | `Humanoid-v4` | MuJoCo continuous control task |
| `num_actors` | 8 | Number of parallel data collection actors |
| `unroll_length` | 1024 | Rollout length per actor before update |
| `update_k` | 4 | Number of update epochs over collected data |
| `learning_rate` | 0.0003 | Policy network learning rate |
| `baseline_learning_rate` | 0.0003 | Critic network learning rate |
| `discount` | 0.99 | Discount factor γ |
| `gae_lambda` | 0.95 | GAE parameter λ |
| `entropy_coef` | 0.0025 | Entropy regularization coefficient |
| `clip_epsilon_begin_value` | 0.12 | Initial clipping parameter ε |
| `clip_epsilon_end_value` | 0.02 | Final clipping parameter ε (annealed) |
| `hidden_size` | 64 | Hidden layer size for policy and critic MLPs |
| `clip_grad` | `True` | Enable gradient clipping |
| `max_grad_norm` | 1.0 | Maximum gradient norm |

**Supported Environments** [deep_rl_zoo/ppo/run_continuous.py:44-48]():
- `Hopper-v4`
- `HalfCheetah-v4`
- `Humanoid-v4`
- `Swimmer-v4`
- `Walker2d-v4`

### Initialization Flow

```mermaid
graph TD
    Start["main() entry point"]
    
    Env["Create environment_builder<br/>gym_env.create_continuous_environment()"]
    
    Networks["Instantiate Networks:<br/>- GaussianActorMlpNet<br/>- GaussianCriticMlpNet"]
    
    Optimizers["Create Optimizers:<br/>- policy_optimizer (Adam)<br/>- critic_optimizer (Adam)"]
    
    Scheduler["Create LinearSchedule<br/>for clip_epsilon decay"]
    
    Queue["Create multiprocessing.Queue<br/>for transitions"]
    
    Params["Create shared_params dict<br/>manager.dict()"]
    
    Learner["Instantiate GaussianLearner<br/>with policy & critic"]
    
    Actors["Instantiate GaussianActor instances<br/>with local network copies"]
    
    Eval["Create GaussianPolicyGreedyActor<br/>for evaluation"]
    
    Checkpoint["Setup PyTorchCheckpoint<br/>register policy_network"]
    
    Train["Call run_parallel_training_iterations()"]
    
    Start --> Env
    Env --> Networks
    Networks --> Optimizers
    Optimizers --> Scheduler
    Scheduler --> Queue
    Queue --> Params
    Params --> Learner
    Learner --> Actors
    Actors --> Eval
    Eval --> Checkpoint
    Checkpoint --> Train
```

Sources: [deep_rl_zoo/ppo/run_continuous.py:79-197]()

---

## Implementation Summary

**File Structure:**
- [deep_rl_zoo/ppo/agent.py:424-723]() - `GaussianActor` and `GaussianLearner` classes
- [deep_rl_zoo/ppo/run_continuous.py:1-204]() - Training entry point and configuration
- [deep_rl_zoo/greedy_actors.py:561-571]() - `GaussianPolicyGreedyActor` for evaluation
- [deep_rl_zoo/networks/policy.py]() - `GaussianActorMlpNet` and `GaussianCriticMlpNet` network architectures

**Key Design Decisions:**

1. **Separation of Policy and Critic**: Unlike discrete PPO's combined network, continuous PPO uses separate networks to allow independent optimization and potentially different learning rates.

2. **Action Distribution**: The Gaussian distribution is parameterized by mean and standard deviation outputs, with Tanh and Softplus activations to ensure valid ranges.

3. **Log Probability Summation**: For vector actions, log probabilities are summed over dimensions (line 435 in actor, line 628 in learner) to get a scalar for the importance sampling ratio.

4. **Dual Update Process**: Policy and critic updates happen sequentially in separate backward passes, allowing different gradient clipping and optimization strategies.

5. **Same Core Algorithm**: Despite architectural differences, the algorithm maintains PPO's core components: clipped surrogate objective, GAE advantages, and distributed actor-learner pattern.

Sources: [deep_rl_zoo/ppo/agent.py:424-723](), [deep_rl_zoo/ppo/run_continuous.py:1-204]()

---

