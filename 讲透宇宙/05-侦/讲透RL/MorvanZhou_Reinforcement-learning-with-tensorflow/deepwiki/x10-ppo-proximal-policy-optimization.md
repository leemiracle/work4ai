<!-- source: DeepWiki mcp.deepwiki.com · repo MorvanZhou/Reinforcement-learning-with-tensorflow · extra page PPO: Proximal Policy Optimization · fetched 2026-11-13 -->

# PPO: Proximal Policy Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/12_Proximal_Policy_Optimization/simply_PPO.py](contents/12_Proximal_Policy_Optimization/simply_PPO.py)

</details>



## Purpose and Scope

This page documents the Proximal Policy Optimization (PPO) implementation in the repository. PPO is an advanced policy gradient method that balances the tradeoff between sample efficiency and implementation simplicity. This implementation focuses on the single-thread version of PPO using the clipped surrogate objective function. For the distributed version of PPO, see [Distributed PPO](#2.3.6).

## Algorithm Overview

Proximal Policy Optimization is a policy gradient method introduced by OpenAI that improves upon Trust Region Policy Optimization (TRPO) by using a clipped surrogate objective function. PPO aims to prevent too large policy updates while being computationally simpler than TRPO.

```mermaid
flowchart TD
    subgraph "PPO Algorithm Flow"
        A["Collect experience using\ncurrent policy π"] --> B["Calculate advantages"]
        B --> C["Compute surrogate objective\nwith clipping"]
        C --> D["Update policy (Actor) and\nvalue function (Critic)"]
        D --> A
    end
```

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:35-123]()

### Key Features

- **Actor-Critic Architecture**: Uses separate networks for policy (actor) and value function (critic)
- **Clipped Surrogate Objective**: Limits policy updates to prevent instability
- **KL Divergence Penalty Option**: Alternative approach with adaptive penalty coefficient 
- **Sample Efficiency**: More efficient than standard policy gradient methods

## Implementation Details

The implementation in this repository uses TensorFlow to create the neural networks for both the actor and critic components.

```mermaid
flowchart LR
    subgraph "PPO Architecture"
        S["State Input"] --> AC["Actor Network\n(Policy π)"]
        S --> CR["Critic Network\n(Value Function V)"]
        AC --> P["Normal Distribution\n(μ, σ)"]
        P --> A["Action Sampling"]
        CR --> V["State Value"]
        
        subgraph "Training"
            AD["Advantage\nCalculation"]
            SO["Surrogate\nObjective"]
            CL["Clipping\nConstraint"]
        end
    end
```

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:41-74]()

### PPO Class Structure

The PPO implementation is contained in a single class `PPO` that handles both the actor and critic networks:

| Component | Description |
|-----------|-------------|
| **Actor Network** | Creates a policy distribution (Normal) with mean and standard deviation |
| **Critic Network** | Estimates the value function of states |
| **Surrogate Loss** | Implements the clipped objective function |
| **Action Sampling** | Selects actions according to the current policy |
| **Advantage Calculation** | Computes advantage estimates for policy updates |

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:35-123]()

### Actor Network

The actor network outputs a normal distribution parametrized by mean (μ) and standard deviation (σ):

```mermaid
flowchart LR
    subgraph "Actor Network"
        I["Input Layer\n(State)"] --> H["Hidden Layer\n100 units, ReLU"]
        H --> M["Mean Layer\n(tanh activation × 2)"]
        H --> S["Std Dev Layer\n(softplus activation)"]
        M --> D["Normal\nDistribution"]
        S --> D
    end
```

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:106-113]()

### Critic Network

The critic network estimates the value function:

```mermaid
flowchart LR
    subgraph "Critic Network"
        I["Input Layer\n(State)"] --> H["Hidden Layer\n100 units, ReLU"]
        H --> V["Value Output\n(Linear activation)"]
    end
```

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:42-48]()

## Clipped Surrogate Objective

PPO's key innovation is the clipped surrogate objective, which prevents too large policy updates:

```mermaid
flowchart TD
    subgraph "Clipped Surrogate Objective"
        R["Policy Ratio\nπ_new(a|s) / π_old(a|s)"] --> SR["Surrogate\nObjective: ratio × advantage"]
        R --> CR["Clipped Ratio\nclip(ratio, 1-ε, 1+ε) × advantage"]
        SR --> M["Minimum of\nSurrogate and Clipped"]
        CR --> M
        M --> L["Final Loss\n-mean(minimum)"]
    end
```

In the implementation, the clipping parameter ε is set to 0.2, which is the recommended value from the original PPO paper.

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:70-73]()

## Training Process

The training process involves collecting experience, calculating advantages, and updating both the actor and critic networks:

```mermaid
flowchart TD
    subgraph "PPO Training Loop"
        I["Initialize Environment"] --> C["Collect Experience\nwith Current Policy"]
        C --> B["Compute Discounted\nRewards"]
        B --> A["Calculate Advantages"]
        A --> UP["Update Policy\nMultiple Steps"]
        UP --> UV["Update Value Function\nMultiple Steps"]
        UV --> C
    end
```

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:128-160]()

### Key Implementation Details

1. **Policy Update**:
   - For the clipping method, the policy is updated for `A_UPDATE_STEPS` (10) iterations
   - For the KL penalty method, updates are stopped early if KL divergence exceeds 4× the target

2. **Value Function Update**:
   - The critic is updated for `C_UPDATE_STEPS` (10) iterations
   - Uses mean squared error loss against discounted rewards

3. **Advantage Calculation**:
   - Uses Generalized Advantage Estimation (GAE)
   - Discounts rewards from the end of each batch

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:82-104](), [contents/12_Proximal_Policy_Optimization/simply_PPO.py:143-153]()

## Configuration Parameters

The implementation has several configurable parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `EP_MAX` | 1000 | Maximum episodes |
| `EP_LEN` | 200 | Maximum steps per episode |
| `GAMMA` | 0.9 | Discount factor for future rewards |
| `A_LR` | 0.0001 | Actor learning rate |
| `C_LR` | 0.0002 | Critic learning rate |
| `BATCH` | 32 | Batch size for updates |
| `A_UPDATE_STEPS` | 10 | Number of actor update iterations |
| `C_UPDATE_STEPS` | 10 | Number of critic update iterations |
| `METHOD` | clip, ε=0.2 | Objective method (clip or KL penalty) |

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:20-32]()

## Example Usage

The implementation includes a complete example using the Pendulum-v0 environment from OpenAI Gym:

1. The environment state has 3 dimensions and the action space is 1-dimensional
2. Actions are clipped to the range [-2, 2]
3. Rewards are normalized to improve training stability
4. Performance is tracked using a moving average of episode rewards

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:124-163]()

## Implementation Notes

1. **Two Optimization Methods**:
   - The code supports both clipped surrogate objective and KL penalty methods
   - The clipped method is selected by default as it performs better

2. **Advantage Normalization**:
   - The code includes a commented line for advantage normalization
   - This can sometimes improve training stability but is not used by default

3. **Numerical Stability**:
   - A small epsilon (1e-5) is added to the denominator when calculating the policy ratio
   - KL divergence penalty has a clipping mechanism to prevent explosion

Sources: [contents/12_Proximal_Policy_Optimization/simply_PPO.py:29-32](), [contents/12_Proximal_Policy_Optimization/simply_PPO.py:63](), [contents/12_Proximal_Policy_Optimization/simply_PPO.py:99]()

## Relations to Other Algorithms

PPO builds upon previous policy gradient methods and offers several advantages:

- Compared to vanilla Policy Gradient (see [Policy-Based Methods](#2.3)), PPO is more sample-efficient
- Compared to TRPO, PPO is simpler to implement and tune
- Compared to Actor-Critic methods (see [Actor-Critic Methods](#2.3.1)), PPO has better stability in learning
- Unlike DDPG (see [DDPG: Deep Deterministic Policy Gradient](#2.3.4)), PPO can handle both continuous and discrete action spaces

PPO represents one of the most popular and successful policy gradient algorithms in modern reinforcement learning, striking a good balance between simplicity, performance, and stability.

---

