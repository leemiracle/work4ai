<!-- source: DeepWiki mcp.deepwiki.com · repo AVSLab/bsk_rl · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [docs/source/publications.rst](docs/source/publications.rst)
- [docs/source/release_notes.rst](docs/source/release_notes.rst)
- [pyproject.toml](pyproject.toml)
- [src/bsk_rl/__init__.py](src/bsk_rl/__init__.py)
- [src/bsk_rl/gym.py](src/bsk_rl/gym.py)
- [tests/unittest/test_gym_env.py](tests/unittest/test_gym_env.py)

</details>



BSK-RL is a Python package that provides Gymnasium and PettingZoo environments for spacecraft autonomy research. It wraps the Basilisk spacecraft simulation framework to create high-fidelity, computationally efficient reinforcement learning environments for spacecraft tasking, scheduling, and control problems.

**Scope**: This page introduces the purpose, architecture, and core components of BSK-RL. For installation instructions, see [Installation and Setup](#1.1). For a quick start tutorial, see [Quick Start Guide](#1.2). For detailed architectural information, see [Architecture Overview](#1.3).

---

## What is BSK-RL?

BSK-RL (Basilisk + Reinforcement Learning) enables researchers to:
- Define spacecraft tasking environments with configurable satellites, targets, and mission objectives
- Train RL agents using standard APIs (Gymnasium for single-agent, PettingZoo for multi-agent)
- Leverage high-fidelity spacecraft dynamics and flight software models from Basilisk
- Scale to distributed training with Ray RLlib integration

The package is designed for spacecraft autonomy researchers who need realistic simulation environments without building simulation infrastructure from scratch.

**Sources:** [docs/source/index.rst:16-24](), [pyproject.toml:12-12]()

---

## Package Structure

BSK-RL is organized into modular subsystems that can be configured independently. The following diagram shows the primary modules and their locations in the codebase:

```mermaid
graph TB
    subgraph "bsk_rl Package"
        INIT["__init__.py<br/>Package Exports"]
        
        subgraph "Environment Layer<br/>src/bsk_rl/"
            GYM["gym.py<br/>GeneralSatelliteTasking<br/>SatelliteTasking<br/>ConstellationTasking"]
        end
        
        subgraph "Agent Layer<br/>src/bsk_rl/sats/"
            SATS["satellite.py<br/>Satellite (base)<br/>AccessSatellite<br/>ImagingSatellite"]
        end
        
        subgraph "State Interface<br/>src/bsk_rl/"
            OBS["obs/<br/>Observation components"]
            ACT["act/<br/>Action components"]
        end
        
        subgraph "Data & Reward<br/>src/bsk_rl/data/"
            DATA["data.py<br/>Data, DataStore<br/>GlobalReward"]
            REWARDS["Reward implementations<br/>UniqueImageReward<br/>RSOInspectionReward"]
        end
        
        subgraph "Simulation Backend<br/>src/bsk_rl/sim/"
            SIM["simulator.py<br/>Simulator"]
            DYN["dyn/<br/>DynamicsModel types"]
            FSW["fsw/<br/>FSWModel types"]
            WORLD["world.py<br/>WorldModel types"]
        end
        
        subgraph "Mission Context<br/>src/bsk_rl/"
            SCENE["scene/<br/>Scenario<br/>Targets"]
            COMM["comm/<br/>CommunicationMethod"]
        end
        
        subgraph "Utilities<br/>src/bsk_rl/utils/"
            UTILS["orbital.py<br/>functional.py<br/>TrajectorySimulator"]
        end
    end
    
    INIT --> GYM
    GYM --> SATS
    GYM --> SIM
    GYM --> SCENE
    GYM --> DATA
    GYM --> COMM
    
    SATS --> OBS
    SATS --> ACT
    SATS --> DYN
    SATS --> FSW
    SATS --> DATA
    
    SIM --> DYN
    SIM --> FSW
    SIM --> WORLD
    
    DATA --> REWARDS
```

**Key modules:**
- **`gym.py`**: Environment classes implementing Gymnasium/PettingZoo APIs
- **`sats/`**: Satellite agent definitions with observation and action specifications
- **`obs/`** and **`act/`**: Modular observation and action components
- **`data/`**: Data logging and reward calculation
- **`sim/`**: Basilisk simulation orchestration and model wrappers
- **`scene/`**: Mission scenarios and target generation
- **`comm/`**: Inter-satellite communication for multi-agent scenarios
- **`utils/`**: Orbital mechanics utilities and trajectory propagation

**Sources:** [src/bsk_rl/__init__.py:1-31](), [src/bsk_rl/gym.py:1-22]()

---

## Core Components

BSK-RL consists of five primary architectural layers:

### 1. Environment Layer

Three environment classes provide standard RL interfaces:
- **`GeneralSatelliteTasking`**: Base class for multi-satellite environments, implements Gymnasium `Env`
- **`SatelliteTasking`**: Single-satellite specialization with simplified observation/action spaces
- **`ConstellationTasking`**: Multi-agent environment implementing PettingZoo `ParallelEnv`

All three inherit common functionality for simulation management, reset procedures, and step execution.

**Detailed documentation:** See [Gymnasium Environments](#2)

**Sources:** [src/bsk_rl/gym.py:53-549]()

### 2. Satellite Agents

Satellites are the primary entities in the system. Each satellite composes:
- **Dynamics model** (`dyn_type`): Physics simulation (orbit, attitude, power, thermal, etc.)
- **FSW model** (`fsw_type`): Flight software for actuator control and task execution
- **Observation builder** (`observation_spec`): Defines what state information is visible to the agent
- **Action builder** (`action_spec`): Defines what commands the agent can issue

Satellite types include `Satellite` (base), `AccessSatellite` (opportunity tracking), and `ImagingSatellite` (imaging tasks).

**Detailed documentation:** See [Satellite Agents](#3)

**Sources:** [src/bsk_rl/gym.py:139-141]()

### 3. Observation and Action Systems

The observation and action systems use a modular, compositional design:
- **Observations**: Lists of `Observation` components aggregate state information (e.g., `SatProperties`, `OpportunityProperties`, `Eclipse`)
- **Actions**: Lists of `Action` components define available commands (e.g., `Charge`, `Image`, `Downlink`, `ImpulsiveThrust`)

This modularity allows easy customization of agent interfaces without modifying satellite code.

**Detailed documentation:** See [Observation System](#4) and [Action System](#5)

**Sources:** [src/bsk_rl/gym.py:76-128]()

### 4. Data and Reward System

The data tracking and reward system operates at two levels:
- **`DataStore`**: Per-satellite data logging that tracks state changes between simulation steps
- **`GlobalReward`**: Scenario-level reward orchestrator that aggregates data from all satellites and computes rewards

This separation enables complex multi-objective, multi-agent reward functions.

**Detailed documentation:** See [Reward and Data System](#6)

**Sources:** [src/bsk_rl/gym.py:184-193]()

### 5. Simulation Backend

The `Simulator` class orchestrates Basilisk simulation:
- Creates and manages Basilisk `SimBaseClass` instance
- Integrates satellite dynamics and FSW models
- Configures `WorldModel` for environmental effects (gravity, atmosphere, eclipse)
- Propagates physics at each step

**Detailed documentation:** See [Simulation Backend](#7)

**Sources:** [src/bsk_rl/gym.py:353-361]()

---

## Environment Workflow

The following diagram illustrates how components interact during a typical training episode:

```mermaid
sequenceDiagram
    participant User as "RL Algorithm"
    participant Env as "GeneralSatelliteTasking"
    participant Sat as "Satellite"
    participant Sim as "Simulator<br/>(Basilisk)"
    participant Reward as "GlobalReward"
    
    Note over User,Reward: Episode Initialization
    User->>Env: env.reset(seed)
    Env->>Env: _generate_world_args()
    Env->>Sat: generate_sat_args(utc_init)
    Env->>Reward: create_data_store(satellite)
    Env->>Sim: new Simulator(satellites, world)
    Sim->>Sim: Initialize Basilisk models
    Env->>Sat: reset_post_sim_init()
    Sat->>Sat: Calculate opportunities
    Env->>Sat: get_obs()
    Sat-->>User: initial observation
    
    Note over User,Reward: Training Loop
    loop Until Done
        User->>Env: env.step(actions)
        Env->>Sat: set_action(action)
        Sat->>Sat: Configure FSW for task
        Env->>Sim: run()
        Sim->>Sim: Propagate Basilisk physics
        Env->>Sat: data_store.update_from_logs()
        Sat->>Sat: Compare old vs new state
        Sat-->>Env: new_data
        Env->>Reward: reward(new_data_dict)
        Reward-->>Env: reward_dict
        Env->>Sat: get_obs()
        Sat-->>User: obs, reward, done, info
    end
```

**Key phases:**

1. **Reset**: Environment randomizes world and satellite parameters, creates new Basilisk simulator, initializes all components
2. **Action**: Agent selects action, environment translates to satellite FSW commands via `ActionBuilder`
3. **Simulation**: Basilisk propagates spacecraft dynamics for `d_ts` seconds (variable duration based on action)
4. **Data Update**: `DataStore` extracts state changes from Basilisk telemetry logs
5. **Reward**: `GlobalReward` calculates step rewards based on data changes
6. **Observation**: `ObservationBuilder` aggregates state into agent observation

**Sources:** [src/bsk_rl/gym.py:291-380](), [src/bsk_rl/gym.py:476-538]()

---

## Key Entry Points

Users interact with BSK-RL through three main entry points:

```mermaid
graph LR
    subgraph "User Code"
        USER["import bsk_rl<br/>env = bsk_rl.SatelliteTasking(...)"]
    end
    
    subgraph "Environment Registration"
        REG["Gymnasium registry<br/>gym.make('SatelliteTasking-v1')"]
    end
    
    subgraph "Direct Import"
        DIRECT["from bsk_rl import<br/>GeneralSatelliteTasking<br/>SatelliteTasking<br/>ConstellationTasking"]
    end
    
    USER --> REG
    USER --> DIRECT
    
    REG --> ENV_CLASS["gym.py:550-598<br/>SatelliteTasking"]
    DIRECT --> ENV_CLASS
    
    ENV_CLASS --> CONFIG["Configure:<br/>- satellites<br/>- scenario<br/>- rewarder<br/>- communicator<br/>- world_args"]
```

**Three usage patterns:**

1. **Direct instantiation**: `env = bsk_rl.SatelliteTasking(satellite=sat, scenario=scenario, rewarder=reward)`
2. **Gymnasium registration**: `env = gym.make("SatelliteTasking-v1", satellite=sat, ...)`
3. **RLlib integration**: Configure environment class in `PPOConfig` with custom connectors and callbacks

**Sources:** [src/bsk_rl/__init__.py:17-30](), [src/bsk_rl/gym.py:550-598]()

---

## Environment Types

BSK-RL provides three environment classes for different use cases:

| Environment | API | Use Case | Action/Obs Space |
|------------|-----|----------|------------------|
| **`GeneralSatelliteTasking`** | Gymnasium `Env` | Multi-satellite with joint control | `Tuple` of per-satellite spaces |
| **`SatelliteTasking`** | Gymnasium `Env` | Single satellite | Direct satellite space (no tuple wrapping) |
| **`ConstellationTasking`** | PettingZoo `ParallelEnv` | Multi-agent with independent control | `Dict[AgentID, Space]` per agent |

**Key differences:**

- `SatelliteTasking` unwraps single-satellite observations/actions for compatibility with standard RL libraries
- `ConstellationTasking` manages agent lifecycles (satellites can die and leave the environment)
- `GeneralSatelliteTasking` is the base class; the other two specialize its interface

**Sources:** [src/bsk_rl/gym.py:53-54](), [src/bsk_rl/gym.py:550-551](), [src/bsk_rl/gym.py:600-602]()

---

## Key Design Principles

### Modularity

Each component is independently configurable:
- Swap `DynamicsModel` to change spacecraft hardware
- Swap `observation_spec` to change what agent observes
- Swap `action_spec` to change available commands
- Swap `GlobalReward` to change mission objectives

**Example**: Create an imaging satellite vs. an inspector satellite by changing `dyn_type`, `action_spec`, and reward function while reusing the same environment class.

### Gymnasium/PettingZoo Compatibility

BSK-RL implements standard RL APIs, enabling:
- Training with any RL algorithm (PPO, DQN, SAC, etc.)
- Integration with RL frameworks (Stable-Baselines3, RLlib, CleanRL)
- Multi-agent coordination research with PettingZoo

### High-Fidelity Simulation

Basilisk provides:
- Six-degree-of-freedom spacecraft dynamics
- Realistic actuators (reaction wheels, thrusters, solar panels)
- Environmental effects (gravity, atmosphere, eclipse, magnetic field)
- Hardware models (batteries, instruments, transmitters)

This fidelity enables policies trained in simulation to transfer to real spacecraft operations.

### Flexible Time Stepping

BSK-RL supports variable-duration actions via semi-MDPs:
- Actions specify `duration` parameter
- Simulator propagates for action duration or until task completion
- Asynchronous multi-agent control with `requires_retasking` flag
- RLlib connectors handle temporal credit assignment

This flexibility better matches real spacecraft operations where different tasks have different durations.

**Sources:** [docs/source/index.rst:17-24](), [src/bsk_rl/gym.py:104-109]()

---

## Special Constants

BSK-RL defines a special action value for asynchronous multi-agent scenarios:

```python
NO_ACTION = int(2**31) - 1  # From gym.py:32
```

When an agent's action equals `NO_ACTION`, the environment does not retask that satellite—it continues its current action. This enables asynchronous control where satellites operate independently and only require new tasks when previous tasks complete.

**Utility functions:**
- `is_no_action(action)`: Check if action is NO_ACTION placeholder [src/bsk_rl/gym.py:35-43]()
- `no_action_like(action)`: Generate NO_ACTION with same type/shape as given action [src/bsk_rl/gym.py:46-50]()

**Sources:** [src/bsk_rl/gym.py:32-50]()

---

## Multi-Agent Coordination

For multi-agent scenarios, BSK-RL provides:

1. **`ConstellationTasking`**: PettingZoo parallel environment for independent agent control
2. **`CommunicationMethod`**: Defines how satellites share data (no communication, free communication, line-of-sight, broadcast)
3. **Meta-agents**: Group multiple satellites under single policy for hierarchical control
4. **Asynchronous control**: Satellites retask at different intervals using `requires_retasking` flag

**Detailed documentation:** See [Multi-Agent Systems](#9)

**Sources:** [src/bsk_rl/gym.py:600-877]()

---

## RLlib Integration

BSK-RL includes custom RLlib extensions for scalable distributed training:

- **`TimeDiscountedGAEPPOLearner`**: Handles semi-MDP discounting with variable action durations
- **`ContinuePreviousAction` connector**: Overrides policy outputs with NO_ACTION for satellites not requiring retasking
- **`CondenseMultiStepActions` connector**: Compresses consecutive NO_ACTION steps for training efficiency
- **`EpisodeDataWrapper`**: Logs custom metrics at episode end

These extensions enable efficient training on variable-duration, asynchronous multi-agent problems.

**Detailed documentation:** See [RLlib Integration](#10)

**Sources:** [pyproject.toml:34-34]()

---

## Version and Dependencies

BSK-RL version 1.2.7 requires:
- **Python**: ≥3.10.0
- **Basilisk**: ≥2.8.9 (spacecraft simulation framework)
- **Gymnasium**: Standard RL interface
- **PettingZoo**: ≥1.24.0 (multi-agent RL interface)
- **NumPy, SciPy, Pandas**: Numerical computing

**Optional dependencies:**
- **RLlib** (`pip install bsk-rl[rllib]`): Ray RLlib integration for distributed training
- **Docs** (`pip install bsk-rl[docs]`): Sphinx documentation generation

**Sources:** [pyproject.toml:1-35]()

---

## Next Steps

- **New users**: Start with [Installation and Setup](#1.1) and [Quick Start Guide](#1.2)
- **Environment configuration**: See [Gymnasium Environments](#2) and [Environment Configuration](#2.4)
- **Custom satellites**: See [Satellite Agents](#3) and [Creating Custom Satellites](#3.4)
- **Custom observations/actions**: See [Observation System](#4) and [Action System](#5)
- **Reward engineering**: See [Reward and Data System](#6) and [Creating Custom Rewards](#6.5)
- **Multi-agent training**: See [Multi-Agent Systems](#9) and [RLlib Integration](#10)
- **Examples**: See [Examples and Tutorials](#12)

**Sources:** [docs/source/index.rst:32-48]()

---

