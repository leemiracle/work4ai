<!-- source: DeepWiki mcp.deepwiki.com · repo neardws/Game-Theoretic-Deep-Reinforcement-Learning · page 4 Experiment Framework · fetched 2026-12-07 -->

# Experiment Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Experiment/experiment.py](Experiment/experiment.py)
- [environment_loop.py](environment_loop.py)

</details>



The Experiment Framework provides the orchestration and execution infrastructure for running reinforcement learning experiments in the vehicular network environment. This framework manages the interaction between agents and the environment, provides tools for running experiments with different algorithms, and collects performance metrics throughout the process.

For information about the environment itself, see [Environment](#2), and for details about specific reinforcement learning agents, see [Reinforcement Learning Agents](#3).

## Framework Architecture

The Experiment Framework consists of three main components:

1. **Experiment Orchestration**: Selects algorithms and configures experiments
2. **Environment Loop**: Manages the core interaction between agents and environment
3. **Environment Creation**: Initializes and configures the environment for experiments

```mermaid
graph TB
    subgraph "Experiment Framework"
        experiment["Experiment Orchestration<br>(experiment.py)"]
        algoRuns["Algorithm Runners<br>(run_mad4pg.py, run_maddpg.py, etc.)"]
        envLoop["Environment Loop<br>(environment_loop.py)"]
    end
    
    subgraph "Dependencies"
        env["vehicularNetworkEnv"]
        agents["Reinforcement Learning Agents<br>(MAD4PG, MADDPG, DDPG, etc.)"]
        logger["Logging System"]
    end
    
    experiment -->|"Selects algorithm"| algoRuns
    algoRuns -->|"Creates and configures"| env
    algoRuns -->|"Initializes"| agents
    algoRuns -->|"Creates"| envLoop
    
    env -->|"Provides state & rewards"| envLoop
    agents -->|"Provides actions"| envLoop
    envLoop -->|"Logs results"| logger
    
    classDef framework stroke-width:2px;
    class experiment,algoRuns,envLoop framework;
```

Sources: [Experiment/experiment.py:1-28](), [environment_loop.py:1-282]()

## Experiment Orchestration

The experiment orchestration layer serves as the entry point for running experiments with different algorithms. It allows selecting which reinforcement learning algorithm to use for solving the vehicular network optimization problem.

### Algorithm Selection

The main experiment script imports multiple algorithm runners and selects which one to execute:

```mermaid
graph LR
    experiment["experiment.py"]
    maddpg["run_maddpg.py"]
    mad4pg["run_mad4pg.py"]
    ddpg["run_ddpg.py"]
    d4pg["run_d4pg.py"]
    optresLocal["run_optres_local.py"]
    optresEdge["run_optres_edge.py"]
    ra["run_ra.py"]
    
    experiment -->|"imports and selects"| maddpg
    experiment -->|"imports and selects"| mad4pg
    experiment -->|"imports and selects"| ddpg
    experiment -->|"imports and selects"| d4pg
    experiment -->|"imports and selects"| optresLocal
    experiment -->|"imports and selects"| optresEdge
    experiment -->|"imports and selects"| ra
```

Sources: [Experiment/experiment.py:12-19](), [Experiment/experiment.py:21-27]()

The experiment script imports algorithm runners and uses the `app.run()` method to execute the selected one. Only one algorithm is run at a time, with the others commented out in the code.

## Environment Loop

The Environment Loop is the core component that manages interaction between agents and the environment during training or evaluation. It implements the standard reinforcement learning loop where the agent observes the environment, selects actions, and updates its policy based on rewards.

### Loop Structure

```mermaid
sequenceDiagram
    participant Loop as "EnvironmentLoop"
    participant Env as "Environment"
    participant Agent as "Agent"
    participant Logger as "Logger"
    
    Note over Loop: Initialize episode
    Loop->>Env: reset()
    Env-->>Loop: initial_timestep
    Loop->>Agent: observe_first(initial_timestep)
    
    loop For each step in episode
        Loop->>Agent: select_action(observation)
        Agent-->>Loop: action
        Loop->>Env: step(action)
        Env-->>Loop: timestep, metrics
        Loop->>Agent: observe(action, timestep)
        
        opt should_update is True
            Loop->>Agent: update()
        end
        
        Note over Loop: Track metrics
    end
    
    Loop->>Logger: write(result)
```

Sources: [environment_loop.py:77-236](), [environment_loop.py:238-274]()

### Key Components of EnvironmentLoop

The `EnvironmentLoop` class takes several key components:

1. **Environment**: The vehicular network environment that implements the `dm_env.Environment` interface
2. **Actor**: A reinforcement learning agent that implements the `core.Actor` interface
3. **Counter**: Tracks metrics across episodes (optional)
4. **Logger**: Records experiment results (optional)
5. **Observers**: Additional components for collecting metrics (optional)

### Running Experiments

The `EnvironmentLoop` provides two main methods for running experiments:

1. **`run_episode()`**: Runs a single episode and returns metrics
2. **`run()`**: Runs multiple episodes, either for a fixed number of episodes or steps

The `run` method coordinates the overall experiment execution, continuing until a termination condition is met (either number of episodes or steps), and logging results after each episode.

Sources: [environment_loop.py:77-236](), [environment_loop.py:238-274]()

## Metrics Collection

The Environment Loop collects comprehensive metrics during experiment execution, providing insights into both the learning process and the domain-specific performance of the vehicular network. 

### Standard Reinforcement Learning Metrics

- **Episode Length**: Number of steps in each episode
- **Episode Return**: Total reward accumulated during the episode
- **Steps per Second**: Execution speed of the environment

### Domain-Specific Metrics

The loop tracks various metrics specific to the vehicular networking domain:

| Metric Category | Specific Metrics |
|-----------------|------------------|
| Signal Quality | Average vehicle SINRs, Intra/Inter interference |
| Timing Performance | Transmission times, Wired transmission times, Execution times, Service times |
| Success Rates | Service rate, Offload rate, Local processing rate |

Sources: [environment_loop.py:216-232]()

## Experiment Execution Flow

The overall execution flow of an experiment in this framework follows this pattern:

```mermaid
flowchart TD
    A["experiment.py"]
    B["Algorithm Runner<br>(run_maddpg.py, etc.)"]
    C["Create Environment"]
    D["Initialize Agent"]
    E["Create EnvironmentLoop"]
    F["Loop.run()"]
    G["Run Episode"]
    H["Reset Environment"]
    I["Agent-Environment<br>Interaction Loop"]
    J["Log Results"]
    
    A -->|"Select algorithm"| B
    B --> C
    B --> D
    B --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I -->|"Episode complete"| J
    J -->|"More episodes?"| G
```

Sources: [Experiment/experiment.py:20-27](), [environment_loop.py:238-274]()

## Integration with Reinforcement Learning Agents

The Experiment Framework interacts with various reinforcement learning agents through a standardized interface. This allows the framework to work with different algorithms without modification.

### Agent Interface Requirements

Any agent used with the Environment Loop must implement the `core.Actor` interface, which includes:

- **`observe_first(timestep)`**: Process the first observation in an episode
- **`observe(action, next_timestep)`**: Observe the results of taking an action
- **`select_action(observation)`**: Choose an action based on the current observation
- **`update()`**: Update the agent's policy (if supported)

This standardized interface allows the framework to work with different reinforcement learning algorithms, from single-agent approaches like DDPG and D4PG to multi-agent methods like MADDPG and MAD4PG, as well as baseline algorithms.

Sources: [environment_loop.py:59-76](), [environment_loop.py:159-165]()

## Conclusion

The Experiment Framework provides a flexible and reusable infrastructure for running reinforcement learning experiments in the vehicular network environment. It manages the interaction between agents and environment, collects performance metrics, and supports various reinforcement learning algorithms through a standardized interface.

The framework follows a modular design where:
1. Experiment orchestration selects which algorithm to run
2. Environment Loop manages the core agent-environment interaction
3. Metrics collection tracks both learning progress and domain-specific performance

This design allows researchers to easily compare different reinforcement learning approaches on the vehicular network task, evaluate their performance across various metrics, and extend the framework with new algorithms and environments.

---

