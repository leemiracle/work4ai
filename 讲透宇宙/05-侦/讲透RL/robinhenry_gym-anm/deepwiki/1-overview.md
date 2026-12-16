<!-- source: DeepWiki mcp.deepwiki.com · repo robinhenry/gym-anm · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/topics/about.rst](docs/source/topics/about.rst)
- [docs/source/topics/citing.rst](docs/source/topics/citing.rst)
- [examples/mpc_constant.py](examples/mpc_constant.py)
- [examples/mpc_perfect.py](examples/mpc_perfect.py)
- [gym_anm/__init__.py](gym_anm/__init__.py)
- [tests/__main__.py](tests/__main__.py)
- [tests/test_dcopf_agent.py](tests/test_dcopf_agent.py)

</details>



This document provides an introduction to the `gym-anm` framework, a toolkit for designing reinforcement learning (RL) environments that model Active Network Management (ANM) tasks in electricity distribution networks. It explains the purpose, architecture, and key components of the system, giving users a high-level understanding of how the framework operates and how it can be used to develop and evaluate RL agents for power grid management tasks.

For detailed installation instructions, see [Installation and Setup](#1.1). For a quick introduction to using the framework, see [Quick Start Guide](#1.2).

Sources: [README.md:8-14](), [docs/source/index.rst:16-34]()

## Purpose and Motivation

`gym-anm` was designed to bridge the gap between research in reinforcement learning and power systems management. This framework addresses two key challenges:

1. Power systems are complex dynamical systems that often require extensive knowledge in power system engineering to model properly, creating barriers for RL researchers trying to enter this field.

2. Many researchers in power system control lack the necessary background to apply the latest advances in RL to their own problems.

By providing easy-to-use environments that model decision-making tasks in power grids, `gym-anm` enables researchers from both fields to collaborate and advance the state of the art in intelligent power system management.

Sources: [docs/source/index.rst:16-34](), [README.md:12-14]()

## Key Features

- **Gymnasium Integration**: Built on top of the [Gymnasium](https://github.com/Farama-Foundation/Gymnasium) toolkit, `gym-anm` provides standardized interfaces familiar to the RL community.

- **Low Entry Barrier**: Very little background in electricity systems modeling is required, making it an ideal starting point for RL researchers interested in power systems.

- **Flexibility**: The framework can model a wide range of ANM tasks, from simple educational examples to complex research scenarios.

- **Visualization Tools**: Includes rendering capabilities to visualize the power grid state and agent decisions.

- **MPC Agents**: Provides Model Predictive Control (MPC) agents as baseline implementations.

Sources: [README.md:20-27](), [docs/source/index.rst:37-45]()

## System Architecture

### High-Level Architecture

```mermaid
graph TD
    subgraph "Core Components"
        ANMEnv["ANMEnv Base Class"]
        Simulator["Simulator Class"]
        Rendering["Rendering System"]
    end
    
    subgraph "Environment Implementations"
        ANM6Easy["ANM6Easy Environment"]
    end
    
    subgraph "Agent Components"
        MPCAgent["MPC Base Agent"]
        MPCAgentConstant["MPCAgentConstant"]
        MPCAgentPerfect["MPCAgentPerfect"]
    end
    
    GymnasiumAPI["Gymnasium API"]
    
    ANMEnv --> Simulator
    ANMEnv --> Rendering
    ANMEnv --> GymnasiumAPI
    ANM6Easy --> ANMEnv
    
    MPCAgent --> Simulator
    MPCAgentConstant --> MPCAgent
    MPCAgentPerfect --> MPCAgent
    
    MPCAgent -.-> ANMEnv
```

The `gym-anm` framework consists of several core components that work together to provide reinforcement learning environments for Active Network Management tasks. The base environment class (`ANMEnv`) uses the `Simulator` to model power grid physics and the `Rendering` system for visualization. Environment implementations like `ANM6Easy` extend this base class. The framework also includes MPC-based agents that interact with these environments through the Gymnasium API.

Sources: [gym_anm/__init__.py:1-11](), [README.md:8-10]()

### Environment-Agent Interaction Flow

```mermaid
sequenceDiagram
    participant Agent
    participant Env as "ANMEnv Environment"
    participant Sim as "Simulator"
    participant Render as "Rendering System"
    
    Agent->>Env: reset()
    Env->>Sim: reset(init_state)
    Sim-->>Env: initial state
    Env-->>Agent: observation
    
    loop Episode
        Agent->>Agent: compute action
        Agent->>Env: step(action)
        Env->>Sim: transition(P_load, P_potential, P_set_points, Q_set_points)
        Sim->>Sim: solve power flow equations
        Sim-->>Env: new state, reward, terminated
        Env-->>Agent: observation, reward, terminated, info
        
        opt If rendering enabled
            Env->>Render: update(state)
            Render->>Render: update visualization
        end
    end
```

This diagram illustrates how agents interact with environments in the `gym-anm` framework. The environment follows the Gymnasium interface with `reset()` and `step()` methods. When an agent takes an action, the environment uses the simulator to model the power grid physics and return observations, rewards, and termination signals to the agent.

Sources: [README.md:57-79](), [examples/mpc_constant.py:1-31](), [examples/mpc_perfect.py:1-31]()

## Main Components

### ANMEnv Base Class

The `ANMEnv` base class serves as the foundation for all `gym-anm` environments. It implements the Gymnasium interface and provides methods for:

- Initializing the environment and simulator
- Processing agent actions
- Computing observations and rewards
- Checking for terminal states
- Rendering the environment

Environment implementations extend this base class to define specific network topologies, device configurations, and reward functions.

Sources: [gym_anm/__init__.py:6]()

### Simulator

The `Simulator` class is responsible for modeling the physics of the power grid. It handles:

- Power flow calculations
- Device state updates (generators, loads, storage units)
- Network constraint checking
- State transitions based on agent actions

The simulator uses AC power flow equations to accurately model the behavior of electricity distribution networks.

Sources: [README.md:8-14]()

### Agents

`gym-anm` provides two MPC-based (Model Predictive Control) agent implementations:

1. **MPCAgentConstant**: Uses constant forecasts for load and generation during the optimization horizon.
2. **MPCAgentPerfect**: Uses perfect forecasts of demands and generations over the optimization horizon.

These agents can be used as baselines for comparison with reinforcement learning approaches.

Sources: [gym_anm/__init__.py:5](), [examples/mpc_constant.py:1-31](), [examples/mpc_perfect.py:1-31](), [tests/test_dcopf_agent.py:5-7]()

### Rendering System

The rendering system provides visualization capabilities for `gym-anm` environments. It displays the power grid state, including:

- Bus voltages and angles
- Power flows in branches
- Device states (generation, load, storage)
- Network topology

The visualization is rendered in a web browser, allowing for interactive exploration of the environment state.

Sources: [README.md:80-81]()

## Example Usage

Here's a basic example of how to use a `gym-anm` environment with a random agent:

```python
import gymnasium as gym
import time

def run():
   env = gym.make('gym_anm:ANM6Easy-v0')
   o = env.reset()

   for i in range(100):
       a = env.action_space.sample()
       o, r, done, info = env.step(a)
       env.render()
       time.sleep(0.5)  # otherwise the rendering is too fast for the human eye.

   env.close()
```

For more advanced usage examples, including how to use the MPC agents, see the examples directory in the repository.

Sources: [README.md:57-79]()

## Available Environments

Currently, `gym-anm` provides the following environment:

- **ANM6Easy-v0**: A simple 6-bus distribution network with loads, generators, and a storage unit. This environment is designed to be accessible for beginners while still representing realistic power system challenges.

The environment and its associated components are registered with Gymnasium, allowing them to be instantiated using the standard `gym.make()` interface.

Sources: [gym_anm/__init__.py:8-11](), [README.md:80-81]()

## Components Relationship Diagram

```mermaid
classDiagram
    class ANMEnv {
        +simulator: Simulator
        +observation_space: Space
        +action_space: Space
        +reset() observation
        +step(action) tuple
        +render()
        +close()
    }
    
    class Simulator {
        +devices: list
        +buses: list
        +branches: list
        +Y_bus: matrix
        +reset(init_state)
        +transition(P_load, P_potential, P_set_points, Q_set_points)
    }
    
    class MPCAgent {
        +simulator: Simulator
        +action_space: Space
        +act(env) action
    }
    
    class MPCAgentConstant {
        +act(env) action
    }
    
    class MPCAgentPerfect {
        +act(env) action
    }
    
    class ANM6Easy {
        +network_topology
        +observation_elements
        +reward_function
    }
    
    ANMEnv "1" *-- "1" Simulator: contains
    ANM6Easy --|> ANMEnv: extends
    MPCAgent ..> Simulator: uses
    MPCAgentConstant --|> MPCAgent: extends
    MPCAgentPerfect --|> MPCAgent: extends
    MPCAgent ..> ANMEnv: interacts with
```

This diagram shows the relationships between the main classes in the `gym-anm` framework. The `ANMEnv` base class contains a `Simulator` instance and provides the foundation for specific environment implementations like `ANM6Easy`. Agent implementations like `MPCAgentConstant` and `MPCAgentPerfect` extend the `MPCAgent` base class and interact with environments through the Gymnasium interface.

Sources: [gym_anm/__init__.py:5-6](), [tests/test_dcopf_agent.py:5-7]()

## Academic Citations

The `gym-anm` framework is supported by academic publications. If you use this framework in your research, please cite the following papers:

1. Henry, R., & Ernst, D. (2021). Gym-ANM: Reinforcement learning environments for active network management tasks in electricity distribution systems. Energy and AI, 5, 100092.

2. Henry, R., & Ernst, D. (2021). Gym-ANM: Open-source software to leverage reinforcement learning for power system management in research and education. Software Impacts, 9, 100092.

Sources: [README.md:94-119](), [docs/source/topics/citing.rst:1-29]()

---

