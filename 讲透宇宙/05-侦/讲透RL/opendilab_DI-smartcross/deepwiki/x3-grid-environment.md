<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-smartcross · extra page Grid Environment · fetched 2026-12-07 -->

# Grid Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/figs/qr.png](docs/figs/qr.png)
- [docs/source/envs/cf_grid_env.rst](docs/source/envs/cf_grid_env.rst)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes the Grid Environment, a synthetic 2x3 grid roadmap implementation for the CityFlow traffic simulator. This environment provides a more challenging and realistic testing scenario than standard academic grid networks, featuring varied lane configurations and complex vehicle routing patterns. For information about the CityflowEnv implementation that wraps this environment, see [CityflowEnv Implementation](#2.2.1). For other environment types, see [WJ3 Environment](#2.1.2) and [Arterial 7 Environment](#2.1.3).

Sources: [docs/source/envs/cf_grid_env.rst:1-32]()

## Overview

The Grid Environment is a synthetic traffic network configured as a 2×3 grid with 6 traffic-controlled intersections. Unlike standard grid roadmaps commonly used in academic research, this environment features:

- **Varied lane counts**: Different numbers of lanes in rows versus columns, creating asymmetric traffic capacity
- **Complex vehicle routes**: More sophisticated routing patterns that better simulate real-world driving behavior
- **Realistic challenge level**: Designed to be more difficult than simplified academic grids

The environment is fully compatible with both single-agent and multi-agent reinforcement learning configurations.

Sources: [docs/source/envs/cf_grid_env.rst:4-9](), [README.md:30-31]()

## Network Structure

The Grid Environment consists of 6 intersections arranged in a 2×3 pattern. Each intersection is managed by a traffic signal controller that can be independently controlled in multi-agent mode or collectively controlled in single-agent mode.

```mermaid
graph TB
    subgraph "Grid 2x3 Network Structure"
        I1["Intersection 1<br/>(Row 0, Col 0)"]
        I2["Intersection 2<br/>(Row 0, Col 1)"]
        I3["Intersection 3<br/>(Row 0, Col 2)"]
        I4["Intersection 4<br/>(Row 1, Col 0)"]
        I5["Intersection 5<br/>(Row 1, Col 1)"]
        I6["Intersection 6<br/>(Row 1, Col 2)"]
        
        I1 <--> I2
        I2 <--> I3
        I4 <--> I5
        I5 <--> I6
        
        I1 <--> I4
        I2 <--> I5
        I3 <--> I6
    end
    
    style I1 fill:#f9f9f9
    style I2 fill:#f9f9f9
    style I3 fill:#f9f9f9
    style I4 fill:#f9f9f9
    style I5 fill:#f9f9f9
    style I6 fill:#f9f9f9
```

**Network Characteristics:**
- **Intersections**: 6 controlled traffic signals
- **Layout**: 2 rows × 3 columns
- **Lane Configuration**: Asymmetric - different lane counts for horizontal and vertical roads
- **Traffic Flow**: Bidirectional on all roads with complex turning movements

Sources: [docs/source/envs/cf_grid_env.rst:4-9]()

## Configuration Files

The Grid Environment configuration files are located in the `smartcross/envs/cityflow_grid` directory. This directory contains both the roadmap definition files and the environment configuration files required by the CityFlow simulator and the RL training system.

### Configuration File Locations

| File Type | Path | Purpose |
|-----------|------|---------|
| RL Environment Config | `smartcross/envs/cityflow_grid/cityflow_grid_config.json` | Configuration for RL training and evaluation |
| Fixed-Time Config | `smartcross/envs/cityflow_grid/cityflow_auto_grid_config.json` | Configuration for baseline fixed-time control comparison |
| Roadmap Files | `smartcross/envs/cityflow_grid/` | CityFlow roadmap and flow definition files |

### Configuration Parameters

The `cityflow_grid_config.json` file specifies environment parameters including:

- **Observation type**: Which state information agents receive (lane counts, phase state, etc.)
- **Action type**: How agents control traffic signals (phase selection, phase duration, etc.)
- **Reward type**: Metrics used to compute rewards (queue length, wait time, pressure, etc.)
- **Episode settings**: Maximum episode steps, warmup period, and other temporal parameters
- **Simulator settings**: CityFlow-specific configuration such as thread count and logging options

For detailed information about these parameters, see [Environment Configuration](#5.2).

Sources: [docs/source/envs/cf_grid_env.rst:15-24](), [README.md:80]()

## Environment Integration

The Grid Environment integrates with the DI-smartcross platform through the CityflowEnv wrapper class, which provides a standard RL interface to the CityFlow simulator.

```mermaid
graph TB
    subgraph "Training Pipeline"
        CLI["cityflow_train or<br/>cityflow_eval"]
        Config["cityflow_grid_config.json"]
    end
    
    subgraph "Environment Layer"
        CityflowEnv["CityflowEnv<br/>(smartcross/envs/cityflow_env.py)"]
        ObsRunner["ObsRunner"]
        ActionRunner["ActionRunner"]
        RewardRunner["RewardRunner"]
    end
    
    subgraph "Simulator Layer"
        CityFlow["CityFlow Engine"]
        RoadNet["Grid Roadmap<br/>(roadnet.json)"]
        FlowFile["Traffic Flow<br/>(flow.json)"]
    end
    
    subgraph "Agent Layer"
        Policy["RL Policy<br/>(DQN, PPO, Rainbow)"]
    end
    
    CLI --> Config
    Config --> CityflowEnv
    Policy --> CityflowEnv
    
    CityflowEnv --> ObsRunner
    CityflowEnv --> ActionRunner
    CityflowEnv --> RewardRunner
    
    CityflowEnv --> CityFlow
    CityFlow --> RoadNet
    CityFlow --> FlowFile
    
    ObsRunner --> CityFlow
    ActionRunner --> CityFlow
    RewardRunner --> CityFlow
```

Sources: [README.md:118-120](), [README.md:128-129]()

## Training and Evaluation

### Training with RL Policies

To train an RL policy on the Grid Environment, use the `cityflow_train` entry point with the grid configuration file:

```bash
cityflow_train -e ./smartcross/envs/cityflow_grid/cityflow_grid_config.json \
               -d entry/cityflow_config/cityflow_grid_ppo_default_config.py
```

**Command Arguments:**
- `-e`: Path to the environment configuration file
- `-d`: Path to the DI-engine policy configuration file

The training system supports multiple RL algorithms:
- **DQN**: Deep Q-Network for discrete action spaces
- **PPO**: Proximal Policy Optimization (off-policy variant)
- **Rainbow**: Advanced DQN with multiple extensions

For details on policy configurations, see [RL Policies](#3.2).

### Evaluation with Baseline Policies

To evaluate baseline policies or trained models:

```bash
cityflow_eval -e smartcross/envs/cityflow_grid/cityflow_auto_grid_config.json \
              -d entry/cityflow_config/cityflow_eval_default_config.py \
              -p fix
```

**Supported Baseline Policies:**
- `random`: Randomly selects actions at each step
- `fix`: Fixed-time control with predetermined phase durations

For trained model evaluation, specify the checkpoint path instead of a baseline policy name. See [Evaluation](#4.4) for more details.

Sources: [README.md:77-81](), [README.md:92-96]()

## Key Features

### Varied Lane Configurations

Unlike standard academic grid networks that use uniform lane counts, the Grid Environment features asymmetric lane configurations:

- **Horizontal roads**: Different lane counts than vertical roads
- **Realistic capacity**: Reflects real-world scenarios where major and minor roads intersect
- **Challenging coordination**: Agents must handle asymmetric traffic flows

This design creates more complex optimization challenges where simple symmetric policies may not perform well.

### Complex Vehicle Routes

The environment includes sophisticated vehicle routing patterns:

- **Multiple turning movements**: Left turns, right turns, and through movements at each intersection
- **Route diversity**: Vehicles have varied origin-destination pairs across the network
- **Realistic flow patterns**: Traffic flows simulate real-world driving behavior rather than simplified academic scenarios

These complex routes increase the difficulty of learning effective control policies, as agents must coordinate signal timing across multiple intersections to optimize network-wide performance.

### Single-Agent vs Multi-Agent

The Grid Environment supports both control paradigms with the same configuration:

| Mode | Description | Configuration |
|------|-------------|---------------|
| Single-Agent | One centralized agent controls all 6 intersections | Default configuration with centralized observation and action spaces |
| Multi-Agent | 6 independent agents, one per intersection | Set multi-agent flag in configuration (see [Multi-Agent Configuration](#5.4)) |

Sources: [docs/source/envs/cf_grid_env.rst:4-9](), [README.md:29-30]()

## Replay and Visualization

CityFlow provides a replay functionality that can be used to visualize trained policies or debug environment behavior.

### Generated Files

During environment execution, CityFlow may generate replay files in the `smartcross/envs/cityflow_grid` directory:

- `replay_auto.txt`: Replay data containing vehicle positions and signal states over time
- `replay_auto_roadnet.json`: Roadmap definition for the replay viewer

### Important Considerations

⚠️ **Storage Management**: Replay files are **not automatically cleared** between episodes and can grow very large over multiple training runs. It is recommended to manually delete these files regularly:

```bash
cd smartcross/envs/cityflow_grid
rm -f replay_auto.txt replay_auto_roadnet.json
```

These files are primarily useful for:
- Visualizing trained policy behavior in a web-based viewer
- Debugging environment issues
- Creating demonstrations for presentations

They are **not required** for training or evaluation and can be safely deleted to save disk space.

Sources: [docs/source/envs/cf_grid_env.rst:27-32]()

## Code Structure

The Grid Environment implementation relies on several key files:

```mermaid
graph TB
    subgraph "Configuration Files"
        GridConfig["cityflow_grid_config.json"]
        AutoConfig["cityflow_auto_grid_config.json"]
        RoadFiles["Roadmap and Flow Files<br/>(*.json)"]
    end
    
    subgraph "Core Implementation"
        CityflowEnv["smartcross/envs/cityflow_env.py<br/>CityflowEnv class"]
        ObsModule["smartcross/envs/obs/<br/>Observation implementations"]
        ActionModule["smartcross/envs/action/<br/>Action implementations"]
        RewardModule["smartcross/envs/reward/<br/>Reward implementations"]
    end
    
    subgraph "Entry Points"
        Train["entry/cityflow_train"]
        Eval["entry/cityflow_eval"]
        PolicyConfig["entry/cityflow_config/<br/>Policy configs"]
    end
    
    subgraph "Testing"
        Tests["smartcross/envs/tests/<br/>test_cityflow_env.py"]
    end
    
    GridConfig --> CityflowEnv
    AutoConfig --> CityflowEnv
    RoadFiles --> CityflowEnv
    
    CityflowEnv --> ObsModule
    CityflowEnv --> ActionModule
    CityflowEnv --> RewardModule
    
    Train --> PolicyConfig
    Train --> CityflowEnv
    Eval --> PolicyConfig
    Eval --> CityflowEnv
    
    Tests --> CityflowEnv
```

### Key File Paths

| Component | Path | Description |
|-----------|------|-------------|
| Environment Implementation | `smartcross/envs/cityflow_env.py` | CityflowEnv class that wraps CityFlow simulator |
| Grid Configuration | `smartcross/envs/cityflow_grid/cityflow_grid_config.json` | Environment parameters for RL training |
| Baseline Configuration | `smartcross/envs/cityflow_grid/cityflow_auto_grid_config.json` | Configuration for fixed-time control |
| Training Entry Point | `entry/cityflow_train` | Command-line script for training |
| Evaluation Entry Point | `entry/cityflow_eval` | Command-line script for evaluation |
| Policy Configurations | `entry/cityflow_config/` | DI-engine policy configuration files |
| Tests | `smartcross/envs/tests/test_cityflow_env.py` | Unit tests for CityFlow environments |

Sources: [README.md:101-153](), [setup.py:40-44]()

## Usage Examples

### Example 1: Training a PPO Policy

```bash
# Train PPO on the Grid Environment
cityflow_train -e ./smartcross/envs/cityflow_grid/cityflow_grid_config.json \
               -d entry/cityflow_config/cityflow_grid_ppo_default_config.py
```

This command:
1. Loads the grid environment configuration
2. Initializes a PPO policy with default hyperparameters
3. Creates 15 parallel collector environments for data gathering
4. Trains the policy using the DI-engine framework
5. Saves checkpoints periodically in the output directory

### Example 2: Evaluating a Fixed-Time Policy

```bash
# Evaluate baseline fixed-time control
cityflow_eval -e smartcross/envs/cityflow_grid/cityflow_auto_grid_config.json \
              -d entry/cityflow_config/cityflow_eval_default_config.py \
              -p fix
```

This command:
1. Loads the auto grid configuration (with fixed-time control parameters)
2. Runs the fixed-time policy for multiple episodes
3. Reports performance metrics (queue length, wait time, throughput, etc.)

### Example 3: Single-Agent vs Multi-Agent

To switch between single-agent and multi-agent modes, modify the configuration file or use separate configuration files. The key difference is in how observations and actions are structured:

- **Single-Agent**: One large observation vector concatenating all intersection states; one action vector for all intersections
- **Multi-Agent**: Dictionary of observations/actions, one per intersection; each agent makes independent decisions

See [Multi-Agent Configuration](#5.4) for detailed setup instructions.

Sources: [README.md:77-96]()

---

