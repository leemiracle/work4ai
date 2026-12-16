<!-- source: DeepWiki mcp.deepwiki.com · repo simoninithomas/Deep_reinforcement_learning_Course · extra page Policy Gradient Methods · fetched 2026-12-07 -->

# Policy Gradient Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb](A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb)
- [A2C with Sonic the Hedgehog/agent.py](A2C with Sonic the Hedgehog/agent.py)
- [A2C with Sonic the Hedgehog/architecture.py](A2C with Sonic the Hedgehog/architecture.py)
- [PPO with Sonic the Hedgehog/play.py](PPO with Sonic the Hedgehog/play.py)
- [PPO with Sonic the Hedgehog/readme.md](PPO with Sonic the Hedgehog/readme.md)
- [PPO with Sonic the Hedgehog/sonic_env.py](PPO with Sonic the Hedgehog/sonic_env.py)
- [PPO with Sonic the Hedgehog/test.py](PPO with Sonic the Hedgehog/test.py)
- [PPO with Sonic the Hedgehog/utilities.py](PPO with Sonic the Hedgehog/utilities.py)
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb](Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb)
- [Policy Gradients/Cartpole/assets/catpole.png](Policy Gradients/Cartpole/assets/catpole.png)
- [Policy Gradients/Cartpole/models/checkpoint](Policy Gradients/Cartpole/models/checkpoint)
- [Policy Gradients/Cartpole/models/model.ckpt.data-00000-of-00001](Policy Gradients/Cartpole/models/model.ckpt.data-00000-of-00001)
- [Policy Gradients/Cartpole/models/model.ckpt.index](Policy Gradients/Cartpole/models/model.ckpt.index)
- [Policy Gradients/Cartpole/models/model.ckpt.meta](Policy Gradients/Cartpole/models/model.ckpt.meta)

</details>



This page provides an overview of policy gradient methods implemented in the Deep Reinforcement Learning Course repository. Policy gradient methods are a family of reinforcement learning algorithms that directly optimize policy functions by performing gradient ascent on the policy parameters to maximize expected rewards. This page covers the theoretical foundations and implementation details of three main policy gradient algorithms in the repository: REINFORCE, Advantage Actor-Critic (A2C), and Proximal Policy Optimization (PPO).

For detailed implementation of specific algorithms, see the related pages:
- [REINFORCE Monte Carlo Policy Gradients](#2.1) 
- [Advantage Actor-Critic (A2C)](#2.2)
- [Proximal Policy Optimization (PPO)](#2.3)

## Policy Gradient Methods Overview

Policy gradient methods differ from value-based methods (like DQN) by directly learning the policy function rather than deriving it from a value function. These methods have several advantages:

- They can naturally handle continuous action spaces
- They can learn stochastic policies
- They typically have better convergence properties in many environments
- They can optimize policies directly for complex objectives

### Policy Gradient Family

```mermaid
graph TD
    PG["Policy Gradient Methods"]
    
    PG --> REINFORCE["REINFORCE (Monte Carlo)"]
    PG --> AC["Actor-Critic Methods"]
    
    AC --> A2C["Advantage Actor-Critic (A2C)"]
    AC --> PPO["Proximal Policy Optimization (PPO)"]
    
    REINFORCE -->|"Implemented for"| CP["Cartpole Environment"]
    REINFORCE -->|"Implemented for"| Doom["Doom Environment"]
    
    A2C -->|"Implemented for"| Sonic["Sonic the Hedgehog"]
    PPO -->|"Implemented for"| Sonic
    
    classDef implemented fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class REINFORCE,A2C,PPO implemented;
```

Sources: 
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:1-56]()
- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:1-35]()
- [PPO with Sonic the Hedgehog/readme.md:1-5]()

## Theoretical Background

All policy gradient methods rely on the policy gradient theorem, which states that the gradient of the expected return with respect to the policy parameters can be expressed as:

```
∇θ J(θ) = E[∇θ log(π(a|s,θ)) · Q(s,a)]
```

Where:
- J(θ) is the expected return
- π(a|s,θ) is the policy (probability of taking action a in state s)
- Q(s,a) is the action-value function
- θ represents the policy parameters

Different policy gradient methods vary in how they estimate the action-value function and update the policy parameters.

## Core Algorithms

### REINFORCE

REINFORCE is the most basic policy gradient algorithm, using Monte Carlo sampling to estimate the gradient:

1. Collect complete episodes using the current policy
2. Calculate discounted returns for each timestep
3. Update policy parameters using the policy gradient

```mermaid
flowchart TD
    A["Initialize policy parameters θ"]
    B["Collect episode using policy π(a|s,θ)"]
    C["Calculate returns Gt"]
    D["Discount and normalize rewards"]
    E["Calculate loss: -log(π(at|st,θ)) · Gt"]
    F["Update policy parameters θ"]
    G["Converged?"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G -->|"No"| B
    G -->|"Yes"| H["Final policy π(a|s,θ)"]
```

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:157-179]()
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:284-300]()

### Advantage Actor-Critic (A2C)

A2C improves upon REINFORCE by:
1. Using a critic to estimate the value function
2. Using the advantage function A(s,a) = Q(s,a) - V(s) to reduce variance
3. Enabling parallel environment execution for more efficient training

```mermaid
flowchart TD
    A["Initialize actor and critic networks"]
    B["Collect experiences from multiple environments"]
    C["Calculate advantages using GAE"]
    D["Calculate actor loss and critic loss"]
    E["Update actor and critic parameters"]
    F["Converged?"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F -->|"No"| B
    F -->|"Yes"| G["Final policy"]
```

Sources:
- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:145-176]()
- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:205-239]()
- [A2C with Sonic the Hedgehog/agent.py:25-36]()

### Proximal Policy Optimization (PPO)

PPO further improves A2C by using a clipped objective function to prevent too large policy updates, which improves stability:

```
L^CLIP(θ) = E[min(rt(θ)·At, clip(rt(θ), 1-ε, 1+ε)·At)]
```

Where:
- rt(θ) is the ratio of new policy probability to old policy probability
- At is the advantage estimate
- ε is a small hyperparameter (typically 0.1 or 0.2)

Note: The PPO implementation in this repository is labeled as a work in progress.

Sources:
- [PPO with Sonic the Hedgehog/readme.md:1-5]()

## Network Architectures

The repository implements different neural network architectures for different environments.

### REINFORCE for Cartpole

```mermaid
flowchart LR
    I["Input State
    (4 values)"] --> FC1["FC Layer (10 units)
    with ReLU"]
    FC1 --> FC2["FC Layer (units)
    with ReLU"]
    FC2 --> FC3["FC Layer (2 units)"]
    FC3 --> S["Softmax"]
    S --> O["Action Probabilities"]
```

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:206-245]()

### A2C for Sonic the Hedgehog

```mermaid
flowchart TD
    I["Input: 4 Stacked Frames
    (96x96x4)"] --> N["Normalize Input"]
    N --> C1["Conv Layer 1
    32 filters, 8x8, stride 4"]
    C1 --> C2["Conv Layer 2
    64 filters, 4x4, stride 2"]
    C2 --> C3["Conv Layer 3
    64 filters, 3x3, stride 1"]
    C3 --> FC["Fully Connected 
    512 units"]
    
    FC --> PH["Policy Head
    Linear layer"]
    FC --> VH["Value Head
    Linear layer"]
    
    PH --> P["Action Probabilities"]
    VH --> V["State Value V(s)"]
```

Sources:
- [A2C with Sonic the Hedgehog/architecture.py:8-97]()
- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:152-165]()

## Implementation Details

### Discounting and Normalization

A key component in policy gradient methods is proper reward processing. The repository implements a utility function to discount rewards and normalize them to improve training stability:

```python
def discount_and_normalize_rewards(episode_rewards):
    # Calculate discounted rewards
    discounted_rewards = np.zeros_like(episode_rewards)
    cumulative = 0.0
    for i in reversed(range(len(episode_rewards))):
        cumulative = cumulative * gamma + episode_rewards[i]
        discounted_rewards[i] = cumulative
    
    # Normalize rewards
    mean = np.mean(discounted_rewards)
    std = np.std(discounted_rewards)
    normalized_rewards = (discounted_rewards - mean) / (std)
    
    return normalized_rewards
```

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:167-179]()

### Environment Preprocessing

For complex environments like Sonic the Hedgehog, significant preprocessing is applied:

1. **Frame Processing** - Converting RGB to grayscale, resizing to 96x96
2. **Frame Stacking** - Stacking 4 frames to capture temporal information
3. **Actions Discretization** - Converting continuous actions to discrete ones
4. **Reward Scaling** - Scaling rewards to a reasonable range

Sources:
- [PPO with Sonic the Hedgehog/sonic_env.py:20-153]()
- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:114-139]()

### Parallel Environment Execution

A2C and PPO implementations use parallel environment execution to collect experiences more efficiently:

```python
model.learn(policy=policies.A2CPolicy,
           env=SubprocVecEnv([env.make_train_0, env.make_train_1, ..., env.make_train_12]), 
           nsteps=2048, # Steps per environment
           total_timesteps=10000000,
           gamma=0.99,
           lam=0.95,
           vf_coef=0.5,
           ent_coef=0.01,
           lr=2e-4,
           max_grad_norm=0.5,
           log_interval=10)
```

Sources:
- [A2C with Sonic the Hedgehog/agent.py:25-36]()

## Hyperparameters

The repository uses different hyperparameters for different algorithms and environments:

| Parameter | REINFORCE (Cartpole) | A2C (Sonic) | PPO (Sonic) |
|-----------|---------------------|-------------|-------------|
| Learning Rate | 0.01 | 2e-4 | Work in progress |
| Gamma (discount) | 0.95 | 0.99 | Work in progress |
| Episodes/Steps | 300 episodes | 10M timesteps | Work in progress |
| Value Coef | N/A | 0.5 | Work in progress |
| Entropy Coef | N/A | 0.01 | Work in progress |
| Lambda (GAE) | N/A | 0.95 | Work in progress |
| Grad Norm Clip | N/A | 0.5 | Work in progress |

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:143-150]()
- [A2C with Sonic the Hedgehog/agent.py:25-36]()

## Training Loop Pattern

All policy gradient implementations in the repository follow a similar training pattern:

```mermaid
graph TD
    Init["Initialize network parameters"] --> Loop["Training Loop"]
    Loop --> Collect["Collect experiences"]
    Collect --> Process["Process rewards/advantages"]
    Process --> Update["Update network parameters"]
    Update --> Eval["Evaluate performance"]
    Eval --> Check{"Terminate?"}
    Check -->|"No"| Loop
    Check -->|"Yes"| End["End training"]
```

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:282-350]()
- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:220-239]()

## Conclusion

The repository implements three key policy gradient methods: REINFORCE, A2C, and PPO. Each builds upon the previous one to address specific limitations:

- **REINFORCE**: Simple but high variance, implemented for simpler environments
- **A2C**: Lower variance with critic, parallel environments, implemented for complex environments like Sonic
- **PPO**: More stable updates than A2C, still a work in progress in the repository

These implementations demonstrate the progression of policy gradient methods from basic to advanced, each suited for increasingly complex reinforcement learning tasks.

---

