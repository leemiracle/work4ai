<!-- source: DeepWiki mcp.deepwiki.com · repo ikostrikov/pytorch-a2c-ppo-acktr-gail · page 5 Reinforcement Learning Algorithms · fetched 2026-12-07 -->

# Reinforcement Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/algo/a2c_acktr.py](a2c_ppo_acktr/algo/a2c_acktr.py)
- [a2c_ppo_acktr/algo/ppo.py](a2c_ppo_acktr/algo/ppo.py)

</details>



This page provides a technical overview of the reinforcement learning algorithms implemented in this repository: A2C (Advantage Actor-Critic), ACKTR (Actor Critic using Kronecker-Factored Trust Region), and PPO (Proximal Policy Optimization). For details on how these algorithms are used with imitation learning, see [GAIL - Generative Adversarial Imitation Learning](#6).

## Algorithm Overview

The repository implements three reinforcement learning algorithms, each with distinct optimization strategies while sharing a common interface and actor-critic architecture:

```mermaid
graph TD
    subgraph "RL Algorithms"
        A["Actor-Critic Policy Model"]
        
        subgraph "A2C/ACKTR"
            A2C["A2C_ACKTR class"]
            KFAC["KFACOptimizer"]
            RMSprop["RMSprop Optimizer"]
            A2C --> |"uses if acktr=True"| KFAC
            A2C --> |"uses if acktr=False"| RMSprop
        end
        
        subgraph "PPO"
            PPO["PPO class"]
            Adam["Adam Optimizer"]
            PPO --> Adam
        end
        
        A --> A2C
        A --> PPO
    end
    
    Storage["RolloutStorage"] --> |"provides experiences"| A2C
    Storage --> |"provides experiences"| PPO
```

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py](), [a2c_ppo_acktr/algo/ppo.py]()

## Common Implementation Features

All implemented algorithms share several key elements:

| Feature | Description |
|---------|-------------|
| Actor-Critic Architecture | Each algorithm operates on a policy model that provides both action distributions and value estimates |
| Value Loss Coefficient | Controls the weight of value function optimization (`value_loss_coef`) |
| Entropy Coefficient | Controls the weight of entropy regularization to encourage exploration (`entropy_coef`) |
| Gradient Clipping | Prevents extreme gradient values (`max_grad_norm`) |
| Update Interface | Common `update(rollouts)` method that processes collected experiences and returns loss metrics |

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py:8-32](), [a2c_ppo_acktr/algo/ppo.py:7-32]()

## A2C and ACKTR Algorithm

### Implementation Details

The A2C and ACKTR algorithms are implemented in a single class that can operate in either mode based on the `acktr` parameter:

```mermaid
flowchart TD
    A["A2C_ACKTR.update()"] --> B["Evaluate collected actions\nfrom rollouts"]
    B --> C["Calculate advantages\n(returns - values)"]
    C --> D["Compute losses:\n- value_loss = advantages^2\n- action_loss = -(advantages * log_probs)\n- entropy = distribution entropy"]
    
    D --> E{"Is ACKTR enabled?"}
    
    E -->|"Yes"| F["Compute Fisher information\nfor natural gradient\n(every Ts steps)"]
    F --> G["Accumulate KFAC statistics"]
    
    E -->|"No"| H["Standard gradient computation"]
    
    G & H --> I["Backpropagate combined loss:\nvalue_loss_coef * value_loss +\naction_loss -\nentropy_coef * entropy"]
    
    I --> J{"Is ACKTR enabled?"}
    J -->|"No"| K["Clip gradients"]
    J -->|"Yes"| L["Skip gradient clipping"]
    
    K & L --> M["Optimizer step"]
    M --> N["Return loss values"]
```

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py:33-80]()

Key components of the A2C/ACKTR implementation:

1. **Initialization**:
   - Takes an actor-critic model and hyperparameters
   - Sets up either KFACOptimizer (for ACKTR) or RMSprop (for A2C)

2. **Update Method**:
   - Processes collected experiences from rollouts
   - Computes advantages as the difference between returns and values
   - For ACKTR, periodically computes Fisher information for natural gradient updates
   - Applies the selected optimization algorithm (RMSprop or KFAC)

### ACKTR-Specific Elements

When operating in ACKTR mode (`acktr=True`), the algorithm:

1. Uses the KFACOptimizer which approximates the Fisher Information Matrix
2. Periodically computes Fisher information [a2c_ppo_acktr/algo/a2c_acktr.py:53-68]()
3. Skips explicit gradient clipping (handled differently by KFAC)

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py:27-31](), [a2c_ppo_acktr/algo/a2c_acktr.py:53-68]()

## PPO Algorithm

### Implementation Details

PPO implements a more sample-efficient policy optimization approach using clipped surrogate objectives:

```mermaid
flowchart TD
    A["PPO.update()"] --> B["Compute & normalize advantages"]
    B --> C["For each epoch (ppo_epoch)"]
    C --> D["Generate mini-batches"]
    D --> E["For each mini-batch"]
    
    E --> F["Evaluate actions to get\nnew values & log probabilities"]
    F --> G["Compute policy ratio\nratio = exp(new_log_prob - old_log_prob)"]
    G --> H["Compute clipped surrogate objective\nsurr1 = ratio * advantage\nsurr2 = clipped_ratio * advantage\naction_loss = -min(surr1, surr2)"]
    
    F --> I["Compute value loss\n(optionally with clipping)"]
    
    H & I --> J["Combine losses and backpropagate"]
    J --> K["Clip gradients"]
    K --> L["Optimizer step"]
    
    L --> M{"More mini-batches?"}
    M -->|"Yes"| E
    M -->|"No"| N{"More epochs?"}
    N -->|"Yes"| C
    N -->|"No"| O["Return average losses"]
```

Sources: [a2c_ppo_acktr/algo/ppo.py:34-96]()

Key components of the PPO implementation:

1. **Initialization**:
   - Takes an actor-critic model and hyperparameters including:
     - `clip_param`: Limits the policy ratio change
     - `ppo_epoch`: Number of optimization passes over the same data
     - `num_mini_batch`: Number of data splits for mini-batch processing
   - Sets up Adam optimizer

2. **Update Method**:
   - Normalizes advantages for more stable learning
   - Performs multiple optimization epochs on the same batch of collected experiences
   - Implements the clipped surrogate objective to prevent too large policy updates
   - Optionally uses a clipped value function loss

### PPO-Specific Elements

The key distinguishing features of PPO include:

1. **Clipped Surrogate Objective**: Prevents excessive policy updates by clipping the probability ratio between old and new policies [a2c_ppo_acktr/algo/ppo.py:61-66]()
2. **Multiple Optimization Epochs**: Performs multiple passes over the same data for better sample efficiency
3. **Mini-Batch Processing**: Splits collected experiences into mini-batches
4. **Advantage Normalization**: Standardizes advantages for more stable training [a2c_ppo_acktr/algo/ppo.py:35-37]()

Sources: [a2c_ppo_acktr/algo/ppo.py]()

## Algorithm Comparison

The following table highlights the key differences between the implemented algorithms:

| Feature | A2C | ACKTR | PPO |
|---------|-----|-------|-----|
| **Optimization Method** | First-order (RMSprop) | Second-order (KFAC) | First-order (Adam) |
| **Update Style** | Single pass | Single pass | Multiple epochs |
| **Update Target** | Policy gradient | Natural policy gradient | Clipped policy gradient |
| **Sample Efficiency** | Lower | Medium | Higher |
| **Computational Cost** | Low | High | Medium |
| **Stability** | Medium | High | Very High |
| **Implementation Complexity** | Low | High | Medium |

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py](), [a2c_ppo_acktr/algo/ppo.py]()

## Integration with Training Loop

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Environment as "Environment"
    participant Actor_Critic as "Actor-Critic Model"
    participant Storage as "RolloutStorage"
    participant Algorithm as "RL Algorithm"
    
    Main->>Actor_Critic: Initialize
    Main->>Algorithm: Initialize with Actor-Critic
    Main->>Storage: Initialize
    
    loop Training Loop
        loop num_steps
            Main->>Actor_Critic: Get action(obs)
            Actor_Critic-->>Main: action, value, log_prob
            Main->>Environment: Step(action)
            Environment-->>Main: next_obs, reward, done, info
            Main->>Storage: Insert experience
        end
        
        Main->>Actor_Critic: Get final value(last_obs)
        Main->>Storage: Compute returns with final value
        Main->>Algorithm: update(rollouts)
        Algorithm->>Actor_Critic: Update parameters
        Main->>Storage: Reset after update
    end
```

The algorithm is selected and initialized in the main script based on command-line arguments:

1. If `--algo ppo` is specified, the PPO algorithm is used
2. If `--algo a2c` is specified, the A2C algorithm is used
3. If `--algo acktr` is specified, the ACKTR algorithm is used (A2C with `acktr=True`)

All algorithms implement the same `update()` method interface, making them interchangeable within the training loop.

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py](), [a2c_ppo_acktr/algo/ppo.py]()

## Interrelationships with Other Components

The reinforcement learning algorithms connect with several other key system components:

1. **Actor-Critic Policy Model**: All algorithms operate on the same policy model architecture (see [Policy Models](#4))
2. **RolloutStorage**: Provides collected experiences for algorithm updates (see [Experience Collection](#2.2))
3. **Environment System**: The source of observations and rewards (see [Environment System](#3))
4. **GAIL**: Can be optionally integrated for imitation learning (see [GAIL](#6))

The modular design enables easy experimentation with different algorithms while keeping other components consistent.

---

