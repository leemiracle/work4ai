<!-- source: DeepWiki mcp.deepwiki.com · repo chris-chris/pysc2-examples · page 5 Environment Integration · fetched 2026-11-13 -->

# Environment Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/common.py](common/common.py)
- [common/vec_env/subproc_vec_env.py](common/vec_env/subproc_vec_env.py)
- [tests/scripted_test.py](tests/scripted_test.py)

</details>



This document covers how the pysc2-examples framework integrates with StarCraft II through the PySC2 library and manages multiple parallel environments for efficient reinforcement learning training. It explains the core environment abstractions, configuration systems, and the interface between RL algorithms and the StarCraft II game engine.

For detailed information about parallel environment management specifically, see [Parallel Environment Management](#5.1). For StarCraft II interface utilities and scripted logic, see [StarCraft II Interface and Utilities](#5.2).

## Environment Architecture Overview

The framework implements a multi-layered environment architecture that abstracts StarCraft II game interactions for RL training:

```mermaid
graph TD
    subgraph "RL Training Layer"
        ALG["RL Algorithms<br/>(A2C, DQN)"]
    end
    
    subgraph "Environment Abstraction Layer"
        SVE["SubprocVecEnv<br/>Parallel Environment Manager"]
        WORKER["worker() functions<br/>Process-level Environment Handlers"]
    end
    
    subgraph "PySC2 Integration Layer"
        SC2ENV["sc2_env.SC2Env<br/>Individual Environment Instance"]
        AIFMT["AgentInterfaceFormat<br/>Screen/Minimap Configuration"]
    end
    
    subgraph "StarCraft II Game Engine"
        SC2["StarCraft II Client<br/>Game Simulation"]
    end
    
    subgraph "Utilities Layer"
        COMMON["common.py utilities<br/>Action Construction & Observation Processing"]
    end
    
    ALG --> SVE
    SVE --> WORKER
    WORKER --> SC2ENV
    SC2ENV --> AIFMT
    SC2ENV --> SC2
    
    WORKER --> COMMON
    ALG --> COMMON
    
    style ALG fill:#e8f5e8
    style SVE fill:#fff3e0
    style SC2ENV fill:#e3f2fd
    style COMMON fill:#f3e5f5
```

Sources: [common/vec_env/subproc_vec_env.py:1-226](), [common/common.py:1-685](), [tests/scripted_test.py:1-55]()

## Core Environment Components

### SubprocVecEnv Class

The `SubprocVecEnv` class in [common/vec_env/subproc_vec_env.py:145-226]() serves as the primary environment manager for parallel training:

| Method | Purpose | Key Parameters |
|--------|---------|---------------|
| `__init__` | Initialize parallel environments | `nenvs`, `nscripts`, `map_name` |
| `step` | Execute actions across all environments | `actions` |
| `reset` | Reset all environments | None |
| `close` | Shutdown all worker processes | None |
| `action_spec` | Get action specifications | `base_actions` |

### Worker Process Architecture

Each environment runs in a separate process via the `worker` function [common/vec_env/subproc_vec_env.py:14-143](). The worker handles:

- Environment initialization with `sc2_env.SC2Env`
- Action execution and observation processing
- Episode reset and termination logic
- Inter-process communication via `Pipe`

```mermaid
sequenceDiagram
    participant "SubprocVecEnv" as SVE
    participant "Worker Process" as WP
    participant "SC2Env" as SC2
    participant "StarCraft II" as SCII
    
    SVE->>WP: "Send action via Pipe"
    WP->>SC2: "env.step(actions=[action])"
    SC2->>SCII: "Execute in game"
    SCII-->>SC2: "Game state update"
    SC2-->>WP: "TimeStep with observations/rewards"
    WP-->>SVE: "Processed observations via Pipe"
    
    Note over WP,SC2: "Worker processes observations:<br/>- Feature screen extraction<br/>- Control group tracking<br/>- Army count monitoring"
```

Sources: [common/vec_env/subproc_vec_env.py:14-143](), [common/vec_env/subproc_vec_env.py:170-180]()

## Environment Configuration

### Agent Interface Setup

Environment configuration is managed through `sc2_env.AgentInterfaceFormat` [common/vec_env/subproc_vec_env.py:16-21]():

```python
agent_format = sc2_env.AgentInterfaceFormat(
    feature_dimensions=sc2_env.Dimensions(
        screen=(32,32),
        minimap=(32,32)
    )
)
```

### SC2Env Parameters

The `sc2_env.SC2Env` initialization [common/vec_env/subproc_vec_env.py:23-26]() configures:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `agent_interface_format` | `[agent_format]` | Screen/minimap dimensions |
| `map_name` | Configurable | Game scenario (e.g., "DefeatZerglingsAndBanelings") |
| `step_mul` | `2` | Game steps per agent action |

Sources: [common/vec_env/subproc_vec_env.py:16-26](), [tests/scripted_test.py:30-41]()

## Observation Processing Pipeline

The framework extracts and processes multiple observation types from StarCraft II:

```mermaid
flowchart TD
    subgraph "Raw SC2 Observations"
        FS["feature_screen"]
        CG["control_groups"] 
        AA["available_actions"]
        PC["player_common"]
    end
    
    subgraph "Feature Extraction"
        PR["Player Relative<br/>(_PLAYER_RELATIVE)"]
        SEL["Selected Units<br/>(_SELECTED)"]
        AC["Army Count"]
        XY["Unit Positions<br/>(xy_per_marine)"]
    end
    
    subgraph "Processed Output"
        OBS["Observation Arrays<br/>(32x32 grids)"]
        META["Metadata<br/>(army_count, control_groups)"]
        INFO["Action Info<br/>(available_actions)"]
    end
    
    FS --> PR
    FS --> SEL
    PC --> AC
    CG --> XY
    
    PR --> OBS
    SEL --> OBS
    AC --> META
    CG --> META
    AA --> INFO
    
    style FS fill:#e3f2fd
    style OBS fill:#e8f5e8
    style META fill:#fff3e0
```

Sources: [common/vec_env/subproc_vec_env.py:70-80](), [common/vec_env/subproc_vec_env.py:118-131](), [common/common.py:8-16]()

## Action Execution Flow

The action system supports complex multi-step actions through a two-action pattern [common/vec_env/subproc_vec_env.py:41-69]():

1. **Primary Action (`action1`)**: Unit selection or control group operations
2. **Secondary Action (`action2`)**: Movement or attack commands

### Action Processing Logic

```mermaid
graph TD
    A["Receive Action Pair<br/>(action1, action2)"] --> B["Execute action1<br/>env.step(actions=[action1])"]
    B --> C["Check Movement Conditions<br/>(action2 length, coordinates)"]
    C --> D{"Move Action Valid?<br/>(331 in available_actions)"}
    D -->|Yes| E["Execute action2<br/>env.step(actions=[action2])"]
    D -->|No| F["Skip Secondary Action"]
    E --> G["Aggregate Rewards<br/>reward += result.reward"]
    F --> G
    G --> H["Process Observations<br/>Extract features & metadata"]
    H --> I["Return Complete State<br/>(obs, reward, done, info, ...)"]
    
    style A fill:#e3f2fd
    style G fill:#e8f5e8
    style I fill:#fff3e0
```

Sources: [common/vec_env/subproc_vec_env.py:41-69](), [common/vec_env/subproc_vec_env.py:62-68]()

## Environment Lifecycle Management

### Initialization and Reset

The environment lifecycle includes sophisticated unit management through the `common.init()` function [common/common.py:34-127]():

| Phase | Operations | Purpose |
|-------|------------|---------|
| **Unit Discovery** | Extract friendly unit positions | Identify controllable units |
| **Control Group Assignment** | Create groups of 1 unit each | Enable individual unit control |
| **Position Tracking** | Store `xy_per_marine` mapping | Track unit locations |

### Episode Management

Episodes automatically reset when `done = True` [common/vec_env/subproc_vec_env.py:81-90](), triggering:
- Environment reset via `env.reset()`
- Control group reinitialization
- Position tracking reset

Sources: [common/vec_env/subproc_vec_env.py:81-90](), [common/common.py:34-127](), [common/common.py:418-434]()

## Error Handling and Robustness

The system implements several robustness mechanisms:

### Control Group Validation

The `common.check_group_list()` function [common/common.py:418-434]() validates control group integrity by comparing:
- Individual group unit counts
- Total army count from `player_common.army_count`

### Exception Handling

Worker processes include try-catch blocks [common/vec_env/subproc_vec_env.py:63-68]() to handle:
- Invalid action execution
- Communication failures
- Environment state inconsistencies

Sources: [common/common.py:418-434](), [common/vec_env/subproc_vec_env.py:63-68]()

---

