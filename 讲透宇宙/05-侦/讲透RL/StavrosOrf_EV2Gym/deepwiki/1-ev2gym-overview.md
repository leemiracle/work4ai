<!-- source: DeepWiki mcp.deepwiki.com · repo StavrosOrf/EV2Gym · page 1 EV2Gym Overview · fetched 2026-12-07 -->

# EV2Gym Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)

</details>



This document introduces EV2Gym, a comprehensive simulation environment for developing and evaluating electric vehicle (EV) smart charging algorithms. EV2Gym provides a realistic, configurable platform that supports multiple algorithm types including heuristics, model predictive control (MPC), mathematical programming, and reinforcement learning (RL).

For specific installation instructions, see [Installation and Setup](#1.1). For detailed configuration options, see [Configuration System](#2.3). For training RL agents, see [Reinforcement Learning](#3.3).

## Purpose and Core Capabilities

EV2Gym serves as a standardized testbed for EV charging research, enabling researchers to:

- **Develop algorithms**: Support for any control algorithm type from simple heuristics to complex RL agents
- **Benchmark performance**: Compare different approaches using consistent metrics and realistic scenarios  
- **Simulate realistic scenarios**: Uses real-world data for EV arrival patterns, electricity prices, and load profiles
- **Ensure reproducibility**: Provides replay functionality and deterministic simulation capabilities

The simulator implements a Gymnasium-compatible interface, making it immediately compatible with popular RL frameworks like Stable Baselines 3.

**Sources**: [README.md:1-46](), [docs/index.rst:6-12]()

## System Architecture Overview

The EV2Gym system consists of several interconnected components that work together to provide a comprehensive simulation environment:

```mermaid
graph TB
    subgraph "Core Environment"
        EV2Gym_env["EV2Gym Environment<br/>ev2gym_env.py"]
        CONFIG["YAML Config System<br/>example_config_files/"]
        LOADERS["Data Loaders<br/>loaders.py"]
    end
    
    subgraph "Physical Models"
        EV_Model["EV Model<br/>ev.py"]
        CS_Model["Charging Station<br/>ev_charger.py"] 
        TR_Model["Transformer<br/>transformer.py"]
        GRID["Grid Interface<br/>grid.py"]
    end
    
    subgraph "Control Algorithms"
        HEURISTICS["Heuristic Baselines<br/>heuristics.py"]
        MPC["MPC Controllers<br/>mpc/"]
        GUROBI["Optimal Solvers<br/>gurobi_models/"]
        RL_AGENTS["RL Integration<br/>Stable Baselines 3"]
    end
    
    subgraph "Support Systems"
        REPLAY["Replay System<br/>replay.py"]
        VISUALS["Visualization<br/>plots.py, renderer.py"]
        REWARD["Reward Functions<br/>reward.py"]
        STATE["State Functions<br/>state.py"]
    end
    
    CONFIG --> EV2Gym_env
    LOADERS --> EV2Gym_env
    EV2Gym_env --> Physical Models
    Control Algorithms --> EV2Gym_env
    EV2Gym_env --> Support Systems
    RL_AGENTS --> REWARD
    RL_AGENTS --> STATE
```

**Sources**: [README.md:264-295](), [README.md:297-300](), [ev2gym/models/ev2gym_env.py](), [ev2gym/baselines/](), [ev2gym/rl_agent/]()

## Core Environment Components

### EV2Gym Environment Class

The central `EV2Gym` class in `ev2gym_env.py` implements the Gymnasium interface and orchestrates the entire simulation. It manages the simulation timeline, coordinates physical models, and provides standardized observation/action spaces for algorithms.

```mermaid
graph TD
    EV2Gym["EV2Gym Class"]
    
    subgraph "Core Methods"
        RESET["reset()"]
        STEP["step(actions)"]
        RENDER["render()"]
        CLOSE["close()"]
    end
    
    subgraph "Internal Components"
        TRANSFORMERS["transformers: List[Transformer]"]
        CHARGING_STATIONS["charging_stations: List[ChargingStation]"]
        EV_FLEET["ev_list: List[EV]"]
        GRID_INTERFACE["grid: Grid"]
    end
    
    subgraph "Configuration"
        CONFIG_PARAMS["simulation_length<br/>timescale<br/>v2g_enabled"]
        YAML_CONFIG["YAML Configuration Files"]
    end
    
    EV2Gym --> Core Methods
    EV2Gym --> Internal Components
    YAML_CONFIG --> EV2Gym
    CONFIG_PARAMS --> EV2Gym
```

**Sources**: [README.md:27-46](), [ev2gym/models/ev2gym_env.py](), [README.md:143-262]()

### Physical Model Hierarchy

The simulator models the physical infrastructure from the grid level down to individual EVs:

| Component | File | Purpose |
|-----------|------|---------|
| `Grid` | `grid.py` | Manages electricity pricing and grid-level constraints |
| `Transformer` | `transformer.py` | Models power transformers with capacity limits and loads |
| `ChargingStation` | `ev_charger.py` | Represents multi-port charging infrastructure |
| `EV` | `ev.py` | Models individual electric vehicles with battery dynamics |

**Sources**: [README.md:114-132](), [README.md:236-261]()

## Simulation Workflow

The EV2Gym simulation follows a structured execution pattern that integrates seamlessly with different algorithm types:

```mermaid
flowchart TD
    START(["Simulation Start"]) --> LOAD_CONFIG["Load YAML Config<br/>example_config_files/"]
    LOAD_CONFIG --> LOAD_DATA["Load Historical Data<br/>loaders.py"]
    LOAD_DATA --> INIT_ENV["Initialize EV2Gym<br/>env = EV2Gym(config_file)"]
    
    INIT_ENV --> RESET["env.reset()"]
    RESET --> GET_STATE["Get Initial State<br/>state, info = env.reset()"]
    
    GET_STATE --> AGENT_LOOP["Simulation Loop<br/>for t in range(simulation_length)"]
    AGENT_LOOP --> GET_ACTION["agent.get_action(env)"]
    GET_ACTION --> ENV_STEP["env.step(actions)"]
    
    ENV_STEP --> UPDATE_MODELS["Update Physical Models<br/>EVs, Chargers, Transformers"]
    UPDATE_MODELS --> CALC_REWARDS["Calculate Rewards<br/>reward.py functions"]
    CALC_REWARDS --> CHECK_DONE{"Episode Done?"}
    
    CHECK_DONE -->|No| GET_ACTION
    CHECK_DONE -->|Yes| COLLECT_STATS["Collect Statistics<br/>replay.py, plots.py"]
    COLLECT_STATS --> END(["End"])
```

**Sources**: [README.md:27-46](), [README.md:42-45](), [ev2gym/models/replay.py](), [ev2gym/visuals/plots.py]()

## Algorithm Integration Framework

EV2Gym supports multiple categories of control algorithms through a unified interface:

```mermaid
graph TB
    subgraph "Algorithm Categories"
        HEUR_ALGS["Heuristic Algorithms<br/>heuristics.py"]
        MPC_ALGS["MPC Controllers<br/>mpc/ directory"]
        OPT_ALGS["Optimization Solvers<br/>gurobi_models/"]
        RL_ALGS["RL Algorithms<br/>Stable Baselines 3"]
    end
    
    subgraph "Common Interface"
        GET_ACTION["get_action(env)<br/>method"]
        ENV_STEP["env.step(actions)<br/>Gymnasium API"]
    end
    
    subgraph "Algorithm Examples"
        RR["RoundRobin"]
        CAFP["ChargeAsFastAsPossible"]
        V2G_MPC["V2GProfitMaxOracle"]
        PPO_AGENT["PPO, SAC, DDPG"]
    end
    
    HEUR_ALGS --> GET_ACTION
    MPC_ALGS --> GET_ACTION  
    OPT_ALGS --> GET_ACTION
    RL_ALGS --> ENV_STEP
    
    GET_ACTION --> Algorithm Examples
    ENV_STEP --> Algorithm Examples
```

### Reinforcement Learning Integration

For RL algorithms, EV2Gym provides:

- **Reward Functions**: Located in `reward.py` including `profit_maximization`, `SquaredTrackingErrorReward`
- **State Functions**: Located in `state.py` including `V2G_profit_max`, `PublicPST` 
- **Action Wrappers**: For continuous/discrete action space conversion
- **Gymnasium Registration**: Direct compatibility with `gym.make('EV2Gym-v1')`

**Sources**: [README.md:47-80](), [ev2gym/baselines/heuristics.py](), [ev2gym/baselines/mpc/](), [ev2gym/baselines/gurobi_models/](), [ev2gym/rl_agent/reward.py](), [ev2gym/rl_agent/state.py]()

## Configuration and Data Sources

EV2Gym uses YAML configuration files to specify simulation parameters, located in `example_config_files/`. The system incorporates realistic data from multiple open-source datasets:

| Data Source | Purpose | Integration |
|-------------|---------|-------------|
| ElaadNL | EV arrival patterns and energy requirements | `loaders.py` |
| Pecan Street | Residential load profiles | `loaders.py` |
| Renewables Ninja | Solar PV generation data | `loaders.py` |
| ENTSO-e | Historical electricity prices | `loaders.py` |
| RVO Survey | EV and charger specifications | Configuration files |

**Sources**: [README.md:105-111](), [README.md:143-262](), [ev2gym/example_config_files/](), [ev2gym/utilities/loaders.py]()

---

