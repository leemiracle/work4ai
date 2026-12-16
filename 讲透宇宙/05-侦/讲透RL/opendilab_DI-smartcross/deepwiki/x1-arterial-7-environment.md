<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-smartcross · extra page Arterial 7 Environment · fetched 2026-12-07 -->

# Arterial 7 Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/figs/qr.png](docs/figs/qr.png)
- [docs/source/envs/rl_arterial7_env.rst](docs/source/envs/rl_arterial7_env.rst)
- [docs/source/envs/wj3_env.rst](docs/source/envs/wj3_env.rst)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The Arterial 7 Environment is a synthetic 7-crossing arterial road network implemented in SUMO. This environment is specifically designed for training and evaluating RL policies under **dynamic traffic flow conditions**, distinguishing it from static environments like WJ3 (see [WJ3 Environment](#2.1.2)). It provides a controllable testbed with varying traffic densities and randomly generated flow patterns to assess policy robustness.

For information about the underlying SUMO environment implementation, see [SumoEnv Implementation](#2.1.1). For configuration details, see [Environment Configuration](#5.2).

---

## Network Topology

The Arterial 7 environment consists of a straight arterial road with 7 signalized intersections arranged linearly. Each intersection (crossing) is a 4-way junction with dedicated signal control.

### Physical Characteristics

```mermaid
graph LR
    subgraph "Arterial 7 Network Topology"
        C1["Crossing 1<br/>(4 directions)"]
        C2["Crossing 2<br/>(4 directions)"]
        C3["Crossing 3<br/>(4 directions)"]
        C4["Crossing 4<br/>(4 directions)"]
        C5["Crossing 5<br/>(4 directions)"]
        C6["Crossing 6<br/>(4 directions)"]
        C7["Crossing 7<br/>(4 directions)"]
        
        C1 ---|"arterial road"| C2
        C2 ---|"arterial road"| C3
        C3 ---|"arterial road"| C4
        C4 ---|"arterial road"| C5
        C5 ---|"arterial road"| C6
        C6 ---|"arterial road"| C7
    end
```

**Sources:** [docs/source/envs/rl_arterial7_env.rst:1-26]()

### Lane Configuration

Each crossing features:
- **4 directional approaches** (North, South, East, West)
- **3-5 lanes per approach** depending on the direction and traffic demand
- **Flared lanes** that widen near the intersection to increase throughput
- **Turn pockets** for dedicated left/right turn movements

The flaring design is typical of arterial roads where lane width increases near intersections to accommodate higher vehicle accumulation and turning movements.

**Sources:** [docs/source/envs/rl_arterial7_env.rst:4-9]()

---

## Dynamic Traffic Flow System

The key distinguishing feature of the Arterial 7 environment is its **dynamic traffic flow** capability, which enables training under varying and unpredictable traffic conditions.

### Flow Density Levels

The environment supports multiple traffic density configurations:

| Density Level | Vehicles/Hour | Traffic Condition |
|--------------|---------------|-------------------|
| 900          | 900           | Light traffic     |
| 1100         | 1100          | Moderate traffic (default) |
| 1300         | 1300          | Heavy traffic     |
| 1500         | 1500          | Congested traffic |
| 1700         | 1700          | Very congested    |
| 2000         | 2000          | Near-capacity     |

**Sources:** [docs/source/envs/rl_arterial7_env.rst:7-8](), [docs/source/envs/rl_arterial7_env.rst:23]()

### Dynamic Flow Configuration

```mermaid
graph TB
    subgraph "Dynamic Flow System"
        Config["sumo_arterial7_default_config.yaml"]
        DynamicFlag["dynamic_flow: true"]
        RouteDir["smartcross/envs/sumo_arterial_7roads/route/"]
        FlowFiles["200+ flow files per density"]
        
        Config --> DynamicFlag
        DynamicFlag --> RouteDir
        RouteDir --> FlowFiles
        
        FlowFiles --> RandomSelection["Random Flow Selection<br/>[900-2000] veh/hr"]
        RandomSelection --> Episode["Episode Execution"]
    end
    
    subgraph "Static Flow Mode (Default)"
        ConfigStatic["sumo_arterial7_default_config.yaml"]
        StaticFlag["dynamic_flow: false"]
        DefaultFlow["Fixed 1100 veh/hr"]
        
        ConfigStatic --> StaticFlag
        StaticFlag --> DefaultFlow
        DefaultFlow --> EpisodeStatic["Episode Execution"]
    end
```

**Sources:** [docs/source/envs/rl_arterial7_env.rst:20-26]()

### Enabling Dynamic Flow

To enable dynamic traffic flows:

1. **Obtain flow files**: Place additional traffic flow route files in `smartcross/envs/sumo_arterial_7roads/route/`
2. **Set configuration**: In the environment config file, set `dynamic_flow: true`
3. **Flow range**: The system randomly selects flow densities between 900 and 2000 vehicles/hour per episode

**Default behavior** (without dynamic flow enabled):
- Fixed density: **1100 vehicles/hour**
- Single flow file used for all episodes
- Deterministic traffic patterns

**Sources:** [docs/source/envs/rl_arterial7_env.rst:20-26]()

---

## Configuration Files

The Arterial 7 environment provides two main configuration files:

### Configuration File Locations

```mermaid
graph TB
    subgraph "Configuration Files"
        DefaultCfg["sumo_arterial7_default_config.yaml<br/>(Single-Agent Mode)"]
        MultiCfg["sumo_arterial7_multi_agent_config.yaml<br/>(Multi-Agent Mode)"]
    end
    
    subgraph "SUMO Resources"
        NetFile["sumo_arterial_7roads/*.net.xml"]
        RouteFiles["sumo_arterial_7roads/route/*.rou.xml"]
        AddFiles["sumo_arterial_7roads/*.add.xml"]
    end
    
    DefaultCfg --> NetFile
    DefaultCfg --> RouteFiles
    DefaultCfg --> AddFiles
    
    MultiCfg --> NetFile
    MultiCfg --> RouteFiles
    MultiCfg --> AddFiles
```

**Sources:** [README.md:131-135](), [docs/source/envs/rl_arterial7_env.rst:19-26]()

### sumo_arterial7_default_config.yaml

Primary configuration file located at `smartcross/envs/sumo_arterial7_default_config.yaml`. This file defines:
- **Network file**: Path to SUMO `.net.xml` defining road topology
- **Route file**: Traffic flow generation parameters
- **Observation space**: Lane-based state representations
- **Action space**: Signal phase control options
- **Reward function**: Performance metrics (queue length, waiting time, etc.)
- **Episode parameters**: Duration, yellow phase timing, step size
- **Dynamic flow settings**: Enable/disable dynamic traffic

**Sources:** [README.md:74](), [docs/source/envs/rl_arterial7_env.rst:25-26]()

### sumo_arterial7_multi_agent_config.yaml

Configuration for multi-agent mode located at `smartcross/envs/sumo_arterial7_multi_agent_config.yaml`. Each of the 7 crossings is controlled by an independent agent with:
- **Agent-specific observations**: Local state information per crossing
- **Decentralized control**: Each agent selects actions independently
- **Agent IDs**: Crossings identified as agents 0-6

See [Multi-Agent Configuration](#5.4) for details on converting between single-agent and multi-agent modes.

**Sources:** [README.md:132](), [README.md:29]()

---

## Directory Structure

The Arterial 7 environment files are organized as follows:

```
smartcross/envs/sumo_arterial_7roads/
├── *.net.xml           # SUMO network definition (road topology)
├── *.rou.xml           # Default route/flow file (1100 veh/hr)
├── *.add.xml           # Additional SUMO elements (detectors, etc.)
├── *.sumocfg           # SUMO simulator configuration
└── route/              # Directory for additional flow files
    ├── flow_900_01.rou.xml
    ├── flow_900_02.rou.xml
    ├── ...
    ├── flow_2000_199.rou.xml
    └── flow_2000_200.rou.xml
```

The `route/` subdirectory contains approximately 200 flow files per density level, enabling diverse traffic scenarios when dynamic flow is enabled.

**Sources:** [docs/source/envs/rl_arterial7_env.rst:19-23](), [README.md:140]()

---

## Environment Lifecycle

The Arterial 7 environment follows the standard SUMO environment lifecycle with dynamic flow extensions:

```mermaid
sequenceDiagram
    participant Script as "Training Script"
    participant SumoEnv as "SumoEnv"
    participant Config as "arterial7_config.yaml"
    participant FlowSelector as "Dynamic Flow Selector"
    participant SUMO as "SUMO Simulator"
    participant Crossings as "7 Crossing Objects"
    
    Script->>SumoEnv: Create environment
    SumoEnv->>Config: Load configuration
    
    alt Dynamic Flow Enabled
        Config->>FlowSelector: dynamic_flow=true
        FlowSelector->>FlowSelector: Random select flow [900-2000]
        FlowSelector->>SUMO: Set selected flow file
    else Static Flow (Default)
        Config->>SUMO: Use default 1100 flow
    end
    
    Script->>SumoEnv: reset()
    SumoEnv->>SUMO: Start simulation
    SumoEnv->>Crossings: Initialize 7 crossings
    Crossings-->>SumoEnv: Initial observations
    SumoEnv-->>Script: obs (7 crossing states)
    
    loop Training Episode
        Script->>SumoEnv: step(actions)
        SumoEnv->>SUMO: Execute signal changes
        SumoEnv->>SUMO: Simulate N steps
        SumoEnv->>Crossings: Update metrics
        Crossings-->>SumoEnv: New observations + rewards
        SumoEnv-->>Script: obs, reward, done, info
    end
    
    Script->>SumoEnv: close()
    SumoEnv->>SUMO: Terminate simulation
```

**Sources:** [docs/source/envs/rl_arterial7_env.rst:1-26]()

---

## Training with Arterial 7

### Single-Agent Training

Example command to train a DQN policy on the Arterial 7 environment:

```bash
sumo_train -e smartcross/envs/sumo_arterial7_default_config.yaml \
           -d entry/config/sumo_arterial7_dqn_default_config.py
```

The single-agent approach treats all 7 crossings as controlled by a centralized policy that receives global observations and outputs actions for all intersections.

**Sources:** [README.md:73-75]()

### Multi-Agent Training

Example command for multi-agent training where each crossing has an independent agent:

```bash
sumo_train -e smartcross/envs/sumo_arterial7_multi_agent_config.yaml \
           -d entry/config/sumo_arterial7_dqn_multi_agent_config.py
```

In multi-agent mode, the system spawns 7 independent agents, each controlling one crossing with local observations and decentralized decision-making.

**Sources:** [README.md:132](), [README.md:29]()

### Evaluation

Evaluate trained policies or baselines:

```bash
# Evaluate random policy
sumo_eval -p random -e smartcross/envs/sumo_arterial7_default_config.yaml

# Evaluate fixed-time policy
sumo_eval -p fix -e smartcross/envs/sumo_arterial7_default_config.yaml

# Evaluate trained RL policy
sumo_eval -e smartcross/envs/sumo_arterial7_default_config.yaml \
          -d entry/config/sumo_arterial7_eval_config.py \
          --checkpoint path/to/checkpoint.pth
```

**Sources:** [README.md:88-90](), [README.md:83-96]()

---

## Observation, Action, and Reward Spaces

The Arterial 7 environment inherits the modular observation/action/reward system from `SumoEnv`. Each crossing provides:

### Observation Space

Typical observations per crossing include:
- **Current phase**: Active signal phase (encoded)
- **Lane vehicle counts**: Number of vehicles per incoming lane
- **Lane queue lengths**: Queued vehicles per lane
- **Lane waiting times**: Average waiting time per lane
- **Lane speeds**: Average speed per lane

See [Observation System](#2.4) for customization options.

**Sources:** [docs/source/envs/rl_arterial7_env.rst:1-26]()

### Action Space

Each crossing supports multi-discrete action space:
- **Phase selection**: Choose next signal phase
- **Automatic yellow phases**: System inserts yellow transition phases
- **Phase duration**: Configurable green/yellow durations

See [Action System](#2.5) for details on action processing and yellow phase transitions.

**Sources:** [docs/source/envs/rl_arterial7_env.rst:1-26]()

### Reward Function

Configurable reward metrics include:
- **Queue length**: Minimize total queued vehicles
- **Waiting time**: Minimize average waiting time
- **Delay time**: Minimize cumulative delay
- **Pressure**: Minimize lane pressure differences
- **Throughput**: Maximize vehicles processed

See [Reward System](#2.6) for available reward functions and their implementations.

**Sources:** [docs/source/envs/rl_arterial7_env.rst:1-26]()

---

## Comparison: Arterial 7 vs WJ3

| Feature | Arterial 7 | WJ3 |
|---------|-----------|-----|
| **Network Type** | Synthetic arterial | Real-world (Beijing) |
| **Number of Crossings** | 7 | 3 |
| **Topology** | Linear arterial | Extracted road segment |
| **Traffic Flows** | Dynamic (900-2000) or Static (1100) | Static only |
| **Flow Files** | 200+ per density level | Single flow file |
| **Primary Purpose** | Dynamic flow robustness testing | Real-world validation |
| **Complexity** | Higher (more crossings) | Lower (fewer crossings) |
| **Lane Configuration** | Standardized 3-5 lanes | Variable real-world layout |

The Arterial 7 environment is better suited for:
- Testing policy robustness to traffic variability
- Scaling to more intersections
- Controlled experimental conditions

The WJ3 environment (see [WJ3 Environment](#2.1.2)) is better suited for:
- Real-world applicability validation
- Smaller-scale quick experiments
- Realistic road geometry testing

**Sources:** [docs/source/envs/rl_arterial7_env.rst:1-26](), [docs/source/envs/wj3_env.rst:1-27]()

---

## Key Implementation Details

### Crossing Management

Each of the 7 crossings is represented by a `Crossing` object (see [Crossing Management](#2.3)) that maintains:
- **Signal state**: Current phase and timing
- **Vehicle metrics**: Counts, queues, waiting times per lane
- **Phase transitions**: Legal phase change sequences

**Sources:** [docs/source/envs/rl_arterial7_env.rst:4-9]()

### Environment Integration

```mermaid
graph TB
    subgraph "Arterial 7 Environment Stack"
        Config["sumo_arterial7_default_config.yaml"]
        SumoEnv["SumoEnv Class<br/>(smartcross/envs/sumo_env.py)"]
        
        subgraph "Component Runners"
            ObsRunner["SumoObsRunner"]
            ActionRunner["SumoActionRunner"]
            RewardRunner["SumoRewardRunner"]
        end
        
        subgraph "SUMO Interface"
            TraCI["TraCI Connection"]
            SUMO["SUMO Process"]
            NetFile[".net.xml"]
            RouteFile[".rou.xml"]
        end
        
        subgraph "Crossing Layer"
            C1["Crossing 1"]
            C2["Crossing 2"]
            C3["Crossing 3"]
            C4["Crossing 4"]
            C5["Crossing 5"]
            C6["Crossing 6"]
            C7["Crossing 7"]
        end
    end
    
    Config --> SumoEnv
    SumoEnv --> ObsRunner
    SumoEnv --> ActionRunner
    SumoEnv --> RewardRunner
    
    SumoEnv --> TraCI
    TraCI --> SUMO
    SUMO --> NetFile
    SUMO --> RouteFile
    
    ObsRunner --> C1
    ObsRunner --> C2
    ObsRunner --> C3
    ObsRunner --> C4
    ObsRunner --> C5
    ObsRunner --> C6
    ObsRunner --> C7
    
    ActionRunner --> C1
    ActionRunner --> C2
    ActionRunner --> C3
    ActionRunner --> C4
    ActionRunner --> C5
    ActionRunner --> C6
    ActionRunner --> C7
    
    RewardRunner --> C1
    RewardRunner --> C2
    RewardRunner --> C3
    RewardRunner --> C4
    RewardRunner --> C5
    RewardRunner --> C6
    RewardRunner --> C7
```

**Sources:** [README.md:125-142]()

### Dynamic Flow Implementation

The dynamic flow feature likely operates through:
1. **Configuration parsing**: Reading `dynamic_flow` flag from YAML config
2. **Flow file enumeration**: Scanning `route/` directory for available flow files
3. **Random selection**: Choosing a flow file based on episode seed
4. **SUMO configuration**: Updating SUMO's route file parameter before simulation start

The exact implementation resides in the `SumoEnv` class initialization and reset logic (see [SumoEnv Implementation](#2.1.1)).

**Sources:** [docs/source/envs/rl_arterial7_env.rst:20-26]()

---

## Use Cases

The Arterial 7 environment is particularly suited for:

1. **Robustness Testing**: Evaluate how policies perform under varying traffic conditions without retraining
2. **Generalization Studies**: Train on diverse flows to improve policy generalization
3. **Scalability Analysis**: Test coordination strategies across more intersections than WJ3
4. **Arterial Network Research**: Study corridor-specific signal control problems
5. **Benchmarking**: Standardized testbed with controlled variability for comparing algorithms

**Sources:** [docs/source/envs/rl_arterial7_env.rst:1-9](), [README.md:27-32]()

---

## Summary

The Arterial 7 Environment provides a controllable, synthetic 7-crossing arterial network with unique **dynamic traffic flow** capabilities. It is designed specifically for training robust RL policies that can handle traffic variability, making it an essential testbed for real-world deployment readiness. The environment supports both single-agent centralized control and multi-agent decentralized control paradigms.

**Configuration Files:**
- `smartcross/envs/sumo_arterial7_default_config.yaml` (single-agent)
- `smartcross/envs/sumo_arterial7_multi_agent_config.yaml` (multi-agent)

**Network Files:**
- `smartcross/envs/sumo_arterial_7roads/` (SUMO network and route files)

For implementation details, see [SumoEnv Implementation](#2.1.1). For configuration guidance, see [Environment Configuration](#5.2).

**Sources:** [docs/source/envs/rl_arterial7_env.rst:1-26](), [README.md:131-135]()

---

