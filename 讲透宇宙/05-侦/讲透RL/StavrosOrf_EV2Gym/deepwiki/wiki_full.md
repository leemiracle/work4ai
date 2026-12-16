# Page: EV2Gym Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/requirements.txt](docs/requirements.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing EV2Gym and configuring the required dependencies. It covers system requirements, installation methods, dependency management, and verification steps needed to get the EV2Gym simulation environment running.

For information about configuring simulations after installation, see [Configuration System](#2.3). For basic usage examples, see [Basic Usage](#5.1).

## System Requirements

EV2Gym requires Python 3.6 or higher, with Python 3.11 recommended for optimal compatibility. The system has been tested on Ubuntu 22.04 and should work on most Unix-like systems and Windows.

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Python | ≥ 3.6 | Python 3.11 recommended |
| Operating System | Ubuntu 22.04+ / Windows / macOS | Ubuntu 22.04 used for documentation builds |
| Memory | 4GB+ RAM | Depends on simulation size |
| Disk Space | 1GB+ | For dependencies and data files |

**Sources:** [.readthedocs.yaml:8-12](), [setup.py:19]()

## Installation Methods

### Method 1: PyPI Installation (Recommended)

Install EV2Gym directly from PyPI using pip:

```bash
pip install ev2gym
```

This installs the stable release version 1.1.0 with all required dependencies automatically.

### Method 2: Development Installation

For development or to access the latest features, clone the repository and install in development mode:

```bash
git clone https://github.com/StavrosOrf/EV2Gym.git
cd EV2Gym
pip install -e .
```

The `-e` flag installs in editable mode, allowing you to modify the code and see changes immediately.

**Sources:** [setup.py:9-11]()

## Dependency Architecture

The following diagram shows how EV2Gym's core dependencies interact with different system components:

**EV2Gym Dependency Structure**
```mermaid
graph TB
    subgraph "EV2Gym Core Package"
        CORE["ev2gym==1.1.0"]
    end
    
    subgraph "Environment Interface"
        GYM["gymnasium==0.29.0"]
    end
    
    subgraph "Configuration & Data"
        YAML["pyyaml"]
        PANDAS["pandas==2.0"]
        NUMPY["numpy==1.23"]
    end
    
    subgraph "Visualization & Analysis"
        MPL["matplotlib==3.7"]
        NX["networkx==3.0"]
    end
    
    subgraph "Optimization"
        GUROBI["gurobipy"]
    end
    
    subgraph "Documentation Build"
        SPHINX_API["sphinx-autoapi==3.1.0a3"]
        SPHINX_THEME["sphinx-rtd-theme"]
    end
    
    CORE --> GYM
    CORE --> YAML
    CORE --> PANDAS
    CORE --> MPL
    CORE --> NX
    CORE --> GUROBI
    
    PANDAS --> NUMPY
    MPL --> NUMPY
    
    SPHINX_API -.-> CORE
    SPHINX_THEME -.-> CORE
    
    GYM -.->|"Provides base.Env"| CORE
    YAML -.->|"Loads config files"| CORE
    PANDAS -.->|"Handles CSV data"| CORE
    GUROBI -.->|"Optimal solutions"| CORE
```

**Sources:** [setup.py:29-36](), [requirements.txt:1-7](), [docs/requirements.txt:1-2]()

## Installation Process Flow

The following diagram illustrates the complete installation and verification workflow:

**Installation and Verification Workflow**
```mermaid
flowchart TD
    START(["Start Installation"]) --> CHECK_PYTHON{"Check Python ≥ 3.6"}
    CHECK_PYTHON -->|"No"| INSTALL_PYTHON["Install Python 3.11+"]
    CHECK_PYTHON -->|"Yes"| CHOOSE_METHOD{"Installation Method?"}
    
    INSTALL_PYTHON --> CHOOSE_METHOD
    
    CHOOSE_METHOD -->|"Stable"| PIP_INSTALL["pip install ev2gym"]
    CHOOSE_METHOD -->|"Development"| CLONE_REPO["git clone repository"]
    
    CLONE_REPO --> DEV_INSTALL["pip install -e ."]
    
    PIP_INSTALL --> VERIFY_DEPS["Verify Dependencies"]
    DEV_INSTALL --> VERIFY_DEPS
    
    VERIFY_DEPS --> CHECK_GYMNASIUM{"gymnasium available?"}
    CHECK_GYMNASIUM -->|"No"| DEP_ERROR["Dependency Error"]
    CHECK_GYMNASIUM -->|"Yes"| CHECK_GUROBI{"gurobipy available?"}
    
    CHECK_GUROBI -->|"No"| GUROBI_SETUP["Setup Gurobi License<br/>(if needed)"]
    CHECK_GUROBI -->|"Yes"| IMPORT_TEST["Import Test:<br/>import ev2gym"]
    
    GUROBI_SETUP --> IMPORT_TEST
    
    IMPORT_TEST --> TEST_PASS{"Import Success?"}
    TEST_PASS -->|"No"| TROUBLESHOOT["Troubleshoot Issues"]
    TEST_PASS -->|"Yes"| SUCCESS(["Installation Complete"])
    
    DEP_ERROR --> MANUAL_INSTALL["pip install -r requirements.txt"]
    MANUAL_INSTALL --> CHECK_GYMNASIUM
    
    TROUBLESHOOT --> MANUAL_INSTALL
```

**Sources:** [setup.py:19](), [setup.py:29-36](), [requirements.txt:1-7]()

## Core Dependencies

### Required Dependencies

The following packages are automatically installed with EV2Gym:

| Package | Version | Purpose |
|---------|---------|---------|
| `gymnasium` | 0.29.0 | Provides the base environment interface |
| `pyyaml` | Latest | Configuration file parsing |
| `matplotlib` | 3.7 | Visualization and plotting |
| `pandas` | 2.0 | Data manipulation and CSV handling |
| `networkx` | 3.0 | Network analysis for grid topology |
| `gurobipy` | Latest | Commercial optimization solver |

### Optional Dependencies

For documentation building:
- `sphinx-autoapi==3.1.0a3`: API documentation generation
- `sphinx-rtd-theme`: Read the Docs theme

**Sources:** [setup.py:29-36](), [requirements.txt:1-7](), [docs/requirements.txt:1-2]()

## Gurobi Setup

EV2Gym uses Gurobi for optimal control algorithms. Gurobi requires a license:

### Academic License (Free)
1. Register at [gurobi.com](https://www.gurobi.com) with academic email
2. Download and install Gurobi
3. Obtain academic license key
4. Activate license: `grbgetkey YOUR_LICENSE_KEY`

### Commercial License
Contact Gurobi for commercial licensing options.

### Without Gurobi
EV2Gym will function without Gurobi, but optimal control algorithms in the `ev2gym.baselines` module will not be available.

**Sources:** [setup.py:35]()

## Verification

After installation, verify EV2Gym is working correctly:

### Basic Import Test
```python
import ev2gym
print(f"EV2Gym version: {ev2gym.__version__}")
```

### Environment Creation Test
```python
import ev2gym
import gymnasium as gym

# Create environment with default configuration
env = gym.make('EV2Gym-v1')
print(f"Environment created: {type(env)}")
env.close()
```

### Dependency Check
```python
# Check all core dependencies
import gymnasium
import yaml
import matplotlib
import pandas
import networkx

print("All core dependencies available")

# Optional: Check Gurobi
try:
    import gurobipy
    print("Gurobi available")
except ImportError:
    print("Gurobi not available (optional)")
```

**Sources:** [setup.py:29-36]()

## Troubleshooting

### Common Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Python version | `python_requires ">=3.6"` error | Upgrade to Python 3.6+ |
| Missing dependencies | Import errors | Run `pip install -r requirements.txt` |
| Gurobi license | Gurobi import fails | Set up Gurobi license or skip optimal algorithms |
| Package data | Missing CSV/YAML files | Ensure `include_package_data=True` during install |

### Manual Dependency Installation

If automatic dependency resolution fails:

```bash
# Install specific versions
pip install pandas==2.0
pip install numpy==1.23
pip install matplotlib==3.7
pip install networkx==3.0
pip install gymnasium==0.29.0
pip install pyyaml
```

### Clean Reinstall

For persistent issues:

```bash
pip uninstall ev2gym
pip cache purge
pip install ev2gym
```

**Sources:** [setup.py:19](), [requirements.txt:1-7](), [setup.py:25-28]()

## Next Steps

After successful installation:

1. **Configuration**: Learn about YAML configuration files in [Configuration System](#2.3)
2. **Basic Usage**: Try simple examples in [Basic Usage](#5.1) 
3. **Environment Details**: Understand the core system in [EV2Gym Environment](#2.1)

The installation provides access to the complete EV2Gym simulation environment, including the core gymnasium interface, physical models, baseline algorithms, and evaluation framework.

**Sources:** [setup.py:10-16]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [ev2gym/data/Netherlands_day-ahead-2015-2024.csv](ev2gym/data/Netherlands_day-ahead-2015-2024.csv)
- [ev2gym/models/ev.py](ev2gym/models/ev.py)
- [ev2gym/models/ev2gym_env.py](ev2gym/models/ev2gym_env.py)
- [ev2gym/models/ev_charger.py](ev2gym/models/ev_charger.py)
- [ev2gym/models/replay.py](ev2gym/models/replay.py)
- [ev2gym/models/transformer.py](ev2gym/models/transformer.py)
- [ev2gym/utilities/loaders.py](ev2gym/utilities/loaders.py)
- [example.py](example.py)

</details>



This page documents the fundamental architectural components of the EV2Gym simulation system, including the core simulation engine, physical models, and data management infrastructure. For information about specific control algorithms that operate within this architecture, see [Control Algorithms](#3). For details on training and evaluation workflows, see [Training and Evaluation](#4).

## Simulation Engine Architecture

EV2Gym is built around a central simulation engine that orchestrates the interaction between physical models, data sources, and control algorithms. The core architecture follows a layered design with clear separation of concerns.

```mermaid
graph TB
    subgraph "Core Simulation Layer"
        ENV["EV2Gym<br/>Main Environment Class"]
        RESET["reset()"]
        STEP["step()"]
        OBS["_get_observation()"]
    end
    
    subgraph "Physical Model Layer"
        EV["EV<br/>Electric Vehicle Model"]
        CS["EV_Charger<br/>Charging Station Model"]  
        TR["Transformer<br/>Grid Transformer Model"]
    end
    
    subgraph "Data Management Layer"
        REPLAY["EvCityReplay<br/>Simulation Recording"]
        LOADERS["loaders.py<br/>Data Loading Utilities"]
        CONFIG["YAML Configuration<br/>System Parameters"]
    end
    
    subgraph "Interface Layer"
        GYM["gymnasium.Env<br/>Standard RL Interface"]
        STATE["state_function<br/>Observation Builder"]
        REWARD["reward_function<br/>Reward Calculator"]
    end
    
    ENV --> RESET
    ENV --> STEP  
    ENV --> OBS
    
    ENV --> EV
    ENV --> CS
    ENV --> TR
    
    ENV --> REPLAY
    ENV --> LOADERS
    ENV --> CONFIG
    
    GYM --> ENV
    STATE --> ENV
    REWARD --> ENV
    
    STEP --> EV
    STEP --> CS
    STEP --> TR
```

The `EV2Gym` class [ev2gym/models/ev2gym_env.py:29-659]() serves as the central coordinator, inheriting from `gymnasium.Env` to provide standard reinforcement learning interfaces while managing the complete simulation lifecycle.

**Sources:** [ev2gym/models/ev2gym_env.py:1-659](), [README.md:28-46]()

## Physical Model Hierarchy

The simulation models the electric vehicle charging ecosystem through three primary physical components that interact to represent realistic charging scenarios.

```mermaid
graph TD
    subgraph "Grid Infrastructure"
        GRID["Electrical Grid<br/>Price Signals"]
        PRICES["load_electricity_prices()<br/>Historical Day-ahead Prices"]
    end
    
    subgraph "Transformer Level"
        TR1["Transformer(id=0)<br/>max_power, inflexible_load"]
        TR2["Transformer(id=1)<br/>max_power, inflexible_load"]
        TRN["Transformer(id=N)<br/>max_power, inflexible_load"]
        
        LOADS["generate_residential_inflexible_loads()<br/>Pecan Street Data"]
        SOLAR["generate_pv_generation()<br/>Renewables Ninja Data"]
        DR["generate_demand_response_events()<br/>Grid Events"]
    end
    
    subgraph "Charging Station Level"
        CS1["EV_Charger(id=0)<br/>n_ports, max_charge_current"]
        CS2["EV_Charger(id=1)<br/>n_ports, max_charge_current"]
        CS3["EV_Charger(id=2)<br/>n_ports, max_charge_current"]
        CSN["EV_Charger(id=N)<br/>n_ports, max_charge_current"]
    end
    
    subgraph "EV Level"
        EV1["EV(id=0, location=0)<br/>battery_capacity, time_of_arrival"]
        EV2["EV(id=1, location=0)<br/>battery_capacity, time_of_arrival"]
        EV3["EV(id=0, location=1)<br/>battery_capacity, time_of_arrival"] 
        EVN["EV(id=N, location=M)<br/>battery_capacity, time_of_arrival"]
        
        SPECS["load_ev_spawn_scenarios()<br/>ElaadNL Distribution Data"]
        HETERO["heterogeneous_ev_specs<br/>Real EV Characteristics"]
    end
    
    GRID --> TR1
    GRID --> TR2
    PRICES --> GRID
    
    TR1 --> CS1
    TR1 --> CS2
    TR2 --> CS3
    TRN --> CSN
    
    LOADS --> TR1
    LOADS --> TR2
    SOLAR --> TR1
    SOLAR --> TR2
    DR --> TR1
    DR --> TR2
    
    CS1 --> EV1
    CS1 --> EV2
    CS2 --> EV3
    CSN --> EVN
    
    SPECS --> EV1
    SPECS --> EV2
    HETERO --> EV1
    HETERO --> EV2
```

Each `Transformer` [ev2gym/models/transformer.py:7-309]() manages power flow constraints and includes realistic grid elements like inflexible loads and solar generation. The `EV_Charger` [ev2gym/models/ev_charger.py:9-286]() models physical charging infrastructure with current/voltage limits. Individual `EV` [ev2gym/models/ev.py:11-521]() instances represent vehicles with realistic battery models and charging characteristics.

**Sources:** [ev2gym/models/transformer.py:1-309](), [ev2gym/models/ev_charger.py:1-286](), [ev2gym/models/ev.py:1-521](), [ev2gym/utilities/loaders.py:223-292]()

## Configuration Management System

EV2Gym uses a YAML-based configuration system that defines all simulation parameters, from physical infrastructure to algorithmic settings.

| Configuration Section | Purpose | Key Parameters |
|----------------------|---------|----------------|
| `simulation_length` | Simulation duration | timesteps, timescale |
| `charging_network` | Infrastructure topology | `number_of_charging_stations`, `number_of_transformers`, `v2g_enabled` |
| `ev_specifications` | Vehicle characteristics | `heterogeneous_ev_specs`, battery capacity, power limits |
| `inflexible_loads` | Grid background load | residential loads, forecast uncertainty |
| `solar_power` | PV generation | capacity multiplier, forecast parameters |
| `demand_response` | Grid flexibility events | event frequency, capacity reduction |

```mermaid
graph LR
    subgraph "Configuration Flow"
        YAML["config.yaml<br/>User Parameters"]
        LOAD["yaml.load()<br/>Configuration Parser"]
        ENV_INIT["EV2Gym.__init__()<br/>System Initialization"]
        
        YAML --> LOAD
        LOAD --> ENV_INIT
    end
    
    subgraph "Data Integration"
        HIST_DATA["Historical Data<br/>prices, loads, PV"]
        SPAWN["EV_spawner()<br/>Realistic EV Patterns"]
        TOPO["charging_network_topology<br/>Infrastructure Definition"]
        
        HIST_DATA --> ENV_INIT
        SPAWN --> ENV_INIT
        TOPO --> ENV_INIT
    end
    
    subgraph "Runtime Objects"
        TRANSFORMERS["load_transformers()<br/>Transformer Instances"]
        CHARGERS["load_ev_charger_profiles()<br/>Charger Instances"]  
        EVS["load_ev_profiles()<br/>EV Spawn Schedule"]
        
        ENV_INIT --> TRANSFORMERS
        ENV_INIT --> CHARGERS
        ENV_INIT --> EVS
    end
```

The configuration system loads parameters from YAML files [ev2gym/example_config_files/](), processes them through various loaders [ev2gym/utilities/loaders.py:1-449](), and instantiates the complete simulation environment with realistic data from open sources including ElaadNL charging patterns, Pecan Street load profiles, and ENTSO-e electricity prices.

**Sources:** [ev2gym/models/ev2gym_env.py:56-58](), [ev2gym/utilities/loaders.py:1-449](), [README.md:140-262]()

## Simulation Execution Flow

The core simulation follows a discrete-time step model where the environment coordinates updates across all physical components and interfaces with control algorithms.

```mermaid
sequenceDiagram
    participant AGENT as "Control Algorithm"
    participant ENV as "EV2Gym"
    participant CS as "EV_Charger"
    participant EV as "EV" 
    participant TR as "Transformer"
    participant REPLAY as "EvCityReplay"
    
    AGENT->>ENV: reset()
    ENV->>CS: reset()
    ENV->>TR: reset(step=0)
    ENV->>AGENT: observation, info
    
    loop Simulation Steps
        AGENT->>ENV: step(actions)
        
        ENV->>TR: reset(step=current_step)
        ENV->>CS: step(actions, charge_price, discharge_price)
        CS->>EV: step(amps, voltage, phases)
        EV-->>CS: current_energy, actual_current
        CS-->>ENV: profit, user_satisfaction, departing_evs
        
        ENV->>CS: spawn_ev(new_ev) 
        ENV->>TR: step(amps, power)
        
        ENV->>ENV: _calculate_reward()
        ENV->>ENV: _update_power_statistics()
        ENV->>ENV: _check_termination()
        
        ENV-->>AGENT: observation, reward, done, truncated, info
    end
    
    ENV->>REPLAY: _save_sim_replay()
    ENV->>REPLAY: EvCityReplay(self)
```

During each timestep, the `step()` method [ev2gym/models/ev2gym_env.py:394-503]() orchestrates updates across charging stations, handles EV arrivals and departures, updates transformer power flows, and calculates rewards. The `EvCityReplay` system [ev2gym/models/replay.py:10-194]() captures complete simulation state for reproducibility and optimal solution generation.

**Sources:** [ev2gym/models/ev2gym_env.py:394-503](), [ev2gym/models/ev_charger.py:114-232](), [ev2gym/models/replay.py:1-194]()

## Data Integration and Replay System

EV2Gym integrates multiple real-world datasets and provides comprehensive replay functionality for reproducible research and optimal benchmarking.

```mermaid
graph TB
    subgraph "Real-World Data Sources"
        ELAAD["ElaadNL Data<br/>EV arrival patterns, session lengths"]
        PECAN["Pecan Street Data<br/>Residential load profiles"] 
        ENTSO["ENTSO-e Data<br/>Day-ahead electricity prices"]
        NINJA["Renewables Ninja<br/>Solar PV generation profiles"]
        RVO["RVO Survey Data<br/>EV and charger specifications"]
    end
    
    subgraph "Data Loading Pipeline"
        SPAWN_FUNC["EV_spawner()<br/>Probabilistic EV generation"]
        LOAD_FUNC["generate_residential_inflexible_loads()<br/>Load profile scaling"]
        PRICE_FUNC["load_electricity_prices()<br/>Price time series"]
        PV_FUNC["generate_pv_generation()<br/>Solar profile scaling"]
    end
    
    subgraph "Replay System" 
        SAVE["_save_sim_replay()<br/>Complete state capture"]
        REPLAY_OBJ["EvCityReplay<br/>Pickle serialization"]
        LOAD_REPLAY["load_from_replay_path<br/>Deterministic replay"]
    end
    
    subgraph "Optimization Interface"
        GUROBI["Gurobi Models<br/>Optimal solutions"]
        BENCHMARK["Performance benchmarks<br/>Algorithm comparison"]
    end
    
    ELAAD --> SPAWN_FUNC
    PECAN --> LOAD_FUNC  
    ENTSO --> PRICE_FUNC
    NINJA --> PV_FUNC
    RVO --> SPAWN_FUNC
    
    SPAWN_FUNC --> SAVE
    LOAD_FUNC --> SAVE
    PRICE_FUNC --> SAVE
    PV_FUNC --> SAVE
    
    SAVE --> REPLAY_OBJ
    REPLAY_OBJ --> LOAD_REPLAY
    LOAD_REPLAY --> GUROBI
    GUROBI --> BENCHMARK
```

The replay system captures complete simulation state including EV arrival/departure schedules, grid conditions, and price signals. This enables deterministic reproduction of scenarios for fair algorithm comparison and optimal solution generation using mathematical programming solvers.

**Sources:** [ev2gym/utilities/loaders.py:20-89](), [ev2gym/models/replay.py:10-194](), [ev2gym/models/ev2gym_env.py:575-582](), [README.md:105-111]()

---

# Page: EV2Gym Environment

# EV2Gym Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [ev2gym/data/Netherlands_day-ahead-2015-2024.csv](ev2gym/data/Netherlands_day-ahead-2015-2024.csv)
- [ev2gym/models/ev.py](ev2gym/models/ev.py)
- [ev2gym/models/ev2gym_env.py](ev2gym/models/ev2gym_env.py)
- [ev2gym/models/ev_charger.py](ev2gym/models/ev_charger.py)
- [ev2gym/models/replay.py](ev2gym/models/replay.py)
- [ev2gym/models/transformer.py](ev2gym/models/transformer.py)
- [ev2gym/utilities/loaders.py](ev2gym/utilities/loaders.py)
- [example.py](example.py)

</details>



The EV2Gym Environment is the core simulation engine that orchestrates electric vehicle smart charging scenarios. It implements a Gymnasium-compatible interface for training and evaluating control algorithms, managing the complete simulation lifecycle from EV spawning to reward calculation.

For information about the physical models (EVs, charging stations, transformers) managed by this environment, see [Physical Models](#2.2). For configuration options, see [Configuration System](#2.3).

## Architecture Overview

The `EV2Gym` class serves as the central coordinator that integrates all simulation components. It manages the discrete-time simulation loop, handles EV arrivals and departures, enforces physical constraints, and provides observations and rewards to control algorithms.

```mermaid
classDiagram
    class EV2Gym {
        +config : dict
        +charging_stations : List[EV_Charger]
        +transformers : List[Transformer]
        +EVs : List[EV]
        +current_step : int
        +simulation_length : int
        +state_function : callable
        +reward_function : callable
        +reset() : tuple
        +step(actions) : tuple
        +_get_observation() : ndarray
        +_calculate_reward() : float
        +_check_termination() : tuple
    }
    
    class EV_Charger {
        +id : int
        +evs_connected : List[EV]
        +step(actions) : tuple
        +spawn_ev(ev) : int
    }
    
    class Transformer {
        +id : int
        +max_power : ndarray
        +current_power : float
        +is_overloaded() : bool
        +step(amps, power)
    }
    
    class EV {
        +battery_capacity : float
        +current_capacity : float
        +time_of_arrival : int
        +time_of_departure : int
        +step(amps, voltage) : tuple
    }
    
    EV2Gym "1" --> "*" EV_Charger : manages
    EV2Gym "1" --> "*" Transformer : monitors
    EV2Gym "1" --> "*" EV : tracks
    EV_Charger "1" --> "*" EV : charges
```

Sources: [ev2gym/models/ev2gym_env.py:29-659](), [ev2gym/models/ev_charger.py:9-286](), [ev2gym/models/transformer.py:7-309](), [ev2gym/models/ev.py:11-521]()

## Environment Lifecycle

### Initialization

The environment initialization process loads configuration, creates physical components, and sets up the simulation parameters.

```mermaid
flowchart TD
    Start([Environment Creation]) --> LoadConfig["Load YAML configuration<br/>config_file"]
    LoadConfig --> CheckReplay{Replay mode?}
    
    CheckReplay -->|Yes| LoadReplay["Load from replay file<br/>pickle.load(replay_path)"]
    CheckReplay -->|No| CreateComponents["Create new components"]
    
    LoadReplay --> SetFromReplay["Set parameters from replay<br/>sim_date, timescale, etc."]
    CreateComponents --> SetFromConfig["Set parameters from config<br/>number_of_transformers, etc."]
    
    SetFromReplay --> InitPhysical["Initialize physical models"]
    SetFromConfig --> InitPhysical
    
    InitPhysical --> CreateTransformers["load_transformers(env)<br/>Transformer objects"]
    CreateTransformers --> CreateChargers["load_ev_charger_profiles(env)<br/>EV_Charger objects"]
    CreateChargers --> LoadEVProfiles["load_ev_profiles(env)<br/>EV spawn scenarios"]
    LoadEVProfiles --> LoadPrices["load_electricity_prices(env)<br/>Charge/discharge pricing"]
    LoadPrices --> CreateSpaces["Create action_space and<br/>observation_space"]
    CreateSpaces --> Ready([Environment Ready])
```

Sources: [ev2gym/models/ev2gym_env.py:31-264](), [ev2gym/utilities/loaders.py:223-292](), [ev2gym/utilities/loaders.py:295-361](), [ev2gym/utilities/loaders.py:364-385]()

### Simulation Loop

The core simulation follows the standard Gymnasium pattern with `reset()` and `step()` methods.

```mermaid
sequenceDiagram
    participant Agent
    participant EV2Gym
    participant Chargers as "EV_Charger[]"
    participant Transformers as "Transformer[]"
    participant EVs as "EV[]"
    
    Agent->>EV2Gym: reset()
    EV2Gym->>Chargers: reset() for each
    EV2Gym->>Transformers: reset(step=0) for each
    EV2Gym->>EV2Gym: init_statistic_variables()
    EV2Gym->>EV2Gym: _get_observation()
    EV2Gym-->>Agent: observation, info
    
    loop Simulation Steps
        Agent->>EV2Gym: step(actions)
        EV2Gym->>Transformers: reset(current_step) for each
        EV2Gym->>Chargers: step(actions_subset, prices)
        Chargers->>EVs: step(amps, voltage)
        EVs-->>Chargers: energy, current
        Chargers-->>EV2Gym: costs, satisfaction, departing_evs
        EV2Gym->>EV2Gym: spawn_ev() for new arrivals
        EV2Gym->>Transformers: step(amps, power) for each
        EV2Gym->>EV2Gym: _calculate_reward()
        EV2Gym->>EV2Gym: _check_termination()
        alt Not Done
            EV2Gym-->>Agent: obs, reward, False, False, stats
        else Done
            EV2Gym->>EV2Gym: _save_sim_replay() if enabled
            EV2Gym-->>Agent: obs, reward, True, False, final_stats
        end
    end
```

Sources: [ev2gym/models/ev2gym_env.py:265-332](), [ev2gym/models/ev2gym_env.py:394-503](), [ev2gym/models/ev_charger.py:114-232]()

## Key Components

### State Representation

The environment observation is generated by the `state_function` parameter, which defaults to `PublicPST`. The state aggregates information about connected EVs, transformer loading, and system constraints.

```python
# State function is called in _get_observation()
def _get_observation(self):
    return self.state_function(self)
```

Sources: [ev2gym/models/ev2gym_env.py:635-637](), [ev2gym/rl_agent/state.py:25-26]()

### Action Processing

Actions represent charging/discharging signals for each port across all charging stations. The environment normalizes actions and distributes them to the appropriate charging stations.

```mermaid
flowchart LR
    Actions["actions[port_0:port_N]<br/>Range: [-1, 1]"] --> Distribute["Distribute to charging stations<br/>based on port allocation"]
    Distribute --> CS1["charging_stations[0].step(<br/>actions[0:n_ports_0])"]
    Distribute --> CS2["charging_stations[1].step(<br/>actions[n_ports_0:n_ports_1])"]
    Distribute --> CSN["charging_stations[N].step(<br/>actions[...])"]
    CS1 --> Convert1["Convert to amps:<br/>amps = action × max_charge_current"]
    CS2 --> Convert2["Convert to amps:<br/>amps = action × max_charge_current"]
    CSN --> ConvertN["Convert to amps:<br/>amps = action × max_charge_current"]
```

Sources: [ev2gym/models/ev2gym_env.py:423-446](), [ev2gym/models/ev_charger.py:154-200]()

### Reward Calculation

The reward system is customizable through the `reward_function` parameter. The environment passes costs, user satisfaction, and constraint violations to the reward function.

```python
def _calculate_reward(self, total_costs, user_satisfaction_list, invalid_action_punishment):
    reward = self.reward_function(self, total_costs, user_satisfaction_list, invalid_action_punishment)
    self.total_reward += reward
    return reward
```

Sources: [ev2gym/models/ev2gym_env.py:651-657](), [ev2gym/rl_agent/reward.py:25-26]()

### Termination Conditions

The simulation terminates when the time limit is reached or when transformer overloading occurs (unless `generate_rnd_game=True`).

```mermaid
graph TD
    CheckTerm["_check_termination()"] --> TimeCheck{current_step >= simulation_length?}
    CheckTerm --> OverloadCheck{Any transformer overloaded?}
    
    TimeCheck -->|Yes| Terminate["done = True<br/>Generate final statistics"]
    OverloadCheck -->|Yes + !generate_rnd_game| Terminate
    
    TimeCheck -->|No| Continue["Continue simulation"]
    OverloadCheck -->|No or generate_rnd_game| Continue
    
    Terminate --> SaveReplay{save_replay enabled?}
    SaveReplay -->|Yes| SaveFile["_save_sim_replay()<br/>EvCityReplay object"]
    SaveReplay -->|No| ReturnStats["Return final stats"]
    SaveFile --> ReturnStats
    
    Continue --> ReturnStep["Return step stats"]
```

Sources: [ev2gym/models/ev2gym_env.py:505-568](), [ev2gym/models/transformer.py:274-288]()

## Configuration Integration

The environment is highly configurable through YAML files that specify simulation parameters, component specifications, and algorithm settings.

| Configuration Section | Purpose | Key Parameters |
|----------------------|---------|----------------|
| `simulation_length` | Time horizon | Number of timesteps |
| `number_of_charging_stations` | Infrastructure | CS count, ports per CS |
| `v2g_enabled` | Bidirectionality | Enable V2G functionality |
| `transformer` | Grid constraints | Max power limits |
| `charging_station` | CS specifications | Current limits, voltage, phases |
| `inflexible_loads` | Background demand | Residential/commercial loads |
| `solar_power` | Renewable generation | PV system integration |

Sources: [ev2gym/models/ev2gym_env.py:56-58](), [ev2gym/example_config_files/PublicPST.yaml:1-100]()

## Action and Observation Spaces

The environment implements Gymnasium-compatible spaces for integration with RL libraries.

```python
# Action space: continuous values for each port
high = np.ones([self.number_of_ports])
lows = -1 * np.ones([self.number_of_ports]) if v2g_enabled else np.zeros([self.number_of_ports])
self.action_space = spaces.Box(low=lows, high=high, dtype=np.float64)

# Observation space: state function dependent
obs_dim = len(self._get_observation())
high = np.inf*np.ones([obs_dim])
self.observation_space = spaces.Box(low=-high, high=high, dtype=np.float64)
```

Sources: [ev2gym/models/ev2gym_env.py:247-260]()

## Usage Patterns

The environment supports multiple usage patterns:

- **RL Training**: Direct integration with Stable Baselines 3
- **Algorithm Evaluation**: Comparison of different control strategies  
- **Replay Analysis**: Load and re-simulate saved scenarios
- **Custom Algorithms**: Integration with user-defined control logic

Example instantiation:
```python
env = EV2Gym(
    config_file="path/to/config.yaml",
    state_function=PublicPST,
    reward_function=SquaredTrackingErrorReward,
    save_replay=True,
    verbose=False
)
```

Sources: [example.py:36-41](), [ev2gym/models/ev2gym_env.py:31-49]()

---

# Page: Physical Models

# Physical Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ev2gym/baselines/gurobi_models/tracking_error.py](ev2gym/baselines/gurobi_models/tracking_error.py)
- [ev2gym/data/Netherlands_day-ahead-2015-2024.csv](ev2gym/data/Netherlands_day-ahead-2015-2024.csv)
- [ev2gym/data/ev_specs.json](ev2gym/data/ev_specs.json)
- [ev2gym/data/ev_specs_ev_plus_phev.json](ev2gym/data/ev_specs_ev_plus_phev.json)
- [ev2gym/data/ev_specs_v2g_enabled2024.json](ev2gym/data/ev_specs_v2g_enabled2024.json)
- [ev2gym/models/ev.py](ev2gym/models/ev.py)
- [ev2gym/models/ev2gym_env.py](ev2gym/models/ev2gym_env.py)
- [ev2gym/models/ev_charger.py](ev2gym/models/ev_charger.py)
- [ev2gym/models/replay.py](ev2gym/models/replay.py)
- [ev2gym/models/transformer.py](ev2gym/models/transformer.py)
- [ev2gym/utilities/loaders.py](ev2gym/utilities/loaders.py)
- [ev2gym/utilities/utils.py](ev2gym/utilities/utils.py)
- [example.py](example.py)

</details>



This document describes the physical models that simulate the real-world components in the EV2Gym environment. These models represent electric vehicles, charging infrastructure, and grid components with their electrical, thermal, and behavioral characteristics.

For information about how these models are orchestrated within the simulation environment, see [EV2Gym Environment](#2.1). For configuration of model parameters, see [Configuration System](#2.3).

## Physical Model Architecture

The EV2Gym system models three primary physical components that interact to simulate electric vehicle charging scenarios:

```mermaid
graph TB
    subgraph "Grid Infrastructure"
        TR["Transformer<br/>ev2gym.models.transformer.Transformer"]
        GRID["Grid Connection<br/>Power Limits & Load Management"]
    end
    
    subgraph "Charging Infrastructure" 
        CS["EV_Charger<br/>ev2gym.models.ev_charger.EV_Charger"]
        PORTS["Charging Ports<br/>Power Conversion & Control"]
    end
    
    subgraph "Vehicle Fleet"
        EV1["EV<br/>ev2gym.models.ev.EV"]
        EV2["EV<br/>ev2gym.models.ev.EV"] 
        EVN["EV<br/>ev2gym.models.ev.EV"]
    end
    
    subgraph "External Factors"
        LOAD["Inflexible Loads<br/>Residential/Commercial"]
        SOLAR["Solar Generation<br/>PV Systems"]
        PRICES["Electricity Prices<br/>Dynamic Pricing"]
    end
    
    TR --> CS
    CS --> EV1
    CS --> EV2 
    CS --> EVN
    
    LOAD --> TR
    SOLAR --> TR
    PRICES --> CS
    
    GRID --> TR
    PORTS --> CS
```

Sources: [ev2gym/models/ev.py:11-521](), [ev2gym/models/ev_charger.py:9-286](), [ev2gym/models/transformer.py:7-309]()

## Electric Vehicle Model

The `EV` class implements a detailed battery model with two-stage charging behavior, efficiency curves, and degradation tracking.

### Battery Dynamics

The EV model uses a two-stage linear battery charging model based on state-of-charge (SoC):

```mermaid
graph TD
    subgraph "EV Battery Model"
        SOC["State of Charge<br/>current_capacity / battery_capacity"]
        
        subgraph "Stage 1: Pre-transition"
            STAGE1["Linear Charging<br/>Up to transition_soc (0.8)"]
            MAXRATE1["Maximum Rate<br/>max_ac_charge_power"]
        end
        
        subgraph "Stage 2: Post-transition" 
            STAGE2["Reduced Charging<br/>Exponential decline to 100%"]
            MAXRATE2["Declining Rate<br/>Linear decrease to 0"]
        end
        
        EFFICIENCY["Charging Efficiency<br/>Current-dependent curves"]
        DEGRADATION["Battery Degradation<br/>Calendar + Cyclic loss"]
    end
    
    SOC --> STAGE1
    STAGE1 --> STAGE2
    MAXRATE1 --> STAGE1
    MAXRATE2 --> STAGE2
    EFFICIENCY --> STAGE1
    EFFICIENCY --> STAGE2
    STAGE1 --> DEGRADATION
    STAGE2 --> DEGRADATION
```

### Key Attributes and Methods

| Attribute | Type | Description |
|-----------|------|-------------|
| `battery_capacity` | float | Total battery capacity (kWh) |
| `current_capacity` | float | Current energy stored (kWh) |
| `max_ac_charge_power` | float | Maximum AC charging power (kW) |
| `max_discharge_power` | float | Maximum V2G discharge power (kW) |
| `charge_efficiency` | float/dict | Charging efficiency (constant or current-dependent) |
| `transition_soc` | float | SoC threshold for charging rate reduction |

| Method | Purpose |
|--------|---------|
| `step(amps, voltage, phases)` | Updates battery state based on charging current |
| `_charge(amps, voltage, phases)` | Implements two-stage charging model |
| `_discharge(amps, voltage, phases)` | Handles V2G energy discharge |
| `get_battery_degradation()` | Calculates calendar and cyclic capacity loss |

Sources: [ev2gym/models/ev.py:45-137](), [ev2gym/models/ev.py:240-356](), [ev2gym/models/ev.py:442-521]()

### Heterogeneous EV Specifications

The system supports diverse EV models with different characteristics loaded from JSON specification files:

```mermaid
graph LR
    subgraph "EV Specifications"
        JSON["ev_specs.json<br/>Real vehicle data"]
        
        subgraph "Tesla Model 3"
            T3_CAP["57.5 kWh battery"]
            T3_POWER["11 kW AC / 170 kW DC"]
            T3_EFF["Current-dependent efficiency"]
        end
        
        subgraph "Nissan Leaf"
            NL_CAP["39 kWh battery"] 
            NL_POWER["3.6 kW AC / 46 kW DC"]
            NL_V2G["7 kW V2G capable"]
        end
        
        subgraph "Other Models"
            OTHER["Kia Niro, VW ID.3<br/>Hyundai Kona, etc."]
        end
    end
    
    JSON --> T3_CAP
    JSON --> NL_CAP
    JSON --> OTHER
```

Sources: [ev2gym/data/ev_specs_v2g_enabled2024.json:1-98](), [ev2gym/utilities/loaders.py:24-40](), [ev2gym/utilities/utils.py:183-290]()

## Charging Station Model

The `EV_Charger` class represents multi-port charging stations that convert control actions to electrical power for connected EVs.

### Port Management and Power Conversion

```mermaid
graph TB
    subgraph "EV_Charger Architecture"
        ACTIONS["Control Actions<br/>[-1, 1] per port"]
        
        subgraph "Power Conversion"
            NORMALIZE["Action Normalization<br/>Sum constraint handling"]
            CURRENT["Current Calculation<br/>action * max_current"]
            VOLTAGE["Power Calculation<br/>current * voltage * phases"]
        end
        
        subgraph "Port Management"
            PORT1["Port 1<br/>evs_connected[0]"]
            PORT2["Port 2<br/>evs_connected[1]"]
            PORTN["Port N<br/>evs_connected[n-1]"]
        end
        
        subgraph "EV Interface"
            EVSTEP["EV.step(amps, voltage)<br/>Battery state update"]
            PROFITS["Cost Calculation<br/>energy * price"]
        end
    end
    
    ACTIONS --> NORMALIZE
    NORMALIZE --> CURRENT
    CURRENT --> VOLTAGE
    
    VOLTAGE --> PORT1
    VOLTAGE --> PORT2  
    VOLTAGE --> PORTN
    
    PORT1 --> EVSTEP
    PORT2 --> EVSTEP
    PORTN --> EVSTEP
    
    EVSTEP --> PROFITS
```

### Charging Station Constraints

| Constraint Type | Implementation | Purpose |
|----------------|----------------|---------|
| Current Limits | `max_charge_current`, `max_discharge_current` | Hardware power limits |
| Action Normalization | Sum constraint in `step()` method | Prevent overloading |
| Minimum Thresholds | `min_charge_current`, `min_discharge_current` | Realistic operation |
| Bidirectional Control | Separate charge/discharge paths | V2G capability |

Sources: [ev2gym/models/ev_charger.py:41-95](), [ev2gym/models/ev_charger.py:114-232](), [ev2gym/utilities/loaders.py:295-361]()

## Transformer Model

The `Transformer` class models the grid connection point with power limits, load management, and demand response capabilities.

### Grid Interface and Load Management

```mermaid
graph TB
    subgraph "Transformer Model"
        subgraph "Power Management"
            MAXPOWER["max_power<br/>Static/time-varying limits"]
            MINPOWER["min_power<br/>Bidirectional capability"]
            CURRENT["Current Conversion<br/>power / voltage"]
        end
        
        subgraph "Connected Loads"
            EVLOAD["EV Charging Load<br/>Sum of connected CS power"]
            INFLEXIBLE["Inflexible Loads<br/>Residential/commercial"]
            SOLAR["Solar Generation<br/>PV system output"]
        end
        
        subgraph "Grid Services"
            DR["Demand Response<br/>Dynamic limit adjustment"]
            FORECAST["Load/PV Forecasting<br/>Control algorithm input"]
            OVERLOAD["Overload Detection<br/>Constraint violation"]
        end
        
        MAXPOWER --> CURRENT
        MINPOWER --> CURRENT
        
        EVLOAD --> CURRENT
        INFLEXIBLE --> CURRENT
        SOLAR --> CURRENT
        
        DR --> MAXPOWER
        FORECAST --> DR
        OVERLOAD --> CURRENT
    end
```

### Demand Response Events

The transformer model supports dynamic capacity reduction through demand response events:

| Parameter | Description | Configuration |
|-----------|-------------|---------------|
| `events_per_day` | Number of DR events | YAML config |
| `event_length_minutes` | Duration range | Min/max values |
| `event_capacity_percentage` | Capacity reduction | Mean/std normal distribution |
| `notification_minutes` | Advance warning time | For MPC algorithms |

Sources: [ev2gym/models/transformer.py:14-77](), [ev2gym/models/transformer.py:78-169](), [ev2gym/utilities/loaders.py:223-292]()

## Model Integration and Simulation Flow

The physical models interact through a structured simulation step process coordinated by the `EV2Gym` environment:

```mermaid
sequenceDiagram
    participant ENV as "EV2Gym Environment"
    participant TR as "Transformer"
    participant CS as "EV_Charger" 
    participant EV as "EV"
    
    ENV->>TR: reset(step)
    Note right of TR: Reset current power/amps
    
    ENV->>CS: step(actions, prices)
    CS->>EV: step(amps, voltage)
    Note right of EV: Update battery state
    EV-->>CS: actual_energy, actual_current
    CS-->>ENV: costs, user_satisfaction
    
    ENV->>TR: step(amps, power)
    Note right of TR: Accumulate load
    
    ENV->>TR: is_overloaded()
    TR-->>ENV: constraint_violation
    
    Note over ENV: Check termination conditions
```

### Data Flow Between Models

| Source Model | Target Model | Data Transfer | Purpose |
|--------------|--------------|---------------|---------|
| `EV2Gym` | `Transformer` | Power consumption | Grid limit checking |
| `EV2Gym` | `EV_Charger` | Control actions, prices | Power conversion |
| `EV_Charger` | `EV` | Current, voltage | Battery state update |
| `EV` | `EV_Charger` | Actual power, current | Feedback control |
| `Transformer` | `EV2Gym` | Overload status | Termination condition |

Sources: [ev2gym/models/ev2gym_env.py:394-503](), [ev2gym/models/ev2gym_env.py:423-446]()

## Real-world Data Integration

The physical models are parameterized using real-world datasets and specifications:

### EV Fleet Composition

The system uses actual vehicle registration data from the Netherlands to create realistic EV fleets:

```mermaid
graph LR
    subgraph "Real-world Data Sources"
        REG["Vehicle Registration Data<br/>Netherlands 2024"]
        SPECS["Technical Specifications<br/>Manufacturer data"]
        EFF["Efficiency Measurements<br/>Current-dependent curves"]
    end
    
    subgraph "Model Parameters"
        FLEET["Fleet Composition<br/>Weighted sampling"]
        BATTERY["Battery Models<br/>Capacity, limits, efficiency"]
        CHARGING["Charging Curves<br/>Two-stage behavior"]
    end
    
    REG --> FLEET
    SPECS --> BATTERY
    EFF --> CHARGING
```

### Grid and Load Data

| Data Source | Model Component | Usage |
|-------------|-----------------|-------|
| Netherlands day-ahead prices | Charging costs | Economic optimization |
| Residential load profiles | Transformer inflexible loads | Grid constraint modeling |
| PV generation data | Solar power profiles | Renewable integration |
| Charging session data | EV arrival/departure | Realistic usage patterns |

Sources: [ev2gym/data/Netherlands_day-ahead-2015-2024.csv:1-50](), [ev2gym/utilities/loaders.py:102-220](), [ev2gym/utilities/loaders.py:387-449]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ev2gym/example_config_files/BusinessPST.yaml](ev2gym/example_config_files/BusinessPST.yaml)
- [ev2gym/example_config_files/PublicPST.yaml](ev2gym/example_config_files/PublicPST.yaml)
- [ev2gym/example_config_files/V2GProfitMax.yaml](ev2gym/example_config_files/V2GProfitMax.yaml)
- [ev2gym/example_config_files/V2GProfitPlusLoads.yaml](ev2gym/example_config_files/V2GProfitPlusLoads.yaml)
- [ev2gym/example_config_files/simplePST.yaml](ev2gym/example_config_files/simplePST.yaml)
- [ev2gym/utilities/arg_parser.py](ev2gym/utilities/arg_parser.py)
- [ev2gym/visuals/plots.py](ev2gym/visuals/plots.py)
- [ev2gym/visuals/render.py](ev2gym/visuals/render.py)

</details>



The Configuration System provides a flexible, hierarchical approach to configuring EV2Gym simulations through YAML files and command-line arguments. This system controls all aspects of the simulation environment including physical models, timing parameters, charging network topology, pricing schemes, and algorithm-specific settings.

For information about using specific configuration examples in practice, see [Configuration Examples](#5.2). For details about the physical models that are configured by this system, see [Physical Models](#2.2).

## Configuration Architecture

The EV2Gym configuration system follows a two-tier approach where YAML files define the primary simulation parameters and command-line arguments provide runtime overrides and algorithm-specific settings.

```mermaid
flowchart TD
    CLI["Command Line Arguments<br/>arg_parser()"] --> CONFIG_FILE["--config_file parameter<br/>YAML path"]
    CLI --> RUNTIME["Runtime Parameters<br/>--seed, --timesteps, --batch_size"]
    CLI --> PATHS["File Paths<br/>--save_dir, --name"]
    
    CONFIG_FILE --> YAML["YAML Configuration File<br/>PublicPST.yaml, V2GProfitMax.yaml, etc."]
    
    YAML --> SIM_PARAMS["Simulation Parameters<br/>timescale, simulation_length"]
    YAML --> DATETIME["Date and Time<br/>year, month, day, random_day"]
    YAML --> NETWORK["Charging Network<br/>v2g_enabled, number_of_charging_stations"]
    YAML --> MODELS["Physical Models<br/>transformer, charging_station, ev"]
    YAML --> EXTERNAL["External Factors<br/>inflexible_loads, solar_power, demand_response"]
    
    SIM_PARAMS --> ENV["EV2Gym Environment<br/>env.config dictionary"]
    DATETIME --> ENV
    NETWORK --> ENV
    MODELS --> ENV
    EXTERNAL --> ENV
    RUNTIME --> ENV
    
    ENV --> TRANSFORMERS["Transformer Objects<br/>max_power, voltage"]
    ENV --> CHARGING_STATIONS["ChargingStation Objects<br/>min/max_charge_current"]
    ENV --> EV_SPECS["EV Specifications<br/>battery_capacity, charge_efficiency"]
```

Sources: [ev2gym/utilities/arg_parser.py:1-54](), [ev2gym/example_config_files/PublicPST.yaml:1-133]()

## YAML Configuration Structure

YAML configuration files are organized into logical sections that map directly to simulation components. Each section contains parameters that control specific aspects of the simulation environment.

### Core Configuration Sections

| Section | Purpose | Key Parameters |
|---------|---------|----------------|
| Simulation Parameters | Control timing and duration | `timescale`, `simulation_length` |
| Date and Time | Set temporal context | `year`, `month`, `day`, `random_day`, `simulation_days` |
| Charging Network | Define infrastructure | `v2g_enabled`, `number_of_charging_stations`, `number_of_transformers` |
| Physical Models | Configure component defaults | `transformer.max_power`, `charging_station.voltage`, `ev.battery_capacity` |
| External Factors | Include grid conditions | `inflexible_loads`, `solar_power`, `demand_response` |

```mermaid
graph TB
    YAML_ROOT["YAML Configuration Root"]
    
    YAML_ROOT --> SIM["Simulation Parameters<br/>timescale: 15<br/>simulation_length: 112"]
    YAML_ROOT --> TIME["Date and Time<br/>year: 2022<br/>random_day: True<br/>scenario: workplace"]
    YAML_ROOT --> PRICES["Prices<br/>discharge_price_factor: 1"]
    YAML_ROOT --> NETWORK["Charging Network<br/>v2g_enabled: True<br/>number_of_charging_stations: 25"]
    YAML_ROOT --> POWER_SET["Power Setpoints<br/>power_setpoint_flexiblity: 10"]
    YAML_ROOT --> EXTERNAL["External Factors"]
    YAML_ROOT --> EV_SPECS["EV Specifications<br/>heterogeneous_ev_specs: True<br/>ev_specs_file: ./ev2gym/data/..."]
    YAML_ROOT --> DEFAULTS["Default Model Values"]
    
    EXTERNAL --> INFLEXIBLE["inflexible_loads<br/>include: True<br/>capacity_multiplier_mean: 0.8"]
    EXTERNAL --> SOLAR["solar_power<br/>include: True<br/>forecast_mean: 20"]
    EXTERNAL --> DR["demand_response<br/>include: True<br/>events_per_day: 1"]
    
    DEFAULTS --> TR_DEFAULT["transformer<br/>max_power: 100"]
    DEFAULTS --> CS_DEFAULT["charging_station<br/>max_charge_current: 16<br/>voltage: 400"]
    DEFAULTS --> EV_DEFAULT["ev<br/>battery_capacity: 50<br/>charge_efficiency: 1"]
```

Sources: [ev2gym/example_config_files/V2GProfitPlusLoads.yaml:1-133](), [ev2gym/example_config_files/BusinessPST.yaml:1-133]()

### Configuration Parameter Details

The YAML configuration system supports both boolean flags and complex nested parameters:

**Simulation Control Parameters:**
- `timescale`: Minutes per simulation step (typically 15)
- `simulation_length`: Total simulation steps
- `random_day`: Whether to randomize the simulation date on each reset

**Infrastructure Parameters:**
- `v2g_enabled`: Enables bidirectional charging capabilities
- `charging_network_topology`: Path to custom topology file or `None` for auto-generation
- `number_of_ports_per_cs`: Ports per charging station

**External Factor Configuration:**
Each external factor (inflexible loads, solar power, demand response) follows a consistent pattern:
- `include`: Boolean to enable/disable the factor
- Capacity and forecast parameters with mean and standard deviation
- Time-based parameters for event scheduling

Sources: [ev2gym/example_config_files/simplePST.yaml:55-86](), [ev2gym/example_config_files/V2GProfitMax.yaml:55-86]()

## Command Line Arguments

The `arg_parser()` function provides runtime configuration through command-line arguments that supplement and override YAML settings.

### Argument Categories

```mermaid
graph TD
    ARG_PARSER["arg_parser()<br/>ev2gym/utilities/arg_parser.py"]
    
    ARG_PARSER --> ENV_ARGS["Environment Arguments<br/>--env: 'ev-city-v0'<br/>--config_file: path to YAML"]
    ARG_PARSER --> EXPERIMENT["Experiment Control<br/>--name: experiment name<br/>--seed: 42<br/>--wandb: True"]
    ARG_PARSER --> TRAINING["Training Parameters<br/>--timesteps: 10000000<br/>--batch_size: 512<br/>--replay_size: 100000"]
    ARG_PARSER --> MODEL_MGMT["Model Management<br/>--load_model: False<br/>--save_dir: './saved_models/'"]
    ARG_PARSER --> RENDERING["Rendering Control<br/>--render_train: False<br/>--render_eval: True"]
    ARG_PARSER --> EVALUATION["Evaluation Settings<br/>--n_test_cycles: 50"]
    ARG_PARSER --> TRAJECTORY["Trajectory Generation<br/>--n_trajectories: 200000<br/>--save_opt_trajectories: True"]
    ARG_PARSER --> ALGORITHM["Algorithm Specific<br/>--gamma: 0.99<br/>--tau: 0.001<br/>--hidden_size: [256, 256]"]
```

Sources: [ev2gym/utilities/arg_parser.py:3-53]()

### Key Command Line Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--config_file` | `"ev2gym/example_config_files/PublicPST.yaml"` | Path to YAML configuration |
| `--env` | `"ev-city-v0"` | Environment identifier |
| `--seed` | `42` | Random seed for reproducibility |
| `--timesteps` | `10000000` | Training timesteps for RL algorithms |
| `--n_test_cycles` | `50` | Evaluation episodes |
| `--batch_size` | `512` | RL algorithm batch size |

The default configuration file path in the argument parser points to the PublicPST scenario, as seen in [ev2gym/utilities/arg_parser.py:36-39]().

Sources: [ev2gym/utilities/arg_parser.py:5-42]()

## Configuration Loading Process

The configuration system loads parameters in a specific order, allowing for hierarchical overrides and validation.

```mermaid
sequenceDiagram
    participant User
    participant ArgParser as "arg_parser()"
    participant Environment as "EV2Gym Environment"
    participant YAMLLoader as "YAML Loader"
    participant Models as "Physical Models"
    
    User->>ArgParser: Execute with arguments
    ArgParser->>ArgParser: Parse command line args
    ArgParser->>Environment: Pass config_file path
    Environment->>YAMLLoader: Load YAML configuration
    YAMLLoader->>YAMLLoader: Parse YAML sections
    YAMLLoader->>Environment: Return config dictionary
    Environment->>Environment: Merge CLI args with YAML
    Environment->>Models: Configure transformers
    Environment->>Models: Configure charging stations
    Environment->>Models: Configure EV specifications
    Models->>Environment: Return initialized models
    Environment->>User: Ready for simulation
```

Sources: [ev2gym/utilities/arg_parser.py:1-54]()

## Predefined Configuration Scenarios

EV2Gym includes several predefined configuration scenarios optimized for different use cases:

### Configuration File Comparison

| Configuration | V2G Enabled | Charging Stations | Transformers | External Loads | Primary Use Case |
|---------------|-------------|-------------------|--------------|----------------|------------------|
| `PublicPST.yaml` | No | 25 | 1 | None | Public charging optimization |
| `BusinessPST.yaml` | No | 10 | 1 | None | Workplace charging |
| `V2GProfitMax.yaml` | Yes | 25 | 1 | None | Profit maximization |
| `V2GProfitPlusLoads.yaml` | Yes | 25 | 1 | All enabled | Complex grid integration |
| `simplePST.yaml` | No | 2 | 1 | None | Basic testing |

### Configuration Feature Matrix

```mermaid
graph TD
    CONFIGS["Configuration Files"]
    
    CONFIGS --> PUBLIC["PublicPST.yaml<br/>Public Charging Scenario"]
    CONFIGS --> BUSINESS["BusinessPST.yaml<br/>Workplace Charging"]
    CONFIGS --> V2G_PROFIT["V2GProfitMax.yaml<br/>V2G Profit Optimization"]
    CONFIGS --> V2G_LOADS["V2GProfitPlusLoads.yaml<br/>V2G with Grid Integration"]
    CONFIGS --> SIMPLE["simplePST.yaml<br/>Basic Testing"]
    
    PUBLIC --> PUB_FEATURES["v2g_enabled: False<br/>scenario: 'public'<br/>charging_stations: 25<br/>spawn_multiplier: 5"]
    
    BUSINESS --> BUS_FEATURES["v2g_enabled: False<br/>scenario: 'workplace'<br/>charging_stations: 10<br/>spawn_multiplier: 5"]
    
    V2G_PROFIT --> V2G_P_FEATURES["v2g_enabled: True<br/>scenario: 'workplace'<br/>charging_stations: 25<br/>external_loads: False"]
    
    V2G_LOADS --> V2G_L_FEATURES["v2g_enabled: True<br/>inflexible_loads: True<br/>solar_power: True<br/>demand_response: True"]
    
    SIMPLE --> SIMPLE_FEATURES["v2g_enabled: False<br/>scenario: 'public'<br/>charging_stations: 2<br/>minimal_setup: True"]
```

Sources: [ev2gym/example_config_files/PublicPST.yaml:28-40](), [ev2gym/example_config_files/BusinessPST.yaml:28-40](), [ev2gym/example_config_files/V2GProfitMax.yaml:28-40](), [ev2gym/example_config_files/V2GProfitPlusLoads.yaml:28-40](), [ev2gym/example_config_files/simplePST.yaml:28-40]()

## Configuration Validation and Defaults

The system provides fallback mechanisms and validation for configuration parameters:

### Default Value Hierarchy

1. **YAML Explicit Values**: Direct specification in configuration file
2. **YAML Default Sections**: `transformer`, `charging_station`, `ev` default blocks
3. **Code Defaults**: Hard-coded fallbacks in the environment

### EV Specification Loading

The system supports both homogeneous and heterogeneous EV specifications:
- `heterogeneous_ev_specs: True` loads from `ev_specs_file`
- `heterogeneous_ev_specs: False` uses default EV parameters from YAML
- Different EV specification files are available for different scenarios (standard EVs, V2G-enabled EVs, mixed fleets)

Common EV specification files:
- `./ev2gym/data/ev_specs.json`: Standard EV fleet
- `./ev2gym/data/ev_specs_v2g_enabled2024.json`: V2G-capable vehicles
- `./ev2gym/data/ev_specs_ev_plus_phev.json`: Mixed EV and PHEV fleet

Sources: [ev2gym/example_config_files/V2GProfitPlusLoads.yaml:89-92](), [ev2gym/example_config_files/PublicPST.yaml:89-92](), [ev2gym/example_config_files/simplePST.yaml:89-92]()

---

# Page: Control Algorithms

# Control Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [evaluator.py](evaluator.py)

</details>



This page provides an overview of the different types of control algorithms supported by EV2Gym for managing electric vehicle charging operations. EV2Gym supports four main categories of algorithms: heuristic baselines, model predictive control (MPC), reinforcement learning (RL), and optimal solutions using mathematical programming.

For detailed implementation of each algorithm category, see: [Heuristic Baselines](#3.1), [Model Predictive Control](#3.2), [Reinforcement Learning](#3.3), and [Optimal Solutions](#3.4). For information about training and evaluating these algorithms, see [Training and Evaluation](#4).

## Algorithm Categories

EV2Gym organizes control algorithms into four distinct categories, each serving different research and practical applications:

| Category | Purpose | Characteristics | Examples |
|----------|---------|----------------|----------|
| **Heuristic Baselines** | Simple rule-based strategies | Fast execution, interpretable, baseline performance | `RoundRobin`, `ChargeAsFastAsPossible` |
| **Model Predictive Control** | Optimization-based control | Predictive horizon, constraint handling | `eMPC_V2G`, `OCMF_V2G` |
| **Reinforcement Learning** | Data-driven learning agents | Adaptive, model-free, continuous improvement | `PPO`, `SAC`, `DDPG` |
| **Optimal Solutions** | Mathematical programming | Global optimality, benchmark solutions | `V2GProfitMaxOracle`, `PowerTrackingErrorrMin` |

### Algorithm Taxonomy

```mermaid
graph TD
    ALGO["Control Algorithms"]
    
    HEUR["Heuristic Baselines<br/>ev2gym.baselines.heuristics"]
    MPC["Model Predictive Control<br/>ev2gym.baselines.mpc"]
    RL["Reinforcement Learning<br/>ev2gym.rl_agent + Stable Baselines3"]
    OPT["Optimal Solutions<br/>ev2gym.baselines.gurobi_models"]
    
    ALGO --> HEUR
    ALGO --> MPC  
    ALGO --> RL
    ALGO --> OPT
    
    RR["RoundRobin"]
    CAFP["ChargeAsFastAsPossible"] 
    CALP["ChargeAsLateAsPossible"]
    RAND["RandomAgent"]
    
    EMPC_V2G["eMPC_V2G"]
    EMPC_G2V["eMPC_G2V"]
    OCMF_V2G["OCMF_V2G"] 
    OCMF_G2V["OCMF_G2V"]
    
    PPO_ALG["PPO"]
    SAC_ALG["SAC"]
    DDPG_ALG["DDPG"]
    TD3_ALG["TD3"]
    A2C_ALG["A2C"]
    
    V2G_ORACLE["V2GProfitMaxOracle"]
    POWER_TRACK["PowerTrackingErrorrMin"]
    V2G_GB["V2GProfitMaxOracleGB"]
    
    HEUR --> RR
    HEUR --> CAFP
    HEUR --> CALP
    HEUR --> RAND
    
    MPC --> EMPC_V2G
    MPC --> EMPC_G2V
    MPC --> OCMF_V2G
    MPC --> OCMF_G2V
    
    RL --> PPO_ALG
    RL --> SAC_ALG 
    RL --> DDPG_ALG
    RL --> TD3_ALG
    RL --> A2C_ALG
    
    OPT --> V2G_ORACLE
    OPT --> POWER_TRACK
    OPT --> V2G_GB
```

*Sources: [README.md:267-295](), [evaluator.py:115-149]()*

## Algorithm Interface Architecture

All control algorithms in EV2Gym implement a common interface pattern that enables seamless integration with the simulation environment and evaluation framework.

```mermaid
graph TB
    subgraph "EV2Gym Environment Interface"
        ENV_API["EV2Gym Environment<br/>ev2gym_env.EV2Gym"]
        STEP["env.step(actions)"]
        RESET["env.reset()"]
        STATE["Environment State"]
        REWARD["Reward Calculation"]
    end
    
    subgraph "Algorithm Interface Patterns"
        RL_PATTERN["RL Pattern<br/>model.predict(state)"]
        BASELINE_PATTERN["Baseline Pattern<br/>model.get_action(env)"]
    end
    
    subgraph "Concrete Algorithm Classes"
        subgraph "Heuristics"
            RR_CLASS["RoundRobin()"]
            CAFP_CLASS["ChargeAsFastAsPossible()"]
        end
        
        subgraph "MPC Controllers"
            EMPC_CLASS["eMPC_V2G(env, control_horizon)"]
            OCMF_CLASS["OCMF_V2G(env, control_horizon)"]
        end
        
        subgraph "RL Agents"  
            PPO_CLASS["PPO.load(model_path, env)"]
            SAC_CLASS["SAC.load(model_path, env)"]
        end
        
        subgraph "Optimal Solvers"
            ORACLE_CLASS["V2GProfitMaxOracle(env, replay_path)"]
            GUROBI_CLASS["PowerTrackingErrorrMin(env)"]
        end
    end
    
    RL_PATTERN --> PPO_CLASS
    RL_PATTERN --> SAC_CLASS
    
    BASELINE_PATTERN --> RR_CLASS
    BASELINE_PATTERN --> CAFP_CLASS
    BASELINE_PATTERN --> EMPC_CLASS
    BASELINE_PATTERN --> OCMF_CLASS
    BASELINE_PATTERN --> ORACLE_CLASS
    BASELINE_PATTERN --> GUROBI_CLASS
    
    Concrete Algorithm Classes --> ENV_API
    ENV_API --> STATE
    STATE --> Algorithm Interface Patterns
    Algorithm Interface Patterns --> STEP
    STEP --> REWARD
```

*Sources: [evaluator.py:179-262](), [README.md:42-44](), [README.md:64-76]()*

## Algorithm Execution Flow

The evaluation framework in EV2Gym provides a unified execution pattern for all algorithm types, enabling fair comparison and benchmarking.

```mermaid
flowchart TD
    START["Algorithm Evaluation Start"]
    LOAD_CONFIG["Load Configuration<br/>yaml.load(config_file)"]
    
    ALGO_TYPE{"Algorithm Type?"}
    
    RL_INIT["RL Agent Initialization<br/>algorithm.load(model_path, env)"]
    BASELINE_INIT["Baseline Initialization<br/>algorithm(env=env)"]
    MPC_INIT["MPC Initialization<br/>algorithm(env, control_horizon)"]
    
    SIM_LOOP["Simulation Loop<br/>for i in range(simulation_length)"]
    
    RL_ACTION["action = model.predict(state)"]
    BASELINE_ACTION["actions = model.get_action(env)"]
    
    ENV_STEP["new_state, reward, done = env.step(actions)"]
    COLLECT_STATS["Collect Performance Statistics"]
    
    DONE_CHECK{"done?"}
    SAVE_RESULTS["Save Results<br/>CSV, LaTeX, Plots"]
    
    START --> LOAD_CONFIG
    LOAD_CONFIG --> ALGO_TYPE
    
    ALGO_TYPE -->|"PPO, SAC, DDPG, etc."| RL_INIT
    ALGO_TYPE -->|"Heuristics, Oracle"| BASELINE_INIT  
    ALGO_TYPE -->|"eMPC, OCMF"| MPC_INIT
    
    RL_INIT --> SIM_LOOP
    BASELINE_INIT --> SIM_LOOP
    MPC_INIT --> SIM_LOOP
    
    SIM_LOOP --> RL_ACTION
    SIM_LOOP --> BASELINE_ACTION
    
    RL_ACTION --> ENV_STEP
    BASELINE_ACTION --> ENV_STEP
    
    ENV_STEP --> COLLECT_STATS
    COLLECT_STATS --> DONE_CHECK
    
    DONE_CHECK -->|"No"| SIM_LOOP
    DONE_CHECK -->|"Yes"| SAVE_RESULTS
```

*Sources: [evaluator.py:166-299](), [evaluator.py:248-262]()*

## Performance Metrics

EV2Gym collects comprehensive performance metrics for all algorithms to enable detailed analysis and comparison:

| Metric Category | Metrics | Purpose |
|-----------------|---------|---------|
| **Energy Management** | `total_energy_charged`, `total_energy_discharged` | Track energy flow |
| **Economic** | `total_profits`, `average_user_satisfaction` | Financial performance |
| **Grid Compliance** | `power_tracker_violation`, `tracking_error` | Grid stability |
| **System Performance** | `total_transformer_overload`, `battery_degradation` | Infrastructure impact |
| **Execution** | `time`, `total_reward` | Computational efficiency |

*Sources: [evaluator.py:267-287]()*

## Configuration Integration

Control algorithms integrate with EV2Gym's configuration system to support different scenarios and use cases:

```mermaid
graph LR
    CONFIG["YAML Configuration Files"]
    
    V2G_PROFIT["V2GProfitMax.yaml<br/>reward: profit_maximization<br/>state: V2G_profit_max"]
    PUBLIC_PST["PublicPST.yaml<br/>reward: SquaredTrackingErrorReward<br/>state: PublicPST"] 
    V2G_LOADS["V2GProfitPlusLoads.yaml<br/>reward: ProfitMax_TrPenalty_UserIncentives<br/>state: V2G_profit_max_loads"]
    
    ALGO_SELECT["Algorithm Selection<br/>evaluator.py algorithms list"]
    REWARD_FUNC["Reward Function Mapping<br/>Lines 74-91"]
    STATE_FUNC["State Function Mapping<br/>Lines 74-91"]
    
    CONFIG --> V2G_PROFIT
    CONFIG --> PUBLIC_PST
    CONFIG --> V2G_LOADS
    
    V2G_PROFIT --> REWARD_FUNC
    PUBLIC_PST --> REWARD_FUNC  
    V2G_LOADS --> REWARD_FUNC
    
    V2G_PROFIT --> STATE_FUNC
    PUBLIC_PST --> STATE_FUNC
    V2G_LOADS --> STATE_FUNC
    
    REWARD_FUNC --> ALGO_SELECT
    STATE_FUNC --> ALGO_SELECT
```

*Sources: [evaluator.py:74-91](), [README.md:287-291]()*

---

# Page: Heuristic Baselines

# Heuristic Baselines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ev2gym/baselines/heuristics.py](ev2gym/baselines/heuristics.py)
- [ev2gym/rl_agent/action_wrappers.py](ev2gym/rl_agent/action_wrappers.py)
- [ev2gym/rl_agent/noise_wrappers.py](ev2gym/rl_agent/noise_wrappers.py)
- [evaluator.py](evaluator.py)

</details>



This document covers the rule-based control algorithms implemented in EV2Gym that serve as baseline algorithms for electric vehicle charging control. These heuristic algorithms provide simple, deterministic charging strategies that can be used for comparison against more sophisticated control methods like reinforcement learning and model predictive control.

For information about reinforcement learning agents, see [Reinforcement Learning](#3.3). For model predictive control implementations, see [Model Predictive Control](#3.2). For optimal solution benchmarks, see [Optimal Solutions](#3.4).

## Overview

Heuristic baselines in EV2Gym are rule-based algorithms that make charging decisions based on predefined strategies without learning or optimization. These algorithms serve multiple purposes:

- **Baseline Comparison**: Provide reference performance metrics for evaluating more advanced algorithms
- **Simple Control**: Offer straightforward charging strategies for basic scenarios
- **System Testing**: Enable testing of the EV2Gym environment with predictable behavior
- **Educational Use**: Demonstrate fundamental charging strategies

The heuristic algorithms are implemented as classes that follow a common interface, with each providing a `get_action()` method that returns charging actions based on the current environment state.

**System Architecture - Heuristic Integration**

```mermaid
graph TD
    ENV["EV2Gym Environment"] --> HEUR_IF["Heuristic Interface"]
    HEUR_IF --> GET_ACTION["get_action(env)"]
    
    GET_ACTION --> RR["RoundRobin"]
    GET_ACTION --> CAFP["ChargeAsFastAsPossible"]
    GET_ACTION --> CALP["ChargeAsLateAsPossible"]
    GET_ACTION --> RAND["RandomAgent"]
    GET_ACTION --> OTHER["Other Heuristics"]
    
    RR --> ACTION_VEC["np.ndarray actions"]
    CAFP --> ACTION_VEC
    CALP --> ACTION_VEC
    RAND --> ACTION_VEC
    OTHER --> ACTION_VEC
    
    ACTION_VEC --> ENV_STEP["env.step(actions)"]
    ENV_STEP --> REWARD["reward, next_state"]
    
    subgraph "Action Processing"
        ACTION_VEC --> WRAPPERS["Action Wrappers"]
        WRAPPERS --> FINAL_ACTION["Final Actions"]
    end
```

Sources: [ev2gym/baselines/heuristics.py:1-614](), [evaluator.py:114-131]()

## Core Heuristic Classes

The main heuristic algorithms are implemented in the `ev2gym.baselines.heuristics` module. Each algorithm implements a consistent interface while providing different charging strategies.

### Basic Charging Strategies

**ChargeAsFastAsPossible**

The simplest heuristic that charges all connected EVs at maximum power whenever possible.

```mermaid
graph TD
    START["ChargeAsFastAsPossible.get_action()"] --> CHECK_PORTS["Check all charging ports"]
    CHECK_PORTS --> CONNECTED{"EV Connected?"}
    CONNECTED -->|Yes| SET_MAX["action[port] = 1.0"]
    CONNECTED -->|No| SET_ZERO["action[port] = 0.0"]
    SET_MAX --> NEXT_PORT["Next port"]
    SET_ZERO --> NEXT_PORT
    NEXT_PORT --> MORE_PORTS{"More ports?"}
    MORE_PORTS -->|Yes| CHECK_PORTS
    MORE_PORTS -->|No| RETURN["return np.ones(num_ports)"]
```

Sources: [ev2gym/baselines/heuristics.py:148-162]()

**ChargeAsLateAsPossible**

This algorithm delays charging until the minimum required time before departure, ensuring EVs are charged just in time.

**RoundRobin**

Implements a fair scheduling algorithm that rotates charging opportunities among connected EVs based on power setpoint requirements.

### Power-Aware Strategies

**RoundRobin_GF (Greedy Fair)**

An enhanced version of RoundRobin that considers power constraints and EV capabilities more precisely.

```mermaid
graph TD
    RR_START["RoundRobin_GF.get_action()"] --> GET_SETPOINT["power_setpoint = env.power_setpoints[step]"]
    GET_SETPOINT --> UPDATE_BUFFER["update_ev_buffer(env)"]
    UPDATE_BUFFER --> CALC_POTENTIAL["total_power_potential = sum(min_power)"]
    
    CALC_POTENTIAL --> LOOP_START["counter = 0"]
    LOOP_START --> LOOP_CHECK{"counter < len(ev_buffer)"}
    LOOP_CHECK -->|Yes| ADD_POWER["total_power_potential += next_power"]
    ADD_POWER --> CHECK_LIMIT{"total_power > setpoint?"}
    CHECK_LIMIT -->|No| INCREMENT["counter++"]
    INCREMENT --> LOOP_CHECK
    CHECK_LIMIT -->|Yes| SELECT_EVS["evs_to_charge = ev_buffer[:counter]"]
    LOOP_CHECK -->|No| SELECT_EVS
    
    SELECT_EVS --> SET_ACTIONS["Set actions for selected EVs"]
    SET_ACTIONS --> RETURN_ACTIONS["return action_list"]
```

Sources: [ev2gym/baselines/heuristics.py:266-396]()

### Specialized Algorithms

**ChargeAsFastAsPossibleToDesiredCapacity**

Charges EVs only until they reach their desired capacity rather than full capacity, accounting for user preferences.

**RandomAgent**

Generates random actions within valid bounds, useful for testing and as a baseline representing random control.

## Algorithm Interface and Implementation

All heuristic algorithms follow a common interface pattern:

| Method | Purpose | Returns |
|--------|---------|---------|
| `__init__(self, env, **kwargs)` | Initialize algorithm with environment reference | None |
| `get_action(self, env)` | Generate actions for current timestep | `np.ndarray` of actions |
| `algo_name` | Class attribute containing algorithm name | String |

The algorithms receive the environment state and return a numpy array of actions corresponding to each charging port.

**Heuristic Class Hierarchy**

```mermaid
classDiagram
    class BaseHeuristic {
        +algo_name: str
        +__init__(env, kwargs)
        +get_action(env) np.ndarray
    }
    
    class RoundRobin {
        +algo_name: "Round Robin"
        +ev_buffer: List[int]
        +average_power: float
        +update_ev_buffer(env)
        +get_action(env) np.ndarray
    }
    
    class ChargeAsFastAsPossible {
        +algo_name: "Charge As Fast As Possible"
        +get_action(env) np.ndarray
    }
    
    class ChargeAsLateAsPossible {
        +algo_name: "Charge As Late As Possible"
        +update_ev_buffer(env) List[int]
        +get_action(env) np.ndarray
    }
    
    class RandomAgent {
        +algo_name: "Random Actions"
        +get_action(env) np.ndarray
    }
    
    BaseHeuristic <|-- RoundRobin
    BaseHeuristic <|-- ChargeAsFastAsPossible
    BaseHeuristic <|-- ChargeAsLateAsPossible
    BaseHeuristic <|-- RandomAgent
```

Sources: [ev2gym/baselines/heuristics.py:7-614]()

## Integration with Evaluation Framework

The heuristic algorithms are integrated into EV2Gym's evaluation framework through the `evaluator.py` script. This allows for systematic comparison of different algorithms.

**Evaluation Flow for Heuristics**

```mermaid
graph TD
    EVAL_START["evaluator()"] --> LOAD_CONFIG["Load YAML config"]
    LOAD_CONFIG --> DEFINE_ALGOS["algorithms = [ChargeAsFastAsPossible, RoundRobin, ...]"]
    DEFINE_ALGOS --> REPLAY_CHECK{"Replay files exist?"}
    
    REPLAY_CHECK -->|No| GEN_REPLAY["generate_replay()"]
    REPLAY_CHECK -->|Yes| LOAD_REPLAY["Load existing replays"]
    GEN_REPLAY --> LOAD_REPLAY
    
    LOAD_REPLAY --> ALGO_LOOP["For each algorithm"]
    ALGO_LOOP --> CREATE_ENV["env = ev2gym_env.EV2Gym(replay_path)"]
    CREATE_ENV --> INIT_MODEL["model = algorithm(env=env)"]
    INIT_MODEL --> SIM_LOOP["Simulation loop"]
    
    SIM_LOOP --> GET_ACTION["actions = model.get_action(env)"]
    GET_ACTION --> ENV_STEP["env.step(actions)"]
    ENV_STEP --> CHECK_DONE{"done?"}
    CHECK_DONE -->|No| GET_ACTION
    CHECK_DONE -->|Yes| COLLECT_STATS["Collect performance statistics"]
    
    COLLECT_STATS --> NEXT_ALGO{"More algorithms?"}
    NEXT_ALGO -->|Yes| ALGO_LOOP
    NEXT_ALGO -->|No| SAVE_RESULTS["Save results to CSV/LaTeX"]
```

Sources: [evaluator.py:114-320]()

The evaluation framework automatically handles:
- **Environment Setup**: Creates EV2Gym environment with replay data
- **Algorithm Instantiation**: Initializes heuristic classes with environment reference  
- **Performance Metrics**: Collects statistics like total profits, tracking error, user satisfaction
- **Result Comparison**: Generates comparative analysis across algorithms

## Action Space Integration

Heuristic algorithms work within EV2Gym's action space constraints and can be combined with action wrappers for enhanced functionality.

### Action Wrappers Compatibility

| Wrapper Class | Purpose | Heuristic Compatibility |
|---------------|---------|------------------------|
| `BinaryAction` | Convert continuous to binary actions | Compatible with all heuristics |
| `ThreeStep_Action` | Discretize to three action levels | Compatible with all heuristics |
| `Rescale_RepairLayer` | Ensure power setpoint compliance | Designed for continuous heuristics |
| `FailedActionCommunication` | Simulate communication failures | Compatible with all heuristics |

The wrappers modify the action space or add noise/constraints while preserving the heuristic algorithm logic.

**Action Processing Pipeline**

```mermaid
graph LR
    HEURISTIC["Heuristic Algorithm"] --> RAW_ACTION["Raw Actions"]
    RAW_ACTION --> WRAPPER1["Action Wrapper 1"]
    WRAPPER1 --> WRAPPER2["Action Wrapper N"]
    WRAPPER2 --> FINAL_ACTION["Final Actions"]
    FINAL_ACTION --> ENV_STEP["env.step()"]
    
    subgraph "Available Wrappers"
        BIN["BinaryAction"]
        THREE["ThreeStep_Action"]
        RESCALE["Rescale_RepairLayer"]
        NOISE["FailedActionCommunication"]
    end
```

Sources: [ev2gym/rl_agent/action_wrappers.py:1-605](), [ev2gym/rl_agent/noise_wrappers.py:1-200]()

## Usage Examples

Heuristic algorithms can be used standalone or as part of comparative evaluations:

```python
# Standalone usage
from ev2gym.baselines.heuristics import RoundRobin
from ev2gym.models import ev2gym_env

env = ev2gym_env.EV2Gym(config_file="config.yaml")
agent = RoundRobin(env=env)

for step in range(env.simulation_length):
    actions = agent.get_action(env)
    next_state, reward, done, _, stats = env.step(actions)
    if done:
        break
```

The algorithms are automatically included in evaluation runs when specified in the `algorithms` list within `evaluator.py`.

Sources: [evaluator.py:237-244](), [ev2gym/baselines/heuristics.py:54-95]()

---

# Page: Model Predictive Control

# Model Predictive Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [ev2gym/baselines/mpc/__init__.py](ev2gym/baselines/mpc/__init__.py)
- [ev2gym/baselines/mpc/eMPC_v2.py](ev2gym/baselines/mpc/eMPC_v2.py)
- [ev2gym/baselines/mpc/mpc.py](ev2gym/baselines/mpc/mpc.py)
- [ev2gym/rl_agent/reward.py](ev2gym/rl_agent/reward.py)

</details>



Model Predictive Control (MPC) algorithms in EV2Gym provide optimization-based control strategies for electric vehicle charging management. These algorithms use mathematical optimization to determine optimal charging/discharging actions over a prediction horizon, considering system constraints, energy prices, and EV requirements.

For reinforcement learning approaches, see [Reinforcement Learning](#3.3). For simple rule-based strategies, see [Heuristic Baselines](#3.1). For benchmark optimal solutions, see [Optimal Solutions](#3.4).

## Architecture Overview

The MPC implementation follows a class hierarchy with an abstract base class defining common functionality and concrete implementations for different charging scenarios.

**MPC Class Hierarchy**

```mermaid
classDiagram
    class MPC {
        <<abstract>>
        +env: EV2GymEnv
        +control_horizon: int
        +n_ports: int
        +T: float
        +get_action(env)* : ndarray
        +update_tr_power(t): void
        +reconstruct_state(t): void
        +calculate_InequalityConstraints(t): void
    }
    
    class eMPC_V2G_v2 {
        +na: int
        +nb: int
        +get_action(env): ndarray
        +v2g_station_models(t): void
        +calculate_XF_V2G(t): void
        +set_power_limits_V2G(t): void
    }
    
    class eMPC_G2V_v2 {
        +na: int  
        +nb: int
        +get_action(env): ndarray
        +g2v_station_models(t): void
        +calculate_XF_G2V(t): void
        +set_power_limits_G2V(t): void
    }
    
    MPC <|-- eMPC_V2G_v2
    MPC <|-- eMPC_G2V_v2
```

Sources: [ev2gym/baselines/mpc/mpc.py:13-450](), [ev2gym/baselines/mpc/eMPC_v2.py:16-388]()

## Core MPC Base Class

The `MPC` abstract base class provides common functionality for all MPC implementations, including environment interface, constraint handling, and state management.

**MPC Control Flow**

```mermaid
flowchart TD
    A["get_action(env)"] --> B["update_tr_power(t)"]
    B --> C["reconstruct_state(t)"]
    C --> D["calculate_XF_**(t)"]
    D --> E["**_station_models(t)"]
    E --> F["calculate_InequalityConstraints(t)"]
    F --> G["set_power_limits_**(t)"]
    G --> H["Gurobi Optimization"]
    H --> I["Process Solution"]
    I --> J["Return Actions"]
    
    H --> K{"Infeasible?"}
    K -->|Yes| L["Relax Constraints"]
    L --> H
    K -->|No| I
```

### Key Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `control_horizon` | Prediction steps ahead | [ev2gym/baselines/mpc/mpc.py:41]() |
| `n_ports` | Number of charging ports | [ev2gym/baselines/mpc/mpc.py:33]() |
| `T` | Time step in hours | [ev2gym/baselines/mpc/mpc.py:34]() |
| `x_next` | Current EV states | [ev2gym/baselines/mpc/mpc.py:210]() |
| `AU`, `bU` | Inequality constraints | [ev2gym/baselines/mpc/mpc.py:376-378]() |

### State Reconstruction

The MPC base class reconstructs the current system state from the environment:

```python
# Current EV battery capacities at each charging port
for charger in self.env.charging_stations:
    for ev in charger.evs_connected:
        if ev is None:
            self.x_next[counter] = 0  # No EV connected
        else:
            self.x_next[counter] = ev.current_capacity  # Current SoC
```

Sources: [ev2gym/baselines/mpc/mpc.py:266-291]()

### Transformer Constraints

MPC algorithms respect transformer power limits by incorporating them into the optimization constraints:

```python
# Add transformer power limit constraints for each transformer and time step
for tr_index in range(self.number_of_transformers):
    for i in range(self.control_horizon):
        model.addConstr((quicksum(u[j] for charging_stations_on_transformer) +
                        self.tr_loads[tr_index, i] + 
                        self.tr_pv[tr_index, i] <= 
                        self.tr_power_limit[tr_index, i]))
```

Sources: [ev2gym/baselines/mpc/mpc.py:231-255](), [ev2gym/baselines/mpc/eMPC_v2.py:112-133]()

## MPC Variants

### eMPC_V2G_v2: Bidirectional Charging

The `eMPC_V2G_v2` class implements vehicle-to-grid (V2G) capable MPC, allowing both charging and discharging operations.

**V2G Decision Variables**

```mermaid
graph TD
    A["Decision Variables"] --> B["u[2*n*h]: Power Variables"]
    B --> C["u[0,2,4,...]: Charging Power"]
    B --> D["u[1,3,5,...]: Discharging Power"]
    A --> E["Zbin[n*h]: Binary Variables"]
    E --> F["Zbin=1: Charging Mode"]
    E --> G["Zbin=0: Discharging Mode"]
    
    H["Constraints"] --> I["u_charge <= P_max * Zbin"]
    H --> J["u_discharge <= P_max * (1-Zbin)"]
    H --> K["SoC Bounds"]
    H --> L["Transformer Limits"]
```

#### Key Features

- **Bidirectional Power Flow**: Supports both charging (`u[0,2,4,...]`) and discharging (`u[1,3,5,...]`) 
- **Binary Logic**: Uses `Zbin` variables to prevent simultaneous charge/discharge
- **Economic Optimization**: Minimizes cost using charge/discharge prices
- **Constraint Relaxation**: Automatically relaxes SoC constraints when infeasible

Sources: [ev2gym/baselines/mpc/eMPC_v2.py:32-258]()

#### Objective Function

The V2G variant optimizes economic cost over the prediction horizon:

```python
# Cost function: charge_price * charge_power - discharge_price * discharge_power
f = []
for i in range(self.control_horizon):
    for j in range(self.n_ports):
        f.append(self.T * self.ch_prices[t + i])      # Charging cost
        f.append(-self.T * self.disch_prices[t + i])  # Discharge revenue
```

Sources: [ev2gym/baselines/mpc/eMPC_v2.py:62-69]()

### eMPC_G2V_v2: Unidirectional Charging

The `eMPC_G2V_v2` class implements grid-to-vehicle (G2V) only charging, supporting only energy flow from grid to vehicle.

**G2V Simplified Model**

```mermaid
graph TD
    A["Decision Variables"] --> B["u[n*h]: Charging Power Only"]
    C["Constraints"] --> D["0 <= u <= P_max"]
    C --> E["SoC Bounds"]
    C --> F["Transformer Limits"]
    
    G["Objective"] --> H["Minimize: charge_price * power"]
```

#### Key Features

- **Unidirectional Flow**: Only charging power variables (`nb = na`)
- **Simplified Constraints**: No binary variables or discharge logic
- **Faster Computation**: Reduced complexity compared to V2G variant
- **G2V Optimization**: Focuses on charging cost minimization

Sources: [ev2gym/baselines/mpc/eMPC_v2.py:280-388]()

## Mathematical Formulation

The MPC optimization follows a discrete-time linear system model for EV battery dynamics:

### System Dynamics

```
x[k+1] = A[k] * x[k] + B[k] * u[k]
```

Where:
- `x[k]`: EV battery state (SoC) at time k
- `u[k]`: Control input (charging/discharging power) at time k  
- `A[k]`: State transition matrix (identity for battery model)
- `B[k]`: Input matrix (includes efficiency and time scaling)

### Station Models

The station models define how control inputs affect battery states:

**V2G Station Model**:
```python
# Charging and discharging efficiency incorporated
Bmono2.append(self.ch_eff * bnew[:, i])      # Charging efficiency
Bmono2.append(-self.disch_eff * bnew[:, i])  # Discharging efficiency
```

**G2V Station Model**:
```python  
# Only charging efficiency
self.Bmono = self.ch_eff * self.T * diag(self.u[:, i])
```

Sources: [ev2gym/baselines/mpc/mpc.py:323-349]()

### Constraint Matrix Construction

The optimization constraints are built using the prediction model:

```python
# Complete model calculation - maps control inputs to state predictions
self.Gu = zeros((control_horizon * na, control_horizon * nb))

# Inequality constraints: lower_bound <= Gu * u <= upper_bound  
self.AU = vstack((self.Gu, -self.Gu))
self.bU = concatenate((abs(XMAX - Gxx0), -XF + Gxx0))
```

Sources: [ev2gym/baselines/mpc/mpc.py:350-378]()

## Constraint Handling

### Battery Constraints

- **SoC Limits**: `min_SoC <= x[k] <= max_battery_capacity`
- **Final SoC**: `x[departure_time] >= desired_capacity`
- **Power Limits**: `0 <= u_charge <= P_max`, `0 <= u_discharge <= P_max`

### Infrastructure Constraints  

- **Transformer Limits**: Sum of charging station power ≤ transformer capacity
- **Mutual Exclusion**: Cannot charge and discharge simultaneously (V2G only)

### Infeasibility Handling

When the optimization becomes infeasible, the V2G variant automatically relaxes constraints:

```python
if model.status == GRB.Status.INFEASIBLE:
    # Reduce departure SoC requirements
    self.x_final[i, j-1] -= self.p_max_MT[i, j-1] * self.T
```

Sources: [ev2gym/baselines/mpc/eMPC_v2.py:193-231]()

## Integration with EV2Gym Environment

MPC algorithms integrate with the EV2Gym environment through the standard agent interface:

### Environment Interface

```mermaid
sequenceDiagram
    participant Env as "EV2GymEnv"
    participant MPC as "MPC Agent"
    participant Gurobi as "Gurobi Solver"
    
    Env->>MPC: get_action(env)
    MPC->>MPC: update_tr_power(t)
    MPC->>MPC: reconstruct_state(t)  
    MPC->>MPC: build_constraints()
    MPC->>Gurobi: optimize()
    Gurobi-->>MPC: solution
    MPC->>MPC: normalize_actions()
    MPC-->>Env: actions[n_ports]
    Env->>Env: step(actions)
```

### Action Normalization

MPC outputs are normalized to the environment's expected action space:

```python
# Convert optimization variables to normalized actions [-1, 1]
actions = zeros(self.n_ports)
if a[i] > threshold and a[i+1] > threshold:
    raise ValueError("Charging and discharging simultaneously")
elif a[i] > threshold:  # Charging
    actions[i//2] = a[i] / self.max_ch_power[i//2]
elif a[i+1] > threshold:  # Discharging  
    actions[i//2] = -a[i+1] / abs(self.max_disch_power[i//2])
```

Sources: [ev2gym/baselines/mpc/eMPC_v2.py:240-257]()

### Performance Tracking

The MPC base class tracks optimization performance:

- **Execution Time**: `self.total_exec_time += model.Runtime`
- **Solver Parameters**: `time_limit`, `MIPGap`, `output_flag`
- **Feasibility Status**: Automatic constraint relaxation on infeasibility

Sources: [ev2gym/baselines/mpc/mpc.py:18-22](), [ev2gym/baselines/mpc/eMPC_v2.py:184-189]()

---

# Page: Reinforcement Learning

# Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ev2gym/baselines/heuristics.py](ev2gym/baselines/heuristics.py)
- [ev2gym/baselines/mpc/__init__.py](ev2gym/baselines/mpc/__init__.py)
- [ev2gym/rl_agent/action_wrappers.py](ev2gym/rl_agent/action_wrappers.py)
- [ev2gym/rl_agent/noise_wrappers.py](ev2gym/rl_agent/noise_wrappers.py)
- [ev2gym/rl_agent/reward.py](ev2gym/rl_agent/reward.py)
- [ev2gym/scripts/create_eval_replays.py](ev2gym/scripts/create_eval_replays.py)
- [ev2gym/scripts/generate_trajectories.py](ev2gym/scripts/generate_trajectories.py)
- [train_stable_baselines.py](train_stable_baselines.py)

</details>



This document covers the reinforcement learning (RL) implementation in EV2Gym, including agent training, state representations, reward functions, and action wrappers. For information about other control algorithms like heuristics and MPC, see [Heuristic Baselines](#3.1) and [Model Predictive Control](#3.2). For training procedures and evaluation frameworks, see [Training RL Agents](#4.1) and [Algorithm Comparison](#4.2).

## RL Agent Architecture

EV2Gym integrates reinforcement learning through Stable Baselines 3, providing a complete framework for training and evaluating RL agents on electric vehicle charging control problems. The system supports multiple RL algorithms and provides extensive customization through state functions, reward functions, and action wrappers.

```mermaid
graph TB
    subgraph "RL Training Pipeline"
        SB3["`**Stable Baselines 3**
        PPO, SAC, DDPG, TD3, A2C, TQC, TRPO, ARS`"]
        
        TrainScript["`**train_stable_baselines.py**
        Main training orchestrator`"]
        
        GymEnv["`**gym.envs.register**
        'evs-v0' environment`"]
    end
    
    subgraph "EV2Gym Environment"
        Env["`**EV2Gym**
        ev2gym.models.ev2gym_env`"]
        
        StateFunc["`**State Functions**
        V2G_profit_max
        PublicPST
        V2G_profit_max_loads`"]
        
        RewardFunc["`**Reward Functions**
        profit_maximization
        SquaredTrackingErrorReward
        ProfitMax_TrPenalty_UserIncentives`"]
    end
    
    subgraph "Action Processing"
        ActionWrappers["`**Action Wrappers**
        BinaryAction
        ThreeStep_Action
        Rescale_RepairLayer`"]
        
        NoiseWrappers["`**Noise Wrappers**
        FailedActionCommunication
        DelayedObservation`"]
    end
    
    TrainScript --> SB3
    TrainScript --> GymEnv
    GymEnv --> Env
    Env --> StateFunc
    Env --> RewardFunc
    SB3 --> ActionWrappers
    ActionWrappers --> NoiseWrappers
    NoiseWrappers --> Env
```

Sources: [train_stable_baselines.py:1-194](), [ev2gym/rl_agent/action_wrappers.py:1-605](), [ev2gym/rl_agent/noise_wrappers.py:1-200](), [ev2gym/rl_agent/reward.py:1-172]()

## Stable Baselines 3 Integration

The system supports a comprehensive set of RL algorithms through Stable Baselines 3 integration. Each algorithm can be configured with specific hyperparameters and training procedures.

| Algorithm | Implementation | Key Features |
|-----------|---------------|---------------|
| PPO | `PPO("MlpPolicy", env)` | Policy gradient, on-policy |
| SAC | `SAC("MlpPolicy", env)` | Soft actor-critic, off-policy |
| DDPG | `DDPG("MlpPolicy", env)` | Deep deterministic policy gradient |
| TD3 | `TD3("MlpPolicy", env)` | Twin delayed deep deterministic |
| A2C | `A2C("MlpPolicy", env)` | Advantage actor-critic |
| TQC | `TQC("MlpPolicy", env)` | Truncated quantile critics |
| TRPO | `TRPO("MlpPolicy", env)` | Trust region policy optimization |
| ARS | `ARS("MlpPolicy", env)` | Augmented random search |
| RecurrentPPO | `RecurrentPPO("MlpLstmPolicy", env)` | LSTM-based PPO |

```mermaid
graph LR
    subgraph "Algorithm Selection"
        ArgParser["`**argparse**
        --algorithm parameter`"]
        
        AlgoSwitch["`**Algorithm Switch**
        Lines 89-123`"]
    end
    
    subgraph "Model Instantiation"
        PPOModel["`**PPO Model**
        MlpPolicy, device, tensorboard_log`"]
        
        SACModel["`**SAC Model**
        MlpPolicy, device, tensorboard_log`"]
        
        DDPGModel["`**DDPG Model**
        learning_rate=1e-3
        buffer_size=1_000_000`"]
        
        OtherModels["`**Other Models**
        TD3, A2C, TQC, TRPO, ARS, RPPO`"]
    end
    
    subgraph "Training Configuration"
        TrainSteps["`**Training Steps**
        total_timesteps parameter`"]
        
        Callbacks["`**Callbacks**
        WandbCallback, EvalCallback`"]
        
        ModelSave["`**Model Saving**
        best_model.zip, last_model.zip`"]
    end
    
    ArgParser --> AlgoSwitch
    AlgoSwitch --> PPOModel
    AlgoSwitch --> SACModel
    AlgoSwitch --> DDPGModel
    AlgoSwitch --> OtherModels
    
    PPOModel --> TrainSteps
    SACModel --> TrainSteps
    DDPGModel --> TrainSteps
    OtherModels --> TrainSteps
    
    TrainSteps --> Callbacks
    Callbacks --> ModelSave
```

Sources: [train_stable_baselines.py:89-134](), [train_stable_baselines.py:24-36]()

## State Representations

EV2Gym provides multiple state function implementations that define how environmental information is presented to RL agents. The state representation depends on the specific problem formulation and charging scenario.

### State Function Mapping

```mermaid
graph TB
    subgraph "Problem Configurations"
        V2GProfit["`**V2GProfitMax.yaml**
        Bidirectional charging`"]
        
        PublicCharging["`**PublicPST.yaml**
        Power setpoint tracking`"]
        
        V2GLoads["`**V2GProfitPlusLoads.yaml**
        With load considerations`"]
    end
    
    subgraph "State Functions"
        V2GProfitState["`**V2G_profit_max**
        ev2gym.rl_agent.state`"]
        
        PublicPSTState["`**PublicPST**
        ev2gym.rl_agent.state`"]
        
        V2GLoadsState["`**V2G_profit_max_loads**
        ev2gym.rl_agent.state`"]
    end
    
    subgraph "Reward Functions"
        ProfitReward["`**profit_maximization**
        Cost optimization`"]
        
        TrackingReward["`**SquaredTrackingErrorReward**
        Power tracking`"]
        
        LoadsPenalty["`**ProfitMax_TrPenalty_UserIncentives**
        Multi-objective`"]
    end
    
    V2GProfit --> V2GProfitState
    PublicCharging --> PublicPSTState
    V2GLoads --> V2GLoadsState
    
    V2GProfitState --> ProfitReward
    PublicPSTState --> TrackingReward
    V2GLoadsState --> LoadsPenalty
```

Sources: [train_stable_baselines.py:39-51](), [ev2gym/rl_agent/state.py:12]()

## Reward Functions

The reward system implements various objective functions for different EV charging optimization problems. Each reward function encodes specific optimization goals and constraints.

### Core Reward Functions

| Reward Function | Purpose | Implementation |
|-----------------|---------|----------------|
| `SquaredTrackingErrorReward` | Power setpoint tracking | Squared error minimization |
| `profit_maximization` | Cost optimization | Revenue maximization with user satisfaction |
| `ProfitMax_TrPenalty_UserIncentives` | Multi-objective | Profit + transformer penalties + user incentives |
| `SqTrError_TrPenalty_UserIncentives` | Tracking with constraints | Power tracking + transformer limits |

```mermaid
graph TB
    subgraph "Reward Function Components"
        BaseReward["`**Base Reward**
        Primary objective`"]
        
        Penalties["`**Penalty Terms**
        Constraint violations`"]
        
        Incentives["`**Incentive Terms**
        User satisfaction`"]
    end
    
    subgraph "Power Tracking Rewards"
        SquaredError["`**SquaredTrackingErrorReward**
        -(setpoint - actual)²`"]
        
        TrackingWithPenalty["`**SqTrError_TrPenalty_UserIncentives**
        Tracking + transformer + user`"]
    end
    
    subgraph "Profit Maximization Rewards"
        ProfitMax["`**profit_maximization**
        total_costs - user_penalties`"]
        
        ProfitWithConstraints["`**ProfitMax_TrPenalty_UserIncentives**
        costs - transformer - user`"]
    end
    
    BaseReward --> SquaredError
    BaseReward --> ProfitMax
    
    Penalties --> TrackingWithPenalty
    Penalties --> ProfitWithConstraints
    
    Incentives --> TrackingWithPenalty
    Incentives --> ProfitWithConstraints
```

Sources: [ev2gym/rl_agent/reward.py:6-86](), [train_stable_baselines.py:40-50]()

## Action Spaces and Wrappers

EV2Gym provides sophisticated action processing through a hierarchy of wrappers that transform continuous actions into valid charging commands while handling various practical constraints.

### Action Wrapper Hierarchy

```mermaid
graph TB
    subgraph "Action Space Transformations"
        RawAction["`**Raw RL Action**
        Continuous [0,1]`"]
        
        BinaryWrapper["`**BinaryAction**
        Binary on/off control`"]
        
        ThreeStepWrapper["`**ThreeStep_Action**
        Three-level control`"]
        
        DiscreteWrapper["`**ThreeStep_Action_DiscreteActionSpace**
        Discrete action space`"]
    end
    
    subgraph "Constraint Handling"
        RescaleWrapper["`**Rescale_RepairLayer**
        Power setpoint compliance`"]
        
        MinMaxWrapper["`**MinMax_RepairLayer**
        Priority-based allocation`"]
    end
    
    subgraph "Communication Issues"
        ActionNoise["`**FailedActionCommunication**
        Communication failures`"]
        
        ObsDelay["`**DelayedObservation**
        Observation delays`"]
    end
    
    RawAction --> BinaryWrapper
    RawAction --> ThreeStepWrapper
    ThreeStepWrapper --> DiscreteWrapper
    
    BinaryWrapper --> RescaleWrapper
    ThreeStepWrapper --> RescaleWrapper
    RescaleWrapper --> MinMaxWrapper
    
    RescaleWrapper --> ActionNoise
    MinMaxWrapper --> ActionNoise
    ActionNoise --> ObsDelay
```

Sources: [ev2gym/rl_agent/action_wrappers.py:8-605](), [ev2gym/rl_agent/noise_wrappers.py:12-200]()

### Repair Layer Implementation

The `Rescale_RepairLayer` implements sophisticated power allocation logic to ensure charging actions comply with power setpoint constraints while maximizing charging efficiency.

```mermaid
graph LR
    subgraph "Power Allocation Process"
        ActionInput["`**Raw Actions**
        agent.get_action()`"]
        
        Rescale["`**rescale_actions()**
        Scale to [min_action, 1]`"]
        
        BufferUpdate["`**update_ev_buffer()**
        Track connected EVs`"]
    end
    
    subgraph "Power Calculation"
        CurrentPower["`**calculate_total_power()**
        Sum requested power`"]
        
        Setpoint["`**power_setpoint**
        Target power level`"]
        
        Compare["`**Power Comparison**
        current vs setpoint`"]
    end
    
    subgraph "Power Adjustment"
        Increase["`**Power Increase**
        Proportional scaling up`"]
        
        Decrease["`**Power Decrease**
        Proportional scaling down`"]
        
        Maintain["`**No Change**
        Within threshold`"]
    end
    
    ActionInput --> Rescale
    Rescale --> BufferUpdate
    BufferUpdate --> CurrentPower
    CurrentPower --> Compare
    
    Compare --> Increase
    Compare --> Decrease
    Compare --> Maintain
```

Sources: [ev2gym/rl_agent/action_wrappers.py:277-452](), [ev2gym/rl_agent/action_wrappers.py:245-275]()

## Training Process

The training pipeline orchestrates the entire RL training process, from environment setup to model evaluation and saving.

### Training Configuration

```mermaid
graph TB
    subgraph "Environment Setup"
        ConfigLoad["`**YAML Config**
        config_file parameter`"]
        
        GymRegister["`**gym.envs.register**
        'evs-v0' environment`"]
        
        EnvCreation["`**gym.make('evs-v0')**
        Environment instantiation`"]
    end
    
    subgraph "Training Infrastructure"
        WandbInit["`**wandb.init**
        Experiment tracking`"]
        
        EvalCallback["`**EvalCallback**
        Periodic evaluation`"]
        
        ModelDirs["`**Directory Setup**
        ./saved_models/, ./eval_logs/`"]
    end
    
    subgraph "Training Execution"
        ModelLearn["`**model.learn()**
        Training loop`"]
        
        ProgressBar["`**progress_bar=True**
        Training progress`"]
        
        Callbacks["`**Callback List**
        WandbCallback, EvalCallback`"]
    end
    
    ConfigLoad --> GymRegister
    GymRegister --> EnvCreation
    
    WandbInit --> EvalCallback
    EvalCallback --> ModelDirs
    
    EnvCreation --> ModelLearn
    ModelDirs --> ModelLearn
    ModelLearn --> Callbacks
```

Sources: [train_stable_baselines.py:62-87](), [train_stable_baselines.py:125-134]()

### Evaluation and Statistics

After training completion, the system performs comprehensive evaluation to assess agent performance across multiple metrics.

| Metric | Description | Usage |
|--------|-------------|--------|
| `total_ev_served` | Number of EVs successfully charged | Service quality |
| `total_profits` | Total revenue generated | Economic performance |
| `total_energy_charged` | Energy delivered to vehicles | Efficiency measure |
| `average_user_satisfaction` | User satisfaction score | Service quality |
| `tracking_error` | Power setpoint deviation | Control accuracy |
| `total_transformer_overload` | Grid constraint violations | Safety measure |

```mermaid
graph LR
    subgraph "Model Evaluation"
        BestModel["`**best_model.zip**
        Load best checkpoint`"]
        
        TestRuns["`**96*100 steps**
        Extended evaluation`"]
        
        StatsCollection["`**Statistics Collection**
        Performance metrics`"]
    end
    
    subgraph "Metrics Calculation"
        ServiceMetrics["`**Service Metrics**
        total_ev_served
        average_user_satisfaction`"]
        
        EconomicMetrics["`**Economic Metrics**
        total_profits
        total_energy_charged`"]
        
        SafetyMetrics["`**Safety Metrics**
        tracking_error
        transformer_overload`"]
    end
    
    subgraph "Results Logging"
        WandbLog["`**wandb.log()**
        Remote logging`"]
        
        ConsoleOutput["`**Print Statistics**
        Local output`"]
    end
    
    BestModel --> TestRuns
    TestRuns --> StatsCollection
    
    StatsCollection --> ServiceMetrics
    StatsCollection --> EconomicMetrics
    StatsCollection --> SafetyMetrics
    
    ServiceMetrics --> WandbLog
    EconomicMetrics --> WandbLog
    SafetyMetrics --> ConsoleOutput
```

Sources: [train_stable_baselines.py:137-193](), [train_stable_baselines.py:155-176]()

---

# Page: Optimal Solutions

# Optimal Solutions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ev2gym/baselines/gurobi_models/tracking_error.py](ev2gym/baselines/gurobi_models/tracking_error.py)
- [ev2gym/data/ev_specs.json](ev2gym/data/ev_specs.json)
- [ev2gym/data/ev_specs_ev_plus_phev.json](ev2gym/data/ev_specs_ev_plus_phev.json)
- [ev2gym/data/ev_specs_v2g_enabled2024.json](ev2gym/data/ev_specs_v2g_enabled2024.json)
- [ev2gym/utilities/utils.py](ev2gym/utilities/utils.py)
- [evaluator.py](evaluator.py)

</details>



This page documents the Gurobi-based optimal control algorithms that provide mathematically optimal benchmark solutions for electric vehicle charging problems in EV2Gym. These algorithms solve mixed-integer optimization problems to find the globally optimal charging/discharging schedules given perfect future information, serving as upper bounds for algorithm performance evaluation.

For information about model predictive control approaches, see [Model Predictive Control](#3.2). For reinforcement learning algorithms, see [Reinforcement Learning](#3.3).

## Overview

The optimal solutions module provides offline optimization algorithms that compute globally optimal charging schedules using mathematical programming. These algorithms have perfect foresight of all future events including EV arrivals, departures, electricity prices, and power setpoints, making them ideal benchmarks for evaluating the performance of online algorithms.

## Optimal Solution Architecture

```mermaid
graph TB
    subgraph "Optimal Solutions Module"
        PTM["PowerTrackingErrorrMin<br/>Minimize tracking error"]
        PMaxGB["V2GProfitMaxOracleGB<br/>Maximize profits (Gurobi)"]
        PMaxOracle["V2GProfitMaxOracle<br/>Maximize profits (Alternative)"]
        PMaxLoads["V2GProfitMaxLoadsOracle<br/>Profit + Load optimization"]
    end
    
    subgraph "Gurobi Framework"
        GUROBI["Gurobi Optimizer<br/>MIQP Solver"]
        VARIABLES["Optimization Variables<br/>energy, current_ev_ch, current_ev_dis"]
        CONSTRAINTS["Physical Constraints<br/>Transformer limits, EV capacity"]
        OBJECTIVE["Objective Functions<br/>Minimize error or maximize profit"]
    end
    
    subgraph "Input Data"
        REPLAY["Replay Files<br/>Complete simulation data"]
        EV_PARAMS["EV Parameters<br/>u, ev_arrival, t_dep"]
        GRID_PARAMS["Grid Parameters<br/>tra_max_amps, power_setpoints"]
        CS_PARAMS["Charging Station Params<br/>port_max_charge_current"]
    end
    
    subgraph "Output"
        ACTIONS["Optimal Actions<br/>Normalized [-1,1] range"]
        SCHEDULE["Charging Schedule<br/>Complete time series"]
    end
    
    Input Data --> Optimal Solutions Module
    Optimal Solutions Module --> GUROBI
    GUROBI --> VARIABLES
    GUROBI --> CONSTRAINTS  
    GUROBI --> OBJECTIVE
    GUROBI --> Output
    
    PTM --> GUROBI
    PMaxGB --> GUROBI
```

**Sources:** [evaluator.py:26-27](), [ev2gym/baselines/gurobi_models/tracking_error.py:14-421]()

## PowerTrackingErrorrMin

The `PowerTrackingErrorrMin` class solves an optimal power tracking problem that minimizes the squared tracking error between desired power setpoints and actual power consumption while respecting all physical constraints.

### Optimization Problem Formulation

```mermaid
graph TD
    subgraph "Decision Variables"
        ENERGY["energy[p,i,t]<br/>EV battery energy"]
        CURR_CH["current_ev_ch[p,i,t]<br/>Charging current"]
        CURR_DIS["current_ev_dis[p,i,t]<br/>Discharge current"]
        OMEGA_CH["omega_ch[p,i,t]<br/>Charging mode binary"]
        OMEGA_DIS["omega_dis[p,i,t]<br/>Discharge mode binary"]
    end
    
    subgraph "Physical Constraints"
        TR_LIMITS["Transformer Limits<br/>tra_max_amps, tra_min_amps"]
        CS_LIMITS["Charging Station Limits<br/>port_max_charge_current"]
        EV_LIMITS["EV Constraints<br/>ev_max_energy, ev_max_ch_power"]
        ENERGY_FLOW["Energy Conservation<br/>Battery dynamics"]
    end
    
    subgraph "Objective Function"
        TRACK_ERROR["Minimize Σ(power_setpoint - actual_power)²"]
    end
    
    Decision Variables --> Physical Constraints
    Physical Constraints --> TRACK_ERROR
    
    subgraph "Key Constraint Examples"
        CONST1["energy[p,i,t] = energy[p,i,t-1] + charge - discharge"]
        CONST2["omega_ch[p,i,t] * omega_dis[p,i,t] = 0"]
        CONST3["current_tr_ch[i,t] - current_tr_dis[i,t] ≤ tra_max_amps[i,t]"]
    end
```

**Sources:** [ev2gym/baselines/gurobi_models/tracking_error.py:60-306]()

### Key Implementation Details

The `PowerTrackingErrorrMin` class implements several critical optimization components:

| Component | Variables | Purpose |
|-----------|-----------|---------|
| Energy tracking | `energy[p,i,t]` | EV battery state over time |
| Current control | `current_ev_ch[p,i,t]`, `current_ev_dis[p,i,t]` | Charge/discharge currents |
| Mode selection | `omega_ch[p,i,t]`, `omega_dis[p,i,t]` | Binary variables for operation mode |
| Power aggregation | `power_tr_ch[i,t]`, `power_tr_dis[i,t]` | Transformer-level power flows |
| Error tracking | `power_error[t]` | Squared tracking error at each timestep |

**Sources:** [ev2gym/baselines/gurobi_models/tracking_error.py:61-141]()

### Constraint Implementation

The optimization problem includes comprehensive physical constraints:

```mermaid
graph LR
    subgraph "Constraint Hierarchy"
        EV_CONST["EV Level<br/>Battery capacity<br/>Power limits<br/>Efficiency"]
        CS_CONST["Charging Station<br/>Current aggregation<br/>Port limits"]
        TR_CONST["Transformer<br/>Circuit breaker<br/>Power flow"]
        GRID_CONST["Grid Level<br/>Power setpoints<br/>Tracking error"]
    end
    
    EV_CONST --> CS_CONST
    CS_CONST --> TR_CONST  
    TR_CONST --> GRID_CONST
```

**Sources:** [ev2gym/baselines/gurobi_models/tracking_error.py:147-343]()

## Integration with Evaluation Framework

The optimal solutions integrate seamlessly with the EV2Gym evaluation framework through a standardized interface:

```mermaid
graph TB
    subgraph "Evaluation Integration"
        EVALUATOR["evaluator.py<br/>Main evaluation script"]
        ALGORITHMS["algorithms = [<br/>PowerTrackingErrorrMin,<br/>V2GProfitMaxOracleGB<br/>]"]
        REPLAY_DATA["Replay Files<br/>Complete simulation state"]
    end
    
    subgraph "Execution Flow"
        LOAD_REPLAY["Load replay_path"]
        INIT_MODEL["model = algorithm(replay_path)"]
        GET_ACTIONS["model.get_action(env)"]
        COLLECT_STATS["Collect performance statistics"]
    end
    
    subgraph "Performance Metrics"
        TRACK_ERR["tracking_error"]
        PROF["total_profits"]
        USER_SAT["average_user_satisfaction"]
        EXEC_TIME["execution_time"]
    end
    
    EVALUATOR --> ALGORITHMS
    ALGORITHMS --> LOAD_REPLAY
    LOAD_REPLAY --> INIT_MODEL
    INIT_MODEL --> GET_ACTIONS
    GET_ACTIONS --> COLLECT_STATS
    COLLECT_STATS --> Performance Metrics
```

**Sources:** [evaluator.py:115-130](), [evaluator.py:237-239](), [evaluator.py:259]()

## Action Interface

All optimal solution classes implement a standardized action interface that converts optimization results to environment-compatible actions:

```python
def get_action(self, env, **kwargs):
    """Returns action for current step of environment"""
    step = env.current_step
    return self.actions[:, :, step].T.reshape(-1)
```

The `get_actions()` method normalizes optimization outputs to the `[-1, 1]` range expected by the EV2Gym environment:

- Positive values: Charging actions normalized by `port_max_charge_current`
- Negative values: Discharging actions normalized by `port_max_discharge_current`

**Sources:** [ev2gym/baselines/gurobi_models/tracking_error.py:393-421]()

## Algorithm Configuration

The optimal solutions support different optimization objectives through the evaluation configuration:

| Config File | Objective | Optimal Algorithm |
|-------------|-----------|-------------------|
| `PublicPST.yaml` | Power tracking | `PowerTrackingErrorrMin` |
| `V2GProfitMax.yaml` | Profit maximization | `V2GProfitMaxOracleGB` |
| `V2GProfitPlusLoads.yaml` | Profit + Load optimization | `V2GProfitMaxLoadsOracle` |

**Sources:** [evaluator.py:74-90](), [evaluator.py:126-129]()

## Technical Requirements

The optimal solutions require:

- **Gurobi Optimizer**: Commercial optimization solver with academic licenses available
- **Replay Files**: Complete simulation data with EV arrivals, departures, and grid conditions  
- **Perfect Information**: Full knowledge of future events for offline optimization
- **Computational Resources**: MIQP problems can be computationally intensive for large scenarios

The algorithms provide theoretical performance bounds but are not suitable for real-time control due to their offline nature and computational requirements.

**Sources:** [ev2gym/baselines/gurobi_models/tracking_error.py:8-11](), [ev2gym/baselines/gurobi_models/tracking_error.py:347-389]()

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ev2gym/scripts/create_eval_replays.py](ev2gym/scripts/create_eval_replays.py)
- [ev2gym/scripts/generate_trajectories.py](ev2gym/scripts/generate_trajectories.py)
- [evaluator.py](evaluator.py)
- [train_stable_baselines.py](train_stable_baselines.py)

</details>



## Purpose and Scope

This document covers the training and evaluation systems in EV2Gym, which enable users to train reinforcement learning agents and compare the performance of different control algorithms. The training system provides integration with Stable Baselines 3 for RL agent development, while the evaluation framework allows systematic comparison of heuristic baselines, model predictive control methods, optimal solutions, and trained RL agents.

For information about the core simulation environment, see [EV2Gym Environment](#2.1). For details about specific control algorithms, see [Control Algorithms](#3).

## Training System Architecture

The training system centers around Stable Baselines 3 integration and supports multiple RL algorithms with configurable reward functions and state representations.

### Training Process Flow

```mermaid
flowchart TD
    CONFIG["Configuration File<br/>(YAML)"] --> PARAMS["Parse Parameters<br/>algorithm, config_file, train_steps"]
    PARAMS --> REWARD_STATE["Select Functions<br/>reward_function, state_function"]
    
    REWARD_STATE --> ENV_REG["Register Gymnasium Environment<br/>gym.envs.register('evs-v0')"]
    ENV_REG --> ENV_CREATE["Create Environment<br/>gym.make('evs-v0')"]
    
    ENV_CREATE --> ALGO_INIT["Initialize Algorithm<br/>PPO, SAC, DDPG, etc."]
    ALGO_INIT --> CALLBACKS["Setup Callbacks<br/>WandbCallback, EvalCallback"]
    
    CALLBACKS --> TRAIN["Training Loop<br/>model.learn(total_timesteps)"]
    TRAIN --> SAVE["Save Model<br/>best_model.zip, last_model.zip"]
    
    SAVE --> TEST["Test Evaluation<br/>96*100 episodes"]
    TEST --> METRICS["Log Performance Metrics<br/>to Wandb"]
```

**Sources:** [train_stable_baselines.py:1-194]()

### Supported RL Algorithms

The training system supports multiple RL algorithms through Stable Baselines 3 integration:

| Algorithm | Class | Policy Type | Notes |
|-----------|-------|-------------|--------|
| PPO | `PPO` | `MlpPolicy` | Default stable algorithm |
| SAC | `SAC` | `MlpPolicy` | Off-policy actor-critic |
| DDPG | `DDPG` | `MlpPolicy` | Deterministic policy gradient |
| TD3 | `TD3` | `MlpPolicy` | Twin delayed DDPG |
| A2C | `A2C` | `MlpPolicy` | Advantage actor-critic |
| TQC | `TQC` | `MlpPolicy` | Truncated quantile critic |
| TRPO | `TRPO` | `MlpPolicy` | Trust region policy optimization |
| ARS | `ARS` | `MlpPolicy` | Augmented random search |
| RecurrentPPO | `RecurrentPPO` | `MlpLstmPolicy` | LSTM-based PPO |

**Sources:** [train_stable_baselines.py:89-124]()

### Configuration and State/Reward Functions

The training system automatically selects appropriate state and reward functions based on the configuration file:

```mermaid
graph TD
    CONFIG_FILE["Configuration File"] --> SCENARIO_CHECK["Scenario Detection"]
    
    SCENARIO_CHECK --> V2G_PROFIT["V2GProfitMax.yaml"]
    SCENARIO_CHECK --> PUBLIC_PST["PublicPST.yaml"] 
    SCENARIO_CHECK --> V2G_LOADS["V2GProfitPlusLoads.yaml"]
    
    V2G_PROFIT --> V2G_PROFIT_FUNCS["reward: profit_maximization<br/>state: V2G_profit_max"]
    PUBLIC_PST --> PST_FUNCS["reward: SquaredTrackingErrorReward<br/>state: PublicPST"]
    V2G_LOADS --> LOADS_FUNCS["reward: ProfitMax_TrPenalty_UserIncentives<br/>state: V2G_profit_max_loads"]
```

**Sources:** [train_stable_baselines.py:39-51]()

## Evaluation Framework

The evaluation system provides comprehensive algorithm comparison capabilities through the `evaluator.py` script, which supports multiple algorithm types and generates detailed performance analytics.

### Algorithm Comparison Pipeline

```mermaid
flowchart TD
    START["evaluator()"] --> LOAD_CONFIG["Load Configuration<br/>YAML + Arguments"]
    LOAD_CONFIG --> CHECK_REPLAYS["Check for Existing<br/>Replay Files"]
    
    CHECK_REPLAYS --> REPLAY_EXISTS{"Replays Exist?"}
    REPLAY_EXISTS -->|Yes| USE_EXISTING["Use Existing Replays"]
    REPLAY_EXISTS -->|No| GENERATE_NEW["Generate New Replays<br/>generate_replay()"]
    
    USE_EXISTING --> ALGO_LOOP["Algorithm Loop"]
    GENERATE_NEW --> ALGO_LOOP
    
    ALGO_LOOP --> ALGO_TYPE{"Algorithm Type?"}
    
    ALGO_TYPE -->|RL| RL_EVAL["RL Evaluation<br/>Stable Baselines 3"]
    ALGO_TYPE -->|Heuristic| HEUR_EVAL["Heuristic Evaluation<br/>ChargeAsFastAsPossible, etc."]
    ALGO_TYPE -->|MPC| MPC_EVAL["MPC Evaluation<br/>OCMF, eMPC variants"]
    ALGO_TYPE -->|Optimal| OPT_EVAL["Optimal Evaluation<br/>Gurobi solvers"]
    
    RL_EVAL --> COLLECT_STATS["Collect Statistics"]
    HEUR_EVAL --> COLLECT_STATS
    MPC_EVAL --> COLLECT_STATS
    OPT_EVAL --> COLLECT_STATS
    
    COLLECT_STATS --> SAVE_RESULTS["Save Results<br/>CSV, LaTeX, Plots"]
```

**Sources:** [evaluator.py:40-356]()

### Performance Metrics Collection

The evaluation framework tracks comprehensive performance metrics for each algorithm:

| Metric Category | Metrics | Purpose |
|----------------|---------|---------|
| Energy | `total_energy_charged`, `total_energy_discharged` | Energy flow analysis |
| Economics | `total_profits`, `average_user_satisfaction` | Economic performance |
| Grid | `power_tracker_violation`, `tracking_error` | Grid compliance |
| Infrastructure | `total_transformer_overload` | Equipment stress |
| Battery | `battery_degradation_calendar`, `battery_degradation_cycling` | Battery health |
| System | `total_ev_served`, `execution_time` | System efficiency |

**Sources:** [evaluator.py:267-287]()

### Algorithm Integration

```mermaid
graph TB
    EVALUATOR["evaluator.py"] --> ALGO_TYPES["Algorithm Types"]
    
    ALGO_TYPES --> HEURISTICS["Heuristic Algorithms"]
    ALGO_TYPES --> MPC_ALGOS["MPC Algorithms"] 
    ALGO_TYPES --> RL_ALGOS["RL Algorithms"]
    ALGO_TYPES --> OPTIMAL_ALGOS["Optimal Algorithms"]
    
    HEURISTICS --> CAFP["ChargeAsFastAsPossible"]
    HEURISTICS --> CALP["ChargeAsLateAsPossible"]
    HEURISTICS --> RR["RoundRobin"]
    
    MPC_ALGOS --> OCMF_V2G["OCMF_V2G"]
    MPC_ALGOS --> OCMF_G2V["OCMF_G2V"]
    MPC_ALGOS --> EMPC_V2G["eMPC_V2G"]
    MPC_ALGOS --> EMPC_G2V["eMPC_G2V"]
    
    RL_ALGOS --> PPO_MODEL["PPO Model"]
    RL_ALGOS --> SAC_MODEL["SAC Model"]
    RL_ALGOS --> OTHER_RL["DDPG, TD3, A2C, etc."]
    
    OPTIMAL_ALGOS --> GUROBI_TRACKING["PowerTrackingErrorrMin"]
    OPTIMAL_ALGOS --> GUROBI_PROFIT["V2GProfitMaxOracleGB"]
```

**Sources:** [evaluator.py:115-130](), [evaluator.py:179-244]()

## Data Generation and Replay System

### Trajectory Generation

The trajectory generation system creates training and evaluation datasets using different baseline policies.

```mermaid
flowchart TD
    TRAJ_START["generate_trajectories.py"] --> SETUP["Setup Environment<br/>state_function, reward_function"]
    SETUP --> AGENT_SELECT["Select Agent Type<br/>ChargeAsFastAsPossible or RoundRobin"]
    
    AGENT_SELECT --> TRAJ_LOOP["Trajectory Generation Loop"]
    TRAJ_LOOP --> RESET_ENV["env.reset()"]
    RESET_ENV --> GET_ACTION["agent.get_action(env)"]
    GET_ACTION --> STEP_ENV["env.step(actions)"]
    STEP_ENV --> STORE_DATA["Store: observations, actions, rewards, dones"]
    
    STORE_DATA --> CHECK_DONE{"Episode Done?"}
    CHECK_DONE -->|No| GET_ACTION
    CHECK_DONE -->|Yes| SAVE_TRAJ["Save Trajectory"]
    
    SAVE_TRAJ --> MORE_TRAJ{"More Trajectories?"}
    MORE_TRAJ -->|Yes| AGENT_SELECT
    MORE_TRAJ -->|No| SAVE_FILE["Save to .pkl File"]
```

**Sources:** [ev2gym/scripts/generate_trajectories.py:1-106]()

### Replay File System

Replay files enable deterministic evaluation by storing environment states and EV arrival/departure patterns:

```mermaid
graph TD
    CREATE_REPLAY["create_eval_replays.py"] --> INIT_ENV["Initialize EV2Gym<br/>save_replay=True"]
    INIT_ENV --> RUN_SIM["Run Simulation<br/>with simple actions"]
    RUN_SIM --> GUROBI_OPT["Solve Optimal Solution<br/>PowerTrackingErrorrMin"]
    
    GUROBI_OPT --> LOAD_REPLAY["Load Replay File<br/>deterministic environment"]
    LOAD_REPLAY --> APPLY_OPT["Apply Optimal Actions<br/>simulate optimal performance"]
    APPLY_OPT --> SAVE_RESULTS["Save Replay for<br/>algorithm comparison"]
    
    EVALUATOR["evaluator.py"] --> LOAD_EXISTING["Load Existing Replays<br/>for fair comparison"]
    LOAD_EXISTING --> MULTI_ALGO["Run Multiple Algorithms<br/>on same scenarios"]
```

**Sources:** [ev2gym/scripts/create_eval_replays.py:15-106](), [evaluator.py:174-178]()

## Model Management and Persistence

### Model Saving Structure

The training system organizes saved models in a hierarchical directory structure:

```
saved_models/
├── {group_name}/
│   ├── {algorithm}_{reward}_{state}/
│   │   ├── best_model.zip
│   │   └── last_model.zip
```

Where `group_name` follows the pattern: `{num_cs}cs_{scenario}` (e.g., `10cs_V2GProfitMax`)

**Sources:** [train_stable_baselines.py:74-78](), [train_stable_baselines.py:193-194]()

### Evaluation Callback Integration

The training system uses `EvalCallback` to automatically save the best performing models during training:

- Evaluation frequency: `simulation_length * 30` timesteps
- Evaluation episodes: 50 episodes per evaluation
- Deterministic evaluation for consistent performance measurement

**Sources:** [train_stable_baselines.py:82-87]()

## Results Analysis and Visualization

### Output Generation

The evaluation framework generates multiple output formats for comprehensive analysis:

| Output Type | Format | Content |
|-------------|--------|---------|
| Raw Data | CSV | Individual run statistics |
| Statistical Summary | LaTeX table | Mean and standard deviation by algorithm |
| Visualizations | PNG plots | Power profiles, SoC trajectories, price signals |
| Environment States | Pickle | Full environment state for detailed analysis |

**Sources:** [evaluator.py:302-313]()

### Integration with External Tools

- **Wandb Integration**: Real-time training monitoring and experiment tracking
- **Tensorboard Logging**: Training metrics visualization
- **Gurobi Integration**: Optimal solution benchmarking

**Sources:** [train_stable_baselines.py:55-60](), [train_stable_baselines.py:97]()

---

# Page: Training RL Agents

# Training RL Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ev2gym/scripts/create_eval_replays.py](ev2gym/scripts/create_eval_replays.py)
- [ev2gym/scripts/generate_trajectories.py](ev2gym/scripts/generate_trajectories.py)
- [ev2gym/utilities/arg_parser.py](ev2gym/utilities/arg_parser.py)
- [train_stable_baselines.py](train_stable_baselines.py)

</details>



This document explains how to train reinforcement learning agents using EV2Gym's integration with Stable Baselines 3. It covers the training pipeline, supported algorithms, configuration options, and evaluation procedures. For information about algorithm comparison and evaluation frameworks, see [Algorithm Comparison](#4.2). For details about generating training data and replay files, see [Data Generation and Replay](#4.3).

## Training System Overview

EV2Gym provides a comprehensive training system for reinforcement learning agents that integrates with Stable Baselines 3 (SB3). The system supports multiple RL algorithms, automated evaluation, experiment tracking with Weights & Biases, and flexible configuration through YAML files.

### Training Pipeline Architecture

```mermaid
flowchart TD
    START["train_stable_baselines.py"] --> ARGS["Parse Arguments<br/>--algorithm, --config_file, --train_steps"]
    ARGS --> CONFIG["Load YAML Configuration<br/>V2GProfitMax.yaml, PublicPST.yaml"]
    CONFIG --> SCENARIO{"Select Scenario"}
    
    SCENARIO -->|V2GProfitMax| V2G_SETUP["reward_function = profit_maximization<br/>state_function = V2G_profit_max"]
    SCENARIO -->|PublicPST| PST_SETUP["reward_function = SquaredTrackingErrorReward<br/>state_function = PublicPST"]
    SCENARIO -->|V2GProfitPlusLoads| LOADS_SETUP["reward_function = ProfitMax_TrPenalty_UserIncentives<br/>state_function = V2G_profit_max_loads"]
    
    V2G_SETUP --> WANDB_INIT["Initialize Wandb Tracking<br/>group_name, run_name"]
    PST_SETUP --> WANDB_INIT
    LOADS_SETUP --> WANDB_INIT
    
    WANDB_INIT --> GYM_REG["gym.envs.register('evs-v0')<br/>EV2Gym environment"]
    GYM_REG --> ENV_CREATE["env = gym.make('evs-v0')"]
    ENV_CREATE --> MODEL_INIT["Initialize SB3 Model<br/>PPO, SAC, DDPG, etc."]
    
    MODEL_INIT --> CALLBACKS["Setup Callbacks<br/>EvalCallback, WandbCallback"]
    CALLBACKS --> TRAINING["model.learn(total_timesteps)<br/>Training Loop"]
    
    TRAINING --> SAVE_MODEL["Save Best & Last Models<br/>./saved_models/"]
    SAVE_MODEL --> EVAL["Final Evaluation<br/>100 episodes"]
    EVAL --> METRICS["Log Performance Metrics<br/>profits, satisfaction, tracking_error"]
    METRICS --> END["Finish Training"]
```

Sources: [train_stable_baselines.py:21-194]()

## Supported RL Algorithms

The training system supports a comprehensive set of RL algorithms through Stable Baselines 3 and SB3-Contrib:

| Algorithm | Type | Implementation | Key Parameters |
|-----------|------|----------------|----------------|
| PPO | On-Policy | `stable_baselines3.PPO` | MlpPolicy |
| A2C | On-Policy | `stable_baselines3.A2C` | MlpPolicy |
| DDPG | Off-Policy | `stable_baselines3.DDPG` | learning_rate=1e-3, buffer_size=1M |
| SAC | Off-Policy | `stable_baselines3.SAC` | MlpPolicy |
| TD3 | Off-Policy | `stable_baselines3.TD3` | MlpPolicy |
| TQC | Off-Policy | `sb3_contrib.TQC` | MlpPolicy |
| TRPO | On-Policy | `sb3_contrib.TRPO` | MlpPolicy |
| ARS | Evolution | `sb3_contrib.ARS` | MlpPolicy |
| RecurrentPPO | Recurrent | `sb3_contrib.RecurrentPPO` | MlpLstmPolicy |

### Algorithm Selection and Configuration

```mermaid
flowchart LR
    ALGO_ARG["--algorithm parameter"] --> ALGO_SWITCH{"Algorithm Switch"}
    
    ALGO_SWITCH -->|"ddpg"| DDPG_CONFIG["DDPG<br/>learning_rate=1e-3<br/>buffer_size=1M<br/>batch_size=100"]
    ALGO_SWITCH -->|"sac"| SAC_CONFIG["SAC<br/>MlpPolicy<br/>default params"]
    ALGO_SWITCH -->|"ppo"| PPO_CONFIG["PPO<br/>MlpPolicy<br/>default params"]
    ALGO_SWITCH -->|"td3"| TD3_CONFIG["TD3<br/>MlpPolicy<br/>default params"]
    ALGO_SWITCH -->|"rppo"| RPPO_CONFIG["RecurrentPPO<br/>MlpLstmPolicy<br/>LSTM memory"]
    
    DDPG_CONFIG --> MODEL_CREATE["model = Algorithm('MlpPolicy', env)"]
    SAC_CONFIG --> MODEL_CREATE
    PPO_CONFIG --> MODEL_CREATE
    TD3_CONFIG --> MODEL_CREATE
    RPPO_CONFIG --> MODEL_CREATE
```

Sources: [train_stable_baselines.py:89-123]()

## Training Script Usage

The main training script `train_stable_baselines.py` provides command-line interface for training RL agents:

```bash
python train_stable_baselines.py \
    --algorithm ppo \
    --device cuda:0 \
    --train_steps 20000 \
    --run_name my_experiment \
    --config_file ev2gym/example_config_files/V2GProfitMax.yaml
```

### Command Line Arguments

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--algorithm` | str | "ppo" | RL algorithm to use |
| `--device` | str | "cuda:0" | Training device |
| `--train_steps` | int | 20,000 | Total training timesteps |
| `--run_name` | str | "" | Experiment name suffix |
| `--config_file` | str | V2GProfitPlusLoads.yaml | Environment configuration |

Sources: [train_stable_baselines.py:23-35]()

## Configuration and Scenario Mapping

The training system automatically maps configuration files to appropriate reward and state functions:

### Scenario Configuration Mapping

```mermaid
flowchart TD
    CONFIG_FILE["Configuration File"] --> FILE_CHECK{"File Path Check"}
    
    FILE_CHECK -->|V2GProfitMax.yaml| V2G_SCENARIO["V2G Profit Maximization<br/>reward: profit_maximization<br/>state: V2G_profit_max<br/>group: Xcs_V2GProfitMax"]
    
    FILE_CHECK -->|PublicPST.yaml| PST_SCENARIO["Public Power Set-point Tracking<br/>reward: SquaredTrackingErrorReward<br/>state: PublicPST<br/>group: Xcs_PublicPST"]
    
    FILE_CHECK -->|V2GProfitPlusLoads.yaml| LOADS_SCENARIO["V2G with Load Management<br/>reward: ProfitMax_TrPenalty_UserIncentives<br/>state: V2G_profit_max_loads<br/>group: Xcs_V2GProfitPlusLoads"]
    
    V2G_SCENARIO --> ENV_REGISTER["gym.envs.register('evs-v0')"]
    PST_SCENARIO --> ENV_REGISTER
    LOADS_SCENARIO --> ENV_REGISTER
    
    ENV_REGISTER --> KWARGS["Environment kwargs:<br/>config_file, reward_function<br/>state_function, generate_rnd_game"]
```

Sources: [train_stable_baselines.py:39-69]()

## Training Workflow and Callbacks

### Evaluation and Model Saving

The training system implements automated evaluation and model checkpointing:

```mermaid
flowchart TB
    TRAIN_START["Training Start"] --> EVAL_SETUP["EvalCallback Setup<br/>eval_freq = simulation_length * 30<br/>n_eval_episodes = 50"]
    EVAL_SETUP --> WANDB_SETUP["WandbCallback Setup<br/>Experiment tracking"]
    
    WANDB_SETUP --> TRAIN_LOOP["Training Loop<br/>model.learn()"]
    TRAIN_LOOP --> EVAL_TRIGGER{"Evaluation<br/>Frequency Reached?"}
    
    EVAL_TRIGGER -->|No| CONTINUE_TRAIN["Continue Training"]
    CONTINUE_TRAIN --> TRAIN_LOOP
    
    EVAL_TRIGGER -->|Yes| EVAL_EPISODES["Run 50 Evaluation Episodes<br/>deterministic=True"]
    EVAL_EPISODES --> BEST_CHECK{"Best Model<br/>Performance?"}
    
    BEST_CHECK -->|Yes| SAVE_BEST["Save Best Model<br/>best_model.zip"]
    BEST_CHECK -->|No| CONTINUE_EVAL["Continue Evaluation"]
    SAVE_BEST --> CONTINUE_EVAL
    
    CONTINUE_EVAL --> TRAIN_COMPLETE{"Training<br/>Complete?"}
    TRAIN_COMPLETE -->|No| TRAIN_LOOP
    TRAIN_COMPLETE -->|Yes| SAVE_LAST["Save Last Model<br/>last_model.zip"]
```

Sources: [train_stable_baselines.py:82-134]()

### Directory Structure and Model Storage

The training system organizes outputs in a structured directory hierarchy:

```
./saved_models/
├── {group_name}/
│   └── {run_name}/
│       ├── best_model.zip
│       └── last_model.zip
./eval_logs/
└── {group_name}_{run_name}/
./logs/
└── tensorboard_logs/
```

Sources: [train_stable_baselines.py:73-81]()

## Experiment Tracking and Monitoring

### Weights & Biases Integration

The training system includes comprehensive experiment tracking:

```mermaid
flowchart LR
    WANDB_INIT["wandb.init()"] --> PROJECT_CONFIG["project: 'ev2gym'<br/>group: scenario_name<br/>name: run_name"]
    PROJECT_CONFIG --> WANDB_CALLBACK["WandbCallback<br/>Log training metrics"]
    WANDB_CALLBACK --> FINAL_EVAL["Final Evaluation<br/>100 episodes"]
    
    FINAL_EVAL --> METRICS_LOG["Log Test Metrics:<br/>total_profits, user_satisfaction<br/>tracking_error, transformer_overload"]
    METRICS_LOG --> WANDB_FINISH["run.finish()"]
```

### Logged Performance Metrics

The system logs comprehensive performance metrics during final evaluation:

| Metric | Description | Source |
|--------|-------------|---------|
| `total_ev_served` | Number of EVs successfully served | Episode info |
| `total_profits` | Total system profits | Episode info |
| `total_energy_charged` | Total energy charged to EVs | Episode info |
| `total_energy_discharged` | Total energy discharged from EVs | Episode info |
| `average_user_satisfaction` | Average user satisfaction score | Episode info |
| `power_tracker_violation` | Power tracking constraint violations | Episode info |
| `tracking_error` | Power set-point tracking error | Episode info |
| `total_transformer_overload` | Transformer capacity violations | Episode info |

Sources: [train_stable_baselines.py:177-191]()

## Environment Registration and Integration

The training system registers EV2Gym as a Gymnasium environment for seamless SB3 integration:

```python
gym.envs.register(
    id='evs-v0', 
    entry_point='ev2gym.models.ev2gym_env:EV2Gym',
    kwargs={
        'config_file': config_file,
        'verbose': False,
        'save_plots': False,
        'generate_rnd_game': True,
        'reward_function': reward_function,
        'state_function': state_function,
    }
)
```

This registration enables standard Gymnasium API usage with `gym.make('evs-v0')` while maintaining EV2Gym's specific configuration requirements.

Sources: [train_stable_baselines.py:62-71]()

---

# Page: Algorithm Comparison

# Algorithm Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ev2gym/example_config_files/BusinessPST.yaml](ev2gym/example_config_files/BusinessPST.yaml)
- [ev2gym/example_config_files/PublicPST.yaml](ev2gym/example_config_files/PublicPST.yaml)
- [ev2gym/example_config_files/V2GProfitMax.yaml](ev2gym/example_config_files/V2GProfitMax.yaml)
- [ev2gym/example_config_files/V2GProfitPlusLoads.yaml](ev2gym/example_config_files/V2GProfitPlusLoads.yaml)
- [ev2gym/example_config_files/simplePST.yaml](ev2gym/example_config_files/simplePST.yaml)
- [ev2gym/visuals/plots.py](ev2gym/visuals/plots.py)
- [ev2gym/visuals/render.py](ev2gym/visuals/render.py)
- [evaluator.py](evaluator.py)

</details>



This page documents the evaluation framework for comparing different control algorithms within EV2Gym. The system provides a comprehensive benchmarking environment that allows researchers to evaluate heuristic baselines, model predictive control (MPC) algorithms, reinforcement learning (RL) agents, and optimal solutions on consistent scenarios. For information about training individual RL agents, see [Training RL Agents](#4.1). For details about data generation and replay systems, see [Data Generation and Replay](#4.3).

## Evaluation Framework Architecture

The algorithm comparison system is centered around the `evaluator()` function in [`evaluator.py`](evaluator.py), which orchestrates the evaluation of multiple algorithms across consistent test scenarios. The framework ensures fair comparison by using replay files that contain identical EV arrival patterns, pricing data, and environmental conditions.

```mermaid
graph TB
    subgraph "Configuration Layer"
        CONFIG["Configuration Files<br/>YAML"]
        SCENARIOS["Test Scenarios<br/>V2GProfitMax, PublicPST, etc."]
    end
    
    subgraph "Evaluation Controller"
        EVALUATOR["evaluator()<br/>Main orchestrator"]
        REPLAY_GEN["generate_replay()<br/>Scenario generation"]
        REPLAY_LOAD["Replay Loading<br/>Consistent test data"]
    end
    
    subgraph "Algorithm Categories"
        HEURISTICS["Heuristic Baselines<br/>RoundRobin, ChargeAsFastAsPossible"]
        MPC_ALGOS["MPC Algorithms<br/>eMPC_V2G, OCMF_V2G"]
        RL_ALGOS["RL Algorithms<br/>PPO, SAC, DDPG, TD3"]
        OPTIMAL["Optimal Solutions<br/>PowerTrackingErrorrMin, V2GProfitMaxOracleGB"]
    end
    
    subgraph "Results Processing"
        METRICS["Performance Metrics<br/>pandas DataFrame"]
        PLOTS["Visualization Generation<br/>plot_results_dict"]
        OUTPUTS["Output Files<br/>CSV, LaTeX, Plots"]
    end
    
    CONFIG --> EVALUATOR
    SCENARIOS --> EVALUATOR
    EVALUATOR --> REPLAY_GEN
    EVALUATOR --> REPLAY_LOAD
    
    REPLAY_LOAD --> HEURISTICS
    REPLAY_LOAD --> MPC_ALGOS
    REPLAY_LOAD --> RL_ALGOS
    REPLAY_LOAD --> OPTIMAL
    
    HEURISTICS --> METRICS
    MPC_ALGOS --> METRICS
    RL_ALGOS --> METRICS
    OPTIMAL --> METRICS
    
    METRICS --> PLOTS
    METRICS --> OUTPUTS
```

**Sources:** [evaluator.py:40-356]()

## Algorithm Integration Architecture

The evaluation framework supports four main categories of algorithms, each with different integration patterns. The system abstracts these differences through a common evaluation interface while handling algorithm-specific initialization and execution requirements.

```mermaid
graph TB
    subgraph "EV2Gym Environment Interface"
        ENV_API["ev2gym_env.EV2Gym<br/>Core simulation environment"]
        GYM_API["gymnasium.make('evs-v0')<br/>RL-compatible wrapper"]
        STATE_FUNC["State Functions<br/>V2G_profit_max, PublicPST"]
        REWARD_FUNC["Reward Functions<br/>profit_maximization, SquaredTrackingErrorReward"]
    end
    
    subgraph "Algorithm Types"
        subgraph "Heuristic Algorithms"
            RR["RoundRobin"]
            CAFP["ChargeAsFastAsPossible"]
            CALP["ChargeAsLateAsPossible"]
        end
        
        subgraph "MPC Algorithms"
            EMPC_V2G["eMPC_V2G"]
            EMPC_G2V["eMPC_G2V"]
            OCMF_V2G["OCMF_V2G"]
            OCMF_G2V["OCMF_G2V"]
        end
        
        subgraph "RL Algorithms"
            PPO_ALG["PPO"]
            SAC_ALG["SAC"]
            DDPG_ALG["DDPG"]
            TD3_ALG["TD3"]
            TQC_ALG["TQC"]
        end
        
        subgraph "Optimal Solutions"
            GUROBI_TRACK["PowerTrackingErrorrMin"]
            GUROBI_PROFIT["V2GProfitMaxOracleGB"]
            ORACLE["V2GProfitMaxOracle"]
        end
    end
    
    ENV_API --> STATE_FUNC
    ENV_API --> REWARD_FUNC
    
    Heuristic Algorithms --> ENV_API
    MPC Algorithms --> ENV_API
    Optimal Solutions --> ENV_API
    
    GYM_API --> STATE_FUNC
    GYM_API --> REWARD_FUNC
    RL Algorithms --> GYM_API
```

**Sources:** [evaluator.py:114-149](), [evaluator.py:179-210](), [evaluator.py:215-244]()

## Evaluation Process Workflow

The evaluation process follows a systematic workflow that ensures consistent and reproducible algorithm comparisons. The system handles different algorithm types through specialized execution paths while maintaining unified results collection.

```mermaid
flowchart TD
    START([Start Evaluation]) --> LOAD_CONFIG["Load Configuration<br/>args.config_file"]
    LOAD_CONFIG --> SET_FUNCTIONS["Set State/Reward Functions<br/>Based on scenario"]
    SET_FUNCTIONS --> CHECK_REPLAY{"Replay Files<br/>Exist?"}
    
    CHECK_REPLAY -->|No| GEN_REPLAY["generate_replay()<br/>Create test scenarios"]
    CHECK_REPLAY -->|Yes| LOAD_REPLAY["Load Existing Replays<br/>eval_replay_files"]
    GEN_REPLAY --> LOAD_REPLAY
    
    LOAD_REPLAY --> ALGO_LOOP["For Each Algorithm<br/>algorithms list"]
    ALGO_LOOP --> TEST_LOOP["For Each Test Cycle<br/>n_test_cycles"]
    
    TEST_LOOP --> ALGO_TYPE{"Algorithm Type?"}
    
    ALGO_TYPE -->|RL| SETUP_RL["Setup Gymnasium Environment<br/>gym.make('evs-v0')"]
    ALGO_TYPE -->|Other| SETUP_ENV["Setup EV2Gym Environment<br/>ev2gym_env.EV2Gym"]
    
    SETUP_RL --> LOAD_MODEL["Load Trained Model<br/>algorithm.load()"]
    SETUP_ENV --> INIT_ALGO["Initialize Algorithm<br/>algorithm(env=env)"]
    
    LOAD_MODEL --> SIM_LOOP["Simulation Loop<br/>simulation_length steps"]
    INIT_ALGO --> SIM_LOOP
    
    SIM_LOOP --> GET_ACTION["Get Action<br/>model.predict() or model.get_action()"]
    GET_ACTION --> STEP_ENV["env.step(actions)<br/>Execute action"]
    STEP_ENV --> COLLECT_STATS["Collect Statistics<br/>rewards, metrics"]
    COLLECT_STATS --> CHECK_DONE{"Done?"}
    
    CHECK_DONE -->|No| GET_ACTION
    CHECK_DONE -->|Yes| SAVE_RESULTS["Save Results<br/>pandas DataFrame"]
    
    SAVE_RESULTS --> CHECK_MORE_TESTS{"More Test<br/>Cycles?"}
    CHECK_MORE_TESTS -->|Yes| TEST_LOOP
    CHECK_MORE_TESTS -->|No| CHECK_MORE_ALGOS{"More<br/>Algorithms?"}
    
    CHECK_MORE_ALGOS -->|Yes| ALGO_LOOP
    CHECK_MORE_ALGOS -->|No| PROCESS_RESULTS["Process Results<br/>Group by algorithm"]
    
    PROCESS_RESULTS --> GENERATE_OUTPUTS["Generate Outputs<br/>CSV, LaTeX, Plots"]
    GENERATE_OUTPUTS --> END([End])
```

**Sources:** [evaluator.py:40-320](), [evaluator.py:93-111](), [evaluator.py:166-299]()

## Performance Metrics Collection

The evaluation framework collects comprehensive performance metrics for each algorithm run. These metrics are stored in a pandas DataFrame and aggregated across multiple test cycles to provide statistical analysis of algorithm performance.

### Core Metrics

| Metric Category | Metrics | Description |
|-----------------|---------|-------------|
| **Energy Management** | `total_energy_charged`, `total_energy_discharged` | Energy throughput metrics |
| **Economic Performance** | `total_profits` | Economic efficiency of charging decisions |
| **User Satisfaction** | `average_user_satisfaction`, `energy_user_satisfaction` | EV user experience metrics |
| **Grid Compliance** | `power_tracker_violation`, `tracking_error`, `energy_tracking_error` | Power setpoint adherence |
| **Infrastructure Stress** | `total_transformer_overload` | Grid infrastructure impact |
| **Battery Health** | `battery_degradation`, `battery_degradation_calendar`, `battery_degradation_cycling` | Battery wear metrics |
| **Operational Efficiency** | `total_ev_served`, `total_reward`, `time` | Algorithm performance indicators |

### Results Structure

The results collection process generates multiple output formats:

```mermaid
graph LR
    subgraph "Raw Results"
        INDIVIDUAL["Individual Run Results<br/>results_i DataFrame"]
        AGGREGATED["Aggregated Results<br/>results DataFrame"]
    end
    
    subgraph "Statistical Analysis"
        GROUPED["Grouped Results<br/>results_grouped"]
        STATS["Mean & Std Deviation<br/>By algorithm"]
    end
    
    subgraph "Output Formats"
        CSV["data.csv<br/>Raw results"]
        LATEX["results_grouped.txt<br/>LaTeX table"]
        PICKLE["plot_results_dict.pkl<br/>Environment states"]
    end
    
    INDIVIDUAL --> AGGREGATED
    AGGREGATED --> GROUPED
    GROUPED --> STATS
    
    AGGREGATED --> CSV
    STATS --> LATEX
    AGGREGATED --> PICKLE
```

**Sources:** [evaluator.py:267-313](), [evaluator.py:305-318]()

## Configuration and Scenario Support

The evaluation framework supports multiple predefined scenarios, each with specific state and reward function configurations. The system automatically selects appropriate functions based on the configuration file used.

### Supported Scenarios

| Configuration File | State Function | Reward Function | Description |
|-------------------|----------------|-----------------|-------------|
| `V2GProfitMax.yaml` | `V2G_profit_max` | `profit_maximization` | Vehicle-to-grid profit optimization |
| `PublicPST.yaml` | `PublicPST` | `SquaredTrackingErrorReward` | Public charging power setpoint tracking |
| `V2G_MPC.yaml` | `V2G_profit_max` | `profit_maximization` | V2G MPC comparison scenario |
| `V2GProfitPlusLoads.yaml` | `V2G_profit_max_loads` | `ProfitMax_TrPenalty_UserIncentives` | V2G with load considerations |

### Algorithm Configuration

Algorithms are configured through the `algorithms` list in the evaluator, supporting both class-based and string-based specifications for parameterized algorithms:

```python
# Example algorithm configurations from evaluator.py
algorithms = [
    ChargeAsFastAsPossible,      # Heuristic baseline
    RoundRobin,                  # Heuristic baseline
    'OCMF_V2G_30',              # MPC with 30-step horizon
    'eMPC_V2G_10',              # MPC with 10-step horizon
    PPO,                        # RL algorithm
    V2GProfitMaxOracleGB        # Optimal solution
]
```

**Sources:** [evaluator.py:74-91](), [evaluator.py:114-149](), [evaluator.py:216-234]()

## Visualization and Results Analysis

The evaluation framework integrates with the visualization system to generate comprehensive plots for algorithm comparison. The `plot_results_dict` stores environment states from each algorithm run, enabling detailed analysis and visualization generation.

### Visualization Pipeline

```mermaid
graph TB
    subgraph "Results Storage"
        ENV_STATES["plot_results_dict<br/>Environment states by algorithm"]
        METRICS_CSV["data.csv<br/>Performance metrics"]
    end
    
    subgraph "Visualization Functions"
        TOTAL_POWER["plot_total_power()<br/>Aggregated power comparison"]
        EV_SOC["plot_comparable_EV_SoC()<br/>Battery state comparison"]
        POWER_SETPOINT["plot_actual_power_vs_setpoint()<br/>Tracking performance"]
        V2G_POWER["plot_total_power_V2G()<br/>Bidirectional power flows"]
        PRICES["plot_prices()<br/>Price signal analysis"]
    end
    
    subgraph "Output Files"
        PNG_FILES["PNG Plot Files<br/>Algorithm comparisons"]
        LATEX_TABLE["LaTeX Results Table<br/>Statistical summary"]
    end
    
    ENV_STATES --> TOTAL_POWER
    ENV_STATES --> EV_SOC
    ENV_STATES --> POWER_SETPOINT
    ENV_STATES --> V2G_POWER
    ENV_STATES --> PRICES
    
    METRICS_CSV --> LATEX_TABLE
    
    Visualization Functions --> PNG_FILES
```

**Sources:** [evaluator.py:301-353](), [evaluator.py:33-35]()

The evaluation framework provides a robust foundation for algorithm comparison in EV2Gym, ensuring reproducible and comprehensive benchmarking across different control strategies. The system's modular design allows for easy addition of new algorithms while maintaining consistent evaluation procedures and result formats.

---

# Page: Data Generation and Replay

# Data Generation and Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ev2gym/data/Netherlands_day-ahead-2015-2024.csv](ev2gym/data/Netherlands_day-ahead-2015-2024.csv)
- [ev2gym/models/ev.py](ev2gym/models/ev.py)
- [ev2gym/models/ev2gym_env.py](ev2gym/models/ev2gym_env.py)
- [ev2gym/models/ev_charger.py](ev2gym/models/ev_charger.py)
- [ev2gym/models/replay.py](ev2gym/models/replay.py)
- [ev2gym/models/transformer.py](ev2gym/models/transformer.py)
- [ev2gym/scripts/create_eval_replays.py](ev2gym/scripts/create_eval_replays.py)
- [ev2gym/scripts/generate_trajectories.py](ev2gym/scripts/generate_trajectories.py)
- [ev2gym/utilities/loaders.py](ev2gym/utilities/loaders.py)
- [example.py](example.py)
- [train_stable_baselines.py](train_stable_baselines.py)

</details>



This document covers EV2Gym's data generation and replay capabilities, which enable reproducible simulation execution, trajectory collection for machine learning, and comprehensive performance evaluation. The replay system captures complete simulation state to support algorithm benchmarking and research reproducibility.

For information about training RL agents using collected trajectories, see [Training RL Agents](#4.1). For algorithm comparison and evaluation frameworks, see [Algorithm Comparison](#4.2).

## Replay System Architecture

The replay system centers around the `EvCityReplay` class, which captures comprehensive simulation state and enables deterministic simulation reproduction. When replay functionality is enabled, the environment automatically saves all relevant data upon simulation completion.

```mermaid
graph TB
    subgraph "Simulation Execution"
        ENV["EV2Gym Environment"]
        STEP["env.step()"]
        TERM["Simulation Termination"]
    end
    
    subgraph "Replay Data Capture"
        REPLAY_CLASS["EvCityReplay"]
        SAVE_METHOD["_save_sim_replay()"]
        PICKLE_FILE["replay_*.pkl"]
    end
    
    subgraph "Simulation Components"
        EVS["Electric Vehicles"]
        CS["Charging Stations"] 
        TR["Transformers"]
        PRICES["Electricity Prices"]
        SETPOINTS["Power Setpoints"]
    end
    
    ENV --> STEP
    STEP --> TERM
    TERM --> SAVE_METHOD
    SAVE_METHOD --> REPLAY_CLASS
    REPLAY_CLASS --> PICKLE_FILE
    
    EVS --> REPLAY_CLASS
    CS --> REPLAY_CLASS
    TR --> REPLAY_CLASS
    PRICES --> REPLAY_CLASS
    SETPOINTS --> REPLAY_CLASS
    
    PICKLE_FILE --> ENV
```

**Replay System Data Flow**

The `EvCityReplay` class serializes complete simulation state including EV arrival/departure patterns, charging station configurations, transformer parameters, and pricing data. This enables exact reproduction of simulation scenarios for algorithm comparison.

Sources: [ev2gym/models/replay.py:10-194](), [ev2gym/models/ev2gym_env.py:575-582]()

## Data Generation Workflows

EV2Gym supports multiple data generation workflows for different research and development needs. The system can operate in three primary modes: live simulation with optional replay saving, replay-based deterministic execution, and trajectory collection for offline learning.

```mermaid
graph LR
    subgraph "Generation Modes"
        LIVE["Live Simulation"]
        REPLAY_LOAD["Replay Loading"]
        TRAJ_GEN["Trajectory Generation"]
    end
    
    subgraph "Configuration"
        CONFIG["YAML Config"]
        REPLAY_PATH["load_from_replay_path"]
        SAVE_REPLAY["save_replay"]
    end
    
    subgraph "Output Artifacts"
        PKL_FILES["*.pkl Replay Files"]
        TRAJ_DATA["Trajectory Datasets"]
        PLOTS["Visualization Plots"]
        STATS["Performance Statistics"]
    end
    
    CONFIG --> LIVE
    CONFIG --> REPLAY_LOAD
    CONFIG --> TRAJ_GEN
    
    REPLAY_PATH --> REPLAY_LOAD
    SAVE_REPLAY --> LIVE
    
    LIVE --> PKL_FILES
    LIVE --> PLOTS
    LIVE --> STATS
    
    REPLAY_LOAD --> PLOTS
    REPLAY_LOAD --> STATS
    
    TRAJ_GEN --> TRAJ_DATA
    TRAJ_GEN --> PKL_FILES
```

**Data Generation Pipeline Configuration**

The environment initialization parameters control data generation behavior. Setting `save_replay=True` enables automatic replay file creation, while `load_from_replay_path` enables deterministic replay execution.

Sources: [ev2gym/models/ev2gym_env.py:31-49](), [ev2gym/scripts/generate_trajectories.py:26-29]()

## Trajectory Collection System

The trajectory generation system creates datasets for training and evaluating machine learning algorithms. The `generate_trajectories.py` script orchestrates multiple simulation runs with different control policies to create diverse training data.

```mermaid
graph TD
    subgraph "Trajectory Generation Process"
        SCRIPT["generate_trajectories.py"]
        ENV_RESET["env.reset()"]
        AGENT_POLICY["Control Agent"]
        ENV_STEP["env.step(actions)"]
        DATA_COLLECT["Data Collection"]
    end
    
    subgraph "Control Policies"
        CAFP["ChargeAsFastAsPossible"]
        RR["RoundRobin"]
        RANDOM["RandomAgent"]
        OPTIMAL["Optimal Solutions"]
    end
    
    subgraph "Trajectory Data Structure"
        OBS["observations[]"]
        ACTS["actions[]"]
        REWS["rewards[]"]
        DONES["dones[]"]
    end
    
    subgraph "Output Files"
        TRAJ_PKL["trajectories/*.pkl"]
        NAMING["problem_policy_params.pkl"]
    end
    
    SCRIPT --> ENV_RESET
    ENV_RESET --> AGENT_POLICY
    AGENT_POLICY --> ENV_STEP
    ENV_STEP --> DATA_COLLECT
    
    CAFP --> AGENT_POLICY
    RR --> AGENT_POLICY
    RANDOM --> AGENT_POLICY
    OPTIMAL --> AGENT_POLICY
    
    DATA_COLLECT --> OBS
    DATA_COLLECT --> ACTS
    DATA_COLLECT --> REWS
    DATA_COLLECT --> DONES
    
    OBS --> TRAJ_PKL
    ACTS --> TRAJ_PKL
    REWS --> TRAJ_PKL
    DONES --> TRAJ_PKL
    
    TRAJ_PKL --> NAMING
```

**Trajectory Collection Architecture**

Each trajectory contains state observations, actions, rewards, and termination flags collected during simulation execution. The system supports mixed-policy data collection, alternating between different control strategies to create diverse datasets.

Sources: [ev2gym/scripts/generate_trajectories.py:52-106](), [ev2gym/scripts/generate_trajectories.py:43-44]()

## Evaluation Replay Creation

The evaluation replay system creates standardized benchmarks using optimal control solutions. The `create_eval_replays.py` script generates replay files with optimal actions computed using mathematical optimization, providing performance baselines for algorithm comparison.

```mermaid
graph TB
    subgraph "Optimal Replay Generation"
        EVAL_SCRIPT["create_eval_replays.py"]
        UNSTIRRED["Unstirred Simulation"]
        MATH_MODEL["PowerTrackingErrorrMin"]
        OPT_ACTIONS["Optimal Actions"]
        OPT_REPLAY["Optimal Replay"]
    end
    
    subgraph "Simulation Stages"
        STAGE1["Initial Simulation<br/>eval_mode='unstirred'"]
        STAGE2["Optimization Solve<br/>Gurobi Mathematical Model"]
        STAGE3["Replay Execution<br/>eval_mode='optimal'"]
    end
    
    subgraph "Data Products"
        REPLAY_FILES["replay/*.pkl"]
        OPT_TRAJECTORIES["Optimal Trajectories"]
        BENCHMARKS["Performance Benchmarks"]
    end
    
    EVAL_SCRIPT --> STAGE1
    STAGE1 --> UNSTIRRED
    UNSTIRRED --> STAGE2
    STAGE2 --> MATH_MODEL
    MATH_MODEL --> OPT_ACTIONS
    OPT_ACTIONS --> STAGE3
    STAGE3 --> OPT_REPLAY
    
    OPT_REPLAY --> REPLAY_FILES
    OPT_REPLAY --> OPT_TRAJECTORIES
    OPT_REPLAY --> BENCHMARKS
```

**Optimal Replay Generation Process**

The evaluation replay creation follows a three-stage process: initial simulation to capture scenario parameters, mathematical optimization to compute optimal actions, and replay execution with optimal control to establish performance benchmarks.

Sources: [ev2gym/scripts/create_eval_replays.py:15-106](), [ev2gym/scripts/create_eval_replays.py:52-54]()

## Replay Data Structure

The `EvCityReplay` class captures comprehensive simulation state in a structured format that enables exact simulation reproduction and detailed analysis. The replay data includes physical system parameters, temporal sequences, and optimization constraints.

| Data Category | Components | Purpose |
|---------------|------------|---------|
| **Simulation Metadata** | `sim_name`, `sim_date`, `timescale`, `scenario` | Simulation identification and timing |
| **Physical Infrastructure** | `transformers`, `charging_stations`, `n_cs`, `n_transformers` | System topology and constraints |
| **EV Data** | `EVs`, `ev_max_energy`, `ev_arrival`, `t_dep`, `u` | Vehicle parameters and schedules |
| **Economic Data** | `charge_prices`, `discharge_prices`, `power_setpoints` | Market conditions and targets |
| **Optimization Arrays** | `tra_max_amps`, `port_max_charge_current`, `voltages` | Mathematical model parameters |

The replay system creates multi-dimensional arrays optimized for mathematical optimization solvers. For example, the `u` array has dimensions `[max_n_ports, n_cs, sim_length]` indicating port occupancy over time.

Sources: [ev2gym/models/replay.py:22-194](), [ev2gym/models/replay.py:111-187]()

## File Management and Storage

The replay system uses structured file naming and directory organization to support large-scale experiments and data management. Replay files are automatically saved in designated directories with descriptive naming conventions.

```mermaid
graph LR
    subgraph "File Structure"
        ROOT["./"]
        REPLAY_DIR["replay/"]
        TRAJ_DIR["trajectories/"]
        RESULTS_DIR["results/"]
    end
    
    subgraph "Replay Files"
        REPLAY_PKL["replay_sim_YYYY_MM_DD_HHMMSS.pkl"]
        GROUP_DIR["groupname/"]
        GROUPED_PKL["replay_sim_name.pkl"]
    end
    
    subgraph "Trajectory Files"
        TRAJ_PKL["problem_policy_ncs_ntr_steps_timescale_ntrajs.pkl"]
        OPT_TRAJ["optimal_ncs_ntr_steps_timescale_ntrajs.pkl"]
    end
    
    ROOT --> REPLAY_DIR
    ROOT --> TRAJ_DIR
    ROOT --> RESULTS_DIR
    
    REPLAY_DIR --> REPLAY_PKL
    REPLAY_DIR --> GROUP_DIR
    GROUP_DIR --> GROUPED_PKL
    
    TRAJ_DIR --> TRAJ_PKL
    TRAJ_DIR --> OPT_TRAJ
```

**File Organization Schema**

Replay files use timestamp-based naming for uniqueness, while trajectory files encode simulation parameters in filenames for easy identification. The system creates organized directory structures to support batch processing and experiment management.

Sources: [ev2gym/models/replay.py:24](), [ev2gym/scripts/generate_trajectories.py:45-46](), [ev2gym/scripts/create_eval_replays.py:125-127]()

## Integration with Evaluation Framework

The replay system integrates seamlessly with EV2Gym's evaluation framework, enabling deterministic algorithm comparison and performance benchmarking. Replay files can be loaded into fresh environment instances to execute identical scenarios with different control algorithms.

```python
# Load replay file for deterministic evaluation
env = EV2Gym(config_file="config.yaml", 
             load_from_replay_path="replay/benchmark.pkl",
             save_plots=True)

# Execute with different algorithms using identical scenario
state, _ = env.reset()
for t in range(env.simulation_length):
    actions = algorithm.get_action(env)
    state, reward, done, _, stats = env.step(actions)
```

The replay loading mechanism ensures that EV arrival patterns, electricity prices, transformer loading, and all stochastic elements remain identical across algorithm comparisons, enabling rigorous performance evaluation.

Sources: [ev2gym/models/ev2gym_env.py:95-109](), [example.py:29-41]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [ev2gym/data/Netherlands_day-ahead-2015-2024.csv](ev2gym/data/Netherlands_day-ahead-2015-2024.csv)
- [ev2gym/models/ev.py](ev2gym/models/ev.py)
- [ev2gym/models/ev2gym_env.py](ev2gym/models/ev2gym_env.py)
- [ev2gym/models/ev_charger.py](ev2gym/models/ev_charger.py)
- [ev2gym/models/replay.py](ev2gym/models/replay.py)
- [ev2gym/models/transformer.py](ev2gym/models/transformer.py)
- [ev2gym/utilities/loaders.py](ev2gym/utilities/loaders.py)
- [example.py](example.py)

</details>



This page provides practical examples demonstrating how to use EV2Gym for electric vehicle smart charging simulations. It covers basic usage patterns, configuration scenarios, algorithm selection, and advanced features like replay functionality and algorithm comparison.

For information about specific algorithm implementations, see [Control Algorithms](#3). For details about training reinforcement learning agents, see [Training RL Agents](#4.1). For system configuration options, see [Configuration System](#2.3).

## Overview

EV2Gym supports multiple usage patterns ranging from simple single-algorithm simulations to complex multi-algorithm evaluations. The system is designed around the `EV2Gym` environment class which orchestrates simulations using various control algorithms and configuration scenarios.

## Basic Simulation Workflow

The following diagram illustrates the typical workflow for running a simulation in EV2Gym:

```mermaid
flowchart TD
    CONFIG["Load Configuration File<br/>(YAML)"]
    ENV_INIT["Initialize EV2Gym Environment"]
    AGENT_SELECT["Select Control Algorithm"]
    ENV_RESET["env.reset()"]
    SIMULATION_LOOP["Simulation Loop"]
    GET_ACTION["agent.get_action(env)"]
    ENV_STEP["env.step(actions)"]
    CHECK_DONE["Check if done"]
    SAVE_RESULTS["Save Results & Plots"]
    
    CONFIG --> ENV_INIT
    ENV_INIT --> AGENT_SELECT
    AGENT_SELECT --> ENV_RESET
    ENV_RESET --> SIMULATION_LOOP
    SIMULATION_LOOP --> GET_ACTION
    GET_ACTION --> ENV_STEP
    ENV_STEP --> CHECK_DONE
    CHECK_DONE -->|No| GET_ACTION
    CHECK_DONE -->|Yes| SAVE_RESULTS
    
    style CONFIG fill:#e1f5fe
    style ENV_INIT fill:#f3e5f5
    style SIMULATION_LOOP fill:#e8f5e8
    style SAVE_RESULTS fill:#fce4ec
```

Sources: [example.py:22-108](), [ev2gym/models/ev2gym_env.py:29-659]()

## Simple Simulation Example

The most basic usage pattern involves initializing an environment with a configuration file and running a simulation with a selected algorithm:

```python
from ev2gym.models.ev2gym_env import EV2Gym
from ev2gym.baselines.heuristics import ChargeAsFastAsPossible

# Initialize environment with configuration
config_file = "ev2gym/example_config_files/PublicPST.yaml"
env = EV2Gym(config_file=config_file, save_plots=True)

# Reset environment and select agent
state, _ = env.reset()
agent = ChargeAsFastAsPossible()

# Run simulation
for t in range(env.simulation_length):
    actions = agent.get_action(env)
    new_state, reward, done, truncated, stats = env.step(actions)
    if done:
        break
```

Sources: [example.py:32-71](), [ev2gym/models/ev2gym_env.py:31-49]()

## Algorithm Integration Pattern

The following diagram shows how different types of algorithms integrate with the EV2Gym environment:

```mermaid
graph TB
    subgraph "EV2Gym Environment"
        ENV["EV2Gym"]
        GET_ACTION["get_action(env)"]
        STEP["step(actions)"]
        STATE["state, reward, done, stats"]
    end
    
    subgraph "Heuristic Algorithms"
        RR["RoundRobin"]
        CAFP["ChargeAsFastAsPossible"]
        CALP["ChargeAsLateAsPossible"]
        RAND["RandomAgent"]
    end
    
    subgraph "MPC Algorithms"
        EMPC_V2G["eMPC_V2G_v2"]
        EMPC_G2V["eMPC_G2V_v2"]
        OCMF_V2G["OCMF_V2G"]
        OCMF_G2V["OCMF_G2V"]
    end
    
    subgraph "Optimal Solutions"
        PROFIT_MAX["V2GProfitMaxOracle"]
        TRACKING["PowerTrackingErrorrMin"]
        GUROBI_PROFIT["V2GProfitMaxOracleGB"]
    end
    
    subgraph "RL Algorithms"
        PPO["PPO (SB3)"]
        SAC["SAC (SB3)"]
        DDPG["DDPG (SB3)"]
        WRAPPERS["Action/Observation Wrappers"]
    end
    
    Heuristic Algorithms --> GET_ACTION
    MPC Algorithms --> GET_ACTION
    Optimal Solutions --> GET_ACTION
    RL Algorithms --> WRAPPERS
    WRAPPERS --> GET_ACTION
    
    GET_ACTION --> ENV
    ENV --> STEP
    STEP --> STATE
    STATE -.-> GET_ACTION
```

Sources: [example.py:7-16](), [example.py:47-58]()

## Configuration Scenarios

EV2Gym supports multiple predefined scenarios through YAML configuration files. Each scenario represents different charging use cases:

| Scenario | Configuration File | Description |
|----------|-------------------|-------------|
| Public Charging | `PublicPST.yaml` | Public charging stations with power setpoint tracking |
| Business Charging | `BusinessPST.yaml` | Workplace/business charging scenarios |
| V2G with Loads | `V2GProfitPlusLoads.yaml` | Vehicle-to-grid with profit maximization and load management |

### Scenario Selection Example

```python
# Different scenario configurations
scenarios = {
    'public': "ev2gym/example_config_files/PublicPST.yaml",
    'business': "ev2gym/example_config_files/BusinessPST.yaml", 
    'v2g_profit': "ev2gym/example_config_files/V2GProfitPlusLoads.yaml"
}

# Initialize environment for specific scenario
env = EV2Gym(
    config_file=scenarios['public'],
    save_replay=True,
    save_plots=True,
    verbose=False
)
```

Sources: [example.py:32-35]()

## Algorithm Comparison Example

The system supports comparing multiple algorithms by running them sequentially on the same scenario:

```python
algorithms = [
    ('Heuristic', ChargeAsFastAsPossible()),
    ('MPC', eMPC_V2G_v2(env, control_horizon=10)),
    ('Optimal', V2GProfitMaxOracle(env, verbose=True)),
    ('Random', RandomAgent(verbose=False))
]

results = {}
for name, agent in algorithms:
    env.reset()
    total_reward = 0
    
    for t in range(env.simulation_length):
        actions = agent.get_action(env)
        _, reward, done, _, stats = env.step(actions)
        total_reward += reward
        if done:
            break
    
    results[name] = {
        'total_reward': total_reward,
        'final_stats': stats
    }
```

Sources: [example.py:47-71]()

## Replay Functionality

EV2Gym supports saving and loading simulation replays for reproducible experiments and optimal solution comparison:

### Saving Replay Data

```python
# Run initial simulation with replay saving
env = EV2Gym(
    config_file=config_file,
    save_replay=True,
    save_plots=True
)

# Simulation generates replay file
replay_path = f"replay/replay_{env.sim_name}.pkl"
```

### Loading and Using Replay Data

```python
# Load previous simulation for comparison
env = EV2Gym(
    config_file=config_file,
    load_from_replay_path=replay_path,
    save_plots=True
)

# Run optimal algorithm on same scenario
agent = PowerTrackingErrorrMin(replay_path=replay_path)
```

Sources: [example.py:29-30](), [example.py:43](), [example.py:74-104]()

## Configuration and Environment Integration

The following diagram shows how configuration files, environment components, and algorithms interact:

```mermaid
graph TD
    subgraph "Configuration Layer"
        YAML["YAML Config Files"]
        PUBLIC["PublicPST.yaml"]
        BUSINESS["BusinessPST.yaml"] 
        V2G["V2GProfitPlusLoads.yaml"]
    end
    
    subgraph "EV2Gym Environment"
        ENV_CLASS["EV2Gym.__init__()"]
        LOADERS["Data Loaders"]
        TRANSFORMERS["load_transformers()"]
        CHARGERS["load_ev_charger_profiles()"]
        EVS["load_ev_profiles()"]
        PRICES["load_electricity_prices()"]
    end
    
    subgraph "Physical Components"
        TR["Transformer Objects"]
        CS["EV_Charger Objects"]
        EV["EV Objects"]
        PRICE_DATA["Price Data Arrays"]
    end
    
    subgraph "Algorithm Interface"
        GET_ACTION["agent.get_action(env)"]
        ENV_STEP["env.step(actions)"]
        REWARD["Reward Calculation"]
        STATE["State Observation"]
    end
    
    YAML --> ENV_CLASS
    PUBLIC --> ENV_CLASS
    BUSINESS --> ENV_CLASS
    V2G --> ENV_CLASS
    
    ENV_CLASS --> LOADERS
    LOADERS --> TRANSFORMERS
    LOADERS --> CHARGERS
    LOADERS --> EVS
    LOADERS --> PRICES
    
    TRANSFORMERS --> TR
    CHARGERS --> CS
    EVS --> EV
    PRICES --> PRICE_DATA
    
    TR --> GET_ACTION
    CS --> GET_ACTION
    EV --> GET_ACTION
    PRICE_DATA --> GET_ACTION
    
    GET_ACTION --> ENV_STEP
    ENV_STEP --> REWARD
    ENV_STEP --> STATE
```

Sources: [ev2gym/models/ev2gym_env.py:56-58](), [ev2gym/utilities/loaders.py:20-449]()

## Advanced Usage Patterns

### Custom Reward and State Functions

```python
from ev2gym.rl_agent.reward import profit_maximization
from ev2gym.rl_agent.state import V2G_profit_max

env = EV2Gym(
    config_file=config_file,
    reward_function=profit_maximization,
    state_function=V2G_profit_max,
    save_plots=True
)
```

### Environment Options

```python
env = EV2Gym(
    config_file=config_file,
    seed=42,                    # Reproducible randomization
    verbose=True,               # Print simulation progress
    save_replay=True,           # Save simulation data
    save_plots=True,            # Generate visualization plots
    lightweight_plots=False,    # Full plotting detail
    eval_mode="Normal"          # Evaluation mode
)
```

### Batch Simulation Example

```python
def run_batch_simulations(config_file, algorithms, num_runs=10):
    results = {alg_name: [] for alg_name, _ in algorithms}
    
    for run in range(num_runs):
        for alg_name, agent_class in algorithms:
            env = EV2Gym(config_file=config_file, seed=run)
            env.reset()
            
            if hasattr(agent_class, '__call__'):
                agent = agent_class(env)
            else:
                agent = agent_class
            
            total_reward = 0
            for t in range(env.simulation_length):
                actions = agent.get_action(env)
                _, reward, done, _, stats = env.step(actions)
                total_reward += reward
                if done:
                    break
            
            results[alg_name].append({
                'run': run,
                'total_reward': total_reward,
                'final_stats': stats
            })
    
    return results
```

Sources: [ev2gym/models/ev2gym_env.py:36-48](), [example.py:22-108]()

## Error Handling and Debugging

Common usage patterns include proper error handling and debugging:

```python
try:
    env = EV2Gym(config_file=config_file, verbose=True)
    state, _ = env.reset()
    agent = ChargeAsFastAsPossible()
    
    for t in range(env.simulation_length):
        actions = agent.get_action(env)
        new_state, reward, done, truncated, stats = env.step(actions)
        
        if done:
            print(f"Simulation completed at step {env.current_step}")
            print(f"Final statistics: {stats}")
            break
            
except Exception as e:
    print(f"Simulation error: {e}")
    print(f"Current step: {env.current_step if 'env' in locals() else 'N/A'}")
```

Sources: [example.py:68-71](), [ev2gym/models/ev2gym_env.py:535-543]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [ev2gym/data/Netherlands_day-ahead-2015-2024.csv](ev2gym/data/Netherlands_day-ahead-2015-2024.csv)
- [ev2gym/models/ev.py](ev2gym/models/ev.py)
- [ev2gym/models/ev2gym_env.py](ev2gym/models/ev2gym_env.py)
- [ev2gym/models/ev_charger.py](ev2gym/models/ev_charger.py)
- [ev2gym/models/replay.py](ev2gym/models/replay.py)
- [ev2gym/models/transformer.py](ev2gym/models/transformer.py)
- [ev2gym/utilities/loaders.py](ev2gym/utilities/loaders.py)
- [example.py](example.py)

</details>



This page provides practical examples for running simulations with EV2Gym using different control algorithms. It covers the essential workflow for setting up and executing simulations, from basic heuristic agents to advanced reinforcement learning models.

For detailed configuration options, see [Configuration Examples](#5.2). For information about implementing custom algorithms, see [Creating Custom Algorithms](#6.1).

## Core Simulation Workflow

The basic EV2Gym simulation follows a standard gymnasium-style environment pattern with three main phases: initialization, simulation loop, and result collection.

### Basic Simulation Flow

```mermaid
flowchart TD
    START[/"Start Simulation"/] --> CONFIG["Load Configuration File<br/>(YAML)"]
    CONFIG --> ENV_INIT["Initialize EV2Gym Environment<br/>ev2gym.models.ev2gym_env.EV2Gym"]
    ENV_INIT --> AGENT_INIT["Initialize Control Agent<br/>(Heuristic/MPC/RL/Optimal)"]
    AGENT_INIT --> RESET["env.reset()"]
    
    RESET --> LOOP_START{{"Simulation Loop<br/>t < simulation_length"}}
    
    LOOP_START -->|Continue| GET_ACTION["agent.get_action(env)"]
    GET_ACTION --> ENV_STEP["env.step(actions)"]
    ENV_STEP --> UPDATE_STATE["Update Physical Models<br/>EVs, Chargers, Transformers"]
    UPDATE_STATE --> CALC_REWARD["Calculate Reward<br/>& Statistics"]
    CALC_REWARD --> CHECK_DONE{"done or<br/>truncated?"}
    
    CHECK_DONE -->|No| LOOP_START
    CHECK_DONE -->|Yes| RESULTS["Collect Results<br/>Statistics, Replay, Plots"]
    
    LOOP_START -->|Complete| RESULTS
    RESULTS --> END[/"End Simulation"/]
    
    style CONFIG fill:#f9f9f9
    style ENV_INIT fill:#e1f5fe
    style AGENT_INIT fill:#f3e5f5
    style UPDATE_STATE fill:#e8f5e8
```

**Sources:** [README.md:27-46](), [example.py:22-73](), [ev2gym/models/ev2gym_env.py:394-503]()

### Minimal Example

The simplest way to run a simulation involves three core steps:

```python
from ev2gym.models.ev2gym_env import EV2Gym
from ev2gym.baselines.heuristics import ChargeAsFastAsPossible

# 1. Initialize environment with configuration
config_file = "ev2gym/example_config_files/PublicPST.yaml"
env = EV2Gym(config_file=config_file, save_replay=True, save_plots=True)

# 2. Initialize agent and reset environment
agent = ChargeAsFastAsPossible()
state, _ = env.reset()

# 3. Run simulation loop
for t in range(env.simulation_length):
    actions = agent.get_action(env)
    new_state, reward, done, truncated, stats = env.step(actions)
    if done:
        break
```

**Sources:** [README.md:32-45](), [ev2gym/models/ev2gym_env.py:29-49]()

## Agent Types and Integration

EV2Gym supports multiple categories of control algorithms, each with different interfaces and capabilities.

### Agent Integration Architecture

```mermaid
graph TB
    subgraph "EV2Gym Environment"
        ENV["EV2Gym<br/>ev2gym_env.py"]
        STATE_FUNC["State Functions<br/>rl_agent/state.py"]
        REWARD_FUNC["Reward Functions<br/>rl_agent/reward.py"]
    end
    
    subgraph "Heuristic Agents"
        RR["RoundRobin<br/>baselines/heuristics.py"]
        CAFP["ChargeAsFastAsPossible<br/>baselines/heuristics.py"]
        CALP["ChargeAsLateAsPossible<br/>baselines/heuristics.py"]
        RAND["RandomAgent<br/>baselines/heuristics.py"]
    end
    
    subgraph "MPC Agents"
        EMPC["eMPC_V2G_v2<br/>baselines/mpc/eMPC_v2.py"]
        OCMF["OCMF_V2G<br/>baselines/mpc/ocmf_mpc.py"]
        V2G_ORACLE["V2GProfitMaxOracle<br/>baselines/mpc/V2GProfitMax.py"]
    end
    
    subgraph "Optimal Solvers"
        GUROBI_TRACK["PowerTrackingErrorrMin<br/>baselines/gurobi_models/tracking_error.py"]
        GUROBI_PROFIT["V2GProfitMaxOracleGB<br/>baselines/gurobi_models/profit_max.py"]
    end
    
    subgraph "RL Agents"
        SB3["Stable Baselines 3<br/>PPO, SAC, DDPG, etc."]
        WRAPPERS["Action Wrappers<br/>rl_agent/action_wrappers.py"]
    end
    
    ENV --> STATE_FUNC
    ENV --> REWARD_FUNC
    
    Heuristic_Agents --> ENV
    MPC_Agents --> ENV
    Optimal_Solvers --> ENV
    SB3 --> WRAPPERS
    WRAPPERS --> ENV
    
    ENV -.->|"state, reward"| RL_Agents
    ENV -.->|"state"| MPC_Agents
    ENV -.->|"state"| Heuristic_Agents
```

**Sources:** [example.py:4-16](), [ev2gym/models/ev2gym_env.py:25-27](), [README.md:47-79]()

### Heuristic Agents

Heuristic agents implement simple rule-based strategies and require minimal setup:

```python
from ev2gym.baselines.heuristics import (
    RoundRobin, ChargeAsFastAsPossible, ChargeAsLateAsPossible, 
    ChargeAsFastAsPossibleToDesiredCapacity, RandomAgent
)

# Simple charging strategies
agent = ChargeAsFastAsPossible()                    # Always charge at maximum rate
agent = ChargeAsLateAsPossible(verbose=False)       # Delay charging until necessary
agent = RoundRobin(env, verbose=False)              # Rotate charging among EVs
agent = RandomAgent(verbose=False)                  # Random actions for baseline
```

**Sources:** [example.py:14-15](), [example.py:54-58]()

### Model Predictive Control (MPC)

MPC agents use optimization over a prediction horizon and require environment context:

```python
from ev2gym.baselines.mpc.ocmf_mpc import OCMF_V2G, OCMF_G2V
from ev2gym.baselines.mpc.eMPC_v2 import eMPC_V2G_v2, eMPC_G2V_v2
from ev2gym.baselines.mpc.V2GProfitMax import V2GProfitMaxOracle

# MPC algorithms with configurable horizon
agent = OCMF_V2G(env, control_horizon=30, verbose=True)     # Bidirectional OCMF
agent = OCMF_G2V(env, control_horizon=25, verbose=True)     # Unidirectional OCMF
agent = eMPC_V2G_v2(env, control_horizon=10, verbose=False) # Enhanced MPC
agent = V2GProfitMaxOracle(env, verbose=True)               # Profit maximization
```

**Sources:** [example.py:7-8](), [example.py:47-53](), [example.py:12]()

### Optimal Solutions

Optimal solvers use mathematical programming and require replay files for reproducible scenarios:

```python
from ev2gym.baselines.gurobi_models.tracking_error import PowerTrackingErrorrMin
from ev2gym.baselines.gurobi_models.profit_max import V2GProfitMaxOracleGB

# Gurobi-based optimal solutions
replay_path = "./replay/replay_sim_2024_07_05_106720.pkl"
agent = PowerTrackingErrorrMin(replay_path=replay_path)     # Power tracking
agent = V2GProfitMaxOracleGB(replay_path=replay_path)       # Profit optimization
```

**Sources:** [example.py:5-6](), [example.py:75-78]()

## Reinforcement Learning Integration

EV2Gym integrates with Stable Baselines 3 through a gymnasium-compatible interface, requiring specific state and reward functions.

### RL Environment Setup

```mermaid
graph LR
    subgraph "RL Configuration"
        REWARD["Reward Function<br/>rl_agent/reward.py"]
        STATE["State Function<br/>rl_agent/state.py"]
        WRAPPERS["Action Wrappers<br/>rl_agent/action_wrappers.py"]
    end
    
    subgraph "Gymnasium Interface"
        GYM_ENV["gym.make('EV2Gym-v1')"]
        OBS_SPACE["observation_space"]
        ACTION_SPACE["action_space"]
    end
    
    subgraph "SB3 Algorithms"
        PPO["PPO('MlpPolicy', env)"]
        SAC["SAC('MlpPolicy', env)"]
        DDPG["DDPG('MlpPolicy', env)"]
        OTHER["TD3, A2C, TQC, etc."]
    end
    
    REWARD --> GYM_ENV
    STATE --> GYM_ENV
    WRAPPERS --> GYM_ENV
    
    GYM_ENV --> OBS_SPACE
    GYM_ENV --> ACTION_SPACE
    
    GYM_ENV --> PPO
    GYM_ENV --> SAC
    GYM_ENV --> DDPG
    GYM_ENV --> OTHER
```

**Sources:** [README.md:48-79](), [ev2gym/models/ev2gym_env.py:247-264]()

### RL Training Example

```python
import gymnasium as gym
from stable_baselines3 import PPO, SAC, DDPG
from ev2gym.rl_agent.reward import profit_maximization
from ev2gym.rl_agent.state import V2G_profit_max

# Create gymnasium environment
config_file = "ev2gym/example_config_files/V2GProfitPlusLoads.yaml"
env = gym.make('EV2Gym-v1',
               config_file=config_file,
               reward_function=profit_maximization,
               state_function=V2G_profit_max)

# Train RL agent
model = DDPG("MlpPolicy", env)
model.learn(total_timesteps=1_000_000, progress_bar=True)

# Evaluate trained agent
obs = env.reset()
for i in range(1000):
    action, _states = model.predict(obs, deterministic=True)
    obs, reward, done, info = env.step(action)
    if done:
        break
```

**Sources:** [README.md:59-79]()

## Action and Observation Spaces

Understanding the action and observation spaces is crucial for implementing custom algorithms and RL agents.

### Action Space Structure

```mermaid
graph TD
    subgraph "Action Space"
        ACTION_VEC["Action Vector<br/>Length: total_ports"]
        V2G_CHECK{"V2G Enabled?"}
        
        V2G_CHECK -->|Yes| BIDIRECT["Range: [-1, +1]<br/>+1: Max Charge<br/>-1: Max Discharge<br/>0: No Action"]
        V2G_CHECK -->|No| UNIDIRECT["Range: [0, +1]<br/>+1: Max Charge<br/>0: No Action"]
    end
    
    subgraph "Port Mapping"
        CS1["Charging Station 1<br/>Ports 0 to n1-1"]
        CS2["Charging Station 2<br/>Ports n1 to n1+n2-1"]
        CSN["Charging Station N<br/>Ports ... to total_ports-1"]
    end
    
    ACTION_VEC --> CS1
    ACTION_VEC --> CS2
    ACTION_VEC --> CSN
```

The action space is defined as a continuous vector where each element corresponds to a charging port:

- **Range**: `[-1, 1]` for V2G-enabled systems, `[0, 1]` for charge-only systems
- **Size**: Total number of ports across all charging stations
- **Semantics**: `+1` = maximum charging rate, `-1` = maximum discharging rate, `0` = no action

**Sources:** [ev2gym/models/ev2gym_env.py:247-253](), [ev2gym/models/ev_charger.py:114-232]()

### Observation Space

The observation space is determined by the selected state function and varies based on the use case:

```python
# Common state functions
from ev2gym.rl_agent.state import V2G_profit_max, PublicPST, V2G_profit_max_loads

# State function determines observation space dimensionality
env = EV2Gym(config_file=config_file, state_function=V2G_profit_max)
obs_dim = len(env._get_observation())  # Actual dimension depends on state function
```

**Sources:** [ev2gym/models/ev2gym_env.py:255-260](), [ev2gym/models/ev2gym_env.py:635-637](), [README.md:57]()

## Configuration Basics

EV2Gym uses YAML configuration files to define simulation parameters, with several example configurations provided.

### Available Configuration Files

| Configuration File | Scenario | V2G | Additional Features |
|-------------------|----------|-----|-------------------|
| `PublicPST.yaml` | Public charging | Yes | Power setpoint tracking |
| `BusinessPST.yaml` | Business/workplace | Yes | Power setpoint tracking |
| `V2GProfitPlusLoads.yaml` | Profit maximization | Yes | Inflexible loads, solar |

### Basic Configuration Usage

```python
# Select appropriate configuration for your use case
config_file = "ev2gym/example_config_files/PublicPST.yaml"        # Public charging
config_file = "ev2gym/example_config_files/BusinessPST.yaml"      # Workplace charging  
config_file = "ev2gym/example_config_files/V2GProfitPlusLoads.yaml"  # Complex scenario

# Initialize environment with configuration
env = EV2Gym(config_file=config_file, 
             save_replay=True,     # Save simulation replay
             save_plots=True,      # Generate result plots
             verbose=False)        # Control output verbosity
```

**Sources:** [example.py:32-34](), [README.md:32](), [ev2gym/models/ev2gym_env.py:31-49]()

## Common Usage Patterns

### Simulation with Result Collection

```python
# Full simulation with comprehensive result collection
env = EV2Gym(config_file=config_file,
             save_replay=True,      # Enable replay saving
             save_plots=True,       # Generate visualization plots
             lightweight_plots=False, # Full plotting detail
             verbose=True)          # Detailed progress output

state, _ = env.reset()
agent = ChargeAsFastAsPossible()

rewards = []
for t in range(env.simulation_length):
    actions = agent.get_action(env)
    new_state, reward, done, truncated, stats = env.step(actions)
    rewards.append(reward)
    
    if done:
        print(f"Simulation completed at step {env.current_step}")
        print(f"Final statistics: {stats}")
        break
```

### Replay-based Evaluation

```python
# Run initial simulation
initial_env = EV2Gym(config_file=config_file, save_replay=True)
# ... run simulation ...
replay_path = f"replay/replay_{initial_env.sim_name}.pkl"

# Load from replay for consistent comparison
eval_env = EV2Gym(config_file=config_file,
                  load_from_replay_path=replay_path,
                  save_plots=True)

# Test different agents on same scenario
agents = [ChargeAsFastAsPossible(), RoundRobin(eval_env), RandomAgent()]
for agent in agents:
    eval_env.reset()
    # ... run evaluation ...
```

**Sources:** [example.py:29-44](), [example.py:80-95](), [ev2gym/models/ev2gym_env.py:95-109]()

---

# Page: Configuration Examples

# Configuration Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ev2gym/example_config_files/BusinessPST.yaml](ev2gym/example_config_files/BusinessPST.yaml)
- [ev2gym/example_config_files/PublicPST.yaml](ev2gym/example_config_files/PublicPST.yaml)
- [ev2gym/example_config_files/V2GProfitMax.yaml](ev2gym/example_config_files/V2GProfitMax.yaml)
- [ev2gym/example_config_files/V2GProfitPlusLoads.yaml](ev2gym/example_config_files/V2GProfitPlusLoads.yaml)
- [ev2gym/example_config_files/simplePST.yaml](ev2gym/example_config_files/simplePST.yaml)
- [ev2gym/utilities/arg_parser.py](ev2gym/utilities/arg_parser.py)
- [ev2gym/visuals/plots.py](ev2gym/visuals/plots.py)
- [ev2gym/visuals/render.py](ev2gym/visuals/render.py)

</details>



This page demonstrates various configuration scenarios for EV2Gym simulations using YAML configuration files. It provides practical examples for setting up different charging scenarios, from simple public charging to complex V2G profit maximization with external loads.

For information about the basic configuration system structure and parameters, see [Configuration System](#2.3). For guidance on running simulations with these configurations, see [Basic Usage](#5.1).

## Configuration Architecture

EV2Gym uses YAML configuration files to define simulation parameters, charging network topology, and scenario-specific settings. The configuration system supports multiple pre-defined scenarios while allowing extensive customization.

```mermaid
graph TB
    subgraph "Configuration Loading"
        ARGP["arg_parser()"]
        CLI["--config_file argument"] 
        YAML["YAML Configuration File"]
    end
    
    subgraph "Configuration Categories"
        SIM["Simulation Parameters<br/>timescale, simulation_length"]
        TIME["Date and Time<br/>year, month, day, random_day"]
        SCENARIO["EV Spawn Behavior<br/>scenario, spawn_multiplier"]
        PRICES["Pricing Settings<br/>discharge_price_factor"]
        NETWORK["Charging Network<br/>v2g_enabled, number_of_*"]
        POWER["Power Setpoints<br/>power_setpoint_flexibility"]
        EXTERNAL["External Loads<br/>inflexible_loads, solar_power, demand_response"]
        EV_SPECS["EV Specifications<br/>heterogeneous_ev_specs, ev_specs_file"]
        DEFAULTS["Default Models<br/>transformer, charging_station, ev"]
    end
    
    subgraph "Environment Initialization"
        ENV["EV2Gym Environment"]
        MODELS["Physical Models<br/>Transformers, Charging Stations, EVs"]
    end
    
    CLI --> ARGP
    ARGP --> YAML
    YAML --> Configuration Categories
    Configuration Categories --> ENV
    ENV --> MODELS
```

Sources: [ev2gym/utilities/arg_parser.py:3-53](), [ev2gym/example_config_files/PublicPST.yaml:1-133]()

## Available Configuration Examples

EV2Gym provides several pre-configured scenarios that demonstrate different use cases and complexity levels:

| Configuration File | Scenario Type | V2G Enabled | Charging Stations | Key Features |
|-------------------|---------------|-------------|-------------------|--------------|
| `simplePST.yaml` | Public | No | 2 | Minimal setup for testing |
| `PublicPST.yaml` | Public | No | 25 | Large-scale public charging |
| `BusinessPST.yaml` | Workplace | No | 10 | Business charging scenario |
| `V2GProfitMax.yaml` | Workplace | Yes | 25 | V2G profit maximization |
| `V2GProfitPlusLoads.yaml` | Workplace | Yes | 25 | V2G with external loads |

Sources: [ev2gym/example_config_files/]()

## Basic Public Charging Configuration

The `PublicPST.yaml` configuration demonstrates a standard public charging scenario with power setpoint tracking:

```mermaid
graph LR
    subgraph "PublicPST Configuration"
        PUB_CONFIG["PublicPST.yaml"]
        PUB_PARAMS["scenario: public<br/>v2g_enabled: False<br/>number_of_charging_stations: 25<br/>simulation_length: 112"]
    end
    
    subgraph "Key Settings"
        NO_V2G["V2G Disabled"]
        PUBLIC["Public Scenario"]
        PST["Power Setpoint Tracking"]
        NO_EXTERNAL["No External Loads"]
    end
    
    subgraph "Result Environment"
        ENV_PUBLIC["EV2Gym Environment<br/>25 Charging Stations<br/>1 Transformer<br/>Unidirectional Charging"]
    end
    
    PUB_CONFIG --> PUB_PARAMS
    PUB_PARAMS --> Key Settings
    Key Settings --> ENV_PUBLIC
```

Key configuration parameters:
- `scenario: public` - Configures EV arrival patterns for public charging
- `v2g_enabled: False` - Disables bidirectional charging
- `spawn_multiplier: 5` - Increases EV arrival frequency 
- `power_setpoint_flexibility: 10` - Allows 10% deviation from power setpoints

Sources: [ev2gym/example_config_files/PublicPST.yaml:28-52]()

## Simple Configuration for Testing

The `simplePST.yaml` provides a minimal setup ideal for development and testing:

```yaml
# Key differences from full configurations
timescale: 15
simulation_length: 50  # Shorter simulation
scenario: public
v2g_enabled: False
number_of_charging_stations: 2  # Minimal network
number_of_transformers: 1
```

This configuration creates a lightweight simulation environment with:
- 50 simulation steps (12.5 hours at 15-minute intervals)
- Only 2 charging stations for faster execution
- All external loads disabled for simplicity

Sources: [ev2gym/example_config_files/simplePST.yaml:6-45]()

## V2G Profit Maximization Configuration

The `V2GProfitMax.yaml` configuration enables bidirectional charging for profit optimization:

```mermaid
graph TB
    subgraph "V2G Configuration Features"
        V2G_EN["v2g_enabled: True"]
        WORKPLACE["scenario: workplace"]
        LARGE_NET["25 Charging Stations"]
        V2G_SPECS["V2G-capable EV specs"]
    end
    
    subgraph "Physical Model Updates"
        BI_CHARGE["Bidirectional Charging<br/>max_discharge_current: -32A"]
        V2G_EVS["V2G-enabled EVs<br/>ev_specs_v2g_enabled2024.json"]
        HIGH_POWER["Higher Power Limits<br/>max_power: 100kW"]
    end
    
    subgraph "Algorithm Compatibility"
        V2G_ALGO["V2G-specific algorithms<br/>eMPC_V2G, V2GProfitMaxOracle"]
        RL_V2G["RL with V2G action space"]
    end
    
    V2G Configuration Features --> Physical Model Updates
    Physical Model Updates --> Algorithm Compatibility
```

Key V2G-specific settings:
- `max_discharge_current: -32` - Enables 32A discharge capability
- `ev_specs_file: ./ev2gym/data/ev_specs_v2g_enabled2024.json` - Uses V2G-capable EV models
- `min_time_of_stay: 180` - Ensures sufficient time for V2G operations

Sources: [ev2gym/example_config_files/V2GProfitMax.yaml:39-133]()

## Complex Scenario with External Loads

The `V2GProfitPlusLoads.yaml` configuration demonstrates the most complex scenario including all external load types:

```mermaid
graph TD
    subgraph "External Load Components"
        INFLEX["inflexible_loads:<br/>include: True<br/>capacity_multiplier: 0.8"]
        SOLAR["solar_power:<br/>include: True<br/>capacity_multiplier: 1.0"]
        DR["demand_response:<br/>include: True<br/>events_per_day: 1"]
    end
    
    subgraph "Load Forecasting"
        INFLEX_FORE["Inflexible Load Forecast<br/>mean: 30%, std: 5%"]
        SOLAR_FORE["Solar Forecast<br/>mean: 20%, std: 5%"]
        DR_EVENT["DR Event Notification<br/>60 minutes ahead"]
    end
    
    subgraph "Simulation Complexity"
        MULTI_OBJ["Multi-objective optimization<br/>• V2G profit<br/>• Power setpoint tracking<br/>• Load management"]
        REALISTIC["Realistic grid conditions<br/>• Renewable integration<br/>• Demand response events"]
    end
    
    External Load Components --> Load Forecasting
    Load Forecasting --> Simulation Complexity
```

External load configuration details:
- **Inflexible Loads**: Residential/office loads with 30% forecast error
- **Solar Power**: PV generation with 20% forecast uncertainty
- **Demand Response**: Daily events reducing transformer capacity by 35%

Sources: [ev2gym/example_config_files/V2GProfitPlusLoads.yaml:60-86]()

## Configuration Parameter Mapping

The following diagram shows how configuration parameters map to code entities in the EV2Gym system:

```mermaid
graph LR
    subgraph "YAML Configuration"
        YAML_TRANS["transformer:<br/>max_power: 100"]
        YAML_CS["charging_station:<br/>max_charge_current: 16"]
        YAML_EV["ev:<br/>battery_capacity: 50"]
        YAML_NET["number_of_charging_stations: 25"]
    end
    
    subgraph "Code Entities"
        TRANS_CLASS["Transformer class<br/>max_current attribute"]
        CS_CLASS["ChargingStation class<br/>max_charge_current attribute"]
        EV_CLASS["ElectricVehicle class<br/>battery_capacity attribute"]
        ENV_INIT["EV2Gym.__init__()<br/>charging network creation"]
    end
    
    YAML_TRANS --> TRANS_CLASS
    YAML_CS --> CS_CLASS  
    YAML_EV --> EV_CLASS
    YAML_NET --> ENV_INIT
```

Sources: [ev2gym/example_config_files/PublicPST.yaml:100-133]()

## Command Line Usage

Configurations are specified through the argument parser system:

```bash
# Using default PublicPST configuration
python train_agent.py --config_file ev2gym/example_config_files/PublicPST.yaml

# Using V2G configuration for profit maximization
python train_agent.py --config_file ev2gym/example_config_files/V2GProfitMax.yaml
```

The `arg_parser()` function provides the configuration file interface with `PublicPST.yaml` as the default configuration.

Sources: [ev2gym/utilities/arg_parser.py:36-39]()

## Configuration Selection Guidelines

Choose configurations based on your research or application needs:

| Use Case | Recommended Configuration | Key Benefits |
|----------|--------------------------|--------------|
| Algorithm development | `simplePST.yaml` | Fast execution, minimal complexity |
| Public charging research | `PublicPST.yaml` | Realistic public scenario, power setpoint tracking |
| Workplace charging | `BusinessPST.yaml` | Business-appropriate EV patterns |
| V2G algorithm testing | `V2GProfitMax.yaml` | Bidirectional charging capabilities |
| Grid integration studies | `V2GProfitPlusLoads.yaml` | Complete grid ecosystem modeling |

Sources: [ev2gym/example_config_files/](), [ev2gym/utilities/arg_parser.py:36-39]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tutorials/CreateYourCustomRLAlgorithm.ipynb](tutorials/CreateYourCustomRLAlgorithm.ipynb)

</details>



This document provides guidance for developers who want to extend, modify, or contribute to the EV2Gym codebase. It covers setting up a development environment, understanding the codebase architecture, and implementing custom extensions.

For specific tutorials on implementing algorithms, see [Creating Custom Algorithms](#6.1). For detailed information about extending system components, see [Extending the System](#6.2). For documentation maintenance, see [Documentation System](#6.3).

## Development Environment Setup

### Prerequisites and Dependencies

The EV2Gym development environment requires Python 3.6 or higher and several key dependencies for simulation, optimization, and machine learning functionality.

| Dependency | Version | Purpose |
|------------|---------|---------|
| `gymnasium` | 0.29.0 | RL environment interface |
| `pandas` | 2.0 | Data manipulation and analysis |
| `numpy` | 1.23 | Numerical computations |
| `matplotlib` | 3.7 | Visualization and plotting |
| `networkx` | 3.0 | Graph-based network modeling |
| `gurobipy` | Latest | Optimization solver |
| `pyyaml` | Latest | Configuration file parsing |

Sources: [setup.py:29-36](), [requirements.txt:1-7]()

### Development Installation

For development work, install EV2Gym in editable mode to enable real-time code changes:

```bash
git clone https://github.com/StavrosOrf/EV2Gym
cd EV2Gym
pip install -e .
```

This approach links the installed package directly to your source code, allowing immediate testing of modifications without reinstallation.

Sources: [setup.py:9-37]()

## Codebase Architecture Overview

### Package Structure and Entry Points

Development Package Structure:
```mermaid
graph TD
    subgraph "ev2gym Package Structure"
        ROOT["ev2gym/"]
        CORE["core/"]
        ALGORITHMS["algorithms/"]
        ENVS["environments/"] 
        MODELS["models/"]
        UTILS["utilities/"]
        DATA["data/"]
        CONFIG["config/"]
    end
    
    subgraph "Core Components"
        ENV_CLASS["EV2Gym Environment Class"]
        REWARD_FUNCS["Reward Functions"]
        STATE_FUNCS["State Functions"]
        ACTION_WRAPPERS["Action Wrappers"]
    end
    
    subgraph "Algorithm Implementations"
        HEURISTIC_AGENTS["Heuristic Agents"]
        MPC_CONTROLLERS["MPC Controllers"]  
        RL_AGENTS["RL Agent Wrappers"]
        OPTIMAL_SOLVERS["Optimal Solvers"]
    end
    
    subgraph "Physical Models"
        EV_MODEL["ElectricVehicle"]
        CS_MODEL["ChargingStation"]
        TRANSFORMER_MODEL["Transformer"]
        GRID_MODEL["Grid Components"]
    end
    
    ROOT --> CORE
    ROOT --> ALGORITHMS
    ROOT --> ENVS
    ROOT --> MODELS
    ROOT --> UTILS
    ROOT --> DATA
    ROOT --> CONFIG
    
    CORE --> ENV_CLASS
    CORE --> REWARD_FUNCS
    CORE --> STATE_FUNCS
    CORE --> ACTION_WRAPPERS
    
    ALGORITHMS --> HEURISTIC_AGENTS
    ALGORITHMS --> MPC_CONTROLLERS
    ALGORITHMS --> RL_AGENTS
    ALGORITHMS --> OPTIMAL_SOLVERS
    
    MODELS --> EV_MODEL
    MODELS --> CS_MODEL
    MODELS --> TRANSFORMER_MODEL
    MODELS --> GRID_MODEL
```

Sources: [setup.py:18](), [setup.py:25-28]()

### Development Extension Points

Key areas where developers commonly add functionality:

Extension Points and Implementation Patterns:
```mermaid
graph TB
    subgraph "Algorithm Extensions"
        CUSTOM_AGENT["Custom Agent Class"]
        AGENT_INTERFACE["Agent Interface Methods"]
        GET_ACTION["get_action()"]
        RESET_METHOD["reset()"]
    end
    
    subgraph "Environment Extensions"
        REWARD_CUSTOM["Custom Reward Function"]
        STATE_CUSTOM["Custom State Function"] 
        OBS_WRAPPER["Observation Wrapper"]
        ACTION_WRAPPER["Action Wrapper"]
    end
    
    subgraph "Physical Model Extensions"
        CUSTOM_EV["Custom EV Model"]
        CUSTOM_CS["Custom CS Model"]
        BATTERY_DYNAMICS["Battery Dynamics"]
        POWER_ELECTRONICS["Power Electronics"]
    end
    
    subgraph "Configuration Extensions"
        YAML_SCHEMA["YAML Schema"]
        PARAM_VALIDATION["Parameter Validation"]
        CONFIG_LOADER["Configuration Loader"]
    end
    
    subgraph "Evaluation Extensions"
        CUSTOM_METRICS["Custom Metrics"]
        COMPARISON_LOGIC["Comparison Logic"]
        VISUALIZATION["Visualization Methods"]
        EXPORT_FORMATS["Export Formats"]
    end
    
    CUSTOM_AGENT --> AGENT_INTERFACE
    AGENT_INTERFACE --> GET_ACTION
    AGENT_INTERFACE --> RESET_METHOD
    
    REWARD_CUSTOM --> Environment Extensions
    STATE_CUSTOM --> Environment Extensions
    OBS_WRAPPER --> Environment Extensions
    ACTION_WRAPPER --> Environment Extensions
    
    CUSTOM_EV --> Physical Model Extensions
    CUSTOM_CS --> Physical Model Extensions
    BATTERY_DYNAMICS --> Physical Model Extensions
    POWER_ELECTRONICS --> Physical Model Extensions
    
    YAML_SCHEMA --> Configuration Extensions
    PARAM_VALIDATION --> Configuration Extensions
    CONFIG_LOADER --> Configuration Extensions
    
    CUSTOM_METRICS --> Evaluation Extensions
    COMPARISON_LOGIC --> Evaluation Extensions
    VISUALIZATION --> Evaluation Extensions
    EXPORT_FORMATS --> Evaluation Extensions
```

Sources: [setup.py:16](), [setup.py:25-28]()

## Development Workflows

### Algorithm Development Cycle

The typical workflow for developing and testing new control algorithms follows this pattern:

Algorithm Development Flow:
```mermaid
flowchart TD
    START([Start Development]) --> SPEC_DESIGN["Define Algorithm Specification"]
    SPEC_DESIGN --> IMPLEMENT["Implement Agent Class"]
    IMPLEMENT --> UNIT_TEST["Unit Test Agent Methods"]
    UNIT_TEST --> CONFIG_TEST["Test with Basic Config"]
    CONFIG_TEST --> INTEGRATION["Integration Testing"]
    
    INTEGRATION --> BASELINE_COMP["Compare vs Baselines"]
    BASELINE_COMP --> PERFORMANCE_OK{"Performance Acceptable?"}
    
    PERFORMANCE_OK -->|No| DEBUG["Debug & Optimize"]
    DEBUG --> IMPLEMENT
    
    PERFORMANCE_OK -->|Yes| DOCUMENTATION["Document Algorithm"]
    DOCUMENTATION --> CODE_REVIEW["Code Review Process"]
    CODE_REVIEW --> MERGE["Merge to Main Branch"]
    
    MERGE --> RELEASE["Include in Next Release"]
    RELEASE --> END([Complete])
    
    subgraph "Testing Environment"
        SINGLE_RUN["Single Simulation Run"]
        MULTI_SCENARIO["Multiple Scenarios"] 
        COMPARISON_SUITE["Full Comparison Suite"]
    end
    
    CONFIG_TEST --> SINGLE_RUN
    INTEGRATION --> MULTI_SCENARIO
    BASELINE_COMP --> COMPARISON_SUITE
```

Sources: [setup.py:40-45]()

### Testing and Validation Framework

Developers should validate extensions at multiple levels:

| Testing Level | Scope | Validation Methods |
|---------------|-------|-------------------|
| Unit Tests | Individual methods/functions | Assert expected outputs for known inputs |
| Integration Tests | Component interactions | Test agent-environment communication |
| Scenario Tests | Multi-episode simulations | Validate behavior across different configs |
| Benchmark Tests | Algorithm comparison | Compare against established baselines |
| System Tests | Full simulation pipeline | End-to-end workflow validation |

### Package Build and Distribution

The package uses `setuptools` for building and distribution. Development versions can be built locally for testing:

```bash
rm -rf build dist *.egg-info
python -m build
```

For PyPI distribution, the package supports both source and wheel distributions with proper metadata and dependency specification.

Sources: [setup.py:40-45]()

## Development Best Practices

### Code Organization Principles

- **Modularity**: Keep algorithm implementations, physical models, and utility functions in separate modules
- **Configuration-driven**: Use YAML configuration files to parameterize simulations rather than hard-coding values
- **Gymnasium compatibility**: Maintain compatibility with standard RL interfaces for broad ecosystem integration
- **Data inclusion**: Package necessary data files (CSV, JSON, YAML, NPY, PNG) with the distribution

### Extension Guidelines

When extending EV2Gym:

1. **Follow existing patterns**: Study current implementations before creating new components
2. **Maintain backwards compatibility**: Ensure existing configurations continue to work
3. **Document thoroughly**: Add docstrings and update relevant documentation
4. **Test comprehensively**: Validate both isolated functionality and system integration
5. **Consider performance**: Profile computational performance for algorithms that will run many timesteps

Sources: [setup.py:25-28](), [setup.py:16]()

---

# Page: Creating Custom Algorithms

# Creating Custom Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluator.py](evaluator.py)
- [tutorials/CreateYourCustomRLAlgorithm.ipynb](tutorials/CreateYourCustomRLAlgorithm.ipynb)

</details>



This document provides a comprehensive guide for implementing custom control algorithms in EV2Gym. It covers the different algorithm types supported by the framework, their interfaces, and integration with the evaluation system. For information about training existing RL agents, see [Training RL Agents](#4.1). For details on the evaluation framework itself, see [Algorithm Comparison](#4.2).

## Algorithm Types and Interfaces

EV2Gym supports multiple categories of control algorithms, each with specific interface requirements and integration patterns. The evaluation framework handles these different types transparently through a unified interface.

### Algorithm Categories

```mermaid
graph TB
    subgraph "Algorithm Types"
        HEUR["Heuristic Algorithms<br/>(Rule-based)"]
        MPC["Model Predictive Control<br/>(MPC variants)"] 
        OPT["Optimal Solutions<br/>(Gurobi-based)"]
        RL["Reinforcement Learning<br/>(SB3 compatible)"]
    end
    
    subgraph "Base Interfaces"
        GET_ACTION["get_action(env)<br/>Returns: actions array"]
        PREDICT["predict(state)<br/>Returns: action, _"]
    end
    
    subgraph "Directory Structure"
        HEUR_DIR["ev2gym/baselines/heuristics/"]
        MPC_DIR["ev2gym/baselines/mpc/"]
        GUROBI_DIR["ev2gym/baselines/gurobi_models/"]
        RL_DIR["saved_models/"]
    end
    
    HEUR --> GET_ACTION
    MPC --> GET_ACTION
    OPT --> GET_ACTION
    RL --> PREDICT
    
    HEUR --> HEUR_DIR
    MPC --> MPC_DIR
    OPT --> GUROBI_DIR
    RL --> RL_DIR
```

**Sources:** [evaluator.py:16-28](), [evaluator.py:114-130]()

### Interface Requirements

| Algorithm Type | Required Method | Input | Output | Initialization |
|---|---|---|---|---|
| Heuristic | `get_action(env)` | Environment object | Action array | `__init__(env, replay_path, verbose)` |
| MPC | `get_action(env)` | Environment object | Action array | `__init__(env, control_horizon)` |
| Gurobi | `get_action(env)` | Environment object | Action array | `__init__(env, replay_path, verbose)` |
| RL | `predict(state)` | State vector | Action, info | `load()` from saved model |

## Implementing Heuristic Algorithms

Heuristic algorithms follow a simple rule-based approach and must implement the standard interface for non-RL algorithms.

### Base Structure

Custom heuristic algorithms should follow this pattern:

```python
class CustomHeuristicAlgorithm:
    def __init__(self, env, replay_path=None, verbose=False):
        self.env = env
        self.verbose = verbose
        # Initialize algorithm-specific parameters
        
    def get_action(self, env):
        # Implement custom logic here
        # Access environment state through env object
        # Return actions as numpy array
        actions = np.zeros(env.cs)  # env.cs = number of charging stations
        return actions
```

### Integration Flow

```mermaid
sequenceDiagram
    participant E as "evaluator.py"
    participant A as "CustomAlgorithm"
    participant ENV as "EV2Gym Environment"
    
    E->>A: "__init__(env, replay_path, verbose)"
    E->>ENV: "reset()"
    
    loop "For each simulation step"
        E->>A: "get_action(env)"
        A->>ENV: "Access state/properties"
        ENV-->>A: "Current state data"
        A-->>E: "actions array"
        E->>ENV: "step(actions)"
        ENV-->>E: "new_state, reward, done, stats"
    end
```

**Sources:** [evaluator.py:237-244](), [evaluator.py:258-262]()

### Example Implementation Areas

Custom heuristics are typically placed in:
- `ev2gym/baselines/heuristics/` for general heuristic algorithms
- Import path: `from ev2gym.baselines.heuristics import CustomAlgorithm`

**Sources:** [evaluator.py:16-18]()

## Implementing MPC Algorithms

Model Predictive Control algorithms require additional parameters for optimization horizons and may include solver-specific initialization.

### MPC Interface Pattern

```python
class CustomMPC:
    def __init__(self, env, control_horizon=10):
        self.env = env
        self.control_horizon = control_horizon
        # Initialize optimization solver/parameters
        
    def get_action(self, env):
        # Implement MPC optimization logic
        # Use self.control_horizon for prediction horizon
        # Solve optimization problem
        # Return first step of optimal sequence
        return optimal_actions
```

### MPC Algorithm Integration

```mermaid
graph LR
    EVAL["evaluator.py"] --> PARSE["Parse algorithm string<br/>'eMPC_V2G_30'"]
    PARSE --> EXTRACT["Extract parameters:<br/>type='eMPC_V2G'<br/>horizon=30"]
    EXTRACT --> INSTANTIATE["model = eMPC_V2G(env, control_horizon=30)"]
    INSTANTIATE --> ACTION["model.get_action(env)"]
```

**Sources:** [evaluator.py:216-234]()

### MPC Directory Structure

- `ev2gym/baselines/mpc/ocmf_mpc.py` - OCMF variants
- `ev2gym/baselines/mpc/eMPC.py` - eMPC variants  
- `ev2gym/baselines/mpc/V2GProfitMax.py` - Profit maximization oracles

**Sources:** [evaluator.py:19-21]()

## Implementing Gurobi-Based Optimal Solutions

Optimal algorithms typically use mathematical programming solvers like Gurobi to find provably optimal solutions within the prediction horizon.

### Gurobi Algorithm Structure

```python
class CustomOptimalAlgorithm:
    def __init__(self, env, replay_path=None, verbose=False):
        self.env = env
        self.verbose = verbose
        # Initialize Gurobi model/constraints
        
    def get_action(self, env):
        # Formulate optimization problem
        # Add constraints based on current state
        # Solve using Gurobi
        # Extract and return actions
        return optimal_actions
```

### Gurobi Integration Location

- `ev2gym/baselines/gurobi_models/tracking_error.py` - Power tracking optimization
- `ev2gym/baselines/gurobi_models/profit_max.py` - Profit maximization

**Sources:** [evaluator.py:26-27]()

## Reinforcement Learning Algorithm Integration

RL algorithms follow the standard Stable Baselines 3 interface and are handled differently in the evaluation framework.

### RL Algorithm Evaluation Flow

```mermaid
sequenceDiagram
    participant E as "evaluator.py" 
    participant GYM as "gymnasium"
    participant MODEL as "SB3 Model"
    participant ENV as "EV2Gym Environment"
    
    E->>GYM: "register('evs-v0', entry_point=ev2gym)"
    E->>GYM: "make('evs-v0')"
    E->>MODEL: "load(model_path, env)"
    E->>ENV: "reset()"
    
    loop "For each step"
        E->>MODEL: "predict(state, deterministic=True)"
        MODEL-->>E: "action, _"
        E->>ENV: "step(action)"
        ENV-->>E: "state, reward, done, stats"
    end
```

**Sources:** [evaluator.py:179-202](), [evaluator.py:251-257]()

### RL Model Path Convention

Trained RL models must be saved in the following path structure:
```
saved_models/{num_cs}cs_{scenario}/{algorithm}_{reward_function}_{state_function}
```

For example:
- `saved_models/10cs_V2GProfitMax/ppo_profit_maximization_V2G_profit_max`
- `saved_models/5cs_PublicPST/sac_SquaredTrackingErrorReward_PublicPST`

**Sources:** [evaluator.py:190-194]()

## Integration with Evaluation Framework

### Adding Algorithms to Evaluation

To include custom algorithms in comparative evaluation, add them to the `algorithms` list in `evaluator.py`:

```python
algorithms = [
    ChargeAsFastAsPossible,
    ChargeAsLateAsPossible,
    RoundRobin,
    CustomHeuristicAlgorithm,  # Add custom algorithm here
    CustomMPC,
    # ... other algorithms
]
```

### Algorithm Detection Logic

```mermaid
flowchart TD
    START["Algorithm in evaluation list"] --> CHECK_RL{{"Is RL algorithm?<br/>(PPO, SAC, etc.)"}}
    
    CHECK_RL -->|Yes| RL_FLOW["Use gymnasium interface<br/>model.predict(state)"]
    CHECK_RL -->|No| CHECK_STRING{{"Is string type?<br/>(MPC with horizon)"}}
    
    CHECK_STRING -->|Yes| PARSE_MPC["Parse MPC parameters<br/>Extract horizon"]
    CHECK_STRING -->|No| DIRECT_INIT["Direct instantiation<br/>model = Algorithm(env)"]
    
    PARSE_MPC --> MPC_INIT["Instantiate MPC with horizon<br/>model = Algorithm(env, horizon)"]
    MPC_INIT --> GET_ACTION["Use get_action interface"]
    DIRECT_INIT --> GET_ACTION
    
    RL_FLOW --> EVALUATION["Run evaluation loop"]
    GET_ACTION --> EVALUATION
```

**Sources:** [evaluator.py:179-244]()

### Performance Metrics Collection

The evaluation framework automatically collects standard metrics for all algorithms:

| Metric Category | Metrics Collected |
|---|---|
| Energy | `total_energy_charged`, `total_energy_discharged` |
| Economics | `total_profits`, `average_user_satisfaction` |
| Grid Impact | `power_tracker_violation`, `total_transformer_overload` |
| Tracking | `tracking_error`, `energy_tracking_error` |
| Battery | `battery_degradation`, `battery_degradation_calendar` |
| Performance | `time`, `total_reward` |

**Sources:** [evaluator.py:267-287]()

## Directory Structure and Naming Conventions

### Recommended File Organization

```
ev2gym/
├── baselines/
│   ├── heuristics/
│   │   ├── __init__.py
│   │   ├── basic_heuristics.py
│   │   └── custom_heuristic.py      # Add custom heuristics here
│   ├── mpc/
│   │   ├── custom_mpc.py            # Add custom MPC algorithms here
│   │   ├── eMPC.py
│   │   └── ocmf_mpc.py
│   └── gurobi_models/
│       ├── custom_optimal.py        # Add optimal algorithms here
│       ├── profit_max.py
│       └── tracking_error.py
└── saved_models/                     # RL model storage
    └── {config}_{scenario}/
        └── {algorithm}_{reward}_{state}
```

### Import Conventions

Custom algorithms should follow established import patterns:
- Heuristics: `from ev2gym.baselines.heuristics import CustomAlgorithm`
- MPC: `from ev2gym.baselines.mpc.custom_mpc import CustomMPC` 
- Gurobi: `from ev2gym.baselines.gurobi_models.custom_optimal import CustomOptimal`

**Sources:** [evaluator.py:16-28]()

---

# Page: Extending the System

# Extending the System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ev2gym/baselines/gurobi_models/tracking_error.py](ev2gym/baselines/gurobi_models/tracking_error.py)
- [ev2gym/baselines/mpc/__init__.py](ev2gym/baselines/mpc/__init__.py)
- [ev2gym/data/ev_specs.json](ev2gym/data/ev_specs.json)
- [ev2gym/data/ev_specs_ev_plus_phev.json](ev2gym/data/ev_specs_ev_plus_phev.json)
- [ev2gym/data/ev_specs_v2g_enabled2024.json](ev2gym/data/ev_specs_v2g_enabled2024.json)
- [ev2gym/rl_agent/reward.py](ev2gym/rl_agent/reward.py)
- [ev2gym/utilities/utils.py](ev2gym/utilities/utils.py)

</details>



This document provides guidance for developers who want to extend EV2Gym with new functionality, including custom control algorithms, reward functions, physical models, and evaluation metrics. For basic algorithm implementation, see [Creating Custom Algorithms](#6.1). For documentation generation, see [Documentation System](#6.3).

## Extension Architecture Overview

EV2Gym is designed with a modular architecture that supports extensions at multiple levels. The system provides well-defined interfaces and extension points for adding new functionality without modifying core components.

**EV2Gym Extension Points**
```mermaid
graph TB
    subgraph "Core System"
        ENV["EV2Gym Environment<br/>ev2gym/envs/"]
        CONFIG["Configuration System<br/>YAML files"]
        DATA_LOADER["Data Loaders<br/>ev2gym/data/"]
    end
    
    subgraph "Algorithm Extensions"
        CUSTOM_ALG["Custom Algorithms<br/>User-defined classes"]
        REWARD_FUNC["Reward Functions<br/>ev2gym/rl_agent/reward.py"]
        STATE_FUNC["State Functions<br/>Environment methods"]
    end
    
    subgraph "Model Extensions"
        EV_SPECS["EV Specifications<br/>ev2gym/data/*.json"]
        PHYSICAL_EXT["Physical Model Extensions<br/>ev2gym/models/"]
        UTIL_EXT["Utility Extensions<br/>ev2gym/utilities/utils.py"]
    end
    
    subgraph "Data Extensions"
        CUSTOM_DATA["Custom Data Sources<br/>CSV/JSON files"]
        SPAWNING["EV Spawning Logic<br/>spawn_single_EV()"]
        SETPOINTS["Power Setpoints<br/>generate_power_setpoints()"]
    end
    
    subgraph "Evaluation Extensions"
        METRICS["Custom Metrics<br/>get_statistics()"]
        ANALYSIS["Analysis Tools<br/>Custom functions"]
        EXPORT["Export Formats<br/>CSV, LaTeX, plots"]
    end
    
    ENV --> Algorithm Extensions
    CONFIG --> Model Extensions
    DATA_LOADER --> Data Extensions
    
    Algorithm Extensions --> ENV
    Model Extensions --> ENV
    Data Extensions --> ENV
    ENV --> Evaluation Extensions
    
    CUSTOM_ALG -.-> REWARD_FUNC
    REWARD_FUNC -.-> STATE_FUNC
    EV_SPECS -.-> PHYSICAL_EXT
    CUSTOM_DATA -.-> SPAWNING
    SPAWNING -.-> SETPOINTS
    METRICS -.-> ANALYSIS
```

Sources: [ev2gym/utilities/utils.py:1-758](), [ev2gym/rl_agent/reward.py:1-172](), [ev2gym/data/ev_specs_v2g_enabled2024.json:1-98]()

## Custom Reward Functions

The reward system in EV2Gym is modular and extensible. New reward functions can be added to `ev2gym/rl_agent/reward.py` following the established pattern.

### Reward Function Interface

All reward functions must follow this signature:
```python
def custom_reward_function(env, *args):
    # Access environment state
    # Calculate reward
    return reward
```

**Reward Function Architecture**
```mermaid
graph TD
    ENV_STATE["Environment State<br/>env.current_step<br/>env.power_setpoints<br/>env.current_power_usage"]
    
    subgraph "Built-in Reward Functions"
        SQ_TRACK["SquaredTrackingErrorReward<br/>reward.py:6-13"]
        PROFIT_MAX["profit_maximization<br/>reward.py:77-86"]
        TR_PENALTY["SqTrError_TrPenalty_UserIncentives<br/>reward.py:15-31"]
        SIMPLE["SimpleReward<br/>reward.py:59-64"]
    end
    
    subgraph "Custom Extensions"
        CUSTOM_REWARD["Custom Reward Function<br/>User implementation"]
        MULTI_OBJ["Multi-objective Rewards<br/>Weighted combinations"]
        ADAPTIVE["Adaptive Rewards<br/>Time-dependent logic"]
    end
    
    ENV_STATE --> Built-in Reward Functions
    ENV_STATE --> Custom Extensions
    
    SQ_TRACK --> CUSTOM_REWARD
    PROFIT_MAX --> CUSTOM_REWARD
    
    CUSTOM_REWARD --> RL_AGENT["RL Agent Training<br/>Stable Baselines 3"]
```

### Common Reward Components

Reward functions typically access these environment components:

| Component | Access Pattern | Purpose |
|-----------|----------------|---------|
| Power Tracking | `env.power_setpoints[env.current_step-1]` | Target power consumption |
| Actual Power | `env.current_power_usage[env.current_step-1]` | Realized power consumption |
| Power Potential | `env.charge_power_potential[env.current_step-1]` | Available charging capacity |
| Transformer Status | `env.transformers[i].get_how_overloaded()` | Grid constraint violations |
| User Satisfaction | `user_satisfaction_list` parameter | EV owner satisfaction scores |
| Costs/Profits | `total_costs` parameter | Economic metrics |

### Example: Custom Multi-Objective Reward

```python
def CustomMultiObjectiveReward(env, total_costs, user_satisfaction_list, *args):
    # Tracking error component
    tracking_error = (env.power_setpoints[env.current_step-1] - 
                     env.current_power_usage[env.current_step-1])**2
    
    # Economic component
    economic_reward = total_costs
    
    # User satisfaction component
    satisfaction_penalty = sum(100 * (1 - score) for score in user_satisfaction_list)
    
    # Grid stability component
    grid_penalty = sum(tr.get_how_overloaded() * 1000 for tr in env.transformers)
    
    # Weighted combination
    reward = (0.4 * economic_reward - 
              0.3 * tracking_error - 
              0.2 * satisfaction_penalty - 
              0.1 * grid_penalty)
    
    return reward
```

Sources: [ev2gym/rl_agent/reward.py:1-172]()

## Physical Model Extensions

EV2Gym supports extending physical models through data files and utility function modifications. The system uses JSON specifications for EV characteristics and utility functions for behavior modeling.

### Adding New EV Specifications

EV specifications are defined in JSON files in the `ev2gym/data/` directory. The system supports heterogeneous EV fleets with different characteristics.

**EV Specification Structure**
```mermaid
graph LR
    subgraph "EV Specification Files"
        V2G_SPECS["ev_specs_v2g_enabled2024.json<br/>V2G-capable vehicles"]
        STD_SPECS["ev_specs.json<br/>Standard EVs"]
        PHEV_SPECS["ev_specs_ev_plus_phev.json<br/>EVs and PHEVs"]
    end
    
    subgraph "Specification Properties"
        BATTERY["battery_capacity<br/>Energy storage (kWh)"]
        AC_CHARGE["max_ac_charge_power<br/>AC charging limit"]
        DC_CHARGE["max_dc_charge_power<br/>DC fast charging"]
        V2G_CAPS["max_*_discharge_power<br/>V2G capabilities"]
        EFFICIENCY["*_efficiency<br/>Charge/discharge efficiency"]
        REGISTRATIONS["number_of_registrations<br/>Fleet composition weight"]
    end
    
    subgraph "Usage in Code"
        SPAWN_EV["spawn_single_EV()<br/>utils.py:147-313"]
        HETEROGEN["env.heterogeneous_specs<br/>Configuration flag"]
        SAMPLING["np.random.choice()<br/>Fleet sampling"]
    end
    
    V2G_SPECS --> Specification Properties
    STD_SPECS --> Specification Properties
    PHEV_SPECS --> Specification Properties
    
    Specification Properties --> Usage in Code
```

### EV Specification Format

New EV models can be added to existing JSON files or new files can be created:

```json
{
    "Custom EV Model": {
        "number_of_registrations": 5000,
        "battery_capacity": 75.0,
        "max_ac_charge_power": 11,
        "max_dc_charge_power": 150,
        "max_ac_discharge_power": 11,
        "max_dc_discharge_power": 15,
        "ch_current": [6,8,10,12,14,16,18,20,22,24,26,28,30,32],
        "3ph_ch_efficiency": [85,87,90,92,92,92,0,0,0,0,0,0,0,0]
    }
}
```

### Custom EV Spawning Logic

The `spawn_single_EV()` function can be extended to support custom EV behavior patterns. Key extension points include:

- **Arrival patterns**: Modify probability distributions in [ev2gym/utilities/utils.py:456-522]()
- **Energy demand**: Customize required energy calculation in [ev2gym/utilities/utils.py:173-178]()
- **Time of stay**: Adjust connection duration logic in [ev2gym/utilities/utils.py:206-222]()
- **Battery initialization**: Modify initial SoC logic in [ev2gym/utilities/utils.py:190-199]()

Sources: [ev2gym/data/ev_specs_v2g_enabled2024.json:1-98](), [ev2gym/utilities/utils.py:147-441]()

## Custom Statistics and Metrics

The statistics system in EV2Gym can be extended to capture domain-specific metrics. The `get_statistics()` function serves as the primary extension point.

### Statistics Architecture

**Statistics Collection Flow**
```mermaid
flowchart TD
    SIM_END["Simulation Complete<br/>env.step() finished"]
    
    GET_STATS["get_statistics(env)<br/>utils.py:12-93"]
    
    subgraph "Data Collection"
        CS_STATS["Charging Station Metrics<br/>cs.total_evs_served<br/>cs.total_profits<br/>cs.total_energy_charged"]
        EV_STATS["EV Metrics<br/>ev.current_capacity<br/>ev.get_battery_degradation()<br/>ev.min_emergency_battery_capacity_metric"]
        ENV_STATS["Environment Metrics<br/>env.tr_overload<br/>env.power_setpoints<br/>env.current_power_usage"]
    end
    
    subgraph "Computed Metrics"
        TRACKING["Tracking Error<br/>Power deviation metrics"]
        SATISFACTION["User Satisfaction<br/>Energy delivery performance"]
        DEGRADATION["Battery Degradation<br/>Calendar + cycling losses"]
        VIOLATIONS["Constraint Violations<br/>Grid and capacity limits"]
    end
    
    subgraph "Output Formats"
        DICT_OUT["Statistics Dictionary<br/>Structured metrics"]
        PRINT_OUT["print_statistics()<br/>Console output"]
        CSV_OUT["CSV Export<br/>Analysis tools"]
    end
    
    SIM_END --> GET_STATS
    GET_STATS --> Data Collection
    Data Collection --> Computed Metrics
    Computed Metrics --> Output Formats
```

### Adding Custom Metrics

To add custom metrics, extend the `get_statistics()` function:

```python
def get_statistics(env) -> Dict:
    # ... existing metrics ...
    
    # Custom metric: Average charging efficiency
    total_efficiency = 0
    efficiency_count = 0
    for cs in env.charging_stations:
        for port_history in cs.efficiency_history:
            if port_history:
                total_efficiency += sum(port_history)
                efficiency_count += len(port_history)
    
    avg_charging_efficiency = total_efficiency / max(efficiency_count, 1)
    
    # Custom metric: Peak demand ratio
    peak_demand = max(env.current_power_usage)
    avg_demand = np.mean(env.current_power_usage)
    peak_ratio = peak_demand / max(avg_demand, 0.001)
    
    # Add to statistics dictionary
    stats['avg_charging_efficiency'] = avg_charging_efficiency
    stats['peak_demand_ratio'] = peak_ratio
    
    return stats
```

### Available Statistics Components

| Metric Category | Key Statistics | Source Location |
|-----------------|----------------|------------------|
| Energy Flow | `total_energy_charged`, `total_energy_discharged` | [utils.py:17-20]() |
| Economic | `total_profits`, `opt_profits` | [utils.py:15-16, 86]() |
| User Experience | `average_user_satisfaction`, `energy_user_satisfaction` | [utils.py:21-23, 58-63]() |
| Grid Impact | `total_transformer_overload`, `power_tracker_violation` | [utils.py:25-26, 42-44]() |
| Battery Health | `battery_degradation`, `battery_degradation_calendar`, `battery_degradation_cycling` | [utils.py:49-55]() |
| Tracking Performance | `tracking_error`, `energy_tracking_error` | [utils.py:28-46]() |

Sources: [ev2gym/utilities/utils.py:12-93](), [ev2gym/utilities/utils.py:96-144]()

## Power Setpoint Generation

Custom power setpoint generation enables testing algorithms against different demand patterns. The `generate_power_setpoints()` function provides the extension interface.

### Setpoint Generation Architecture

**Power Setpoint Generation Process**
```mermaid
graph TD
    EV_PROFILES["EV Profiles<br/>env.EVs_profiles<br/>Arrival times, capacities"]
    PRICES["Dynamic Pricing<br/>env.charge_prices<br/>Time-varying costs"]
    CONFIG["Configuration<br/>power_setpoint_flexibility<br/>Algorithm parameters"]
    
    subgraph "Generation Logic"
        REQ_ENERGY["Required Energy<br/>Battery deficit calculation"]
        PRICE_WEIGHT["Price Weighting<br/>Cost-based distribution"]
        POWER_DIST["Power Distribution<br/>Temporal load spreading"]
        SMOOTHING["Smoothing<br/>median_smoothing()"]
    end
    
    CUSTOM_GEN["Custom Generator<br/>User-defined logic"]
    SETPOINTS["Power Setpoints Array<br/>np.ndarray[sim_length]"]
    
    EV_PROFILES --> Generation Logic
    PRICES --> Generation Logic
    CONFIG --> Generation Logic
    
    Generation Logic --> SETPOINTS
    CUSTOM_GEN --> SETPOINTS
    
    SETPOINTS --> ENV_USAGE["Environment Usage<br/>Tracking algorithms"]
```

### Custom Setpoint Generators

Extend `generate_power_setpoints()` or create alternative generators:

```python
def generate_custom_setpoints(env, pattern_type="sinusoidal") -> np.ndarray:
    """Generate custom power setpoints based on specified patterns"""
    
    setpoints = np.zeros(env.simulation_length)
    
    if pattern_type == "sinusoidal":
        # Sinusoidal pattern with daily variation
        for t in range(env.simulation_length):
            time_hours = (t * env.timescale / 60) % 24
            base_demand = 50 + 30 * np.sin(2 * np.pi * time_hours / 24)
            noise = np.random.normal(0, 5)
            setpoints[t] = max(0, base_demand + noise)
            
    elif pattern_type == "peak_shaving":
        # Peak shaving pattern
        peak_hours = [8, 9, 10, 18, 19, 20]  # Morning and evening peaks
        for t in range(env.simulation_length):
            hour = int((t * env.timescale / 60) % 24)
            if hour in peak_hours:
                setpoints[t] = 80  # High demand during peaks
            else:
                setpoints[t] = 20  # Low demand off-peak
    
    return median_smoothing(setpoints, 5)
```

Sources: [ev2gym/utilities/utils.py:630-724](), [ev2gym/utilities/utils.py:618-627]()

## Algorithm Integration Framework

EV2Gym provides a flexible framework for integrating custom algorithms. The system supports various algorithm types through a common interface.

### Algorithm Base Structure

**Algorithm Integration Pattern**
```mermaid
classDiagram
    class BaseAlgorithm {
        +algo_name: str
        +__init__(config)
        +get_action(env) np.ndarray
        +reset()
    }
    
    class HeuristicAlgorithm {
        +simple_logic()
        +get_action(env)
    }
    
    class MPCAlgorithm {
        +optimization_model
        +predict_horizon
        +solve_mpc()
        +get_action(env)
    }
    
    class RLAlgorithm {
        +neural_network
        +training_data
        +predict(observation)
        +get_action(env)
    }
    
    class OptimalAlgorithm {
        +gurobi_model
        +offline_solution
        +get_action(env)
    }
    
    class CustomAlgorithm {
        +custom_parameters
        +domain_knowledge
        +get_action(env)
    }
    
    BaseAlgorithm <|-- HeuristicAlgorithm
    BaseAlgorithm <|-- MPCAlgorithm
    BaseAlgorithm <|-- RLAlgorithm
    BaseAlgorithm <|-- OptimalAlgorithm
    BaseAlgorithm <|-- CustomAlgorithm
    
    note for CustomAlgorithm "User-implemented\nalgorithms follow\nsame interface"
```

### Algorithm Requirements

All algorithms must implement:

1. **`algo_name`**: String identifier for the algorithm
2. **`get_action(env)`**: Returns action array for current environment state
3. **Initialization**: Accept configuration parameters
4. **State management**: Handle environment resets and episode boundaries

### Integration Example

```python
class CustomHybridAlgorithm:
    algo_name = 'Custom Hybrid MPC-RL'
    
    def __init__(self, mpc_horizon=24, rl_model_path=None, **kwargs):
        self.mpc_horizon = mpc_horizon
        self.rl_model = self.load_rl_model(rl_model_path) if rl_model_path else None
        self.initialize_mpc()
    
    def get_action(self, env):
        # Hybrid approach: use MPC for long-term, RL for short-term
        if env.current_step % self.mpc_horizon == 0:
            self.update_mpc_plan(env)
        
        # Get MPC baseline
        mpc_action = self.get_mpc_action(env)
        
        # Apply RL correction if model available
        if self.rl_model:
            rl_correction = self.get_rl_correction(env, mpc_action)
            return self.combine_actions(mpc_action, rl_correction)
        
        return mpc_action
```

Sources: [ev2gym/baselines/gurobi_models/tracking_error.py:14-421]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [docs/requirements.txt](docs/requirements.txt)

</details>



This document explains how the EV2Gym documentation is generated, structured, and maintained using Sphinx and Read the Docs. It covers the configuration files, build process, and content organization for developers who need to modify or extend the documentation.

For information about creating custom algorithms and extending system functionality, see [Creating Custom Algorithms](#6.1) and [Extending the System](#6.2).

## Documentation Architecture

The EV2Gym documentation system uses Sphinx with the AutoAPI extension to automatically generate API documentation from Python docstrings, hosted on Read the Docs platform.

### Documentation Generation Pipeline

```mermaid
flowchart TD
    DOCSTRINGS["Python Docstrings<br/>in source code"] --> AUTOAPI["sphinx-autoapi<br/>Extension"]
    RST_FILES["Manual RST Files<br/>docs/*.rst"] --> SPHINX["Sphinx Builder<br/>sphinx-build"]
    
    AUTOAPI --> SPHINX
    CONFIG["docs/conf.py<br/>Configuration"] --> SPHINX
    THEME["sphinx_rtd_theme<br/>Read the Docs Theme"] --> SPHINX
    
    SPHINX --> HTML_LOCAL["Local HTML Build<br/>docs/_build/html"]
    SPHINX --> RTD_BUILD["Read the Docs Build<br/>readthedocs.io"]
    
    RTD_CONFIG[".readthedocs.yaml<br/>RTD Configuration"] --> RTD_BUILD
    REQUIREMENTS["docs/requirements.txt<br/>Build Dependencies"] --> RTD_BUILD
    
    RTD_BUILD --> HOSTED_DOCS["Hosted Documentation<br/>ev2gym.readthedocs.io"]
```

Sources: [.readthedocs.yaml:1-29](), [docs/conf.py:1-86](), [docs/requirements.txt:1-3]()

### Core Components

The documentation system consists of several key components working together:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| **Sphinx** | Documentation generator | `docs/conf.py` |
| **AutoAPI** | Automatic API documentation | `autoapi_dirs` in conf.py |
| **Read the Docs Theme** | Visual styling | `html_theme = 'sphinx_rtd_theme'` |
| **Read the Docs Platform** | Hosting and builds | `.readthedocs.yaml` |

Sources: [docs/conf.py:31-37](), [docs/conf.py:70](), [.readthedocs.yaml:14-16]()

## Configuration System

### Sphinx Configuration

The main Sphinx configuration is defined in `docs/conf.py`, which sets up the documentation build environment:

```mermaid
graph TD
    CONF_PY["docs/conf.py<br/>Sphinx Configuration"]
    
    CONF_PY --> PROJECT_INFO["Project Metadata<br/>project = 'EV2Gym'<br/>author = 'Stavros Orfanoudakis'"]
    CONF_PY --> EXTENSIONS["Extensions List<br/>sphinx.ext.autodoc<br/>autoapi.extension"]
    CONF_PY --> AUTOAPI_DIRS["AutoAPI Directories<br/>../ev2gym/rl_agent<br/>../ev2gym/utilities<br/>../ev2gym/visuals<br/>../ev2gym/baselines<br/>../ev2gym/models"]
    CONF_PY --> THEME_CONFIG["Theme Configuration<br/>html_theme = 'sphinx_rtd_theme'"]
    CONF_PY --> SKIP_LOGIC["Skip Submodules<br/>skip_submodules function"]
    
    AUTOAPI_DIRS --> SOURCE_SCAN["Source Code Scanning<br/>for docstring extraction"]
```

Sources: [docs/conf.py:18-21](), [docs/conf.py:31-37](), [docs/conf.py:56-62](), [docs/conf.py:70](), [docs/conf.py:78-85]()

### Read the Docs Configuration

The `.readthedocs.yaml` file configures the hosted build environment:

```mermaid
graph LR
    RTD_CONFIG[".readthedocs.yaml"]
    
    RTD_CONFIG --> VERSION["version: 2<br/>RTD Config Schema"]
    RTD_CONFIG --> BUILD_ENV["build:<br/>os: ubuntu-22.04<br/>python: '3.11'"]
    RTD_CONFIG --> SPHINX_CONFIG["sphinx:<br/>configuration: docs/conf.py"]
    RTD_CONFIG --> PYTHON_DEPS["python:<br/>requirements: docs/requirements.txt"]
    
    PYTHON_DEPS --> REQUIREMENTS["sphinx-autoapi==3.1.0a3<br/>sphinx-rtd-theme"]
```

Sources: [.readthedocs.yaml:6](), [.readthedocs.yaml:9-12](), [.readthedocs.yaml:15-16](), [.readthedocs.yaml:26-28](), [docs/requirements.txt:1-2]()

## Content Organization

### Documentation Structure

The documentation follows a hierarchical structure defined in `docs/index.rst`:

```mermaid
graph TD
    INDEX["docs/index.rst<br/>Main Documentation"]
    
    INDEX --> WELCOME["Welcome Section<br/>Code examples<br/>Quick start guide"]
    INDEX --> MODELS_TOC["Models Section<br/>toctree: Models"]
    INDEX --> BASELINES_TOC["Baselines Section<br/>toctree: Baselines"] 
    INDEX --> RL_TOC["RL-Agent Section<br/>toctree: RL-Agent"]
    INDEX --> VISUALS_TOC["Visuals Section<br/>toctree: Visuals"]
    INDEX --> UTILS_TOC["Utils Section<br/>toctree: Utils"]
    
    MODELS_TOC --> EV2GYM_ENV["autoapi/ev2gym/models/ev2gym_env/"]
    MODELS_TOC --> EV_MODEL["autoapi/ev2gym/models/ev/"]
    MODELS_TOC --> CHARGER_MODEL["autoapi/ev2gym/models/ev_charger/"]
    MODELS_TOC --> TRANSFORMER["autoapi/ev2gym/models/transformer/"]
    
    BASELINES_TOC --> HEURISTICS["autoapi/ev2gym/baselines/heuristics/"]
    BASELINES_TOC --> GUROBI_PROFIT["autoapi/ev2gym/baselines/gurobi_models/profit_max/"]
    BASELINES_TOC --> MPC_VARIANTS["autoapi/ev2gym/baselines/mpc/*/"]
```

Sources: [docs/index.rst:75-118]()

### AutoAPI Directory Mapping

The AutoAPI extension scans specific directories to generate API documentation:

| Directory | Generated Documentation |
|-----------|------------------------|
| `../ev2gym/rl_agent` | Reward functions, state functions, action wrappers |
| `../ev2gym/utilities` | Data loaders, utility functions |
| `../ev2gym/visuals` | Plotting, rendering, evaluation plots |
| `../ev2gym/baselines` | Heuristics, MPC, Gurobi optimization |
| `../ev2gym/models` | Core simulation models |

Sources: [docs/conf.py:56-62]()

## Build Process

### Local Development Builds

The documentation can be built locally using standard Sphinx commands via the provided Makefile:

```mermaid
flowchart LR
    MAKE_CMD["make html"] --> SPHINX_BUILD["sphinx-build -M html"]
    MAKE_BAT["make.bat html"] --> SPHINX_BUILD
    
    SPHINX_BUILD --> SCAN_SOURCE["Scan Python source<br/>Extract docstrings"]
    SCAN_SOURCE --> GENERATE_API["Generate AutoAPI<br/>RST files"]
    GENERATE_API --> BUILD_HTML["Build HTML output<br/>docs/_build/html"]
    
    CONF_PY["docs/conf.py<br/>Configuration"] --> SPHINX_BUILD
    INDEX_RST["docs/index.rst<br/>Main content"] --> SPHINX_BUILD
```

Sources: [docs/Makefile:12-20](), [docs/make.bat:26-29]()

### Read the Docs Automated Builds

When code is pushed to the repository, Read the Docs automatically triggers builds:

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant REPO as "GitHub Repository"
    participant RTD as "Read the Docs"
    participant DOCS as "Hosted Documentation"
    
    DEV->>REPO: "git push changes"
    REPO->>RTD: "Webhook trigger"
    RTD->>RTD: "Create build environment<br/>ubuntu-22.04, python-3.11"
    RTD->>RTD: "Install requirements.txt<br/>sphinx-autoapi, sphinx-rtd-theme"
    RTD->>RTD: "Run sphinx-build<br/>configuration: docs/conf.py"
    RTD->>DOCS: "Deploy updated docs<br/>ev2gym.readthedocs.io"
```

Sources: [.readthedocs.yaml:9-12](), [.readthedocs.yaml:26-28]()

## Development Workflow

### Modifying Documentation

To modify the documentation system:

1. **Update Configuration**: Modify `docs/conf.py` to change Sphinx settings, add extensions, or adjust AutoAPI directories
2. **Add Content**: Create or edit RST files in the `docs/` directory for manual documentation pages
3. **Test Locally**: Use `make html` to build documentation locally and verify changes
4. **Update Dependencies**: Modify `docs/requirements.txt` if new Sphinx extensions are needed

### Code Documentation Standards

The system relies on Python docstrings following standard conventions. The AutoAPI extension automatically extracts:

- Class and function signatures
- Docstring content
- Module-level documentation
- Inheritance relationships

The `skip_submodules` function in `docs/conf.py` prevents submodule documentation from being generated, keeping the API documentation focused on main classes and functions.

Sources: [docs/conf.py:78-85]()

### Troubleshooting Builds

Common issues and solutions:

| Issue | Cause | Solution |
|-------|-------|----------|
| Missing imports during build | AutoAPI scanning fails on dependencies | Add mock imports to `conf.py` |
| Theme not loading | Missing theme dependency | Ensure `sphinx-rtd-theme` in `requirements.txt` |
| API docs not generating | Incorrect `autoapi_dirs` paths | Verify relative paths from `docs/` directory |
| RTD build failures | Environment mismatch | Check `.readthedocs.yaml` Python version and OS |

Sources: [docs/conf.py:56-62](), [docs/requirements.txt:2](), [.readthedocs.yaml:9-12]()