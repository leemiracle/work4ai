<!-- source: DeepWiki mcp.deepwiki.com · repo starry-sky6688/MARL-Algorithms · page 2 System Architecture · fetched 2026-11-13 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [runner.py](runner.py)

</details>



This document describes the overall architecture of the MARL-Algorithms codebase, explaining the main components and their relationships. The system implements various multi-agent reinforcement learning algorithms for the StarCraft II micromanagement environment (SMAC).

For information about the training pipeline specifically, see [Training Pipeline](#2.1). For details on data flow between components, see [Data Flow](#2.2).

## Core Components Overview

The codebase is organized around several key components that interact to implement the MARL training process:

```mermaid
graph TD
    A["main.py"] -->|"Entry Point"| B["StarCraft2Env"]
    A -->|"Configures"| C["arguments.py"]
    A -->|"Creates"| D["Runner"]
    
    D -->|"Orchestrates Training"| E["Agents/CommAgents"]
    D -->|"Collects Experience"| F["RolloutWorker/CommRolloutWorker"]
    D -->|"Stores Experience"| G["ReplayBuffer"]
    
    F -->|"Interacts with"| B
    F -->|"Gets Actions from"| E
    
    E -->|"Uses"| H["Policy Implementations"]
    
    H -->|"Value-Based"| H1["VDN/QMIX/IQL/QTRAN"]
    H -->|"Policy-Gradient"| H2["COMA/REINFORCE"]
    H -->|"Communication"| H3["CommNet/G2ANet"]
    H -->|"Hierarchical"| H4["MAVEN"]
    
    C -->|"Configures"| H
    C -->|"Configures"| E
    C -->|"Configures"| F
```

Sources: [main.py:1-39](), [runner.py:1-96]()

## Main Entry Point

The system execution begins with `main.py`, which:

1. Processes command-line arguments using functions from `common/arguments.py`
2. Initializes the StarCraft II environment using the `StarCraft2Env` class
3. Extracts environment information (action space, observation space, etc.)
4. Creates a `Runner` instance to manage the training/evaluation process

```mermaid
graph LR
    A["main.py"] -->|"Parses Args"| B["get_common_args()"]
    A -->|"Algorithm-specific Args"| C["get_X_args()"]
    A -->|"Initializes"| D["StarCraft2Env"]
    A -->|"Creates"| E["Runner"]
    E -->|"Runs"| F["Training/Evaluation Loop"]
```

Sources: [main.py:6-39]()

## Runner

The `Runner` class serves as the central orchestrator in the system:

1. **Initialization**: Sets up the appropriate agent type (regular or communication-enabled) and rollout worker based on the algorithm
2. **Training Loop**: Manages the collection of episodes, storage in replay buffer, and agent training
3. **Evaluation**: Periodically evaluates the current policy
4. **Result Management**: Tracks win rates and rewards, plots performance metrics

```mermaid
graph TD
    A["Runner.__init__"] -->|"Creates"| B["Agents/CommAgents"]
    A -->|"Creates"| C["RolloutWorker/CommRolloutWorker"]
    A -->|"Creates"| D["ReplayBuffer"]
    
    E["Runner.run"] -->|"Manages"| F["Training Loop"]
    F -->|"Periodically Calls"| G["Runner.evaluate"]
    F -->|"Collects Episodes via"| H["RolloutWorker.generate_episode"]
    F -->|"Trains Agents via"| I["Agents.train"]
    
    G -->|"Evaluates Policy"| J["Generate Episodes with evaluate=True"]
    G -->|"Records"| K["Win Rates & Rewards"]
    
    L["Runner.plt"] -->|"Plots"| M["Performance Metrics"]
```

Sources: [runner.py:9-96]()

## Agent System

The system has two agent implementations:

1. **Agents**: For regular non-communicating algorithms (e.g., QMIX, VDN)
2. **CommAgents**: For communication-based algorithms (e.g., CommNet, G2ANet)

The agent class is responsible for:
- Maintaining the policy networks
- Processing observations to select actions
- Performing training updates on the policy

The selection between these implementations is done in the Runner initialization:

```python
if args.alg.find('commnet') > -1 or args.alg.find('g2anet') > -1:  # communication agent
    self.agents = CommAgents(args)
    self.rolloutWorker = CommRolloutWorker(env, self.agents, args)
else:  # no communication agent
    self.agents = Agents(args)
    self.rolloutWorker = RolloutWorker(env, self.agents, args)
```

Sources: [runner.py:13-18]()

## Rollout Workers

Rollout workers are responsible for interacting with the environment to generate episodes:

1. **RolloutWorker**: For regular non-communicating algorithms
2. **CommRolloutWorker**: For communication-based algorithms

The core functionality is in the `generate_episode` method, which:
- Resets the environment
- Collects agent observations
- Gets actions from agents
- Steps the environment forward
- Collects transitions data (states, observations, actions, rewards, etc.)

Sources: [runner.py:3](), [runner.py:13-18](), [runner.py:44](), [runner.py:73]()

## Experience Management

For off-policy algorithms (most value-based methods), experience is stored in a `ReplayBuffer`:

```mermaid
graph LR
    A["RolloutWorker.generate_episode"] -->|"Returns Episodes"| B["Runner.run"]
    B -->|"Stores in"| C["ReplayBuffer.store_episode"]
    B -->|"Samples from"| D["ReplayBuffer.sample"]
    D -->|"Returns mini-batch"| E["Agents.train"]
```

For on-policy algorithms (COMA, Central-V, REINFORCE), episodes are used directly for training without buffering:

```mermaid
graph LR
    A["RolloutWorker.generate_episode"] -->|"Returns Episodes"| B["Runner.run"]
    B -->|"Directly trains with"| C["Agents.train"]
```

Sources: [runner.py:19-21](), [runner.py:54-62]()

## Algorithm Implementations

The system supports multiple MARL algorithms categorized as:

| Category | Algorithms |
|----------|------------|
| Value-Based | VDN, QMIX, IQL, QTRAN-base, QTRAN-alt |
| Policy Gradient | COMA, REINFORCE |
| Communication-Based | CommNet, G2ANet |
| Hierarchical | MAVEN |

Each algorithm has its own implementation within the policy classes and is selected based on command-line arguments.

Sources: [README.md:3-11]()

## Configuration System

The system's configuration is managed through command-line arguments processed by functions in `common/arguments.py`:

1. `get_common_args()`: Basic parameters common to all algorithms
2. Algorithm-specific argument functions:
   - `get_coma_args()`
   - `get_mixer_args()`
   - `get_centralv_args()`
   - `get_reinforce_args()`
   - `get_commnet_args()`
   - `get_g2anet_args()`

The main entry point combines these arguments appropriately based on the selected algorithm.

Sources: [main.py:3](), [main.py:8-20]()

## Execution Flow

The overall execution flow of the system is as follows:

```mermaid
sequenceDiagram
    participant Main as main.py
    participant Args as arguments.py
    participant Env as StarCraft2Env
    participant Runner as Runner
    participant RW as RolloutWorker
    participant Agent as Agents
    participant Buffer as ReplayBuffer
    
    Main->>Args: Get arguments
    Main->>Env: Initialize environment
    Main->>Runner: Create runner
    
    loop Training Loop
        Runner->>RW: Generate episodes
        RW->>Env: Reset environment
        Env->>RW: Initial state/observation
        
        loop Episode Steps
            RW->>Agent: Get actions
            Agent->>RW: Return actions
            RW->>Env: Execute actions
            Env->>RW: Return rewards, next state/obs
        end
        
        RW->>Runner: Return episode data
        
        alt Off-policy algorithms
            Runner->>Buffer: Store episodes
            Runner->>Buffer: Sample mini-batch
            Buffer->>Runner: Return mini-batch
            Runner->>Agent: Train with mini-batch
        else On-policy algorithms
            Runner->>Agent: Train with episode data
        end
        
        Runner->>Runner: Periodically evaluate
    end
```

Sources: [main.py:6-39](), [runner.py:30-67]()

## Code Organization

The codebase is organized into several directories:

| Directory | Purpose |
|-----------|---------|
| `/agent/` | Agent implementations (Agents, CommAgents) |
| `/common/` | Shared utilities, argument handling, replay buffer |
| `/network/` | Neural network implementations for policies |
| `/policy/` | Algorithm-specific policy implementations |

The system follows a modular design where components can be replaced or extended to support new algorithms while maintaining the same overall architecture.

Sources: [runner.py:3-4]()

This architecture enables the implementation and comparison of various MARL algorithms within a unified framework, making it easier to understand the differences and similarities between approaches.

---

