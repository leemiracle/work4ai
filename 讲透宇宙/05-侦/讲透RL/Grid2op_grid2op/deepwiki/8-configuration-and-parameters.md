<!-- source: DeepWiki mcp.deepwiki.com · repo Grid2op/grid2op · page 8 Configuration and Parameters · fetched 2026-11-13 -->

# Configuration and Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grid2op/Agent/agentWithConverter.py](grid2op/Agent/agentWithConverter.py)
- [grid2op/Agent/deltaRedispatchRandomAgent.py](grid2op/Agent/deltaRedispatchRandomAgent.py)
- [grid2op/Agent/doNothing.py](grid2op/Agent/doNothing.py)
- [grid2op/Agent/fromActionsListAgent.py](grid2op/Agent/fromActionsListAgent.py)
- [grid2op/Agent/mlAgent.py](grid2op/Agent/mlAgent.py)
- [grid2op/Agent/oneChangeThenNothing.py](grid2op/Agent/oneChangeThenNothing.py)
- [grid2op/Parameters.py](grid2op/Parameters.py)
- [grid2op/tests/test_AgentsFast.py](grid2op/tests/test_AgentsFast.py)
- [grid2op/tests/test_ObservationHazard_Maintenance.py](grid2op/tests/test_ObservationHazard_Maintenance.py)
- [grid2op/tests/test_RunnerFast.py](grid2op/tests/test_RunnerFast.py)
- [grid2op/tests/test_action_set_orig_state.py](grid2op/tests/test_action_set_orig_state.py)
- [grid2op/tests/test_action_set_orig_state_options.py](grid2op/tests/test_action_set_orig_state_options.py)
- [grid2op/tests/test_issue_396.py](grid2op/tests/test_issue_396.py)
- [grid2op/tests/test_soft_overflow_threshold.py](grid2op/tests/test_soft_overflow_threshold.py)
- [grid2op/typing_variables.py](grid2op/typing_variables.py)

</details>



This page covers Grid2Op's configuration and parameter system, which controls the behavior of power grid simulations and environments. The primary focus is on the `Parameters` class that defines game rules and simulation settings, as well as the typing system that ensures type safety across the codebase.

For information about environment creation and management, see [Environment Creation and Management](#3.1). For details about the core simulation loop, see [Core Environment System](#3).

## Overview

Grid2Op's configuration system centers around the `Parameters` class, which defines how the power grid simulation behaves. These parameters control critical aspects like thermal protection, action limitations, storage behavior, and simulation modes. The system also includes comprehensive type definitions to ensure proper data handling across all components.

The configuration system serves several key purposes:
- **Safety Controls**: Define when and how power lines are automatically disconnected due to overloads
- **Action Constraints**: Limit what actions agents can perform to maintain realistic operation
- **Simulation Modes**: Control whether to use AC or DC power flow approximations
- **Storage Behavior**: Configure initial conditions and loss characteristics for energy storage
- **Alert Systems**: Set timing parameters for alarms and security monitoring

## Parameters Class Architecture

```mermaid
graph TB
    subgraph "Parameter Categories"
        SAFETY["Safety & Protection<br/>• NO_OVERFLOW_DISCONNECTION<br/>• HARD_OVERFLOW_THRESHOLD<br/>• SOFT_OVERFLOW_THRESHOLD<br/>• NB_TIMESTEP_OVERFLOW_ALLOWED"]
        
        LIMITS["Action Limitations<br/>• MAX_SUB_CHANGED<br/>• MAX_LINE_STATUS_CHANGED<br/>• NB_TIMESTEP_COOLDOWN_LINE<br/>• NB_TIMESTEP_COOLDOWN_SUB"]
        
        SIMULATION["Simulation Control<br/>• ENV_DC<br/>• FORECAST_DC<br/>• ENV_DOES_REDISPATCHING<br/>• STOP_EP_IF_GEN_BREAK_CONSTRAINTS"]
        
        STORAGE["Storage Management<br/>• INIT_STORAGE_CAPACITY<br/>• ACTIVATE_STORAGE_LOSS<br/>• LIMIT_INFEASIBLE_CURTAILMENT_STORAGE_ACTION"]
        
        MONITORING["Alert & Monitoring<br/>• ALARM_BEST_TIME<br/>• ALARM_WINDOW_SIZE<br/>• ALERT_TIME_WINDOW<br/>• MAX_SIMULATE_PER_STEP"]
    end
    
    subgraph "Configuration Sources"
        JSON["JSON Files"]
        DICT["Python Dictionaries"]
        DEFAULT["Default Values"]
    end
    
    subgraph "Core Class"
        PARAMS["Parameters Class<br/>grid2op/Parameters.py"]
    end
    
    subgraph "Usage Context"
        ENV["Environment"]
        BACKEND["Backend"]
        RULES["Rules Checker"]
        CHRONICS["Chronics Handler"]
    end
    
    JSON --> PARAMS
    DICT --> PARAMS
    DEFAULT --> PARAMS
    
    PARAMS --> SAFETY
    PARAMS --> LIMITS
    PARAMS --> SIMULATION
    PARAMS --> STORAGE
    PARAMS --> MONITORING
    
    PARAMS --> ENV
    PARAMS --> BACKEND
    PARAMS --> RULES
    PARAMS --> CHRONICS
```

The `Parameters` class provides a centralized configuration system with methods for loading, validation, and serialization.

Sources: [grid2op/Parameters.py:15-202]()

## Core Parameter Categories

### Safety and Protection Parameters

These parameters control the automatic protection systems that disconnect power lines during dangerous conditions:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `NO_OVERFLOW_DISCONNECTION` | bool | False | Disable automatic line disconnection on overflow |
| `HARD_OVERFLOW_THRESHOLD` | float | 2.0 | Immediate disconnection threshold (multiple of thermal limit) |
| `SOFT_OVERFLOW_THRESHOLD` | float | 1.0 | Delayed protection threshold (multiple of thermal limit) |
| `NB_TIMESTEP_OVERFLOW_ALLOWED` | int | 2 | Steps allowed above soft threshold before disconnection |
| `NB_TIMESTEP_RECONNECTION` | int | 10 | Forced disconnection duration in timesteps |

The soft overflow threshold mechanism allows for more realistic protection behavior where lines aren't immediately disconnected at 100% capacity but rather after sustained overloads.

Sources: [grid2op/Parameters.py:24-68](), [grid2op/tests/test_soft_overflow_threshold.py:15-266]()

### Action Limitation Parameters

These parameters constrain agent actions to maintain realistic operation:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `MAX_SUB_CHANGED` | int | 1 | Maximum substations modifiable per timestep |
| `MAX_LINE_STATUS_CHANGED` | int | 1 | Maximum line status changes per timestep |
| `NB_TIMESTEP_COOLDOWN_LINE` | int | 0 | Cooldown period after line status change |
| `NB_TIMESTEP_COOLDOWN_SUB` | int | 0 | Cooldown period after substation modification |

These limitations prevent unrealistic rapid-fire changes that would be impossible in real power system operation.

Sources: [grid2op/Parameters.py:39-51](), [grid2op/Parameters.py:80-86]()

### Simulation Control Parameters

Control the accuracy and behavior of power flow calculations:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ENV_DC` | bool | False | Use DC approximation for environment power flow |
| `FORECAST_DC` | bool | False | Use DC approximation for forecast simulations (deprecated) |
| `ENV_DOES_REDISPATCHING` | bool | True | Environment handles redispatching vs backend |
| `STOP_EP_IF_GEN_BREAK_CONSTRAINTS` | bool | False | End episode on generator constraint violations |

The DC approximation trades accuracy for computational speed, useful for training phases or when high-speed simulation is required.

Sources: [grid2op/Parameters.py:69-201]()

## Configuration Loading and Validation

```mermaid
graph TD
    subgraph "Loading Sources"
        JSON_FILE["JSON File Path"]
        DICT_INPUT["Dictionary Input"]
        DEFAULT_VALS["Default Values"]
    end
    
    subgraph "Loading Methods"
        INIT_JSON["init_from_json()"]
        INIT_DICT["init_from_dict()"]
        CONSTRUCTOR["Parameters.__init__()"]
    end
    
    subgraph "Validation Process"
        TYPE_CHECK["Type Conversion<br/>dt_int, dt_float, dt_bool"]
        RANGE_CHECK["Range Validation<br/>check_valid()"]
        CONSISTENCY["Consistency Checks<br/>Threshold relationships"]
    end
    
    subgraph "Output"
        VALIDATED_PARAMS["Validated Parameters"]
        ERROR_HANDLING["Warning/Error Messages"]
    end
    
    JSON_FILE --> INIT_JSON
    DICT_INPUT --> INIT_DICT
    DEFAULT_VALS --> CONSTRUCTOR
    
    INIT_JSON --> TYPE_CHECK
    INIT_DICT --> TYPE_CHECK
    CONSTRUCTOR --> TYPE_CHECK
    
    TYPE_CHECK --> RANGE_CHECK
    RANGE_CHECK --> CONSISTENCY
    
    CONSISTENCY --> VALIDATED_PARAMS
    CONSISTENCY --> ERROR_HANDLING
```

The validation process ensures parameters are not only the correct type but also within valid ranges and maintain logical consistency.

Sources: [grid2op/Parameters.py:322-450](), [grid2op/Parameters.py:535-805]()

## Type System and Type Safety

Grid2Op includes comprehensive type definitions to ensure data integrity across the system:

### Core Type Definitions

```python
# Step information from env.step()
STEP_INFO_TYPING = Dict[Literal["disc_lines", "is_illegal", "is_ambiguous", ...], Any]

# Action dictionary representation
DICT_ACT_TYPING = Dict[Literal["set_line_status", "change_line_status", "set_bus", ...], Any]

# Reset options for env.reset()
RESET_OPTIONS_TYPING = Union[Dict[Literal["time serie id"], int], 
                            Dict[Literal["init state"], DICT_ACT_TYPING], ...]

# Grid object as dictionary
CLS_AS_DICT_TYPING = Dict[str, Union[int, str, np.ndarray, List[Union[int, str, float, bool]]]]
```

These type definitions provide IDE support, enable static type checking, and serve as documentation for expected data structures.

Sources: [grid2op/typing_variables.py:14-73]()

### Integration with Environment System

The configuration system integrates deeply with Grid2Op's core components:

```mermaid
graph LR
    subgraph "Parameter Flow"
        PARAMS["Parameters Instance"]
        ENV_INIT["Environment.__init__()"]
        ENV_RESET["Environment.reset()"]
        ENV_STEP["Environment.step()"]
    end
    
    subgraph "Affected Components"
        BACKEND["Backend Power Flow"]
        RULES["Rules Validation"]
        CHRONICS["Time Series Data"]
        REWARD["Reward Calculation"]
    end
    
    subgraph "Runtime Checks"
        OVERFLOW_CHECK["Overflow Detection"]
        ACTION_VALID["Action Validation"]
        COOLDOWN_TRACK["Cooldown Tracking"]
        SIMULATION_LIMIT["Simulation Limits"]
    end
    
    PARAMS --> ENV_INIT
    ENV_INIT --> ENV_RESET
    ENV_RESET --> ENV_STEP
    
    ENV_STEP --> BACKEND
    ENV_STEP --> RULES
    ENV_STEP --> CHRONICS
    ENV_STEP --> REWARD
    
    PARAMS --> OVERFLOW_CHECK
    PARAMS --> ACTION_VALID
    PARAMS --> COOLDOWN_TRACK
    PARAMS --> SIMULATION_LIMIT
```

Parameters influence every aspect of simulation behavior, from basic power flow calculations to complex protection system logic.

Sources: [grid2op/tests/test_ObservationHazard_Maintenance.py:117-135](), [grid2op/tests/test_AgentsFast.py:42-46]()

## Parameter Serialization and Persistence

The Parameters class provides comprehensive serialization support:

### JSON Configuration Files
```python
# Load from JSON file
params = Parameters.from_json("config.json")

# Save to JSON format
params_dict = params.to_dict()
with open("config.json", "w") as f:
    json.dump(params_dict, f)
```

### Dictionary Operations
```python
# Initialize from dictionary
config_dict = {
    "NO_OVERFLOW_DISCONNECTION": True,
    "MAX_SUB_CHANGED": 2,
    "HARD_OVERFLOW_THRESHOLD": 1.5
}
params = Parameters()
params.init_from_dict(config_dict)

# Export to dictionary
serialized = params.to_dict()
```

The serialization system handles type conversion and provides backward compatibility for parameter name changes.

Sources: [grid2op/Parameters.py:452-533]()

## Advanced Configuration Features

### Deprecated Parameter Handling
The system gracefully handles deprecated parameters like `FORECAST_DC`, issuing warnings while maintaining backward compatibility:

```python
# Deprecated parameter usage triggers warning
if "FORECAST_DC" in dict_:
    warnings.warn("The FORECAST_DC attributes is deprecated...")
```

### Dynamic Parameter Updates
Parameters can be modified at runtime through environment methods, allowing for adaptive simulation behavior based on training progress or experimental requirements.

### Environment-Specific Overrides
Different environment instances can use different parameter sets, enabling comparative studies and specialized training scenarios.

Sources: [grid2op/Parameters.py:372-380](), [grid2op/tests/test_action_set_orig_state_options.py:24-95]()

## Integration with Testing Framework

The parameter system is extensively tested across various scenarios:

- **Overflow behavior testing** with different threshold combinations
- **Action limitation validation** ensuring constraints are properly enforced  
- **Serialization roundtrip testing** to verify data integrity
- **Environment integration testing** across multiple backends
- **Edge case handling** for invalid parameter combinations

These tests ensure the configuration system remains reliable as Grid2Op evolves and provide examples of proper parameter usage.

Sources: [grid2op/tests/test_soft_overflow_threshold.py:30-265](), [grid2op/tests/test_RunnerFast.py:25-52](), [grid2op/tests/test_action_set_orig_state.py:46-185]()

---

