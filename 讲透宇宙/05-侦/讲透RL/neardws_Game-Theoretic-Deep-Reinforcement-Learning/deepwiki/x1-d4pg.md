<!-- source: DeepWiki mcp.deepwiki.com · repo neardws/Game-Theoretic-Deep-Reinforcement-Learning · extra page D4PG · fetched 2026-12-07 -->

# D4PG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/MAD4PG/agent.py](Agents/MAD4PG/agent.py)
- [Experiment/run_d4pg.py](Experiment/run_d4pg.py)

</details>



## Introduction

The Distributed Distributional Deep Deterministic Policy Gradient (D4PG) algorithm is a single-agent reinforcement learning algorithm implemented in this repository for task offloading and resource allocation optimization in NOMA-based vehicular edge computing networks. D4PG extends the DDPG algorithm with distributional value functions and other enhancements to improve learning efficiency and stability. For information about multi-agent variants, see [MAD4PG](#3.1.1).

## Algorithm Overview

D4PG is an actor-critic algorithm that extends DDPG with several key improvements:

1. **Distributional Critics**: Instead of estimating a single Q-value, it models a distribution over Q-values
2. **N-step Returns**: Uses multi-step returns for improved credit assignment
3. **Multiple Distributed Parallel Actors**: Employs parallel data collection for improved sample efficiency
4. **Prioritized Experience Replay**: Prioritizes important transitions for more efficient learning

```mermaid
flowchart TD
    subgraph "D4PG Architecture"
        actor["Actor Network"]
        critic["Critic Network (Distributional)"]
        observation["Observation Network"]
        target_actor["Target Actor Network"]
        target_critic["Target Critic Network"]
        replay["Replay Buffer"]
        env["Environment"]
    end

    env -->|"observations"| observation
    observation -->|"processed observations"| actor
    actor -->|"actions"| env
    env -->|"rewards, next observations"| replay
    replay -->|"batches"| critic
    replay -->|"batches"| target_critic
    actor --> critic
    target_actor --> target_critic

    subgraph "Periodic Updates"
        critic -->|"soft update"| target_critic
        actor -->|"soft update"| target_actor
    end
```

Sources: [Agents/MAD4PG/agent.py:15-262]()

## Implementation Components

The D4PG implementation consists of several key components:

### D4PGConfig

Configuration dataclass that specifies hyperparameters for the D4PG agent:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `discount` | Discount factor for future rewards | 0.99 |
| `batch_size` | Number of samples per training batch | 256 |
| `target_update_period` | Steps between target network updates | 100 |
| `n_step` | Number of steps for n-step returns | 5 |
| `sigma` | Standard deviation for exploration noise | 0.3 |
| `min_replay_size` | Minimum transitions before learning starts | 1000 |
| `max_replay_size` | Maximum replay buffer capacity | 1000000 |

Sources: [Agents/MAD4PG/agent.py:43-62]()

### D4PGNetworks

Structure containing the three key neural networks used by D4PG:

```mermaid
classDiagram
    class D4PGNetworks {
        policy_network: snt.Module
        critic_network: snt.Module
        observation_network: snt.Module
        init(environment_spec)
        make_policy(environment_spec, sigma)
    }

    class policy_network {
        "Maps observations to actions"
    }

    class critic_network {
        "Evaluates (observation, action) pairs"
    }

    class observation_network {
        "Processes raw observations"
    }

    D4PGNetworks *-- policy_network
    D4PGNetworks *-- critic_network
    D4PGNetworks *-- observation_network
```

Sources: [Agents/MAD4PG/agent.py:64-122]()

### D4PGBuilder

Component factory that creates and connects the individual parts of the D4PG agent:
- Creates replay tables for storing transitions
- Creates dataset iterators for sampling training data
- Builds actors for interacting with the environment
- Builds learners for updating network parameters

Sources: [Agents/MAD4PG/agent.py:125-259]()

### D4PG Agent

The main agent class that orchestrates all components:

```mermaid
flowchart TD
    subgraph "D4PG Agent"
        builder["D4PGBuilder"]
        agent["D4PG Agent"]
        replay["Replay Server/Client"]
        actor["Actor"]
        learner["Learner"]
        networks["D4PGNetworks"]
    end

    agent -->|"initializes"| builder
    builder -->|"creates"| replay
    builder -->|"creates"| actor
    builder -->|"creates"| learner
    
    networks -->|"used by"| actor
    networks -->|"used by"| learner
    
    replay -->|"provides data to"| learner
    actor -->|"adds data to"| replay
```

Sources: [Agents/MAD4PG/agent.py:262-419]()

## Usage Example

The D4PG agent is instantiated and run as follows:

```python
# Create environment specification
spec = make_environment_spec(environment)

# Create actor and critic networks
networks = make_default_networks(spec.actions)

# Create D4PG agent
agent = D4PG(
    environment_spec=spec,
    networks=networks,
    batch_size=256,
    prefetch_size=4,
    min_replay_size=1000,
    max_replay_size=1000000,
    samples_per_insert=8.0,
    n_step=1,
    sigma=0.3,
    discount=0.996,
    target_update_period=100,
)

# Run training loop
loop = EnvironmentLoop(environment, agent)
loop.run(4100)
```

Sources: [Experiment/run_d4pg.py:45-65]()

## Detailed Learning Process

The D4PG learning process follows these steps:

1. The actor collects experience from environment interactions
2. Transitions are stored in a replay buffer
3. The learner samples batches from the replay buffer
4. The critic is updated to minimize distributional value prediction error
5. The actor is updated to maximize the critic's estimated Q-values
6. Target networks are periodically updated to stabilize learning

```mermaid
sequenceDiagram
    participant Environment
    participant Actor
    participant ReplayBuffer
    participant Learner
    participant Networks
    participant TargetNetworks

    loop Training Loop
        Actor->>Environment: Take action
        Environment->>Actor: Receive observation, reward
        Actor->>ReplayBuffer: Add transition
        
        alt Update Condition Met
            ReplayBuffer->>Learner: Sample batch
            Learner->>Networks: Update critic (minimize TD error)
            Learner->>Networks: Update actor (maximize Q-value)
            
            alt Target Update Period
                Networks->>TargetNetworks: Soft update target networks
            end
        end
    end
```

Sources: [Agents/MAD4PG/agent.py:262-419]()

## Agent Initialization Process

When creating a D4PG agent, the following initialization steps occur:

1. Create online networks (policy, critic, observation)
2. Create target networks as copies of online networks
3. Initialize networks with environment specifications
4. Create replay tables and server for storing transitions
5. Create actor for collecting experience
6. Create dataset iterator for sampling from replay buffer
7. Create learner for updating networks
8. Initialize agent with actor, learner, and replay components

Sources: [Agents/MAD4PG/agent.py:271-419]()

## Relationship to Other Algorithms

D4PG serves as the foundation for the multi-agent variant MAD4PG and builds upon the DDPG algorithm. The key differences from DDPG include:

| Feature | DDPG | D4PG |
|---------|------|------|
| Value Function | Scalar Q-value | Distribution over Q-values |
| Returns | Single-step | N-step returns |
| Experience Collection | Single actor | Multiple distributed actors |
| Replay Mechanism | Uniform sampling | Can use prioritized replay |

Sources: [Agents/MAD4PG/agent.py:262-269]()

---

