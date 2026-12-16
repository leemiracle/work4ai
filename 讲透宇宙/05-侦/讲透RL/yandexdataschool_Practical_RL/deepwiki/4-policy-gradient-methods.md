<!-- source: DeepWiki mcp.deepwiki.com · repo yandexdataschool/Practical_RL · page 4 Policy Gradient Methods · fetched 2026-12-07 -->

# Policy Gradient Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week06_policy_based/a2c-optional.ipynb](week06_policy_based/a2c-optional.ipynb)
- [week06_policy_based/atari_wrappers.py](week06_policy_based/atari_wrappers.py)
- [week06_policy_based/env_batch.py](week06_policy_based/env_batch.py)
- [week06_policy_based/runners.py](week06_policy_based/runners.py)
- [week09_policy_II/README.md](week09_policy_II/README.md)
- [week09_policy_II/mujoco_wrappers.py](week09_policy_II/mujoco_wrappers.py)
- [week09_policy_II/ppo.ipynb](week09_policy_II/ppo.ipynb)
- [week09_policy_II/seminar_TRPO_pytorch.ipynb](week09_policy_II/seminar_TRPO_pytorch.ipynb)
- [week09_policy_II/seminar_TRPO_tensorflow.ipynb](week09_policy_II/seminar_TRPO_tensorflow.ipynb)
- [week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb](week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb)
- [week09_policy_II/td3_and_sac/logger.py](week09_policy_II/td3_and_sac/logger.py)

</details>



This document provides an overview of policy gradient (PG) methods, a family of reinforcement learning algorithms that directly optimize a parameterized policy without explicitly maintaining a value function. Policy gradient methods are particularly useful for continuous action spaces and stochastic policies, making them versatile solutions for complex reinforcement learning problems.

## Introduction to Policy Gradient Methods

Policy gradient methods focus on directly learning a parameterized policy function that maps states to actions (or action probabilities). Unlike value-based methods like Q-learning that compute an optimal policy from a learned value function, policy-based methods optimize the policy directly using gradient ascent.

```mermaid
flowchart LR
    subgraph "Policy Gradient Methods"
        PG["Basic Policy Gradient"]
        AC["Actor-Critic Methods"]
        APO["Advanced Policy Optimization"]
    end
    
    PG --> AC --> APO
    
    subgraph "Specific Algorithms"
        REINFORCE["REINFORCE"]
        A2C["Advantage Actor-Critic"]
        TRPO["Trust Region Policy Optimization"]
        PPO["Proximal Policy Optimization"]
    end
    
    PG --- REINFORCE
    AC --- A2C
    APO --- TRPO
    APO --- PPO
```

The general process in policy gradient methods involves:
1. Sampling trajectories from the environment using the current policy
2. Calculating the objective function (typically expected return)
3. Computing the gradient of the objective with respect to policy parameters
4. Updating policy parameters using gradient ascent

Sources: [week06_policy_based/a2c-optional.ipynb](), [week09_policy_II/ppo.ipynb](), [week09_policy_II/seminar_TRPO_pytorch.ipynb]()

## Core Components of Policy Gradient Methods

### Policy Network Architecture

At the heart of policy gradient methods is the policy network that outputs either a probability distribution over actions (for discrete action spaces) or means and standard deviations (for continuous action spaces).

```mermaid
flowchart LR
    State["State Input"] --> PolicyNetwork["Policy Network θ"]
    PolicyNetwork --> ActionProbs["Action Probabilities"]
    ActionProbs --> Action["Sampled Action"]
    Action --> Environment["Environment"]
    Environment --> Reward["Reward"]
    Environment --> NextState["Next State"]
    Reward & NextState --> UpdatePolicy["Update Policy Parameters"]
    UpdatePolicy --> PolicyNetwork
```

In the Practical RL codebase, policy networks are typically implemented as multi-layer neural networks. For example, in PPO:

```mermaid
flowchart LR
    Input["Input Layer\n(state features)"] --> Hidden1["Hidden Layer 1\n(64 units, tanh)"] 
    Hidden1 --> Hidden2["Hidden Layer 2\n(64 units, tanh)"]
    Hidden2 --> PolicyHead["Policy Head\n(means & variances)"]
    Hidden2 --> ValueHead["Value Head\n(scalar value)"]
```

Sources: [week09_policy_II/ppo.ipynb:211-234]()

### Trajectory Collection

Policy gradient methods collect trajectories (sequences of states, actions, and rewards) by interacting with the environment. This is done using an environment runner component that tracks interactions with the environment.

```mermaid
classDiagram
    class EnvRunner {
        +env
        +policy
        +nsteps
        +transforms
        +get_next()
        +reset()
    }
    
    class Environment {
        +observation_space
        +action_space
        +step(action)
        +reset()
    }
    
    class Policy {
        +act(inputs)
    }
    
    EnvRunner --> Environment : interacts with
    EnvRunner --> Policy : uses
```

The `EnvRunner` class provides a standard interface for collecting trajectories across different policy gradient implementations:

Sources: [week06_policy_based/runners.py:6-71](), [week09_policy_II/ppo.ipynb:349-415]()

## Advantage Actor-Critic (A2C)

A2C is a policy gradient method that combines policy optimization with value function learning to reduce variance. It uses two networks:

1. **Actor** (policy network): Outputs action probabilities
2. **Critic** (value network): Estimates value function

```mermaid
flowchart LR
    State["State s_t"] --> Actor["Actor (Policy Network)"]
    State --> Critic["Critic (Value Network)"]
    
    Actor --> Action["Action a_t"]
    Critic --> Value["Value V(s_t)"]
    
    Action --> Environment["Environment"]
    Environment --> Reward["Reward r_t"]
    Environment --> NextState["Next State s_{t+1}"]
    
    NextState --> Critic
    Value & Reward & NextState --> Advantage["Advantage A(s_t, a_t)"]
    Advantage --> PolicyLoss["Policy Loss"]
    Value & Reward & NextState --> ValueLoss["Value Loss"]
```

### A2C Loss Functions

The A2C algorithm uses two loss functions:

1. **Value Loss**: MSE between predicted values and target values
```
L_value = (V(s_t) - (r_t + γ*V(s_{t+1})))²
```

2. **Policy Loss**: Negative log probability of actions taken multiplied by advantages
```
L_policy = -log(π(a_t|s_t)) * A(s_t, a_t)
```

Where `A(s_t, a_t)` is the advantage function, often implemented as:
```
A(s_t, a_t) = r_t + γ*V(s_{t+1}) - V(s_t)
```

Sources: [week06_policy_based/a2c-optional.ipynb:186-222](), [week06_policy_based/a2c-optional.ipynb:282-315]()

## Proximal Policy Optimization (PPO)

PPO is an advanced policy gradient method that improves upon A2C by ensuring policy updates are stable and conservative. It introduces a clipped surrogate objective that prevents large policy changes.

### PPO Architecture

```mermaid
flowchart TB
    subgraph "PPO Components"
        direction TB
        PolicyModel["PolicyModel"]
        Policy["Policy Wrapper"]
        EnvRunner["Environment Runner"]
        GAE["Generalized Advantage Estimator"]
        TrajectorySampler["Trajectory Sampler"]
        PPO["PPO Algorithm"]
    end
    
    PolicyModel --> Policy
    Policy --> EnvRunner
    EnvRunner --> GAE
    EnvRunner --> TrajectorySampler
    GAE --> TrajectorySampler
    TrajectorySampler --> PPO
    Policy --> PPO
```

The PPO implementation in the codebase includes:

1. **PolicyModel**: A neural network with separate heads for policy (means and variances for actions) and value function
2. **Policy Wrapper**: Encapsulates the policy model and provides sampling functionality
3. **EnvRunner**: Collects trajectories by interacting with the environment
4. **GAE**: Computes generalized advantage estimates to reduce variance
5. **TrajectorySampler**: Samples minibatches from collected trajectories
6. **PPO Algorithm**: Implements the PPO optimization

Sources: [week09_policy_II/ppo.ipynb:214-234](), [week09_policy_II/ppo.ipynb:277-302](), [week09_policy_II/ppo.ipynb:349-415](), [week09_policy_II/ppo.ipynb:485-497](), [week09_policy_II/ppo.ipynb:555-609](), [week09_policy_II/ppo.ipynb:720-756]()

### PPO Loss Functions

PPO uses a clipped surrogate objective for the policy loss:

```
L_policy = -min(ratio * advantage, clip(ratio, 1-ε, 1+ε) * advantage)
```

Where:
- `ratio = π_new(a|s) / π_old(a|s)` - the ratio of new to old policy probabilities
- `clip(ratio, 1-ε, 1+ε)` - clips the ratio to stay within a small range around 1
- `advantage` - the advantage estimate
- `ε` - a hyperparameter, often set to 0.2

The value function loss is also clipped in PPO:

```
L_value = max(L_simple, L_clipped)
```

Where:
- `L_simple = (V_new(s) - target)²`
- `L_clipped = (V_old(s) + clip(V_new(s) - V_old(s), -ε, ε) - target)²`

This clipping mechanism ensures that both policy and value function updates are conservative, leading to more stable learning.

Sources: [week09_policy_II/ppo.ipynb:674-745]()

### Generalized Advantage Estimation (GAE)

PPO uses GAE to compute advantage estimates with reduced variance:

```mermaid
flowchart LR
    Rewards["Rewards r_t...r_{t+n}"] --> GAE["Generalized Advantage Estimator"]
    Values["Values V(s_t)...V(s_{t+n})"] --> GAE
    TerminalFlags["Terminal Flags"] --> GAE
    GAE --> Advantages["Advantages A_t...A_{t+n}"]
    GAE --> ValueTargets["Value Targets"]
```

The GAE formula:
```
A_t^GAE(γ,λ) = ∑(γλ)^l * δ_{t+l}^V
```

Where:
- `δ_t^V = r_t + γV(s_{t+1}) - V(s_t)` - TD error
- `γ` - discount factor
- `λ` - GAE parameter that controls the bias-variance tradeoff

Sources: [week09_policy_II/ppo.ipynb:452-476](), [week09_policy_II/ppo.ipynb:485-497]()

## Trust Region Policy Optimization (TRPO)

TRPO is another advanced policy gradient method that ensures policy updates remain within a "trust region" by enforcing a constraint on the KL divergence between old and new policies. Unlike PPO, which uses a simpler clipping approach, TRPO solves a constrained optimization problem.

```mermaid
flowchart TB
    subgraph "TRPO Components"
        direction TB
        TRPOAgent["TRPO Agent"]
        Rollout["Rollout Collector"]
        ConjugateGradient["Conjugate Gradient Solver"]
        LineSearch["Line Search"]
        FisherVectorProduct["Fisher Vector Product"]
    end
    
    TRPOAgent --> Rollout
    Rollout --> ConcatenateData["Concatenate Data"]
    ConcatenateData --> ComputeGradient["Compute Policy Gradient"]
    ComputeGradient --> ComputeSearchDirection["Compute Search Direction"]
    ComputeSearchDirection --> FisherVectorProduct
    FisherVectorProduct --> ConjugateGradient
    ConjugateGradient --> LineSearch
    LineSearch --> UpdatePolicy["Update Policy Parameters"]
    UpdatePolicy --> TRPOAgent
```

### TRPO Optimization Process

1. **Collect trajectories** using the current policy
2. **Compute policy gradient** using surrogate loss
3. **Compute Fisher-vector product** which approximates the Hessian
4. **Solve the system of equations** using conjugate gradient to find the update direction
5. **Perform line search** along the direction to ensure the KL constraint is satisfied
6. **Update policy parameters** with the found solution

Sources: [week09_policy_II/seminar_TRPO_pytorch.ipynb:97-156](), [week09_policy_II/seminar_TRPO_pytorch.ipynb:293-409](), [week09_policy_II/seminar_TRPO_pytorch.ipynb:487-512](), [week09_policy_II/seminar_TRPO_pytorch.ipynb:550-616](), [week09_policy_II/seminar_TRPO_pytorch.ipynb:636-671]()

## Continuous Control with Policy Gradients

Policy gradient methods are naturally suited for continuous action spaces. The codebase implements two state-of-the-art continuous control algorithms:

1. **Soft Actor-Critic (SAC)**: Incorporates entropy regularization for improved exploration
2. **Twin Delayed DDPG (TD3)**: Uses twin critics and delayed policy updates to stabilize learning

```mermaid
flowchart LR
    subgraph "Continuous Control Components"
        Actor["Actor Network"]
        Critics["Twin Critics"]
        ReplayBuffer["Experience Replay Buffer"]
        TargetNetworks["Target Networks"]
    end
    
    State["Environment State"] --> Actor
    Actor --> Action["Action"]
    Action --> Environment["Environment"]
    Environment --> Reward["Reward"]
    Environment --> NextState["Next State"]
    
    State & Action --> Critics
    Critics --> QValues["Q-Values"]
    State & Action & Reward & NextState --> ReplayBuffer
    
    ReplayBuffer --> SampleBatch["Sample Batch"]
    SampleBatch --> Critics
    SampleBatch --> Actor
    
    Critics -.-> TargetNetworks
    Actor -.-> TargetNetworks
    TargetNetworks --> ComputeTargets["Compute Q-Targets"]
```

### Key Implementation Differences

| Feature | SAC | TD3 |
|---------|-----|-----|
| Policy Type | Stochastic (Gaussian) | Deterministic with noise |
| Exploration | Automatic via entropy | Explicit noise added to actions |
| Critic Target | Min of twin Q plus entropy bonus | Min of twin Q with clipped noise |
| Policy Update | Every step | Delayed updates (typically every 2 steps) |
| Special Feature | Temperature parameter α | Clipped noise in target policy |

Sources: [week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb:251-322](), [week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb:358-395](), [week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb:725-748]()

## Common Implementation Patterns

Despite the differences in algorithms, several common patterns emerge in the implementation of policy gradient methods:

### Trajectory Processing

```mermaid
flowchart LR
    EnvRunner["Environment Runner"] --> Trajectory["Raw Trajectory"]
    Trajectory --> Preprocess["Preprocess\n(AsArray, GAE)"]
    Preprocess --> ProcessedTrajectory["Processed Trajectory"]
    ProcessedTrajectory --> Sampler["Sample Minibatches"]
    Sampler --> OptimizationLoop["Optimization Loop"]
```

### Network Updates

```mermaid
flowchart LR
    ComputeLoss["Compute Loss"] --> Gradient["Compute Gradient"]
    Gradient --> ClipGradient["Clip Gradient Norm"]
    ClipGradient --> OptimizerStep["Optimizer Step"]
    OptimizerStep --> TargetNetworkUpdate["Update Target Networks\n(if applicable)"]
```

Sources: [week09_policy_II/ppo.ipynb:720-756](), [week06_policy_based/a2c-optional.ipynb:291-315](), [week09_policy_II/seminar_TRPO_pytorch.ipynb:550-616]()

## Conclusion

Policy gradient methods represent a powerful family of reinforcement learning algorithms that directly optimize policies. The Practical RL repository implements several key policy gradient methods:

1. **A2C**: Basic actor-critic with advantage function
2. **TRPO**: Advanced method with trust region constraint
3. **PPO**: Simplified version of TRPO with clipped objective
4. **SAC/TD3**: State-of-the-art methods for continuous control

These implementations follow similar patterns but with key differences in how they balance exploration vs. exploitation, handle variance, and ensure stable learning.

Sources: [week09_policy_II/README.md:1-24]()

---

