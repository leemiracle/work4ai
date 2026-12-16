<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PARL · page 4 Reinforcement Learning Algorithms · fetched 2026-11-13 -->

# Reinforcement Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/A2C/README.md](examples/A2C/README.md)
- [examples/DDPG/README.md](examples/DDPG/README.md)
- [examples/DDPG/mujoco_agent.py](examples/DDPG/mujoco_agent.py)
- [examples/DDPG/mujoco_model.py](examples/DDPG/mujoco_model.py)
- [examples/DDPG/train.py](examples/DDPG/train.py)
- [examples/DQN/README.md](examples/DQN/README.md)
- [examples/DQN/train.py](examples/DQN/train.py)
- [examples/DQN_variant/README.md](examples/DQN_variant/README.md)
- [examples/ES/README.md](examples/ES/README.md)
- [examples/IMPALA/README.md](examples/IMPALA/README.md)
- [examples/OAC/train.py](examples/OAC/train.py)
- [examples/PPO/README.md](examples/PPO/README.md)
- [examples/QuickStart/README.md](examples/QuickStart/README.md)
- [examples/QuickStart/train.py](examples/QuickStart/train.py)
- [examples/SAC/README.md](examples/SAC/README.md)
- [examples/SAC/train.py](examples/SAC/train.py)
- [examples/TD3/README.md](examples/TD3/README.md)
- [examples/TD3/train.py](examples/TD3/train.py)
- [parl/algorithms/__init__.py](parl/algorithms/__init__.py)

</details>



This page provides an overview of the various reinforcement learning (RL) algorithms implemented in PARL, their classifications, use cases, and implementation details. For information about the core architecture of PARL, see [Core Architecture](#2), and for details on distributed computing capabilities, refer to [Distributed Computing with XPARL](#3).

## Algorithm Overview

PARL implements a wide range of state-of-the-art reinforcement learning algorithms, supporting various types of environments with both discrete and continuous action spaces. These algorithms leverage the Model-Algorithm-Agent pattern of PARL (described in [Core Architecture](#2)) to provide a consistent interface while accommodating different learning approaches.

```mermaid
flowchart TD
    subgraph "PARL Reinforcement Learning Algorithms"
        RL["Reinforcement Learning Algorithms"]
        
        RL --> ValueBased["Value-Based Methods"]
        RL --> PolicyBased["Policy-Based Methods"]
        RL --> ActorCritic["Actor-Critic Methods"]
        RL --> Evolution["Evolutionary Methods"]
        RL --> MultiAgent["Multi-Agent Methods"]
        RL --> Distributed["Distributed Methods"]

        ValueBased --> DQN["DQN"]
        
        PolicyBased --> PG["Policy Gradient"]
        
        ActorCritic --> A2C["A2C"]
        ActorCritic --> DDPG["DDPG"]
        ActorCritic --> PPO["PPO"]
        ActorCritic --> TD3["TD3"]
        ActorCritic --> SAC["SAC"]
        ActorCritic --> OAC["OAC"]
        
        Evolution --> ES["Evolution Strategies"]
        
        MultiAgent --> MADDPG["MADDPG"]
        
        Distributed --> IMPALA["IMPALA"]
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: 
- [examples/DQN/README.md](examples/DQN/README.md)
- [examples/A2C/README.md](examples/A2C/README.md)
- [examples/PPO/README.md](examples/PPO/README.md)
- [examples/DDPG/README.md](examples/DDPG/README.md)
- [examples/TD3/README.md](examples/TD3/README.md)
- [examples/SAC/README.md](examples/SAC/README.md)
- [examples/OAC/README.md](examples/OAC/README.md)
- [examples/ES/README.md](examples/ES/README.md)
- [examples/MADDPG/README.md](examples/MADDPG/README.md)
- [examples/IMPALA/README.md](examples/IMPALA/README.md)

## Algorithm Selection Guide

Choosing the right algorithm depends on the problem characteristics, particularly action space type and learning requirements.

| Algorithm | Action Space | Key Characteristics | Best Used For |
|-----------|--------------|---------------------|--------------|
| DQN | Discrete | Value-based, Off-policy | Simple environments with discrete actions |
| A2C | Discrete/Continuous | Actor-critic, On-policy | Environments requiring exploration balance |
| PPO | Discrete/Continuous | Actor-critic, On-policy | Stable learning, better sample efficiency than A2C |
| DDPG | Continuous | Actor-critic, Off-policy | Continuous control problems |
| TD3 | Continuous | Actor-critic, Off-policy | Handles overestimation bias better than DDPG |
| SAC | Continuous | Actor-critic, Off-policy | Problems requiring exploration, high-dimensional spaces |
| OAC | Continuous | Actor-critic, Off-policy | Improves SAC with optimistic exploration |
| ES | Continuous | Blackbox optimization | Problems where gradient computation is difficult |
| MADDPG | Discrete/Continuous | Multi-agent, Actor-critic | Cooperative/competitive multi-agent scenarios |
| IMPALA | Discrete/Continuous | Distributed, Actor-critic | Large-scale distributed training |

Sources:
- [examples/DQN/README.md](examples/DQN/README.md)
- [examples/A2C/README.md](examples/A2C/README.md)
- [examples/DDPG/README.md](examples/DDPG/README.md)
- [examples/SAC/README.md](examples/SAC/README.md)
- [examples/TD3/README.md](examples/TD3/README.md)
- [examples/OAC/README.md](examples/OAC/README.md)
- [examples/ES/README.md](examples/ES/README.md)
- [examples/MADDPG/README.md](examples/MADDPG/README.md)
- [examples/IMPALA/README.md](examples/IMPALA/README.md)

## Action Space and Algorithm Mapping

```mermaid
flowchart TD
    subgraph "Action Space Type"
        Discrete["Discrete Action Space<br>(e.g., Atari, CartPole)"]
        Continuous["Continuous Action Space<br>(e.g., MuJoCo)"]
    end
    
    subgraph "Algorithm Selection"
        DQN["DQN<br>parl.algorithms.DQN"]
        PG["Policy Gradient<br>parl.algorithms.PolicyGradient"]
        A2C["A2C<br>parl.algorithms.A2C"]
        PPO["PPO<br>parl.algorithms.PPO"]
        DDPG["DDPG<br>parl.algorithms.DDPG"]
        TD3["TD3<br>parl.algorithms.TD3"]
        SAC["SAC<br>parl.algorithms.SAC"]
        OAC["OAC<br>parl.algorithms.OAC"]
        ES["ES<br>parl.algorithms.ES"]
        MADDPG["MADDPG<br>parl.algorithms.MADDPG"]
        IMPALA["IMPALA<br>parl.algorithms.IMPALA"]
    end
    
    Discrete --> DQN
    Discrete --> PG
    Discrete --> A2C
    Discrete --> PPO
    Discrete --> IMPALA
    Discrete -.-> MADDPG
    
    Continuous --> DDPG
    Continuous --> TD3
    Continuous --> SAC
    Continuous --> OAC
    Continuous --> ES
    Continuous --> PPO
    Continuous -.-> MADDPG
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources:
- [examples/DQN/README.md](examples/DQN/README.md)
- [examples/QuickStart/train.py](examples/QuickStart/train.py)
- [examples/DDPG/README.md](examples/DDPG/README.md)
- [examples/TD3/README.md](examples/TD3/README.md)
- [examples/SAC/README.md](examples/SAC/README.md)
- [examples/OAC/README.md](examples/OAC/README.md) 
- [examples/ES/README.md](examples/ES/README.md)
- [examples/MADDPG/README.md](examples/MADDPG/README.md)

## Value-Based Methods

### DQN (Deep Q-Network)

DQN is a value-based algorithm that learns a Q-function to estimate the expected return of taking an action in a given state. It uses a neural network as a function approximator and introduces experience replay and target networks to stabilize learning.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.DQN`
- **Action Space**: Discrete
- **Policy Type**: Value-based, Off-policy
- **Key hyperparameters**: 
  - Learning rate
  - Discount factor (gamma)
  - Replay memory size
  - Exploration rate (epsilon)

#### Usage Example:

```python
# Initialize the DQN algorithm
model = CartpoleModel(obs_dim=obs_dim, act_dim=act_dim)
algorithm = DQN(model, gamma=GAMMA, lr=LEARNING_RATE)
agent = CartpoleAgent(algorithm, act_dim=act_dim, e_greed=0.1)
```

DQN has several variants available in PARL, including Double DQN and Dueling DQN, which can be found in the examples/DQN_variant directory.

Sources:
- [examples/DQN/README.md](examples/DQN/README.md)
- [examples/DQN/train.py](examples/DQN/train.py)

## Policy-Based Methods

### Policy Gradient

Policy Gradient methods directly optimize the policy by performing gradient ascent on the expected return. The simplest form is implemented in the QuickStart example of PARL.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.PolicyGradient`
- **Action Space**: Typically discrete, but can be adapted for continuous
- **Policy Type**: Policy-based, On-policy
- **Key hyperparameters**: 
  - Learning rate

#### Usage Example:

```python
# Initialize the Policy Gradient algorithm
model = CartpoleModel(obs_dim=obs_dim, act_dim=act_dim)
algorithm = parl.algorithms.PolicyGradient(model, lr=LEARNING_RATE)
agent = CartpoleAgent(algorithm)
```

Sources:
- [examples/QuickStart/train.py](examples/QuickStart/train.py)
- [examples/QuickStart/README.md](examples/QuickStart/README.md)

## Actor-Critic Methods

Actor-Critic methods combine policy-based and value-based approaches using both an actor (policy) and a critic (value function).

### A2C (Advantage Actor-Critic)

A2C is an on-policy actor-critic algorithm that uses multiple workers to collect experience in parallel.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.A2C`
- **Action Space**: Discrete (common in Atari environments)
- **Policy Type**: Actor-critic, On-policy
- **Key hyperparameters**: 
  - Actor learning rate
  - Critic learning rate
  - Discount factor (gamma)

#### Usage Example:

```python
# A2C is typically used with distributed training
# First start xparl cluster
# xparl start --port 8110 --cpu_num 5

# Then initialize the A2C algorithm in your training script
python train.py  # Using the A2C implementation in examples/A2C
```

Sources:
- [examples/A2C/README.md](examples/A2C/README.md)

### DDPG (Deep Deterministic Policy Gradient)

DDPG is an off-policy actor-critic algorithm for continuous action spaces, combining insights from DPG (Deterministic Policy Gradient) and DQN.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.DDPG`
- **Action Space**: Continuous
- **Policy Type**: Actor-critic, Off-policy
- **Key hyperparameters**: 
  - Actor learning rate
  - Critic learning rate
  - Discount factor (gamma)
  - Soft update coefficient (tau)
  - Exploration noise

#### Usage Example:

```python
# Initialize the DDPG algorithm
model = MujocoModel(obs_dim, action_dim)
algorithm = DDPG(
    model, gamma=GAMMA, tau=TAU, actor_lr=ACTOR_LR, critic_lr=CRITIC_LR)
agent = MujocoAgent(algorithm, action_dim, expl_noise=EXPL_NOISE)
```

Sources:
- [examples/DDPG/README.md](examples/DDPG/README.md)
- [examples/DDPG/train.py](examples/DDPG/train.py)
- [examples/DDPG/mujoco_model.py](examples/DDPG/mujoco_model.py)
- [examples/DDPG/mujoco_agent.py](examples/DDPG/mujoco_agent.py)

### PPO (Proximal Policy Optimization)

PPO is an on-policy actor-critic algorithm that constrains policy updates to improve stability while maintaining good sample efficiency.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.PPO`
- **Action Space**: Both discrete and continuous
- **Policy Type**: Actor-critic, On-policy
- **Key hyperparameters**: 
  - Learning rate
  - Discount factor (gamma)
  - GAE parameter (lambda)
  - Clipping parameter (epsilon)

#### Usage Example:

```python
# For discrete action spaces (e.g., Atari)
python train.py

# For continuous action spaces (e.g., MuJoCo)
python train.py --env 'HalfCheetah-v4' --continuous_action
```

PPO can be accelerated using distributed training with XPARL:

```bash
# Start a local cluster
xparl start --port 8010 --cpu_num 8

# Train with multiple environments in parallel
python train.py --env 'HalfCheetah-v4' --continuous_action --env_num 5 --xparl_addr 'localhost:8010'
```

Sources:
- [examples/PPO/README.md](examples/PPO/README.md)
- [benchmark/torch/ppo/README.md](benchmark/torch/ppo/README.md)

### TD3 (Twin Delayed DDPG)

TD3 is an improvement over DDPG that addresses function approximation errors by using twin critics, delayed policy updates, and target policy smoothing.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.TD3`
- **Action Space**: Continuous
- **Policy Type**: Actor-critic, Off-policy
- **Key hyperparameters**: 
  - Actor learning rate
  - Critic learning rate
  - Discount factor (gamma)
  - Soft update coefficient (tau)
  - Policy update frequency

#### Usage Example:

```python
# Initialize the TD3 algorithm
model = MujocoModel(obs_dim, action_dim)
algorithm = TD3(
    model,
    gamma=GAMMA,
    tau=TAU,
    actor_lr=ACTOR_LR,
    critic_lr=CRITIC_LR,
    policy_freq=args.policy_freq)
agent = MujocoAgent(algorithm, act_dim=action_dim, expl_noise=EXPL_NOISE)
```

Sources:
- [examples/TD3/README.md](examples/TD3/README.md)
- [examples/TD3/train.py](examples/TD3/train.py)

### SAC (Soft Actor-Critic)

SAC is an off-policy actor-critic algorithm that maximizes both the expected return and entropy, encouraging exploration while learning a policy.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.SAC`
- **Action Space**: Continuous
- **Policy Type**: Actor-critic, Off-policy
- **Key hyperparameters**: 
  - Actor learning rate
  - Critic learning rate
  - Discount factor (gamma)
  - Soft update coefficient (tau)
  - Temperature parameter (alpha)

#### Usage Example:

```python
# Initialize the SAC algorithm
model = MujocoModel(obs_dim, action_dim)
algorithm = SAC(
    model,
    gamma=GAMMA,
    tau=TAU,
    alpha=args.alpha,
    actor_lr=ACTOR_LR,
    critic_lr=CRITIC_LR)
agent = MujocoAgent(algorithm)
```

Sources:
- [examples/SAC/README.md](examples/SAC/README.md)
- [examples/SAC/train.py](examples/SAC/train.py)

### OAC (Optimistic Actor-Critic)

OAC is an improvement over SAC that adds optimistic exploration to encourage better exploration of the state space.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.OAC`
- **Action Space**: Continuous
- **Policy Type**: Actor-critic, Off-policy
- **Key hyperparameters**: 
  - Actor learning rate
  - Critic learning rate
  - Discount factor (gamma)
  - Soft update coefficient (tau)
  - Temperature parameter (alpha)
  - Beta parameter (controls importance of sigma_Q)
  - Delta parameter (controls changes in exploration's mean)

#### Usage Example:

```python
# Initialize the OAC algorithm
model = MujocoModel(obs_dim, action_dim)
algorithm = OAC(
    model,
    gamma=GAMMA,
    tau=TAU,
    alpha=args.alpha,
    beta=args.beta,
    delta=args.delta,
    actor_lr=ACTOR_LR,
    critic_lr=CRITIC_LR)
agent = MujocoAgent(algorithm)
```

Sources:
- [examples/OAC/README.md](examples/OAC/README.md)
- [examples/OAC/train.py](examples/OAC/train.py)

## Evolutionary Methods

### ES (Evolution Strategies)

ES is a blackbox optimization algorithm that uses parameter-space exploration instead of action-space exploration, making it particularly effective for certain types of problems.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.ES`
- **Action Space**: Continuous
- **Policy Type**: Population-based, Derivative-free
- **Key hyperparameters**: 
  - Learning rate
  - Noise standard deviation
  - Population size

#### Usage Example:

```bash
# First start a cluster with multiple CPUs
xparl start --port 8837 --cpu_num 24

# Then start training
python train.py
```

Sources:
- [examples/ES/README.md](examples/ES/README.md)

## Multi-Agent Methods

### MADDPG (Multi-Agent Deep Deterministic Policy Gradient)

MADDPG extends DDPG to multi-agent settings, where each agent has its own actor and critic. The critic for each agent takes as input the actions and observations of all agents to handle the non-stationarity of the environment.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.MADDPG`
- **Action Space**: Discrete or continuous
- **Policy Type**: Actor-critic, Off-policy, Multi-agent
- **Key hyperparameters**: 
  - Actor learning rate
  - Critic learning rate
  - Discount factor (gamma)
  - Soft update coefficient (tau)

#### MADDPG Implementation Structure

```mermaid
flowchart TD
    subgraph "MADDPG Algorithm Structure"
        MAenv["MAenv<br>Multi-Agent Environment"]
        
        subgraph "Agent 1"
            Model1["MAModel<br>Actor-Critic Networks"]
            Alg1["MADDPG<br>Learning Algorithm"]
            Agent1["MAAgent<br>Interface with Environment"]
        end
        
        subgraph "Agent 2"
            Model2["MAModel<br>Actor-Critic Networks"]
            Alg2["MADDPG<br>Learning Algorithm"]
            Agent2["MAAgent<br>Interface with Environment"]
        end
        
        subgraph "Agent N"
            ModelN["MAModel<br>Actor-Critic Networks"]
            AlgN["MADDPG<br>Learning Algorithm"]
            AgentN["MAAgent<br>Interface with Environment"]
        end
        
        MAenv <--> Agent1
        MAenv <--> Agent2
        MAenv <--> AgentN
        
        Model1 --> Alg1 --> Agent1
        Model2 --> Alg2 --> Agent2
        ModelN --> AlgN --> AgentN
        
        Agent1 -.-> Alg2
        Agent1 -.-> AlgN
        Agent2 -.-> Alg1
        Agent2 -.-> AlgN
        AgentN -.-> Alg1
        AgentN -.-> Alg2
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

#### Usage Example:

```python
# Initialize the MADDPG algorithm and agents
critic_in_dim = sum(env.obs_shape_n) + sum(env.act_shape_n)
agents = []
for i in range(env.n):
    model = MAModel(env.obs_shape_n[i], env.act_shape_n[i], critic_in_dim,
                    args.continuous_actions)
    algorithm = MADDPG(
        model,
        agent_index=i,
        act_space=env.action_space,
        gamma=GAMMA,
        tau=TAU,
        critic_lr=CRITIC_LR,
        actor_lr=ACTOR_LR)
    agent = MAAgent(
        algorithm,
        agent_index=i,
        obs_dim_n=env.obs_shape_n,
        act_dim_n=env.act_shape_n,
        batch_size=BATCH_SIZE)
    agents.append(agent)
```

Sources:
- [examples/MADDPG/README.md](examples/MADDPG/README.md)
- [examples/MADDPG/train.py](examples/MADDPG/train.py)
- [examples/MADDPG/simple_agent.py](examples/MADDPG/simple_agent.py)
- [examples/MADDPG/simple_model.py](examples/MADDPG/simple_model.py)
- [parl/algorithms/paddle/maddpg.py](parl/algorithms/paddle/maddpg.py)
- [parl/algorithms/torch/maddpg.py](parl/algorithms/torch/maddpg.py)
- [benchmark/torch/maddpg/README.md](benchmark/torch/maddpg/README.md)

## Distributed Methods

### IMPALA (Importance Weighted Actor-Learner Architecture)

IMPALA is a distributed actor-critic algorithm that can scale to thousands of machines. It uses a central learner and multiple actors, with importance sampling to correct for the off-policy nature of the collected data.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.IMPALA`
- **Action Space**: Typically discrete, but can be adapted for continuous
- **Policy Type**: Actor-critic, Off-policy, Distributed
- **Key hyperparameters**: 
  - Learning rate
  - Discount factor (gamma)
  - Rollout length
  - Batch size

#### Usage Example:

```bash
# First start a cluster with multiple CPUs
xparl start --port 8010 --cpu_num 32

# Then start distributed training
python train.py
```

Sources:
- [examples/IMPALA/README.md](examples/IMPALA/README.md)

## Policy Distribution Implementation

PARL provides policy distribution implementations for both discrete and continuous action spaces, which are used by the various algorithms. These distribution classes handle sampling actions, computing log probabilities, entropies, and KL-divergences.

### Discrete Action Distributions

- `CategoricalDistribution`: Basic categorical distribution for discrete actions
- `SoftCategoricalDistribution`: Categorical distribution with noise for exploration
- `SoftMultiCategoricalDistribution`: For multiple discrete action dimensions

### Continuous Action Distributions

- `DiagGaussianDistribution`: Diagonal Gaussian distribution for continuous actions

Sources:
- [parl/core/paddle/policy_distribution.py](parl/core/paddle/policy_distribution.py)
- [parl/core/torch/policy_distribution.py](parl/core/torch/policy_distribution.py)

## Typical Training Loop Flow

The following diagram shows the typical flow of a training loop when using PARL's reinforcement learning algorithms:

```mermaid
flowchart TD
    subgraph "Initialization"
        CreateEnv["Create Environment"]
        CreateModel["Create Model"]
        CreateAlg["Initialize Algorithm"]
        CreateAgent["Create Agent"]
        CreateMemory["Create Replay Memory"]
    end
    
    subgraph "Training Loop"
        ResetEnv["Reset Environment"]
        CollectExp["Collect Experience<br>(agent.sample())"]
        StoreExp["Store Experience<br>(replay_memory.append())"]
        SampleBatch["Sample Batch<br>(replay_memory.sample_batch())"]
        Learn["Learn from Batch<br>(agent.learn())"]
        Evaluate["Evaluate Agent<br>(agent.predict())"]
    end
    
    CreateEnv --> CreateModel --> CreateAlg --> CreateAgent --> CreateMemory
    CreateMemory --> ResetEnv
    
    ResetEnv --> CollectExp
    CollectExp --> StoreExp
    StoreExp --> SampleBatch
    SampleBatch --> Learn
    Learn --> CollectExp
    
    Learn -.-> Evaluate
    Evaluate -.-> ResetEnv
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources:
- [examples/DQN/train.py](examples/DQN/train.py)
- [examples/DDPG/train.py](examples/DDPG/train.py)
- [examples/TD3/train.py](examples/TD3/train.py)
- [examples/SAC/train.py](examples/SAC/train.py)
- [examples/OAC/train.py](examples/OAC/train.py)
- [examples/MADDPG/train.py](examples/MADDPG/train.py)

## Backend Support

PARL algorithms support multiple deep learning frameworks as backends, with implementations available for both PaddlePaddle and PyTorch. The appropriate backend is automatically selected based on the `PARL_BACKEND` environment variable or the available frameworks.

Sources:
- [parl/algorithms/__init__.py](parl/algorithms/__init__.py)

---

