<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-smartcross · extra page WJ3 Environment · fetched 2026-12-07 -->

# WJ3 Environment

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

This document describes the **WJ3 environment**, a SUMO-based traffic simulation environment that models a real-world road network extracted from the Wangjing (望京) area of Beijing, China. The WJ3 environment features 3 signalized intersections and serves as a realistic testbed for evaluating reinforcement learning policies on actual urban traffic patterns.

For general information about SUMO environments, see [SUMO Environments](#2.1). For the SUMO environment implementation details, see [SumoEnv Implementation](#2.1.1). For the synthetic arterial environment with 7 crossings, see [Arterial 7 Environment](#2.1.3).

## Overview

The WJ3 environment is a small-scale real-world road network designed for rapid experimentation with RL traffic signal control policies. It provides:

- **Real roadmap topology**: Extracted from actual Beijing urban infrastructure
- **3 signalized intersections**: Arranged in a linear arterial configuration
- **Variable lane configurations**: 3-5 lanes per direction with flared geometry
- **Single-agent and multi-agent modes**: One-step configuration switch between centralized and distributed control
- **SUMO integration**: Full access to SUMO's microscopic traffic simulation features

The environment is particularly useful for testing policy performance on realistic road geometries before scaling to larger networks.

```mermaid
graph TB
    subgraph "WJ3 Environment System"
        Config["sumo_wj3_default_config.yaml<br/>sumo_wj3_multi_agent_config.yaml"]
        RoadNet["sumo_wj3/<br/>Network Files"]
        
        Config --> SumoEnv["SumoEnv<br/>smartcross.envs.sumo_env"]
        RoadNet --> SumoEnv
        
        SumoEnv --> Crossings["3 × Crossing<br/>smartcross.envs.crossing"]
        SumoEnv --> SUMO["SUMO Simulator<br/>traci connection"]
        
        Crossings --> ObsRunner["SumoObsRunner"]
        Crossings --> ActionRunner["SumoActionRunner"]
        Crossings --> RewardRunner["SumoRewardRunner"]
        
        ObsRunner --> Agent["RL Agent<br/>DQN/PPO/Rainbow"]
        ActionRunner --> Agent
        RewardRunner --> Agent
    end
    
    style Config fill:#f9f9f9
    style RoadNet fill:#f9f9f9
    style SumoEnv fill:#e8f4f8
    style SUMO fill:#e8f8e8
```

**Diagram: WJ3 Environment Architecture**

Sources: [README.md:134](), [docs/source/envs/wj3_env.rst:1-27](), [smartcross/envs/sumo_env.py]()

## Road Network Structure

### Physical Layout

The WJ3 road network consists of three signalized intersections aligned along a main arterial corridor. The network topology was extracted from OpenStreetMap data of the Wangjing area in Beijing's Chaoyang District.

| Property | Value |
|----------|-------|
| Number of Crossings | 3 |
| Network Type | Real-world arterial |
| Geographic Origin | Wangjing (望京), Beijing |
| Crossing Arrangement | Linear (single arterial) |
| Directions per Crossing | 4 (North, South, East, West) |
| Lanes per Direction | 3-5 (varies by approach) |
| Lane Geometry | Flared (widened near intersection) |

### Intersection Characteristics

Each of the three signalized intersections in WJ3 has the following features:

- **Four-way intersections**: All crossings have four approaches (N/S/E/W)
- **Variable lane counts**: Different approaches have 3, 4, or 5 lanes depending on traffic demand patterns
- **Lane flaring**: Lanes widen near the intersection to provide additional capacity for turning movements
- **Realistic signal phases**: Signal timing follows standard Chinese traffic control patterns

```mermaid
graph LR
    subgraph "WJ3 Road Network"
        West["West<br/>Boundary"]
        C1["Crossing 1<br/>wj3_1"]
        C2["Crossing 2<br/>wj3_2"]
        C3["Crossing 3<br/>wj3_3"]
        East["East<br/>Boundary"]
        
        West -->|"Main Arterial"| C1
        C1 -->|"~300m"| C2
        C2 -->|"~300m"| C3
        C3 --> East
        
        C1N["North/South<br/>Side Roads"] -.->|"T-junction or<br/>4-way"| C1
        C2N["North/South<br/>Side Roads"] -.->|"T-junction or<br/>4-way"| C2
        C3N["North/South<br/>Side Roads"] -.->|"T-junction or<br/>4-way"| C3
    end
    
    style C1 fill:#e8f4f8
    style C2 fill:#e8f4f8
    style C3 fill:#e8f4f8
```

**Diagram: WJ3 Linear Arterial Configuration**

Sources: [docs/source/envs/wj3_env.rst:4-14]()

### Network Files

The SUMO network files are located in [smartcross/envs/sumo_wj3/](). This directory contains:

| File | Purpose |
|------|---------|
| `*.net.xml` | SUMO road network definition (nodes, edges, connections) |
| `*.rou.xml` | Traffic flow routes and vehicle definitions |
| `*.add.xml` | Additional elements (detectors, traffic lights) |
| `*.sumocfg` | SUMO configuration file linking all components |
| `*.det.xml` | Detector definitions for traffic measurements |

Sources: [docs/source/envs/wj3_env.rst:24-25]()

## Configuration

### Configuration Files

WJ3 provides two primary configuration files:

1. **`sumo_wj3_default_config.yaml`** - Single-agent centralized control
2. **`sumo_wj3_multi_agent_config.yaml`** - Multi-agent distributed control

Both files are located at [smartcross/envs/]() and follow the same structure with different agent configuration parameters.

```mermaid
graph TB
    subgraph "Configuration System"
        UserChoice["User Selection"]
        
        SingleAgent["sumo_wj3_default_config.yaml"]
        MultiAgent["sumo_wj3_multi_agent_config.yaml"]
        
        UserChoice -->|"Single-agent mode"| SingleAgent
        UserChoice -->|"Multi-agent mode"| MultiAgent
        
        SingleAgent --> EnvConfig["Environment Parameters"]
        MultiAgent --> EnvConfig
        
        EnvConfig --> NetPath["net_path: sumo_wj3/*.sumocfg"]
        EnvConfig --> ObsConfig["obs_type: lane_vehicle_num"]
        EnvConfig --> ActionConfig["action_type: 0 (discrete)"]
        EnvConfig --> RewardConfig["reward_type: queue_len"]
        EnvConfig --> EpisodeConfig["episode_steps: 3600"]
        
        EnvConfig --> Compile["compile_config()<br/>smartcross.utils.config_utils"]
        Compile --> SumoEnvInit["SumoEnv.__init__()"]
    end
    
    style SingleAgent fill:#f9f9f9
    style MultiAgent fill:#f9f9f9
    style Compile fill:#e8f4f8
```

**Diagram: WJ3 Configuration Loading**

Sources: [README.md:134-135](), [docs/source/envs/wj3_env.rst:24-27]()

### Key Configuration Parameters

The WJ3 configuration files specify parameters across several categories:

**Environment Parameters:**
```yaml
# Core settings
env_name: 'sumo_wj3'
net_path: 'smartcross/envs/sumo_wj3/wj3.sumocfg'
max_episode_steps: 3600

# Simulation timing
yellow_duration: 4
green_duration: 40

# GUI display (optional)
gui: false
```

**Observation Configuration:**
```yaml
# Observation type selection
obs:
  obs_type: 'lane_vehicle_num'  # or 'lane_vehicle', 'phase_lane_vehicle_num', etc.
```

**Action Configuration:**
```yaml
# Action space type
action:
  action_type: 0  # Discrete action space
```

**Reward Configuration:**
```yaml
# Reward function selection
reward:
  reward_type: 'queue_len'  # or 'wait_time', 'delay_time', 'pressure'
```

For detailed information on observation, action, and reward types, see [Observation System](#2.4), [Action System](#2.5), and [Reward System](#2.6).

Sources: [docs/source/envs/wj3_env.rst:26-27]()

## Usage

### Training

To train an RL policy on the WJ3 environment, use the `sumo_train` entry point. This requires both an environment configuration file and a DI-engine policy configuration file.

**Example: Training DQN on WJ3 (Single-Agent)**
```bash
sumo_train -e smartcross/envs/sumo_wj3_default_config.yaml \
           -d entry/config/sumo_wj3_dqn_default_config.py
```

**Example: Training PPO on WJ3 (Multi-Agent)**
```bash
sumo_train -e smartcross/envs/sumo_wj3_multi_agent_config.yaml \
           -d entry/config/sumo_wj3_ppo_default_config.py
```

The training process follows this flow:

```mermaid
sequenceDiagram
    participant CLI as sumo_train<br/>entry/sumo_train
    participant Config as compile_config()<br/>smartcross.utils.config_utils
    participant EnvManager as Environment Manager
    participant WJ3 as SumoEnv<br/>WJ3 Instance
    participant Learner as BaseLearner<br/>DI-engine
    
    CLI->>Config: Load configs<br/>(env yaml + policy py)
    Config->>Config: Merge and validate
    Config-->>CLI: Compiled config
    
    CLI->>EnvManager: Create environment manager
    EnvManager->>WJ3: Create 15 collector envs
    EnvManager->>WJ3: Create 1 evaluator env
    
    CLI->>Learner: Initialize policy and learner
    
    loop Training Loop
        EnvManager->>WJ3: reset()
        WJ3-->>EnvManager: Initial observation
        EnvManager->>Learner: Collect experience
        Learner->>Learner: Update policy
        Learner->>EnvManager: Evaluate periodically
    end
    
    Learner->>CLI: Save checkpoint
```

**Diagram: WJ3 Training Flow**

Sources: [README.md:69-75]()

### Evaluation

To evaluate a trained policy or baseline policy on WJ3, use the `sumo_eval` entry point.

**Example: Evaluating Random Policy**
```bash
sumo_eval -p random -e smartcross/envs/sumo_wj3_default_config.yaml
```

**Example: Evaluating Fixed-Time Policy**
```bash
sumo_eval -p fix -e smartcross/envs/sumo_wj3_default_config.yaml
```

**Example: Evaluating Trained RL Policy**
```bash
sumo_eval -e smartcross/envs/sumo_wj3_default_config.yaml \
          -d entry/config/sumo_wj3_dqn_default_config.py \
          -c /path/to/checkpoint.pth
```

The evaluation collects metrics including:
- Average queue length
- Average waiting time
- Average delay time
- Episode reward
- Throughput (vehicles served)

Sources: [README.md:84-90]()

## Environment Lifecycle

### Initialization

When the WJ3 environment is instantiated, the following initialization sequence occurs:

```mermaid
sequenceDiagram
    participant User
    participant SumoEnv as SumoEnv<br/>smartcross.envs.sumo_env
    participant SUMO as SUMO<br/>traci.start()
    participant Crossings as Crossing Objects
    participant Runners as Obs/Action/Reward Runners
    
    User->>SumoEnv: __init__(config)
    SumoEnv->>SumoEnv: Parse config parameters
    SumoEnv->>SumoEnv: Set net_path, episode_steps
    SumoEnv->>Runners: Create runner instances
    
    User->>SumoEnv: reset()
    SumoEnv->>SUMO: traci.start(sumo_cmd)
    SUMO-->>SumoEnv: Connection established
    
    SumoEnv->>SumoEnv: Get traffic light IDs
    loop For each traffic light
        SumoEnv->>Crossings: Create Crossing(tls_id)
        Crossings->>SUMO: Query initial state
    end
    
    SumoEnv->>Runners: reset()
    Runners->>Crossings: Get initial metrics
    Crossings-->>Runners: Phase, lane counts, etc.
    Runners-->>SumoEnv: Initial observation
    
    SumoEnv-->>User: obs, info
```

**Diagram: WJ3 Environment Initialization**

Sources: [smartcross/envs/sumo_env.py]()

### Step Execution

Each environment step in WJ3 executes the following sequence:

1. **Action Processing**: Convert agent action to signal phase changes
2. **Yellow Phase**: Execute yellow signal for `yellow_duration` steps
3. **Green Phase**: Execute green signal for `green_duration` steps
4. **State Update**: Query SUMO for latest vehicle data
5. **Observation Collection**: Gather metrics from all crossings
6. **Reward Calculation**: Compute reward based on traffic metrics

```mermaid
graph TD
    Start["step(action)"] --> ActionRunner["ActionRunner.get(action)"]
    ActionRunner --> ProcessAction["Process with last_action<br/>Add yellow phase"]
    ProcessAction --> YellowPhase["Set yellow phases<br/>simulationStep() × yellow_duration"]
    YellowPhase --> GreenPhase["Set green phases<br/>simulationStep() × green_duration"]
    
    GreenPhase --> UpdateCrossings["For each Crossing:<br/>update_timestep()"]
    UpdateCrossings --> QuerySUMO["Query vehicle data via traci"]
    
    QuerySUMO --> GetObs["ObsRunner.get()"]
    GetObs --> CollectMetrics["Collect from Crossings:<br/>phase, lane_count, etc."]
    
    CollectMetrics --> GetReward["RewardRunner.get()"]
    GetReward --> CalcReward["Calculate from Crossings:<br/>queue_len, wait_time, etc."]
    
    CalcReward --> CheckDone["Check if episode done<br/>timestep >= max_episode_steps"]
    CheckDone --> Return["Return obs, reward, done, info"]
    
    style Start fill:#e8f4f8
    style Return fill:#e8f4f8
```

**Diagram: WJ3 Step Execution Flow**

Sources: [smartcross/envs/sumo_env.py]()

## Agent Configuration Modes

### Single-Agent Mode

In single-agent mode ([smartcross/envs/sumo_wj3_default_config.yaml]()), one centralized agent controls all three traffic signals simultaneously.

**Characteristics:**
- **Observation space**: Concatenated observations from all 3 crossings
- **Action space**: Joint action space (3 discrete actions, one per crossing)
- **State representation**: Global view of entire network
- **Policy**: One shared policy for all crossings

**Observation Structure:**
```python
# For obs_type='lane_vehicle_num', each crossing contributes:
# - Current phase (one-hot encoded)
# - Vehicle count per lane
# Total observation dimension: sum across all 3 crossings
```

**Action Structure:**
```python
# Multi-discrete action space
# action = [phase_for_crossing1, phase_for_crossing2, phase_for_crossing3]
# Each crossing typically has 4-8 possible phases
```

### Multi-Agent Mode

In multi-agent mode ([smartcross/envs/sumo_wj3_multi_agent_config.yaml]()), each traffic signal is controlled by an independent agent.

**Characteristics:**
- **Observation space**: Per-crossing local observations
- **Action space**: Per-crossing discrete actions
- **State representation**: Local view (own crossing + neighbors)
- **Policy**: Separate policy per agent (or shared with local obs)

**Agent Communication:**
Agents can optionally observe neighboring crossing states depending on the observation configuration. This enables implicit coordination through state-based communication.

```mermaid
graph LR
    subgraph "Single-Agent Mode"
        SA_Obs["Global Observation<br/>All 3 crossings"]
        SA_Policy["Single Policy"]
        SA_Action["Joint Action<br/>[a1, a2, a3]"]
        
        SA_Obs --> SA_Policy
        SA_Policy --> SA_Action
    end
    
    subgraph "Multi-Agent Mode"
        MA_Obs1["Local Obs 1<br/>Crossing 1"]
        MA_Obs2["Local Obs 2<br/>Crossing 2"]
        MA_Obs3["Local Obs 3<br/>Crossing 3"]
        
        MA_Policy1["Policy 1"]
        MA_Policy2["Policy 2"]
        MA_Policy3["Policy 3"]
        
        MA_Action1["Action 1"]
        MA_Action2["Action 2"]
        MA_Action3["Action 3"]
        
        MA_Obs1 --> MA_Policy1
        MA_Obs2 --> MA_Policy2
        MA_Obs3 --> MA_Policy3
        
        MA_Policy1 --> MA_Action1
        MA_Policy2 --> MA_Action2
        MA_Policy3 --> MA_Action3
        
        MA_Obs1 -.neighbor info.-> MA_Policy2
        MA_Obs2 -.neighbor info.-> MA_Policy1
        MA_Obs2 -.neighbor info.-> MA_Policy3
        MA_Obs3 -.neighbor info.-> MA_Policy2
    end
    
    style SA_Policy fill:#e8f4f8
    style MA_Policy1 fill:#e8f8e8
    style MA_Policy2 fill:#e8f8e8
    style MA_Policy3 fill:#e8f8e8
```

**Diagram: Single-Agent vs Multi-Agent Control Modes**

Sources: [README.md:134-135](), [docs/source/envs/wj3_env.rst:26-27]()

## Integration with DI-smartcross Components

The WJ3 environment integrates with the broader DI-smartcross system through standardized interfaces:

```mermaid
graph TB
    subgraph "Entry Point Layer"
        Train["sumo_train<br/>entry/sumo_train"]
        Eval["sumo_eval<br/>entry/sumo_eval"]
    end
    
    subgraph "Configuration Layer"
        EnvConfig["sumo_wj3_default_config.yaml"]
        PolicyConfig["sumo_wj3_dqn_default_config.py"]
        Compile["compile_config()<br/>smartcross.utils.config_utils"]
    end
    
    subgraph "Environment Layer - WJ3"
        SumoEnv["SumoEnv<br/>smartcross.envs.sumo_env"]
        Crossing["Crossing × 3<br/>smartcross.envs.crossing"]
        ObsRunner["SumoObsRunner<br/>smartcross.envs.obs"]
        ActionRunner["SumoActionRunner<br/>smartcross.envs.action"]
        RewardRunner["SumoRewardRunner<br/>smartcross.envs.reward"]
    end
    
    subgraph "Simulator Layer"
        SUMO["SUMO Simulator<br/>traci connection"]
        NetFiles["sumo_wj3/<br/>*.net.xml, *.rou.xml"]
    end
    
    subgraph "Policy Layer"
        DIEngine["DI-engine Framework"]
        Policy["DQN/PPO/Rainbow"]
        Learner["BaseLearner"]
        Collector["Collector"]
    end
    
    Train --> Compile
    Eval --> Compile
    EnvConfig --> Compile
    PolicyConfig --> Compile
    
    Compile --> SumoEnv
    Compile --> DIEngine
    
    SumoEnv --> Crossing
    SumoEnv --> ObsRunner
    SumoEnv --> ActionRunner
    SumoEnv --> RewardRunner
    
    ObsRunner --> Crossing
    ActionRunner --> Crossing
    RewardRunner --> Crossing
    
    SumoEnv --> SUMO
    SUMO --> NetFiles
    
    DIEngine --> Policy
    Policy --> Learner
    Policy --> Collector
    
    Collector --> SumoEnv
    Learner --> Policy
    
    style SumoEnv fill:#e8f4f8
    style Crossing fill:#e8f4f8
    style SUMO fill:#e8f8e8
```

**Diagram: WJ3 Integration with DI-smartcross System**

Sources: [README.md:69-90](), [smartcross/envs/sumo_env.py]()

## Customization

### Modifying Traffic Flows

To adjust traffic demand patterns in WJ3, modify the route files in [smartcross/envs/sumo_wj3/](). SUMO route files (`.rou.xml`) define:

- Vehicle insertion rates (vehicles per hour)
- Route distributions (origin-destination pairs)
- Vehicle types (car, bus, truck)
- Departure times

**Example route modification:**
```xml
<!-- Increase traffic flow on main arterial -->
<flow id="flow_east_west" from="edge_west" to="edge_east" 
      begin="0" end="3600" vehsPerHour="1500"/>
```

### Changing Signal Timing

The default yellow and green durations can be modified in the configuration file:

```yaml
# In sumo_wj3_default_config.yaml
yellow_duration: 4   # seconds
green_duration: 40   # seconds
```

These parameters affect the granularity of agent control and the responsiveness of the signal system.

### Custom Observation Types

WJ3 supports multiple observation types through the configuration. To use a custom observation, modify the config:

```yaml
obs:
  obs_type: 'phase_lane_vehicle_num'  # Includes phase information
  # or 'lane_vehicle'                  # Full vehicle state
  # or 'lane_vehicle_num'              # Just vehicle counts
```

For implementing entirely new observation types, see [Custom Observations](#7.2).

### Custom Reward Functions

WJ3 supports multiple built-in reward functions. To change the reward function, modify the config:

```yaml
reward:
  reward_type: 'queue_len'    # Minimize queue length (default)
  # or 'wait_time'            # Minimize waiting time
  # or 'delay_time'           # Minimize delay time
  # or 'pressure'             # Minimize pressure (lane imbalance)
```

For implementing custom reward functions, see [Custom Rewards](#7.4).

Sources: [docs/source/envs/wj3_env.rst:26-27]()

## Performance Considerations

### Episode Duration

The default episode length is 3600 simulation seconds (1 hour), which is controlled by:

```yaml
max_episode_steps: 3600
```

This corresponds to approximately 90 agent steps with default timing (40s green + 4s yellow per step).

### Computational Requirements

The WJ3 environment is computationally lightweight:

- **SUMO simulation**: ~10-20 steps/second on standard CPU
- **Observation processing**: Minimal overhead (simple vehicle counting)
- **Multi-environment parallelization**: Supports 15+ parallel environments for training

### Training Time

Typical training times on WJ3 (single-agent DQN):
- **Environment steps**: 1-2M steps to convergence
- **Wall-clock time**: 2-4 hours on 4-core CPU with 15 parallel environments
- **Evaluation frequency**: Every 10,000 steps (approximately)

The small network size makes WJ3 ideal for rapid prototyping and algorithm development before scaling to larger environments like [Arterial 7](#2.1.3).

Sources: [README.md:62-66]()

## File Structure Summary

The complete file structure for WJ3:

```
smartcross/envs/
├── sumo_wj3_default_config.yaml        # Single-agent configuration
├── sumo_wj3_multi_agent_config.yaml    # Multi-agent configuration
├── sumo_wj3/                           # Network files directory
│   ├── wj3.net.xml                     # Road network definition
│   ├── wj3.rou.xml                     # Traffic flow routes
│   ├── wj3.sumocfg                     # SUMO configuration
│   ├── wj3.add.xml                     # Additional elements
│   └── wj3.det.xml                     # Detector definitions
└── sumo_env.py                         # Environment implementation

entry/
├── sumo_train                          # Training entry point
├── sumo_eval                           # Evaluation entry point
└── config/
    └── sumo_wj3_dqn_default_config.py  # Example DQN policy config
```

Sources: [README.md:101-154](), [docs/source/envs/wj3_env.rst:24-27]()

---

