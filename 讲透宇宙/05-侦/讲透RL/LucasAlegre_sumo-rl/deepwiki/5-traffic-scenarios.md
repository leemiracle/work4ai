<!-- source: DeepWiki mcp.deepwiki.com · repo LucasAlegre/sumo-rl · page 5 Traffic Scenarios · fetched 2026-11-13 -->

# Traffic Scenarios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sumo_rl/environment/resco_envs.py](sumo_rl/environment/resco_envs.py)

</details>



This page provides an overview of the traffic scenarios available in SUMO-RL. These scenarios range from simple single-intersection setups to complex real-world city networks, serving as the benchmark environments for reinforcement learning agents.

For details on the core environment architecture that executes these scenarios, see [Core Environment](#2). For information about how agents interact with these scenarios, see [Reinforcement Learning Agents](#4).

## Overview

A traffic scenario in SUMO-RL is defined by its network topology, traffic demand, and simulation timing. These are typically represented by:
- **Network files** (`.net.xml`): Define the road geometry, lanes, and traffic signal locations [sumo_rl/environment/env.py:1-20]().
- **Route files** (`.rou.xml`): Define the vehicle flows and their paths through the network [sumo_rl/environment/env.py:1-20]().

The repository provides several built-in scenarios to facilitate benchmarking and experimentation across different scales of complexity.

## Scenario Categories

### Single Intersection Experiments
These are the simplest scenarios, ideal for debugging and basic RL algorithm testing. They typically involve a single traffic signal controller managing a 4-way or 2-way intersection.
- **Key Networks**: `single-intersection`, `2way-single-intersection`.
- **Focus**: Q-Learning, DQN, and fixed-timing baseline comparisons.

For details, see [Single Intersection Experiments](#5.1).

### Grid Networks
Grid networks represent more complex multi-agent environments where traffic signals must be coordinated to optimize flow across a regular topology.
- **Key Networks**: `2x2grid`, `3x3grid`, and the `4x4-Lucas` grid [experiments/ppo_4x4grid.py:39-40]().
- **Focus**: Multi-agent RL (MARL), PettingZoo integration, and multi-objective rewards.

For details, see [Grid Networks](#5.2).

### RESCO Benchmark Environments
SUMO-RL includes standardized environments from the RESCO (Reinforcement Learning Benchmarks for Traffic Signal Control) paper. These include both synthetic grids and real-world city topologies from Cologne and Ingolstadt [sumo_rl/environment/resco_envs.py:1-171]().

For details, see [RESCO Environments](#5.3).

## Scenario Architecture and Code Mapping

The following diagrams illustrate how scenario files and parameters are mapped to the internal `SumoEnvironment` and `TrafficSignal` classes.

### Component Association
This diagram bridges the physical simulation files to the Python entities that manage them.

```mermaid
graph TD
    subgraph "Filesystem (XML Space)"
        NET[".net.xml file"]
        ROU[".rou.xml file"]
    end

    subgraph "Code Entity Space (sumo_rl/environment/)"
        ENV["SumoEnvironment class"]
        TS["TrafficSignal class"]
        RESCO["resco_envs.py factory"]
    end

    NET -->|"passed as net_file"| ENV
    ROU -->|"passed as route_file"| ENV
    RESCO -->|"instantiates"| ENV
    ENV -->|"manages N"| TS
    
    style ENV stroke-width:2px
    style TS stroke-width:2px
```
**Sources:** [sumo_rl/environment/env.py:22-24](), [sumo_rl/environment/traffic_signal.py:15-20](), [sumo_rl/environment/resco_envs.py:12-30]()

### Scenario Configuration Flow
This diagram shows how parameters from different scenario types are passed into the simulation engine.

```mermaid
graph LR
    subgraph "Scenario Definitions"
        direction TB
        S1["Single Intersection<br/>(nets/single-intersection/)"]
        S2["Grid<br/>(nets/4x4-Lucas/)"]
        S3["RESCO<br/>(resco_envs.py)"]
    end

    subgraph "Environment Initialization"
        direction TB
        P1["net_file"]
        P2["route_file"]
        P3["num_seconds"]
        P4["begin_time"]
    end

    S1 --> P1 & P2
    S2 --> P1 & P2
    S3 -->|"kwargs.update()"| P1 & P2 & P3 & P4
    
    P1 & P2 & P3 & P4 -->|"__init__"| ENV_OBJ["SumoEnvironment Instance"]
```
**Sources:** [sumo_rl/environment/resco_envs.py:19-25](), [experiments/ppo_4x4grid.py:38-44](), [README.md:140-145]()

## Scenario Summary Table

| Category | Typical Agent Count | Network Source | Example Network File |
| :--- | :--- | :--- | :--- |
| **Single** | 1 | Synthetic | `nets/single-intersection/network.net.xml` |
| **Grid** | 4 - 16 | Synthetic | `nets/4x4-Lucas/4x4.net.xml` |
| **RESCO** | 1 - 21 | Real-world/Bench | `nets/RESCO/cologne8/cologne8.net.xml` |

**Sources:** [sumo_rl/environment/resco_envs.py:12-171](), [experiments/ppo_4x4grid.py:39-40]()

## Using Scenarios in Code

Scenarios are loaded by passing file paths to the `SumoEnvironment` constructor or using the RESCO factory functions:

```python
# Custom Scenario
from sumo_rl import SumoEnvironment
env = SumoEnvironment(
    net_file='nets/4x4-Lucas/4x4.net.xml',
    route_file='nets/4x4-Lucas/4x4c1c2c1c2.rou.xml',
    num_seconds=3600
)

# RESCO Scenario
import sumo_rl
env = sumo_rl.grid4x4(parallel=True)
```

**Sources:** [sumo_rl/environment/env.py:22-30](), [sumo_rl/environment/resco_envs.py:12-30](), [README.md:162-166]()

---

