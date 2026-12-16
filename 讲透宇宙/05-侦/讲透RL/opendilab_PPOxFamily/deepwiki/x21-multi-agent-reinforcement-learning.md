<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/PPOxFamily · extra page Multi-Agent Reinforcement Learning · fetched 2026-12-07 -->

# Multi-Agent Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter6_marl/chapter6_application_demo.py](chapter6_marl/chapter6_application_demo.py)
- [chapter6_marl/chapter6_lecture.pdf](chapter6_marl/chapter6_lecture.pdf)
- [chapter6_marl/independentpg.py](chapter6_marl/independentpg.py)
- [chapter6_marl/independentpg_zh.py](chapter6_marl/independentpg_zh.py)
- [chapter6_marl/mapg.py](chapter6_marl/mapg.py)
- [chapter6_marl/mapg_zh.py](chapter6_marl/mapg_zh.py)
- [chapter6_marl/mappo.py](chapter6_marl/mappo.py)
- [chapter6_marl/marl_network.py](chapter6_marl/marl_network.py)
- [chapter6_marl/marl_network_zh.py](chapter6_marl/marl_network_zh.py)

</details>



## Purpose and Scope

This document describes the Multi-Agent Reinforcement Learning (MARL) implementations in the PPOxFamily repository. It covers network architectures for multi-agent systems, key algorithms including Independent Policy Gradient (IPG), Multi-Agent Policy Gradient (MAPG), and Multi-Agent Proximal Policy Optimization (MAPPO), and explains the centralized training with decentralized execution (CTDE) paradigm. For more advanced policy optimization techniques applicable to both single and multi-agent settings, see [PPO Optimization Tricks](#8).

## Overview of Multi-Agent Reinforcement Learning

Multi-Agent Reinforcement Learning extends traditional RL to environments with multiple learning agents interacting simultaneously. This introduces new challenges including:

- Coordination between agents
- Increased state and action spaces
- Non-stationarity (from each agent's perspective, other learning agents make the environment dynamic)
- Credit assignment (determining each agent's contribution to team success)

The implementations in PPOxFamily focus primarily on cooperative MARL scenarios, where agents work together toward common goals.

```mermaid
flowchart TD
    subgraph "Multi-Agent RL in PPOxFamily"
        A["Single-Agent RL"] --> B["Multi-Agent RL"]
        B --> C1["Independent Learning"]
        B --> C2["Centralized Training<br>Decentralized Execution (CTDE)"]
        
        C1 --> D1["Independent Policy<br>Gradient (IPG)"]
        C1 --> D2["Independent<br>Actor-Critic"]
        
        C2 --> E1["Multi-Agent Policy<br>Gradient (MAPG)"]
        C2 --> E2["Multi-Agent PPO<br>(MAPPO)"]
        
        style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    end
```

Sources: [chapter6_marl/independentpg.py](), [chapter6_marl/mapg.py](), [chapter6_marl/mappo.py]()

## Network Architectures for Multi-Agent RL

The PPOxFamily implements three main types of network architectures for multi-agent reinforcement learning.

### Base Actor-Critic Network

The fundamental building block is the `ActorCriticNetwork` class, which serves as the foundation for all multi-agent networks:

```mermaid
classDiagram
    class ActorCriticNetwork {
        +encoder: Sequential
        +policy_head: Linear
        +value_head: Linear
        +forward(local_obs): ttorch.Tensor
    }
    
    note for ActorCriticNetwork "Basic network that maps\nobservations to action probabilities\nand state values"
```

Sources: [chapter6_marl/marl_network.py:16-58]()

### Multi-Agent Network Architectures

Three distinct multi-agent architectures are implemented:

```mermaid
classDiagram
    class SharedActorCriticNetwork {
        +agent_num: int
        +actor_critic_network: ActorCriticNetwork
        +forward(local_obs): ttorch.Tensor
    }
    
    class IndependentActorCriticNetwork {
        +agent_num: int
        +actor_critic_networks: ModuleList
        +forward(local_obs): ttorch.Tensor
    }
    
    class CTDEActorCriticNetwork {
        +agent_num: int
        +local_encoder: Sequential
        +global_encoder: Sequential
        +policy_head: Linear
        +value_head: Linear
        +forward(local_obs, global_obs): ttorch.Tensor
    }
    
    note for SharedActorCriticNetwork "All agents share\nsame network parameters"
    note for IndependentActorCriticNetwork "Each agent has its own\nindependent network"
    note for CTDEActorCriticNetwork "Centralized Training\nDecentralized Execution"
```

Sources: [chapter6_marl/marl_network.py:62-166]()

#### 1. Shared Actor-Critic Network

In this architecture, all agents share the same network parameters. This promotes parameter efficiency and allows for parallel processing of all agents' observations.

```python
# Network forward call processes all agents in parallel
return self.actor_critic_network(local_obs)
```

Sources: [chapter6_marl/marl_network.py:62-85]()

#### 2. Independent Actor-Critic Network

Each agent has its own separate network with independent parameters, allowing for more specialized behaviors:

```python
# Process each agent's observations sequentially with its own network
return ttorch.cat([net(local_obs[:, i:i + 1]) for i, net in enumerate(self.actor_critic_networks)], dim=1)
```

Sources: [chapter6_marl/marl_network.py:89-114]()

#### 3. CTDE Actor-Critic Network

The Centralized Training Decentralized Execution architecture combines:
- Policy network that uses only local observations (allowing for decentralized execution)
- Value network that has access to global state information (enabling better training)

```python
# Policy uses local observations, value function uses global state
policy = self.policy_head(self.local_encoder(local_obs))
value = self.value_head(self.global_encoder(global_obs))
```

Sources: [chapter6_marl/marl_network.py:118-166]()

## Data Representation in Multi-Agent Systems

MARL implementations use tensors with specific dimensions to represent multi-agent data:

| Data Type | Tensor Shape | Description |
|-----------|--------------|-------------|
| Local Observations | `(batch_size, agent_num, obs_dim)` | Each agent's local view |
| Global State | `(batch_size, global_state_dim)` | Complete environment state |
| Agent-specific Global State | `(batch_size, agent_num, state_dim)` | Customized global view per agent |
| Actions | `(batch_size, agent_num)` or `(batch_size, agent_num, action_dim)` | Actions for discrete or continuous spaces |
| Rewards | `(batch_size, agent_num)` | Each agent's rewards |
| Values | `(batch_size, agent_num, 1)` or `(batch_size, 1)` | State values (per-agent or global) |

Sources: [chapter6_marl/marl_network.py:170-245](), [chapter6_marl/independentpg.py:16-69](), [chapter6_marl/mapg.py:16-69]()

## Multi-Agent RL Algorithms

### Independent Policy Gradient (IPG)

The simplest MARL approach where each agent learns independently using its own observations and rewards.

```mermaid
flowchart TD
    subgraph "Independent Policy Gradient"
        A["Local Observations"] --> B["Independent or Shared<br>Actor-Critic Networks"]
        B --> C["Policy Outputs"]
        B --> D["Value Estimates"]
        C --> E["Policy Loss"]
        D --> F["Value Loss"]
        G["Rewards"] --> H["Return Calculation"]
        H --> E
        H --> F
        E --> I["Total Loss"]
        F --> I
        I --> J["Optimizer Update"]
    end
```

Sources: [chapter6_marl/independentpg.py]()

Key implementation details:
- Each agent operates independently with either shared or independent network parameters
- Return is calculated as discounted cumulative reward
- Policy and value losses are computed separately
- Total loss combines policy loss, value loss, and entropy bonus

```python
# Calculate return from rewards
return_ = torch.zeros_like(reward)
for i in reversed(range(batch_size)):
    return_[i] = reward[i] + (discount_factor * return_[i + 1] if i + 1 < batch_size else 0)

# Calculate losses
total_loss = loss.policy_loss + value_weight * value_loss - entropy_weight * loss.entropy_loss
```

Sources: [chapter6_marl/independentpg.py:47-127]()

### Multi-Agent Policy Gradient (MAPG)

MAPG uses the Centralized Training Decentralized Execution (CTDE) approach:

```mermaid
flowchart TD
    subgraph "Multi-Agent Policy Gradient (CTDE)"
        A["Local Observations"] --> B["Policy Network<br>(Actor)"]
        C["Global State"] --> D["Value Network<br>(Critic)"]
        B --> E["Policy Outputs"]
        D --> F["Value Estimates"]
        E --> G["Policy Loss"]
        F --> H["Value Loss"]
        I["Rewards"] --> J["Return Calculation"]
        J --> G
        J --> H
        G --> K["Total Loss"]
        H --> K
        K --> L["Optimizer Update"]
    end
```

Sources: [chapter6_marl/mapg.py]()

Key implementation details:
- Policy networks use only local observations (can be deployed independently)
- Value network uses global state (better learning during training)
- For shared global state, the target value is the sum of all agents' returns

```python
# For shared global state, target is the sum of returns
value_loss = torch.nn.functional.mse_loss(value, return_.sum(dim=-1, keepdim=True))
```

Sources: [chapter6_marl/mapg.py:117-120]()

### Multi-Agent PPO (MAPPO)

MAPPO extends PPO to the multi-agent setting, applying the CTDE paradigm with PPO's policy optimization:

```mermaid
flowchart TD
    subgraph "Multi-Agent PPO (MAPPO)"
        A["Local Observations"] --> B["Policy Network<br>(Current)"]
        C["Agent-specific<br>Global State"] --> D["Value Network<br>(Current)"]
        B --> E["Current Policy<br>Outputs"]
        D --> F["Current Value<br>Estimates"]
        G["Old Policy<br>Outputs"] --> H["Advantage<br>Calculation<br>(GAE)"]
        I["Old Value<br>Estimates"] --> H
        J["Rewards"] --> H
        K["Return Calculation"] --> L["Value Loss"]
        F --> L
        E --> M["PPO Policy Loss<br>(Clipped Objective)"]
        G --> M
        H --> M
        M --> N["Total Loss"]
        L --> N
        N --> O["Optimizer Update"]
    end
```

Sources: [chapter6_marl/mappo.py]()

Key implementation details:
- Uses Generalized Advantage Estimation (GAE)
- Implements PPO's clipped surrogate objective
- Combines policy loss, value loss, and entropy bonus

```python
# Use GAE to calculate advantage
with torch.no_grad():
    traj_flag = done
    gae_data = (value, value_old, reward, done, traj_flag)
    adv = gae(gae_data, discount_factor, 0.95)

# Prepare data for PPO policy loss calculation
data = ppo_policy_data(output.logit, logit_old, action, adv, None)
# Calculate PPO policy loss with clipping
loss, info = ppo_policy_error(data)
```

Sources: [chapter6_marl/mappo.py:66-76]()

## Training Process in Multi-Agent RL

The general training process for all MARL algorithms in PPOxFamily follows this pattern:

```mermaid
flowchart LR
    A["Define Network<br>Architecture"] --> B["Generate/Collect<br>Training Data"]
    B --> C["Forward Pass<br>Through Network"]
    C --> D["Calculate<br>Loss Functions"]
    D --> E["Backpropagate<br>& Update Parameters"]
    E --> B
```

Sources: [chapter6_marl/independentpg.py:16-138](), [chapter6_marl/mapg.py:16-135](), [chapter6_marl/mappo.py:15-93]()

### Data Flow During Training

```mermaid
sequenceDiagram
    participant E as Environment
    participant A as Agents
    participant N as Network
    participant O as Optimizer
    
    E->>A: Observations
    A->>N: Forward Pass
    N->>A: Actions
    A->>E: Execute Actions
    E->>A: Rewards & Next Observations
    A->>N: Calculate Losses
    N->>O: Gradient Update
```

Sources: [chapter6_marl/independentpg.py:16-138](), [chapter6_marl/mapg.py:16-135](), [chapter6_marl/mappo.py:15-93]()

## Comparison of MARL Approaches

The table below summarizes the key differences between the implemented MARL algorithms:

| Algorithm | Network Architecture | Information Access | Loss Calculation | Advantages | Disadvantages |
|-----------|---------------------|-------------------|-----------------|------------|---------------|
| Independent PG | Shared or Independent | Local only | Standard PG | Simple, easy to implement | Limited coordination |
| Independent AC | Shared or Independent | Local only | Actor-Critic | Better sample efficiency | Limited coordination |
| MAPG | CTDE | Local for policy, global for value | Actor-Critic | Better coordination | Requires global state |
| MAPPO | CTDE | Local for policy, global for value | PPO with clipping | Stable training, better coordination | More complex, requires global state |

Sources: [chapter6_marl/independentpg.py](), [chapter6_marl/mapg.py](), [chapter6_marl/mappo.py]()

## Implementation Example

Here's a simplified flow of the MAPPO implementation:

```mermaid
flowchart TD
    subgraph "MAPPO Implementation"
        A["`**Define Network**
        CTDEActorCriticNetwork`"] --> B["`**Generate Data**
        Local/Global States
        Actions/Rewards`"]
        B --> C["`**Forward Pass**
        model(local_state, global_state)`"]
        C --> D["`**Calculate Advantage**
        gae(gae_data, discount_factor, 0.95)`"]
        D --> E["`**Calculate Losses**
        ppo_policy_error(data)
        mse_loss(value, return_)`"]
        E --> F["`**Update Network**
        optimizer.zero_grad()
        total_loss.backward()
        optimizer.step()`"]
    end
```

Sources: [chapter6_marl/mappo.py:15-93]()

## Conclusion

The Multi-Agent Reinforcement Learning implementations in PPOxFamily provide a flexible framework for developing cooperative multi-agent systems. The repository supports various network architectures and algorithms, from simple independent learning approaches to more sophisticated centralized training with decentralized execution methods. These implementations can be adapted for a wide range of multi-agent applications, providing both educational value and practical utility.

---

