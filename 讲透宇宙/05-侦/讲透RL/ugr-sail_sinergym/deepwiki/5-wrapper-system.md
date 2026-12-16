<!-- source: DeepWiki mcp.deepwiki.com · repo ugr-sail/sinergym · page 5 Wrapper System · fetched 2026-12-07 -->

# Wrapper System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/pages/environments.rst](docs/source/pages/environments.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.LoggerWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.LoggerWrapper.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.MultiObjectiveReward.rst](docs/source/pages/modules/sinergym.utils.wrappers.MultiObjectiveReward.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.MultiObsWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.MultiObsWrapper.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.NormalizeObservation.rst](docs/source/pages/modules/sinergym.utils.wrappers.NormalizeObservation.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.OfficeGridStorageSmoothingActionConstraintsWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.OfficeGridStorageSmoothingActionConstraintsWrapper.rst)
- [docs/source/pages/wrappers.rst](docs/source/pages/wrappers.rst)
- [pyproject.toml](pyproject.toml)
- [sinergym/envs/eplus_env.py](sinergym/envs/eplus_env.py)
- [sinergym/utils/wrappers.py](sinergym/utils/wrappers.py)
- [sinergym/version.txt](sinergym/version.txt)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_env.py](tests/test_env.py)
- [tests/test_wrapper.py](tests/test_wrapper.py)

</details>



## Purpose and Scope

This document covers Sinergym's wrapper system, which provides a modular architecture for extending and modifying environment behavior. The wrapper system allows users to transform observations, actions, and rewards, add logging capabilities, and implement custom functionality without modifying the core environment. 

For information about the core environment implementation, see [Environment System (EplusEnv)](#3.1). For details about specific wrapper configurations and usage examples, see [Available Wrappers](#5.1).

## Architecture Overview

Sinergym's wrapper system is built on Gymnasium's wrapper architecture, providing a layered approach where each wrapper can modify environment behavior while maintaining the standard Gymnasium interface. The system supports multiple wrapper categories that can be combined in different orders to achieve complex functionality.

### Wrapper Categories and Flow

```mermaid
graph TD
    subgraph "Action Processing Flow"
        A["Agent Action"] --> B["NormalizeAction"]
        B --> C["DiscretizeEnv"]
        C --> D["IncrementalWrapper"]
        D --> E["Core Environment"]
    end
    
    subgraph "Observation Processing Flow"
        E --> F["DatetimeWrapper"]
        F --> G["PreviousObservationWrapper"]
        G --> H["WeatherForecastingWrapper"]
        H --> I["NormalizeObservation"]
        I --> J["ReduceObservationWrapper"]
        J --> K["MultiObsWrapper"]
        K --> L["Agent Observation"]
    end
    
    subgraph "Logging and Monitoring"
        M["LoggerWrapper"] 
        N["CSVLogger"]
        O["WandBLogger"]
        M --> N
        M --> O
    end
    
    subgraph "Reward Processing"
        P["MultiObjectiveReward"]
        Q["EnergyCostWrapper"]
    end
```

Sources: [sinergym/utils/wrappers.py:1-2000](), [docs/source/pages/wrappers.rst:1-252]()

### Wrapper Inheritance Hierarchy

```mermaid
graph TD
    A["gym.Wrapper"] --> B["BaseLoggerWrapper"]
    A --> C["MultiObsWrapper"]
    A --> D["NormalizeObservation"]
    A --> E["WeatherForecastingWrapper"]
    A --> F["EnergyCostWrapper"]
    A --> G["MultiObjectiveReward"]
    A --> H["ReduceObservationWrapper"]
    A --> I["VariabilityContextWrapper"]
    
    J["gym.ObservationWrapper"] --> K["DatetimeWrapper"]
    J --> L["PreviousObservationWrapper"]
    J --> M["DeltaTempWrapper"]
    
    N["gym.ActionWrapper"] --> O["IncrementalWrapper"]
    N --> P["NormalizeAction"]
    N --> Q["DiscretizeEnv"]
    N --> R["DiscreteIncrementalWrapper"]
    
    B --> S["LoggerWrapper"]
    B --> T["CSVLogger"]
    B --> U["WandBLogger"]
```

Sources: [sinergym/utils/wrappers.py:52-856](), [sinergym/utils/wrappers.py:862-1500]()

## Core Wrapper Components

### Metadata Storage System

The wrapper system includes a metadata storage mechanism that preserves initialization parameters for each wrapper layer.

```mermaid
graph LR
    A["@store_init_metadata"] --> B["Decorator Function"]
    B --> C["Captures __init__ Parameters"]
    C --> D["Stores in __metadata__"]
    D --> E["Excludes 'self' and 'env'"]
```

The `store_init_metadata` decorator automatically captures wrapper initialization parameters, enabling environment serialization and configuration management.

Sources: [sinergym/utils/wrappers.py:27-44]()

### Observation Transformation Wrappers

#### DatetimeWrapper
Transforms temporal variables into more useful representations for machine learning models.

| Original Variable | Transformed Variables | Description |
|-------------------|----------------------|-------------|
| `day_of_month` | `is_weekend` | Boolean indicator for weekends |
| `hour` | `hour_cos`, `hour_sin` | Sine/cosine encoding of hour |
| `month` | `month_cos`, `month_sin` | Sine/cosine encoding of month |

Sources: [sinergym/utils/wrappers.py:52-134]()

#### PreviousObservationWrapper
Augments current observations with values from the previous timestep for specified variables.

```mermaid
graph LR
    A["Current Observation"] --> B["PreviousObservationWrapper"]
    C["Previous Values Storage"] --> B
    B --> D["Combined Observation"]
    B --> E["Update Previous Values"]
```

Sources: [sinergym/utils/wrappers.py:139-198]()

#### MultiObsWrapper
Maintains a history queue of observations and can return either flattened or stacked representations.

Sources: [sinergym/utils/wrappers.py:203-276]()

### Action Transformation Wrappers

#### IncrementalWrapper
Converts absolute action values to incremental changes relative to current setpoint values.

```mermaid
graph LR
    A["Agent Action"] --> B["Round to Step Values"]
    B --> C["Add to Current Values"]
    C --> D["Update Current Values"]
    D --> E["Send to Environment"]
```

The wrapper uses a `values_definition` dictionary mapping variable names to `(delta, step)` tuples that define increment ranges and precision.

Sources: [sinergym/utils/wrappers.py:863-1000]()

#### DiscretizeEnv
Maps discrete action spaces to continuous values using user-defined action mapping functions.

Sources: [sinergym/utils/wrappers.py:1148-1300]()

### Normalization Wrappers

#### NormalizeObservation
Implements dynamic normalization with extended functionality beyond Gymnasium's base implementation.

Key features:
- **Dynamic Calibration**: Uses `RunningMeanStd` for online statistics
- **Persistence**: Saves calibration data to files
- **Controllable Updates**: Can enable/disable calibration updates
- **File-based Initialization**: Can load calibration from saved files

```mermaid
graph TD
    A["Raw Observation"] --> B["Update Running Stats"]
    B --> C["Normalize: (obs - mean) / std"]
    C --> D["Return Normalized"]
    B --> E["Save Calibration Files"]
```

Sources: [sinergym/utils/wrappers.py:281-438]()

### Environmental Data Wrappers

#### WeatherForecastingWrapper
Incorporates future weather predictions into observations using configurable forecast horizons and variability models.

```mermaid
graph LR
    A["Current Time"] --> B["Calculate Forecast Indices"]
    B --> C["Extract Weather Data"]
    C --> D["Apply OU Noise (Optional)"]
    D --> E["Flatten and Append"]
```

Configuration parameters:
- `n`: Number of forecast steps
- `delta`: Time interval between forecasts  
- `columns`: Weather variables to include
- `forecast_variability`: Ornstein-Uhlenbeck noise parameters

Sources: [sinergym/utils/wrappers.py:441-598]()

#### EnergyCostWrapper
Adds real-time energy cost information to observations and optionally applies variability using Ornstein-Uhlenbeck processes.

Sources: [sinergym/utils/wrappers.py:601-765]()

## Logging System Integration

### Logger Wrapper Architecture

```mermaid
graph TD
    A["BaseLoggerWrapper"] --> B["Abstract Methods"]
    B --> C["calculate_custom_metrics()"]
    B --> D["get_episode_summary()"]
    
    A --> E["LoggerWrapper"]
    E --> F["Default Implementation"]
    F --> G["Episode Metrics"]
    F --> H["Custom Variables"]
    
    A --> I["CSVLogger"]
    A --> J["WandBLogger"]
    
    K["LoggerStorage"] --> E
    K --> I
    K --> J
```

The logging system uses a `LoggerStorage` instance to collect interaction data, with specialized wrappers for different output formats.

Sources: [sinergym/utils/wrappers.py:1800-2000]()

### Default Logger Metrics

The `LoggerWrapper` generates comprehensive episode summaries including:

| Metric Category | Examples |
|----------------|----------|
| **Reward Statistics** | `mean_reward`, `std_reward`, `mean_reward_comfort_term` |
| **Comfort Metrics** | `mean_abs_comfort_penalty`, `temperature_violation` |
| **Energy Metrics** | `mean_power_demand`, `cumulative_power_demand` |
| **Episode Info** | `length(timesteps)`, `time_elapsed(hours)`, `terminated` |

Sources: [tests/conftest.py:588-630]()

## Wrapper Combination and Ordering

The order of wrapper application is critical as each wrapper transforms the input/output of the next layer. Common patterns include:

1. **Action Processing**: `NormalizeAction` → `DiscretizeEnv` → `IncrementalWrapper`
2. **Observation Enhancement**: `DatetimeWrapper` → `WeatherForecastingWrapper` → `NormalizeObservation`
3. **Logging Chain**: `LoggerWrapper` → `CSVLogger` → `WandBLogger`

```mermaid
graph LR
    A["Core Environment"] --> B["Observation Wrappers"]
    B --> C["Action Wrappers"] 
    C --> D["Logging Wrappers"]
    D --> E["Agent Interface"]
```

Sources: [tests/conftest.py:633-658](), [tests/test_wrapper.py:1-1500]()

## Specialized Wrappers

### MultiObjectiveReward
Converts single scalar rewards to multi-dimensional reward vectors for multi-objective optimization scenarios.

### ReduceObservationWrapper  
Selectively removes observation variables while preserving them in the info dictionary for monitoring purposes.

### VariabilityContextWrapper
Introduces dynamic context changes during episodes based on configurable probability distributions and timing constraints.

Sources: [sinergym/utils/wrappers.py:1600-2000]()

---

