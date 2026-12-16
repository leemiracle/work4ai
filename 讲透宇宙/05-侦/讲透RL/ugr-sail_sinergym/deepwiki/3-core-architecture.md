<!-- source: DeepWiki mcp.deepwiki.com · repo ugr-sail/sinergym · page 3 Core Architecture · fetched 2026-12-07 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/pages/environments.rst](docs/source/pages/environments.rst)
- [docs/source/pages/wrappers.rst](docs/source/pages/wrappers.rst)
- [pyproject.toml](pyproject.toml)
- [sinergym/__init__.py](sinergym/__init__.py)
- [sinergym/config/modeling.py](sinergym/config/modeling.py)
- [sinergym/envs/eplus_env.py](sinergym/envs/eplus_env.py)
- [sinergym/simulators/eplus.py](sinergym/simulators/eplus.py)
- [sinergym/utils/common.py](sinergym/utils/common.py)
- [sinergym/utils/wrappers.py](sinergym/utils/wrappers.py)
- [sinergym/version.txt](sinergym/version.txt)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_common.py](tests/test_common.py)
- [tests/test_env.py](tests/test_env.py)
- [tests/test_modeling.py](tests/test_modeling.py)
- [tests/test_simulator.py](tests/test_simulator.py)
- [tests/test_wrapper.py](tests/test_wrapper.py)

</details>



This document describes the core architectural components of Sinergym and how they work together to provide a Gymnasium-based interface for building energy simulation. The architecture is designed around a multi-layered system that integrates EnergyPlus simulation with reinforcement learning frameworks.

For information about specific environment configurations, see [Environment Configuration](#4). For details about the wrapper system functionality, see [Wrapper System](#5). For simulation deployment and infrastructure, see [Cloud Deployment and Infrastructure](#9).

## Architectural Overview

Sinergym follows a multi-layered architecture that separates concerns between the RL interface, building simulation, and configuration management. The system is built around three core components that work together to provide a seamless experience for researchers working with building energy optimization.

```mermaid
graph TB
    subgraph "User Interface Layer"
        A[gym_make] --> B["EplusEnv"]
        C[research_scripts] --> A
    end

    subgraph "RL Integration Layer"
        B --> D["BaseLoggerWrapper"]
        B --> E["NormalizeObservation"]
        B --> F["DatetimeWrapper"]
        D --> G["CSVLogger"]
        E --> H["MultiObsWrapper"]
    end

    subgraph "Core Simulation Engine"
        B --> I["ModelJSON"]
        B --> J["EnergyPlus"]
        I --> K["building.epJSON"]
        I --> L["weather.epw"]
        J --> M["pyenergyplus_api"]
    end

    subgraph "Configuration Management"
        N["environment.yaml"] --> A
        O["reward_functions"] --> B
        P["action_spaces"] --> B
        Q["observation_variables"] --> B
    end

    subgraph "Data Flow Queues"
        J --> R["obs_queue"]
        J --> S["info_queue"] 
        J --> T["act_queue"]
        J --> U["context_queue"]
    end
```

**Core Architecture Components**

The architecture is organized into distinct layers that handle different aspects of the simulation and RL integration.

Sources: [sinergym/envs/eplus_env.py:19-227](), [sinergym/config/modeling.py:29-158](), [sinergym/simulators/eplus.py:19-104]()

## Environment System (EplusEnv)

The `EplusEnv` class serves as the primary interface between Gymnasium and the EnergyPlus simulation engine. It implements the standard Gymnasium environment interface while managing the complexity of building simulation.

```mermaid
graph TB
    subgraph "EplusEnv Core"
        A["EplusEnv.__init__"] --> B["ModelJSON"]
        A --> C["EnergyPlus"]
        A --> D["reward_fn"]
        
        E["reset()"] --> F["model.set_episode_working_dir()"]
        E --> G["model.update_weather_path()"]
        E --> H["energyplus_simulator.start()"]
        
        I["step()"] --> J["act_queue.put()"]
        I --> K["obs_queue.get()"]
        I --> L["reward_fn.__call__()"]
        
        M["close()"] --> N["energyplus_simulator.stop()"]
    end

    subgraph "Communication Queues"
        O["obs_queue"] --> K
        P["info_queue"] --> I
        Q["act_queue"] --> J
        R["context_queue"] --> S["update_context()"]
    end

    subgraph "Gymnasium Interface"
        T["observation_space"] --> U["gym.spaces.Box"]
        V["action_space"] --> W["gym.spaces.Box"]
        X["metadata"] --> Y["render_modes"]
    end
```

**Key Responsibilities:**

- **Environment Lifecycle Management**: Handles initialization, reset, step execution, and cleanup
- **Queue-Based Communication**: Manages thread-safe communication with the EnergyPlus simulator
- **Space Definition**: Defines and validates observation and action spaces
- **Reward Integration**: Integrates configurable reward functions for RL training

The `EplusEnv` constructor accepts comprehensive configuration parameters including building files, weather data, variable definitions, and reward specifications. During runtime, it coordinates between the building model configuration (`ModelJSON`) and the simulation execution (`EnergyPlus`).

Sources: [sinergym/envs/eplus_env.py:36-227](), [sinergym/envs/eplus_env.py:231-328](), [sinergym/envs/eplus_env.py:333-429]()

## Building Configuration Management (ModelJSON)

The `ModelJSON` class handles all aspects of building model preparation and configuration management. It processes building files, weather data, and simulation parameters to create properly configured EnergyPlus models.

```mermaid
graph TB
    subgraph "ModelJSON Initialization"
        A["ModelJSON.__init__"] --> B["_json_path"]
        A --> C["weather_files"]
        A --> D["variables"]
        A --> E["meters"] 
        A --> F["building_config"]
    end

    subgraph "Building Model Adaptation"
        G["adapt_building_to_variables()"] --> H["Output:Variable"]
        I["adapt_building_to_meters()"] --> J["Output:Meter"]
        K["adapt_building_to_config()"] --> L["Timestep"]
        K --> M["RunPeriod"]
        N["adapt_building_to_epw()"] --> O["Site:Location"]
        N --> P["SizingPeriod:DesignDay"]
    end

    subgraph "Episode Management"
        Q["set_episode_working_dir()"] --> R["episode_path"]
        S["save_building_model()"] --> T["episode.epJSON"]
        U["apply_weather_variability()"] --> V["modified.epw"]
    end

    subgraph "File System Integration"
        W["workspace_path"] --> X["episode-1/"]
        W --> Y["episode-2/"]
        X --> Z["building.epJSON"]
        X --> AA["weather.epw"]
        X --> BB["output/"]
    end
```

**Core Functions:**

- **Building Model Processing**: Automatically updates building models based on specified variables and configuration
- **Weather Management**: Handles weather file selection and applies stochastic variability when configured
- **Episode Directory Structure**: Creates organized output directories for each simulation episode
- **Configuration Validation**: Validates building and simulation parameters before execution

The class performs automatic adaptations such as updating `Output:Variable` fields based on the `variables` parameter and modifying building location data to match the selected weather file.

Sources: [sinergym/config/modeling.py:58-158](), [sinergym/config/modeling.py:202-293](), [sinergym/config/modeling.py:325-408](), [sinergym/config/modeling.py:584-653]()

## Simulation Engine Integration (EnergyPlus)

The `EnergyPlus` class provides the interface to the EnergyPlus simulation engine using the Python API. It manages simulation execution in a separate thread and handles real-time data exchange.

```mermaid
graph TB
    subgraph "EnergyPlus Simulator"
        A["EnergyPlus.__init__"] --> B["EnergyPlusAPI"]
        A --> C["obs_queue"]
        A --> D["act_queue"]
        A --> E["info_queue"]
        A --> F["context_queue"]
    end

    subgraph "Simulation Thread Management"
        G["start()"] --> H["api.state_manager.new_state()"]
        G --> I["_run_energyplus()"]
        G --> J["threading.Thread"]
        
        K["stop()"] --> L["simulation_complete = True"]
        K --> M["thread.join()"]
        K --> N["api.state_manager.delete_state()"]
    end

    subgraph "EnergyPlus Callbacks"
        O["_collect_obs_and_info"] --> P["exchange.get_variable_value()"]
        O --> Q["obs_queue.put()"]
        
        R["_process_action"] --> S["act_queue.get()"]
        R --> T["exchange.set_actuator_value()"]
        
        U["_warmup_complete"] --> V["warmup_queue.put()"]
        
        W["_progress_update"] --> X["tqdm.update()"]
    end

    subgraph "Handler Management"
        Y["_init_handlers"] --> Z["exchange.get_variable_handle()"]
        Y --> AA["exchange.get_meter_handle()"]
        Y --> BB["exchange.get_actuator_handle()"]
    end
```

**Key Features:**

- **Thread-Safe Communication**: Uses thread-safe queues for data exchange between Gymnasium and EnergyPlus
- **Callback Management**: Registers callbacks for different simulation phases (warmup, timestep, progress)
- **Handler Initialization**: Manages EnergyPlus API handlers for variables, meters, and actuators
- **Simulation State Tracking**: Monitors simulation progress and completion status

The simulator runs EnergyPlus in a separate thread to avoid blocking the main execution thread, enabling real-time interaction during simulation.

Sources: [sinergym/simulators/eplus.py:29-104](), [sinergym/simulators/eplus.py:108-184](), [sinergym/simulators/eplus.py:185-220](), [sinergym/simulators/eplus.py:413-472]()

## Wrapper System Architecture

Sinergym provides an extensible wrapper system that allows users to modify environment behavior without changing the core implementation. Wrappers follow the Gymnasium wrapper pattern and can be stacked to combine functionality.

```mermaid
graph LR
    subgraph "Wrapper Chain"
        A["Original EplusEnv"] --> B["DatetimeWrapper"]
        B --> C["NormalizeObservation"]
        C --> D["MultiObsWrapper"]
        D --> E["LoggerWrapper"]
        E --> F["CSVLogger"]
    end

    subgraph "Data Transformation"
        G["obs_transformation"] --> H["normalize()"]
        G --> I["datetime_encoding"]
        G --> J["observation_stacking"]
    end

    subgraph "Action Processing"
        K["action_input"] --> L["IncrementalWrapper"]
        L --> M["DiscretizeEnv"]
        M --> N["continuous_action"]
    end

    subgraph "Logging and Monitoring"
        O["BaseLoggerWrapper"] --> P["LoggerStorage"]
        P --> Q["CSV output"]
        P --> R["episode_summary"]
    end
```

**Wrapper Categories:**

- **Observation Wrappers**: Transform observation data (`DatetimeWrapper`, `NormalizeObservation`, `MultiObsWrapper`)
- **Action Wrappers**: Modify action processing (`IncrementalWrapper`, `DiscretizeEnv`)
- **Logging Wrappers**: Add monitoring and data collection capabilities (`LoggerWrapper`, `CSVLogger`)
- **Utility Wrappers**: Provide additional functionality (`PreviousObservationWrapper`, `WeatherForecastingWrapper`)

Each wrapper implements the `@store_init_metadata` decorator to preserve configuration information for serialization and reproducibility.

Sources: [sinergym/utils/wrappers.py:27-44](), [sinergym/utils/wrappers.py:51-98](), [sinergym/utils/wrappers.py:862-929](), [sinergym/utils/wrappers.py:280-437]()

## Data Flow and Communication

The system uses a queue-based communication pattern to handle the asynchronous nature of building simulation while maintaining the synchronous Gymnasium interface.

```mermaid
sequenceDiagram
    participant User
    participant EplusEnv
    participant ModelJSON
    participant EnergyPlus
    participant Queues

    User->>EplusEnv: gym.make()
    EplusEnv->>ModelJSON: __init__()
    ModelJSON->>ModelJSON: adapt_building_to_config()
    
    User->>EplusEnv: reset()
    EplusEnv->>ModelJSON: set_episode_working_dir()
    EplusEnv->>EnergyPlus: start()
    EnergyPlus->>Queues: warmup_complete
    EnergyPlus->>Queues: obs_queue.put()
    Queues->>EplusEnv: obs_queue.get()
    EplusEnv->>User: observation, info

    User->>EplusEnv: step(action)
    EplusEnv->>Queues: act_queue.put()
    Queues->>EnergyPlus: act_queue.get()
    EnergyPlus->>EnergyPlus: set_actuator_value()
    EnergyPlus->>Queues: obs_queue.put()
    Queues->>EplusEnv: obs_queue.get()
    EplusEnv->>EplusEnv: reward_fn()
    EplusEnv->>User: observation, reward, terminated, truncated, info
```

**Communication Flow:**

1. **Initialization**: `EplusEnv` creates `ModelJSON` and `EnergyPlus` instances
2. **Episode Start**: Building model is configured and simulation thread starts
3. **Warmup Phase**: EnergyPlus completes initialization and signals readiness
4. **Timestep Loop**: Actions are sent via `act_queue`, observations received via `obs_queue`
5. **Episode End**: Simulation completes and resources are cleaned up

The queue-based design enables the synchronous Gymnasium interface to work with the asynchronous EnergyPlus simulation engine.

Sources: [sinergym/envs/eplus_env.py:231-328](), [sinergym/envs/eplus_env.py:333-429](), [sinergym/simulators/eplus.py:473-520](), [sinergym/simulators/eplus.py:521-580]()

## Configuration and Registration System

Sinergym uses a YAML-based configuration system to automatically register environments and manage their parameters. This system separates environment definition from code, making it easy to create new building-weather combinations.

```mermaid
graph TB
    subgraph "Configuration Processing"
        A["environment.yaml"] --> B["convert_conf_to_env_parameters()"]
        B --> C["parse_variables_settings()"]
        B --> D["parse_meters_settings()"]
        B --> E["parse_actuators_settings()"]
    end

    subgraph "Environment Registration"
        F["register_envs_from_yaml()"] --> G["gym.register()"]
        G --> H["Eplus-building-weather-continuous-v1"]
        G --> I["Eplus-building-weather-discrete-v1"]
        G --> J["Eplus-building-weather-stochastic-v1"]
    end

    subgraph "Runtime Environment Creation"
        K["gym.make()"] --> L["EplusEnv.__init__()"]
        L --> M["building_file"]
        L --> N["weather_files"]
        L --> O["action_space"]
        L --> P["variables"]
        L --> Q["reward_function"]
    end

    subgraph "Configuration Validation"
        R["_check_eplus_config()"] --> S["weather_files_exist"]
        R --> T["building_config_valid"]
        R --> U["action_space_compatible"]
    end
```

**Configuration Components:**

- **Building Specification**: Defines the epJSON building model and associated parameters
- **Weather Configuration**: Specifies weather files and optional variability settings
- **Variable Definitions**: Maps observation variables to EnergyPlus Output:Variable entries
- **Action Configuration**: Defines action spaces and actuator mappings
- **Reward Setup**: Configures reward function and its parameters

The registration system automatically creates multiple environment variants (continuous, discrete, stochastic) from a single configuration file, reducing code duplication and ensuring consistency.

Sources: [sinergym/__init__.py:89-145](), [sinergym/utils/common.py:483-550](), [sinergym/utils/common.py:415-481](), [sinergym/envs/eplus_env.py:673-750]()

---

