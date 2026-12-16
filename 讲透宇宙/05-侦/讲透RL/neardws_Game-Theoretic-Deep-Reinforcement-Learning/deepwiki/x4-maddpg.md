<!-- source: DeepWiki mcp.deepwiki.com · repo neardws/Game-Theoretic-Deep-Reinforcement-Learning · extra page MADDPG · fetched 2026-12-07 -->

# MADDPG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/MAD5PG/__init__.py](Agents/MAD5PG/__init__.py)
- [Agents/MAD5PG/actors.py](Agents/MAD5PG/actors.py)
- [Agents/MAD5PG/gradient.py](Agents/MAD5PG/gradient.py)
- [Agents/MADRL/__init__.py](Agents/MADRL/__init__.py)
- [Agents/MADRL/actors.py](Agents/MADRL/actors.py)
- [Experiment/experiment.py](Experiment/experiment.py)

</details>



Multi-Agent Deep Deterministic Policy Gradient (MADDPG) is a multi-agent reinforcement learning algorithm implemented in this repository for joint task offloading and resource optimization in NOMA-based vehicular edge computing networks. MADDPG extends the single-agent DDPG algorithm (for information about DDPG, see [DDPG](#3.2.2)) to multi-agent settings through a centralized training with decentralized execution paradigm.

## Overview

MADDPG is specifically designed to handle the coordination challenges in environments with multiple agents. In the context of vehicular networks, each edge server acts as an independent agent making decisions about task scheduling and resource allocation, while considering the actions of other edge servers.

The key benefits of MADDPG in vehicular edge computing networks include:

- Ability to learn cooperative behavior among edge servers
- Handling continuous action spaces for precise resource allocation
- Maintaining decentralized execution during deployment
- Managing partial observability in dynamic vehicular networks

## Architecture

MADDPG employs a specialized architecture to handle multi-agent learning challenges:

```mermaid
graph TD
    subgraph "MADDPG System"
        subgraph "Agent Components"
            PNs["Policy Networks (Actors)"]
            QNs["Q-Networks (Critics)"]
            TPNs["Target Policy Networks"]
            TQNs["Target Q-Networks"]
        end
        
        subgraph "Training Infrastructure"
            RB["Replay Buffer"]
            L["Learner"]
        end
        
        subgraph "Execution"
            A["FeedForwardActor"]
        end
    end
    
    PNs -->|"Provides policies for"| A
    QNs -->|"Updates"| PNs
    RB -->|"Provides experiences to"| L
    L -->|"Updates"| QNs
    L -->|"Updates"| PNs
    QNs -->|"Soft updates"| TQNs
    PNs -->|"Soft updates"| TPNs
```

Sources: [Agents/MADRL/actors.py](), [Experiment/experiment.py]()

### Key Components

1. **Policy Networks (Actors)**: Each edge server has its own policy network that maps observations to actions.
2. **Q-Networks (Critics)**: Each agent has a critic network that evaluates the quality of actions taken by all agents.
3. **Target Networks**: Separate networks used for stability during training.
4. **Replay Buffer**: Stores experiences for batch training.
5. **FeedForwardActor**: Implements the execution logic for the policy networks.

## Implementation Details

The MADDPG implementation in this codebase centers around several key files:

### Actor Implementation

The core of the execution logic is the `FeedForwardActor` class in the MADRL module:

```mermaid
classDiagram
    class FeedForwardActor {
        +__init__(policy_networks, edge_number, edge_action_size, adder, variable_client)
        +_policy(observations) : types.NestedTensor
        +select_action(observation) : types.NestedArray
        +observe_first(timestep)
        +observe(action, next_timestep)
        +update(wait)
    }
```

The actor processes observations from each edge server and selects actions based on the policy networks. Each edge server has its own policy network, allowing for decentralized execution.

Sources: [Agents/MADRL/actors.py:18-98]()

### Execution Flow

The execution flow during training follows this pattern:

```mermaid
sequenceDiagram
    participant Experiment as experiment.py
    participant MADDPGRunner as run_maddpg.py
    participant Environment as vehicularNetworkEnv
    participant Actor as FeedForwardActor
    participant Learner as MADDPGLearner
    
    Experiment->>MADDPGRunner: Call main()
    MADDPGRunner->>Environment: Create environment
    MADDPGRunner->>Actor: Initialize actors with policy networks
    MADDPGRunner->>Learner: Initialize learner
    
    loop For each episode
        Environment->>Actor: Provide observations
        Actor->>Actor: Process observations for each edge
        Actor->>Environment: Return actions
        Environment->>Environment: Compute rewards & next states
        Environment->>Actor: Provide rewards & next observations
        Actor->>Learner: Store experiences in replay buffer
        
        loop Update step
            Learner->>Learner: Sample batch from replay buffer
            Learner->>Learner: Update critics using TD learning
            Learner->>Learner: Update actors using policy gradient
            Learner->>Learner: Update target networks
        end
    end
```

Sources: [Experiment/experiment.py:20-27]()

## Technical Implementation

### Actor's Policy Execution

The `_policy` method in `FeedForwardActor` handles the conversion of observations to actions:

1. Processes each edge server's observation independently
2. Adds batch dimension to each observation
3. Passes the observation through the appropriate policy network
4. Samples actions from the policy (or takes deterministic output if not a distribution)
5. Reshapes and returns the combined actions

Sources: [Agents/MADRL/actors.py:55-79]()

### Multi-Agent Coordination

MADDPG achieves coordination between agents through:

1. **Centralized Training**: During training, critics have access to observations and actions of all agents
2. **Decentralized Execution**: During execution, actors only use their own observations
3. **Shared Experience**: Experiences from all agents are stored in a shared replay buffer

## Usage

To use MADDPG in this codebase:

1. Uncomment line 23 in `Experiment/experiment.py` to select MADDPG as the algorithm
2. Run the experiment script which will call the MADDPG implementation
3. The algorithm will train edge servers to optimize task offloading and resource allocation

```python
# From experiment.py
# app.run(run_ddpg.main)
# app.run(run_d4pg.main)
app.run(run_maddpg.main)  # This line should be uncommented to use MADDPG
# app.run(run_mad4pg.main)
# app.run(run_optres_local.main)
# app.run(run_optres_edge.main)
# app.run(run_ra.main)
```

Sources: [Experiment/experiment.py:20-27]()

## Comparison with Other Algorithms

| Algorithm | Type | Key Characteristics | Best Use Case |
|-----------|------|---------------------|--------------|
| MADDPG | Multi-Agent | Centralized training with decentralized execution | Cooperative multi-agent settings with continuous actions |
| MAD4PG | Multi-Agent | Distributional critics for better uncertainty modeling | Complex environments with high variance in rewards |
| DDPG | Single-Agent | Original deterministic policy gradient algorithm | Single controller scenarios |
| D4PG | Single-Agent | Distributional critic with n-step returns | Improved single-agent performance |
| OptRes | Baseline | Optimization-based resource allocation | Benchmark comparison |
| RA | Baseline | Reinforcement aggregation | Simple coordination scenarios |

## Integration with Environment

The MADDPG algorithm integrates with the vehicular network environment as follows:

```mermaid
graph TD
    subgraph "MADDPG Components"
        actors["Edge Server Actors"]
        critics["Edge Server Critics"]
    end
    
    subgraph "Environment"
        env["vehicularNetworkEnv"]
        vehicles["Vehicle List"]
        tasks["Task List"]
        edges["Edge List"]
    end
    
    subgraph "Loop"
        eLoop["EnvironmentLoop"]
    end
    
    env -->|"Edge & Vehicle States"| actors
    actors -->|"Task Offloading & Resource Allocation"| env
    env -->|"Returns Rewards"| critics
    critics -->|"Update Policy"| actors
    
    vehicles -->|"Provide Mobility Data"| env
    tasks -->|"Provide Computation Requirements"| env
    edges -->|"Provide Resource Constraints"| env
    
    eLoop -->|"Orchestrates"| env
    eLoop -->|"Controls"| actors
```

Sources: [Experiment/experiment.py](), [Agents/MADRL/actors.py]()

## Technical Considerations

When using MADDPG in this vehicular network environment, consider the following:

1. **Observation Space**: Each edge server observes local information about nearby vehicles and tasks
2. **Action Space**: Actions include task offloading decisions and resource allocation
3. **Reward Function**: The reward is calculated based on task completion time, energy consumption, and resource utilization
4. **Scalability**: Performance may degrade with a large number of edge servers due to the complexity of the joint action space

MADDPG provides a balanced approach for multi-agent coordination in vehicular edge computing networks, offering advantages over both centralized and fully decentralized algorithms.

---

