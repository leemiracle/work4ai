<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · page 4 Policy-Based Algorithms · fetched 2026-12-07 -->

# Policy-Based Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/greedy_actors.py](deep_rl_zoo/greedy_actors.py)
- [deep_rl_zoo/impala/agent.py](deep_rl_zoo/impala/agent.py)
- [deep_rl_zoo/policy_gradient.py](deep_rl_zoo/policy_gradient.py)
- [deep_rl_zoo/ppo/agent.py](deep_rl_zoo/ppo/agent.py)
- [deep_rl_zoo/ppo/run_classic.py](deep_rl_zoo/ppo/run_classic.py)
- [deep_rl_zoo/ppo/run_continuous.py](deep_rl_zoo/ppo/run_continuous.py)
- [deep_rl_zoo/ppo_icm/run_classic.py](deep_rl_zoo/ppo_icm/run_classic.py)
- [deep_rl_zoo/ppo_rnd/agent.py](deep_rl_zoo/ppo_rnd/agent.py)

</details>



This document provides an overview of policy-based reinforcement learning algorithms implemented in Deep RL Zoo. Policy-based methods directly optimize a parameterized policy to maximize expected return, in contrast to value-based methods that learn action-value functions.

For value-based algorithms (DQN, Double DQN, etc.), see [Value-Based Algorithms](#3). For exploration-enhanced variants (PPO-ICM, PPO-RND), see [Exploration-Enhanced Algorithms](#5).

---

## Introduction to Policy-Based Methods

Policy-based algorithms optimize a policy $\pi_\theta(a|s)$ directly by computing gradients of the expected return with respect to policy parameters $\theta$. The fundamental approach uses the **policy gradient theorem**, which provides an unbiased gradient estimator for the objective function $J(\theta) = \mathbb{E}_{\tau \sim \pi_\theta}[R(\tau)]$.

### Key Advantages

| Feature | Description |
|---------|-------------|
| **Continuous Actions** | Natural support for continuous action spaces using Gaussian or other continuous distributions |
| **Stochastic Policies** | Can learn stochastic optimal policies (important for partially observable environments) |
| **Stability** | Often more stable than value-based methods on continuous control tasks |
| **Direct Optimization** | Directly optimizes the objective of interest (expected return) |

### Algorithms Implemented

The repository implements the following policy-based algorithms:

| Algorithm | Type | Key Feature | Section |
|-----------|------|-------------|---------|
| **PPO** | Actor-Critic | Clipped surrogate objective for stable updates | [4.1](#4.1) |
| **IMPALA** | Actor-Critic | V-trace correction for off-policy learning | [4.2](#4.2) |
| **A2C** | Actor-Critic | Advantage Actor-Critic with synchronous updates | [4.3](#4.3) |
| **REINFORCE** | Policy Gradient | Monte Carlo policy gradient | [4.3](#4.3) |
| **SAC** | Off-Policy AC | Soft Actor-Critic for continuous control | [4.3](#4.3) |

Sources: [deep_rl_zoo/ppo/agent.py:1-422](), [deep_rl_zoo/impala/agent.py:1-428](), [deep_rl_zoo/policy_gradient.py:1-167]()

---

## Core Policy Gradient Infrastructure

The `policy_gradient.py` module provides foundational loss functions used across all policy-based algorithms.

```mermaid
graph TB
    subgraph "deep_rl_zoo/policy_gradient.py"
        PGLoss["policy_gradient_loss()<br/>Line 92-133"]
        ClippedLoss["clipped_surrogate_gradient_loss()<br/>Line 136-166"]
        ValueLoss["value_loss()<br/>Line 34-59"]
        EntropyLoss["entropy_loss()<br/>Line 62-89"]
    end
    
    subgraph "Usage by Algorithms"
        PPO["PPO Learner<br/>ppo/agent.py:316-368"]
        PPOICM["PPO-ICM Learner<br/>ppo_icm/agent.py"]
        PPORND["PPO-RND Learner<br/>ppo_rnd/agent.py:394-462"]
        IMPALA["IMPALA Learner<br/>impala/agent.py:332-415"]
    end
    
    PGLoss --> IMPALA
    ClippedLoss --> PPO
    ClippedLoss --> PPOICM
    ClippedLoss --> PPORND
    ValueLoss --> PPO
    ValueLoss --> PPOICM
    ValueLoss --> PPORND
    ValueLoss --> IMPALA
    EntropyLoss --> IMPALA
```

**Policy Gradient Loss Functions**

### Policy Gradient Loss

The basic policy gradient loss computes the log-likelihood weighted by advantages:

$$L_\text{PG} = \mathbb{E}[\log \pi_\theta(a_t|s_t) \cdot A_t]$$

Implementation: [deep_rl_zoo/policy_gradient.py:92-133]()

**Key inputs:**
- `logits_t`: Raw action preferences $[B, \text{action\_dim}]$ or $[T, B, \text{action\_dim}]$
- `a_t`: Sampled actions $[B]$ or $[T, B]$
- `adv_t`: Advantage estimates $[B]$ or $[T, B]$

### Clipped Surrogate Gradient Loss (PPO)

PPO's clipped objective prevents excessively large policy updates:

$$L_\text{CLIP}(θ) = \min(r_t(\theta)\hat{A}_t, \text{clip}(r_t(\theta), 1-\epsilon, 1+\epsilon)\hat{A}_t)$$

where $r_t(\theta) = \frac{\pi_\theta(a_t|s_t)}{\pi_{\theta_\text{old}}(a_t|s_t)}$

Implementation: [deep_rl_zoo/policy_gradient.py:136-166]()

**Key inputs:**
- `prob_ratios_t`: Importance sampling ratios $r_t(\theta)$ $[B]$
- `adv_t`: Advantage estimates $[B]$
- `epsilon`: Clipping parameter (typically 0.1-0.2)

### Value Loss

Mean squared error between value predictions and target returns:

$$L_\text{value} = \frac{1}{2}(V_\theta(s_t) - G_t)^2$$

Implementation: [deep_rl_zoo/policy_gradient.py:34-59]()

### Entropy Regularization

Entropy bonus encourages exploration:

$$L_\text{entropy} = -\sum_a \pi_\theta(a|s)\log\pi_\theta(a|s)$$

Implementation: [deep_rl_zoo/policy_gradient.py:62-89]()

Sources: [deep_rl_zoo/policy_gradient.py:1-167]()

---

## Actor-Critic Architecture

Actor-critic methods combine policy optimization (actor) with value function approximation (critic). The critic estimates state values to compute advantage functions, reducing gradient variance.

```mermaid
graph LR
    subgraph "Network Outputs"
        State["State s_t"]
        
        subgraph "Actor Component"
            PolicyLogits["pi_logits<br/>Action probabilities"]
        end
        
        subgraph "Critic Component"
            ValueEst["value<br/>State value V(s_t)"]
        end
    end
    
    subgraph "Learning Process"
        Sample["Sample action<br/>a_t ~ π(·|s_t)"]
        Execute["Execute & observe<br/>r_t, s_t+1"]
        
        subgraph "Advantage Computation"
            GAE["GAE Advantage<br/>multistep.truncated_generalized_advantage_estimation()"]
            TDError["TD Error<br/>δ_t = r_t + γV(s_t+1) - V(s_t)"]
        end
        
        subgraph "Loss Computation"
            ActorLoss["Actor Loss<br/>Policy gradient or clipped"]
            CriticLoss["Critic Loss<br/>value_loss()"]
            Combined["Combined Loss<br/>-L_actor + coef*L_critic"]
        end
    end
    
    State --> PolicyLogits
    State --> ValueEst
    PolicyLogits --> Sample
    Sample --> Execute
    Execute --> GAE
    ValueEst --> GAE
    GAE --> ActorLoss
    Execute --> CriticLoss
    ValueEst --> CriticLoss
    ActorLoss --> Combined
    CriticLoss --> Combined
```

### Network Architectures

Policy-based algorithms use networks from [deep_rl_zoo/networks/policy.py]():

| Network Class | Input Type | Output Type | Use Case |
|--------------|------------|-------------|----------|
| `ActorCriticMlpNet` | Vector states | Discrete actions + value | Classic control (CartPole, etc.) |
| `ActorCriticConvNet` | Image states | Discrete actions + value | Atari games |
| `GaussianActorMlpNet` | Vector states | Continuous actions (μ, σ) | Continuous control |
| `GaussianCriticMlpNet` | Vector states | Value only | Continuous control critic |
| `ImpalaActorCriticNet` | Images + LSTM | Actions + value | IMPALA with recurrence |
| `RndActorCriticNet` | Images | Actions + dual values | PPO-RND (ext/int rewards) |

### Generalized Advantage Estimation (GAE)

Most algorithms use GAE (Schulman et al., 2016) to compute advantages:

$$A_t^{\text{GAE}(\gamma,\lambda)} = \sum_{l=0}^{\infty}(\gamma\lambda)^l \delta_{t+l}$$

where $\delta_t = r_t + \gamma V(s_{t+1}) - V(s_t)$ is the TD error.

Implementation: [deep_rl_zoo/multistep.py]() provides `truncated_generalized_advantage_estimation()` used by:
- PPO: [deep_rl_zoo/ppo/agent.py:391-393]()
- PPO-ICM: [deep_rl_zoo/ppo_icm/agent.py]()
- PPO-RND: [deep_rl_zoo/ppo_rnd/agent.py:510]()

Sources: [deep_rl_zoo/ppo/agent.py:370-403](), [deep_rl_zoo/networks/policy.py]()

---

## Distributed Actor-Learner Pattern

Advanced policy-based algorithms (PPO, IMPALA) use a distributed architecture with parallel actors collecting experience and a central learner performing updates.

```mermaid
graph TB
    subgraph "Main Process"
        Main["main() Entry Point<br/>run_classic.py or run_atari.py"]
        Setup["Setup:<br/>- Create networks<br/>- Create multiprocessing.Queue<br/>- Create manager.dict()"]
    end
    
    subgraph "Actor Processes (Parallel)"
        Actor1["Actor(rank=0)<br/>ppo/agent.py:50-160"]
        Actor2["Actor(rank=1)"]
        ActorN["Actor(rank=N-1)"]
        
        Env1["Environment 1"]
        Env2["Environment 2"]
        EnvN["Environment N"]
    end
    
    subgraph "Learner Process (Single)"
        Learner["Learner<br/>ppo/agent.py:162-421"]
        PolicyNet["policy_network<br/>Trainable parameters"]
        Optimizer["policy_optimizer<br/>Adam optimizer"]
    end
    
    subgraph "Communication"
        Queue["multiprocessing.Queue<br/>data_queue"]
        SharedDict["manager.dict()<br/>shared_params"]
    end
    
    Main --> Setup
    Setup --> Actor1
    Setup --> Actor2
    Setup --> ActorN
    Setup --> Learner
    
    Actor1 <--> Env1
    Actor2 <--> Env2
    ActorN <--> EnvN
    
    Actor1 -->|"Put unroll_sequence"| Queue
    Actor2 -->|"Put unroll_sequence"| Queue
    ActorN -->|"Put unroll_sequence"| Queue
    
    Queue -->|"Get transitions"| Learner
    
    Learner --> PolicyNet
    Learner --> Optimizer
    
    PolicyNet -->|"get_policy_state_dict()"| SharedDict
    SharedDict -->|"Sync weights"| Actor1
    SharedDict -->|"Sync weights"| Actor2
    SharedDict -->|"Sync weights"| ActorN
```

### Actor Implementation

Actors interact with environments and collect experience trajectories.

**PPO Actor** [deep_rl_zoo/ppo/agent.py:50-160]():

Key methods:
- `step(timestep)`: Select action, store transition, send unroll when complete
- `reset()`: Reset episodic state at episode boundaries
- `_choose_action(timestep)`: Sample action from policy distribution
- `_update_actor_network()`: Synchronize weights from shared parameters

**Unroll collection** [deep_rl_zoo/ppo/agent.py:96-124]():
```python
# Actors collect unroll_length transitions
if len(self._unroll_sequence) == self._unroll_length:
    self._queue.put(self._unroll_sequence)
    self._unroll_sequence = []
    self._update_actor_network()  # Sync weights after sending data
```

### Learner Implementation

The learner receives transitions, computes advantages, and updates the policy network.

**PPO Learner** [deep_rl_zoo/ppo/agent.py:162-421]():

Key methods:
- `step()`: Check if enough data collected, trigger learning
- `received_item_from_queue(unroll_sequences)`: Process actor data, compute returns/advantages
- `_learn()`: Iterate K epochs over collected data
- `_update(transitions)`: Compute loss, backprop, optimizer step
- `get_policy_state_dict()`: Publish updated parameters to actors

**Learning workflow** [deep_rl_zoo/ppo/agent.py:274-299]():
1. Wait until `total_unroll_length` transitions collected
2. Split data into mini-batches
3. Update for K epochs
4. Publish updated parameters to `shared_params`
5. Clear storage

### Continuous Action Variant

For continuous control, PPO uses separate policy and critic networks:

**GaussianLearner** [deep_rl_zoo/ppo/agent.py:440-723]():
- Separate `policy_network` (outputs μ, σ) and `critic_network` (outputs value)
- Separate optimizers for each network
- Policy loss uses Normal distribution log-probabilities
- Critic loss is standard MSE

Sources: [deep_rl_zoo/ppo/agent.py:50-724](), [deep_rl_zoo/ppo/run_classic.py:78-206](), [deep_rl_zoo/ppo/run_continuous.py:79-204]()

---

## PPO: Proximal Policy Optimization

PPO is the primary on-policy algorithm, using a clipped surrogate objective to prevent destructively large policy updates.

### Core Algorithm

**Clipped objective** [deep_rl_zoo/ppo/agent.py:343-349]():
```python
ratio = torch.exp(pi_logprob_a_t - behavior_logprob_a_t)
policy_loss = rl.clipped_surrogate_gradient_loss(
    ratio, advantage_t, self.clip_epsilon
).loss
```

**Total loss** [deep_rl_zoo/ppo/agent.py:360-361]():
```python
loss = -(policy_loss + self._entropy_coef * entropy_loss) + 
        self._value_coef * value_loss
```

### Key Hyperparameters

| Parameter | Typical Value | Purpose |
|-----------|--------------|---------|
| `clip_epsilon` | 0.1-0.2 (decayed) | Controls policy update magnitude |
| `gae_lambda` | 0.95 | GAE λ parameter for advantage estimation |
| `entropy_coef` | 0.001-0.01 | Entropy regularization weight |
| `value_coef` | 0.5 | Value loss weight |
| `update_k` | 4 | Number of epochs per batch of data |
| `unroll_length` | 128-1024 | Trajectory length per actor |

For detailed PPO implementation, see [PPO](#4.1).

Sources: [deep_rl_zoo/ppo/agent.py:162-421]()

---

## IMPALA: Importance Weighted Actor-Learner Architecture

IMPALA uses V-trace for off-policy correction, allowing higher throughput with potentially stale actor policies.

### V-trace Correction

IMPALA uses V-trace (Espeholt et al., 2018) to correct for off-policy data:

$$v_s = V(x_s) + \sum_{t=s}^{s+n-1} \gamma^{t-s} \left(\prod_{i=s}^{t-1}c_i\right) \delta_t V$$

where $c_i = \min(\bar{c}, \frac{\pi(a_i|x_i)}{\mu(a_i|x_i)})$ are truncated importance weights.

Implementation uses `vtrace.from_logits()` [deep_rl_zoo/impala/agent.py:387-395]()

### Key Differences from PPO

| Feature | PPO | IMPALA |
|---------|-----|--------|
| Policy Updates | On-policy (actors sync after every unroll) | Off-policy (actors rarely sync) |
| Advantage Estimation | GAE | V-trace |
| LSTM Support | Optional | Native (with hidden state management) |
| Throughput | Moderate | High |

### Network Input Structure

IMPALA networks require additional context [deep_rl_zoo/impala/agent.py:187-202]():
- Current state `s_t`
- Last action `a_tm1`
- Reward for last action `r_t`
- Done flag (for LSTM reset)
- LSTM hidden state (if using recurrence)

Packed into `ImpalaActorCriticNetworkInputs` [deep_rl_zoo/networks/policy.py]()

For detailed IMPALA implementation, see [IMPALA](#4.2).

Sources: [deep_rl_zoo/impala/agent.py:1-428](), [deep_rl_zoo/vtrace.py]()

---

## Algorithm Comparison

```mermaid
graph TB
    subgraph "Algorithm Characteristics"
        direction TB
        
        PPO["PPO<br/>- Clipped surrogate objective<br/>- On-policy<br/>- GAE advantages<br/>- High sample efficiency"]
        
        IMPALA["IMPALA<br/>- V-trace off-policy correction<br/>- High throughput<br/>- Optional LSTM<br/>- Distributed by design"]
        
        A2C["A2C<br/>- Advantage Actor-Critic<br/>- Synchronous updates<br/>- N-step returns<br/>- Simple baseline"]
        
        REINFORCE["REINFORCE<br/>- Monte Carlo policy gradient<br/>- High variance<br/>- No baseline<br/>- Educational baseline"]
        
        SAC["SAC<br/>- Soft Actor-Critic<br/>- Off-policy<br/>- Entropy regularization<br/>- Continuous control"]
    end
    
    subgraph "Use Cases"
        Atari["Atari Games<br/>Discrete actions, images"]
        Classic["Classic Control<br/>Discrete actions, vectors"]
        Continuous["Continuous Control<br/>Continuous actions"]
        HardExplore["Hard Exploration<br/>Sparse rewards"]
    end
    
    PPO --> Atari
    PPO --> Classic
    PPO --> Continuous
    PPO --> HardExplore
    
    IMPALA --> Atari
    A2C --> Classic
    REINFORCE --> Classic
    SAC --> Continuous
```

### When to Use Each Algorithm

| Algorithm | Best For | Avoid When |
|-----------|----------|------------|
| **PPO** | Most tasks, especially with sparse rewards | Need maximum sample efficiency |
| **IMPALA** | High-throughput training, distributed systems | Limited compute resources |
| **A2C** | Learning the basics, quick experiments | Production systems |
| **REINFORCE** | Educational purposes, simple problems | Any serious application |
| **SAC** | Continuous control with dense rewards | Discrete actions |

Sources: [deep_rl_zoo/ppo/run_classic.py:78-206](), [deep_rl_zoo/ppo/run_continuous.py:79-204](), [deep_rl_zoo/impala/agent.py:1-428]()

---

## Evaluation with Greedy Actors

Policy-based algorithms use specialized greedy actors for evaluation that sample from the learned policy without exploration noise.

```mermaid
graph TB
    subgraph "Greedy Actor Classes"
        PolicyGreedy["PolicyGreedyActor<br/>greedy_actors.py:438-484"]
        GaussianGreedy["GaussianPolicyGreedyActor<br/>greedy_actors.py:561-571"]
        ImpalaGreedy["ImpalaGreedyActor<br/>greedy_actors.py:486-559"]
    end
    
    subgraph "Usage"
        PPOEval["PPO Evaluation<br/>run_classic.py:173-177"]
        PPOContEval["PPO Continuous<br/>run_continuous.py:171-175"]
        ImpalaEval["IMPALA Evaluation"]
    end
    
    subgraph "Sampling Strategy"
        Categorical["Categorical Distribution<br/>Sample from π(a|s)"]
        Gaussian["Gaussian Distribution<br/>Sample from N(μ, σ)"]
        Deterministic["Deterministic<br/>argmax π(a|s)"]
    end
    
    PolicyGreedy --> PPOEval
    GaussianGreedy --> PPOContEval
    ImpalaGreedy --> ImpalaEval
    
    PolicyGreedy --> Categorical
    GaussianGreedy --> Gaussian
    ImpalaGreedy --> Categorical
```

### PolicyGreedyActor

Used for discrete action spaces [deep_rl_zoo/greedy_actors.py:438-484]():

**Key method** `_select_action()` [deep_rl_zoo/greedy_actors.py:466-478]():
```python
s_t = torch.tensor(timestep.observation[None, ...])
pi_logits_t = self._network(s_t).pi_logits
a_t = distributions.categorical_distribution(pi_logits_t).sample()
return a_t.cpu().item()
```

### GaussianPolicyGreedyActor

Used for continuous action spaces [deep_rl_zoo/greedy_actors.py:561-571]():

**Key method** `_select_action()` [deep_rl_zoo/greedy_actors.py:565-571]():
```python
s_t = torch.tensor(timestep.observation[None, ...])
pi_mu, pi_sigma = self._network(s_t)
a_t = distributions.normal_distribution(pi_mu, pi_sigma).sample()
return a_t.squeeze(0).cpu().numpy()
```

### ImpalaGreedyActor

Special handling for IMPALA's additional context requirements [deep_rl_zoo/greedy_actors.py:486-559]():
- Maintains last action and LSTM hidden state
- Constructs `ImpalaActorCriticNetworkInputs` with full context
- Resets hidden state at episode boundaries

Sources: [deep_rl_zoo/greedy_actors.py:438-571]()

---

## Training Workflow

The complete training workflow integrates actors, learners, and evaluation:

```mermaid
graph TB
    subgraph "Entry Point"
        RunScript["run_classic.py or run_atari.py<br/>main() function"]
    end
    
    subgraph "Initialization"
        CreateEnv["Create environments<br/>gym_env.create_*_environment()"]
        CreateNet["Create networks<br/>ActorCriticMlpNet, etc."]
        CreateActors["Create actor instances<br/>agent.Actor() x N"]
        CreateLearner["Create learner instance<br/>agent.Learner()"]
        CreateQueue["Create data_queue<br/>multiprocessing.Queue()"]
        CreateShared["Create shared_params<br/>manager.dict()"]
    end
    
    subgraph "Training Loop"
        MainLoop["main_loop.run_parallel_training_iterations()"]
        
        subgraph "Actor Loop (Parallel)"
            ActorStep["actor.step(timestep)"]
            ActorSend["Send unroll to queue"]
            ActorSync["Sync weights from shared_params"]
        end
        
        subgraph "Learner Loop (Single)"
            LearnerRecv["received_item_from_queue()"]
            LearnerStep["learner.step()"]
            LearnerUpdate["Update networks"]
            LearnerPublish["Publish to shared_params"]
        end
        
        subgraph "Evaluation"
            EvalLoop["Periodic evaluation"]
            EvalAgent["eval_agent.step()"]
            EvalStats["Log statistics"]
        end
    end
    
    subgraph "Monitoring"
        Trackers["trackers.py<br/>Episode and step tracking"]
        TensorBoard["TensorBoard logging"]
        Checkpoint["checkpoint.py<br/>Save/load models"]
    end
    
    RunScript --> CreateEnv
    CreateEnv --> CreateNet
    CreateNet --> CreateActors
    CreateNet --> CreateLearner
    RunScript --> CreateQueue
    RunScript --> CreateShared
    
    CreateActors --> MainLoop
    CreateLearner --> MainLoop
    CreateQueue --> MainLoop
    CreateShared --> MainLoop
    
    MainLoop --> ActorStep
    ActorStep --> ActorSend
    ActorSend --> ActorSync
    
    ActorSend --> LearnerRecv
    LearnerRecv --> LearnerStep
    LearnerStep --> LearnerUpdate
    LearnerUpdate --> LearnerPublish
    LearnerPublish --> ActorSync
    
    MainLoop --> EvalLoop
    EvalLoop --> EvalAgent
    EvalAgent --> EvalStats
    
    EvalStats --> Trackers
    Trackers --> TensorBoard
    MainLoop --> Checkpoint
```

### Training Orchestration

The main training loop is in [deep_rl_zoo/main_loop.py]():

**Parallel training** [deep_rl_zoo/main_loop.py]() `run_parallel_training_iterations()`:
1. Spawn actor processes (each with own environment)
2. Run learner in main process
3. Actors collect and send trajectories via queue
4. Learner receives, processes, updates, publishes
5. Periodic evaluation with greedy actor
6. Checkpoint saving and statistics logging

### Configuration Example (PPO Classic)

[deep_rl_zoo/ppo/run_classic.py:78-206]():
```python
# Create networks
policy_network = ActorCriticMlpNet(state_dim=state_dim, action_dim=action_dim)
policy_optimizer = torch.optim.Adam(policy_network.parameters(), lr=0.0003)

# Create learner
learner_agent = agent.Learner(
    policy_network=policy_network,
    policy_optimizer=policy_optimizer,
    clip_epsilon=clip_epsilon_scheduler,
    discount=0.99,
    gae_lambda=0.95,
    total_unroll_length=unroll_length * num_actors,
    update_k=4,
    entropy_coef=0.0025,
    value_coef=0.5,
    device=runtime_device,
    shared_params=shared_params,
)

# Create actors
actors = [
    agent.Actor(
        rank=i,
        data_queue=data_queue,
        policy_network=copy.deepcopy(policy_network),
        unroll_length=unroll_length,
        device=actor_devices[i],
        shared_params=shared_params,
    )
    for i in range(num_actors)
]

# Run training
main_loop.run_parallel_training_iterations(
    learner_agent=learner_agent,
    actors=actors,
    actor_envs=actor_envs,
    data_queue=data_queue,
    ...
)
```

Sources: [deep_rl_zoo/ppo/run_classic.py:78-206](), [deep_rl_zoo/main_loop.py]()

---

## Summary

Policy-based algorithms in Deep RL Zoo share common infrastructure:

| Component | Location | Purpose |
|-----------|----------|---------|
| **Core losses** | `policy_gradient.py` | Policy gradient, clipped surrogate, value, entropy |
| **Networks** | `networks/policy.py` | Actor-critic architectures for various input types |
| **Actor class** | Algorithm-specific `agent.py` | Environment interaction, trajectory collection |
| **Learner class** | Algorithm-specific `agent.py` | Network updates, advantage computation |
| **Evaluation** | `greedy_actors.py` | Greedy actors for policy evaluation |
| **Orchestration** | `main_loop.py` | Parallel actor-learner coordination |

The distributed actor-learner pattern enables efficient parallel data collection while maintaining stable centralized learning. PPO and IMPALA are the primary production algorithms, with PPO recommended for most use cases due to its stability and sample efficiency.

For specific algorithm details:
- PPO implementation: [PPO](#4.1)
- IMPALA implementation: [IMPALA](#4.2)
- Other methods (A2C, REINFORCE, SAC): [Other Policy Gradient Methods](#4.3)

Sources: [deep_rl_zoo/policy_gradient.py:1-167](), [deep_rl_zoo/ppo/agent.py:1-724](), [deep_rl_zoo/impala/agent.py:1-428](), [deep_rl_zoo/greedy_actors.py:438-571]()

---

