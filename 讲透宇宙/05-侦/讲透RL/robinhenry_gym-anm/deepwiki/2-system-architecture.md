<!-- source: DeepWiki mcp.deepwiki.com · repo robinhenry/gym-anm · page 2 System Architecture · fetched 2026-12-07 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/stale_issues.yml](.github/workflows/stale_issues.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/topics/about.rst](docs/source/topics/about.rst)
- [docs/source/topics/citing.rst](docs/source/topics/citing.rst)
- [examples/mpc_constant.py](examples/mpc_constant.py)
- [examples/mpc_perfect.py](examples/mpc_perfect.py)
- [gym_anm/__init__.py](gym_anm/__init__.py)
- [gym_anm/simulator/components/constants.py](gym_anm/simulator/components/constants.py)
- [gym_anm/simulator/simulator.py](gym_anm/simulator/simulator.py)
- [tests/__main__.py](tests/__main__.py)
- [tests/test_dcopf_agent.py](tests/test_dcopf_agent.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of the `gym-anm` framework, detailing its core components and their interactions. It provides a comprehensive view of how the framework is structured to create reinforcement learning environments for Active Network Management (ANM) tasks in electricity distribution networks.

This document focuses on the system-level architecture. For detailed information about specific components, see [Environment Base Class](#2.1) for the base environment class that powers all gym-anm environments or [Power Grid Simulator](#2.2) for details about the underlying power grid simulation.

Sources: [README.md:8-14](), [gym_anm/__init__.py:1-11]()

## High-Level Architecture Overview

The gym-anm framework is built with a modular design that separates the concerns of environment definition, power system simulation, and visualization.

```mermaid
graph TD
    subgraph "Core Components"
        ANMEnv["ANMEnv Base Class"]
        Simulator["Power Grid Simulator"]
        Rendering["Rendering System"]
    end
    
    subgraph "Implementation Environments"
        ANM6["ANM6 Environment"]
        ANM6Easy["ANM6Easy Environment"]
    end
    
    subgraph "Agent Components"
        MPCAgent["MPC Base Agent"]
        MPCAgentConstant["MPC Constant Agent"]
        MPCAgentPerfect["MPC Perfect Agent"]
    end
    
    GymnasiumAPI["Gymnasium API"]
    
    ANMEnv --> Simulator
    ANMEnv --> Rendering
    ANMEnv --> GymnasiumAPI
    ANM6 --> ANMEnv
    ANM6Easy --> ANMEnv
    
    MPCAgent --> Simulator
    MPCAgentConstant --> MPCAgent
    MPCAgentPerfect --> MPCAgent
    
    MPCAgent -.-> ANMEnv
```

This architecture follows a layered approach where:

1. The `ANMEnv` base class serves as the foundation for all environments, implementing the Gymnasium interface and managing the high-level environment logic.
2. The `Simulator` component models the power grid physics, handling load flow calculations and power system dynamics.
3. Concrete environment implementations like `ANM6` and `ANM6Easy` extend the base class to define specific network topologies and tasks.
4. MPC-based agents are provided as baseline implementations that can interact with the environments.

Sources: [gym_anm/__init__.py:1-11](), [gym_anm/simulator/simulator.py:15-36]()

## Core Components

### 1. Environment Base Class (ANMEnv)

The `ANMEnv` base class provides the foundation for all gym-anm environments and implements the Gymnasium interface. It manages the environment state, processes actions, computes rewards, and handles the interaction with the power grid simulator.

Key responsibilities:
- Implementing the Gymnasium interface (reset, step, render, close)
- Processing actions from agents
- Computing observations and rewards
- Managing transitions between states

For detailed information about the environment base class, see [Environment Base Class](#2.1).

### 2. Power Grid Simulator

The `Simulator` class is responsible for simulating the physics of power grids. It models AC power flow equations using the Newton-Raphson method and tracks the state of all power system components.

Key responsibilities:
- Modeling power grid components (buses, branches, devices)
- Solving power flow equations
- Computing electrical quantities (voltages, currents, powers)
- Tracking the state of energy storage devices

For detailed information about the simulator, see [Power Grid Simulator](#2.2).

```mermaid
classDiagram
    class Simulator {
        +baseMVA: int
        +delta_t: float
        +lamb: int
        +buses: dict
        +branches: dict
        +devices: dict
        +Y_bus: matrix
        +reset(init_state)
        +transition(P_load, P_potential, P_set_points, Q_set_points)
        +get_action_space()
        +get_state_space()
    }
    
    class Bus {
        +id: int
        +p: float
        +q: float
        +v: complex
    }
    
    class Device {
        +dev_id: int
        +bus_id: int
        +type: int
        +p: float
        +q: float
    }
    
    class Load {
        +qp_ratio: float
    }
    
    class Generator {
        +is_slack: bool
        +p_pot: float
    }
    
    class StorageUnit {
        +soc: float
        +soc_min: float
        +soc_max: float
        +efficiency: float
    }
    
    class Branch {
        +f_bus: int
        +t_bus: int
        +rate: float
    }
    
    Simulator "1" *-- "many" Bus
    Simulator "1" *-- "many" Branch
    Simulator "1" *-- "many" Device
    Device <|-- Load
    Device <|-- Generator
    Device <|-- StorageUnit
```

Sources: [gym_anm/simulator/simulator.py:15-64](), [gym_anm/simulator/simulator.py:141-181](), [gym_anm/simulator/components/constants.py:1-50]()

### 3. Rendering System

The rendering system provides visualization capabilities for gym-anm environments. It includes components for creating web-based visualizations of power grid states.

Key responsibilities:
- Visualizing the power grid topology
- Displaying real-time state information
- Supporting interactive inspection of network elements

## Environment-Agent Interaction Flow

The following diagram illustrates the interaction flow between an agent and a gym-anm environment:

```mermaid
sequenceDiagram
    participant Agent
    participant ANMEnv
    participant Simulator
    participant Rendering
    
    Agent->>ANMEnv: reset()
    ANMEnv->>Simulator: reset(init_state)
    Simulator-->>ANMEnv: initial state
    ANMEnv-->>Agent: initial observation
    
    loop Episode
        Agent->>Agent: compute action
        Agent->>ANMEnv: step(action)
        ANMEnv->>Simulator: transition(P_load, P_potential, P_set_points, Q_set_points)
        Simulator->>Simulator: solve power flow equations
        Simulator-->>ANMEnv: new state, reward, terminated
        ANMEnv->>ANMEnv: construct observation
        ANMEnv-->>Agent: observation, reward, terminated, info
        
        opt If rendering enabled
            ANMEnv->>Rendering: update(state)
            Rendering->>Rendering: update visualization
        end
    end
```

This flow shows how:
1. An agent interacts with the environment through standard Gymnasium methods (`reset()`, `step()`).
2. The environment delegates power system simulation to the `Simulator` component.
3. The simulator computes the new state and rewards based on physical models.
4. The environment constructs appropriate observations for the agent.
5. Optional rendering provides visualization of the system state.

Sources: [examples/mpc_constant.py:1-31](), [examples/mpc_perfect.py:1-31](), [tests/test_dcopf_agent.py:1-35]()

## Implementation Environments

gym-anm provides ready-to-use environment implementations:

### ANM6 Environment

A 6-bus distribution network environment with:
- Various device types (generators, loads, storage)
- Operational constraints
- Realistic power flow physics

### ANM6Easy Environment

A simplified version of ANM6 with:
- The same network topology
- Simplified dynamics
- Easier learning curve for new users

These environments are registered with Gymnasium and can be instantiated via `gym.make('gym_anm:ANM6Easy-v0')`.

Sources: [gym_anm/__init__.py:8-11]()

## Package Structure

The following diagram shows the package structure of the gym-anm framework:

```mermaid
graph TD
    gym_anm["gym_anm (package)"]
    
    gym_anm --> envs["gym_anm.envs"]
    gym_anm --> simulator["gym_anm.simulator"]
    gym_anm --> agents["gym_anm.agents"]
    gym_anm --> dc_opf["gym_anm.dc_opf"]
    
    envs --> anm_env["anm_env.py (Base Environment)"]
    envs --> anm6_env["anm6_env (package)"]
    
    simulator --> simulator_class["simulator.py"]
    simulator --> components["components (package)"]
    
    components --> bus["bus.py"]
    components --> devices["devices.py"]
    components --> branch["branch.py"]
    
    agents --> mpc["mpc.py"]
    agents --> mpc_constant["mpc_constant.py"]
    agents --> mpc_perfect["mpc_perfect.py"]
```

This structure illustrates the separation of concerns and modular design of gym-anm:
- The `envs` package contains environment definitions
- The `simulator` package handles power grid physics
- The `agents` package provides baseline implementations
- The `dc_opf` package implements optimization-based control

Sources: [README.md:8-14](), [gym_anm/__init__.py:1-11](), [.gitignore:1-22]()

## Key Features and Integration Points

1. **Gymnasium Integration**: The environments follow the standard Gymnasium interface, making them compatible with existing RL frameworks and algorithms.

2. **Flexible Environment Design**: Users can create custom environments by subclassing the `ANMEnv` base class and implementing the required methods.

3. **Power Grid Physics**: The simulator accurately models AC power flow equations using the Newton-Raphson method, providing realistic simulation of power system behavior.

4. **Visualization**: The rendering system provides real-time visualization of the power grid state through a web interface.

5. **MPC Agents**: Ready-to-use Model Predictive Control agents are provided as baselines, demonstrated in examples:
   - `MPCAgentConstant`: Uses constant forecasts for load and generation
   - `MPCAgentPerfect`: Uses perfect forecasts for load and generation

Sources: [examples/mpc_constant.py:1-31](), [examples/mpc_perfect.py:1-31](), [README.md:20-27]()

## Installation and Dependencies

gym-anm requires Python 3.10+ and can run on Linux, macOS, and Windows. It is built on top of the Gymnasium toolkit and utilizes various scientific computing libraries.

To install gym-anm:
```
pip install gym-anm
```

Or build from source:
```
git clone https://github.com/robinhenry/gym-anm.git
cd gym-anm
pip install -e .
```

Sources: [README.md:32-55]()

## Conclusion

The architecture of gym-anm is designed with modularity, extensibility, and ease of use in mind. By providing a standardized interface through Gymnasium and accurately modeling power system physics, gym-anm bridges the gap between reinforcement learning research and power systems management.

For more information on using the environments, see the documentation or the quick start examples provided in the repository.

Sources: [README.md:8-14](), [docs/source/index.rst:18-35](), [docs/source/topics/citing.rst:1-29]()

---

