<!-- source: DeepWiki mcp.deepwiki.com · repo rlcode/reinforcement-learning · extra page A3C for CartPole · fetched 2026-12-07 -->

# A3C for CartPole

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [3-atari/1-breakout/breakout_a3c.py](3-atari/1-breakout/breakout_a3c.py)
- [3-atari/1-breakout/play_a3c_model.py](3-atari/1-breakout/play_a3c_model.py)
- [3-atari/1-breakout/play_dqn_model.py](3-atari/1-breakout/play_dqn_model.py)
- [3-atari/2-pong/pong_a3c.py](3-atari/2-pong/pong_a3c.py)
- [4-gym/1-mountaincar/mountaincar_dqn.py](4-gym/1-mountaincar/mountaincar_dqn.py)
- [4-gym/1-mountaincar/save_model/MountainCar_DQN.h5](4-gym/1-mountaincar/save_model/MountainCar_DQN.h5)

</details>



## Purpose and Scope

This document provides a detailed explanation of the Asynchronous Advantage Actor-Critic (A3C) algorithm implementation for the CartPole environment. It covers the architecture, key components, and implementation details of A3C as applied to the CartPole problem. For information about the standard Actor-Critic method without asynchronous updates, see [Actor-Critic for CartPole](#5.4).

## Introduction to A3C

A3C is an advanced reinforcement learning algorithm that extends the Actor-Critic architecture by introducing parallel, asynchronous training across multiple agents. Developed by researchers at DeepMind, A3C provides more efficient training by allowing multiple worker agents to interact with their own copies of the environment simultaneously, sharing their experiences with a global network.

### Key Characteristics

- **Asynchronous**: Multiple worker agents train in parallel, updating a shared global network
- **Advantage**: Uses advantage function (A) to reduce variance in policy gradients
- **Actor-Critic**: Combines value-based and policy-based learning approaches

Sources: [3-atari/1-breakout/breakout_a3c.py:15-24]()

## A3C Architecture

The A3C implementation consists of a global agent that maintains the shared neural network parameters and multiple worker agents running in separate threads that interact with their own environment instances.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "Global Network"
        GA["Global Agent"] --> GAN["Global Actor Network"]
        GA --> GCN["Global Critic Network"]
    end
    
    subgraph "Worker Threads"
        W1["Worker 1"] --> E1["Environment 1"]
        W2["Worker 2"] --> E2["Environment 2"]
        W3["Worker 3"] --> E3["Environment 3"]
        Wn["Worker n"] --> En["Environment n"]
    end
    
    E1 --> W1
    E2 --> W2
    E3 --> W3
    En --> Wn
    
    W1 --> |"Gradients"|GA
    W2 --> |"Gradients"|GA
    W3 --> |"Gradients"|GA
    Wn --> |"Gradients"|GA
    
    GA --> |"Updated Parameters"|W1
    GA --> |"Updated Parameters"|W2
    GA --> |"Updated Parameters"|W3
    GA --> |"Updated Parameters"|Wn
```

Sources: [3-atari/1-breakout/breakout_a3c.py:25-51](), [3-atari/1-breakout/breakout_a3c.py:151-167]()

## Network Architecture

For CartPole, the A3C implementation uses two neural networks:

1. **Actor Network**: Outputs action probabilities (policy)
2. **Critic Network**: Estimates the value function

Unlike the convolutional networks used for Atari games, the CartPole implementation uses simpler dense neural networks due to the lower-dimensional state space.

### Neural Network Structure

```mermaid
graph LR
    subgraph "Actor Network"
        I1["Input Layer (4)"] --> H1["Hidden Layer (128 units)"]
        H1 --> H2["Hidden Layer (64 units)"]
        H2 --> O1["Output Layer (2 units)\n(Softmax)"]
    end
    
    subgraph "Critic Network"
        I2["Input Layer (4)"] --> H3["Hidden Layer (128 units)"]
        H3 --> H4["Hidden Layer (64 units)"]
        H4 --> O2["Output Layer (1 unit)\n(Linear)"]
    end

    CP["CartPole State\n(4 dimensions)"] --> I1
    CP --> I2
    O1 --> A["Action Selection"]
    O2 --> V["State Value Estimate"]
```

Sources: [3-atari/1-breakout/breakout_a3c.py:67-88](), [3-atari/1-breakout/breakout_a3c.py:298-319]()

## Implementation Components

### Global Agent

The global agent maintains the shared neural networks and provides methods for:

1. Building the actor and critic networks
2. Defining loss functions and optimizers
3. Handling model saving and loading
4. Initializing training by spawning worker threads

#### Global Agent Architecture

```mermaid
classDiagram
    class A3CAgent {
        +actor
        +critic
        +discount_factor
        +actor_lr
        +critic_lr
        +threads
        +optimizer
        +build_model()
        +actor_optimizer()
        +critic_optimizer()
        +train()
        +save_model()
        +load_model()
    }
    
    class Actor {
        +Input state
        +Dense layers
        +Softmax output
        +Predict action probabilities
    }
    
    class Critic {
        +Input state
        +Dense layers
        +Linear output
        +Predict state value
    }
    
    A3CAgent --> Actor: maintains
    A3CAgent --> Critic: maintains
```

Sources: [3-atari/1-breakout/breakout_a3c.py:25-148]()

### Worker Agent

Worker agents run in separate threads and are responsible for:

1. Interacting with their own instance of the environment
2. Collecting experiences (states, actions, rewards)
3. Computing advantages and discounted rewards
4. Applying gradients to update the global model asynchronously

#### Worker Agent Flow

```mermaid
flowchart TD
    A["Initialize Worker Agent"] --> B["Copy Global Network Parameters"]
    B --> C["Reset Environment"]
    C --> D["Select Action from Local Policy"]
    D --> E["Execute Action in Environment"]
    E --> F["Observe Reward and Next State"]
    F --> G["Store Experience"]
    G --> H{{"t >= t_max or\nEpisode Done?"}}
    H -- "No" --> D
    H -- "Yes" --> I["Calculate Advantages and\nDiscounted Rewards"]
    I --> J["Update Global Networks with\nComputed Gradients"]
    J --> K["Copy Updated Parameters\nto Local Networks"]
    K --> L{{"Episode Done?"}}
    L -- "No" --> D
    L -- "Yes" --> C
```

Sources: [3-atari/1-breakout/breakout_a3c.py:151-266]()

## Key Learning Mechanisms

### Advantage Calculation

The advantage function helps reduce variance in policy gradient updates by comparing the actual returns with the estimated value:

A(s,a) = R - V(s)

Where:
- A(s,a) is the advantage of taking action a in state s
- R is the discounted sum of rewards
- V(s) is the estimated value of state s from the critic network

```mermaid
graph LR
    R["Discounted Rewards"] --> A["Advantage Calculation\nA = R - V(s)"]
    V["Value Estimates\nfrom Critic"] --> A
    A --> PU["Policy Update"]
    A --> VU["Value Update"]
```

Sources: [3-atari/1-breakout/breakout_a3c.py:269-277](), [3-atari/1-breakout/breakout_a3c.py:292-295]()

### Loss Functions

The A3C implementation uses two loss functions:

1. **Actor Loss**: Encourages actions that lead to higher advantages
   - Includes an entropy term to encourage exploration

2. **Critic Loss**: Mean squared error between predicted values and discounted returns

```mermaid
graph TD
    subgraph "Actor Loss"
        P["Policy Output"] --> LP["log(π(a|s))"]
        LP --> WA["Weighted by Advantage"]
        WA --> NL["Negative Log Probability"]
        E["Entropy Term"] --> AL["Actor Loss = -log(π(a|s)) * A + β * H(π)"]
        NL --> AL
    end
    
    subgraph "Critic Loss"
        V["Predicted Value"] --> D["Difference"]
        R["Discounted Return"] --> D
        D --> SQ["Squared Error"]
        SQ --> MSE["MSE Loss = (R - V)²"]
    end
```

Sources: [3-atari/1-breakout/breakout_a3c.py:90-124]()

## Asynchronous Updates

One of the key innovations in A3C is the asynchronous update mechanism. Each worker collects experiences for a fixed number of steps (t_max) or until an episode ends, then computes gradients and applies them to the global network.

### Update Process

```mermaid
sequenceDiagram
    participant W as Worker
    participant G as Global Agent
    participant E as Environment
    
    W->>W: Initialize local networks
    W->>G: Copy parameters from global networks
    loop Episode
        W->>E: Take action based on local policy
        E->>W: Return next state, reward, done
        W->>W: Store (state, action, reward)
        alt t >= t_max or episode done
            W->>W: Compute discounted rewards
            W->>W: Calculate advantages
            W->>G: Update global networks with gradients
            G->>W: Copy updated parameters to local networks
        end
    end
```

Sources: [3-atari/1-breakout/breakout_a3c.py:245-248](), [3-atari/1-breakout/breakout_a3c.py:280-296](), [3-atari/1-breakout/breakout_a3c.py:321-323]()

## Memory Management

Unlike DQN which uses a replay buffer, A3C workers temporarily store experiences until an update is performed. This approach is more memory-efficient and allows for on-policy learning.

### Experience Collection

```mermaid
graph LR
    subgraph "Worker Memory"
        S["States Array"] 
        A["Actions Array"]
        R["Rewards Array"]
    end
    
    ENV["Environment"] -- "state_t" --> S
    ENV -- "reward_t" --> R
    POL["Local Policy"] -- "action_t" --> A
    
    S -- "Clear after update" --> U["Global Update"]
    A -- "Clear after update" --> U
    R -- "Clear after update" --> U
```

Sources: [3-atari/1-breakout/breakout_a3c.py:163-164](), [3-atari/1-breakout/breakout_a3c.py:296](), [3-atari/1-breakout/breakout_a3c.py:331-338]()

## CartPole Specifics

For the CartPole environment:

1. **State Space**: 4 dimensions (cart position, cart velocity, pole angle, pole velocity)
2. **Action Space**: 2 actions (push left or push right)
3. **Reward**: +1 for each timestep the pole remains upright
4. **Episode Termination**: When pole angle exceeds ±12°, cart moves out of bounds, or 500 timesteps completed

The A3C implementation for CartPole would adapt the network architecture and hyperparameters to this specific environment.

## Comparison with Other Approaches

| Algorithm | Parallel | Uses Advantage | Policy Updates | Value Updates | Sample Efficiency |
|-----------|----------|----------------|----------------|---------------|-------------------|
| DQN       | No       | No             | Implicit       | Yes           | Medium            |
| REINFORCE | No       | No             | Yes            | No            | Low               |
| Actor-Critic | No    | Yes            | Yes            | Yes           | Medium            |
| A3C       | Yes      | Yes            | Yes            | Yes           | High              |

## Conclusion

The A3C implementation for CartPole represents an advanced reinforcement learning approach that combines the strengths of actor-critic methods with parallel training. By leveraging multiple workers that interact with their own environment instances, A3C achieves faster learning and better stability compared to single-thread methods. The advantage function helps reduce variance in policy updates, while the asynchronous nature of the updates helps avoid the correlation between samples that can impair learning in other methods.

---

