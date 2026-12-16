<!-- source: DeepWiki mcp.deepwiki.com · repo andri27-ts/Reinforcement-Learning · extra page Advantage Actor-Critic (A2C) · fetched 2026-12-07 -->

# Advantage Actor-Critic (A2C)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Week4/A2C.ipynb](Week4/A2C.ipynb)
- [Week4/imgs/Advantage_actor_critic.png](Week4/imgs/Advantage_actor_critic.png)
- [Week4/imgs/actions_plot_a2c.png](Week4/imgs/actions_plot_a2c.png)
- [Week4/imgs/loss_plot_a2c.png](Week4/imgs/loss_plot_a2c.png)

</details>



This page documents the Advantage Actor-Critic (A2C) implementation in the repository, which is a policy gradient method that combines policy-based and value-based approaches to reinforcement learning. The implementation applies A2C to the CartPole environment, using a shared neural network for both policy (actor) and value function (critic) estimation.

A2C is an enhancement over the REINFORCE algorithm covered in [REINFORCE](#2.3.1), adding a critic component to reduce variance in training.

## Algorithm Overview

Advantage Actor-Critic builds upon vanilla policy gradient methods by incorporating a value function approximator (critic) to estimate the advantage function. This helps reduce variance in policy updates while maintaining the ability to learn stochastic policies.

```mermaid
graph TD
    subgraph "A2C Algorithm Structure"
        direction TB
        input["State Input"] --> actor["Actor Network"]
        input --> critic["Critic Network"]
        actor --> action["Action Distribution"]
        critic --> value["State Value V(s)"]
        action --> env["Environment"]
        env --> reward["Reward"]
        env --> next["Next State"]
        reward --> advantage["Advantage Calculation\nA(s,a) = R - V(s)"]
        value --> advantage
        advantage --> actor_update["Actor Update"]
        reward --> critic_update["Critic Update"]
        value --> critic_update
    end
```

Sources: [Week4/A2C.ipynb:14-40]()

Key characteristics of A2C:

- **Synchronous Updates**: Unlike A3C (Asynchronous Advantage Actor-Critic), A2C runs multiple environments in parallel but updates the network synchronously
- **Advantage Function**: Uses the difference between actual returns and the value estimate as the advantage
- **Shared Network**: Often uses a network with shared layers for both policy and value estimation

## Neural Network Architecture

The implementation uses a shared neural network architecture with two heads - one for policy estimation (actor) and one for value function estimation (critic).

```mermaid
classDiagram
    class A2C_nn {
        +lp: Sequential
        +policy: Linear
        +value: Linear
        +__init__(input_shape, n_actions)
        +forward(x) → policy_output, value_output
    }
    
    class nn.Module {
        +__init__()
        +forward()
    }
    
    A2C_nn --|> nn.Module
```

Sources: [Week4/A2C.ipynb:69-87]()

The neural network implementation:

- Takes state as input (CartPole has 4-dimensional state)
- Processes it through a shared layer (64 neurons with ReLU activation)
- Splits into two heads:
  - Policy head: outputs action logits
  - Value head: outputs state value estimate

## Loss Function Components

The A2C loss function consists of three components:

| Component | Formula | Purpose |
|-----------|---------|---------|
| Policy Loss | `-log(π(a\|s)) * advantage` | Updates policy to favor actions with high advantage |
| Value Loss | `MSE(V(s), discounted_reward)` | Improves value function estimation |
| Entropy Loss | `-β * entropy(π)` | Encourages exploration by maintaining policy entropy |

The total loss is calculated as:
```
loss = policy_loss + value_loss - entropy_loss
```

Sources: [Week4/A2C.ipynb:100-139]()

## Environment Management

The implementation uses a custom environment wrapper that manages multiple parallel environments and handles advantage calculation.

```mermaid
classDiagram
    class Env {
        +game_rew: float
        +last_game_rew: float
        +env: gym.Env
        +obs: ndarray
        +n_steps: int
        +action_n: int
        +observation_n: int
        +gamma: float
        +__init__(env_name, n_steps, gamma)
        +step(agent) → memories
        +discounted_rewards(memories) → updated_memories
    }
```

Sources: [Week4/A2C.ipynb:148-225]()

Key functions of the `Env` class:
- `step()`: Executes the agent in the environment for n steps, collecting experiences
- `discounted_rewards()`: Computes discounted rewards backward through time

## Training Process

The training process coordinates multiple environments, experience collection, and network updates.

```mermaid
graph TD
    subgraph "A2C Training Flow"
        init["Initialize A2C_nn and Environments"] --> loop["Training Loop"]
        loop --> collect["Collect Experiences from All Environments"]
        collect --> calculate["Calculate Loss\n(Policy + Value + Entropy)"]
        calculate --> update["Update Network Parameters"]
        update --> loop
    end
```

Sources: [Week4/A2C.ipynb:243-295]()

Training algorithm steps:
1. Initialize the actor-critic network and create multiple environment instances
2. For each iteration:
   - Collect experiences from all environments
   - Calculate the combined loss using policy, value, and entropy components
   - Update the network using backpropagation and gradient clipping
   - Log performance metrics

## Hyperparameters

The implementation uses the following key hyperparameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| GAMMA | 0.95 | Discount factor for future rewards |
| LEARNING_RATE | 0.003 | Learning rate for Adam optimizer |
| ENTROPY_BETA | 0.01 | Coefficient for entropy regularization |
| N_ENVS | 40 | Number of parallel environments |
| CLIP_GRAD | 0.1 | Maximum gradient norm for clipping |
| MAX_ITER | 100000 | Maximum training iterations |

Sources: [Week4/A2C.ipynb:234-252]()

## Known Issues and Potential Improvements

The current implementation has several documented issues:

1. **Unstable Learning**: The reward plot shows unstable behavior during training
2. **Rapid Loss Decrease**: The loss decreases quickly but doesn't correlate with improved performance
3. **Policy Collapse**: The model sometimes converges to always selecting the same action

```mermaid
graph TD
    subgraph "Issues and Improvements"
        issues["Identified Issues"] --> unstable["Unstable Learning"]
        issues --> rapid["Rapidly Decreasing Loss"]
        issues --> collapse["Policy Collapse"]
        
        improvements["Potential Improvements"] --> separate["Separate Networks\nfor Actor and Critic"]
        improvements --> tuning["Hyperparameter Tuning"]
        improvements --> advantage["Better Advantage\nNormalization"]
    end
```

Sources: [Week4/A2C.ipynb:302-328]()

The notebook suggests using separate neural networks for actor and critic as a potential improvement.

## Implementation Details

Here's a summary of the key implementation components:

1. **Neural Network (`A2C_nn` class)**:
   - Shared feature extraction layer (64 neurons)
   - Policy head for action probabilities
   - Value head for state value estimation

2. **Environment Management (`Env` class)**:
   - Handles multiple environment instances
   - Collects experiences and calculates discounted rewards

3. **Loss Calculation (`calculate_loss` function)**:
   - Policy gradient loss
   - Value function loss
   - Entropy loss for exploration

4. **Training Loop**:
   - Collects experiences from multiple environments
   - Calculates loss components and updates network
   - Monitors and logs performance metrics

Sources: [Week4/A2C.ipynb:69-295]()

---

