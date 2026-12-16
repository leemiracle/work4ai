<!-- source: DeepWiki mcp.deepwiki.com · repo andri27-ts/Reinforcement-Learning · extra page REINFORCE · fetched 2026-12-07 -->

# REINFORCE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Week4/PolicyGradient.ipynb](Week4/PolicyGradient.ipynb)
- [Week4/imgs/Vanilla_policy_gradient.png](Week4/imgs/Vanilla_policy_gradient.png)

</details>



## Purpose and Scope

This document covers the implementation of the REINFORCE algorithm (also known as vanilla policy gradient) within the repository. REINFORCE is a fundamental policy gradient method that directly optimizes the policy function using gradient ascent. The implementation discussed here focuses on applying REINFORCE to the CartPole environment. For more advanced policy gradient methods, see [Advantage Actor-Critic (A2C)](#2.3.2) and [Proximal Policy Optimization (PPO)](#2.4).

## Algorithm Overview

REINFORCE is a Monte Carlo policy gradient method that learns directly from episodic experience. Unlike value-based methods that learn a value function and derive a policy, REINFORCE directly parameterizes and optimizes the policy.

The core objective of REINFORCE is to maximize the expected return:

$$J(\theta) = \sum_{s}d^{\pi}(s)\sum_{a}\pi_{\theta}(a|s)Q^{\pi}(s,a)$$

Where:
- $\pi_{\theta}(a|s)$ is the policy parameterized by $\theta$
- $Q^{\pi}(s,a)$ is the action-value function
- $d^{\pi}(s)$ is the stationary distribution of states under policy $\pi$

### Basic Algorithm Flow

```mermaid
flowchart TD
    A["Initialize policy parameters θ"] --> B["Collect episode using current policy π_θ"]
    B --> C["Calculate discounted returns for each timestep"]
    C --> D["Update policy parameters using gradient ascent"]
    D --> B
    
    subgraph "Episode Collection"
        B1["Sample action from π_θ(a|s)"] --> B2["Execute action in environment"]
        B2 --> B3["Store state, action, reward"]
        B3 --> B4["Continue until episode ends"]
    end
    
    B --- B1
```

Sources: [Week4/PolicyGradient.ipynb:14-20]()

### Variance Reduction with Baseline

A key enhancement in the implementation is the use of a baseline to reduce the variance of gradient estimates. This is achieved by subtracting a baseline value (typically the mean of historical returns) from the episode returns.

```mermaid
flowchart LR
    subgraph "Standard REINFORCE"
        A1["Calculate gradients using raw returns"]
    end
    
    subgraph "REINFORCE with Baseline"
        B1["Maintain historical returns"] --> B2["Calculate baseline (mean of returns)"]
        B2 --> B3["Subtract baseline from episode returns"]
        B3 --> B4["Calculate gradients using adjusted returns"]
    end
    
    A1 --> |"High variance"| C["Policy Update"]
    B4 --> |"Reduced variance"| C
```

Sources: [Week4/PolicyGradient.ipynb:167-171]()

## Implementation Details

The implementation in this repository consists of several key components:

### Policy Network

A simple neural network is used to represent the policy. It takes the state as input and outputs action probabilities.

```mermaid
flowchart LR
    I["Input Layer (state dimension)"] --> H["Hidden Layer (64 units)"]
    H --> O["Output Layer (action dimension)"]
    
    subgraph "PG_nn"
        I
        H
        O
    end
```

The policy network (`PG_nn`) is implemented as a simple MLP with one hidden layer:

- Input: State observation (observation space dimension)
- Hidden layer: 64 units with ReLU activation
- Output: Action logits (number of possible actions)

Sources: [Week4/PolicyGradient.ipynb:58-72]()

### Discounted Rewards Calculation

A critical component is the calculation of discounted rewards, which is done backwards through the episode:

```mermaid
flowchart TD
    A["Start with zero accumulated reward"] --> B["Loop backward through episode"]
    B --> C{"Is this a terminal state?"}
    C -->|"Yes"| D["Reset accumulated reward to 0"]
    C -->|"No"| E["Continue with current accumulated reward"]
    D --> F["Add current reward to accumulated"]
    E --> F
    F --> G["Store accumulated reward for this timestep"]
    G --> B
```

Sources: [Week4/PolicyGradient.ipynb:80-93]()

### Training Loop

The main training process follows these steps:

1. Collect experience using the current policy
2. When an episode terminates:
   - Calculate discounted rewards
   - Update the baseline with new rewards
   - Subtract baseline mean from rewards to reduce variance
   - Calculate loss using log probabilities of taken actions and adjusted rewards
   - Add entropy regularization to encourage exploration
   - Update policy network parameters through backpropagation

Sources: [Week4/PolicyGradient.ipynb:144-206]()

## System Components

```mermaid
classDiagram
    class PG_nn {
        +forward(x)
        -mlp
    }
    
    class Memory {
        +obs
        +action
        +new_obs
        +reward
        +done
    }
    
    class TrainingProcess {
        +collect_experience()
        +calculate_discounted_rewards()
        +update_policy()
        +maintain_baseline()
    }
    
    TrainingProcess --> PG_nn: uses
    TrainingProcess --> Memory: stores experiences as
```

Sources: [Week4/PolicyGradient.ipynb:58-72](), [Week4/PolicyGradient.ipynb:102]()

## Algorithm Implementation Walkthrough

The REINFORCE implementation in this repository follows these specific steps:

1. **Environment and Network Setup**:
   - Initialize the CartPole environment
   - Create a policy neural network
   - Initialize Adam optimizer
   - Set up TensorboardX for logging

2. **Experience Collection**:
   - Sample action from current policy
   - Execute action in environment
   - Store observation, action, reward, and done flag
   - Continue until episode ends

3. **Policy Update**:
   - At the end of each episode:
     - Calculate discounted rewards
     - Update baseline with new rewards
     - Subtract baseline mean to reduce variance
     - Calculate action log probabilities
     - Compute policy loss and entropy regularization
     - Update policy parameters via gradient descent

4. **Monitoring**:
   - Log loss and reward to TensorboardX
   - Track statistics for visualization

Sources: [Week4/PolicyGradient.ipynb:124-206]()

## Mathematical Formulation

The policy gradient used in REINFORCE is:

$$\nabla_\theta J(\theta) = E_{\pi_\theta}[\nabla_\theta \log \pi_\theta(a|s) \cdot R_t]$$

In the code, this translates to:
- `game_act_log_softmax_t`: The log probabilities of taken actions
- `disc_rewards_t`: The discounted rewards (with baseline subtraction)
- `loss = -torch.mean(disc_rewards_t * game_act_log_softmax_t)`: The negative policy gradient (for minimization)

An additional entropy term is added to encourage exploration:
- `l_entropy = ENTROPY_BETA * torch.mean(torch.sum(F.softmax(acts, dim=1) * F.log_softmax(acts, dim=1), dim=1))`

Sources: [Week4/PolicyGradient.ipynb:182-186]()

## Practical Considerations and Extensions

Several practical considerations enhance the basic REINFORCE algorithm in this implementation:

1. **Baseline Subtraction**: Uses a running mean of historical returns to reduce variance
2. **Entropy Regularization**: Encourages exploration by adding an entropy bonus
3. **Adam Optimizer**: Uses adaptive learning rates for more stable training
4. **TensorboardX Integration**: Provides visualization of training progress

Despite these enhancements, REINFORCE still has limitations compared to more advanced methods like A2C and PPO, primarily due to its high sample inefficiency and sensitivity to hyperparameters.

Sources: [Week4/PolicyGradient.ipynb:167-171](), [Week4/PolicyGradient.ipynb:182-186]()

## Hyperparameters

The implementation uses the following key hyperparameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| GAMMA | 0.99 | Discount factor for future rewards |
| LEARNING_RATE | 0.002 | Learning rate for Adam optimizer |
| ENTROPY_BETA | 0.01 | Coefficient for entropy regularization |

Sources: [Week4/PolicyGradient.ipynb:104-106]()

## Performance

The implementation shows learning progress on the CartPole environment, with reward increasing over time as the policy improves. The notebook includes a reward curve visualization showing this improvement.

Sources: [Week4/PolicyGradient.ipynb:212-214]()

---

