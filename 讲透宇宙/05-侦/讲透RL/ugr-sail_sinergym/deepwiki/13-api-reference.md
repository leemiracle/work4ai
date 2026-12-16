<!-- source: DeepWiki mcp.deepwiki.com · repo ugr-sail/sinergym · page 13 API Reference · fetched 2026-12-07 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/pages/modules/sinergym.utils.wrappers.LoggerWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.LoggerWrapper.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.MultiObjectiveReward.rst](docs/source/pages/modules/sinergym.utils.wrappers.MultiObjectiveReward.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.MultiObsWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.MultiObsWrapper.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.NormalizeObservation.rst](docs/source/pages/modules/sinergym.utils.wrappers.NormalizeObservation.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.OfficeGridStorageSmoothingActionConstraintsWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.OfficeGridStorageSmoothingActionConstraintsWrapper.rst)
- [sinergym/utils/constants.py](sinergym/utils/constants.py)

</details>



This document provides complete API documentation for all public modules, classes, and functions in Sinergym. It serves as a technical reference for developers integrating Sinergym into their applications or extending its functionality.

For usage examples and tutorials, see [Examples and Tutorials](#11). For information about contributing to the codebase, see [Development and Contributing](#12). For architectural concepts and how components work together, see [Core Architecture](#3).

## Module Structure Overview

Sinergy provides APIs organized into several main modules, each serving specific functionality within the building energy simulation framework.

### High-Level API Organization

```mermaid
graph TB
    subgraph "sinergym"
        A["envs/"] --> A1["EplusEnv"]
        A --> A2["ModelJSON"]
        
        B["utils/"] --> B1["wrappers/"]
        B --> B2["rewards/"]
        B --> B3["controllers/"]
        B --> B4["constants.py"]
        B --> B5["common.py"]
        B --> B6["config.py"]
        
        C["callbacks/"] --> C1["LoggerEvalCallback"]
        C --> C2["WandBCallback"]
        
        D["data/"] --> D1["buildings/"]
        D --> D2["weather/"]
        D --> D3["default_configuration/"]
    end
    
    subgraph "Entry Points"
        E["gym.make()"]
        F["sinergym.make()"]
    end
    
    E --> A1
    F --> A1
    B1 --> A1
    B2 --> A1
    B3 --> A1
    C1 --> A1
    
    style A1 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style B1 fill:#f0f8ff,stroke:#333,stroke-width:1px
    style B2 fill:#f0f8ff,stroke:#333,stroke-width:1px
```

Sources: Architectural diagrams from context, inferred from system design

### Core API Classes and Relationships

```mermaid
classDiagram
    class EplusEnv {
        +reset() 
        +step(action)
        +close()
        +render()
        +observation_space
        +action_space
        -simulator_thread
        -observation_queue
        -action_queue
    }
    
    class ModelJSON {
        +adapt_variables_to_cfg_and_building()
        +adapt_building_to_config()
        +set_experiment_working_dir()
        +apply_weather()
        +save_building_model()
    }
    
    class BaseWrapper {
        +step(action)
        +reset()
        +close()
        +class_name()
    }
    
    class LoggerWrapper {
        +get_episode_summary()
        +calculate_custom_metrics()
    }
    
    class NormalizeObservation {
        +normalize(obs)
        +set_mean(mean)
        +set_var(var)
    }
    
    class MultiObsWrapper {
        +step(action)
        +reset()
    }
    
    class BaseReward {
        +__call__(observation)
        +calculate()
    }
    
    class BaseController {
        +act(observation)
    }
    
    EplusEnv ||--|| ModelJSON : uses
    BaseWrapper ||--|| EplusEnv : wraps
    LoggerWrapper --|> BaseWrapper
    NormalizeObservation --|> BaseWrapper  
    MultiObsWrapper --|> BaseWrapper
    BaseReward ||--|| EplusEnv : calculates_rewards_for
    BaseController ||--|| EplusEnv : controls
```

Sources: [docs/source/pages/modules/sinergym.utils.wrappers.LoggerWrapper.rst:1-49](), [docs/source/pages/modules/sinergym.utils.wrappers.NormalizeObservation.rst:1-54](), [docs/source/pages/modules/sinergym.utils.wrappers.MultiObsWrapper.rst:1-47]()

## Core Environment API

The `sinergym.envs` module contains the main environment classes that implement the Gymnasium interface for building energy simulation.

### EplusEnv Class

The primary environment class implementing the Gymnasium interface with EnergyPlus simulation backend.

**Key Methods:**
- `reset(seed=None, options=None) -> Tuple[observation, info]` - Reset environment to initial state
- `step(action) -> Tuple[observation, reward, terminated, truncated, info]` - Execute one simulation step
- `close() -> None` - Clean up simulation resources
- `render(mode='human') -> None` - Render environment state

**Key Properties:**
- `observation_space: gym.Space` - Observation space definition
- `action_space: gym.Space` - Action space definition  
- `simulator_thread: Thread` - EnergyPlus simulation thread
- `obs_queue: Queue` - Queue for receiving observations from simulator

**Integration Points:**
- Uses `ModelJSON` for building model management
- Communicates with EnergyPlus via Python API
- Supports wrapper composition for extended functionality

### ModelJSON Class

Manages building model configuration and adaptation for different simulation scenarios.

**Key Methods:**
- `adapt_variables_to_cfg_and_building(configuration)` - Adapt variables based on configuration
- `adapt_building_to_config(building_file, config)` - Modify building model according to config
- `set_experiment_working_dir(parent_dir, env_name)` - Set up simulation directory structure
- `apply_weather(weather_file)` - Apply weather data to building model
- `save_building_model(output_path)` - Save modified building model

**Configuration Integration:**
- Reads YAML configuration files
- Modifies `.epJSON` building models
- Handles weather data integration

Sources: Inferred from architectural context and system design patterns

## Wrapper System API

The `sinergym.utils.wrappers` module provides a comprehensive wrapper system for extending environment functionality.

### Base Wrapper Interface

All wrappers inherit from a common base providing standard interface methods.

**Common Methods:**
- `step(action) -> Tuple[observation, reward, terminated, truncated, info]`
- `reset(**kwargs) -> Tuple[observation, info]`
- `close() -> None`
- `class_name() -> str` - Return wrapper class name
- `get_wrapper_attr(name)` - Get attribute from wrapped environment
- `set_wrapper_attr(name, value)` - Set attribute on wrapped environment

### Data Transformation Wrappers

#### NormalizeObservation

Normalizes observations using running mean and variance.

**Key Methods:**
- `normalize(obs) -> np.ndarray` - Apply normalization to observations
- `set_mean(mean) -> None` - Set normalization mean
- `set_var(var) -> None` - Set normalization variance
- `activate_update() -> None` - Enable statistics updates
- `deactivate_update() -> None` - Disable statistics updates

**Properties:**
- `mean: np.ndarray` - Current mean values
- `var: np.ndarray` - Current variance values

#### MultiObsWrapper

Provides multiple observation formats simultaneously.

**Functionality:**
- Returns observations in multiple formats (raw, normalized, etc.)
- Configurable observation combinations
- Maintains separate observation spaces for each format

### Monitoring Wrappers

#### LoggerWrapper

Comprehensive logging and episode tracking functionality.

**Key Methods:**
- `get_episode_summary() -> Dict` - Get summary statistics for completed episode
- `calculate_custom_metrics(data) -> Dict` - Calculate custom performance metrics

**Tracked Metrics:**
- Energy consumption patterns
- Comfort violations
- Control actions taken
- Environmental conditions

#### Custom Action Constraint Wrappers

##### OfficeGridStorageSmoothingActionConstraintsWrapper

Specialized wrapper for office building with energy storage systems.

**Functionality:**
- Implements smoothing constraints on storage charging/discharging
- Enforces physical limits on energy storage operations
- Optimizes grid interaction patterns

**Key Methods:**
- `action(action) -> np.ndarray` - Apply constraints to raw actions

Sources: [docs/source/pages/modules/sinergym.utils.wrappers.NormalizeObservation.rst:1-54](), [docs/source/pages/modules/sinergym.utils.wrappers.LoggerWrapper.rst:1-49](), [docs/source/pages/modules/sinergym.utils.wrappers.MultiObsWrapper.rst:1-47](), [docs/source/pages/modules/sinergym.utils.wrappers.OfficeGridStorageSmoothingActionConstraintsWrapper.rst:1-47]()

## Reward Functions API

The `sinergym.utils.rewards` module provides various reward calculation strategies for different optimization objectives.

### MultiObjectiveReward

Combines multiple reward objectives with configurable weights.

**Key Methods:**
- `__call__(observation) -> float` - Calculate combined reward
- `set_weights(weights) -> None` - Update objective weights

**Supported Objectives:**
- Energy efficiency optimization
- Thermal comfort maintenance  
- Grid interaction optimization
- Economic cost minimization

**Configuration:**
- Supports linear and non-linear objective combinations
- Configurable penalty functions for constraint violations
- Dynamic weight adjustment during training

Sources: [docs/source/pages/modules/sinergym.utils.wrappers.MultiObjectiveReward.rst:1-47]()

## Controllers API

The `sinergym.utils.controllers` module provides rule-based and intelligent control strategies.

### Base Controller Interface

**Abstract Methods:**
- `act(observation) -> action` - Generate control action based on observation

### Rule-Based Controllers

**Available Controllers:**
- Random controllers for baseline comparison
- Zone-based temperature controllers
- Schedule-based controllers
- Setpoint controllers with dead bands

**Common Patterns:**
- Observation-to-action mapping functions
- Configurable control parameters
- Integration with building-specific logic

Sources: Inferred from architectural context and control system design patterns

## Utilities and Constants API

The `sinergym.utils.constants` module provides system-wide constants and discrete action mappings.

### Global Constants

**Path Constants:**
- `PKG_DATA_PATH: str` - Path to package data directory
- `CWD: str` - Current working directory

**Simulation Constants:**
- `WEEKDAY_ENCODING: Dict[str, int]` - Weekday name to number mapping
- `YEAR: int` - Default simulation start year (1991)

**Logging Constants:**
- `LOG_*_LEVEL: str` - Logging levels for different components
- `LOG_FORMAT: str` - Standard log message format

### Discrete Action Functions

Pre-defined discrete action mappings for different building types.

#### Building-Specific Functions

**Available Functions:**
- `DEFAULT_5ZONE_DISCRETE_FUNCTION(action: int) -> np.ndarray`
- `DEFAULT_DATACENTER_DISCRETE_FUNCTION(action: int) -> np.ndarray`  
- `DEFAULT_WAREHOUSE_DISCRETE_FUNCTION(action: int) -> np.ndarray`
- `DEFAULT_OFFICE_DISCRETE_FUNCTION(action: int) -> np.ndarray`
- `DEFAULT_OFFICEGRID_DISCRETE_FUNCTION(action: int) -> np.ndarray`
- `DEFAULT_SHOP_DISCRETE_FUNCTION(action: int) -> np.ndarray`

**Function Signature Pattern:**
```python
def discrete_function(action: int) -> np.ndarray:
    """Convert discrete action index to continuous action values.
    
    Args:
        action: Discrete action index (0-9 typically)
        
    Returns:
        Continuous action array for building controls
    """
```

**Example Action Mappings (5Zone):**
- Action 0: `[12, 30]` - Heating=12°C, Cooling=30°C
- Action 9: `[21, 23.25]` - Heating=21°C, Cooling=23.25°C

#### Special Functions

**Radiant System Function:**
- `DEFAULT_RADIANT_DISCRETE_FUNCTION(action: np.ndarray) -> np.ndarray`
- Applies temperature offset to radiant control systems

Sources: [sinergym/utils/constants.py:1-228]()

## Configuration API

Environment configuration system using YAML files and programmatic interfaces.

### Configuration Structure

**Key Configuration Sections:**
- Building model specifications
- Weather data sources  
- Action/observation variable definitions
- Reward function parameters
- Wrapper configurations

### Programmatic Configuration

**Key Functions:**
- Configuration loading and validation
- Dynamic configuration modification
- Environment registration with custom configs

Sources: Inferred from system architecture and configuration management patterns

## Entry Points and Registration

### Gymnasium Integration

**Standard Interface:**
```python
import gymnasium as gym
env = gym.make('Sinergym-5zone-v0')
```

**Custom Environment Creation:**
```python
import sinergym
env = sinergym.make(
    env_id='custom-building-v0',
    config_params={...}
)
```

### Available Environment IDs

Pre-registered environments for different building types:
- `Sinergym-5zone-*` - Five zone building variants
- `Sinergym-datacenter-*` - Data center environments  
- `Sinergym-warehouse-*` - Warehouse building variants
- `Sinergym-office-*` - Office building environments
- `Sinergym-shop-*` - Retail/shop building variants

Sources: Inferred from constants and building type patterns in [sinergym/utils/constants.py:38-228]()