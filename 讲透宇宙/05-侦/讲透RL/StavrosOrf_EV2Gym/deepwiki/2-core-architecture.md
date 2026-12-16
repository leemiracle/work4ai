<!-- source: DeepWiki mcp.deepwiki.com · repo StavrosOrf/EV2Gym · page 2 Core Architecture · fetched 2026-12-07 -->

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

