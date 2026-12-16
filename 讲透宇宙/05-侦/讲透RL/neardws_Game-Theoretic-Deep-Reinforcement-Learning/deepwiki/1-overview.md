<!-- source: DeepWiki mcp.deepwiki.com · repo neardws/Game-Theoretic-Deep-Reinforcement-Learning · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Environment/environment.py](Environment/environment.py)
- [Experiment/experiment.py](Experiment/experiment.py)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides an introduction to the Game-Theoretic Deep Reinforcement Learning repository, which implements joint task offloading and resource optimization in NOMA-based vehicular edge computing networks. The system applies deep reinforcement learning techniques with game-theoretic principles to efficiently allocate computing resources and manage task offloading in vehicular networks.

## Purpose and Scope

The repository implements the code for the paper "Joint Task Offloading and Resource Optimization in NOMA-based Vehicular Edge Computing: A Game-Theoretic DRL Approach." It focuses on solving the complex problem of task offloading decisions and resource allocation in vehicular edge computing environments using various deep reinforcement learning approaches.

The system:
- Simulates a vehicular edge computing network with mobile vehicles, edge servers, and computational tasks
- Implements several reinforcement learning algorithms to optimize decision-making
- Provides a framework for comparing different optimization approaches
- Utilizes real-world vehicular trajectory data from the Didi GAIA Open Data Set

For detailed information about the environment implementation, see [Environment](#2). For information about the specific reinforcement learning algorithms, see [Reinforcement Learning Agents](#3).

Sources: [README.md:1-42]()

## System Architecture

The system is organized into four main layers that work together to simulate and optimize vehicular networks.

```mermaid
graph TD
    subgraph "Configuration Layer"
        config["vehicularNetworkEnvConfig"]
    end
    
    subgraph "Environment Layer"
        env["vehicularNetworkEnv"]
        dataStructs["Data Structures"]
        utilities["Utilities"]
    end
    
    subgraph "Agent Layer"
        ddpg["DDPG Agent"]
        d4pg["D4PG Agent"]
        maddpg["MADDPG Agent"]
        mad4pg["MAD4PG Agent"]
        optres["OptRes Agent"]
        ra["RA Agent"]
    end
    
    subgraph "Execution Layer"
        loop["EnvironmentLoop"]
        experiment["Experiment Orchestration"]
    end
    
    config --> env
    dataStructs --> env
    utilities --> env
    
    env --> loop
    mad4pg --> loop
    maddpg --> loop
    ddpg --> loop
    d4pg --> loop
    optres --> loop
    ra --> loop
    
    experiment --> loop
```

**System Architecture Diagram: Four-Layer Architecture**

The architecture consists of:

1. **Configuration Layer**: Defines all simulation parameters through the `vehicularNetworkEnvConfig` class
2. **Environment Layer**: Implements the vehicular network simulation with the core `vehicularNetworkEnv` class
3. **Agent Layer**: Contains various reinforcement learning agents that make decisions in the environment
4. **Execution Layer**: Orchestrates experiments and manages the interaction between agents and environment

Sources: [Environment/environment.py:15-112](), [Experiment/experiment.py:1-27]()

## Core Components

The system integrates several key components to create a comprehensive simulation and optimization framework.

```mermaid
graph LR
    subgraph "Core System Components"
        env["vehicularNetworkEnv"]
        config["vehicularNetworkEnvConfig"]
        expOrch["Experiment Orchestration"]
        envLoop["EnvironmentLoop"]
    end
    
    subgraph "Data Components"
        timeSlots["timeSlots"]
        taskList["taskList"]
        edgeList["edgeList"]
        vehicleList["vehicleList"]
    end
    
    subgraph "Algorithm Components"
        madrl["Multi-Agent DRL<br/>(MADDPG/MAD4PG)"]
        sadrl["Single-Agent DRL<br/>(DDPG/D4PG)"]
        baseline["Baseline Algorithms<br/>(OptRes/RA)"]
    end
    
    config --> env
    
    timeSlots --> env
    taskList --> env
    edgeList --> env
    vehicleList --> env
    
    env --> envLoop
    madrl --> envLoop
    sadrl --> envLoop
    baseline --> envLoop
    
    expOrch --> envLoop
```

**Core Components Diagram: Relationships between System Elements**

### Environment

The `vehicularNetworkEnv` class (defined in [Environment/environment.py:15-614]()) serves as the core of the simulation. Based on the `dm_env.Environment` interface, it simulates a vehicular network with:

- Time-slotted operation
- Vehicle mobility patterns based on real trajectories
- Task generation with varying computational requirements
- Edge servers with defined computational resources
- Wireless channel conditions and interference modeling

The environment handles state transitions, reward calculations, and provides observations to the agents.

Sources: [Environment/environment.py:15-614]()

### Reinforcement Learning Agents

The system implements several reinforcement learning agents:

| Agent Type | Algorithms | Description |
|------------|------------|-------------|
| Multi-Agent | MADDPG, MAD4PG | Agents that consider interactions between vehicles and edges |
| Single-Agent | DDPG, D4PG | Centralized approaches treating the system as a single agent |
| Baseline | OptRes, RA | Baseline algorithms for comparison |

Each agent interacts with the environment by:
1. Observing the current state (vehicle positions, task requirements, etc.)
2. Making decisions (task offloading, resource allocation)
3. Receiving rewards based on successful task completion

Sources: [Experiment/experiment.py:12-18]()

### Execution Framework

The execution framework orchestrates experiments using:

1. **Experiment Orchestration**: Scripts in the `Experiment` directory that configure and launch algorithm runs
2. **Environment Loop**: Manages the cyclical interaction between agents and environment

```mermaid
sequenceDiagram
    participant Experiment as "experiment.py"
    participant Algorithm as "run_algorithm.py"
    participant Environment as "vehicularNetworkEnv"
    participant Agent as "RL Agent"
    participant Loop as "EnvironmentLoop"
    
    Experiment->>Algorithm: Configure and initialize
    Algorithm->>Environment: Create environment
    Algorithm->>Agent: Initialize agent
    Algorithm->>Loop: Setup environment loop
    
    loop For specified episodes
        Loop->>Environment: reset()
        Environment-->>Loop: initial observation
        
        loop For each time step
            Loop->>Agent: select_action(observation)
            Agent-->>Loop: action
            Loop->>Environment: step(action)
            Environment-->>Loop: reward, next_observation
            Loop->>Agent: observe(action, next_observation, reward)
            Agent->>Agent: update policy (if appropriate)
        end
    end
    
    Loop-->>Algorithm: Return results
    Algorithm-->>Experiment: Complete execution
```

**Execution Flow Diagram: System Operation Sequence**

Sources: [Experiment/experiment.py:1-27]()

## Key Environment Components

The environment simulation is built from several components working together:

```mermaid
graph TD
    subgraph "vehicularNetworkEnv Core"
        reset["reset()"]
        step["step()"]
        reward["compute_reward_with_convex_optimization()"]
        observ["observation_spec()"]
        action["action_spec()"]
    end
    
    subgraph "Data Structures"
        time["timeSlots"]
        tasks["taskList"]
        edges["edgeList"]
        vehicles["vehicleList"]
    end
    
    subgraph "Channel Computation"
        channel["compute_channel_gain"]
        sinr["compute_SINR"]
        trate["compute_transmission_rate"]
    end
    
    step --> reward
    reset --> observ
    
    time --> reset
    tasks --> reward
    edges --> reward
    vehicles --> step
    
    channel --> reward
    sinr --> reward
    trate --> reward
```

**Environment Components Diagram: Environment Structure and Relationships**

### Environment State

The environment state includes:
- Vehicle locations and trajectories
- Edge server locations and capabilities
- Task characteristics (data size, computation requirements)
- Channel conditions between vehicles and edge servers

### Environment Dynamics

The primary dynamics are encapsulated in the `step()` method [Environment/environment.py:127-148](), which:
1. Processes agent actions (task offloading decisions)
2. Computes power allocation using convex optimization
3. Calculates rewards based on successful task completion
4. Advances the simulation time
5. Returns the new environment state

The reward calculation in `compute_reward_with_convex_optimization()` [Environment/environment.py:253-521]() is particularly important, as it evaluates:
- Transmission times
- Execution times
- Service completion within delay thresholds

Sources: [Environment/environment.py:113-622]()

## Reinforcement Learning Framework

The system implements a comprehensive framework for applying reinforcement learning to the vehicular network optimization problem.

```mermaid
graph TD
    subgraph "Agent Types"
        ma["Multi-Agent<br/>Approaches"]
        sa["Single-Agent<br/>Approaches"]
        baseline["Baseline<br/>Approaches"]
    end
    
    subgraph "Multi-Agent"
        maddpg["MADDPG"]
        mad4pg["MAD4PG"]
    end
    
    subgraph "Single-Agent"
        ddpg["DDPG"]
        d4pg["D4PG"]
    end
    
    subgraph "Baseline"
        optLocal["OptRes Local"]
        optEdge["OptRes Edge"]
        ra["RA"]
    end
    
    ma --> maddpg
    ma --> mad4pg
    
    sa --> ddpg
    sa --> d4pg
    
    baseline --> optLocal
    baseline --> optEdge
    baseline --> ra
```

**Reinforcement Learning Framework Diagram: Algorithm Hierarchy**

### Agent Decision-Making

Agents make two key decisions:
1. **Task Offloading**: Determining whether to process a task locally or at a specific edge server
2. **Resource Allocation**: Allocating computational resources and transmission power

These decisions are represented in the action space defined by `action_spec()` [Environment/environment.py:581-603]().

### Learning Process

The learning process follows the standard reinforcement learning pattern:
1. Observe the environment state
2. Select actions based on current policy
3. Observe rewards and next states
4. Update policy to maximize expected future rewards

Different algorithms approach this process with varying techniques:
- **MADDPG/MAD4PG**: Consider the actions of other agents
- **DDPG/D4PG**: Treat the problem as a single centralized decision
- **OptRes/RA**: Use optimization-based or rule-based approaches for comparison

Sources: [Experiment/experiment.py:12-18]()

## Experimental Framework

The experimental framework provides a structured approach to testing and comparing different algorithms.

```mermaid
graph LR
    subgraph "Experiment Components"
        main["experiment.py<br/>Main Entry Point"]
        runScripts["Algorithm Run Scripts"]
        envCreation["Environment Creation"]
        logging["Result Logging"]
    end
    
    subgraph "Algorithm Run Scripts"
        runMad4pg["run_mad4pg.py"]
        runMaddpg["run_maddpg.py"]
        runD4pg["run_d4pg.py"]
        runDdpg["run_ddpg.py"]
        runOptres["run_optres_*.py"]
        runRa["run_ra.py"]
    end
    
    main --> runScripts
    runScripts --> envCreation
    runScripts --> logging
```

**Experimental Framework Diagram: Experiment Organization**

Experiments are orchestrated through:
1. The main entry point in `experiment.py` [Experiment/experiment.py:1-27]()
2. Algorithm-specific run scripts (e.g., `run_maddpg.py`, `run_mad4pg.py`)
3. Environment creation with appropriate parameters
4. Execution and logging of results

This framework enables systematic comparison of different approaches to the task offloading and resource allocation problem.

Sources: [Experiment/experiment.py:1-27]()

## Summary

The Game-Theoretic Deep Reinforcement Learning repository provides a comprehensive framework for studying and optimizing task offloading and resource allocation in vehicular edge computing networks. Through its modular architecture and implementation of various reinforcement learning algorithms, it enables systematic exploration of optimal strategies for vehicular networks.

For detailed information about specific components:
- See [Environment](#2) for details on the vehicular network simulation
- See [Reinforcement Learning Agents](#3) for information about the implemented algorithms
- See [Experiment Framework](#4) for details on experiment execution

Sources: [README.md:1-42](), [Environment/environment.py:1-622](), [Experiment/experiment.py:1-27]()

---

