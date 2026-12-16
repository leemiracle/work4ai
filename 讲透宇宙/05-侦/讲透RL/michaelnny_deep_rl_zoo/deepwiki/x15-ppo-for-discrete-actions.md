<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page PPO for Discrete Actions · fetched 2026-12-07 -->

# PPO for Discrete Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/ppo/run_classic.py](deep_rl_zoo/ppo/run_classic.py)
- [deep_rl_zoo/ppo_icm/run_classic.py](deep_rl_zoo/ppo_icm/run_classic.py)

</details>



## Purpose and Scope

This page documents the implementation of Proximal Policy Optimization (PPO) for discrete action spaces in the Deep RL Zoo repository. PPO is a policy gradient algorithm that uses a clipped surrogate objective to ensure stable learning. This implementation supports both classic control tasks (using MLP networks) and Atari games (using CNN networks) with discrete action spaces.

For PPO with continuous actions, see [PPO for Continuous Actions](#4.1.2). For a general overview of PPO and its variants, see [PPO](#4.1). For exploration-enhanced variants of PPO, see [PPO-ICM](#5.1) and [PPO-RND](#5.2).

**Sources:** [deep_rl_zoo/ppo/run_classic.py:15-19]()

## Architecture Overview

PPO for discrete actions uses a distributed actor-learner architecture where multiple actor processes collect experience in parallel and send it to a centralized learner for optimization. The policy is represented by an actor-critic network that outputs both action probabilities (via categorical distribution) and state values.

### Distributed Training Architecture

```mermaid
graph TB
    subgraph "Main Process"
        Main["main()<br/>run_classic.py"]
        MainLoop["main_loop.run_parallel_training_iterations"]
        SharedParams["manager.dict()<br/>{'policy_network': params}"]
        DataQueue["multiprocessing.Queue<br/>maxsize=num_actors"]
    end
    
    subgraph "Learner Process"
        Learner["agent.Learner"]
        PolicyNet["ActorCriticMlpNet<br/>or ActorCriticConvNet"]
        Optimizer["torch.optim.Adam"]
        
        Learner --> PolicyNet
        Learner --> Optimizer
    end
    
    subgraph "Actor Processes (Parallel)"
        Actor1["agent.Actor<br/>rank=0"]
        Actor2["agent.Actor<br/>rank=1"]
        ActorN["agent.Actor<br/>rank=N-1"]
        
        Env1["gym.Env<br/>instance 1"]
        Env2["gym.Env<br/>instance 2"]
        EnvN["gym.Env<br/>instance N"]
        
        LocalNet1["Local PolicyNet<br/>copy 1"]
        LocalNet2["Local PolicyNet<br/>copy 2"]
        LocalNetN["Local PolicyNet<br/>copy N"]
        
        Actor1 --> Env1
        Actor1 --> LocalNet1
        Actor2 --> Env2
        Actor2 --> LocalNet2
        ActorN --> EnvN
        ActorN --> LocalNetN
    end
    
    Main --> MainLoop
    MainLoop --> Learner
    MainLoop --> Actor1
    MainLoop --> Actor2
    MainLoop --> ActorN
    
    Actor1 -->|"Transitions"| DataQueue
    Actor2 -->|"Transitions"| DataQueue
    ActorN -->|"Transitions"| DataQueue
    
    DataQueue -->|"Sample batch"| Learner
    
    Learner -->|"Update params"| SharedParams
    SharedParams -.->|"Sync weights"| LocalNet1
    SharedParams -.->|"Sync weights"| LocalNet2
    SharedParams -.->|"Sync weights"| LocalNetN
```

The architecture separates data collection (actors) from optimization (learner), enabling high-throughput parallel experience gathering while maintaining stable centralized learning.

**Sources:** [deep_rl_zoo/ppo/run_classic.py:127-170]()

## Neural Network Architecture

PPO for discrete actions uses an actor-critic network with a shared feature extractor and separate policy (actor) and value (critic) heads.

### Network Structure Diagram

```mermaid
graph LR
    subgraph "ActorCriticMlpNet (Classic Control)"
        Input1["State Vector<br/>[batch, state_dim]"]
        SharedMLP1["Shared MLP<br/>Linear layers + ReLU"]
        ActorHead1["Actor Head<br/>Linear → logits<br/>[batch, action_dim]"]
        CriticHead1["Critic Head<br/>Linear → value<br/>[batch, 1]"]
        
        Input1 --> SharedMLP1
        SharedMLP1 --> ActorHead1
        SharedMLP1 --> CriticHead1
    end
    
    subgraph "ActorCriticConvNet (Atari)"
        Input2["Image State<br/>[batch, C, H, W]"]
        CNN["NatureCnnBackboneNet<br/>Conv2d layers"]
        Flatten["Flatten"]
        SharedFC["Shared FC Layer"]
        ActorHead2["Actor Head<br/>Linear → logits<br/>[batch, action_dim]"]
        CriticHead2["Critic Head<br/>Linear → value<br/>[batch, 1]"]
        
        Input2 --> CNN
        CNN --> Flatten
        Flatten --> SharedFC
        SharedFC --> ActorHead2
        SharedFC --> CriticHead2
    end
    
    subgraph "Output Processing"
        Logits["pi_logits"]
        Value["value"]
        Softmax["Softmax<br/>(for sampling)"]
        CatDist["Categorical<br/>Distribution"]
        
        Logits --> Softmax
        Softmax --> CatDist
        CatDist -->|"sample()"| Action["Action"]
        CatDist -->|"log_prob()"| LogProb["Log Probability"]
    end
```

Both network types output `pi_logits` (unnormalized action probabilities) and `value` (state value estimate). During action selection, logits are converted to probabilities via softmax and sampled from a categorical distribution.

**Sources:** [deep_rl_zoo/ppo/run_classic.py:108-116](), [deep_rl_zoo/networks/policy.py]()

## Core Components

### Actor Class

The `Actor` class in [deep_rl_zoo/ppo/agent.py]() handles environment interaction and trajectory collection. Each actor runs independently in its own process.

```mermaid
graph TD
    Actor["agent.Actor"]
    
    subgraph "Initialization"
        Init["__init__()"]
        Rank["rank: int"]
        Queue["data_queue: Queue"]
        Network["policy_network: nn.Module"]
        UnrollLen["unroll_length: int"]
        Device["device: torch.device"]
        SharedParams["shared_params: dict"]
    end
    
    subgraph "Main Loop"
        Run["run()"]
        Reset["env.reset()"]
        Step["step()"]
        Forward["network forward pass"]
        Sample["sample action from pi"]
        Execute["env.step(action)"]
        Store["store transition"]
        CheckUnroll{"unroll_length<br/>reached?"}
        SendData["data_queue.put()<br/>send transitions"]
        SyncWeights["sync network<br/>from shared_params"]
    end
    
    Actor --> Init
    Init --> Rank
    Init --> Queue
    Init --> Network
    Init --> UnrollLen
    Init --> Device
    Init --> SharedParams
    
    Actor --> Run
    Run --> Reset
    Reset --> Step
    Step --> Forward
    Forward --> Sample
    Sample --> Execute
    Execute --> Store
    Store --> CheckUnroll
    CheckUnroll -->|"Yes"| SendData
    CheckUnroll -->|"No"| Step
    SendData --> SyncWeights
    SyncWeights --> Step
```

**Key responsibilities:**
- **Environment interaction**: Execute actions and collect observations, rewards, and done signals
- **Action selection**: Sample actions from the categorical policy distribution
- **Trajectory storage**: Accumulate `unroll_length` transitions before sending to learner
- **Network synchronization**: Periodically update local network weights from shared parameters

**Sources:** [deep_rl_zoo/ppo/run_classic.py:160-170](), [deep_rl_zoo/ppo/agent.py]()

### Learner Class

The `Learner` class in [deep_rl_zoo/ppo/agent.py]() performs centralized network optimization using data collected by actors.

```mermaid
graph TD
    Learner["agent.Learner"]
    
    subgraph "Initialization Parameters"
        PolicyNet["policy_network"]
        Optimizer["policy_optimizer"]
        ClipEps["clip_epsilon: Schedule"]
        Discount["discount: float"]
        GAELambda["gae_lambda: float"]
        UnrollLen["total_unroll_length: int"]
        UpdateK["update_k: int"]
        EntCoef["entropy_coef: float"]
        ValCoef["value_coef: float"]
    end
    
    subgraph "Update Step"
        Step["step()"]
        Receive["receive transitions<br/>from data_queue"]
        ComputeGAE["compute_gae_advantages()<br/>GAE calculation"]
        
        subgraph "K Epochs Loop"
            Epoch["for epoch in range(update_k)"]
            Shuffle["shuffle transitions"]
            ComputeLoss["compute_loss()"]
            
            subgraph "Loss Components"
                PolicyLoss["policy_loss<br/>clipped surrogate"]
                ValueLoss["value_loss<br/>MSE"]
                EntropyLoss["entropy_loss<br/>exploration bonus"]
                TotalLoss["total_loss =<br/>policy + value_coef*value<br/>- entropy_coef*entropy"]
            end
            
            Backward["loss.backward()"]
            ClipGrad["clip gradients<br/>(optional)"]
            OptStep["optimizer.step()"]
        end
        
        UpdateShared["update shared_params<br/>with new weights"]
    end
    
    Learner --> PolicyNet
    Learner --> Optimizer
    Learner --> ClipEps
    Learner --> Discount
    Learner --> GAELambda
    Learner --> UnrollLen
    Learner --> UpdateK
    Learner --> EntCoef
    Learner --> ValCoef
    
    Learner --> Step
    Step --> Receive
    Receive --> ComputeGAE
    ComputeGAE --> Epoch
    Epoch --> Shuffle
    Shuffle --> ComputeLoss
    ComputeLoss --> PolicyLoss
    ComputeLoss --> ValueLoss
    ComputeLoss --> EntropyLoss
    PolicyLoss --> TotalLoss
    ValueLoss --> TotalLoss
    EntropyLoss --> TotalLoss
    TotalLoss --> Backward
    Backward --> ClipGrad
    ClipGrad --> OptStep
    OptStep --> Epoch
    Epoch --> UpdateShared
```

**Key responsibilities:**
- **Advantage computation**: Calculate GAE advantages from collected trajectories
- **Loss computation**: Compute PPO clipped objective, value loss, and entropy bonus
- **Multi-epoch optimization**: Perform `update_k` epochs on the same batch of data
- **Parameter broadcasting**: Update shared parameters for actors to synchronize

**Sources:** [deep_rl_zoo/ppo/run_classic.py:136-150](), [deep_rl_zoo/ppo/agent.py]()

## PPO Algorithm Components

### Clipped Surrogate Objective

PPO uses a clipped surrogate objective to prevent excessively large policy updates. The policy loss is:

$$L^{CLIP}(\theta) = \mathbb{E}_t[\min(r_t(\theta)\hat{A}_t, \text{clip}(r_t(\theta), 1-\epsilon, 1+\epsilon)\hat{A}_t)]$$

Where:
- $r_t(\theta) = \frac{\pi_\theta(a_t|s_t)}{\pi_{\theta_{old}}(a_t|s_t)}$ is the probability ratio
- $\hat{A}_t$ is the advantage estimate
- $\epsilon$ is the clip range (scheduled from `clip_epsilon_begin_value` to `clip_epsilon_end_value`)

The clipping prevents the new policy from moving too far from the old policy in a single update.

**Sources:** [deep_rl_zoo/ppo/run_classic.py:118-125](), [deep_rl_zoo/ppo/agent.py]()

### Generalized Advantage Estimation (GAE)

GAE computes advantage estimates using an exponentially-weighted average of n-step advantages:

$$\hat{A}_t = \sum_{l=0}^{\infty}(\gamma\lambda)^l\delta_{t+l}$$

Where $\delta_t = r_t + \gamma V(s_{t+1}) - V(s_t)$ is the TD error.

The `gae_lambda` parameter (λ) controls the bias-variance tradeoff:
- λ = 0: high bias, low variance (1-step TD)
- λ = 1: low bias, high variance (Monte Carlo)

**Sources:** [deep_rl_zoo/ppo/run_classic.py:54](), [deep_rl_zoo/ppo/agent.py]()

### Loss Function Components

The total loss combines three components:

| Component | Formula | Coefficient | Purpose |
|-----------|---------|-------------|---------|
| Policy Loss | $-L^{CLIP}$ | 1.0 | Improve policy via clipped objective |
| Value Loss | $\frac{1}{2}(V_\theta(s_t) - V^{target}_t)^2$ | `value_coef` (default 0.5) | Fit value function to returns |
| Entropy Loss | $-H[\pi_\theta(·\|s_t)]$ | `entropy_coef` (default 0.0025) | Encourage exploration |

Total loss: $L_{total} = L_{policy} + c_v L_{value} - c_e L_{entropy}$

**Sources:** [deep_rl_zoo/ppo/run_classic.py:55-56](), [deep_rl_zoo/ppo/agent.py]()

## Training Flow

### Data Collection and Learning Cycle

```mermaid
sequenceDiagram
    participant A1 as Actor 1
    participant A2 as Actor 2
    participant AN as Actor N
    participant Q as data_queue
    participant L as Learner
    participant S as shared_params
    
    Note over A1,AN: Parallel Collection Phase
    
    loop Each Actor Collects unroll_length Transitions
        A1->>A1: step(env)
        A1->>A1: store transition
        A2->>A2: step(env)
        A2->>A2: store transition
        AN->>AN: step(env)
        AN->>AN: store transition
    end
    
    A1->>Q: put(transitions_1)
    A2->>Q: put(transitions_2)
    AN->>Q: put(transitions_N)
    
    Note over L: Learning Phase
    
    L->>Q: get() all batches
    L->>L: compute_gae_advantages()
    
    loop update_k epochs
        L->>L: shuffle data
        L->>L: compute_loss()<br/>(policy + value + entropy)
        L->>L: backward()
        L->>L: optimizer.step()
    end
    
    L->>S: update(new_params)
    
    Note over A1,AN: Synchronization Phase
    
    A1->>S: get(params)
    A1->>A1: load_state_dict()
    A2->>S: get(params)
    A2->>A2: load_state_dict()
    AN->>S: get(params)
    AN->>AN: load_state_dict()
    
    Note over A1,AN: Resume Collection
```

**Flow description:**
1. **Collection**: Each actor independently collects `unroll_length` transitions
2. **Transmission**: Actors send collected transitions to `data_queue`
3. **Aggregation**: Learner receives all batches (total: `unroll_length * num_actors` transitions)
4. **Advantage computation**: Learner computes GAE advantages for all transitions
5. **Multi-epoch update**: Learner performs `update_k` optimization epochs on the data
6. **Synchronization**: Learner updates `shared_params`, actors sync their local networks
7. **Repeat**: Actors resume collection with updated policy

**Sources:** [deep_rl_zoo/ppo/run_classic.py:127-199](), [deep_rl_zoo/main_loop.py]()

### Episode Boundary Handling

PPO actors collect transitions that may span multiple episodes (cross-episode collection). When an episode ends:

1. Actor stores the terminal transition with `done=True`
2. Actor resets the environment and continues collecting
3. Learner uses `done` flags to properly compute returns and advantages
4. GAE computation stops at episode boundaries (no bootstrapping from next state if `done=True`)

This allows efficient utilization of all collected data without waiting for episode completion.

**Sources:** [deep_rl_zoo/ppo/agent.py]()

## Configuration and Hyperparameters

### Entry Point Configuration

PPO for discrete actions has two main entry points:

| Entry Point | Purpose | Network Type |
|-------------|---------|--------------|
| `deep_rl_zoo/ppo/run_classic.py` | Classic control tasks (CartPole, LunarLander, etc.) | `ActorCriticMlpNet` |
| `deep_rl_zoo/ppo/run_atari.py` | Atari games | `ActorCriticConvNet` |

**Sources:** [deep_rl_zoo/ppo/run_classic.py:44-48]()

### Key Hyperparameters

The following table lists critical hyperparameters and their typical values:

| Parameter | Flag | Default (Classic) | Description |
|-----------|------|-------------------|-------------|
| Learning Rate | `--learning_rate` | 0.0003 | Adam optimizer learning rate |
| Discount Factor | `--discount` | 0.99 | Reward discount factor γ |
| GAE Lambda | `--gae_lambda` | 0.95 | GAE λ parameter for advantage estimation |
| Clip Epsilon (initial) | `--clip_epsilon_begin_value` | 0.12 | PPO clipping range start value |
| Clip Epsilon (final) | `--clip_epsilon_end_value` | 0.02 | PPO clipping range end value (linearly annealed) |
| Entropy Coefficient | `--entropy_coef` | 0.0025 | Weight for entropy bonus |
| Value Coefficient | `--value_coef` | 0.5 | Weight for value loss |
| Unroll Length | `--unroll_length` | 128 | Transitions collected per actor before learning |
| Update Epochs | `--update_k` | 4 | Number of optimization epochs per batch |
| Number of Actors | `--num_actors` | 8 | Parallel actor processes |
| Gradient Clipping | `--clip_grad` | False | Whether to clip gradients |
| Max Grad Norm | `--max_grad_norm` | 0.5 | Maximum gradient norm when clipping |

**Sources:** [deep_rl_zoo/ppo/run_classic.py:44-76]()

### Linear Scheduling

The clipping parameter ε is linearly annealed from `clip_epsilon_begin_value` to `clip_epsilon_end_value` over the course of training:

```mermaid
graph LR
    Schedule["LinearSchedule"]
    
    subgraph "Parameters"
        BeginT["begin_t = 0"]
        EndT["end_t = total_updates"]
        BeginVal["begin_value = 0.12"]
        EndVal["end_value = 0.02"]
    end
    
    subgraph "Runtime"
        Step["step_t"]
        Interpolate["linear interpolation"]
        Epsilon["epsilon(t)"]
    end
    
    Schedule --> BeginT
    Schedule --> EndT
    Schedule --> BeginVal
    Schedule --> EndVal
    
    Step --> Interpolate
    BeginT --> Interpolate
    EndT --> Interpolate
    BeginVal --> Interpolate
    EndVal --> Interpolate
    Interpolate --> Epsilon
```

This allows for more aggressive updates early in training (larger ε) and more conservative updates later (smaller ε).

**Sources:** [deep_rl_zoo/ppo/run_classic.py:118-125](), [deep_rl_zoo/schedule.py]()

## Network Architecture Details

### ActorCriticMlpNet for Classic Control

Used for environments with low-dimensional vector observations (e.g., CartPole, LunarLander).

**Network structure:**
- **Input**: State vector `[batch_size, state_dim]`
- **Shared layers**: 2 fully-connected layers with ReLU activation
- **Actor head**: Linear layer → `[batch_size, action_dim]` logits
- **Critic head**: Linear layer → `[batch_size, 1]` value estimate

**Output**:
```python
ActorCriticNetworkOutputs(
    pi_logits=logits,  # [batch, action_dim]
    value=value        # [batch, 1]
)
```

**Sources:** [deep_rl_zoo/ppo/run_classic.py:108-116](), [deep_rl_zoo/networks/policy.py]()

### ActorCriticConvNet for Atari

Used for visual environments with image observations.

**Network structure:**
- **Input**: Image state `[batch_size, channels, height, width]`
- **Backbone**: `NatureCnnBackboneNet` - CNN feature extractor (Nature DQN architecture)
  - Conv2d(in_channels, 32, 8, stride=4)
  - Conv2d(32, 64, 4, stride=2)
  - Conv2d(64, 64, 3, stride=1)
- **Flatten**: Flatten CNN output
- **Shared FC**: Fully-connected layer with ReLU
- **Actor head**: Linear layer → action logits
- **Critic head**: Linear layer → value estimate

**Sources:** [deep_rl_zoo/ppo/run_atari.py](), [deep_rl_zoo/networks/policy.py]()

## Implementation Details

### Multiprocessing Setup

PPO uses Python's `multiprocessing` library with the `spawn` start method:

```python
multiprocessing.set_start_method('spawn')
```

This ensures proper isolation between processes and compatibility with CUDA.

**Sources:** [deep_rl_zoo/ppo/run_classic.py:204]()

### Device Management

The implementation supports flexible device placement:

1. **Learner**: Always runs on the primary device (GPU if available, else CPU)
2. **Actors**: Can run on CPU or be distributed across multiple GPUs

```python
# Actor device configuration
actor_devices = ['cpu'] * num_actors
if torch.cuda.is_available() and FLAGS.actors_on_gpu:
    num_gpus = torch.cuda.device_count()
    actor_devices = [torch.device(f'cuda:{i % num_gpus}') for i in range(num_actors)]
```

This allows actors to be evenly distributed across available GPUs for maximum throughput.

**Sources:** [deep_rl_zoo/ppo/run_classic.py:154-158]()

### Gradient Clipping

Optional gradient clipping prevents training instability:

```python
if clip_grad:
    torch.nn.utils.clip_grad_norm_(policy_network.parameters(), max_grad_norm)
```

Default is disabled (`clip_grad=False`), but can be enabled with `--clip_grad` flag.

**Sources:** [deep_rl_zoo/ppo/run_classic.py:50-51]()

## Evaluation

### Greedy Evaluation Actor

PPO uses `PolicyGreedyActor` from [deep_rl_zoo/greedy_actors.py]() for evaluation:

```python
eval_agent = greedy_actors.PolicyGreedyActor(
    network=policy_network,
    device=runtime_device,
    name='PPO-greedy',
)
```

The greedy actor:
- Takes the argmax of action logits (no sampling)
- Runs deterministically for consistent evaluation
- Does not affect training data collection

**Sources:** [deep_rl_zoo/ppo/run_classic.py:173-177]()

### Checkpoint Management

PPO checkpoints are managed by `PyTorchCheckpoint`:

```python
checkpoint = PyTorchCheckpoint(
    environment_name=FLAGS.environment_name, 
    agent_name='PPO', 
    save_dir=FLAGS.checkpoint_dir
)
checkpoint.register_pair(('policy_network', policy_network))
```

This saves and loads the policy network state dict for resuming training or evaluation.

**Sources:** [deep_rl_zoo/ppo/run_classic.py:180-181](), [deep_rl_zoo/checkpoint.py]()

## Comparison with Related Algorithms

| Feature | PPO | A2C | IMPALA |
|---------|-----|-----|--------|
| Policy objective | Clipped surrogate | Standard policy gradient | V-trace corrected |
| Multi-epoch updates | Yes (`update_k` epochs) | No (single update) | No (single update) |
| Distributed training | Yes (actor-learner) | No (synchronous) | Yes (actor-learner) |
| Advantage estimation | GAE | N-step or GAE | V-trace |
| Action selection | Categorical sampling | Categorical sampling | Categorical sampling |
| Clip mechanism | Policy ratio clipping | None | Importance weight clipping |

PPO's key advantage is the clipped objective, which provides more stable learning than vanilla policy gradients while allowing efficient multi-epoch updates on the same data.

**Sources:** [deep_rl_zoo/ppo/run_classic.py:15-19](), [deep_rl_zoo/a2c/](), [deep_rl_zoo/impala/]()

---

