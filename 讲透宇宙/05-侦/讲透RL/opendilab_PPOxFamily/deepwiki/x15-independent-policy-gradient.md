<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/PPOxFamily · extra page Independent Policy Gradient · fetched 2026-12-07 -->

# Independent Policy Gradient

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter6_marl/independentpg.py](chapter6_marl/independentpg.py)
- [chapter6_marl/independentpg_zh.py](chapter6_marl/independentpg_zh.py)
- [chapter6_marl/mapg.py](chapter6_marl/mapg.py)
- [chapter6_marl/mapg_zh.py](chapter6_marl/mapg_zh.py)
- [chapter6_marl/mappo.py](chapter6_marl/mappo.py)
- [chapter6_marl/marl_network.py](chapter6_marl/marl_network.py)
- [chapter6_marl/marl_network_zh.py](chapter6_marl/marl_network_zh.py)

</details>



## Introduction

Independent Policy Gradient (IPG) is the most basic approach to multi-agent reinforcement learning (MARL), where each agent learns its own policy independently of other agents. In this approach, each agent treats other agents as part of the environment and learns to maximize its own rewards without explicit coordination mechanisms.

For more advanced multi-agent algorithms that utilize centralized training, see [MAPPO Implementation](#7.2).

Sources: [chapter6_marl/independentpg.py:1-9](), [chapter6_marl/independentpg_zh.py:1-9]()

## Algorithm Overview

Independent Policy Gradient extends the single-agent policy gradient algorithm to multi-agent settings by simply running multiple copies of the algorithm, one for each agent. Each agent observes its local state, takes actions based on its policy, and updates its policy based on the rewards it receives, without directly considering the actions or states of other agents.

```mermaid
graph TD
    subgraph "Agent 1"
        A1["Local Observation"] --> P1["Policy Network"]
        P1 --> Act1["Action"]
        Act1 --> E["Environment"]
        E --> R1["Reward"]
        R1 --> U1["Policy Update"]
        U1 --> P1
    end
    subgraph "Agent 2"
        A2["Local Observation"] --> P2["Policy Network"]
        P2 --> Act2["Action"]
        Act2 --> E
        E --> R2["Reward"]
        R2 --> U2["Policy Update"]
        U2 --> P2
    end
    subgraph "Agent N"
        A3["Local Observation"] --> P3["Policy Network"]
        P3 --> Act3["Action"]
        Act3 --> E
        E --> R3["Reward"]
        R3 --> U3["Policy Update"]
        U3 --> P3
    end
    
    style E fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [chapter6_marl/independentpg.py:10-22](), [chapter6_marl/independentpg_zh.py:10-22]()

## Network Architectures

Independent Policy Gradient can utilize two types of network architectures:

1. **Shared Parameters Network**: All agents share the same network parameters, making the approach more parameter-efficient but potentially limiting the diversity of agent behaviors.

2. **Independent Parameters Network**: Each agent has its own separate network with distinct parameters, allowing for more diverse behaviors but requiring more parameters.

```mermaid
graph TD
    subgraph "Shared Parameters Network"
        SO["Local Observations"] --> SN["Single Shared Network"]
        SN --> SP["Agent Policies"]
        SN --> SV["Agent Values"]
    end
    
    subgraph "Independent Parameters Network"
        IO["Local Observations"] --> Split["Split by Agent"]
        Split --> N1["Network for Agent 1"]
        Split --> N2["Network for Agent 2"]
        Split --> N3["Network for Agent N"]
        N1 --> Cat["Concatenate Results"]
        N2 --> Cat
        N3 --> Cat
        Cat --> IP["Agent Policies"]
        Cat --> IV["Agent Values"]
    end
```

Sources: [chapter6_marl/marl_network.py:62-114](), [chapter6_marl/marl_network_zh.py:62-114]()

### Shared Actor-Critic Network

The `SharedActorCriticNetwork` implements a policy network architecture where all agents share the same parameters:

```mermaid
classDiagram
    class SharedActorCriticNetwork {
        agent_num: int
        actor_critic_network: ActorCriticNetwork
        forward(local_obs): ttorch.Tensor
    }
    
    class ActorCriticNetwork {
        encoder: nn.Sequential
        policy_head: nn.Linear
        value_head: nn.Linear
        forward(local_obs): ttorch.Tensor
    }
    
    SharedActorCriticNetwork --> ActorCriticNetwork
```

The shared network is beneficial when:
- Agents have similar roles or capabilities
- Data efficiency is important
- The number of agents is large

Sources: [chapter6_marl/marl_network.py:62-85](), [chapter6_marl/marl_network_zh.py:62-85]()

### Independent Actor-Critic Network

The `IndependentActorCriticNetwork` implements a policy network architecture where each agent has its own parameters:

```mermaid
classDiagram
    class IndependentActorCriticNetwork {
        agent_num: int
        actor_critic_networks: nn.ModuleList
        forward(local_obs): ttorch.Tensor
    }
    
    class ActorCriticNetwork {
        encoder: nn.Sequential
        policy_head: nn.Linear
        value_head: nn.Linear
        forward(local_obs): ttorch.Tensor
    }
    
    IndependentActorCriticNetwork --> ActorCriticNetwork : contains multiple
```

The independent network is beneficial when:
- Agents have different roles or capabilities
- Learning diverse behaviors is important
- The number of agents is small to moderate

Sources: [chapter6_marl/marl_network.py:89-114](), [chapter6_marl/marl_network_zh.py:89-114]()

## Implementation Details

### Data Structures

The IPG algorithm operates on the following data structures:

| Data | Shape | Description |
|------|-------|-------------|
| `local_state` | `(batch_size, agent_num, local_state_dim)` | Local observations for each agent |
| `action` | `(batch_size, agent_num)` | Actions taken by each agent |
| `reward` | `(batch_size, agent_num)` | Rewards received by each agent |
| `return_` | `(batch_size, agent_num)` | Cumulative discounted rewards |
| `logit` | `(batch_size, agent_num, action_dim)` | Action logits from the policy network |
| `value` | `(batch_size, agent_num, 1)` | State values from the value network |

Sources: [chapter6_marl/independentpg.py:42-52](), [chapter6_marl/independentpg_zh.py:42-52]()

### Independent Policy Gradient Training

The `independentpg_training_operator` function implements the basic policy gradient algorithm for multi-agent settings:

1. Define hyperparameters (batch size, agent number, state dimensions, etc.)
2. Initialize the network and optimizer
3. Prepare training data (local states, actions, rewards)
4. Calculate returns (discounted cumulative rewards)
5. Forward pass through the network to get logits
6. Calculate policy gradient loss
7. Apply entropy bonus for exploration
8. Backward pass and optimizer step

```mermaid
sequenceDiagram
    participant M as Model
    participant O as Optimizer
    participant D as Data
    
    D->>M: local_state
    M->>D: output (logits)
    D->>D: Calculate returns
    D->>D: Prepare pg_data
    D->>D: Calculate policy_loss
    D->>D: Calculate entropy_loss
    D->>D: total_loss = policy_loss - entropy_weight * entropy_loss
    D->>O: zero_grad()
    D->>M: total_loss.backward()
    O->>M: step()
```

Sources: [chapter6_marl/independentpg.py:16-69](), [chapter6_marl/independentpg_zh.py:16-66]()

### Independent Actor-Critic Training

The `independentac_training_operator` function extends the basic policy gradient with a value function (critic):

1. Define hyperparameters (including value loss weight)
2. Initialize the network and optimizer
3. Prepare training data
4. Calculate returns
5. Forward pass to get logits and values
6. Calculate policy gradient loss using detached values
7. Calculate value loss (MSE between predicted values and returns)
8. Apply entropy bonus
9. Combine losses and update the network

The key differences from basic policy gradient are:
- Uses a value function to estimate returns
- Includes a value loss component in the total loss
- Detaches values when calculating policy loss to prevent gradient flow

```mermaid
sequenceDiagram
    participant M as Model
    participant O as Optimizer
    participant D as Data
    
    D->>M: local_state
    M->>D: output (logits, values)
    D->>D: Calculate returns
    D->>D: Prepare pg_data with detached values
    D->>D: Calculate policy_loss
    D->>D: Calculate value_loss (MSE)
    D->>D: Calculate entropy_loss
    D->>D: total_loss = policy_loss + value_weight * value_loss - entropy_weight * entropy_loss
    D->>O: zero_grad()
    D->>M: total_loss.backward()
    O->>M: step()
```

Sources: [chapter6_marl/independentpg.py:73-133](), [chapter6_marl/independentpg_zh.py:70-126]()

## Comparison with Other MARL Approaches

Independent Policy Gradient differs from more advanced MARL approaches like MAPG and MAPPO in how agents access and use information:

```mermaid
graph TD
    subgraph "Independent Policy Gradient"
        IL["Local Observation"] --> IP["Policy Network"]
        IL --> IV["Value Network"]
    end
    
    subgraph "Centralized Training Decentralized Execution (CTDE)"
        CL["Local Observation"] --> CP["Policy Network"]
        CG["Global State"] --> CV["Value Network"]
    end
    
    subgraph "Fully Centralized"
        FG["Global State"] --> FP["Policy Network"]
        FG --> FV["Value Network"]
    end
```

### Key Differences:

| Approach | Information Access | Training | Execution | Pros | Cons |
|----------|-------------------|----------|-----------|------|------|
| Independent PG | Local only | Decentralized | Decentralized | Simple, scalable | No coordination |
| CTDE (MAPPO) | Local for actor, global for critic | Centralized | Decentralized | Better coordination, still executable | More complex |
| Fully Centralized | Global for both | Centralized | Centralized | Optimal coordination | Not executable in decentralized settings |

Sources: [chapter6_marl/independentpg.py:1-9](), [chapter6_marl/mapg.py:1-9](), [chapter6_marl/mappo.py:1-5]()

## Practical Considerations

When using Independent Policy Gradient, consider the following:

### Advantages:
- **Simplicity**: Easiest MARL algorithm to implement
- **Scalability**: Scales well with the number of agents
- **Decentralized Execution**: Naturally supports decentralized execution

### Limitations:
- **Non-stationarity**: Each agent's environment becomes non-stationary as other agents learn
- **Coordination**: Limited ability for agents to coordinate
- **Local Optimum**: May converge to suboptimal joint policies

### When to Use:
- Environments with weak agent interactions
- When agent coordination is not critical
- As a baseline before implementing more complex MARL algorithms

Sources: [chapter6_marl/independentpg.py:1-9](), [chapter6_marl/mapg.py:1-9]()

## Code Example

To implement Independent Policy Gradient, you need:

1. A multi-agent environment that provides local observations and rewards for each agent
2. Either a shared or independent actor-critic network
3. The training operators (`independentpg_training_operator` or `independentac_training_operator`)

The core of the implementation is in [chapter6_marl/independentpg.py:16-133]() and relies on network architectures from [chapter6_marl/marl_network.py:62-114]().

---

