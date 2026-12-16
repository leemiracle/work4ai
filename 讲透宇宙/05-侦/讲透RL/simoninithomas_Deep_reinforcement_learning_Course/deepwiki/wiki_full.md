# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/css/style.css](docs/assets/css/style.css)
- [docs/assets/img/DRLC Illustration.gif](docs/assets/img/DRLC Illustration.gif)
- [docs/assets/img/doom_reduced.gif](docs/assets/img/doom_reduced.gif)
- [docs/assets/img/mario_reduced.gif](docs/assets/img/mario_reduced.gif)
- [docs/assets/img/projects/doom_reduced.gif](docs/assets/img/projects/doom_reduced.gif)
- [docs/assets/img/projects/mario_reduced.gif](docs/assets/img/projects/mario_reduced.gif)
- [docs/assets/img/projects/projectw4_reduced.gif](docs/assets/img/projects/projectw4_reduced.gif)
- [docs/assets/img/projects/reduced_mujoco.gif](docs/assets/img/projects/reduced_mujoco.gif)
- [docs/assets/img/projectw4_reduced.gif](docs/assets/img/projectw4_reduced.gif)
- [docs/assets/img/reduced_mujoco.gif](docs/assets/img/reduced_mujoco.gif)
- [docs/index.html](docs/index.html)

</details>



This document provides an overview of the Deep Reinforcement Learning Course repository, a comprehensive collection of reinforcement learning algorithm implementations applied to various gaming environments. The repository serves as a companion to the Hugging Face Deep Reinforcement Learning Course, offering practical code examples that demonstrate theoretical concepts in action.

Sources: [docs/index.html:9-13]()

## Repository Structure and Purpose

The repository implements several key reinforcement learning algorithms and applies them to different game environments. It serves as both a learning resource and a practical reference for implementing reinforcement learning techniques in various scenarios.

### Algorithm Hierarchy

```mermaid
graph TD
    subgraph "Reinforcement_Learning_Algorithms"
        PG["Policy Gradient Methods"]
        VB["Value-Based Methods"]
        ET["Exploration Techniques"]
        
        PG --> REINFORCE["REINFORCE Monte Carlo"]
        PG --> AC["Actor-Critic Methods"]
        AC --> A2C["Advantage Actor-Critic"]
        AC --> PPO["Proximal Policy Optimization"]
        
        VB --> DQN["Deep Q-Networks"]
        DQN --> DDQN["Double DQN"]
        DDQN --> DuelingDDQN["Dueling Double DQN"]
        DuelingDDQN --> DuelingDDQNPER["Dueling DDQN with PER"]
        
        ET --> RND["Random Network Distillation"]
    end
```

Sources: [docs/index.html:1-20]()

### Environments and Implementations

The repository includes implementations for various environments, with significant focus on Sonic the Hedgehog, Doom, and challenging exploration environments like Montezuma's Revenge.

```mermaid
graph LR
    subgraph "Algorithms"
        REINFORCE["REINFORCE"]
        A2C["A2C"]
        PPO["PPO"]
        DDDQN["Dueling Double DQN with PER"]
        RND["RND"]
    end
    
    subgraph "Environments"
        Sonic["Sonic the Hedgehog"]
        Doom["Doom"]
        DoomDM["Doom Deathmatch"]
        Cartpole["Cartpole"]
        Montezuma["Montezuma's Revenge"]
        Mario["Super Mario Bros"]
    end
    
    REINFORCE --> Cartpole
    REINFORCE --> Doom
    REINFORCE --> DoomDM
    
    A2C --> Sonic
    PPO --> Sonic
    
    DDDQN --> Doom
    
    RND --> Montezuma
    RND --> Mario
```

Sources: [docs/index.html:1-20]()

## Key Algorithm Implementations

### Policy Gradient Methods

The repository implements three main policy gradient algorithms, which learn by directly optimizing a policy function:

1. **REINFORCE (Monte Carlo Policy Gradients)**: The most basic policy gradient algorithm, implemented for Cartpole and Doom environments. This method uses Monte Carlo sampling to estimate expected returns.

2. **Advantage Actor-Critic (A2C)**: An actor-critic approach implemented for Sonic the Hedgehog. A2C reduces variance in policy gradient estimates by using a value function (critic) alongside the policy (actor).

3. **Proximal Policy Optimization (PPO)**: An advanced policy gradient method also implemented for Sonic the Hedgehog. PPO improves training stability by constraining policy updates through a clipped objective function.

### Value-Based Methods

**Dueling Double DQN with Prioritized Experience Replay (PER)**: A sophisticated variant of DQN implemented for Doom that incorporates several enhancements:
- Dueling architecture that separates state value and action advantage estimation
- Double Q-learning to reduce overestimation bias
- Prioritized Experience Replay to sample important transitions more frequently

### Exploration Techniques

**Random Network Distillation (RND)**: An exploration technique implemented for Montezuma's Revenge and Super Mario Bros, designed to help agents explore environments with sparse rewards by encouraging visits to novel states.

Sources: [docs/index.html:1-20]()

## Implementation Architecture

Across different algorithms, the implementations share common architectural components:

```mermaid
graph TD
    subgraph "Environment_Processing"
        EP["Frame Processing"] --> Crop["Crop"]
        EP --> Normalize["Normalize"]
        EP --> Resize["Resize"]
        EP --> Stack["Frame Stacking"]
    end
    
    subgraph "Neural_Network_Architecture"
        CNN["Convolutional Layers"] --> FC["Fully Connected Layers"]
        FC --> PO["Policy Output"]
        FC --> VO["Value Output"]
    end
    
    subgraph "Training_Components"
        ER["Experience Collection"] --> RW["Reward Processing"]
        RW --> GAE["Generalized Advantage Estimation"]
        RW --> DR["Discounted Returns"]
        DR --> PG["Policy Gradient"]
        PG --> LF["Loss Function"]
        LF --> BPG["Backpropagation"]
    end
    
    subgraph "Advanced_Techniques"
        PER["Prioritized Experience Replay"]
        FQT["Fixed Q-Targets"]
        DoubleQ["Double Q-Learning"]
        DuelingArch["Dueling Architecture"]
        PPOClip["PPO Clipping"]
        EntropyBonus["Entropy Regularization"]
    end
    
    Environment_Processing --> Neural_Network_Architecture
    Neural_Network_Architecture --> Training_Components
```

Sources: [docs/index.html:1-20]()

## Environment Details

### Sonic the Hedgehog

Used with A2C and PPO implementations. This environment tests the agent's ability to navigate complex platforming challenges with varied levels and mechanics.

### Doom

Used with REINFORCE and Dueling Double DQN implementations. This first-person shooter environment provides 3D visual observations and a discrete action space.

### Montezuma's Revenge

Used with the RND implementation. This classic Atari game features sparse rewards and requires sophisticated exploration strategies.

### Other Environments

- **Cartpole**: A classic control problem used with REINFORCE
- **Doom Deathmatch**: A multiplayer variant of Doom used with REINFORCE
- **Super Mario Bros**: A platformer used with RND

Sources: [docs/index.html:1-20]()

## Documentation

The repository's documentation redirects to the Hugging Face Deep Reinforcement Learning course, indicating that it serves as companion code to that educational resource. For detailed information about specific algorithms and implementations, see the related pages:

- For Policy Gradient Methods details, see [Policy Gradient Methods](#2)
- For Value-Based Methods details, see [Value-Based Methods](#3)
- For Exploration Techniques details, see [Exploration Techniques](#4)
- For specific environment implementations, see [Environments](#5)

Sources: [docs/index.html:9-13]()

---

# Page: Policy Gradient Methods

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

# Page: REINFORCE Monte Carlo Policy Gradients

# REINFORCE Monte Carlo Policy Gradients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb](Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb)
- [Policy Gradients/Cartpole/assets/catpole.png](Policy Gradients/Cartpole/assets/catpole.png)
- [Policy Gradients/Cartpole/models/checkpoint](Policy Gradients/Cartpole/models/checkpoint)
- [Policy Gradients/Cartpole/models/model.ckpt.data-00000-of-00001](Policy Gradients/Cartpole/models/model.ckpt.data-00000-of-00001)
- [Policy Gradients/Cartpole/models/model.ckpt.index](Policy Gradients/Cartpole/models/model.ckpt.index)
- [Policy Gradients/Cartpole/models/model.ckpt.meta](Policy Gradients/Cartpole/models/model.ckpt.meta)
- [Policy Gradients/Doom Deathmatch/Doom-deathmatch REINFORCE Monte Carlo Policy gradients.ipynb](Policy Gradients/Doom Deathmatch/Doom-deathmatch REINFORCE Monte Carlo Policy gradients.ipynb)
- [Policy Gradients/Doom Deathmatch/defend_the_center.cfg](Policy Gradients/Doom Deathmatch/defend_the_center.cfg)
- [Policy Gradients/Doom Deathmatch/defend_the_center.wad](Policy Gradients/Doom Deathmatch/defend_the_center.wad)
- [Policy Gradients/Doom Deathmatch/health_gathering.wad](Policy Gradients/Doom Deathmatch/health_gathering.wad)
- [Policy Gradients/Doom Deathmatch/models/models.rar](Policy Gradients/Doom Deathmatch/models/models.rar)
- [Policy Gradients/Doom Deathmatch/state.png](Policy Gradients/Doom Deathmatch/state.png)
- [Policy Gradients/Doom Deathmatch/vizdoom.zip](Policy Gradients/Doom Deathmatch/vizdoom.zip)
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb](Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb)
- [Policy Gradients/Doom/_vizdoom.ini](Policy Gradients/Doom/_vizdoom.ini)
- [Policy Gradients/Doom/assets/Preview.png](Policy Gradients/Doom/assets/Preview.png)

</details>



This page documents the implementation of the REINFORCE Monte Carlo Policy Gradient algorithm in the Deep Reinforcement Learning Course repository. REINFORCE is a policy-based reinforcement learning algorithm that directly optimizes a parameterized policy using gradient ascent on the expected return. The implementations in this repository showcase REINFORCE applied to both simple environments (Cartpole) and complex 3D environments (Doom).

For information about more advanced policy gradient methods like A2C, see [Advantage Actor-Critic (A2C)](#2.2). For PPO, see [Proximal Policy Optimization (PPO)](#2.3).

## Algorithm Overview

REINFORCE is a Monte Carlo policy gradient method that:
1. Samples complete episodes using the current policy
2. Uses the episode returns to update the policy
3. Aims to increase the probability of actions that led to higher returns and decrease the probability of actions that led to lower returns

```mermaid
flowchart TD
    A["Initialize Policy Parameters θ"] --> B["Sample Episode Using Policy π_θ"]
    B --> C["Calculate Discounted Returns G_t"]
    C --> D["Normalize Returns"]
    D --> E["Calculate Policy Gradient Loss"]
    E --> F["Update Policy Parameters θ"]
    F --> G{"Converged?"}
    G -->|"No"| B
    G -->|"Yes"| H["Return Optimized Policy π_θ"]
```

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:67-272]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:96-145]()

## Mathematical Foundation

The REINFORCE algorithm is based on the policy gradient theorem. The objective is to maximize the expected return:

$$J(\theta) = \mathbb{E}_{\pi_\theta} \left[ \sum_{t=0}^{T} \gamma^t r_t \right]$$

The policy gradient is:

$$\nabla_\theta J(\theta) = \mathbb{E}_{\pi_\theta} \left[ \sum_{t=0}^{T} \nabla_\theta \log \pi_\theta(a_t|s_t) G_t \right]$$

Where:
- $\theta$ are the policy parameters
- $\pi_\theta(a_t|s_t)$ is the probability of taking action $a_t$ in state $s_t$
- $G_t = \sum_{k=t}^{T} \gamma^{k-t} r_k$ is the discounted return from time step $t$

In practice, we estimate this gradient using sampled episodes and update the policy parameters using gradient ascent.

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:67-73]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:100-104]()

## Implementation Details

### Discount and Normalize Rewards

A key component of REINFORCE is the processing of rewards. The function below discounts the rewards and normalizes them to reduce variance:

```python
def discount_and_normalize_rewards(episode_rewards):
    discounted_episode_rewards = np.zeros_like(episode_rewards)
    cumulative = 0.0
    for i in reversed(range(len(episode_rewards))):
        cumulative = cumulative * gamma + episode_rewards[i]
        discounted_episode_rewards[i] = cumulative
    
    mean = np.mean(discounted_episode_rewards)
    std = np.std(discounted_episode_rewards)
    discounted_episode_rewards = (discounted_episode_rewards - mean) / (std)
    
    return discounted_episode_rewards
```

This function:
1. Calculates cumulative discounted rewards by iterating backward through the rewards
2. Normalizes the rewards to have zero mean and unit variance

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:160-178]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:334-345]()

### Neural Network Architecture

#### Cartpole Network

For the Cartpole environment, a simple feed-forward neural network is used:

```mermaid
flowchart LR
    subgraph "Neural Network Architecture - Cartpole"
        input["Input Layer
        (State Size=4)"] --> fc1["Fully Connected
        (10 neurons)
        ReLU"]
        fc1 --> fc2["Fully Connected
        (Action Size=2)
        ReLU"]
        fc2 --> fc3["Fully Connected
        (Action Size=2)"]
        fc3 --> softmax["Softmax
        (Action Probabilities)"]
    end
```

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:206-244]()
- [Policy Gradients/Cartpole/assets/catpole.png]()

#### Doom Network

For the Doom environment, a convolutional neural network is used to process image frames:

```mermaid
flowchart LR
    subgraph "Neural Network Architecture - Doom"
        input["Input Layer
        (84x84x4 Stacked Frames)"] --> conv1["Conv1
        (32 filters, 8x8)
        BatchNorm, ELU"]
        conv1 --> conv2["Conv2
        (64 filters, 4x4)
        BatchNorm, ELU"]
        conv2 --> conv3["Conv3
        (128 filters, 4x4)
        BatchNorm, ELU"]
        conv3 --> flat["Flatten Layer"]
        flat --> fc1["Fully Connected
        (512 neurons)
        ELU"]
        fc1 --> logits["Fully Connected
        (Action Size=3)"]
        logits --> softmax["Softmax
        (Action Probabilities)"]
    end
```

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:408-527]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:399-400]()

### Training Pipeline

The training process follows these steps:

```mermaid
flowchart TD
    subgraph "REINFORCE Training Pipeline"
        init["Initialize Environment
        and Neural Network"] --> episode["Start New Episode"]
        episode --> action["Choose Action from Policy"]
        action --> step["Take Action in Environment"]
        step --> store["Store State, Action, Reward"]
        store --> check{"Episode Done?"}
        check -->|"No"| action
        check -->|"Yes"| discount["Discount and
        Normalize Rewards"]
        discount --> loss["Calculate Policy Gradient Loss"]
        loss --> update["Update Policy Parameters"]
        update --> continue{"Training Complete?"}
        continue -->|"No"| episode
        continue -->|"Yes"| end["Return Trained Policy"]
    end
```

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:280-301]()
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:302-680]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:579-670]()

## Environment-Specific Implementations

### Cartpole Implementation

In the Cartpole environment:
- State has 4 dimensions (position, velocity, pole angle, pole velocity)
- 2 possible actions (move left or right)
- The episode ends if the pole falls too far from vertical or the cart moves too far from the center
- Reward of +1 is received for each timestep the pole remains upright

The training loop:

```python
for episode in range(max_episodes):
    state = env.reset()
    episode_rewards = []
    actions_one_hot = []
    states = []
    
    while True:
        # Get action probability distribution
        action_probabilities = sess.run(action_distribution, feed_dict={input_: state.reshape(1, state_size)})
        
        # Choose action according to the probability distribution
        action = np.random.choice(range(action_probabilities.shape[1]), p=action_probabilities.ravel())
        
        # Perform action
        new_state, reward, done, _ = env.step(action)
        
        # Store states, actions, rewards
        states.append(state)
        action_one_hot = np.zeros(action_size)
        action_one_hot[action] = 1
        actions_one_hot.append(action_one_hot)
        episode_rewards.append(reward)
        
        if done:
            # Calculate discounted returns
            discounted_rewards = discount_and_normalize_rewards(episode_rewards)
            
            # Update policy
            loss_, _ = sess.run([loss, train_opt], feed_dict={input_: np.vstack(states),
                                                             actions: np.vstack(actions_one_hot),
                                                             discounted_episode_rewards_: discounted_rewards})
            break
        
        state = new_state
```

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:302-680]()

### Doom Implementation

For Doom, additional preprocessing steps are needed:

1. **Frame Preprocessing**:
   - Crop to remove irrelevant parts of the screen
   - Normalize pixel values to [0,1]
   - Resize to 84x84 pixels (for Doom Health) or 100x160 (for Doom Deathmatch)

2. **Frame Stacking**:
   - Stack 4 consecutive frames to capture motion information
   - For new episodes, duplicate the first frame 4 times

The policy is trained in batches:

```python
def make_batch(batch_size, stacked_frames):
    # Initialize stores for states, actions, rewards
    states, actions, rewards_of_episode, rewards_of_batch, discounted_rewards = [], [], [], [], []
    
    episode_num = 1
    game.new_episode()
    state = game.get_state().screen_buffer
    state, stacked_frames = stack_frames(stacked_frames, state, True)

    while True:
        # Choose action from policy
        action_probability_distribution = sess.run(PGNetwork.action_distribution, 
                                                 feed_dict={PGNetwork.inputs_: state.reshape(1, *state_size)})
        
        # Sample action from distribution
        action = np.random.choice(range(action_probability_distribution.shape[1]), 
                                p=action_probability_distribution.ravel())
        action = possible_actions[action]

        # Perform action
        reward = game.make_action(action)
        done = game.is_episode_finished()

        # Store results
        states.append(state)
        actions.append(action)
        rewards_of_episode.append(reward)
        
        if done:
            # Process episode end
            rewards_of_batch.append(rewards_of_episode)
            discounted_rewards.append(discount_and_normalize_rewards(rewards_of_episode))
            
            # If batch is complete, break
            if len(np.concatenate(rewards_of_batch)) > batch_size:
                break
                
            # Reset for next episode
            rewards_of_episode = []
            episode_num += 1
            game.new_episode()
            
        # ...
```

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:240-254]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:286-315]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:604-670]()
- [Policy Gradients/Doom Deathmatch/Doom-deathmatch REINFORCE Monte Carlo Policy gradients.ipynb:234-250]()

## Loss Function and Optimization

The loss function for both implementations uses softmax cross-entropy with the discounted rewards as weights:

```python
# For Cartpole
neg_log_prob = tf.nn.softmax_cross_entropy_with_logits_v2(logits=fc3, labels=actions)
loss = tf.reduce_mean(neg_log_prob * discounted_episode_rewards_)
train_opt = tf.train.AdamOptimizer(learning_rate).minimize(loss)

# For Doom (similar structure)
neg_log_prob = tf.nn.softmax_cross_entropy_with_logits_v2(logits=self.logits, labels=self.actions)
loss = tf.reduce_mean(neg_log_prob * self.discounted_episode_rewards_)
train_opt = tf.train.RMSPropOptimizer(self.learning_rate).minimize(self.loss)
```

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:235-244]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:518-527]()

## Key Hyperparameters

The following table shows key hyperparameters used in the implementations:

| Hyperparameter | Cartpole | Doom |
|----------------|----------|------|
| Learning Rate | 0.01 | 0.002 |
| Discount Factor (gamma) | 0.95 | 0.95 |
| Max Episodes | 300 | N/A |
| Batch Size | N/A | 1000 timesteps |
| State Size | 4 | [84,84,4] |
| Action Size | 2 | 3 |

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:143-150]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:365-378]()

## Limitations and Challenges

### High Variance

REINFORCE suffers from high variance in gradient estimates because:
1. It uses complete episode returns
2. Returns can vary significantly between episodes
3. Credit assignment is difficult (all actions get credit/blame for all future rewards)

Normalization of returns helps reduce variance but doesn't eliminate the problem.

### Sample Inefficiency

REINFORCE is sample inefficient because:
1. It uses Monte Carlo sampling (complete episodes)
2. It requires many episodes to estimate the gradient accurately
3. Each episode only provides a single gradient update

### Convergence Issues

The algorithm may converge to a suboptimal policy due to:
1. Getting stuck in local optima
2. High variance in gradient estimates
3. Sensitivity to learning rate and other hyperparameters

## Conclusion

REINFORCE is a fundamental policy gradient algorithm that forms the basis for more advanced methods. While it has limitations, it can work well on simple environments like Cartpole. For more complex environments like Doom, it requires careful implementation and tuning.

Advanced policy gradient methods like [A2C](#2.2) and [PPO](#2.3) build upon REINFORCE by introducing baseline functions and other techniques to reduce variance and improve sample efficiency.

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:14-62]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:14-63]()

---

# Page: Advantage Actor-Critic (A2C)

# Advantage Actor-Critic (A2C)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb](A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb)
- [A2C with Sonic the Hedgehog/agent.py](A2C with Sonic the Hedgehog/agent.py)
- [A2C with Sonic the Hedgehog/architecture.py](A2C with Sonic the Hedgehog/architecture.py)
- [A2C with Sonic the Hedgehog/models/260/model.ckpt.data-00000-of-00001](A2C with Sonic the Hedgehog/models/260/model.ckpt.data-00000-of-00001)
- [A2C with Sonic the Hedgehog/models/260/model.ckpt.index](A2C with Sonic the Hedgehog/models/260/model.ckpt.index)
- [A2C with Sonic the Hedgehog/models/260/model.ckpt.meta](A2C with Sonic the Hedgehog/models/260/model.ckpt.meta)
- [A2C with Sonic the Hedgehog/play.py](A2C with Sonic the Hedgehog/play.py)

</details>



This document explains the Advantage Actor-Critic (A2C) implementation for playing Sonic the Hedgehog in the Deep Reinforcement Learning Course repository. For information about other policy gradient methods like REINFORCE, see [REINFORCE Monte Carlo Policy Gradients](#2.1), and for advanced implementations like PPO, see [Proximal Policy Optimization](#2.3).

## 1. Algorithm Overview

Advantage Actor-Critic combines two key components: an actor (policy network) that determines which actions to take, and a critic (value network) that evaluates states to guide the actor's decisions. Unlike vanilla policy gradients, A2C uses the advantage function to reduce variance in training, enabling more stable learning.

The advantage function measures how much better an action is compared to the average action in a given state:

```
A(s,a) = Q(s,a) - V(s)
```

Where Q(s,a) is the expected return of taking action a in state s, and V(s) is the expected return from state s.

### A2C Architecture Diagram

```mermaid
flowchart TD
    subgraph "A2C Components"
        Actor["Actor (Policy Network)"] --> ActionProb["Action Probabilities"]
        Critic["Critic (Value Network)"] --> StateValue["State Value V(s)"]
        Env["Environment: Sonic"] --> State["State (Game Frames)"]
        State --> Actor
        State --> Critic
        ActionProb --> Action["Action Selection"]
        Action --> Env
        Env --> Reward["Reward"]
        Reward --> Advantage["Advantage Calculation"]
        StateValue --> Advantage
        Advantage --> Update["Network Update"]
        Update --> Actor
        Update --> Critic
    end
```

Sources: [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:145-239]()

## 2. Neural Network Architecture

The A2C implementation uses a neural network with shared layers for feature extraction and separate heads for policy and value outputs. This approach allows the network to learn common representations while specializing in both actor and critic functions.

### Network Architecture Diagram

```mermaid
flowchart TD
    Input["Input (Game Frames)"] --> Normalize["Normalize Frames"]
    Normalize --> Conv1["Conv2D: 32 filters, 8x8 kernel, stride 4"]
    Conv1 --> Conv2["Conv2D: 64 filters, 4x4 kernel, stride 2"]
    Conv2 --> Conv3["Conv2D: 64 filters, 3x3 kernel, stride 1"]
    Conv3 --> Flatten["Flatten"]
    Flatten --> FC["Fully Connected: 512 units"]
    FC --> PolicyHead["Policy Head\nFC layer"]
    FC --> ValueHead["Value Head\nFC layer"]
    PolicyHead --> ActionProbs["Action Probabilities"]
    ValueHead --> Value["State Value V(s)"]
```

Sources: [A2C with Sonic the Hedgehog/architecture.py:28-69]()

The network architecture is defined in the `A2CPolicy` class with the following components:

- **Input Processing**: Game frames are normalized by dividing by 255
- **Convolutional Layers**: Three convolutional layers extract spatial features
- **Shared FC Layer**: A fully connected layer with 512 units
- **Policy Head**: Outputs action probabilities
- **Value Head**: Outputs the estimated state value

Sources: [A2C with Sonic the Hedgehog/architecture.py:56-68]()

## 3. Environment Preprocessing

Before feeding game frames to the neural network, the environment applies several preprocessing steps:

1. Converting frames to grayscale
2. Resizing frames to 96x96
3. Stacking 4 frames together to capture temporal information
4. Discretizing the action space to limit possible actions
5. Scaling rewards for better training stability

```mermaid
flowchart LR
    GameFrame["Raw Game Frame"] --> Gray["Convert to Grayscale"]
    Gray --> Resize["Resize to 96x96"]
    Resize --> Stack["Stack 4 Frames"]
    Stack --> Network["Neural Network"]
    
    subgraph "Action Processing"
        Actions["Possible Actions"] --> Discretize["Discretize Actions"]
        Discretize --> ActionSpace["Limited Action Space"]
    end
    
    subgraph "Reward Processing"
        RawReward["Raw Reward"] --> Scale["Scale Reward"]
        Scale --> ProcessedReward["Processed Reward"]
    end
```

Sources: [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:114-139]()

## 4. Training Process

The A2C training process alternates between collecting experiences and updating the network using calculated advantages.

### Advantage Calculation

The implementation uses Generalized Advantage Estimation (GAE) to calculate advantages, which provides a good balance between bias and variance:

```
Advantage = δₜ + γλδₜ₊₁ + γ²λ²δₜ₊₂ + ...
```

Where:
- δₜ = rₜ + γV(sₜ₊₁) - V(sₜ) (the TD error)
- γ is the discount factor (0.99)
- λ is the GAE parameter (0.95)

### Training Loop

```mermaid
sequenceDiagram
    participant Runner
    participant Environment
    participant StepModel
    participant TrainModel
    
    Runner->>Environment: Reset environments
    Environment->>Runner: Initial observations
    loop For each update
        loop Collect experiences (2048 steps)
            Runner->>StepModel: Forward pass (observations)
            StepModel->>Runner: Actions, values
            Runner->>Environment: Take actions
            Environment->>Runner: Next observations, rewards, dones
            Runner->>Runner: Store experiences
        end
        Runner->>Runner: Calculate advantages using GAE
        Runner->>TrainModel: Update policy and value networks
    end
```

Sources: [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:213-239](), [A2C with Sonic the Hedgehog/agent.py:25-36]()

## 5. Implementation Details

### Model Components

The codebase separates the A2C implementation into several key components:

1. **Policy Architecture** (`A2CPolicy` class): Defines the neural network structure
2. **Model**: Creates the training and step models, handles saving/loading weights
3. **Runner**: Collects experiences by running the agent in the environment
4. **Training Function**: Coordinates the training loop and updates

### Key Hyperparameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| nsteps | 2048 | Steps per environment before update |
| total_timesteps | 10000000 | Total training steps |
| gamma | 0.99 | Discount factor |
| lam | 0.95 | GAE parameter |
| vf_coef | 0.5 | Value function loss coefficient |
| ent_coef | 0.01 | Entropy regularization coefficient |
| lr | 2e-4 | Learning rate |
| max_grad_norm | 0.5 | Gradient clipping threshold |

Sources: [A2C with Sonic the Hedgehog/agent.py:26-35]()

## 6. Running the Agent

### Training

To train the A2C agent on Sonic the Hedgehog environments:

1. Ensure you have the game legally acquired (through Steam)
2. Follow the environment setup instructions
3. Run `python agent.py` to start training

The training process uses 13 different Sonic environments simultaneously to improve generalization.

Sources: [A2C with Sonic the Hedgehog/agent.py:15-39](), [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:73-83]()

### Playing with a Trained Agent

To watch a trained agent play:

1. Modify the environment in `play.py` if desired
2. Run `python play.py` to see the agent in action

The script will load the saved model weights and visualize the agent playing.

Sources: [A2C with Sonic the Hedgehog/play.py:15-31](), [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:73-83]()

## 7. Monitoring and Evaluation

During training, the implementation tracks the explained variance, which measures how well the value function predicts returns:

```
ev = 1 - Variance[y - ypredicted] / Variance[y]
```

This metric helps in diagnosing training issues:
- ev = 0: The value function is no better than predicting zero
- ev < 0: The value function is worse than predicting zero (overfitting)
- ev = 1: Perfect prediction

The goal is for this value to approach 1 during training.

Sources: [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:220-239]()

## 8. Relation to Other Algorithms

A2C serves as a foundation for more advanced policy gradient methods like PPO (Proximal Policy Optimization). The key differences are:

| Algorithm | Key Features | Advantages |
|-----------|--------------|------------|
| REINFORCE | Uses full episode returns | Simple implementation |
| A2C | Uses advantage function and critic | Reduced variance, better sample efficiency |
| PPO | Uses clipped objective function | More stable updates, better performance |

Sources: [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:7-16]()

A2C addresses the high variance issue in vanilla policy gradients by using a critic network to estimate state values, resulting in more stable training and better sample efficiency.

---

# Page: Proximal Policy Optimization (PPO)

# Proximal Policy Optimization (PPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb](PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb)
- [PPO with Sonic the Hedgehog/agent.py](PPO with Sonic the Hedgehog/agent.py)
- [PPO with Sonic the Hedgehog/architecture.py](PPO with Sonic the Hedgehog/architecture.py)
- [PPO with Sonic the Hedgehog/assets/PPO.png](PPO with Sonic the Hedgehog/assets/PPO.png)
- [PPO with Sonic the Hedgehog/model.py](PPO with Sonic the Hedgehog/model.py)
- [PPO with Sonic the Hedgehog/play.py](PPO with Sonic the Hedgehog/play.py)
- [PPO with Sonic the Hedgehog/readme.md](PPO with Sonic the Hedgehog/readme.md)
- [PPO with Sonic the Hedgehog/sonic_env.py](PPO with Sonic the Hedgehog/sonic_env.py)
- [PPO with Sonic the Hedgehog/test.py](PPO with Sonic the Hedgehog/test.py)
- [PPO with Sonic the Hedgehog/utilities.py](PPO with Sonic the Hedgehog/utilities.py)

</details>



This document provides technical documentation for the Proximal Policy Optimization (PPO) implementation in the Deep Reinforcement Learning Course repository. PPO is an advanced policy gradient method that improves training stability through policy clipping while maintaining sample efficiency. This implementation is applied to training agents to play Sonic the Hedgehog 2 and 3.

For information about other policy gradient methods like REINFORCE, see [REINFORCE Monte Carlo Policy Gradients](#2.1) or for Advantage Actor-Critic, see [Advantage Actor-Critic (A2C)](#2.2).

## Algorithm Overview

PPO addresses the challenge of determining the optimal step size when updating policies in reinforcement learning. It does this by clipping the policy ratio to prevent excessively large policy updates, which helps maintain training stability.

```mermaid
flowchart TD
    subgraph "PPO Algorithm"
        Init["Initialize parameters θ"]
        Collect["Collect trajectories using current policy πθ"]
        Compute["Compute advantage estimates Â"]
        Update["Update policy by maximizing clipped objective"]
        Repeat["Repeat until convergence"]
        
        Init --> Collect
        Collect --> Compute
        Compute --> Update
        Update --> Repeat
        Repeat --> Collect
    end
    
    subgraph "Clipped Objective Function"
        Standard["Standard objective: 
        ratio * advantage"]
        Clipped["Clipped objective: 
        clip(ratio, 1-ε, 1+ε) * advantage"]
        Final["Final objective: 
        min(standard, clipped)"]
        
        Standard --> Final
        Clipped --> Final
    end
```

Sources: [PPO with Sonic the Hedgehog/model.py:95-121](), [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb:7-22]()

## Implementation Architecture

The PPO implementation consists of several key components that work together to train an agent. The architecture follows an actor-critic design pattern where the policy (actor) and value function (critic) share common network layers.

```mermaid
flowchart TD
    subgraph "Neural Network Architecture"
        Input["Input: Game Frames"]
        Conv1["Conv2D: 32 filters, 8x8, stride 4"]
        Conv2["Conv2D: 64 filters, 4x4, stride 2"]
        Conv3["Conv2D: 64 filters, 3x3, stride 1"]
        FC["Fully Connected: 512 units"]
        PolicyHead["Policy Head: Action Probabilities"]
        ValueHead["Value Head: State-Value V(s)"]
        
        Input --> Conv1
        Conv1 --> Conv2
        Conv2 --> Conv3
        Conv3 --> FC
        FC --> PolicyHead
        FC --> ValueHead
    end
    
    subgraph "Code Components"
        Architecture["architecture.py: 
        PPOPolicy class"]
        Model["model.py:
        Model & Runner classes"]
        Environment["sonic_env.py:
        Environment wrappers"]
        Agent["agent.py:
        Training entry point"]
        
        Architecture <--> Model
        Model <--> Environment
        Model <--> Agent
    end
```

Sources: [PPO with Sonic the Hedgehog/architecture.py:25-99](), [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb:156-187]()

### PPOPolicy Class

The `PPOPolicy` class in [architecture.py]() defines the neural network architecture:

- Input: Game frames (96x96x4)
- Normalization: Scales pixel values to [0,1]
- Three convolutional layers for spatial feature extraction
- A fully connected layer with 512 units
- Separate heads for policy (action distribution) and value function

The architecture is shared between the step model (used for sampling actions) and the train model (used for updating the policy).

Sources: [PPO with Sonic the Hedgehog/architecture.py:28-99]()

### Model Class

The `Model` class in [model.py]() encapsulates the PPO algorithm:

1. Creates the step model and train model using the policy architecture
2. Defines the loss function:
   - Policy loss with clipping to limit policy changes
   - Value function loss with clipping
   - Entropy bonus to encourage exploration
3. Sets up optimization with RMSProp and gradient clipping
4. Provides methods for training, saving, and loading the model

Sources: [PPO with Sonic the Hedgehog/model.py:27-199]()

## Training Process

The training process alternates between data collection and policy updates, following the PPO algorithm.

```mermaid
flowchart TD
    subgraph "PPO Training Loop"
        InitEnv["Initialize environments (13 Sonic levels)"]
        CreateModel["Create step_model & train_model"]
        CollectData["Collect mini-batch of experiences (Runner)"]
        ComputeReturns["Compute returns & advantages (GAE)"]
        UpdatePolicy["Update policy & value function (multiple epochs)"]
        SaveModel["Save model checkpoint"]
        Repeat["Repeat until max timesteps"]
        
        InitEnv --> CreateModel
        CreateModel --> CollectData
        CollectData --> ComputeReturns
        ComputeReturns --> UpdatePolicy
        UpdatePolicy --> SaveModel
        SaveModel --> Repeat
        Repeat -->|"If not done"| CollectData
    end
    
    subgraph "Runner Data Collection"
        Observe["Get observations from environments"]
        ActionSample["Sample actions from current policy"]
        TakeActions["Take actions in environments"]
        RecordData["Record states, actions, rewards, etc."]
        CalculateAdvantage["Calculate advantages using GAE"]
        
        Observe --> ActionSample
        ActionSample --> TakeActions
        TakeActions --> RecordData
        RecordData --> CalculateAdvantage
    end
```

Sources: [PPO with Sonic the Hedgehog/model.py:202-303](), [PPO with Sonic the Hedgehog/model.py:320-454]()

### Runner Class

The `Runner` class in [model.py]() is responsible for collecting experience batches:

1. Takes steps in multiple environments in parallel using the current policy
2. Records observations, actions, rewards, values, and done flags
3. Calculates returns and advantages using Generalized Advantage Estimation (GAE)
4. Returns processed batches for training

Sources: [PPO with Sonic the Hedgehog/model.py:202-303]()

### Training Updates

The `learn` function in [model.py]() orchestrates the training process:

1. Creates the model and runner
2. For each update iteration:
   - Collects a batch of experiences
   - Performs multiple optimization epochs on the collected data
   - Randomly shuffles and splits data into mini-batches
   - Updates the policy and value function
   - Logs metrics and saves model checkpoints
   - Evaluates the agent on test levels

Key hyperparameters used in the implementation:

| Parameter | Value | Description |
|-----------|-------|-------------|
| nsteps | 2048 | Steps per environment |
| total_timesteps | 10,000,000 | Total timesteps for training |
| gamma | 0.99 | Discount factor |
| lam | 0.95 | GAE lambda parameter |
| vf_coef | 0.5 | Value function loss coefficient |
| ent_coef | 0.01 | Entropy bonus coefficient |
| lr | 2e-4 | Learning rate |
| cliprange | 0.1 | PPO clipping parameter |
| max_grad_norm | 0.5 | Gradient clipping threshold |
| noptepochs | 4 | Number of training epochs per update |
| nminibatches | 8 | Number of mini-batches per update |

Sources: [PPO with Sonic the Hedgehog/model.py:320-454](), [PPO with Sonic the Hedgehog/agent.py:24-49]()

## Environment Setup

The implementation uses custom environment wrappers to process Sonic game frames and adapt the action space for reinforcement learning.

```mermaid
flowchart LR
    subgraph "Environment Pipeline"
        RawEnv["Retro Contest Environment"]
        Actions["ActionsDiscretizer"]
        Rewards["RewardScaler"]
        Frames["PreprocessFrame"]
        Stack["FrameStack (4 frames)"]
        Backtrack["AllowBacktracking"]
        
        RawEnv --> Actions
        Actions --> Rewards
        Rewards --> Frames
        Frames --> Stack
        Stack --> Backtrack
    end
    
    subgraph "Sonic Games & Levels"
        SonicLevels["13 Training Levels
        From Sonic 2 & 3"]
        ParallelEnvs["SubprocVecEnv
        (13 parallel environments)"]
        
        SonicLevels --> ParallelEnvs
        ParallelEnvs --> RawEnv
    end
```

Sources: [PPO with Sonic the Hedgehog/sonic_env.py:20-152](), [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb:118-150]()

### Environment Wrappers

The `sonic_env.py` file defines several wrappers that modify the environment:

1. `PreprocessFrame`: Converts frames to grayscale and resizes to 96x96
2. `ActionsDiscretizer`: Converts continuous action space to discrete actions
3. `RewardScaler`: Scales rewards by a factor of 0.01 for numerical stability
4. `AllowBacktracking`: Modifies rewards to encourage exploration by tracking maximum x-position
5. `FrameStack`: Stacks 4 consecutive frames to capture motion

Training uses a vector of 13 environments (different Sonic levels) to prevent overfitting and encourage generalization.

Sources: [PPO with Sonic the Hedgehog/sonic_env.py:20-152](), [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb:118-150]()

## Usage

### Training the Agent

To train a new agent, run the `agent.py` script which creates 13 parallel Sonic environments and trains using the PPO algorithm with the specified hyperparameters:

```bash
python agent.py
```

The script saves model checkpoints in the `models/` directory at regular intervals.

Sources: [PPO with Sonic the Hedgehog/agent.py:15-55](), [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb:74-83]()

### Evaluation

To test the trained agent on a specific level, modify the environment in `play.py` and run:

```bash
python play.py
```

This will load a saved model checkpoint and visualize the agent playing the specified level.

Sources: [PPO with Sonic the Hedgehog/play.py:15-57](), [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb:74-83]()

## Performance Monitoring

The implementation includes a monitoring system to track training progress:

- Policy loss: Measures how much the policy is changing
- Value loss: Measures how well the value function predicts returns
- Explained variance: Indicates how well the value function explains the observed returns (higher is better)
- Mean test score: Evaluates the agent on test levels to track generalization

These metrics are logged during training and can be used to diagnose issues or optimize hyperparameters.

Sources: [PPO with Sonic the Hedgehog/model.py:422-451]()

---

# Page: Value-Based Methods

# Value-Based Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb](Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb)
- [Dueling Double DQN with PER and fixed-q targets/assets/Preview.png](Dueling Double DQN with PER and fixed-q targets/assets/Preview.png)
- [Dueling Double DQN with PER and fixed-q targets/assets/doom.gif](Dueling Double DQN with PER and fixed-q targets/assets/doom.gif)
- [Dueling Double DQN with PER and fixed-q targets/assets/stack.png](Dueling Double DQN with PER and fixed-q targets/assets/stack.png)
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.cfg](Dueling Double DQN with PER and fixed-q targets/deadly_corridor.cfg)
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.wad](Dueling Double DQN with PER and fixed-q targets/deadly_corridor.wad)
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor_testing.cfg](Dueling Double DQN with PER and fixed-q targets/deadly_corridor_testing.cfg)
- [Dueling Double DQN with PER and fixed-q targets/models/models link.txt](Dueling Double DQN with PER and fixed-q targets/models/models link.txt)

</details>



This page provides an overview of value-based reinforcement learning methods implemented in the Deep Reinforcement Learning Course repository. Value-based methods estimate the expected return (value) of taking certain actions in certain states and derive policies based on these value estimates. This page focuses on Deep Q-Networks (DQN) and its improvements as implemented in the repository, particularly Dueling Double DQN with Prioritized Experience Replay (DDDQN with PER).

For information about policy gradient methods, see [Policy Gradient Methods](#2).

## Value-Based Methods Overview

Value-based methods in reinforcement learning focus on estimating state-value functions (V(s)) or action-value functions (Q(s,a)) to determine optimal policies. Unlike policy gradient methods that directly learn policy functions, value-based methods derive policies by selecting actions that maximize the estimated value.

### Hierarchy of Value-Based Methods

```mermaid
graph TD
    subgraph "Value-Based Methods"
        QL["Q-Learning"] --> DQN["Deep Q-Network"]
        DQN --> DDQN["Double DQN"]
        DDQN --> DuelDQN["Dueling DQN"]
        DuelDQN --> DDDQNPER["Dueling Double DQN with PER and Fixed Q-targets"]
    end
    
    subgraph "Key Improvements"
        EXP["Experience Replay"] --- DQN
        FQT["Fixed Q-Targets"] --- DQN
        DOUBLE["Double Learning"] --- DDQN
        DUEL["Value/Advantage Separation"] --- DuelDQN
        PER["Prioritized Experience Replay"] --- DDDQNPER
    end
```

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:3-73]()

## Deep Q-Network (DQN)

Deep Q-Network (DQN) combines traditional Q-learning with deep neural networks to approximate the action-value function in complex state spaces. The implementation in this repository focuses on two key innovations from the original DQN paper:

1. **Experience Replay**: Storing and randomly sampling previous experiences to break correlations between sequential samples
2. **Fixed Q-targets**: Using a separate network for generating target values to stabilize training

### DQN Improvements

The repository implements several important improvements over the basic DQN algorithm:

| Improvement | Description | Problem Addressed |
|-------------|-------------|-------------------|
| Double DQN | Uses two networks for action selection and evaluation | Reduces overestimation bias |
| Dueling DQN | Separates value and advantage estimation | Better estimation of state values |
| Prioritized Experience Replay | Samples important transitions more frequently | More efficient learning from important experiences |
| Fixed Q-targets | Periodically updates target network | Stabilizes training |

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:62-73](), [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:327-357]()

## Dueling Double DQN with PER

The repository implements a state-of-the-art value-based method that combines multiple improvements to DQN: Dueling architecture, Double Q-learning, Prioritized Experience Replay, and fixed Q-targets.

### Neural Network Architecture

The Dueling DQN architecture separates the estimation of state values and action advantages, allowing the network to learn which states are valuable without having to learn the effect of each action in each state.

```mermaid
graph TD
    subgraph "DDDQNNet Architecture"
        INPUT["Input State<br>(100x120x4)"] --> CONV1["Conv1<br>32 filters, 8x8, stride 4"]
        CONV1 --> ELU1["ELU Activation"]
        ELU1 --> CONV2["Conv2<br>64 filters, 4x4, stride 2"]
        CONV2 --> ELU2["ELU Activation"]
        ELU2 --> CONV3["Conv3<br>128 filters, 4x4, stride 2"]
        CONV3 --> ELU3["ELU Activation"]
        ELU3 --> FLAT["Flatten Layer"]
        
        FLAT --> SPLIT["Split into Two Streams"]
        
        SPLIT --> VFC["Value Stream<br>Fully Connected 512"]
        SPLIT --> AFC["Advantage Stream<br>Fully Connected 512"]
        
        VFC --> VOUT["Value Output<br>Fully Connected 1"]
        AFC --> AOUT["Advantage Output<br>Fully Connected 7"]
        
        VOUT --> COMBINE["Combining Layer<br>Q(s,a) = V(s) + (A(s,a) - mean(A(s)))"]
        AOUT --> COMBINE
        
        COMBINE --> OUTPUT["Q-Values Output"]
    end
```

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:383-499]()

### Prioritized Experience Replay

The implementation uses a custom SumTree data structure for efficient sampling of experiences based on their priority (TD error). This allows the agent to learn more efficiently by focusing on experiences from which it can learn the most.

```mermaid
graph TD
    subgraph "Prioritized Experience Replay"
        MEM["Memory Class"] --> STORE["Store Experience<br>with max priority"]
        MEM --> SAMPLE["Sample Batch<br>based on priorities"]
        MEM --> UPDATE["Update Priorities<br>based on TD error"]
        
        STORE --> TREE["SumTree Data Structure"]
        SAMPLE --> TREE
        UPDATE --> TREE
        
        TREE --> CALC["Calculate Sampling<br>Probabilities"]
        TREE --> WEIGHT["Calculate Importance<br>Sampling Weights"]
        
        subgraph "SumTree Structure"
            ROOT["Root Node<br>(Sum of all priorities)"]
            PARENT["Parent Nodes<br>(Sum of children)"]
            LEAF["Leaf Nodes<br>(Priority values)"]
            DATA["Data Array<br>(Experiences)"]
            
            ROOT --> PARENT
            PARENT --> LEAF
            LEAF --> DATA
        end
    end
```

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:559-787]()

## Training Process

The training process for the Dueling Double DQN with PER involves several key steps:

```mermaid
flowchart TD
    subgraph "Training Process"
        INIT["Initialize Networks<br>DQNetwork & TargetNetwork"] --> PRE["Pretraining Phase<br>Fill memory with random experiences"]
        PRE --> TRAIN["Training Loop"]
        
        TRAIN --> EXP["Step 1: Take action<br>using epsilon-greedy"]
        EXP --> STORE["Step 2: Store experience<br>in PER memory"]
        STORE --> SAMPLE["Step 3: Sample batch<br>based on priorities"]
        SAMPLE --> FEED["Step 4: Feed batch to<br>DQNetwork"]
        FEED --> LOSS["Step 5: Calculate loss<br>with importance sampling weights"]
        LOSS --> BACK["Step 6: Backpropagate<br>and update weights"]
        BACK --> UPDATE["Step 7: Update priorities<br>based on TD error"]
        UPDATE --> TAU["Step 8: Every tau steps<br>update target network"]
        TAU --> DECAY["Step 9: Decay exploration<br>probability"]
        DECAY --> NEXT["Step 10: Move to<br>next state"]
        NEXT --> REPEAT["Repeat until<br>convergence"]
    end
```

### Key Hyperparameters

The implementation uses the following hyperparameters for training:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Learning rate | 0.00025 | Rate at which network weights are updated |
| Gamma | 0.95 | Discount factor for future rewards |
| Epsilon start | 1.0 | Initial exploration probability |
| Epsilon end | 0.01 | Final exploration probability |
| Epsilon decay | 0.00005 | Rate of decay for exploration probability |
| Batch size | 64 | Number of experiences used for training at once |
| Memory size | 100,000 | Number of experiences stored in memory |
| Target update frequency (tau) | 10,000 | Steps between target network updates |

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:327-357]()

## Environment: Doom Deadly Corridor

The implementation uses the Doom "Deadly Corridor" scenario as the testing environment. In this scenario, the agent needs to navigate a corridor with enemies on both sides and reach a green vest at the end of the corridor.

### Environment Configuration

The environment is configured through the `deadly_corridor.cfg` file with the following key settings:

| Setting | Value | Description |
|---------|-------|-------------|
| Screen resolution | 160x120 | Size of the game screen |
| Screen format | GRAY8 | Grayscale format (reduces complexity) |
| Available actions | 7 | Move left/right, turn left/right, move forward/backward, attack |
| Episode timeout | 2100 | Maximum number of steps per episode |
| Death penalty | 100 | Penalty for dying |
| Reward | Change in distance to vest | Proportional to agent's progress toward the vest |

### Frame Preprocessing

Before being fed to the neural network, frames are preprocessed to reduce complexity:

1. **Cropping**: Remove parts with no useful information
2. **Resizing**: Resize to 100x120 pixels
3. **Normalization**: Normalize pixel values to [0,1]
4. **Frame stacking**: Stack 4 consecutive frames to capture motion

```mermaid
graph LR
    subgraph "Frame Preprocessing Pipeline"
        RAW["Raw Frame<br>160x120"] --> CROP["Crop Frame<br>Remove irrelevant parts"]
        CROP --> NORM["Normalize Pixels<br>Scale to [0,1]"]
        NORM --> RESIZE["Resize<br>to 100x120"]
        RESIZE --> STACK["Stack 4 Frames<br>Final shape: 100x120x4"]
    end
```

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:235-247](), [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:278-307](), [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.cfg:1-44]()

## Implementation Components

The implementation consists of the following key components:

```mermaid
graph TD
    subgraph "Implementation Components"
        ENV["Environment<br>Doom Deadly Corridor"] --> PREPROC["Frame Preprocessing<br>Crop, Resize, Normalize, Stack"]
        PREPROC --> DQNET["DQNetwork<br>Dueling Architecture"]
        DQNET --> TRAIN["Training Process<br>Double Q-learning"]
        
        MEM["Memory<br>Prioritized Experience Replay"] --> TRAIN
        TARGET["TargetNetwork<br>Fixed Q-targets"] --> TRAIN
        
        TRAIN --> POLICY["Policy<br>Epsilon-greedy with decay"]
        POLICY --> ACTION["Action Selection"]
        ACTION --> ENV
    end
```

### Class Structure

The implementation is organized around the following key classes and functions:

| Component | Role |
|-----------|------|
| `DDDQNNet` | Neural network class with dueling architecture for both main and target networks |
| `SumTree` | Data structure for efficient prioritized sampling |
| `Memory` | Class that manages experience storage and prioritized sampling |
| `preprocess_frame` | Function that processes raw frames for the network |
| `stack_frames` | Function that stacks multiple frames to capture motion |
| `create_environment` | Function that initializes the Doom environment |

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:383-499](), [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:559-787]()

## Results and Comparison

After training, the Dueling Double DQN with PER agent learns to navigate the corridor, avoiding or killing enemies to reach the vest. The implementation demonstrates how combining multiple improvements to the basic DQN algorithm results in more stable and efficient learning.

The repository documentation notes that this implementation requires approximately 3 hours of training on CPU or 2 days on GPU to achieve optimal performance.

Compared to policy gradient methods (like REINFORCE, A2C, and PPO), value-based methods like DDDQN with PER can be more sample-efficient but may struggle with continuous action spaces. For tasks with discrete action spaces like the Doom environment, value-based methods offer a powerful approach.

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:7-15]()

## Summary

The Dueling Double DQN with PER implementation in this repository represents a state-of-the-art value-based method that combines multiple improvements to the basic DQN algorithm:

1. **Dueling architecture**: Separates value and advantage estimation
2. **Double Q-learning**: Reduces overestimation bias
3. **Prioritized Experience Replay**: Focuses learning on important experiences
4. **Fixed Q-targets**: Stabilizes training

These improvements result in more stable and efficient learning, allowing the agent to successfully learn complex behaviors in challenging environments like the Doom Deadly Corridor scenario.

---

# Page: Dueling Double DQN with PER

# Dueling Double DQN with PER

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb](Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb)
- [Dueling Double DQN with PER and fixed-q targets/assets/Preview.png](Dueling Double DQN with PER and fixed-q targets/assets/Preview.png)
- [Dueling Double DQN with PER and fixed-q targets/assets/doom.gif](Dueling Double DQN with PER and fixed-q targets/assets/doom.gif)
- [Dueling Double DQN with PER and fixed-q targets/assets/doom.png](Dueling Double DQN with PER and fixed-q targets/assets/doom.png)
- [Dueling Double DQN with PER and fixed-q targets/assets/model.png](Dueling Double DQN with PER and fixed-q targets/assets/model.png)
- [Dueling Double DQN with PER and fixed-q targets/assets/stack.png](Dueling Double DQN with PER and fixed-q targets/assets/stack.png)
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.cfg](Dueling Double DQN with PER and fixed-q targets/deadly_corridor.cfg)
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.wad](Dueling Double DQN with PER and fixed-q targets/deadly_corridor.wad)
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor_testing.cfg](Dueling Double DQN with PER and fixed-q targets/deadly_corridor_testing.cfg)
- [Dueling Double DQN with PER and fixed-q targets/models/models link.txt](Dueling Double DQN with PER and fixed-q targets/models/models link.txt)

</details>



This page documents the implementation of a Dueling Double Deep Q Network (DDDQN) with Prioritized Experience Replay (PER) for the Doom video game environment. This advanced reinforcement learning algorithm combines several enhancements to the basic DQN algorithm to achieve improved learning efficiency and performance.

## Algorithm Overview

Dueling Double DQN with PER integrates three key improvements to the standard DQN algorithm:

1. **Dueling Network Architecture**: Separates the estimation of state values and action advantages
2. **Double Q-learning**: Reduces overestimation bias by decoupling action selection and evaluation 
3. **Prioritized Experience Replay**: Samples important transitions more frequently for improved learning

The implementation is applied to the "deadly corridor" scenario in the Doom environment, where an agent must navigate a corridor with enemies to reach a vest at the end.

```mermaid
graph TD
    subgraph "Algorithm Components"
        DQN["DQN (Base Algorithm)"]
        Dueling["Dueling Architecture"]
        Double["Double Q-learning"]
        PER["Prioritized Experience Replay"]
        
        DQN --> Dueling
        DQN --> Double
        DQN --> PER
        
        Dueling & Double & PER --> DDDQN["Dueling Double DQN with PER"]
    end
    
    subgraph "Environment"
        DDDQN --> Doom["Doom (deadly_corridor)"]
    end
    
    subgraph "Pipeline"
        State["Game State"] --> Preprocess["Frame Preprocessing"]
        Preprocess --> Stack["Frame Stacking"]
        Stack --> Network["DDDQN Network"]
        Network --> Action["Action Selection"]
        Action --> Env["Environment Step"]
        Env --> Reward["Reward"]
        Env --> NextState["Next State"]
        
        Experience["Experience (s,a,r,s')"] --> Memory["PER Memory"]
        State & Action & Reward & NextState --> Experience
        
        Memory --> Sampling["Sample Batch"]
        Sampling --> Update["Network Update"]
    end
```

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:1-98]()

## Architecture Components

### Dueling Network Architecture

The Dueling architecture splits the traditional Q-network into two separate streams:

1. **Value Stream**: Estimates the value of being in a particular state (V(s))
2. **Advantage Stream**: Estimates the advantage of taking a specific action in that state (A(s,a))

These streams are then combined to produce Q-values using the formula:

Q(s,a) = V(s) + (A(s,a) - 1/|A| * sum(A(s,a')))

This aggregation helps the network learn which states are valuable regardless of the actions taken.

```mermaid
graph TD
    Input["Input (100x120x4)"] --> Conv1["Conv2D (32 filters, 8x8 kernel, stride 4)"]
    Conv1 --> ELU1["ELU Activation"]
    ELU1 --> Conv2["Conv2D (64 filters, 4x4 kernel, stride 2)"]
    Conv2 --> ELU2["ELU Activation"]
    ELU2 --> Conv3["Conv2D (128 filters, 4x4 kernel, stride 2)"]
    Conv3 --> ELU3["ELU Activation"]
    ELU3 --> Flatten["Flatten Layer"]
    
    Flatten --> ValueFC["Value Stream: Dense(512)"]
    Flatten --> AdvFC["Advantage Stream: Dense(512)"]
    
    ValueFC --> ValueOut["Value Output: Dense(1)"]
    AdvFC --> AdvOut["Advantage Output: Dense(action_size)"]
    
    ValueOut --> Aggregation["Aggregation Layer"]
    AdvOut --> Aggregation
    
    Aggregation --> QValues["Q-Values Output"]
```

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:376-499]()

### Double Q-Learning

Double Q-learning addresses the overestimation bias in standard Q-learning by using two separate networks:

1. **DQNetwork**: The primary network for action selection
2. **TargetNetwork**: A secondary network for action evaluation

The target network parameters are periodically updated to match the primary network (every `max_tau` steps). This separation helps provide more stable target values during training.

```mermaid
graph LR
    subgraph "Double Q-Learning"
        DQN["DQNetwork"] --> Select["Action Selection"]
        Target["TargetNetwork"] --> Evaluate["Action Evaluation"]
        
        Evaluate --> TDTarget["TD Target"]
        Select --> Action["Selected Action"]
        
        DQN --> Update["Update Network"]
        Update --> DQN
        
        DQN -- "Copy weights every max_tau steps" --> Target
    end
```

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:508-516](), [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:338-340]()

### Prioritized Experience Replay (PER)

PER improves the learning efficiency by sampling transitions with higher expected learning progress more frequently. It uses a SumTree data structure to efficiently store and sample experiences based on their priority.

```mermaid
graph TD
    subgraph "SumTree Structure"
        Root["Root (Sum of all priorities)"] --> L1_1["Parent Node 1"]
        Root --> L1_2["Parent Node 2"]
        
        L1_1 --> L2_1["Leaf Node 1 (Priority)"]
        L1_1 --> L2_2["Leaf Node 2 (Priority)"]
        L1_2 --> L2_3["Leaf Node 3 (Priority)"]
        L1_2 --> L2_4["Leaf Node 4 (Priority)"]
        
        L2_1 --- D1["Experience 1"]
        L2_2 --- D2["Experience 2"]
        L2_3 --- D3["Experience 3"]
        L2_4 --- D4["Experience 4"]
    end
    
    subgraph "PER Process"
        Store["Store Experience"] --> MaxP["Assign max priority"]
        MaxP --> AddTree["Add to SumTree"]
        
        Sample["Sample Batch"] --> Segment["Divide priority range into segments"]
        Segment --> SampleV["Sample value from each segment"]
        SampleV --> Retrieve["Retrieve experiences"]
        Retrieve --> ISWeights["Calculate IS weights"]
        
        Train["Train Network"] --> CalculateTD["Calculate TD error"]
        CalculateTD --> UpdateP["Update priorities"]
    end
```

The key components of PER are:

1. **SumTree**: A binary tree data structure where:
   - Leaf nodes store experience priorities
   - Parent nodes store the sum of their children's priorities
   - The root node contains the sum of all priorities

2. **Importance Sampling Weights**: Corrects the bias introduced by non-uniform sampling

3. **Priority Update**: After learning from a batch, the priorities are updated based on the TD error

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:559-699](), [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:707-812]()

## Implementation Details

### Network Definition

The network is implemented as the `DDDQNNet` class with TensorFlow, containing:
- Three convolutional layers with ELU activations
- Two separate streams for value and advantage
- An aggregation layer combining the streams
- Loss calculation with importance sampling weights for PER

```python
class DDDQNNet:
    def __init__(self, state_size, action_size, learning_rate, name):
        # Network structure 
        # Input -> Conv layers -> Split into Value and Advantage streams -> Aggregate
```

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:383-499]()

### Frame Preprocessing

Before being fed into the network, frames from the Doom environment undergo several preprocessing steps:

1. **Cropping**: Remove uninformative parts of the frame
2. **Normalization**: Scale pixel values to [0,1]
3. **Resizing**: Resize to 100x120 pixels
4. **Frame Stacking**: Stack 4 consecutive frames to capture motion

```mermaid
graph LR
    Frame["Raw Frame"] --> Crop["Crop Frame"]
    Crop --> Normalize["Normalize Pixels"]
    Normalize --> Resize["Resize to 100x120"]
    Resize --> Stack["Stack 4 Frames"]
    Stack --> Input["Network Input (100x120x4)"]
```

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:235-247](), [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:278-307]()

### Training Process

The training process follows these steps:

1. **Initialization**:
   - Create the primary and target networks
   - Initialize the PER memory
   - Preload memory with random experiences

2. **Training Loop**:
   - Choose action using epsilon-greedy policy
   - Execute action in environment
   - Store experience in PER memory
   - Sample batch from memory (prioritized)
   - Calculate TD targets using Double Q-learning
   - Update network weights
   - Periodically update target network
   - Decay exploration rate (epsilon)

3. **Evaluation**:
   - Test the trained model on the environment
   - Calculate average reward

```mermaid
graph TD
    Start["Initialize Networks & Memory"] --> Preload["Preload Memory"]
    Preload --> Loop["Training Loop"]
    
    subgraph "Episode Loop"
        Loop --> NewEp["New Episode"]
        NewEp --> ActionLoop["Action Loop"]
        
        subgraph "Action Selection"
            ActionLoop --> State["Process State"]
            State --> EpsilonGreedy["Epsilon-Greedy Policy"]
            EpsilonGreedy --> RandomAct["Random Action (Prob: epsilon)"]
            EpsilonGreedy --> PredictAct["Predicted Action (Prob: 1-epsilon)"]
            RandomAct --> Action["Selected Action"]
            PredictAct --> Action
        end
        
        Action --> Step["Execute in Environment"]
        Step --> Store["Store Experience in PER"]
        Store --> Learn["Learn from Batch"]
        
        subgraph "Learning Step"
            Learn --> Sample["Sample Batch from PER"]
            Sample --> TDTarget["Calculate TD Targets"]
            TDTarget --> UpdateWeights["Update Network Weights"]
            UpdateWeights --> UpdatePriorities["Update Priorities in PER"]
        end
        
        Learn --> UpdateTarget["Update Target Network (every tau steps)"]
        UpdateTarget --> DecayEpsilon["Decay Epsilon"]
        DecayEpsilon --> NextStep["Next Step or End Episode"]
        NextStep --> ActionLoop
        NextStep -- "End of Episode" --> NewEp
    end
    
    Loop -- "End of Training" --> Test["Test Model"]
```

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:832-1021]()

### Hyperparameters

The implementation uses the following key hyperparameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| state_size | [100,120,4] | Input dimensions (width, height, channels) |
| action_size | 7 | Number of possible actions |
| learning_rate | 0.00025 | Learning rate for RMSProp optimizer |
| total_episodes | 5000 | Total episodes for training |
| max_steps | 5000 | Maximum steps per episode |
| batch_size | 64 | Batch size for training |
| max_tau | 10000 | Steps before target network update |
| explore_start | 1.0 | Initial exploration rate |
| explore_stop | 0.01 | Minimum exploration rate |
| decay_rate | 0.00005 | Exponential decay rate for exploration |
| gamma | 0.95 | Discount factor |
| memory_size | 100000 | Size of replay memory |
| pretrain_length | 100000 | Initial experiences to collect before training |
| PER_e | 0.01 | Small constant to ensure non-zero priority |
| PER_a | 0.6 | Priority exponent (controls how much prioritization is used) |
| PER_b | 0.4 | Importance sampling weight initial value |

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:327-357](), [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:712-716]()

## Doom Environment

The implementation uses the "deadly_corridor" scenario from the VizDoom environment, where:

1. The agent navigates a corridor with enemies on both sides
2. A green vest (the goal) is placed at the opposite end
3. The agent must learn to kill the enemies while navigating to the vest

```mermaid
graph LR
    subgraph "Doom Environment"
        Start["Start Position"] --> Corridor["Corridor with Enemies"]
        Corridor --> Vest["Green Vest (Goal)"]
    end
    
    subgraph "Available Actions"
        Actions["Available Actions:"]
        Action1["Move Left"]
        Action2["Move Right"]
        Action3["Attack"]
        Action4["Move Forward"]
        Action5["Move Backward"]
        Action6["Turn Left"]
        Action7["Turn Right"]
    end
    
    subgraph "Reward Structure"
        Rewards["Rewards:"]
        Reward1["+dX for getting closer to vest"]
        Reward2["-dX for getting further"]
        Reward3["-100 death penalty"]
    end
```

The environment configuration is specified in `deadly_corridor.cfg`, which includes:

- Screen resolution and format
- Available buttons
- Rewards structure
- Episode timeout

Sources: [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.cfg:1-44](), [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:131-154](), [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:162-181]()

## Results and Model Performance

After training, the agent learns to navigate the corridor, kill enemies, and reach the vest. The performance of the model shows:

1. The agent understands it needs to kill enemies before moving forward
2. The agent can successfully navigate to the vest while surviving enemy encounters
3. Optimal performance requires extensive training (approximately 2 days on GPU)

The trained models are available for download from the link in [Dueling Double DQN with PER and fixed-q targets/models/models link.txt:1]()

Sources: [Dueling Double DQN with PER and fixed-q targets/Dueling Deep Q Learning with Doom (+ double DQNs and Prioritized Experience Replay).ipynb:7-14](), [Dueling Double DQN with PER and fixed-q targets/models/models link.txt:1]()

## Conclusion

The Dueling Double DQN with PER implementation demonstrates the effectiveness of combining multiple DQN improvements for complex environments like Doom. The integration of dueling architecture, double Q-learning, and prioritized experience replay helps the agent learn more efficiently by:

1. Separating state value estimation from action advantages
2. Reducing overestimation bias in Q-value targets
3. Focusing learning on the most informative experiences

This implementation serves as a comprehensive example of modern deep reinforcement learning techniques applied to a challenging 3D navigation and combat task.

---

# Page: Exploration Techniques

# Exploration Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RND Montezuma's revenge PyTorch/README.md](RND Montezuma's revenge PyTorch/README.md)
- [RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc](RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc)
- [RND Montezuma's revenge PyTorch/__pycache__/config.cpython-36.pyc](RND Montezuma's revenge PyTorch/__pycache__/config.cpython-36.pyc)
- [RND Montezuma's revenge PyTorch/config.conf](RND Montezuma's revenge PyTorch/config.conf)
- [RND Montezuma's revenge PyTorch/config.py](RND Montezuma's revenge PyTorch/config.py)
- [RND Montezuma's revenge PyTorch/envs.py](RND Montezuma's revenge PyTorch/envs.py)
- [RND Montezuma's revenge PyTorch/eval.py](RND Montezuma's revenge PyTorch/eval.py)

</details>



## Purpose and Scope

This document covers the exploration techniques implemented in the Deep Reinforcement Learning Course, with a specific focus on Random Network Distillation (RND). Exploration is a critical challenge in reinforcement learning where agents must balance exploiting known good strategies with exploring new possibilities to discover potentially better rewards. For information about specific policy optimization algorithms that work alongside these exploration techniques, see [Policy Gradient Methods](#2).

## Exploration Challenges in Reinforcement Learning

The exploration-exploitation dilemma is one of the fundamental challenges in reinforcement learning. In environments with sparse or delayed rewards, such as Montezuma's Revenge, traditional exploration strategies like ε-greedy or entropy-based methods often fail because the agent may never encounter any positive rewards through random exploration.

```mermaid
flowchart TD
    subgraph "Exploration Challenges"
        A["Sparse Rewards"] --> D["Agent rarely encounters<br>positive feedback"]
        B["Deceptive Rewards"] --> E["Local optima trap<br>the agent"]
        C["Large State Spaces"] --> F["Inefficient random<br>exploration"]
    end
    
    subgraph "Traditional Methods"
        G["ε-greedy"]
        H["Entropy Bonuses"]
        I["Parameter Noise"]
    end
    
    subgraph "Advanced Techniques"
        J["Random Network<br>Distillation (RND)"]
        K["Intrinsic Curiosity<br>Module (ICM)"]
        L["Go-Explore"]
    end
    
    D --> J
    E --> J
    F --> J
```

Sources: [RND Montezuma's revenge PyTorch/README.md]()

## Random Network Distillation (RND)

Random Network Distillation is an exploration technique that generates intrinsic rewards based on novelty. It addresses the exploration challenges by encouraging the agent to visit states that it hasn't seen before or is uncertain about.

### Core Concept

RND uses two neural networks:
1. A fixed, randomly initialized **target network** that produces random but consistent outputs for any input state
2. A trainable **predictor network** that tries to predict the output of the target network

The prediction error serves as an intrinsic reward signal that encourages exploration of novel states. As the agent visits states more frequently, the predictor becomes better at predicting the target network's output for those states, reducing the intrinsic reward and pushing the agent to explore elsewhere.

```mermaid
flowchart LR
    subgraph "Random Network Distillation"
        A["Environment<br>Observation"] --> B["Target Network<br>(Fixed Random Weights)"]
        A --> C["Predictor Network<br>(Trainable)"]
        B --> D["Target Features"]
        C --> E["Predicted Features"]
        D --> F["Prediction Error<br>(Intrinsic Reward)"]
        E --> F
        F --> G["Total Reward<br>(Intrinsic + Extrinsic)"]
        H["External Reward"] --> G
        G --> I["Policy Update"]
        F --> J["Predictor Update"]
    end
```

Sources: [RND Montezuma's revenge PyTorch/agents.py](), [RND Montezuma's revenge PyTorch/config.conf]()

## RND Implementation in the Repository

The repository implements RND combined with Proximal Policy Optimization (PPO) for the notoriously difficult exploration challenge of Montezuma's Revenge.

### System Architecture

```mermaid
flowchart TD
    subgraph "RND Implementation Components"
        A["RNDAgent"] --> B["RNDModel"]
        B --> C["Target Network"]
        B --> D["Predictor Network"]
        A --> E["PPO Policy"]
        F["AtariEnvironment"] --> G["MontezumaInfoWrapper"]
        A --- F
    end
    
    subgraph "Data Flow"
        H["Game State"] --> I["State Preprocessing"]
        I --> J["Policy Network"]
        I --> K["RND Networks"]
        K --> L["Intrinsic Reward"]
        J --> M["Action Selection"]
        M --> N["Environment Step"]
        N --> O["Extrinsic Reward"]
        L --> P["Combined Reward"]
        O --> P
        P --> Q["Policy Update"]
        L --> R["Predictor Update"]
    end
```

Sources: [RND Montezuma's revenge PyTorch/agents.py](), [RND Montezuma's revenge PyTorch/envs.py]()

### Key Components

1. **RNDAgent**: Implements the agent that combines PPO for policy optimization with RND for exploration
2. **RNDModel**: Contains the target and predictor networks
3. **MontezumaInfoWrapper**: Tracks visited rooms to evaluate exploration performance

#### Computing Intrinsic Rewards

The intrinsic reward is computed as the prediction error between the target and predictor networks:

```mermaid
flowchart LR
    A["compute_intrinsic_reward"] --> B["Process next observation"]
    B --> C["Run target network"]
    B --> D["Run predictor network"]
    C --> E["Calculate prediction error<br>(MSE loss)"]
    D --> E
    E --> F["Return error as<br>intrinsic reward"]
```

Sources: [RND Montezuma's revenge PyTorch/agents.py](), [RND Montezuma's revenge PyTorch/eval.py:128-130]()

## Configuration and Parameters

The RND implementation uses several key parameters that can be configured:

| Parameter | Description | Default Value |
|-----------|-------------|--------------|
| IntCoef | Weight for intrinsic reward | 1.0 |
| ExtCoef | Weight for extrinsic reward | 2.0 |
| IntGamma | Discount factor for intrinsic rewards | 0.99 |
| Gamma | Discount factor for extrinsic rewards | 0.999 |
| UpdateProportion | Proportion of data used to update predictor | 0.25 |
| NumEnv | Number of parallel environments | 128 |

These parameters balance the influence of intrinsic vs. extrinsic rewards and control how quickly the agent adapts to novel states.

Sources: [RND Montezuma's revenge PyTorch/config.conf:25-31]()

## Environment Processing

The implementation includes specialized environment processing to support effective exploration:

1. **Frame preprocessing**: Converts RGB images to grayscale, resizes to 84x84, and stacks 4 consecutive frames
2. **Room tracking**: Monitors which rooms the agent has visited in Montezuma's Revenge
3. **Sticky actions**: Introduces stochasticity by occasionally repeating the previous action

```mermaid
flowchart TD
    subgraph "AtariEnvironment"
        A["Raw Game Frame"] --> B["MaxAndSkipEnv<br>(Frame Skipping)"]
        B --> C["MontezumaInfoWrapper<br>(Room Tracking)"]
        C --> D["Grayscale Conversion"]
        D --> E["Resize to 84x84"]
        E --> F["Frame Stacking<br>(4 frames)"]
        F --> G["Processed Observation"]
    end
```

Sources: [RND Montezuma's revenge PyTorch/envs.py:53-207]()

## Training Flow

The training process for RND combines policy learning with exploration:

1. Collect experiences using the current policy
2. Compute both extrinsic rewards (from the environment) and intrinsic rewards (from RND)
3. Update the policy using PPO with the combined rewards
4. Update the predictor network to better predict the target network's output

The balance between exploration (following intrinsic rewards) and exploitation (following extrinsic rewards) is controlled by the `IntCoef` and `ExtCoef` parameters.

Sources: [RND Montezuma's revenge PyTorch/agents.py](), [RND Montezuma's revenge PyTorch/eval.py:113-140]()

## Evaluation

The repository includes code to evaluate the exploration performance of trained RND agents:

```mermaid
flowchart TD
    A["Load pre-trained model"] --> B["Initialize environment"]
    B --> C["Run agent in environment"]
    C --> D["Compute intrinsic rewards"]
    D --> E["Track visited rooms"]
    E --> F["Save intrinsic rewards<br>for analysis"]
```

Evaluation metrics include:
- Number of rooms visited (a standard metric for Montezuma's Revenge)
- Total extrinsic reward obtained
- Distribution of intrinsic rewards (indicating exploration patterns)

Sources: [RND Montezuma's revenge PyTorch/eval.py:13-143]()

## Usage

To train an RND agent:
```
python train.py
```

To evaluate a trained RND agent:
```
python eval.py
```

The implementation uses a Tesla K80 GPU for training, which takes approximately 21 hours according to the documentation.

Sources: [RND Montezuma's revenge PyTorch/README.md:5-10]()

## Conclusion

Random Network Distillation represents an advanced exploration technique that helps overcome challenges in environments with sparse rewards. By generating intrinsic rewards based on prediction error, RND encourages the agent to explore novel states systematically rather than randomly.

The implementation in this repository demonstrates how RND can be combined with a policy optimization algorithm (PPO) to solve challenging exploration problems like Montezuma's Revenge. The approach balances exploration (driven by intrinsic rewards) with exploitation (driven by extrinsic rewards) to achieve effective learning in complex environments.

---

# Page: Random Network Distillation (RND)

# Random Network Distillation (RND)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RND Montezuma's revenge PyTorch/README.md](RND Montezuma's revenge PyTorch/README.md)
- [RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc](RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc)
- [RND Montezuma's revenge PyTorch/__pycache__/config.cpython-36.pyc](RND Montezuma's revenge PyTorch/__pycache__/config.cpython-36.pyc)
- [RND Montezuma's revenge PyTorch/config.conf](RND Montezuma's revenge PyTorch/config.conf)
- [RND Montezuma's revenge PyTorch/config.py](RND Montezuma's revenge PyTorch/config.py)
- [RND Montezuma's revenge PyTorch/envs.py](RND Montezuma's revenge PyTorch/envs.py)
- [RND Montezuma's revenge PyTorch/eval.py](RND Montezuma's revenge PyTorch/eval.py)

</details>



## Purpose and Scope

This document provides technical documentation for the Random Network Distillation (RND) implementation within this codebase. RND is an exploration technique for reinforcement learning environments with sparse rewards, such as Montezuma's Revenge. This page focuses specifically on the implementation details, architecture, and usage of RND for solving exploration challenges in Atari games.

## Introduction to Random Network Distillation

Random Network Distillation (RND) is an exploration strategy designed to address the exploration problem in environments with sparse extrinsic rewards. RND works by training a predictor network to predict the outputs of a fixed, randomly initialized target network. The prediction error is used as an intrinsic reward signal, encouraging the agent to explore states that are novel or unfamiliar to it.

The implementation in this codebase specifically targets Montezuma's Revenge, a classic Atari game known for its challenging exploration requirements and sparse rewards.

Sources: [RND Montezuma's revenge PyTorch/README.md:1-10]()

## System Architecture

The RND implementation consists of several key components working together:

```mermaid
graph TD
    subgraph "RND Components"
        target["TargetNetwork (Fixed Random Weights)"]
        predictor["PredictorNetwork (Trained)"]
    end
    
    subgraph "Policy Components"
        ppo["PPO Policy Network"]
        value_ext["Extrinsic Value Network"]
        value_int["Intrinsic Value Network"]
    end
    
    subgraph "Reward Processing"
        int_reward["Intrinsic Reward Calculation"]
        ext_reward["Extrinsic Environment Reward"]
        combined["Combined Reward Signal"]
    end
    
    subgraph "Environment"
        env["MontezumaRevengeNoFrameskip-v4"]
        preproc["Environment Preprocessing"]
    end
    
    env --> preproc
    preproc --> ppo
    preproc --> target
    preproc --> predictor
    
    target --> int_reward
    predictor --> int_reward
    
    env --> ext_reward
    int_reward --> combined
    ext_reward --> combined
    
    combined --> value_ext
    combined --> value_int
    combined --> ppo
```

The architecture integrates:
1. Environment processing for Montezuma's Revenge
2. RND networks (target and predictor)
3. PPO policy optimization
4. Dual value networks for intrinsic and extrinsic rewards

Sources:
- [RND Montezuma's revenge PyTorch/config.conf:1-35]()
- [RND Montezuma's revenge PyTorch/envs.py:87-109]()
- [RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc]()

## RND Implementation Details

### Neural Network Components

```mermaid
graph LR
    subgraph "Environment Input"
        obs["Game Observation"]
    end
    
    subgraph "RND Networks"
        target_net["Target Network (Fixed)"]
        predictor_net["Predictor Network (Trained)"]
    end
    
    subgraph "Feature Outputs"
        target_features["Target Features"]
        predicted_features["Predicted Features"]
    end
    
    subgraph "Reward Generation"
        mse["Mean Squared Error"]
        int_reward["Intrinsic Reward"]
    end
    
    obs --> target_net
    obs --> predictor_net
    
    target_net --> target_features
    predictor_net --> predicted_features
    
    target_features --> mse
    predicted_features --> mse
    
    mse --> int_reward
```

The RND component consists of two key networks:

1. **Target Network**: A fixed, randomly initialized neural network that maps observations to random features.
2. **Predictor Network**: A trainable network that learns to predict the output of the target network.

The difference between the predicted features and the actual target features (measured as mean squared error) serves as the intrinsic reward signal.

The intrinsic reward is calculated in the `compute_intrinsic_reward` method:

```python
def compute_intrinsic_reward(self, next_obs):
    target_next_feature = self.rnd.target(next_obs)
    predict_next_feature = self.rnd.predictor(next_obs)
    intrinsic_reward = (target_next_feature - predict_next_feature).pow(2).sum(1) / 2
    return intrinsic_reward.data.cpu().numpy()
```

Sources:
- [RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc]()
- [RND Montezuma's revenge PyTorch/eval.py:128-130]()

### Integration with PPO

The RND implementation is integrated with Proximal Policy Optimization (PPO), a policy gradient method:

```mermaid
graph TD
    subgraph "Agent Components"
        ppo_model["PPO Model"]
        rnd_model["RND Model"]
    end
    
    subgraph "Training Process"
        policy["Policy (Actor)"]
        value_ext["Extrinsic Value (Critic)"]
        value_int["Intrinsic Value (Critic)"]
        
        collect["Collect Experience"]
        compute_adv["Compute Advantages"]
        update["Update Networks"]
    end
    
    subgraph "Rewards"
        ext_r["Extrinsic Reward"]
        int_r["Intrinsic Reward"]
        combined_r["Combined Reward"]
    end
    
    ppo_model --> policy
    ppo_model --> value_ext
    ppo_model --> value_int
    
    rnd_model --> int_r
    
    policy --> collect
    collect --> ext_r
    collect --> rnd_model
    
    ext_r --> combined_r
    int_r --> combined_r
    combined_r --> compute_adv
    
    compute_adv --> update
    update --> ppo_model
    update --> rnd_model
```

The implementation uses:
1. Both intrinsic and extrinsic rewards to guide learning
2. Separate value functions for intrinsic and extrinsic rewards
3. PPO's clipped objective function to optimize the policy

The `train_model` method handles updating both the policy and RND predictor networks:

Sources:
- [RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc]()
- [RND Montezuma's revenge PyTorch/config.conf:25-27]()

### Environment Setup

The RND implementation uses a specialized environment wrapper for Montezuma's Revenge:

```python
class MontezumaInfoWrapper(gym.Wrapper):
    def __init__(self, env, room_address):
        super(MontezumaInfoWrapper, self).__init__(env)
        self.room_address = room_address
        self.visited_rooms = set()

    def get_current_room(self):
        ram = unwrap(self.env).ale.getRAM()
        assert len(ram) == 128
        return int(ram[self.room_address])

    def step(self, action):
        obs, rew, done, info = self.env.step(action)
        self.visited_rooms.add(self.get_current_room())
        if done:
            if 'episode' not in info:
                info['episode'] = {}
            info['episode'].update(visited_rooms=copy(self.visited_rooms))
            self.visited_rooms.clear()
        return obs, rew, done, info
```

This wrapper tracks visited rooms in Montezuma's Revenge, providing additional information for evaluating exploration performance.

Sources:
- [RND Montezuma's revenge PyTorch/envs.py:87-109]()
- [RND Montezuma's revenge PyTorch/envs.py:112-207]()

## Configuration Parameters

The implementation uses a configuration file to set various parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| TrainMethod | RND | The exploration method being used |
| EnvID | MontezumaRevengeNoFrameskip-v4 | The target Atari environment |
| MaxStepPerEpisode | 4500 | Maximum steps per episode |
| LearningRate | 1e-4 | Learning rate for optimization |
| NumEnv | 128 | Number of parallel environments |
| NumStep | 128 | Number of steps per environment per update |
| Gamma | 0.999 | Discount factor for external rewards |
| IntGamma | 0.99 | Discount factor for intrinsic rewards |
| ExtCoef | 2.0 | Coefficient for external rewards |
| IntCoef | 1.0 | Coefficient for intrinsic rewards |
| UpdateProportion | 0.25 | Proportion of samples used to update predictor |

These parameters configure both the RND mechanism and the PPO algorithm that uses the exploration signal.

Sources: [RND Montezuma's revenge PyTorch/config.conf:1-35]()

## Usage

### Training

To train a new RND agent for Montezuma's Revenge:

```bash
python train.py
```

The training process will:
1. Initialize the environment and agent
2. Use parallel environments for data collection
3. Compute both intrinsic and extrinsic rewards
4. Update the predictor network to minimize prediction error
5. Update the policy using PPO to maximize combined rewards

Sources: [RND Montezuma's revenge PyTorch/README.md:9-10]()

### Evaluation

To run a pre-trained model:

```bash
python eval.py
```

The evaluation script:
1. Loads the pre-trained model, predictor, and target networks
2. Runs the agent in the environment
3. Computes intrinsic rewards for analysis
4. Saves intrinsic reward statistics

The evaluation process is implemented in `eval.py`:

```python
def main():
    # Load configuration
    # Initialize environment and agent
    # Load pre-trained models
    # Run the agent and compute rewards
```

Sources:
- [RND Montezuma's revenge PyTorch/README.md:5-7]()
- [RND Montezuma's revenge PyTorch/eval.py:13-143]()

## Conclusion

The Random Network Distillation implementation in this codebase provides an effective exploration mechanism for environments with sparse rewards, such as Montezuma's Revenge. By generating intrinsic rewards based on novelty, it encourages the agent to explore unfamiliar states, significantly improving performance in challenging exploration tasks.

The integration with PPO allows the agent to optimize its policy using both the intrinsic exploration signal and the extrinsic rewards from the environment.

For information about other exploration techniques, see [Exploration Techniques](#4).

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [Policy Gradients/Doom Deathmatch/assets/Preview.png](Policy Gradients/Doom Deathmatch/assets/Preview.png)
- [Policy Gradients/Doom Deathmatch/assets/doom.gif](Policy Gradients/Doom Deathmatch/assets/doom.gif)
- [Policy Gradients/Doom Deathmatch/assets/doomPG1.png](Policy Gradients/Doom Deathmatch/assets/doomPG1.png)
- [Policy Gradients/Doom Deathmatch/assets/stack.png](Policy Gradients/Doom Deathmatch/assets/stack.png)
- [RND Montezuma's revenge PyTorch/README.md](RND Montezuma's revenge PyTorch/README.md)
- [RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc](RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc)
- [RND Montezuma's revenge PyTorch/__pycache__/config.cpython-36.pyc](RND Montezuma's revenge PyTorch/__pycache__/config.cpython-36.pyc)

</details>



This page provides an overview of the simulation environments used in the Deep Reinforcement Learning Course repository. These environments serve as virtual test beds for implementing and evaluating reinforcement learning algorithms. We'll cover how these environments are configured, preprocessed, and integrated with various reinforcement learning algorithms.

## Environment Overview

Reinforcement learning algorithms require interactive environments where agents can take actions and receive observations and rewards. This repository utilizes several popular environments across different domains:

```mermaid
graph TD
    subgraph "Environment Types"
        Classic["Classic Control"] --> Cartpole["Cartpole (OpenAI Gym)"]
        FPS["First-Person Shooters"] --> Doom["Doom (ViZDoom)"]
        FPS --> DoomDM["Doom Deathmatch (ViZDoom)"]
        Platform["Platformers"] --> Sonic["Sonic (Retro Contest)"]
        Atari["Atari Games"] --> Montezuma["Montezuma's Revenge"]
    end
    
    subgraph "Algorithms"
        Cartpole --- REINFORCE["REINFORCE Monte Carlo"]
        Doom --- REINFORCE_D["REINFORCE"]
        DoomDM --- REINFORCE_DD["REINFORCE"]
        Sonic --- A2C["Advantage Actor-Critic (A2C)"]
        Sonic --- PPO["Proximal Policy Optimization (PPO)"]
        Montezuma --- RND["Random Network Distillation (RND)"]
    end
```

Sources: 
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:14-17]()
- [Policy Gradients/Doom Deathmatch/assets/doomPG1.png]()
- [PPO with Sonic the Hedgehog/play.py:27-39]()
- [RND Montezuma's revenge PyTorch/README.md:1-3]()

## Common Environment Interfaces

All environments in this repository follow OpenAI Gym's interface paradigm, which provides a standardized way for reinforcement learning algorithms to interact with environments:

- `reset()`: Initializes the environment and returns an initial observation
- `step(action)`: Takes an action, advances the environment, and returns the next observation, reward, done flag, and info
- `observation_space`: Describes the format of observations
- `action_space`: Describes the format of valid actions

### Environment Wrappers

Wrappers are a key concept in this repository, allowing for consistent preprocessing of observations, action space modifications, and reward transformations. The Sonic environment, in particular, uses an extensive wrapper pipeline:

```mermaid
graph LR
    BaseEnv["Base Environment"] --> PreprocessFrame["PreprocessFrame Wrapper"]
    PreprocessFrame --> ActionDiscretizer["ActionDiscretizer Wrapper"]
    ActionDiscretizer --> RewardScaler["RewardScaler Wrapper"]
    RewardScaler --> AllowBacktracking["AllowBacktracking Wrapper"]
    AllowBacktracking --> FrameStack["FrameStack Wrapper"]
    FrameStack --> WrappedEnv["Fully Wrapped Environment"]
```

Sources: [PPO with Sonic the Hedgehog/sonic_env.py:20-149]()

## Classic Control Environments: Cartpole

Cartpole is a classic control problem from OpenAI Gym where the goal is to balance a pole on a moving cart.

### Configuration

The Cartpole environment is initialized with minimal configuration:

```python
env = gym.make('CartPole-v0')
env = env.unwrapped
env.seed(1)  # For reproducibility
```

### State and Action Space

| Property | Description |
|----------|-------------|
| State Space | 4-dimensional vector (cart position, cart velocity, pole angle, pole angular velocity) |
| Action Space | 2 discrete actions (move left or right) |
| Reward | +1 for every timestep the pole remains upright |
| Terminal Condition | Pole angle exceeds threshold, cart moves out of bounds, or episode length exceeds 200 |

No preprocessing is required for Cartpole's state observations, as they're already low-dimensional vectors.

Sources: 
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:99-128]()
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:143-150]()

## First-Person Shooter Environments: Doom

Doom environments use ViZDoom, a Doom-based AI research platform that provides a rich 3D visual environment.

### Configuration

The repository implements both basic Doom scenarios and a more complex Deathmatch scenario:

- Basic Doom: Navigation and target practice
- Doom Deathmatch: Competitive environment with multiple agents

### Observation and Action Space

| Property | Description |
|----------|-------------|
| Observation Space | RGB pixel frames from the game render |
| Action Space | Multiple discrete actions (move, turn, shoot, etc.) |
| Reward | Scenario-dependent (e.g., killing enemies, collecting items) |
| Terminal Condition | Death, time limit, or objective completion |

Frames from Doom typically undergo preprocessing such as grayscale conversion and resizing before being fed to neural networks.

Sources:
- [Policy Gradients/Doom Deathmatch/assets/doom.gif]()
- [Policy Gradients/Doom Deathmatch/assets/stack.png]()

## Platformer Environments: Sonic the Hedgehog

Sonic environments are based on the Retro Contest framework, allowing agents to play various Sonic games and levels.

### Configuration

The repository provides helper functions to create environments for specific Sonic levels:

```python
def make_train_1():
    return make_env(game='SonicTheHedgehog-Genesis', state='GreenHillZone.Act1')

def make_train_2():
    return make_env(game='SonicTheHedgehog-Genesis', state='GreenHillZone.Act2')
```

The Sonic environment includes a comprehensive set of wrappers:

### Preprocessing Pipeline

```mermaid
graph TD
    subgraph "Sonic Environment Preprocessing"
        Raw["Raw RGB Frame"] --> Gray["Grayscale Conversion"]
        Gray --> Resize["Resize to 96x96x1"]
        Resize --> Stack["Stack 4 Frames → 96x96x4"]
        Stack --> Normalize["Normalization"]
        Normalize --> Final["Final Observation"]
    end
```

### Wrappers

1. **PreprocessFrame**: Converts RGB frames to grayscale and resizes to 96x96
   ```python
   def observation(self, frame):
       # Set frame to gray
       frame = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
       # Resize
       frame = cv2.resize(frame, (self.width, self.height), interpolation=cv2.INTER_AREA)
       # Return frame with shape [96, 96, 1]
       return frame[:, :, None]
   ```

2. **ActionDiscretizer**: Simplifies the complex action space to a smaller set of useful actions
   ```python
   def action(self, act):
       return self._actions[act]
   ```

3. **RewardScaler**: Normalizes rewards for better training stability
   ```python
   def reward(self, reward):
       return reward * 0.01
   ```

4. **AllowBacktracking**: Specialized wrapper that prevents penalizing the agent for revisiting areas
   ```python
   def step(self, action):
       obs, rew, done, info = self.env.step(action)
       self.current_x = info['x']
       rew = max(0, self.current_x - self.max_x)
       self.max_x = max(self.max_x, self.current_x)
       return obs, rew, done, info
   ```

5. **FrameStack**: Stacks 4 consecutive frames to capture temporal information
   ```python
   # Uses baselines.common.atari_wrappers.FrameStack
   ```

### Observation and Action Space

| Property | Description |
|----------|-------------|
| Observation Space | 96x96x4 (grayscale, 4 stacked frames) |
| Action Space | 7 discrete actions (simplified from the full controller space) |
| Reward | Forward progress along the x-axis |
| Terminal Condition | Death, time limit, or level completion |

Sources:
- [PPO with Sonic the Hedgehog/sonic_env.py:20-149]()
- [PPO with Sonic the Hedgehog/play.py:27-39]()

## Atari Environments: Montezuma's Revenge

Montezuma's Revenge is an Atari game known for its sparse rewards, making it a challenging exploration problem.

### Configuration

The repository uses Random Network Distillation (RND) to tackle the exploration challenges in Montezuma's Revenge:

```python
# To run the trained model
python eval.py

# To train again the RND agent
python train.py
```

### Observation and Action Space

| Property | Description |
|----------|-------------|
| Observation Space | Processed pixel frames (typically resized and grayscale) |
| Action Space | Discrete Atari joystick actions |
| Reward | Sparse rewards for collecting items and completing levels |
| Exploration | RND provides intrinsic motivation for exploration |

Sources:
- [RND Montezuma's revenge PyTorch/README.md:1-10]()

## Environment Integration with Algorithms

The repository demonstrates how different reinforcement learning algorithms are applied to these environments:

```mermaid
graph TD
    subgraph "Environment-Algorithm Integration"
        Cartpole["Cartpole"] --> REINFORCE["REINFORCE Monte Carlo Policy Gradients"]
        Doom["Doom"] --> REINFORCE_Doom["REINFORCE with CNN"]
        Sonic["Sonic the Hedgehog"] --> A2C["A2C Algorithm"]
        Sonic --> PPO["PPO Algorithm"]
        Montezuma["Montezuma's Revenge"] --> RND["Random Network Distillation"]
    end
    
    subgraph "Environment Usage"
        REINFORCE --> StateVector["4D State Vector Input"]
        REINFORCE_Doom --> PixelInput1["Pixel Input → CNN"]
        A2C --> PixelInput2["Processed Frames → CNN"]
        PPO --> PixelInput3["Processed Frames → CNN"]
        RND --> PixelInput4["Processed Frames → CNN + Intrinsic Rewards"]
    end
```

Each algorithm is tailored to the specific characteristics of its target environment:

- **Cartpole with REINFORCE**: Uses a small fully-connected network for the low-dimensional state
- **Doom with REINFORCE**: Uses convolutional layers to process visual input
- **Sonic with A2C/PPO**: Uses deeper networks with more sophisticated optimization
- **Montezuma with RND**: Adds an exploration bonus to encourage discovering new states

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:204-245]()
- [PPO with Sonic the Hedgehog/play.py:41-43]()
- [PPO with Sonic the Hedgehog/test.py:15-26]()

## Multi-Environment Training

For algorithms like PPO and A2C, the repository supports running multiple environment instances in parallel using `SubprocVecEnv` and `DummyVecEnv` from the OpenAI Baselines library:

```python
from baselines.common.vec_env.subproc_vec_env import SubprocVecEnv
from baselines.common.vec_env.dummy_vec_env import DummyVecEnv

# For parallel environments
env = SubprocVecEnv([env_factory for _ in range(num_envs)])

# For single environment
env = DummyVecEnv([env_factory])
```

This parallelization allows for more efficient data collection and helps stabilize training by collecting diverse experiences.

Sources:
- [PPO with Sonic the Hedgehog/play.py:12-13]()
- [PPO with Sonic the Hedgehog/play.py:41-43]()

## Summary

The repository demonstrates a variety of environments with different characteristics:

| Environment | Type | Key Features | Preprocessing | Algorithm |
|-------------|------|--------------|--------------|-----------|
| Cartpole | Classic Control | Simple dynamics, low-dimensional state | None | REINFORCE |
| Doom | First-Person Shooter | 3D visuals, complex action space | Image processing | REINFORCE |
| Sonic | Platformer | 2D side-scrolling, temporal dynamics | Grayscale, resize, stack | A2C, PPO |
| Montezuma | Atari | Sparse rewards, exploration challenges | Image processing | RND |

Each environment presents unique challenges that highlight different aspects of reinforcement learning, from simple policy gradients to advanced exploration strategies.

---

# Page: Sonic the Hedgehog

# Sonic the Hedgehog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb](A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb)
- [A2C with Sonic the Hedgehog/agent.py](A2C with Sonic the Hedgehog/agent.py)
- [A2C with Sonic the Hedgehog/architecture.py](A2C with Sonic the Hedgehog/architecture.py)
- [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb](PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb)
- [PPO with Sonic the Hedgehog/agent.py](PPO with Sonic the Hedgehog/agent.py)
- [PPO with Sonic the Hedgehog/architecture.py](PPO with Sonic the Hedgehog/architecture.py)
- [PPO with Sonic the Hedgehog/play.py](PPO with Sonic the Hedgehog/play.py)
- [PPO with Sonic the Hedgehog/readme.md](PPO with Sonic the Hedgehog/readme.md)
- [PPO with Sonic the Hedgehog/sonic_env.py](PPO with Sonic the Hedgehog/sonic_env.py)
- [PPO with Sonic the Hedgehog/test.py](PPO with Sonic the Hedgehog/test.py)
- [PPO with Sonic the Hedgehog/utilities.py](PPO with Sonic the Hedgehog/utilities.py)

</details>



## Overview

This page documents the implementation of Sonic the Hedgehog as a reinforcement learning environment within the Deep Reinforcement Learning Course repository. It covers how the Sonic games are configured, preprocessed, and integrated with reinforcement learning algorithms, specifically A2C (Advantage Actor-Critic) and PPO (Proximal Policy Optimization).

For information about the reinforcement learning algorithms themselves, see [Policy Gradient Methods](#2), [Advantage Actor-Critic (A2C)](#2.2), and [Proximal Policy Optimization (PPO)](#2.3).

## Environment Setup

### Game Acquisition and Installation

Before using the Sonic environments, you must:

1. Purchase the games legally on Steam:
   - Sonic the Hedgehog (original)
   - Sonic the Hedgehog 2
   - Sonic 3 & Knuckles

2. Follow the Quickstart guide on the OpenAI Retro Contest website to set up the environment properly.

Sources:
- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:96-100]()
- [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb:103-111]()

### Environment Preprocessing

The raw Sonic game environment is wrapped with several preprocessing layers to make it suitable for reinforcement learning:

```mermaid
flowchart TB
    subgraph "Environment Preprocessing"
        Raw["Raw Sonic Environment"]
        AD["ActionsDiscretizer - Limit action space"]
        RS["RewardScaler - Scale rewards to reasonable range"]
        PF["PreprocessFrame - Convert to grayscale & resize to 96x96"]
        FS["FrameStack - Stack 4 frames for temporal information"]
        AB["AllowBacktracking - Prevent discouraging exploration"]
        
        Raw --> AD
        AD --> RS
        RS --> PF
        PF --> FS
        FS --> AB
        
        classDef wrapper fill:#f9f9f9,stroke:#333,stroke-width:1px
        class AD,RS,PF,FS,AB wrapper
    end
```

Sources:
- [PPO with Sonic the Hedgehog/sonic_env.py:20-151]()
- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:114-138]()

#### Frame Preprocessing

The `PreprocessFrame` wrapper performs these operations:
1. Converts RGB frames to grayscale
2. Resizes frames to 96x96 pixels
3. Adds a channel dimension to make 96x96x1 arrays

#### Action Space Discretization

The `ActionsDiscretizer` wrapper limits the possible actions to 7 discrete options:
- LEFT
- RIGHT
- LEFT + DOWN
- RIGHT + DOWN
- DOWN
- DOWN + B
- B

The wrapper translates these high-level actions into the appropriate button combinations on the Sonic controller.

#### Reward Processing

Two important reward modifications are made:
1. `RewardScaler`: Scales rewards by multiplying by 0.01 to bring them to a reasonable range for the algorithms
2. `AllowBacktracking`: Uses deltas in max(X) as the reward, rather than absolute position changes, to allow exploration

Sources:
- [PPO with Sonic the Hedgehog/sonic_env.py:44-109]()

### Available Game Levels

The repository uses multiple levels from three different Sonic games to help the agent generalize:

| Index | Game | Level |
|-------|------|-------|
| 0 | Sonic the Hedgehog 2 | Emerald Hill Zone Act 1 |
| 1 | Sonic the Hedgehog 2 | Chemical Plant Zone Act 2 |
| 2 | Sonic the Hedgehog 2 | Chemical Plant Zone Act 1 |
| 3 | Sonic the Hedgehog 2 | Metropolis Zone Act 1 |
| 4 | Sonic the Hedgehog 2 | Metropolis Zone Act 2 |
| 5 | Sonic the Hedgehog 2 | Oil Ocean Zone Act 1 |
| 6 | Sonic the Hedgehog 2 | Oil Ocean Zone Act 2 |
| 7 | Sonic and Knuckles 3 | Lava Reef Zone Act 2 |
| 8 | Sonic and Knuckles 3 | Carnival Night Zone Act 2 |
| 9 | Sonic and Knuckles 3 | Carnival Night Zone Act 1 |
| 10 | Sonic and Knuckles 3 | Mushroom Hill Zone Act 2 |
| 11 | Sonic and Knuckles 3 | Mushroom Hill Zone Act 1 |
| 12 | Sonic and Knuckles 3 | Angel Island Zone Act 1 |

Sources:
- [PPO with Sonic the Hedgehog/sonic_env.py:116-130]()
- [PPO with Sonic the Hedgehog/play.py:27-39]()

## Neural Network Architecture

Both A2C and PPO implementations use similar convolutional neural network architectures to process the Sonic game frames.

```mermaid
flowchart TD
    subgraph "Neural Network Architecture"
        Input["Input: 96x96x4\n(4 stacked grayscale frames)"]
        Conv1["Conv1: 32 filters, 8x8 kernel, stride 4"]
        Conv2["Conv2: 64 filters, 4x4 kernel, stride 2"]
        Conv3["Conv3: 64 filters, 3x3 kernel, stride 1"]
        Flatten["Flatten"]
        FC["Fully Connected: 512 units"]
        
        PolicyHead["Policy Output: Action Probabilities"]
        ValueHead["Value Output: State Value V(s)"]
        
        Input --> Conv1
        Conv1 --> Conv2
        Conv2 --> Conv3
        Conv3 --> Flatten
        Flatten --> FC
        FC --> PolicyHead
        FC --> ValueHead
    end
```

The architecture features:
- Three convolutional layers to extract spatial features from the game frames
- A common fully connected layer (512 units)
- A policy head that outputs action probabilities
- A value head that estimates the state value function V(s)

The temporal aspect of the game is handled by stacking 4 consecutive frames rather than using recurrent networks (LSTM).

Sources:
- [PPO with Sonic the Hedgehog/architecture.py:8-69]()
- [A2C with Sonic the Hedgehog/architecture.py:8-69]()

## Algorithm Integration

### A2C with Sonic

The Advantage Actor-Critic (A2C) implementation with Sonic follows this high-level process:

```mermaid
flowchart LR
    subgraph "A2C Training Process"
        Env["Sonic Environments\n(13 different levels)"]
        Step["step_model\n(Sampling)"]
        Train["train_model\n(Learning)"]
        Runner["Runner\nCollects experience batches"]
        
        Env -->|"Observations (stacked frames)"| Runner
        Runner -->|"Sampled actions"| Env
        Runner -->|"Experience batches\n(obs, actions, rewards, values)"| Train
        Step -->|"Policy & value estimates"| Runner
        Train -->|"Update weights"| Step
    end
```

Key components:
- `step_model`: Used for sampling actions during experience collection
- `train_model`: Used for training on collected experiences
- `Runner`: Collects batches of experiences from multiple environments
- Advantage calculation using Generalized Advantage Estimation (GAE)

Sources:
- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:204-238]()

### PPO with Sonic

The Proximal Policy Optimization (PPO) implementation builds on the A2C framework with additional mechanisms to stabilize training:

```mermaid
flowchart TD
    subgraph "PPO Architecture and Training"
        Obs["Observations\n(4 stacked frames)"]
        Policy["Policy Network\n(CNN + FC layers)"]
        Value["Value Network\n(Shares CNN layers)"]
        Actions["Action Sampling"]
        OldPolicy["Old Policy\n(For ratio calculation)"]
        
        AdvCalc["Advantage Calculation\n(GAE)"]
        PolicyLoss["PPO Clipped Policy Loss"]
        ValueLoss["Value Function Loss"]
        EntropyLoss["Entropy Bonus"]
        
        Obs --> Policy
        Obs --> Value
        Policy --> Actions
        Value --> AdvCalc
        Policy --> PolicyLoss
        OldPolicy --> PolicyLoss
        Value --> ValueLoss
        Policy --> EntropyLoss
        
        PolicyLoss & ValueLoss & EntropyLoss -->|"Combined loss"| Update["Parameter Updates"]
        Update --> Policy
        Update --> Value
        Policy -.->|"Copy periodically"| OldPolicy
    end
```

PPO additions compared to A2C:
- Maintains an "old policy" to calculate the probability ratio for the clipped objective
- Uses clipping to limit policy updates, preventing too large changes
- Implements a dynamic learning rate and clip range
- More frequent updates with smaller batch sizes

Sources:
- [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb:199-215]()
- [PPO with Sonic the Hedgehog/agent.py:25-49]()

## Training Configuration

Both algorithms are trained with similar hyperparameters but with algorithm-specific differences:

| Parameter | A2C Value | PPO Value | Description |
|-----------|----------|-----------|-------------|
| `nsteps` | 2048 | 2048 | Steps per environment before update |
| `total_timesteps` | 10000000 | 10000000 | Total training steps |
| `gamma` | 0.99 | 0.99 | Discount factor |
| `lam` | 0.95 | 0.95 | GAE lambda parameter |
| `vf_coef` | 0.5 | 0.5 | Value function loss coefficient |
| `ent_coef` | 0.01 | 0.01 | Entropy bonus coefficient |
| `lr` | 2e-4 | 2e-4 (dynamic) | Learning rate |
| `cliprange` | N/A | 0.1 (dynamic) | PPO clipping parameter |
| `max_grad_norm` | 0.5 | 0.5 | Gradient clipping |

The training process uses multiple environments (13 different Sonic levels) simultaneously to improve generalization and prevent overfitting.

Sources:
- [A2C with Sonic the Hedgehog/agent.py:25-36]()
- [PPO with Sonic the Hedgehog/agent.py:25-49]()

## Using Trained Models

### Playing With Trained Agents

The repository provides functionality to watch trained agents play:

1. To watch a trained agent play, use the `play.py` script:
   ```
   python play.py
   ```

2. To modify which level the agent plays:
   - Edit the environment in `play.py` by changing the environment index in `DummyVecEnv([env.make_train_X])` 
   - X is an integer from 0-12 corresponding to different Sonic levels

Sources:
- [PPO with Sonic the Hedgehog/play.py:15-46]()
- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:74-82]()

### Testing in New Environments

For evaluating generalization to unseen levels:

1. The `test.py` script can be used to test agents on new environments
2. The `make_test()` function in `sonic_env.py` creates a test environment with the same preprocessing as training environments

Sources:
- [PPO with Sonic the Hedgehog/test.py:15-48]()
- [PPO with Sonic the Hedgehog/sonic_env.py:156-196]()

## Performance Monitoring

The implementation tracks an important metric called "explained variance":

```
ev = 1 - Variance[y - ypredicted] / Variance[y]
```

This measures how well the value function predicts returns:
- ev = 0: Prediction is no better than predicting the mean
- ev < 0: Prediction is worse than predicting the mean
- ev = 1: Perfect prediction

The goal during training is for this value to approach 1, indicating that the value function is accurately predicting returns.

Sources:
- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:228-239]()
- [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb:246-256]()

---

# Page: Doom

# Doom

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dueling Double DQN with PER and fixed-q targets/assets/stack.png](Dueling Double DQN with PER and fixed-q targets/assets/stack.png)
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.cfg](Dueling Double DQN with PER and fixed-q targets/deadly_corridor.cfg)
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.wad](Dueling Double DQN with PER and fixed-q targets/deadly_corridor.wad)
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor_testing.cfg](Dueling Double DQN with PER and fixed-q targets/deadly_corridor_testing.cfg)
- [Dueling Double DQN with PER and fixed-q targets/models/models link.txt](Dueling Double DQN with PER and fixed-q targets/models/models link.txt)
- [Policy Gradients/Doom Deathmatch/assets/Preview.png](Policy Gradients/Doom Deathmatch/assets/Preview.png)
- [Policy Gradients/Doom Deathmatch/assets/doom.gif](Policy Gradients/Doom Deathmatch/assets/doom.gif)
- [Policy Gradients/Doom Deathmatch/assets/doomPG1.png](Policy Gradients/Doom Deathmatch/assets/doomPG1.png)
- [Policy Gradients/Doom Deathmatch/assets/stack.png](Policy Gradients/Doom Deathmatch/assets/stack.png)
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb](Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb)
- [Policy Gradients/Doom/_vizdoom.ini](Policy Gradients/Doom/_vizdoom.ini)
- [Policy Gradients/Doom/assets/Preview.png](Policy Gradients/Doom/assets/Preview.png)
- [Policy Gradients/Doom/assets/stack.png](Policy Gradients/Doom/assets/stack.png)
- [Policy Gradients/Doom/health_gathering.cfg](Policy Gradients/Doom/health_gathering.cfg)
- [Policy Gradients/Doom/health_gathering.wad](Policy Gradients/Doom/health_gathering.wad)
- [Policy Gradients/Doom/models/checkpoint](Policy Gradients/Doom/models/checkpoint)

</details>



## Overview

This page documents the Doom environment implementations used in the repository, focusing on how the Doom-based scenarios are integrated with reinforcement learning algorithms. The Doom environments provide a first-person perspective challenge that requires agents to learn navigation, target acquisition, and resource management in 3D spaces. This document covers both the Health Gathering scenario using REINFORCE algorithm and configuration details for using Doom with various reinforcement learning approaches.

For information about REINFORCE algorithm implementation details, see [REINFORCE Monte Carlo Policy Gradients](#2.1).

Sources: [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:1-95]()

## Doom Environment Overview

### VizDoom Integration

The repository uses VizDoom, a Doom-based AI research platform that allows reinforcement learning agents to interact with Doom scenarios. VizDoom provides a customizable environment with configurable game mechanics, observations, and reward structures.

```mermaid
flowchart TD
    subgraph "Doom Environment Architecture"
        VZ["VizDoom"] --> |"Provides"| GE["Game Engine"]
        GE --> |"Renders"| SR["State Representation"]
        GE --> |"Executes"| A["Actions"]
        GE --> |"Calculates"| R["Rewards"]
        
        subgraph "Agent Interaction"
            SR --> |"Observation"| PP["Preprocessing"]
            PP --> |"Input"| NN["Neural Network"]
            NN --> |"Decides"| A
            A --> |"Affects"| GE
            GE --> |"Returns"| R
            R --> |"Reinforces"| NN
        end
    end
```

Sources: 
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:120-131]()
- [Policy Gradients/Doom/health_gathering.cfg:1-37]()

### Scenarios

The repository implements two main Doom scenarios:

1. **Health Gathering**: The agent learns to survive in an environment with a toxic floor by collecting health kits. The agent must navigate and collect medkits that periodically drop from the ceiling.

2. **Deadly Corridor**: Used in the Dueling Double DQN implementation, this scenario requires the agent to navigate through a corridor filled with enemies and reach the exit.

```mermaid
flowchart LR
    subgraph "Doom Scenarios"
        HG["Health Gathering"] -->|"Features"| HGF["- Toxic floor
- Medkits collection
- Health management
- Survival objective"]
        
        DC["Deadly Corridor"] -->|"Features"| DCF["- Enemy combat
- Corridor navigation
- Ammunition management
- Reaching exit objective"]
    end
```

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:135-158]()
- [Policy Gradients/Doom/health_gathering.cfg:1-37]()
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.cfg:1-44]()

## Health Gathering Scenario Details

The Health Gathering scenario places the agent in an environment where:

- The floor is acidic and periodically damages the player
- Medkits are spread throughout the area and new ones fall periodically
- The episode ends when the player dies (health reaches zero) or on timeout
- The objective is to survive as long as possible by collecting medkits

```
Environment Configuration Highlights:
- living_reward = 1 (reward for each frame survived)
- death_penalty = 100
- Available actions: turn left, turn right, move forward
- Available game variables: HEALTH
```

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:142-158]()
- [Policy Gradients/Doom/health_gathering.cfg:5-37]()

## Environment Setup and Configuration

### Creating the Environment

The environment is created through the VizDoom API, which loads configuration files that define the scenario parameters, available actions, and rendering options.

```python
def create_environment():
    game = DoomGame()
    
    # Load the correct configuration
    game.load_config("health_gathering.cfg")
    
    # Load the correct scenario
    game.set_doom_scenario_path("health_gathering.wad")
    
    game.init()
    
    # Here our possible actions
    # [[1,0,0],[0,1,0],[0,0,1]]
    possible_actions = np.identity(3,dtype=int).tolist()
    
    return game, possible_actions
```

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:159-187]()

### Action Space

In the Health Gathering scenario, the agent has three possible actions:
1. Turn left 
2. Turn right
3. Move forward

These actions are encoded as one-hot vectors: `[[1,0,0], [0,1,0], [0,0,1]]`

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:170-185]()
- [Policy Gradients/Doom/health_gathering.cfg:27-36]()

## State Preprocessing Pipeline

Before feeding the environment's raw visual input to the neural network, several preprocessing steps are applied to simplify the state representation and improve learning efficiency.

```mermaid
flowchart LR
    subgraph "Frame Preprocessing Pipeline"
        RAW["Raw Frame"] --> CROP["Crop Frame"]
        CROP --> NORM["Normalize Pixel Values"]
        NORM --> RESIZE["Resize to 84x84"]
        RESIZE --> STACK["Stack 4 Frames"]
        STACK --> STATE["Final State Input"]
    end
```

### Frame Preprocessing Steps

1. **Cropping**: Remove the roof from the frame as it contains no useful information
   ```python
   cropped_frame = frame[80:,:]
   ```

2. **Normalization**: Scale pixel values to the range [0, 1]
   ```python
   normalized_frame = cropped_frame/255.0
   ```

3. **Resizing**: Resize the frame to 84x84 pixels
   ```python
   preprocessed_frame = transform.resize(normalized_frame, [84,84])
   ```

4. **Frame Stacking**: Stack 4 consecutive frames to provide temporal information about motion

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:201-255]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:286-315]()

### Frame Stacking

Frame stacking is particularly important as it helps the agent perceive motion and temporal changes. The implementation uses a deque data structure to maintain a history of 4 frames.

```mermaid
flowchart TD
    subgraph "Frame Stacking Process"
        F1["Frame 1"] --> DEQUE["Deque (Max Length 4)"]
        F2["Frame 2"] --> DEQUE
        F3["Frame 3"] --> DEQUE
        F4["Frame 4"] --> DEQUE
        DEQUE --> |"Stack along depth dimension"| S["Stacked State (84x84x4)"]
    end
```

This provides the agent with a sense of motion, as a single frame would not contain information about the direction and speed of moving objects.

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:261-315]()
- [Policy Gradients/Doom/assets/stack.png:1-5]()

## Policy Gradient Network Architecture

The REINFORCE implementation for Doom uses a convolutional neural network to process the visual input and output action probabilities. The network consists of several convolutional layers followed by fully connected layers.

```mermaid
flowchart TD
    subgraph "Policy Gradient Network Architecture"
        Input["Inputs (84x84x4)"] --> CONV1["Conv2D (32 filters, 8x8, stride 4)"]
        CONV1 --> BN1["Batch Normalization"]
        BN1 --> ACT1["ELU Activation"]
        ACT1 --> CONV2["Conv2D (64 filters, 4x4, stride 2)"]
        CONV2 --> BN2["Batch Normalization"]
        BN2 --> ACT2["ELU Activation"]
        ACT2 --> CONV3["Conv2D (128 filters, 4x4, stride 2)"]
        CONV3 --> BN3["Batch Normalization"]
        BN3 --> ACT3["ELU Activation"]
        ACT3 --> FLAT["Flatten"]
        FLAT --> FC["Fully Connected (512 units)"]
        FC --> LOGITS["Logits (3 units)"]
        LOGITS --> SOFTMAX["Softmax Action Distribution"]
    end
```

The network produces a probability distribution over the three possible actions, and the agent samples from this distribution to determine its next action.

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:394-527]()
- [Policy Gradients/Doom/assets/doomPG.png:1-4]()

## Training Process

### REINFORCE Algorithm Implementation

The REINFORCE algorithm is a Monte Carlo policy gradient method that:
1. Collects complete episodes
2. Calculates returns (discounted sum of rewards) for each timestep
3. Updates the policy to increase the probability of actions that led to higher returns

```mermaid
flowchart TD
    subgraph "REINFORCE Training Flow"
        START["Start Training Loop"] --> INIT["Initialize Batch"]
        INIT --> COLLECT["Collect Episodes"]
        COLLECT --> |"For each step"| ACT["Sample Action from Policy"]
        ACT --> EXEC["Execute Action"]
        EXEC --> STORE["Store State, Action, Reward"]
        STORE --> EPEND{"Episode\nEnd?"}
        EPEND -->|"No"| ACT
        EPEND -->|"Yes"| DISC["Calculate Discounted Rewards"]
        DISC --> BATCHEND{"Batch\nComplete?"}
        BATCHEND -->|"No"| COLLECT
        BATCHEND -->|"Yes"| UPDATE["Update Policy Parameters"]
        UPDATE --> NEXT["Next Batch"]
    end
```

### Reward Discounting

A key aspect of the REINFORCE algorithm is the calculation of discounted rewards:

```python
def discount_and_normalize_rewards(episode_rewards):
    discounted_episode_rewards = np.zeros_like(episode_rewards)
    cumulative = 0.0
    for i in reversed(range(len(episode_rewards))):
        cumulative = cumulative * gamma + episode_rewards[i]
        discounted_episode_rewards[i] = cumulative
    
    mean = np.mean(discounted_episode_rewards)
    std = np.std(discounted_episode_rewards)
    discounted_episode_rewards = (discounted_episode_rewards - mean) / (std)

    return discounted_episode_rewards
```

This function:
1. Calculates the cumulative discounted sum of rewards for each timestep
2. Normalizes the rewards (mean 0, std 1) to reduce variance in gradient estimates

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:321-345]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:597-683]()

### Hyperparameters

The training process is controlled by several hyperparameters:

| Hyperparameter | Value | Description |
|----------------|-------|-------------|
| Learning Rate | 0.002 | Step size for gradient descent optimizer |
| Number of Epochs | 500 | Total training epochs |
| Batch Size | 1000 | Number of timesteps per batch (not episodes) |
| Gamma | 0.95 | Discount factor for future rewards |
| State Size | [84, 84, 4] | Dimensions of input state |
| Action Size | 3 | Number of possible actions |
| Stack Size | 4 | Number of frames stacked together |

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:346-378]()

### Batch Collection and Training

The training loop collects complete episodes until it has at least `batch_size` timesteps, then updates the policy network:

```python
# Make a batch of experiences
states_mb, actions_mb, rewards_of_batch, discounted_rewards_mb, nb_episodes_mb = make_batch(batch_size, stacked_frames)

# Update the policy network
loss_, _ = sess.run(
    [PGNetwork.loss, PGNetwork.train_opt], 
    feed_dict={
        PGNetwork.inputs_: states_mb.reshape((len(states_mb), 84, 84, 4)),
        PGNetwork.actions: actions_mb,
        PGNetwork.discounted_episode_rewards_: discounted_rewards_mb
    }
)
```

This approach ensures that the policy is updated using complete episodes, as required by the REINFORCE algorithm.

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:763-824]()

## Model Performance and Visualization

The training progress is tracked using TensorBoard, which logs:
- Loss values
- Mean reward per batch 
- Total rewards

The model is saved every 10 epochs to allow for later evaluation or resuming training.

```python
# Save Model
if epoch % 10 == 0:
    saver.save(sess, "./models/model.ckpt")
    print("Model saved")
```

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:552-572]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:818-833]()
- [Policy Gradients/Doom/assets/doom.gif:1-4]()

## Alternative Doom Implementation: Deadly Corridor with Dueling Double DQN

While the main focus of this document is on the Health Gathering scenario with REINFORCE, the repository also contains an implementation of the Deadly Corridor scenario using Dueling Double DQN with Prioritized Experience Replay (PER).

### Scenario Differences

The Deadly Corridor scenario requires the agent to:
- Navigate through a narrow corridor
- Deal with enemies and obstacles
- Reach the exit at the end of the corridor

The configuration provides more actions to the agent:
- Move left/right
- Attack
- Move forward/backward
- Turn left/right

Sources:
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.cfg:1-44]()
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.wad:1-40]()

## Summary

The Doom implementations in this repository demonstrate how reinforcement learning algorithms can be applied to 3D first-person environments. The key components are:

1. **Environment Setup**: Using VizDoom to create configurable Doom scenarios
2. **State Preprocessing**: Transforming raw visual input into a format suitable for neural networks
3. **Neural Network Architecture**: Using convolutional networks to process visual states
4. **Training Algorithms**: 
   - REINFORCE Monte Carlo Policy Gradients for Health Gathering
   - Dueling Double DQN with PER for Deadly Corridor

These implementations serve as examples of how to apply reinforcement learning to more complex, visually rich environments that require understanding of 3D space and temporal dynamics.

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:1-95]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:577-595]()

---

# Page: Other Environments

# Other Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb](Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb)
- [Policy Gradients/Cartpole/assets/catpole.png](Policy Gradients/Cartpole/assets/catpole.png)
- [Policy Gradients/Cartpole/models/checkpoint](Policy Gradients/Cartpole/models/checkpoint)
- [Policy Gradients/Cartpole/models/model.ckpt.data-00000-of-00001](Policy Gradients/Cartpole/models/model.ckpt.data-00000-of-00001)
- [Policy Gradients/Cartpole/models/model.ckpt.index](Policy Gradients/Cartpole/models/model.ckpt.index)
- [Policy Gradients/Cartpole/models/model.ckpt.meta](Policy Gradients/Cartpole/models/model.ckpt.meta)
- [RND Montezuma's revenge PyTorch/README.md](RND Montezuma's revenge PyTorch/README.md)
- [RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc](RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc)
- [RND Montezuma's revenge PyTorch/__pycache__/config.cpython-36.pyc](RND Montezuma's revenge PyTorch/__pycache__/config.cpython-36.pyc)

</details>



This page documents the remaining environments used in the Deep Reinforcement Learning Course repository that are not covered in the [Sonic the Hedgehog](#5.1) and [Doom](#5.2) pages. Specifically, we'll examine Cartpole, Montezuma's Revenge, and Super Mario Bros, along with their implementations and unique characteristics.

## Cartpole Environment

The Cartpole environment is a classic control problem from OpenAI Gym where a pole is attached to a cart moving along a frictionless track. The goal is to prevent the pole from falling over by moving the cart left or right.

### Environment Characteristics

- **State Space**: 4-dimensional vector (cart position, cart velocity, pole angle, pole angular velocity)
- **Action Space**: 2 discrete actions (move cart left or right)
- **Reward**: +1 for each timestep the pole remains upright
- **Episode Termination**: Pole angle exceeds 15 degrees, cart moves outside display boundaries, or episode reaches 200 steps

### Implementation with REINFORCE

The repository implements REINFORCE (Monte Carlo Policy Gradient) algorithm for solving the Cartpole environment.

```mermaid
graph TD
    subgraph "Environment Setup"
        A["CartPole-v0 from gym"] --> B["Unwrapped environment"]
        B --> C["Environment seeding (1)"]
    end
    
    subgraph "Algorithm Components"
        D["State (4-dim)"] --> E["Neural Network"]
        E --> F["Action Probability"]
        F --> G["Action Selection"]
        G --> H["Environment Step"]
        H --> I["Reward Collection"]
        I --> J["Discounting and Normalization"]
        J --> K["Policy Update"]
        K --> |"Next Episode"| D
    end
    
    subgraph "Neural Network Architecture"
        E1["Input Layer (4 neurons)"] --> E2["Hidden Layer 1 (10 neurons, ReLU)"]
        E2 --> E3["Hidden Layer 2 (action_size neurons, ReLU)"]
        E3 --> E4["Output Layer (action_size neurons)"]
        E4 --> E5["Softmax Layer"]
    end
```

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:96-103](), [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:143-151](), [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:206-244]()

### Training Process

The training process involves:

1. Collecting state, action, reward tuples over an episode
2. Computing discounted returns using discount rate γ = 0.95
3. Normalizing the returns
4. Computing the loss function using softmax cross-entropy 
5. Updating the policy network using Adam optimizer with learning rate 0.01

The model is evaluated for 300 episodes, with the best model saved when a new maximum reward is achieved.

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:148-150](), [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:167-178](), [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:302-824]()

### Reward Discounting and Normalization

A key aspect of the REINFORCE algorithm is proper handling of rewards:

```mermaid
flowchart LR
    A["Raw Episode Rewards"] --> B["Apply Discounting (γ=0.95)"]
    B --> C["Calculate Mean"]
    B --> D["Calculate Standard Deviation"]
    C --> E["Normalize: (rewards - mean) / std"]
    D --> E
    E --> F["Normalized Discounted Rewards"]
```

The `discount_and_normalize_rewards` function performs this process, critical for stabilizing the training of the policy gradient method.

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:167-178]()

## Montezuma's Revenge

Montezuma's Revenge is an Atari game famous for its sparse rewards, making it extremely challenging for traditional reinforcement learning algorithms.

### Environment Challenges

- **Sparse Rewards**: The agent receives rewards very infrequently
- **Long-term Dependencies**: Actions and their consequences are separated by many time steps
- **Complex Action Sequences**: Successful strategies require precise sequences of actions

### Implementation with Random Network Distillation (RND)

The repository implements RND, a novel exploration technique particularly effective in environments with sparse rewards like Montezuma's Revenge.

```mermaid
graph TD
    subgraph "RND Implementation"
        A["Game Environment"] --> B["Observation"]
        B --> C["Target Network (Fixed)"]
        B --> D["Predictor Network (Trainable)"]
        C --> |"Features"| E["Feature Difference"]
        D --> |"Predicted Features"| E
        E --> F["Intrinsic Reward"]
        F --> G["Combined Reward"]
        H["Extrinsic Reward"] --> G
        G --> I["Policy Update"]
        I --> J["Predictor Network Update"]
    end
```

Sources: [RND Montezuma's revenge PyTorch/README.md:3-11](), [RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc:43-54]()

### Training Details

The model was trained using a Tesla K80 GPU for approximately 21 hours. The implementation allows for:

1. Running the pre-trained model: `python eval.py`
2. Training a new RND agent: `python train.py`

The RND agent implementation uses the following key components:

- PPO (Proximal Policy Optimization) as the underlying RL algorithm
- Two networks: a target network and a predictor network
- Intrinsic rewards based on prediction error
- Both extrinsic (game) rewards and intrinsic (exploration) rewards

Sources: [RND Montezuma's revenge PyTorch/README.md:5-10](), [RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc:1-66]()

## Super Mario Bros

Super Mario Bros is another environment used in the repository, particularly for testing exploration methods similar to those used for Montezuma's Revenge.

### Environment Characteristics

- **State Space**: Game screen pixels (processed into appropriate input format)
- **Action Space**: Discrete actions (move, jump, etc.)
- **Reward Structure**: Points for collecting items, defeating enemies, and completing levels
- **Challenge**: Requires both exploration and exploitation to achieve high scores

### Implementation with RND

Similar to Montezuma's Revenge, the Super Mario Bros environment appears to be used with the Random Network Distillation technique to encourage exploration, though specific implementation details are limited in the provided files.

## Environment Comparison

The following table compares the key characteristics of the environments covered in this page:

| Environment | Type | State Space | Action Space | Reward Structure | Key Challenge | Algorithm Used |
|-------------|------|------------|--------------|------------------|---------------|---------------|
| Cartpole | Classic Control | 4D continuous | 2 discrete | Dense (+1 each step) | Balance | REINFORCE |
| Montezuma's Revenge | Atari | Pixel-based | 18 discrete | Very sparse | Exploration | RND |
| Super Mario Bros | Platformer | Pixel-based | Discrete | Semi-sparse | Exploration & Skill | RND |

## Environment-Algorithm Mapping

The following diagram illustrates which reinforcement learning algorithms are applied to which environments across the repository:

```mermaid
graph TD
    subgraph "Environments"
        E1["Cartpole"] 
        E2["Montezuma's Revenge"]
        E3["Super Mario Bros"]
        E4["Doom"]
        E5["Sonic the Hedgehog"]
    end
    
    subgraph "Algorithms"
        A1["REINFORCE"]
        A2["RND"]
        A3["A2C"]
        A4["PPO"]
        A5["Dueling Double DQN with PER"]
    end
    
    A1 --> E1
    A2 --> E2
    A2 --> E3
    A1 --> E4
    A5 --> E4
    A3 --> E5
    A4 --> E5
```

Sources: Repository overview provided in the initial content

## Common Environment Processing

Across all environments, certain preprocessing steps are commonly applied:

```mermaid
flowchart LR
    A["Raw Environment State"] --> B["Frame Processing"]
    B --> C["State Representation"]
    C --> D["Agent Action Selection"]
    
    subgraph "Frame Processing"
        B1["Resizing"] 
        B2["Grayscale Conversion"]
        B3["Frame Stacking"]
        B4["Normalization"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
```

This preprocessing is essential to convert raw environment observations into a format suitable for neural network input, regardless of the specific algorithm used.

Sources: Repository overview provided in the initial content

## Conclusion

The environment diversity in this repository demonstrates the application of different reinforcement learning algorithms to various challenges:

1. **Cartpole**: A simple environment with dense rewards, ideal for demonstrating basic policy gradient methods like REINFORCE
2. **Montezuma's Revenge**: A complex environment with sparse rewards, requiring advanced exploration techniques like RND
3. **Super Mario Bros**: A platform game that benefits from the same exploration techniques as Montezuma's Revenge

These environments complement the Sonic the Hedgehog and Doom environments covered in other pages, together providing a comprehensive overview of deep reinforcement learning applications across diverse problem domains.

---

# Page: Implementation Details

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO with Sonic the Hedgehog/assets/PPO.png](PPO with Sonic the Hedgehog/assets/PPO.png)
- [PPO with Sonic the Hedgehog/model.py](PPO with Sonic the Hedgehog/model.py)
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb](Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb)
- [Policy Gradients/Cartpole/assets/catpole.png](Policy Gradients/Cartpole/assets/catpole.png)
- [Policy Gradients/Cartpole/models/checkpoint](Policy Gradients/Cartpole/models/checkpoint)
- [Policy Gradients/Cartpole/models/model.ckpt.data-00000-of-00001](Policy Gradients/Cartpole/models/model.ckpt.data-00000-of-00001)
- [Policy Gradients/Cartpole/models/model.ckpt.index](Policy Gradients/Cartpole/models/model.ckpt.index)
- [Policy Gradients/Cartpole/models/model.ckpt.meta](Policy Gradients/Cartpole/models/model.ckpt.meta)

</details>



This page provides a comprehensive overview of the cross-cutting implementation details shared across different reinforcement learning algorithms in the Deep Reinforcement Learning Course repository. It covers the common architectural patterns, preprocessing techniques, and training methods used throughout the codebase. For algorithm-specific implementations, see [Policy Gradient Methods](#2) and [Value-Based Methods](#3).

## Common Preprocessing Techniques

All implementations in this repository share similar preprocessing steps to handle environment observations and rewards:

### Reward Processing

One of the most fundamental preprocessing steps in reinforcement learning is the discounting and normalization of rewards:

```python
def discount_and_normalize_rewards(episode_rewards):
    discounted_episode_rewards = np.zeros_like(episode_rewards)
    cumulative = 0.0
    for i in reversed(range(len(episode_rewards))):
        cumulative = cumulative * gamma + episode_rewards[i]
        discounted_episode_rewards[i] = cumulative
    
    mean = np.mean(discounted_episode_rewards)
    std = np.std(discounted_episode_rewards)
    discounted_episode_rewards = (discounted_episode_rewards - mean) / (std + 1e-8)
    
    return discounted_episode_rewards
```

This function performs two key operations:
1. **Discounting** - Applies the discount factor gamma to calculate the cumulative future reward
2. **Normalization** - Normalizes the rewards to have zero mean and unit variance for stable training

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:167-178]()

For advanced algorithms like PPO, a more sophisticated approach called Generalized Advantage Estimation (GAE) is used:

```mermaid
flowchart TD
    subgraph "Advantage Estimation"
        R["Rewards"] --> |"Calculate delta"| D["Delta = r + gamma * V(s') - V(s)"]
        D --> |"Apply GAE"| A["Advantage = delta + gamma * lambda * nextnonterminal * lastgaelam"]
        A --> |"Returns = Advantages + Values"| RET["Returns"]
    end
```

Sources: [PPO with Sonic the Hedgehog/model.py:265-301]()

### Frame Processing

For visual environments like Sonic and Doom, the implementations apply several frame processing techniques:

```mermaid
flowchart LR
    subgraph "Frame Processing Pipeline"
        RI["Raw Image"] --> CR["Crop"]
        CR --> RS["Resize"]
        RS --> GS["Grayscale"]
        GS --> NM["Normalize"]
        NM --> SK["Frame Stacking"]
        SK --> PI["Processed Input"]
    end
```

Frame stacking is particularly important for handling environments with temporal dependencies, where a single frame doesn't provide enough information about motion or velocity.

## Neural Network Architectures

The repository implements different neural network architectures depending on the algorithm and environment. However, there are common patterns across implementations.

### Policy Network Architectures

```mermaid
flowchart LR
    subgraph "Policy Network Architecture"
        IN["Input State"] --> FC1["Fully Connected / CNN Layers"]
        FC1 --> FC2["Hidden Layers"]
        FC2 --> OUT["Policy Output (Softmax)"]
        
        subgraph "Value Network (Actor-Critic Methods)"
            FC2 --> VL["Value Output"]
        end
    end
```

#### Simple Policy Networks (REINFORCE)

In the Cartpole REINFORCE implementation, a simple 3-layer fully connected network is used:

```mermaid
flowchart LR
    subgraph "REINFORCE Network (Cartpole)"
        I["Input (4)"] --> |"fully_connected"| FC1["FC Layer (10)"]
        FC1 --> |"ReLU"| FC2["FC Layer (2)"]
        FC2 --> |"ReLU"| FC3["FC Layer (2)"]
        FC3 --> |"Softmax"| OUT["Action Probabilities"]
    end
```

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:214-233]()

#### Advanced Policy Networks (PPO/A2C)

For more complex environments like Sonic that use pixel inputs, convolutional networks are employed:

```mermaid
flowchart LR
    subgraph "PPO Network (Sonic)"
        I["Input State"] --> |"Convolution Layers"| CNN["Feature Maps"]
        CNN --> |"Flatten"| FL["Flattened Features"]
        FL --> |"Fully Connected"| FC["Hidden Layer"]
        FC --> |"Policy Head"| P["Policy Output"]
        FC --> |"Value Head"| V["Value Output"]
    end
```

In the PPO implementation, the network architecture serves dual purposes:
1. **Policy Network** - Outputs action probabilities
2. **Value Network** - Estimates the state value function

Sources: [PPO with Sonic the Hedgehog/model.py:66-74]()

## Training Methods

### Experience Collection

A common pattern across implementations is the way experiences are collected from the environment:

```mermaid
flowchart TD
    subgraph "Runner Class Experience Collection"
        ENV["Environment"] --> |"Step"| OBS["Observations"]
        OBS --> |"Forward Pass"| ACT["Actions"]
        ACT --> |"Execute in Env"| REW["Rewards"]
        REW --> |"Store in Buffer"| BUF["Experience Buffer"]
        BUF --> |"Process"| BATCH["Training Batch"]
    end
```

In the PPO implementation, a `Runner` class manages experience collection:

Sources: [PPO with Sonic the Hedgehog/model.py:202-303]()

### Policy Optimization Techniques

The repository implements various policy optimization approaches:

1. **REINFORCE** - Uses Monte Carlo returns and the log probability of actions
2. **PPO** - Employs clipping to constrain policy updates

The PPO clipping mechanism is particularly important:

```mermaid
flowchart LR
    subgraph "PPO Clipping Mechanism"
        R["Ratio = pi_new/pi_old"] --> |"Unclipped Loss"| UL["L_unclipped = -advantages * ratio"]
        R --> |"Clipped Loss"| CL["L_clipped = -advantages * clip(ratio, 1-ε, 1+ε)"]
        UL --> |"max(L_unclipped, L_clipped)"| FL["Final Loss"]
        CL --> FL
    end
```

This clipping prevents excessive policy updates that could destabilize training.

Sources: [PPO with Sonic the Hedgehog/model.py:98-121]()

### Training Loops

The high-level training loop structure varies between algorithms but follows a general pattern:

```mermaid
flowchart TD
    subgraph "Training Loop Structure"
        INIT["Initialize Network"] --> COLLECT["Collect Experiences"]
        COLLECT --> PROCESS["Process Rewards/Advantages"]
        PROCESS --> UPDATE["Update Policy"]
        UPDATE --> |"Repeat"| COLLECT
    end
```

In PPO, the training loop is more sophisticated with multiple epochs of optimization on each batch of data:

```python
for update in range(1, nupdates+1):
    # Collect experiences
    obs, actions, returns, values, neglogpacs = runner.run()
    
    # Multiple epochs of optimization
    for _ in range(noptepochs):
        # Randomize the indexes
        np.random.shuffle(indices)
        
        # 0 to batch_size with batch_train_size step
        for start in range(0, batch_size, batch_train_size):
            end = start + batch_train_size
            mbinds = indices[start:end]
            slices = (arr[mbinds] for arr in (obs, actions, returns, values, neglogpacs))
            mb_losses.append(model.train(*slices, lrnow, cliprangenow))
```

Sources: [PPO with Sonic the Hedgehog/model.py:378-411]()

## Hyperparameter Management

The repository employs consistent approaches to hyperparameter management across algorithms:

| Algorithm | Learning Rate | Discount Factor | Entropy Coefficient | Other Parameters |
|-----------|---------------|-----------------|---------------------|------------------|
| REINFORCE | 0.01          | 0.95            | N/A                 | N/A              |
| PPO       | Adaptive      | 0.99            | 0.01                | cliprange = 0.2, noptepochs = 4 |

For more advanced algorithms like PPO, adaptive hyperparameters are used:

```python
def constfn(val):
    def f(_):
        return val
    return f

if isinstance(lr, float): lr = constfn(lr)
else: assert callable(lr)
if isinstance(cliprange, float): cliprange = constfn(cliprange)
else: assert callable(cliprange)
```

This allows for learning rate and clipping range schedules that change over the course of training.

Sources: [PPO with Sonic the Hedgehog/model.py:313-339]()

## Tensorboard Integration

All implementations in the repository use Tensorboard for tracking and visualizing the training process:

```python
# Setup TensorBoard Writer
writer = tf.summary.FileWriter("/tensorboard/pg/1")

## Losses
tf.summary.scalar("Loss", loss)

## Reward mean
tf.summary.scalar("Reward_mean", mean_reward_)

write_op = tf.summary.merge_all()
```

This provides real-time visualization of training metrics, including:
- Policy loss
- Value loss
- Entropy
- Mean reward
- Explained variance

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:262-272]()

## Model Saving and Loading

The implementations provide functionality to save and load models, enabling checkpointing and resuming training:

```python
def save(save_path):
    """
    Save the model
    """
    saver = tf.train.Saver()
    saver.save(sess, save_path)

def load(load_path):
    """
    Load the model
    """
    saver = tf.train.Saver()
    print('Loading ' + load_path)
    saver.restore(sess, load_path)
```

This is particularly useful for long training runs or for deploying trained agents.

Sources: [PPO with Sonic the Hedgehog/model.py:176-189]()

---

This page has provided an overview of the common implementation details shared across different reinforcement learning algorithms in the repository. For specific algorithm implementations, please refer to the corresponding algorithm pages.

---

# Page: Neural Network Architectures

# Neural Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dueling Double DQN with PER and fixed-q targets/assets/doom.png](Dueling Double DQN with PER and fixed-q targets/assets/doom.png)
- [Dueling Double DQN with PER and fixed-q targets/assets/model.png](Dueling Double DQN with PER and fixed-q targets/assets/model.png)
- [PPO with Sonic the Hedgehog/assets/PPO.png](PPO with Sonic the Hedgehog/assets/PPO.png)
- [PPO with Sonic the Hedgehog/model.py](PPO with Sonic the Hedgehog/model.py)
- [Policy Gradients/Doom/assets/stack.png](Policy Gradients/Doom/assets/stack.png)
- [Policy Gradients/Doom/health_gathering.cfg](Policy Gradients/Doom/health_gathering.cfg)
- [Policy Gradients/Doom/health_gathering.wad](Policy Gradients/Doom/health_gathering.wad)
- [Policy Gradients/Doom/models/checkpoint](Policy Gradients/Doom/models/checkpoint)

</details>



This page details the various neural network architectures used across different reinforcement learning algorithms in the Deep Reinforcement Learning Course repository. It focuses on the structure and implementation of policy networks, value function networks, and their combinations in different RL algorithms. For information about the training methods used with these architectures, see [Training Methods](#6.2).

## Overview of Network Architectures

The repository implements several neural network architectures tailored to different reinforcement learning algorithms and environments. These architectures share common patterns but differ in their outputs and specific structures based on the algorithm's needs.

```mermaid
graph TD
    subgraph "Common Architecture Patterns"
        Input["Input Layer<br>(State Observation)"] --> FeatureExtractor["Feature Extractor<br>(CNN for images)"]
        FeatureExtractor --> CommonRepresentation["Common Representation<br>(Flattened Features)"]
        
        CommonRepresentation --> PolicyHead["Policy Head<br>(Actor)"]
        CommonRepresentation --> ValueHead["Value Head<br>(Critic)"]
        
        PolicyHead --> ActionProbabilities["Action Probabilities<br>(pi)"]
        ValueHead --> StateValue["State Value<br>(vf)"]
    end
```

Sources: [PPO with Sonic the Hedgehog/model.py:67-75]()

## Policy Gradient Architectures

### REINFORCE Architecture

The REINFORCE algorithm uses a simple policy network that maps observations to action probabilities without a value function.

```mermaid
graph TD
    subgraph "REINFORCE Network Architecture"
        Input["Input Layer<br>(State Observation)"] --> CNNLayers["Convolutional Layers<br>(For image inputs)"]
        CNNLayers --> Flatten["Flatten Layer"]
        Flatten --> DenseLayers["Dense Layers"]
        DenseLayers --> PolicyOutput["Policy Output<br>(Action Probabilities)"]
    end
```

Sources: [Policy Gradients/Doom/health_gathering.cfg:13-14](), [Policy Gradients/Doom/models/checkpoint:1-2]()

### Advantage Actor-Critic (A2C) Architecture

The A2C architecture extends the policy network with a value function head to estimate state values, enabling the computation of advantage estimates.

### Proximal Policy Optimization (PPO) Architecture

The PPO algorithm uses an actor-critic architecture similar to A2C, but with specialized components for the PPO objective function.

```mermaid
graph TD
    subgraph "PPO Network Architecture"
        Input["Input Layer<br>(State Observation)"] --> CNNFeatures["CNN Feature Extractor"]
        CNNFeatures --> Flatten["Flatten Layer"]
        Flatten --> FullyConnected["Fully Connected Layers"]
        
        FullyConnected --> PolicyHead["Policy Head<br>(Actor)"]
        FullyConnected --> ValueHead["Value Head<br>(Critic)"]
        
        PolicyHead --> ActionLogits["Action Logits<br>(pi)"]
        ActionLogits --> ProbabilityDistribution["Probability Distribution<br>(pd)"]
        
        ValueHead --> StateValueEstimate["State Value Estimate<br>(vf)"]
        
        ProbabilityDistribution --> Entropy["Entropy<br>(for exploration)"]
        ProbabilityDistribution --> SampledActions["Sampled Actions"]
        
        StateValueEstimate --> ValueLoss["Value Loss"]
        SampledActions --> PolicyLoss["Policy Loss"]
        
        Entropy --> TotalLoss["Total Loss"]
        ValueLoss --> TotalLoss
        PolicyLoss --> TotalLoss
    end
```

Sources: [PPO with Sonic the Hedgehog/model.py:82-128](), [PPO with Sonic the Hedgehog/assets/PPO.png:1-6]()

## Value-Based Architectures

### Dueling Double DQN Architecture

The Dueling Double DQN architecture separates the estimation of state values and action advantages, which are then combined to produce Q-values.

```mermaid
graph TD
    subgraph "Dueling Double DQN Architecture"
        Input["Input Layer<br>(State Observation)"] --> CNNLayers["Convolutional Layers"]
        CNNLayers --> Flatten["Flatten Layer"]
        Flatten --> FeatureRepresentation["Feature Representation"]
        
        FeatureRepresentation --> ValueStream["Value Stream<br>(State Value)"]
        FeatureRepresentation --> AdvantageStream["Advantage Stream<br>(Action Advantages)"]
        
        ValueStream --> V["V(s)<br>State Value"]
        AdvantageStream --> A["A(s,a)<br>Action Advantages"]
        
        V --> QValues["Q-Values<br>Q(s,a) = V(s) + A(s,a) - mean(A(s,a))"]
        A --> QValues
    end
```

Sources: [Dueling Double DQN with PER and fixed-q targets/assets/model.png:1-6](), [Dueling Double DQN with PER and fixed-q targets/assets/doom.png:1-5]()

## Implementation Details

### Networks in TensorFlow

The neural networks in this repository are implemented using TensorFlow. The architecture definitions typically create placeholders for inputs, define the network structure, and provide methods for sampling actions and computing values.

```mermaid
graph TD
    subgraph "Policy Class Implementation"
        Init["__init__(sess, ob_space, ac_space, ...)"] --> DefineInputs["Define Input Placeholders"]
        DefineInputs --> BuildNetwork["Build Network Architecture"]
        BuildNetwork --> DefineOutputs["Define Outputs (pi, vf, pd)"]
        DefineOutputs --> DefineMethods["Define Methods (step, value, etc.)"]
    end
```

Sources: [PPO with Sonic the Hedgehog/model.py:27-47]()

### Input Processing

Most architectures include preprocessing steps for the observations, especially for image inputs from environments like Doom and Sonic.

For image inputs:
1. Grayscale conversion
2. Resizing to a standard dimension (often 84x84 pixels)
3. Normalization (scaling pixel values to [0,1] range)
4. Frame stacking (combining several consecutive frames)

```mermaid
graph TD
    subgraph "Image Observation Preprocessing"
        RawFrame["Raw Game Frame<br>(RGB)"] --> Grayscale["Convert to Grayscale"]
        Grayscale --> Resize["Resize to 84x84"]
        Resize --> Normalize["Normalize Pixel Values"]
        Normalize --> Stack["Stack 4 Consecutive Frames"]
        Stack --> NetworkInput["Network Input<br>(4x84x84)"]
    end
```

Sources: [Policy Gradients/Doom/health_gathering.cfg:13-14](), [Policy Gradients/Doom/stack.png:1-5]()

## Environment-Specific Adaptations

### Sonic the Hedgehog

The Sonic environment uses a CNN-based architecture to process the game frames.

- Input: Game frames resized to 84x84 pixels, stacked 4 frames deep
- Feature extraction: Multiple convolutional layers
- Output: Actions specific to Sonic's movement (left, right, jump, etc.)

### Doom

The Doom environment also uses CNN-based architectures with:

- Input: Game frames in grayscale, often at 84x84 resolution
- Feature extraction: Convolutional layers to identify visual features
- Output: Actions available in the specific Doom scenario (e.g., turn left, turn right, move forward)

```mermaid
graph TD
    subgraph "Doom Network Architecture"
        Input["Input: 84x84 Grayscale Frame"] --> Conv1["Conv Layer 1"]
        Conv1 --> Conv2["Conv Layer 2"]
        Conv2 --> Conv3["Conv Layer 3"]
        Conv3 --> Flatten["Flatten Layer"]
        Flatten --> FC1["Fully Connected Layer 1"]
        FC1 --> FC2["Fully Connected Layer 2"]
        FC2 --> PolicyOutput["Policy Output<br>(TURN_LEFT, TURN_RIGHT, MOVE_FORWARD)"]
        FC2 --> ValueOutput["Value Output<br>(State Value)"]
    end
```

Sources: [Policy Gradients/Doom/health_gathering.cfg:13-14](), [Policy Gradients/Doom/health_gathering.cfg:26-31]()

## Architecture Components Breakdown

### Convolutional Layers

Most architectures use convolutional layers for processing image-based observations:

| Layer | Filters | Kernel Size | Stride | Activation |
|-------|---------|-------------|--------|------------|
| Conv1 | 32      | 8x8         | 4      | ReLU       |
| Conv2 | 64      | 4x4         | 2      | ReLU       |
| Conv3 | 64      | 3x3         | 1      | ReLU       |

### Fully Connected Layers

Following the convolutional layers, the networks typically include fully connected layers:

| Layer | Units | Activation |
|-------|-------|------------|
| FC1   | 512   | ReLU       |
| FC2   | Varies| None       |

### Output Layers

The output layer configuration depends on the algorithm:

| Algorithm | Policy Output | Value Output |
|-----------|---------------|--------------|
| REINFORCE | Action logits | None         |
| A2C       | Action logits | State value  |
| PPO       | Action logits | State value  |
| Dueling DQN| None         | State value + Action advantages |

## Code Structure

```mermaid
graph TD
    subgraph "Network Architecture Code Structure"
        ArchitectureModule["architecture.py<br>(Network Definitions)"] --> PolicyClass["Policy Class<br>(Network Implementation)"]
        PolicyClass --> StepModel["step_model<br>(For Sampling)"]
        PolicyClass --> TrainModel["train_model<br>(For Training)"]
        
        ModelModule["model.py<br>(Algorithm Implementation)"] --> ArchitectureModule
        ModelModule --> Runner["Runner Class<br>(Experience Collection)"]
        
        RunnerClass["Runner<br>(Collects Trajectories)"] --> ModelClass["Model<br>(Handles Training)"]
    end
```

Sources: [PPO with Sonic the Hedgehog/model.py:27-47](), [PPO with Sonic the Hedgehog/model.py:202-222]()

## Key Implementation Patterns

### Actor-Critic Structure

Many architectures follow the actor-critic pattern:

```mermaid
graph TD
    subgraph "Actor-Critic Structure"
        SharedNetwork["Shared Feature Extractor"] --> ActorNetwork["Actor Network<br>(Policy)"]
        SharedNetwork --> CriticNetwork["Critic Network<br>(Value Function)"]
        
        ActorNetwork --> PolicyOutput["Policy Output<br>(Action Selection)"]
        CriticNetwork --> ValueOutput["Value Output<br>(State Evaluation)"]
        
        PolicyOutput --> PolicyLoss["Policy Loss<br>(Objective Improvement)"]
        ValueOutput --> ValueLoss["Value Loss<br>(Value Estimation)"]
        
        PolicyLoss --> TotalLoss["Total Loss"]
        ValueLoss --> TotalLoss
    end
```

Sources: [PPO with Sonic the Hedgehog/model.py:82-96](), [PPO with Sonic the Hedgehog/model.py:97-121]()

### Action Sampling

The networks use different methods for action sampling based on the algorithm:

- **REINFORCE/A2C/PPO**: Sample from categorical distribution (softmax outputs)
- **DQN**: Epsilon-greedy selection from Q-values

## Conclusion

The neural network architectures in this repository follow common patterns but are adapted to specific algorithms and environments. Most use convolutional layers for processing image inputs, followed by fully connected layers and specialized output heads. The actor-critic structure is prevalent across policy gradient methods, while the Dueling DQN architecture separates value and advantage estimation for improved performance.

---

# Page: Training Methods

# Training Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb](A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb)
- [A2C with Sonic the Hedgehog/agent.py](A2C with Sonic the Hedgehog/agent.py)
- [A2C with Sonic the Hedgehog/architecture.py](A2C with Sonic the Hedgehog/architecture.py)
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb](Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb)
- [Policy Gradients/Cartpole/assets/catpole.png](Policy Gradients/Cartpole/assets/catpole.png)
- [Policy Gradients/Cartpole/models/checkpoint](Policy Gradients/Cartpole/models/checkpoint)
- [Policy Gradients/Cartpole/models/model.ckpt.data-00000-of-00001](Policy Gradients/Cartpole/models/model.ckpt.data-00000-of-00001)
- [Policy Gradients/Cartpole/models/model.ckpt.index](Policy Gradients/Cartpole/models/model.ckpt.index)
- [Policy Gradients/Cartpole/models/model.ckpt.meta](Policy Gradients/Cartpole/models/model.ckpt.meta)

</details>



This page documents the training methodologies used across different reinforcement learning algorithms in the Deep Reinforcement Learning Course repository. It covers common training patterns, reward processing techniques, optimization approaches, and monitoring methods that are implemented in various algorithms such as REINFORCE, A2C, and PPO. For details about neural network architectures used in these implementations, see [Neural Network Architectures](#6.1).

## Common Training Patterns

The repository implements two primary training paradigms: episode-based training (used in REINFORCE) and step-based training with parallel environments (used in A2C/PPO).

```mermaid
graph TD
    subgraph "Episode-based Training (REINFORCE)"
        E1["Initialize Policy"] --> E2["For each episode"]
        E2 --> E3["Reset environment"]
        E3 --> E4["Collect episode data<br/>(states, actions, rewards)"]
        E4 --> E5["Episode complete?"]
        E5 -->|"No"| E4
        E5 -->|"Yes"| E6["Process rewards<br/>(discount, normalize)"]
        E6 --> E7["Update policy"]
        E7 --> E2
    end
    
    subgraph "Step-based Training (A2C/PPO)"
        S1["Initialize Policy"] --> S2["Initialize Runner"]
        S2 --> S3["Collect batch of experiences<br/>across multiple environments"]
        S3 --> S4["Calculate advantages"]
        S4 --> S5["Update policy"]
        S5 --> S6["Batch complete?"]
        S6 -->|"No"| S3
        S6 -->|"Yes"| S7["Done?"]
        S7 -->|"No"| S3
        S7 -->|"Yes"| S8["End training"]
    end
```

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:282-301](), [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:220-239]()

### Episode-based Training (REINFORCE)

In the REINFORCE implementation, training proceeds one complete episode at a time:

1. Initialize the policy network
2. For each episode:
   - Reset the environment
   - Collect states, actions, and rewards until episode completion
   - Process rewards (apply discounting and normalization)
   - Update the policy using calculated rewards
   - Repeat until convergence or maximum episodes reached

The pseudocode from the Cartpole implementation illustrates this approach:

```
Create the NN
maxReward = 0 # Keep track of maximum reward
For episode in range(max_episodes):
    episode + 1
    reset environment
    reset stores (states, actions, rewards)
    
    For each step:
        Choose action a
        Perform action a
        Store s, a, r
        If done:
            Calculate sum reward
            Calculate gamma Gt
            Optimize
```

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:282-301]()

### Step-based Training (A2C/PPO)

For more advanced algorithms like A2C and PPO, training uses multiple parallel environments and proceeds in fixed-length steps rather than full episodes:

1. Initialize policy and value networks
2. Initialize a runner to collect experiences
3. Training loop:
   - Run multiple environments to collect a batch of experiences
   - Calculate advantages for the collected transitions
   - Update policy and value networks
   - Repeat until total timesteps reached

As described in the A2C notebook:

```
The learn function can be seen as the gathering of all the logic of our A2C
- Instantiate the model object (that creates step_model and train_model)
- Instantiate the runner object
- Train always in two phases:
    - Run to get a batch of experiences
    - Train that batch of experiences
```

Sources: [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:220-239](), [A2C with Sonic the Hedgehog/agent.py:25-36]()

## Reward Processing

Proper reward processing is crucial for effective reinforcement learning. The repository implements several techniques:

```mermaid
graph LR
    R1["Raw rewards"] --> D["Discounting"]
    D --> N["Normalization"]
    N --> A["Advantage<br/>Estimation"]
    A --> L["Loss<br/>Calculation"]
```

### Reward Discounting

All implementations use temporal discounting to prioritize immediate rewards over future ones:

```python
def discount_and_normalize_rewards(episode_rewards):
    discounted_episode_rewards = np.zeros_like(episode_rewards)
    cumulative = 0.0
    for i in reversed(range(len(episode_rewards))):
        cumulative = cumulative * gamma + episode_rewards[i]
        discounted_episode_rewards[i] = cumulative
```

The discount factor (gamma) varies by implementation:
- REINFORCE: γ = 0.95
- A2C: γ = 0.99

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:167-178]()

### Reward Normalization

After discounting, rewards are normalized to have zero mean and unit variance to stabilize training:

```python
mean = np.mean(discounted_episode_rewards)
std = np.std(discounted_episode_rewards)
discounted_episode_rewards = (discounted_episode_rewards - mean) / (std)
```

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:173-176]()

### Advantage Estimation

More advanced algorithms use advantage estimation to determine how much better an action is compared to the average action:

1. **A2C uses Generalized Advantage Estimation (GAE)**:
   - Balances bias and variance in advantage estimates
   - Controlled by λ parameter (typically 0.95)
   - Calculated as: A(s,a) = Σ(γλ)^i · δ_t+i where δ_t = r_t + γV(s_{t+1}) - V(s_t)

2. **REINFORCE** uses the full return as advantage (equivalent to λ=1)

Sources: [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:213-214]()

## Optimization Techniques

The repository implements various optimization techniques across algorithms:

### Loss Functions

Different algorithms use different loss functions:

```mermaid
graph TD
    subgraph "Loss Functions"
        L1["REINFORCE: -log(π(a|s)) * R"]
        L2["A2C: -log(π(a|s)) * A + vf_coef * (R - V(s))² - ent_coef * H(π)"]
    end
```

1. **REINFORCE** uses a simple policy gradient loss:
   ```python
   neg_log_prob = tf.nn.softmax_cross_entropy_with_logits_v2(logits = fc3, labels = actions)
   loss = tf.reduce_mean(neg_log_prob * discounted_episode_rewards_)
   ```

2. **A2C** uses a more complex loss with policy, value, and entropy terms:
   - Policy loss: -log(π(a|s)) * A
   - Value loss: vf_coef * (R - V(s))²
   - Entropy bonus: -ent_coef * H(π)

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:236-241](), [A2C with Sonic the Hedgehog/agent.py:30-32]()

### Optimizers and Hyperparameters

All implementations use Adam optimizer with varying learning rates:

| Hyperparameter | REINFORCE | A2C |
|----------------|-----------|-----|
| Learning Rate | 0.01 | 2e-4 |
| Discount Factor (γ) | 0.95 | 0.99 |
| GAE Lambda (λ) | N/A | 0.95 |
| Value Function Coefficient | N/A | 0.5 |
| Entropy Coefficient | N/A | 0.01 |
| Gradient Clipping | None | 0.5 |
| Batch Size | Episode length | 2048 steps |
| Total Timesteps | 300 episodes | 10M steps |

REINFORCE optimizer definition:
```python
train_opt = tf.train.AdamOptimizer(learning_rate).minimize(loss)
```

A2C hyperparameters:
```python
model.learn(
    nsteps=2048,  # Steps per environment
    total_timesteps=10000000,
    gamma=0.99,
    lam=0.95,
    vf_coef=0.5,
    ent_coef=0.01,
    lr=2e-4,
    max_grad_norm=0.5
)
```

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:244](), [A2C with Sonic the Hedgehog/agent.py:27-35]()

### Regularization Techniques

Two primary regularization techniques are used:

1. **Entropy Bonus**:
   - Encourages exploration by penalizing certainty in action distributions
   - Controlled by `ent_coef` (0.01 in A2C)

2. **Gradient Clipping**:
   - Prevents large policy updates that could destabilize training
   - Controlled by `max_grad_norm` (0.5 in A2C)

Sources: [A2C with Sonic the Hedgehog/agent.py:32-34]()

## A2C Runner Implementation

The A2C/PPO implementations use a "Runner" to collect experiences from multiple environments simultaneously:

```mermaid
graph TD
    subgraph "Runner"
        R1["Multiple environments<br/>running in parallel"] --> R2["step_model selects actions"]
        R2 --> R3["Take actions in environments"]
        R3 --> R4["Collect observations, rewards, dones"]
        R4 --> R5["Calculate advantages"]
        R5 --> R6["Return batch of experiences"]
    end
```

The Runner workflow:
1. Each environment sends 1 timestep (4 stacked frames as observation)
2. The `step_model` processes observations and returns actions and value estimates
3. Runner stores observations, actions, values, and done flags
4. Actions are taken in environments and consequences observed
5. Advantages are calculated using Generalized Advantage Estimation

Sources: [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:205-213]()

## Monitoring and Evaluation

The implementations include various techniques to monitor training progress:

### TensorBoard Integration

REINFORCE implementation tracks:
- Loss values
- Mean reward

```python
writer = tf.summary.FileWriter("/tensorboard/pg/1")
tf.summary.scalar("Loss", loss)
tf.summary.scalar("Reward_mean", mean_reward_)
write_op = tf.summary.merge_all()
```

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:263-271]()

### Explained Variance

A2C tracks "explained variance" as a key metric for value function quality:

`ev = 1 - Variance[y - ypredicted] / Variance[y]`

This metric indicates how well the value function predicts returns:
- ev = 0: Might as well have predicted zero
- ev < 0: Worse than predicting zero (overfitting)
- ev = 1: Perfect prediction

The goal is for explained variance to approach 1 during training.

Sources: [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:230-238]()

### Model Saving

Both implementations save models when performance improves:

REINFORCE:
```python
if total_rewards > maximumRewardRecorded:
    maximumRewardRecorded = total_rewards
    saver.save(sess, "./models/model.ckpt")
    print("Model saved")
```

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:456-460]()

## Training Environment Parallelism

A key difference between implementations is the level of environment parallelism:

```mermaid
graph TD
    subgraph "Single Environment (REINFORCE)"
        SE1["Policy Network"] --> SE2["Single Environment"]
        SE2 --> SE3["Sequential Episodes"]
    end
    
    subgraph "Multiple Environments (A2C/PPO)"
        ME1["Policy Network"] --> ME2["Environment 1"]
        ME1 --> ME3["Environment 2"]
        ME1 --> ME4["..."]
        ME1 --> ME5["Environment N"]
        ME2 --> ME6["Parallel Experience Collection"]
        ME3 --> ME6
        ME4 --> ME6
        ME5 --> ME6
    end
```

A2C uses `SubprocVecEnv` to run multiple environments in parallel processes:

```python
model.learn(
    policy=policies.A2CPolicy,
    env=SubprocVecEnv([env.make_train_0, env.make_train_1, ..., env.make_train_12]),
    ...
)
```

This parallelism provides several benefits:
1. Faster data collection
2. More diverse experiences
3. Reduced correlation between samples in a batch
4. More stable gradient estimates

Sources: [A2C with Sonic the Hedgehog/agent.py:25-26]()