# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/source/topics/design_new_env.rst](docs/source/topics/design_new_env.rst)
- [docs/source/topics/installation.rst](docs/source/topics/installation.rst)
- [docs/source/topics/using_env.rst](docs/source/topics/using_env.rst)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page provides detailed instructions for installing gym-anm, a framework for building Reinforcement Learning environments for Active Network Management tasks in electricity networks. For information about getting started with using the environments, see [Quick Start Guide](#1.2).

## System Requirements

gym-anm has the following requirements:

- Python 3.10 or higher
- Compatible with Linux, macOS, and Windows operating systems

Sources: [pyproject.toml:17-18](), [docs/source/topics/installation.rst:6-7]()

## Installation Methods

There are two primary ways to install gym-anm:

### Installation via pip

The simplest way to install gym-anm is through pip:

```bash
pip install gym-anm
```

This will automatically install gym-anm and all its dependencies.

Sources: [docs/source/topics/installation.rst:14-18]()

### Building from Source

For the latest development version or if you plan to contribute to the project, you can build gym-anm from source:

```bash
git clone https://github.com/robinhenry/gym-anm.git
cd gym-anm
pip install -e .
```

The `-e` flag installs the package in "editable" mode, which means that changes to the source code will be immediately available without reinstalling.

Sources: [docs/source/topics/installation.rst:22-28]()

## Dependencies

gym-anm depends on several Python packages that will be automatically installed:

| Dependency | Version | Purpose |
|------------|---------|---------|
| numpy | ≥2.1 | Numerical computations |
| pandas | ≥2.0 | Data handling and analysis |
| cvxpy | ≥1.2.2 | Convex optimization |
| gymnasium | ≥1.0.0 | RL environment framework |
| websocket-client | 0.56.0 | Client for WebSocket connections |
| websocket-server | 0.4 | Server for WebSocket connections |
| requests | ≥2.28.1 | HTTP library |

Sources: [pyproject.toml:17-25]()

## Installation Workflow

The diagram below illustrates the installation process for gym-anm:

```mermaid
flowchart TD
    A["Choose Installation Method"]
    B["pip install"]
    C["Source Installation"]
    D["Verify Installation"]
    E["Start Using gym-anm"]
    
    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
    
    subgraph "pip Installation"
    B --> B1["pip install gym-anm"]
    end
    
    subgraph "Source Installation"
    C --> C1["git clone repository"]
    C1 --> C2["cd gym-anm"]
    C2 --> C3["pip install -e ."]
    end
    
    subgraph "Verification"
    D --> D1["Import gym_anm"]
    D1 --> D2["Create environment"]
    end
```

Sources: [docs/source/topics/installation.rst:6-28]()

## Package Structure After Installation

The following diagram shows the main components of gym-anm after installation:

```mermaid
graph TD
    subgraph "gym_anm Package"
        A["gym_anm"]
        B["envs"]
        C["simulator"]
        D["agents"]
        E["dc_opf"]
        
        A --> B
        A --> C
        A --> D
        A --> E
        
        subgraph "Environment Components"
            B --> B1["ANMEnv Base Class"]
            B --> B2["ANM6 Implementations"]
        end
        
        subgraph "Simulator Components"
            C --> C1["Power Grid Simulator"]
            C --> C2["Solve Load Flow"]
            C --> C3["Grid Components"]
        end
        
        subgraph "Agent Implementations"
            D --> D1["MPC Base Agent"]
            D --> D2["MPC Constant Agent"]
            D --> D3["MPC Perfect Agent"]
        end
    end
    
    F["Gymnasium API"]
    A -.-> F
```

Sources: [pyproject.toml:12-14]()

## Recommended Installation Environment

It's recommended to install gym-anm within a Python virtual environment to avoid conflicts with other packages. You can use either virtualenv or conda for this purpose.

### Using virtualenv

```bash
# Create a virtual environment
python -m venv gym-anm-env

# Activate the environment
# On Windows:
gym-anm-env\Scripts\activate
# On macOS/Linux:
source gym-anm-env/bin/activate

# Install gym-anm
pip install gym-anm
```

### Using conda

```bash
# Create a conda environment
conda create -n gym-anm-env python=3.10

# Activate the environment
conda activate gym-anm-env

# Install gym-anm
pip install gym-anm
```

Sources: [docs/source/topics/installation.rst:9-10]()

## Verifying Installation

To verify that gym-anm has been installed correctly, you can try importing it and creating a simple environment:

```python
import gymnasium as gym
import gym_anm

# Try to create an environment
env = gym.make('gym_anm:ANM6Easy-v0')

# Reset the environment to get the initial observation
observation, _ = env.reset()

print("Installation successful!")
```

If this code executes without errors, your installation is working correctly.

Sources: [docs/source/topics/using_env.rst:8-12]()

## Troubleshooting

### Missing Dependencies

If you encounter errors about missing dependencies during installation, try manually installing them:

```bash
pip install numpy pandas cvxpy gymnasium websocket-client==0.56.0 websocket-server==0.4 requests
```

### Version Conflicts

If you encounter version conflicts with existing packages, it's recommended to install gym-anm in a fresh virtual environment as described above.

### Import Errors

If you encounter import errors when trying to use gym-anm after installation, ensure that:
1. You're using the correct Python interpreter (if using virtual environments)
2. The package was properly installed
3. All dependencies were correctly installed

You can check which packages are installed in your environment with:

```bash
pip list
```

Sources: [pyproject.toml:17-25]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/topics/_autosummary/gym_anm.errors.EnvNextVarsError.rst](docs/source/topics/_autosummary/gym_anm.errors.EnvNextVarsError.rst)
- [examples/custom_anm6.py](examples/custom_anm6.py)
- [examples/new_env_template.py](examples/new_env_template.py)
- [examples/random_agent.py](examples/random_agent.py)
- [examples/simple_env.py](examples/simple_env.py)
- [gym_anm/errors.py](gym_anm/errors.py)
- [gym_anm/simulator/solve_load_flow.py](gym_anm/simulator/solve_load_flow.py)

</details>



This guide provides a simple tutorial to help you get started with using gym-anm environments and running basic agents. By the end of this guide, you'll be able to create environments, interact with them using agents, and visualize power grid states.

For detailed installation instructions, please refer to [Installation and Setup](#1.1).

## Core Components Overview

```mermaid
graph TD
    subgraph "gym-anm Components"
        ANMEnv["ANMEnv Base Class"]
        Simulator["Power Grid Simulator"]
        Rendering["Rendering System"]
        Environments["Implementation Environments<br>(ANM6, ANM6Easy)"]
    end
    
    subgraph "Agent Interaction"
        Agent["Agent"]
    end
    
    Agent -->|"action (a_t)"| ANMEnv
    ANMEnv -->|"observation (o_t),<br>reward (r_t),<br>terminated, info"| Agent
    ANMEnv --> Simulator
    ANMEnv --> Rendering
    Environments --> ANMEnv
```

The gym-anm framework provides reinforcement learning environments for Active Network Management (ANM) tasks in electricity distribution networks. These environments follow the Gymnasium API, making them compatible with standard RL frameworks.

Sources: [examples/random_agent.py]()

## Creating Your First Environment

Let's start by creating a simple gym-anm environment:

```python
import gymnasium as gym

# Create the ANM6Easy-v0 environment
env = gym.make("gym_anm:ANM6Easy-v0")

# Reset the environment to get the initial observation
observation, info = env.reset()
```

The `ANM6Easy-v0` environment represents a 6-bus power grid with 7 devices, including generators, loads, and energy storage systems.

Sources: [examples/random_agent.py:13-14]()

## Basic Environment Interaction

```mermaid
sequenceDiagram
    participant Agent
    participant Environment as ANMEnv
    participant Simulator
    
    Agent->>Environment: reset()
    Environment->>Simulator: reset(init_state)
    Simulator-->>Environment: initial state
    Environment-->>Agent: initial observation, info
    
    loop Episode
        Agent->>Agent: compute action
        Agent->>Environment: step(action)
        Environment->>Environment: next_vars(state)
        Environment->>Simulator: transition(P_load, P_potential, etc.)
        Simulator->>Simulator: solve_pfe_newton_raphson()
        Simulator-->>Environment: new state, reward, terminated
        Environment-->>Agent: observation, reward, terminated, info
        
        opt Visualization
            Agent->>Environment: render()
            Environment->>Environment: update visualization
        end
    end
    
    Agent->>Environment: close()
```

The basic interaction loop follows the standard Gymnasium interface:

1. Reset the environment to get an initial observation
2. In each step:
   - Select an action
   - Pass the action to the environment
   - Receive observation, reward, termination status, and info
3. Close the environment when done

Sources: [examples/random_agent.py:16-24]()

## Running a Simple Random Agent

Here's a complete example of a random agent that interacts with the `ANM6Easy-v0` environment:

```python
import gymnasium as gym
import time

def run():
    # Create the environment
    env = gym.make("gym_anm:ANM6Easy-v0")
    o, _ = env.reset()
    
    # Run for 10 steps
    for i in range(10):
        # Sample a random action
        a = env.action_space.sample()
        
        # Take the action
        o, r, terminated, _, _ = env.step(a)
        
        # Render the environment
        env.render()
        
        # Add a small delay to make the rendering visible
        time.sleep(0.5)
        
        # Reset if the episode is done
        if terminated:
            o, _ = env.reset()
    
    # Close the environment
    env.close()

if __name__ == "__main__":
    run()
```

This agent:
1. Creates an instance of the environment
2. Gets the initial observation by resetting the environment
3. Repeatedly:
   - Samples a random action from the action space
   - Takes a step in the environment
   - Renders the current state
   - Resets if a terminal state is reached
4. Closes the environment when done

Sources: [examples/random_agent.py:12-28]()

## Understanding the Power Grid Simulation

When you step through a gym-anm environment, the simulator solves AC power flow equations using the Newton-Raphson method:

```mermaid
graph TD
    subgraph "Power Flow Solution"
        Step["env.step(action)"]
        SolveLoadFlow["solve_pfe_newton_raphson()"]
        NewtonRaphson["_newton_raphson_sparse()"]
        PowerFlow["_f() - Power flow equations"]
        Jacobian["_dfdx() - Jacobian matrix"]
        UpdateSimulator["Update bus/branch variables"]
    end
    
    Step --> SolveLoadFlow
    SolveLoadFlow --> NewtonRaphson
    NewtonRaphson --> PowerFlow
    NewtonRaphson --> Jacobian
    SolveLoadFlow --> UpdateSimulator
```

The simulator performs these main steps:
1. Collects power injections at each bus
2. Solves the power flow equations iteratively
3. Updates bus voltages and currents
4. Computes branch currents and power flows
5. Checks for stability and constraint violations

Sources: [gym_anm/simulator/solve_load_flow.py:7-81]()

## Creating Custom Environments

You can create custom environments by extending the `ANMEnv` base class. Here's a simplified example:

```python
from gym_anm import ANMEnv
import numpy as np

# Define network topology
network = {
    "baseMVA": 100,
    "bus": np.array([[0, 0, 132, 1.0, 1.0], [1, 1, 33, 1.1, 0.9]]),
    "device": np.array([
        [0, 0, 0, None, 200, -200, 200, -200, None, None, None, None, None, None, None],
        [1, 1, -1, 0.2, 0, -10, None, None, None, None, None, None, None, None, None],
    ]),
    "branch": np.array([[0, 1, 0.01, 0.1, 0.0, 3, 1, 0]]),
}

class SimpleEnvironment(ANMEnv):
    def __init__(self):
        observation = "state"  # Fully observable environment
        K = 1  # 1 auxiliary variable
        delta_t = 0.25  # 15min intervals
        gamma = 0.9  # Discount factor
        lamb = 100  # Penalty weighting hyperparameter
        
        super().__init__(network, observation, K, delta_t, gamma, lamb)
    
    def init_state(self):
        # Return a random initial state
        n_dev = self.simulator.N_device
        n_des = self.simulator.N_des
        n_gen = self.simulator.N_non_slack_gen
        N_vars = 2 * n_dev + n_des + n_gen + self.K
        
        return np.random.rand(N_vars)
    
    def next_vars(self, s_t):
        # Generate random load demand and auxiliary variable
        P_load = -10 * np.random.rand(1)[0]  # Random demand in [-10, 0]
        aux = np.random.randint(0, 10)  # Random auxiliary variable
        
        return np.array([P_load, aux])
```

Two key methods you must implement in custom environments:

1. `init_state()`: Defines the initial state of the environment
2. `next_vars(s_t)`: Generates the next stochastic variables (like load demands) based on the current state

Sources: [examples/simple_env.py:20-62](), [examples/new_env_template.py:9-36]()

You can also extend existing environments like `ANM6`:

```python
from gym_anm.envs import ANM6
import numpy as np

class CustomANM6Environment(ANM6):
    def __init__(self):
        observation = "state"  # fully observable environment
        K = 1  # 1 auxiliary variable
        delta_t = 0.25  # 15min intervals
        gamma = 0.9  # discount factor
        lamb = 100  # penalty weighting hyperparameter
        aux_bounds = np.array([[0, 10]])  # bounds on auxiliary variable
        
        super().__init__(observation, K, delta_t, gamma, lamb, aux_bounds)
    
    def init_state(self):
        # Custom initial state implementation
        n_dev = self.simulator.N_device
        n_des = self.simulator.N_des
        n_gen = self.simulator.N_non_slack_gen
        s = np.random.rand(2 * n_dev + n_des + n_gen)
        aux = 0  # Initial time: 00:00
        
        return np.hstack((s, aux))
    
    def next_vars(self, s_t):
        # Custom transition dynamics
        next_var = []
        next_var.append(-10 * np.random.rand(1)[0])  # Random residential demand
        next_var.append(30 * np.random.rand(1)[0])   # Random PV generation
        # ... other variables ...
        aux = int((s_t[-1] + 1) % (24 / self.delta_t))  # Time of day index
        next_var.append(aux)
        
        return np.array(next_var)
```

Sources: [examples/custom_anm6.py:20-72]()

## Common Errors and Troubleshooting

When working with gym-anm environments, you might encounter these errors:

| Error Type | Description | Common Cause |
|------------|-------------|--------------|
| `ANMEnvConfigurationError` | Base class for environment construction errors | General configuration issues |
| `ArgsError` | Invalid environment argument | Incorrect parameters passed to environment constructor |
| `ObsSpaceError` | Improper observation space specification | Observation types or units not supported |
| `EnvNextVarsError` | Issue with the `next_vars()` function | Incorrect return shape or out-of-bounds values |

Most errors with custom environments relate to incorrect implementation of `init_state()` or `next_vars()` methods.

Sources: [gym_anm/errors.py:1-47]()

## Next Steps

Now that you understand the basics of using gym-anm environments, you can:

1. Explore the detailed architecture of the [ANM6 Environment](#3.1)
2. Learn about [MPC Agents](#4.1) provided in the framework
3. Dive deeper into [Creating Custom Environments](#3.3)
4. Explore the [Rendering and Visualization](#5) system

For more examples and tutorials, see [Examples and Tutorials](#6).

---

# Page: System Architecture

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

# Page: Environment Base Class

# Environment Base Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_anm/envs/__init__.py](gym_anm/envs/__init__.py)
- [gym_anm/envs/anm_env.py](gym_anm/envs/anm_env.py)
- [gym_anm/envs/utils.py](gym_anm/envs/utils.py)
- [gym_anm/simulator/components/branch.py](gym_anm/simulator/components/branch.py)
- [gym_anm/simulator/components/bus.py](gym_anm/simulator/components/bus.py)
- [gym_anm/simulator/components/devices.py](gym_anm/simulator/components/devices.py)

</details>



The Environment Base Class (`ANMEnv`) serves as the foundation for all reinforcement learning environments in the `gym-anm` framework. It provides the core functionality for simulating power grid dynamics, handling agent interactions, and managing the reinforcement learning loop. This page details the structure, functionality, and extension points of the `ANMEnv` class.

## Class Overview

The `ANMEnv` class implements the Gymnasium environment interface, enabling it to work with standard reinforcement learning algorithms. It connects to the power grid simulator and handles the translation between simulator states and RL observations/actions.

```mermaid
classDiagram
    class "gym.Env" {
        +reset()
        +step()
        +render()
        +close()
    }
    
    class "ANMEnv" {
        +K: int
        +gamma: float
        +lamb: float
        +delta_t: float
        +simulator: Simulator
        +state_values: list
        +action_space: Box
        +observation_space: Box
        +__init__(network, observation, K, delta_t, gamma, lamb, aux_bounds, costs_clipping, seed)
        +init_state()
        +next_vars(s_t)
        +observation_bounds()
        +reset(seed, options)
        +observation(s_t)
        +step(action)
        +render(mode)
        +close()
    }
    
    class "Simulator" {
        +reset(init_state)
        +transition(P_load, P_pot, P_set_points, Q_set_points)
        +get_action_space()
        +get_state_space()
    }
    
    "gym.Env" <|-- "ANMEnv" : extends
    "ANMEnv" *-- "Simulator" : uses
```

Sources: [gym_anm/envs/anm_env.py:22-77](), [gym_anm/envs/anm_env.py:79-157]()

## Initialization and Configuration

The `ANMEnv` class is initialized with network specifications and environment parameters. It sets up the power grid simulator and builds the action and observation spaces.

### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `network` | dict | Network specifications describing the power grid |
| `observation` | callable, list, or str | Specification of the observation space |
| `K` | int | Number of auxiliary variables |
| `delta_t` | float | Time interval between consecutive time steps (fraction of hour) |
| `gamma` | float | Discount factor in [0, 1] |
| `lamb` | float | Factor multiplying the penalty for constraint violations |
| `aux_bounds` | numpy.ndarray, optional | Bounds on auxiliary variables |
| `costs_clipping` | tuple, optional | Clipping values for energy loss and constraint violation |
| `seed` | int, optional | Random seed for reproducibility |

Sources: [gym_anm/envs/anm_env.py:79-113](), [gym_anm/envs/utils.py:7-69]()

## Environment Interaction Flow

The `ANMEnv` class follows the standard Gymnasium environment interface, with methods for resetting the environment, taking actions, and receiving observations and rewards.

```mermaid
sequenceDiagram
    participant "Agent" as Agent
    participant "ANMEnv" as Env
    participant "Simulator" as Sim
    
    Agent->>Env: reset(seed, options)
    Env->>Env: init_state()
    Env->>Sim: reset(init_state)
    Sim-->>Env: initial state
    Env->>Env: _construct_state()
    Env->>Env: observation(state)
    Env-->>Agent: initial observation, info

    loop Each step of the episode
        Agent->>Env: step(action)
        Env->>Env: next_vars(state)
        Env->>Env: Extract P_load, P_pot, aux
        Env->>Env: Extract P_set_points, Q_set_points from action
        Env->>Sim: transition(P_load_dict, P_pot_dict, P_set_points, Q_set_points)
        Sim-->>Env: new state, reward, energy loss, penalty, converged
        Env->>Env: Update state and compute clipped reward
        Env->>Env: observation(state)
        Env-->>Agent: observation, reward, terminated, truncated, info
    end
```

Sources: [gym_anm/envs/anm_env.py:235-311](), [gym_anm/envs/anm_env.py:333-453]()

## State and Observation Handling

The `ANMEnv` class maintains a distinction between the internal state of the environment and the observations provided to the agent. This allows for flexible observation spaces, from fully observable to customized observations.

### State Structure

The state vector contains information about all devices in the network, including:
- Active power injections (`dev_p`)
- Reactive power injections (`dev_q`)
- Storage state of charge (`des_soc`)
- Maximum generator power (`gen_p_max`)
- Auxiliary variables (`aux`)

### Observation Types

The `ANMEnv` class supports three ways of specifying the observation space:

```mermaid
graph TD
    subgraph "Observation Space Definition"
        ObsSpec["Observation Specification"]
        ObsSpec -->|"observation='state'"| FullyObs["Fully Observable: o_t = s_t"]
        ObsSpec -->|"observation=callable"| CustomObs["Custom Function: o_t = f(s_t)"]
        ObsSpec -->|"observation=list"| ListObs["Variable List: Specific electrical quantities"]
    end
    
    subgraph "Processing Flow"
        State["Internal State"]
        State --> FullyObs
        State --> CustomObs
        State --> Extract["_extract_state_variables()"]
        Extract --> ListObs
        
        FullyObs --> Agent["Agent"]
        CustomObs --> Agent
        ListObs --> Agent
    end
```

Sources: [gym_anm/envs/anm_env.py:139-146](), [gym_anm/envs/anm_env.py:313-331](), [gym_anm/envs/anm_env.py:497-522](), [gym_anm/envs/anm_env.py:551-607]()

## Action Space and Control

The action space is constructed based on the available control points in the power grid. Actions specify set-points for generators and energy storage devices.

### Action Structure

The action vector contains control set-points for:
1. Active power for non-slack generators
2. Reactive power for non-slack generators
3. Active power for storage units
4. Reactive power for storage units

```mermaid
graph TD
    subgraph "Action Vector Structure"
        Action["action (vector)"]
        Action --> P_Gen["P set-points for generators"]
        Action --> Q_Gen["Q set-points for generators"]
        Action --> P_Des["P set-points for storage units"]
        Action --> Q_Des["Q set-points for storage units"]
    end
    
    subgraph "Action Processing"
        P_Gen --> P_Set_Points["P_set_points dictionary"]
        Q_Gen --> Q_Set_Points["Q_set_points dictionary"]
        P_Des --> P_Set_Points
        Q_Des --> Q_Set_Points
        
        P_Set_Points --> Sim["simulator.transition()"]
        Q_Set_Points --> Sim
    end
```

Sources: [gym_anm/envs/anm_env.py:475-495](), [gym_anm/envs/anm_env.py:392-410]()

## Reward Structure

The reward signal in `ANMEnv` is composed of two main components:
1. Energy loss cost - represents the physical losses in the network
2. Constraint violation penalty - penalizes violations of operational constraints

The reward is calculated as the negative of these costs, which may be clipped based on the `costs_clipping` parameter.

| Component | Description | Clipping |
|-----------|-------------|----------|
| Energy Loss | Physical energy loss in the network | Clipped to `costs_clipping[0]` |
| Penalty | Violations of operational constraints | Clipped to `costs_clipping[1]` |
| Terminal State | Very large negative reward | `-costs_clipping[1] / (1 - gamma)` |

Sources: [gym_anm/envs/anm_env.py:424-432]()

## Customization Points

To create a custom environment based on `ANMEnv`, two abstract methods must be implemented:

### 1. `init_state()`

This method samples an initial state for the environment. It should return a vector that includes all necessary state variables for the power grid.

Sources: [gym_anm/envs/anm_env.py:158-170]()

### 2. `next_vars(s_t)`

This method samples internal variables for the next time step. It should return a vector containing:
- Load injections (`P_l`)
- Maximum generation from non-slack generators (`P_g^{(max)}`)
- Auxiliary variables

Sources: [gym_anm/envs/anm_env.py:172-191]()

Additionally, the `render()` and `close()` methods should be implemented to provide visualization capabilities.

Sources: [gym_anm/envs/anm_env.py:455-473]()

## Environment Life Cycle

```mermaid
stateDiagram-v2
    [*] --> Initialization: __init__()
    Initialization --> Ready: Constructor completed
    Ready --> Running: reset()
    Running --> Running: step()
    Running --> Terminal: step() (if terminated)
    Running --> Ready: reset()
    Terminal --> Ready: reset()
    Ready --> [*]: close()
    Terminal --> [*]: close()
```

Sources: [gym_anm/envs/anm_env.py:79-157](), [gym_anm/envs/anm_env.py:235-311](), [gym_anm/envs/anm_env.py:333-453]()

## Integration with Power Grid Components

The `ANMEnv` class interacts with various power grid components through the `Simulator` class. The environment handles different types of devices including:

- Loads (passive consumption)
- Generators (power production)
- Storage units (bidirectional power flow)

```mermaid
graph TD
    subgraph "ANMEnv Class"
        State["State Management"]
        Action["Action Handling"]
        Reward["Reward Calculation"]
        Obs["Observation Construction"]
    end
    
    subgraph "Simulator"
        PF["Power Flow Solver"]
        Devices["Device Components"]
        Buses["Bus Components"]
        Branches["Transmission Lines"]
    end
    
    State --> Devices
    Action --> Devices
    Devices --> Buses
    Buses --> Branches
    Branches --> PF
    PF --> Reward
    Devices --> Obs
    Buses --> Obs
    Branches --> Obs
```

Sources: [gym_anm/envs/anm_env.py:133](), [gym_anm/simulator/components/bus.py:5-99](), [gym_anm/simulator/components/devices.py:11-546](), [gym_anm/simulator/components/branch.py:7-199]()

## Summary

The `ANMEnv` base class provides the foundation for creating reinforcement learning environments for active network management. It handles the interaction between RL agents and power grid simulations, manages state and observation spaces, processes actions, and calculates rewards based on energy loss and constraint violations.

To create a custom environment, developers must implement the `init_state()` and `next_vars()` methods, which define the initial state distribution and the stochastic dynamics of the environment. The class follows the Gymnasium interface, making it compatible with standard RL algorithms and frameworks.

---

# Page: Power Grid Simulator

# Power Grid Simulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/stale_issues.yml](.github/workflows/stale_issues.yml)
- [.gitignore](.gitignore)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/topics/rendering.rst](docs/source/topics/rendering.rst)
- [gym_anm/simulator/check_network.py](gym_anm/simulator/check_network.py)
- [gym_anm/simulator/components/__init__.py](gym_anm/simulator/components/__init__.py)
- [gym_anm/simulator/components/constants.py](gym_anm/simulator/components/constants.py)
- [gym_anm/simulator/simulator.py](gym_anm/simulator/simulator.py)
- [tests/envs/__init__.py](tests/envs/__init__.py)
- [tests/envs/custom_obs_space.py](tests/envs/custom_obs_space.py)
- [tests/simulator/test_branch.py](tests/simulator/test_branch.py)
- [tests/simulator/test_bus.py](tests/simulator/test_bus.py)
- [tests/simulator/test_devices.py](tests/simulator/test_devices.py)
- [tests/simulator/test_simulator_basics.py](tests/simulator/test_simulator_basics.py)
- [tests/simulator/test_simulator_transitions.py](tests/simulator/test_simulator_transitions.py)

</details>



## Overview

The Power Grid Simulator is a core component of the gym-anm framework that provides accurate modeling of AC electricity distribution networks. It implements the physics of power flow equations, handles time dynamics, and computes rewards based on operating constraints. This simulator serves as the environment model that reinforcement learning agents interact with through the Environment Base Class ([Section 2.1](#2.1)).

The simulator supports various power grid components including buses, transmission lines, different types of electrical devices (generators, loads, storage units), and accurately models their interactions using AC power flow equations.

Sources: [gym_anm/simulator/simulator.py:15-68]()

## Architecture Overview

The Power Grid Simulator is built around the central `Simulator` class which maintains the state of the power grid and handles the simulation of power flow physics. It works with several specialized component classes that model power grid elements.

```mermaid
classDiagram
    class Simulator {
        +baseMVA: float
        +delta_t: float
        +lamb: int
        +buses: dict
        +branches: dict
        +devices: dict
        +Y_bus: csc_matrix
        +state: dict
        +reset(init_state)
        +transition(P_load, P_potential, P_set_points, Q_set_points)
        +get_action_space()
        +get_state_space()
        +_compute_reward()
    }
    
    class Bus {
        +id: int
        +type: int
        +baseKV: float
        +v_max: float
        +v_min: float
        +is_slack: bool
        +p: float
        +q: float
        +v: complex
    }
    
    class TransmissionLine {
        +f_bus: int
        +t_bus: int
        +r: float
        +x: float
        +b: float
        +rate: float
        +tap: complex
        +compute_currents(v_f, v_t)
        +compute_power_flows(v_f, v_t)
    }
    
    class Device {
        +dev_id: int
        +bus_id: int
        +type: int
        +p_min: float
        +p_max: float
        +q_min: float
        +q_max: float
    }
    
    class Load {
        +qp_ratio: float
        +map_pq(p)
    }
    
    class Generator {
        +is_slack: bool
        +p_pot: float
        +map_pq(p, q)
    }
    
    class StorageUnit {
        +soc: float
        +soc_min: float
        +soc_max: float
        +efficiency: float
        +update_soc(delta_t)
        +map_pq(p, q, delta_t)
    }
    
    Simulator "1" *-- "many" Bus: contains
    Simulator "1" *-- "many" TransmissionLine: contains
    Simulator "1" *-- "many" Device: contains
    Device <|-- Load: extends
    Device <|-- Generator: extends
    Generator <|-- ClassicalGen: extends
    Generator <|-- RenewableGen: extends
    Device <|-- StorageUnit: extends
```

Sources: 
- [gym_anm/simulator/simulator.py:15-684]()
- [gym_anm/simulator/components/__init__.py:1-4]()

## Key Components

### Buses

Buses are the nodes of the power grid where electrical devices can be connected and through which power can flow. Each bus has properties such as voltage magnitude and angle limits.

Key attributes:
- `id`: Unique identifier
- `type`: Bus type (0 for slack bus, 1 for non-slack)
- `baseKV`: Base voltage in kV
- `v_max`/`v_min`: Upper/lower voltage limits (p.u.)
- `is_slack`: Boolean flag for slack bus identification
- `p`/`q`: Active/reactive power injection
- `v`: Complex voltage

Sources: [tests/simulator/test_bus.py:15-36]()

### Devices

Devices represent electrical components connected to the grid. The simulator supports several types of devices:

#### Load

Loads consume power from the grid and have constant power factor (constant Q/P ratio).

Key attributes:
- `qp_ratio`: Power factor (Q/P ratio)
- `p_min`/`p_max`: Power consumption limits

#### Generators

Generators produce power for the grid. Two main types are supported:

1. Classical Generator (`ClassicalGen`): Conventional power generation
2. Renewable Generator (`RenewableGen`): Variable renewable energy sources

Key attributes:
- `is_slack`: Whether it's a slack generator
- `p_pot`: Maximum potential power generation
- `p_min`/`p_max`: Generation limits

#### Storage Units

Energy storage devices that can both consume and produce power.

Key attributes:
- `soc`: State of charge (p.u.)
- `soc_min`/`soc_max`: SOC limits
- `efficiency`: Charging/discharging efficiency
- Update methods to track energy content over time

Sources:
- [tests/simulator/test_devices.py:31-58]()
- [tests/simulator/test_devices.py:100-268]()
- [tests/simulator/test_devices.py:298-522]()

### Transmission Lines

Transmission lines connect buses and allow power to flow between them.

Key attributes:
- `f_bus`/`t_bus`: From/to bus IDs
- `r`/`x`/`b`: Resistance, reactance, and shunt susceptance
- `rate`: Maximum power flow limit
- `tap`: Complex tap ratio (for transformers)
- Methods to compute currents and power flows

Sources: [tests/simulator/test_branch.py:13-137]()

## Network Representation

The Power Grid Simulator builds an internal representation of the power network from a network specification dictionary. This dictionary contains arrays for buses, branches, and devices.

```mermaid
graph TD
    subgraph "Network Specification Dictionary"
        ND["network: dict"]
        BA["bus: array"]
        BRA["branch: array"]
        DA["device: array"]
        BMVA["baseMVA: float"]
    end

    subgraph "Simulator Internal Components"
        SB["Simulator.buses: dict"]
        SBR["Simulator.branches: dict"]
        SD["Simulator.devices: dict"]
        YB["Simulator.Y_bus: matrix"]
    end
    
    ND --> |"passed to"| SI["Simulator.__init__()"]
    BA --> |"creates"| SB
    BRA --> |"creates"| SBR
    DA --> |"creates"| SD
    SI --> |"builds"| YB
    SI --> |"validates specs"| CN["check_network()"]
```

The simulator builds a nodal admittance matrix (`Y_bus`) which represents the connectivity of the network and is used for solving power flow equations.

Sources:
- [gym_anm/simulator/simulator.py:70-181]()
- [gym_anm/simulator/simulator.py:183-199]()
- [gym_anm/simulator/check_network.py:7-64]()

## Simulation Process

The simulation process in the Power Grid Simulator revolves around transitioning the network from one state to another based on control actions. This process involves several key steps:

```mermaid
sequenceDiagram
    participant ANMEnv as "ANMEnv"
    participant Simulator as "Simulator"
    participant LoadFlow as "Power Flow Solver"
    participant Components as "Network Components"
    
    ANMEnv->>Simulator: transition(P_load, P_potential, P_set_points, Q_set_points)
    activate Simulator
    
    Simulator->>Components: Update device power injections
    Components-->>Simulator: Updated devices
    
    Simulator->>Simulator: _get_bus_total_injections()
    
    Simulator->>LoadFlow: solve_pfe_newton_raphson()
    activate LoadFlow
    LoadFlow->>LoadFlow: Solve AC power flow equations
    LoadFlow-->>Simulator: Converged solution (or failure)
    deactivate LoadFlow
    
    Simulator->>Simulator: _gather_state()
    
    Simulator->>Simulator: _compute_reward()
    
    Simulator-->>ANMEnv: Return new state, reward, losses, penalties
    deactivate Simulator
```

### Key Functions in the Simulation Process

1. **Reset** - `reset(init_state)`: Initializes the simulator with a given state
2. **Transition** - `transition(P_load, P_potential, P_set_points, Q_set_points)`: Simulates a transition from current state to next state
3. **Power Flow Calculation** - `solve_pfe_newton_raphson()`: Solves the AC power flow equations using Newton-Raphson method
4. **State Construction** - `_gather_state()`: Constructs a complete state representation
5. **Reward Calculation** - `_compute_reward()`: Calculates rewards based on system performance and constraint violations

Sources:
- [gym_anm/simulator/simulator.py:225-293]() (Reset)
- [gym_anm/simulator/simulator.py:464-537]() (Transition)
- [tests/simulator/test_simulator_transitions.py:189-266]() (Power Flow Validation)

## State Representation

The simulator maintains a comprehensive state representation that captures all relevant electrical quantities. The state is structured as a hierarchical dictionary:

```
state = {
    "bus_p": {"pu": {...}, "MW": {...}},
    "bus_q": {"pu": {...}, "MVAr": {...}},
    "bus_v_magn": {"pu": {...}, "kV": {...}},
    "bus_v_ang": {"rad": {...}, "degree": {...}},
    "dev_p": {"pu": {...}, "MW": {...}},
    "dev_q": {"pu": {...}, "MVAr": {...}},
    "des_soc": {"pu": {...}, "MWh": {...}},
    "gen_p_max": {"pu": {...}, "MW": {...}},
    "branch_p": {"pu": {...}, "MW": {...}},
    "branch_q": {"pu": {...}, "MVAr": {...}},
    "branch_s": {"pu": {...}, "MVA": {...}},
    ...
}
```

Each electrical quantity is available in multiple units (p.u., MW, MVAr, etc.) for convenience. This state representation provides a complete snapshot of the power grid at a given time step.

Sources:
- [gym_anm/simulator/simulator.py:551-636]()
- [gym_anm/simulator/components/constants.py:31-49]()

## Reward Calculation

The simulator calculates rewards based on the system's performance and adherence to operating constraints. The reward function considers:

1. **Energy Losses**: From transmission, generation curtailment, and storage inefficiencies
2. **Constraint Violations**: Penalties for violating voltage limits and thermal limits

The reward equation is:
```
reward = -(e_loss + penalty)
```

Where:
- `e_loss` represents the total energy loss (p.u. per hour)
- `penalty` represents the total penalty for constraint violations, weighted by the lambda parameter

The penalty scales with the magnitude of the violation, incentivizing the agent to maintain the system within safe operating limits.

Sources:
- [gym_anm/simulator/simulator.py:638-683]()
- [tests/simulator/test_simulator_basics.py:247-293]()

## Action Space

The simulator provides methods to define the available control actions that agents can take. The action space includes:

- **Generator Control**: Real and reactive power set-points for non-slack generators
- **Storage Control**: Real and reactive power set-points for energy storage devices

These set-points are then translated into physically feasible power injections during the simulation, accounting for operational constraints.

```python
P_gen_bounds, Q_gen_bounds, P_des_bounds, Q_des_bounds = simulator.get_action_space()
```

The bounds returned are loose, serving as an indication of the range of actions available. During the transition process, these actions are mapped onto physically feasible values.

Sources: [gym_anm/simulator/simulator.py:341-380]()

## Integration with Environments

The Simulator class is designed to be used by the ANMEnv base class. The environment interfaces with the simulator by:

1. Providing action translations from the agent's action space to the simulator's expected inputs
2. Receiving states, rewards, and termination signals from the simulator
3. Constructing observations from the simulator's state dictionary

```mermaid
flowchart LR
    subgraph "gym-anm Framework"
        Agent["RL Agent"] -->|"actions"| ANMEnv["ANMEnv Base Class"]
        ANMEnv -->|"observations,\nrewards"| Agent
        
        ANMEnv -->|"P_load, P_potential,\nP_set_points, Q_set_points"| Simulator["Power Grid Simulator"]
        Simulator -->|"state, reward,\ne_loss, penalty"| ANMEnv
        
        subgraph "Simulator Components"
            Simulator --> Buses["Buses"]
            Simulator --> Branches["Transmission Lines"]
            Simulator --> Devices["Electrical Devices"]
            Simulator --> PFSolver["Power Flow Solver"]
        end
    end
```

This integration allows for a clean separation between the reinforcement learning components and the power system modeling, making the framework extensible and modular.

Sources: [tests/envs/custom_obs_space.py:31-73]()

## Summary

The Power Grid Simulator component provides a physically accurate representation of electrical distribution networks for reinforcement learning applications. It:

1. Models buses, transmission lines, and various electrical devices
2. Solves AC power flow equations to determine the system state
3. Calculates rewards based on energy efficiency and constraint violations
4. Provides an interface for reinforcement learning environments to control the power grid

This simulator enables the development and testing of control algorithms for Active Network Management in electricity distribution networks, supporting the broader goals of the gym-anm framework.

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/topics/about.rst](docs/source/topics/about.rst)
- [examples/mpc_constant.py](examples/mpc_constant.py)
- [examples/mpc_perfect.py](examples/mpc_perfect.py)
- [gym_anm/__init__.py](gym_anm/__init__.py)
- [tests/test_dcopf_agent.py](tests/test_dcopf_agent.py)

</details>



This page provides an overview of the reinforcement learning environments available in `gym-anm`. These environments simulate power grid management scenarios and follow the Gymnasium interface, making them compatible with standard reinforcement learning algorithms. For information about the underlying power grid simulator, see [Power Grid Simulator](#2.2), and for details on creating your own custom environments, see [Creating Custom Environments](#3.3).

## Environment Overview

The `gym-anm` package provides standardized reinforcement learning environments for Active Network Management (ANM) in electricity distribution networks. These environments are designed to allow reinforcement learning agents to learn optimal control strategies for managing power grids with renewable energy sources and storage units.

```mermaid
classDiagram
    class ANMEnv {
        +simulator: Simulator
        +observation_space: gym.Space
        +action_space: gym.Space
        +reward_range: tuple
        +metadata: dict
        +render_mode: str
        +reset(seed, options)
        +step(action)
        +render()
        +close()
    }
    
    class ANM6 {
        +n_buses: int
        +n_lines: int
        +n_loads: int
        +n_generators: int
        +n_storage: int
        +delta_t: float
        +gamma: float
        +reset(seed, options)
        +obs_func(state)
        +reward_func(state, action, next_state)
    }
    
    class ANM6Easy {
        +n_buses: int
        +n_lines: int
        +n_loads: int
        +n_generators: int
        +n_storage: int
        +delta_t: float
        +gamma: float
        +reset(seed, options)
        +obs_func(state)
        +reward_func(state, action, next_state)
    }
    
    ANMEnv <|-- ANM6
    ANMEnv <|-- ANM6Easy
```

Sources: [gym_anm/__init__.py]()

## Available Environments

Currently, `gym-anm` provides the following environments:

| Environment | Description | Grid Topology | Registered ID |
|-------------|-------------|--------------|---------------|
| `ANM6` | A 6-bus distribution network with renewable generation and energy storage | 6 buses, 5 lines | N/A (must be instantiated directly) |
| `ANM6Easy` | A simplified version of ANM6 with easier control requirements | 6 buses, 5 lines | "ANM6Easy-v0" |

The `ANM6Easy` environment is registered with Gymnasium and can be created using `gym.make("ANM6Easy-v0")`.

Sources: [gym_anm/__init__.py:8-11](), [examples/mpc_constant.py:16](), [examples/mpc_perfect.py:15]()

## Environment Structure

All environments in `gym-anm` inherit from the base class `ANMEnv`, which implements the Gymnasium interface. Each environment is defined by:

1. A power grid topology with buses, lines, and devices (loads, generators, and storage units)
2. Observation and action spaces
3. Reset, step, and render methods
4. A reward function
5. Termination conditions

```mermaid
flowchart TD
    subgraph "Environment Components"
        A["Observation Space"] --> E["ANMEnv"]
        B["Action Space"] --> E
        C["Reward Function"] --> E
        D["Termination Conditions"] --> E
        E --> F["Power Grid Simulator"]
    end
    
    subgraph "Environment Methods"
        E --> G["reset()"]
        E --> H["step(action)"]
        E --> I["render()"]
        E --> J["close()"]
    end
    
    F --> K["Power Flow\nCalculations"]
    G --> L["Initial State"]
    H --> M["State Transition"]
    H --> N["Reward Calculation"]
    I --> O["Visualization"]
```

Sources: [gym_anm/__init__.py:6]()

## Environment-Agent Interaction

The standard interaction loop between an agent and an environment follows the Gymnasium interface:

```mermaid
sequenceDiagram
    participant Agent
    participant Env as ANMEnv
    participant Sim as Simulator
    
    Agent->>Env: reset()
    Env->>Sim: reset(init_state)
    Sim-->>Env: initial state
    Env-->>Agent: initial observation, info
    
    loop Episode
        Agent->>Agent: select action
        Agent->>Env: step(action)
        Env->>Sim: transition(action)
        Sim-->>Env: new state
        Env->>Env: calculate reward
        Env->>Env: check termination
        Env-->>Agent: observation, reward, terminated, truncated, info
        opt if render_mode is set
            Env->>Env: render()
        end
    end
    
    Agent->>Env: close()
```

Sources: [examples/mpc_constant.py:17-27](), [examples/mpc_perfect.py:16-26]()

## Using Environments

### Creating an Environment

To create an environment, you can use the Gymnasium API:

```python
import gymnasium as gym
env = gym.make("ANM6Easy-v0")
```

For environments that aren't registered with Gymnasium, you can instantiate them directly:

```python
from gym_anm.envs import ANM6
env = ANM6()
```

### Interacting with an Environment

The interaction pattern follows the standard Gymnasium interface:

```python
# Reset the environment
observation, info = env.reset()

# Run an episode
for t in range(max_steps):
    # Select an action
    action = agent.act(observation)
    
    # Take a step in the environment
    observation, reward, terminated, truncated, info = env.step(action)
    
    # Check if episode is done
    if terminated or truncated:
        break

# Close the environment
env.close()
```

Sources: [examples/mpc_constant.py:16-27](), [examples/mpc_perfect.py:15-26]()

## Environment Constraints and Physics

The environments enforce various physical constraints related to power grid operation:

1. Power flow constraints at each bus
2. Power generation limits for each generator
3. State of charge limits for storage units
4. Voltage angle constraints
5. Line thermal limits

These constraints ensure that the simulated environment behaves realistically according to power system physics.

```mermaid
flowchart TD
    subgraph "Environment Constraints"
        A["Power Flow\nConstraints"]
        B["Generation\nLimits"]
        C["Storage\nLimits"]
        D["Voltage\nConstraints"]
        E["Thermal\nLimits"]
    end
    
    subgraph "Environment State"
        F["Bus Voltages"]
        G["Line Flows"]
        H["Device Powers"]
        I["Storage SOC"]
    end
    
    A --> F
    A --> G
    B --> H
    C --> I
    D --> F
    E --> G
```

Sources: [tests/test_dcopf_agent.py:65-109]()

The ANM6Easy environment, for example, enforces constraints such as:
- DC power flow equations at each bus
- Generation limited by available potential power
- Storage state of charge within limits
- Voltage angles within bounds (slack bus at 0)

## Summary

The environments in `gym-anm` provide realistic power grid simulations for reinforcement learning research. They implement the Gymnasium interface, making them compatible with existing RL algorithms and frameworks. The currently available environments (ANM6 and ANM6Easy) represent distribution networks with renewable generation and energy storage, providing a platform for developing and testing control strategies for modern power grids.

For more detailed information about specific environments, see [ANM6 Environment](#3.1) and [ANM6Easy Environment](#3.2).

---

# Page: ANM6Easy Environment

# ANM6Easy Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_anm/envs/anm6_env/anm6_easy.py](gym_anm/envs/anm6_env/anm6_easy.py)
- [gym_anm/envs/anm6_env/network.py](gym_anm/envs/anm6_env/network.py)
- [gym_anm/envs/anm6_env/rendering/py/constants.py](gym_anm/envs/anm6_env/rendering/py/constants.py)
- [gym_anm/envs/anm6_env/utils.py](gym_anm/envs/anm6_env/utils.py)
- [gym_anm/utils.py](gym_anm/utils.py)

</details>



## Introduction

The ANM6Easy Environment is a simplified version of the [ANM6 Environment](#3.1) for reinforcement learning in Active Network Management (ANM) applications. It provides a fully observable environment with deterministic time-varying load and generation profiles, making it an excellent starting point for researchers and developers new to power system control.

Sources: [gym_anm/envs/anm6_env/anm6_easy.py:8-9]()

## Environment Overview

```mermaid
classDiagram
    class ANM6 {
        +observation: str
        +K: int
        +delta_t: float
        +gamma: float
        +lamb: int
        +aux_bounds: array
        +costs_clipping: tuple
        +step(action)
        +reset()
        +render()
    }
    
    class ANM6Easy {
        +P_loads: array
        +P_maxs: array
        +init_state()
        +next_vars(s_t)
        +reset()
    }
    
    ANM6 <|-- ANM6Easy : inherits
```

The ANM6Easy environment inherits from the ANM6 environment class but provides a simplified setup with deterministic load and generation profiles for a 24-hour period. It models a 6-bus distribution network with residential and industrial loads, renewable generation sources, and an energy storage system.

Sources: [gym_anm/envs/anm6_env/anm6_easy.py:8-19]()

## Configuration Parameters

The ANM6Easy environment is configured with the following parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| observation | "state" | Fully observable environment |
| K | 1 | Number of auxiliary variables (time index) |
| delta_t | 0.25 | Time step duration (15 minutes) |
| gamma | 0.995 | Discount factor |
| lamb | 100 | Scaling factor for costs |
| aux_bounds | [0, 96-1] | Bounds for auxiliary variable (time index) |
| costs_clipping | (1, 100) | Clipping range for costs |

Sources: [gym_anm/envs/anm6_env/anm6_easy.py:11-19]()

## Network Topology

The ANM6Easy environment uses a 6-bus distribution network with various devices connected to different buses.

```mermaid
graph TD
    subgraph "Network Topology"
        B0["Bus 0 (Slack)"]
        B1["Bus 1"]
        B2["Bus 2"]
        B3["Bus 3"]
        B4["Bus 4"]
        B5["Bus 5"]
        
        D0["Device 0: Slack Generator"]
        D1["Device 1: Residential Load"]
        D2["Device 2: PV Generation"]
        D3["Device 3: Industrial Load"]
        D4["Device 4: Wind Farm"]
        D5["Device 5: EV Charging Station"]
        D6["Device 6: Energy Storage"]
        
        B0 --- B1
        B1 --- B2
        B1 --- B3
        B2 --- B4
        B2 --- B5
        
        D0 --- B0
        D1 --- B3
        D2 --- B3
        D3 --- B4
        D4 --- B4
        D5 --- B5
        D6 --- B5
    end
```

The network includes:
- A slack bus (Bus 0) connected to a slack generator
- Residential load and PV generation at Bus 3
- Industrial load and wind farm at Bus 4
- EV charging station and energy storage at Bus 5

Sources: [gym_anm/envs/anm6_env/network.py:49-82]()

## State Representation

The state in ANM6Easy is represented by a vector with the following components:

```mermaid
graph TD
    State["State Vector Components"]
    P["Active Power Injections (P)"]
    Q["Reactive Power Injections (Q)"]
    SOC["Storage State of Charge"]
    PGmax["Maximum Generator Production"]
    Time["Time Index"]
    
    State --> P
    State --> Q
    State --> SOC
    State --> PGmax
    State --> Time
    
    P --> P0["P0: Slack generator"]
    P --> P1["P1: Residential load"]
    P --> P2["P2: PV generation"]
    P --> P3["P3: Industrial load"]
    P --> P4["P4: Wind farm"]
    P --> P5["P5: EV charging"]
    P --> P6["P6: Energy storage"]
    
    Q --> Q0["Q0: Slack generator"]
    Q --> Q1["Q1: Residential load"]
    Q --> Q2["Q2: PV generation"]
    Q --> Q3["Q3: Industrial load"]
    Q --> Q4["Q4: Wind farm"]
    Q --> Q5["Q5: EV charging"]
    Q --> Q6["Q6: Energy storage"]
    
    SOC --> SOC6["SOC: Energy storage unit"]
    
    PGmax --> PGmax2["PGmax2: PV max generation"]
    PGmax --> PGmax4["PGmax4: Wind max generation"]
    
    Time --> TimeIdx["Time index (0-95)"]
```

The state vector has the structure:
- Active power injections for all 7 devices
- Reactive power injections for all 7 devices
- State of charge for the storage unit
- Maximum potential generation for the 2 renewable generators
- Time index representing the period within the 24-hour cycle (0-95)

Sources: [gym_anm/envs/anm6_env/anm6_easy.py:25-52]()

## Time Series Data

The ANM6Easy environment incorporates deterministic 24-hour time series for both loads and maximum generation:

### Load Profiles

The environment includes three load profiles with 96 time steps (15-minute intervals):
1. Residential load (Device 1): Follows a typical residential consumption pattern
2. Industrial load (Device 3): Represents a more constant industrial consumption pattern
3. EV charging station (Device 5): Represents concentrated evening charging patterns

### Generation Profiles

The environment includes two generation profiles:
1. PV generation (Device 2): Follows solar availability with peak during midday
2. Wind farm (Device 4): Represents wind patterns with higher generation at night

These profiles are created using piecewise linear functions that create realistic daily patterns.

Sources: [gym_anm/envs/anm6_env/anm6_easy.py:77-132]()

## Environment Initialization

When initialized, the ANM6Easy environment:

1. Sets a random starting time within the 24-hour cycle
2. Initializes loads according to the time series at the selected time
3. Initializes generators at their maximum potential output for the selected time
4. Randomly initializes reactive power injections within allowed limits
5. Randomly initializes the storage unit's state of charge

The initialization process creates a realistic starting state that is consistent with the time of day.

Sources: [gym_anm/envs/anm6_env/anm6_easy.py:25-52]()

## Environment Dynamics

### Time Progression

```mermaid
flowchart LR
    S["State at time t"]
    A["Action"]
    NV["next_vars() function"]
    NP["P_loads, P_maxs lookup"]
    NS["State at time t+1"]
    
    S --> A
    S --> NV
    NV --> NP
    NP --> NS
    A --> NS
```

The environment progresses through time by:
1. Advancing the time index in a circular manner (0 to 95, then back to 0)
2. Updating load and generation values based on the time series data
3. Computing grid power flows based on the actions taken

The `next_vars()` method handles this time progression and updates auxiliary variables based on the current time index.

Sources: [gym_anm/envs/anm6_env/anm6_easy.py:54-65]()

## Environment Reset

When reset, the ANM6Easy environment:
1. Calls the parent class reset method
2. Updates the simulation date based on the new time index
3. Returns the initial observation and info dictionary

The reset method ensures that the visualization and time-keeping systems are properly synchronized.

Sources: [gym_anm/envs/anm6_env/anm6_easy.py:67-74]()

## Usage Example

To use the ANM6Easy environment:

```python
import gym
import gym_anm

# Create the environment
env = gym.make('ANM6Easy-v0')

# Reset the environment
observation, info = env.reset()

# Run a simple simulation
for _ in range(50):
    # Take a random action
    action = env.action_space.sample()
    
    # Step the environment
    observation, reward, terminated, truncated, info = env.step(action)
    
    # Render if desired
    env.render()
    
    if terminated or truncated:
        observation, info = env.reset()
```

This example demonstrates creating the environment, resetting it to get an initial observation, and then stepping through a simulation with random actions.

Sources: [gym_anm/envs/anm6_env/anm6_easy.py:135-151]()

## Differences from ANM6 Environment

The key differences between ANM6Easy and the standard [ANM6 Environment](#3.1) are:

1. **Simplified Observation**: ANM6Easy is fully observable, providing the complete state as observation
2. **Deterministic Load/Generation**: Uses fixed 24-hour profiles for loads and maximum generation
3. **Simplified Time Representation**: Uses a single auxiliary variable to track time of day
4. **Fixed Parameters**: Uses fixed parameters for time step, gamma, and lambda values
5. **Simplified Reset**: Modified reset behavior that properly handles time-of-day

These simplifications make ANM6Easy a more approachable starting point for researchers new to power system control.

Sources: [gym_anm/envs/anm6_env/anm6_easy.py:8-19]()

---

# Page: Agents

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/topics/_autosummary/gym_anm.agents.rst](docs/source/topics/_autosummary/gym_anm.agents.rst)
- [docs/source/topics/_autosummary/gym_anm.envs.anm6_env.anm6.ANM6.rst](docs/source/topics/_autosummary/gym_anm.envs.anm6_env.anm6.ANM6.rst)
- [docs/source/topics/_autosummary/gym_anm.envs.anm6_env.anm6_easy.ANM6Easy.rst](docs/source/topics/_autosummary/gym_anm.envs.anm6_env.anm6_easy.ANM6Easy.rst)
- [docs/source/topics/_autosummary/gym_anm.envs.anm6_env.rendering.py.rst](docs/source/topics/_autosummary/gym_anm.envs.anm6_env.rendering.py.rst)
- [docs/source/topics/_autosummary/gym_anm.envs.anm6_env.rendering.rst](docs/source/topics/_autosummary/gym_anm.envs.anm6_env.rendering.rst)
- [docs/source/topics/_autosummary/gym_anm.envs.anm6_env.rst](docs/source/topics/_autosummary/gym_anm.envs.anm6_env.rst)
- [docs/source/topics/_autosummary/gym_anm.envs.anm_env.ANMEnv.rst](docs/source/topics/_autosummary/gym_anm.envs.anm_env.ANMEnv.rst)
- [docs/source/topics/_autosummary/gym_anm.envs.rst](docs/source/topics/_autosummary/gym_anm.envs.rst)
- [docs/source/topics/_autosummary/gym_anm.rst](docs/source/topics/_autosummary/gym_anm.rst)
- [docs/source/topics/_autosummary/gym_anm.simulator.components.rst](docs/source/topics/_autosummary/gym_anm.simulator.components.rst)
- [docs/source/topics/_autosummary/gym_anm.simulator.rst](docs/source/topics/_autosummary/gym_anm.simulator.rst)
- [gym_anm/agents/__init__.py](gym_anm/agents/__init__.py)
- [gym_anm/agents/mpc.py](gym_anm/agents/mpc.py)
- [gym_anm/agents/mpc_constant.py](gym_anm/agents/mpc_constant.py)
- [gym_anm/agents/mpc_perfect.py](gym_anm/agents/mpc_perfect.py)

</details>



This page documents the agent implementations provided in the `gym-anm` framework. Agents are responsible for generating control actions to manage the electrical distribution network by interacting with the environments defined in [Environments](#3). This document focuses specifically on the Model Predictive Control (MPC) based agents that are included in the framework.

## Agent Architecture Overview

The `gym-anm` framework provides a set of MPC-based agents that implement control policies for Active Network Management. These agents interact with the environment by observing the state of the power grid and computing optimal control actions through solving a DC Optimal Power Flow (DC OPF) problem.

```mermaid
classDiagram
    class MPCAgent {
        +__init__(simulator, action_space, gamma, safety_margin, planning_steps)
        +act(env)
        +forecast(env)* 
        -_solve(simulator, load_forecasts, gen_forecasts)
        -_create_optimization_problem()
        -_single_step_optimization_problem()
        -_update_parameters()
    }
    
    class MPCAgentConstant {
        +__init__()
        +forecast(env)
    }
    
    class MPCAgentPerfect {
        +__init__()
        +forecast(env)
    }
    
    MPCAgent <|-- MPCAgentConstant: extends
    MPCAgent <|-- MPCAgentPerfect: extends
    
    note for MPCAgent "Abstract base class\nRequires subclasses to\nimplement forecast()"
```

Sources: [gym_anm/agents/mpc.py](), [gym_anm/agents/mpc_constant.py](), [gym_anm/agents/mpc_perfect.py](), [gym_anm/agents/__init__.py]()

## Agent-Environment Interaction Flow

The MPC agents interact with the environment following the standard reinforcement learning loop, but with a more sophisticated action selection mechanism that solves an optimization problem.

```mermaid
sequenceDiagram
    participant Agent as MPCAgent
    participant Env as ANMEnv
    participant Opt as "DC OPF Optimizer"
    
    Agent->>Env: act(env)
    Env-->>Agent: environment state
    Agent->>Agent: forecast(env)
    Note over Agent: Generate load/generation forecasts
    Agent->>Opt: _solve(simulator, forecasts)
    Opt->>Opt: _create_optimization_problem()
    Opt->>Opt: Solve DC OPF
    Opt-->>Agent: optimal control actions
    Agent->>Agent: Clip actions to action space
    Agent-->>Env: return action vector
```

Sources: [gym_anm/agents/mpc.py:321-343]()

## Model Predictive Control (MPC) Agents

### Base MPC Agent

The `MPCAgent` class is an abstract base class for MPC-based policies that solve a DC Optimal Power Flow problem. It accesses the full state of the distribution network and solves an N-stage optimization problem to determine the optimal control actions.

Key features of the `MPCAgent`:

- Implements the DC Optimal Power Flow algorithm which relies on specific power system assumptions
- Supports multi-step planning through the `planning_steps` parameter
- Requires subclasses to implement the `forecast()` method
- Constructs and solves the optimization problem using CVXPY

The `MPCAgent` initializer accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| simulator | Simulator | The electricity distribution network simulator |
| action_space | Box | The action space of the environment |
| gamma | float | Discount factor in [0, 1] |
| safety_margin | float | Safety margin constant for line constraints |
| planning_steps | int | Number of time steps in the optimization horizon |

Sources: [gym_anm/agents/mpc.py:8-31](), [gym_anm/agents/mpc.py:32-82]()

### Constant Forecast Agent (MPCAgentConstant)

The `MPCAgentConstant` class extends the base `MPCAgent` and implements a constant forecast strategy. It assumes that the future demand and generation remain constant over the optimization horizon, using the current values as the forecast.

Implementation details:
- Uses the current load power injections as the forecast for all future steps
- Uses the current maximum generation from non-slack generators as the forecast for all future steps
- Duplicates these values for each time step in the planning horizon

Sources: [gym_anm/agents/mpc_constant.py:7-35]()

### Perfect Forecast Agent (MPCAgentPerfect)

The `MPCAgentPerfect` class extends the base `MPCAgent` and implements a perfect forecast strategy. It assumes perfect knowledge of future demand and generation, which is typically available in the environment's time series data.

Implementation details:
- Extracts the time series of demand and maximum generation from the environment
- Selects the appropriate slice of the time series based on the current time index
- Handles cases where the planning horizon spans more than a single day

Sources: [gym_anm/agents/mpc_perfect.py:7-40]()

## Optimization Problem Structure

The MPC agents formulate and solve a DC Optimal Power Flow optimization problem to determine optimal control actions. This section details the structure of this optimization problem.

```mermaid
flowchart TD
    subgraph "Optimization Problem"
        Obj["Objective Function:\n- Minimize conventional generation\n- Minimize line congestion"]
        Vars["Variables:\n- Bus voltage angles\n- Device power injections"]
        Const["Constraints:\n- Power flow equations\n- Device limits\n- Line thermal limits\n- Storage constraints"]
    end
    
    subgraph "Forecast Methods"
        ForecastC["MPCAgentConstant:\nAssume constant values"]
        ForecastP["MPCAgentPerfect:\nUse perfect forecasts"]
    end
    
    Obj --> Solve
    Vars --> Solve
    Const --> Solve
    ForecastC --> Input
    ForecastP --> Input
    
    Input["Input Parameters:\n- Load forecasts\n- Generation forecasts\n- Current state of charge"]
    Solve["Solve with CVXPY"]
    Output["Output:\n- Generator set points\n- Storage device set points"]
    
    Input --> Solve
    Solve --> Output
```

Sources: [gym_anm/agents/mpc.py:161-200](), [gym_anm/agents/mpc.py:202-319]()

### DC OPF Formulation

The DC Optimal Power Flow problem is formulated based on several assumptions:

1. Transmission lines are lossless (r_{ij} = 0)
2. The difference between adjacent bus voltage angles is small
3. Nodal voltage magnitudes are close to unity (|V_{i}| = 1)

Key components of the optimization problem:

- **Variables**: Bus voltage angles, device power injections
- **Objective**: Minimize conventional generation and line congestion
- **Constraints**:
  - Power flow equations
  - Generator output limits
  - Storage unit state of charge limits
  - Line thermal limits

The optimization problem is solved for multiple time steps (N-stage) to account for future system states, with the control actions from the first stage being applied to the environment.

Sources: [gym_anm/agents/mpc.py:9-30](), [gym_anm/agents/mpc.py:125-140](), [gym_anm/agents/mpc.py:202-319]()

## Using MPC Agents

To use an MPC agent with a `gym-anm` environment:

```python
# Create an environment
env = gym.make('ANM6Easy-v0')

# Initialize an agent with appropriate parameters
agent = MPCAgentConstant(
    simulator=env.simulator,
    action_space=env.action_space,
    gamma=0.95,
    safety_margin=0.9,
    planning_steps=3
)

# Interact with the environment
obs, info = env.reset()
for _ in range(100):
    action = agent.act(env)
    obs, reward, terminated, truncated, info = env.step(action)
    if terminated or truncated:
        obs, info = env.reset()
```

Sources: [gym_anm/agents/mpc.py:321-343]()

## Customizing Agents

To create a custom MPC-based agent, you can extend the `MPCAgent` base class and implement the required `forecast()` method:

```python
class MyCustomMPCAgent(MPCAgent):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add any custom initialization here
        
    def forecast(self, env):
        # Implement your custom forecasting logic
        # Must return P_load_forecast and P_gen_forecast
        # with appropriate shapes
        
        # Example:
        P_load_forecast = ...  # Shape: (n_load, planning_steps)
        P_gen_forecast = ...  # Shape: (n_gen-1, planning_steps)
        
        return P_load_forecast, P_gen_forecast
```

The `forecast()` method is a critical component of MPC agents, as it provides predictions of future load demand and maximum generation capacity that are used to solve the multi-stage optimization problem.

Sources: [gym_anm/agents/mpc.py:345-370](), [gym_anm/agents/mpc_constant.py:21-35](), [gym_anm/agents/mpc_perfect.py:21-40]()

---

# Page: MPC Agents

# MPC Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/topics/_autosummary/gym_anm.agents.mpc.MPCAgent.rst](docs/source/topics/_autosummary/gym_anm.agents.mpc.MPCAgent.rst)
- [docs/source/topics/_autosummary/gym_anm.agents.mpc_constant.MPCAgentConstant.rst](docs/source/topics/_autosummary/gym_anm.agents.mpc_constant.MPCAgentConstant.rst)
- [docs/source/topics/_autosummary/gym_anm.agents.mpc_constant.rst](docs/source/topics/_autosummary/gym_anm.agents.mpc_constant.rst)
- [docs/source/topics/_autosummary/gym_anm.agents.mpc_perfect.MPCAgentPerfect.rst](docs/source/topics/_autosummary/gym_anm.agents.mpc_perfect.MPCAgentPerfect.rst)
- [docs/source/topics/_autosummary/gym_anm.agents.mpc_perfect.rst](docs/source/topics/_autosummary/gym_anm.agents.mpc_perfect.rst)
- [docs/source/topics/_autosummary/gym_anm.errors.rst](docs/source/topics/_autosummary/gym_anm.errors.rst)
- [docs/source/topics/mpc.rst](docs/source/topics/mpc.rst)
- [gym_anm/agents/__init__.py](gym_anm/agents/__init__.py)
- [gym_anm/agents/mpc.py](gym_anm/agents/mpc.py)
- [gym_anm/agents/mpc_constant.py](gym_anm/agents/mpc_constant.py)
- [gym_anm/agents/mpc_perfect.py](gym_anm/agents/mpc_perfect.py)

</details>



This page documents the Model Predictive Control (MPC) agents provided in the `gym-anm` package. These agents implement policies based on solving Direct Current Optimal Power Flow (DC OPF) problems over multiple time steps. For information about specific MPC agent implementations with different forecasting strategies, see [Constant Forecast Agent](#4.2) and [Perfect Forecast Agent](#4.3).

## Overview

The MPC agents in `gym-anm` are designed to control electrical distribution networks by solving optimization problems that minimize operational costs while respecting physical and operational constraints. They use Model Predictive Control, a control strategy that solves an optimization problem over a finite time horizon at each time step, but only applies the first control action.

```mermaid
classDiagram
    class MPCAgent {
        +safety_margin: float
        +planning_steps: int
        +gamma: float
        +forecast(env)
        +act(env)
        +_solve(simulator, load_forecasts, gen_forecasts)
        +_create_optimization_problem()
    }
    
    class MPCAgentConstant {
        +forecast(env)
    }
    
    class MPCAgentPerfect {
        +forecast(env)
    }
    
    MPCAgent <|-- MPCAgentConstant: extends
    MPCAgent <|-- MPCAgentPerfect: extends
```

**Class Hierarchy of MPC Agents**

Sources: [gym_anm/agents/mpc.py](), [gym_anm/agents/mpc_constant.py](), [gym_anm/agents/mpc_perfect.py](), [gym_anm/agents/__init__.py]()

## Base MPC Agent

The `MPCAgent` class serves as the base class for all MPC-based policies in the framework. It implements the core functionality for solving DC OPF problems but leaves the forecasting strategy to be implemented by subclasses.

### Key Assumptions

The DC OPF formulation relies on the following assumptions:

1. Transmission lines are lossless (resistance = 0)
2. Differences between adjacent bus voltage angles are small
3. Nodal voltage magnitudes are close to unity (1.0 per unit)

### Parameters

- `simulator`: The power grid simulator object
- `action_space`: The action space of the environment (used to clip actions)
- `gamma`: Discount factor in [0, 1]
- `safety_margin`: Safety margin constant (β) to constrain power flow on transmission lines
- `planning_steps`: Number of future time steps considered in the optimization

Sources: [gym_anm/agents/mpc.py:32-49]()

### Workflow

The MPC agent follows a specific workflow when interacting with the environment:

```mermaid
sequenceDiagram
    participant "Environment" as env
    participant "MPCAgent" as agent
    participant "DC OPF Solver" as solver
    
    env->>agent: Request action
    agent->>agent: forecast(env)
    Note over agent: Generate forecasts of load and generation
    agent->>solver: _solve(simulator, forecasts)
    Note over solver: Set up optimization parameters
    solver->>solver: Solve DC OPF problem
    solver->>agent: Return optimal control values
    agent->>env: Return clipped action
```

**MPC Agent Workflow**

Sources: [gym_anm/agents/mpc.py:321-343](), [gym_anm/agents/mpc.py:372-393]()

### Optimization Problem

The `MPCAgent` solves a multi-stage DC OPF problem that includes:

1. **Variables**:
   - Bus voltage angles
   - Device power injections

2. **Constraints**:
   - Power flow equations
   - Generator limits
   - Storage unit limits (state of charge, power)
   - Voltage angle limits
   - Branch power flow limits

3. **Objective function**:
   - Minimize conventional generation
   - Minimize branch power flow constraint violations

Sources: [gym_anm/agents/mpc.py:161-200](), [gym_anm/agents/mpc.py:202-319]()

## Forecasting Strategy

The base `MPCAgent` class requires subclasses to implement the `forecast()` method, which predicts future load demand and maximum generation over the optimization horizon:

```python
def forecast(self, env):
    """
    Forecast the demand and generation over the optimization horizon.
    
    Returns
    -------
    P_load_forecast : array_like
        A (N_load, N) array of forecasted load power injections
    P_gen_forecast : array_like
        A (N_gen-1, N) array of forecasted maximum generation from non-slack generators
    """
    raise NotImplementedError()
```

Sources: [gym_anm/agents/mpc.py:345-370]()

## Integration with Environment

The MPC agents interact with the `gym-anm` environment through the `act()` method, which:

1. Obtains forecasts of load and generation
2. Solves the DC OPF problem
3. Returns the optimal control actions (clipped to the action space)

```mermaid
graph TD
    subgraph "MPCAgent"
        forecast["forecast(env)"]
        solve["_solve(simulator, forecasts)"]
        clip["Clip actions to action space"]
    end
    
    subgraph "Environment"
        state["Environment State"]
        sim["Power Grid Simulator"]
        step["step(action)"]
    end
    
    state --> forecast
    forecast --> solve
    solve --> clip
    clip --> step
    sim --> solve
```

**MPC Agent Integration with Environment**

Sources: [gym_anm/agents/mpc.py:321-343]()

## Technical Implementation Details

### Optimization Variables

The optimization problem uses CVXPY to define and solve the DC OPF problem. The main variables include:

- `V_bus_ang`: Bus voltage angles
- `P_dev`: Device power injections
- `P_bus`: Bus power injections (derived from P_dev)
- `P_branch`: Branch power flows (derived from V_bus_ang)

For the multi-stage problem, these variables are defined for each time step in the planning horizon.

Sources: [gym_anm/agents/mpc.py:100-107](), [gym_anm/agents/mpc.py:230-237]()

### Solving the DC OPF

The DC OPF problem is formulated as a convex optimization problem and solved using CVXPY. The solution process includes:

1. Creating the optimization problem (once, during the first call to `act()`)
2. Updating time-varying parameters (forecasts, state of charge)
3. Solving the convex program
4. Extracting the control variables (generator and storage unit setpoints)

The control variables are returned as an action vector compatible with the environment's action space.

Sources: [gym_anm/agents/mpc.py:372-393](), [gym_anm/agents/mpc.py:395-419]()

## Summary

The MPC agents in `gym-anm` provide a framework for control policies based on solving DC OPF problems. The base `MPCAgent` class implements the core functionality, while specific forecasting strategies are implemented in subclasses like `MPCAgentConstant` and `MPCAgentPerfect`. These agents can be used as baseline policies for comparison with reinforcement learning agents or as practical control solutions for active network management.

Sources: [gym_anm/agents/mpc.py](), [gym_anm/agents/mpc_constant.py](), [gym_anm/agents/mpc_perfect.py]()

---

# Page: Rendering and Visualization

# Rendering and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/topics/quickstart.rst](docs/source/topics/quickstart.rst)
- [gym_anm/envs/anm6_env/anm6.py](gym_anm/envs/anm6_env/anm6.py)
- [gym_anm/envs/anm6_env/rendering/index.html](gym_anm/envs/anm6_env/rendering/index.html)
- [gym_anm/envs/anm6_env/rendering/py/rendering.py](gym_anm/envs/anm6_env/rendering/py/rendering.py)
- [gym_anm/envs/anm6_env/rendering/py/servers.py](gym_anm/envs/anm6_env/rendering/py/servers.py)

</details>



## Purpose and Scope

This page documents the rendering and visualization system in the `gym-anm` framework. The system provides a web-based visualization of the power grid state during the interaction between an agent and an environment. It allows users to observe changes in the distribution network's state in real-time, including power flows, bus voltages, device operation, and constraints.

The visualization system consists of server-side components that run in parallel with the environment simulation and a client-side web interface that displays the network state graphically.

## System Architecture

The rendering system in `gym-anm` follows a client-server architecture where the environment (server) communicates with a web browser (client) to visualize the state of the power grid.

### Architecture Diagram

```mermaid
graph TD
    subgraph "Environment Process"
        ANMEnv["ANMEnv / ANM6 Class"]
        Render["Rendering Module"]
        WSServer["WebSocket Server"]
        HTTPServer["HTTP Server"]
    end
    
    subgraph "Browser Process"
        Browser["Web Browser"]
        HTMLPage["HTML/CSS/JS Frontend"]
        SVG["SVG Network Visualization"]
        JS["JavaScript Handlers"]
    end
    
    ANMEnv -- "calls" --> Render
    Render -- "starts/updates" --> WSServer
    Render -- "starts" --> HTTPServer
    WSServer -- "sends state data" --> JS
    HTTPServer -- "serves" --> HTMLPage
    HTMLPage -- "includes" --> SVG
    JS -- "updates" --> SVG
    Browser -- "loads" --> HTMLPage
```

Sources: [gym_anm/envs/anm6_env/rendering/py/rendering.py:11-107](), [gym_anm/envs/anm6_env/rendering/py/servers.py:14-197](), [gym_anm/envs/anm6_env/anm6.py:46-112]()

### Communication Flow

```mermaid
sequenceDiagram
    participant Env as ANMEnv/ANM6
    participant Rendering as rendering module
    participant HTTP as HttpServer
    participant WS as WsServer
    participant Browser

    Env->>Env: render() called
    Env->>Rendering: _init_render()
    Rendering->>HTTP: create HttpServer
    Rendering->>WS: create WsServer
    Rendering->>Browser: open browser window
    Rendering->>WS: send init message
    WS-->>Browser: init message
    
    loop Each render() call
        Env->>Rendering: _update_render()
        Rendering->>WS: update() with current state
        WS-->>Browser: state update message
        Browser->>Browser: update visualization
    end
    
    Env->>Rendering: close()
    Rendering->>HTTP: terminate process
    Rendering->>WS: terminate process
```

Sources: [gym_anm/envs/anm6_env/anm6.py:46-238](), [gym_anm/envs/anm6_env/rendering/py/rendering.py:12-165]()

## Key Components

### Server-Side Components

#### 1. HTTP Server

The `HttpServer` class starts an HTTP server to serve static content (HTML, CSS, JavaScript, SVG files) for the visualization:

- Runs in a separate process to avoid blocking the environment execution
- Uses the Python `http.server` module
- Serves content from the `gym_anm/envs/anm6_env/rendering` directory

```mermaid
classDiagram
    class HttpServer {
        +HOST: str
        +PORT: int
        +address: str
        +process: Process
        +__init__()
        -_start_http_process()
        -_start_http_server()
    }
```

Sources: [gym_anm/envs/anm6_env/rendering/py/servers.py:144-197]()

#### 2. WebSocket Server

The `WsServer` class starts a WebSocket server for real-time bidirectional communication between the environment and the browser:

- Runs in a separate process
- Handles client connections and message passing
- Broadcasts state updates to all connected clients

```mermaid
classDiagram
    class WsServer {
        +HOST: str
        +PORT: int
        +address: str
        +clients: dict
        +init_message: str
        +init_client: dict
        +process: Process
        +__init__()
        -_start_process()
        -_start_server()
        +new_client()
        +msg_received()
        +client_left()
    }
```

Sources: [gym_anm/envs/anm6_env/rendering/py/servers.py:14-143]()

#### 3. Rendering Module

The rendering module provides the main functions to start, update, and close the visualization:

- `start()`: Initializes the servers, opens a browser window, and sends the initial setup data
- `update()`: Sends updated state information to the browser via WebSocket
- `close()`: Terminates the server processes
- `write_html()`: Generates the HTML file for the visualization

Sources: [gym_anm/envs/anm6_env/rendering/py/rendering.py:12-222]()

### Client-Side Components

The client-side consists of HTML, CSS, and JavaScript files that render the power grid state:

1. **HTML Structure** (`index.html`): Defines the basic page structure and loads necessary scripts and styles
2. **CSS Styles**: Provides styling for the visualization
3. **JavaScript Modules**:
   - `init.js`: Initializes the visualization and WebSocket connection
   - `devices.js`: Handles device-specific rendering
   - `graph.js`: Updates graphs for power flows, voltages, etc.
   - `dateTime.js`: Updates the date/time display
   - `reward.js`: Visualizes reward components
   - `text.js`: Updates text elements in the visualization
4. **SVG Network Diagram**: Visual representation of the power grid topology

Sources: [gym_anm/envs/anm6_env/rendering/index.html:1-27](), [gym_anm/envs/anm6_env/rendering/py/rendering.py:184-222]()

## Using the Rendering System

### Enabling Rendering

Rendering is built into the environment classes that inherit from `ANM6`. To enable rendering:

```python
import gymnasium as gym
import time

env = gym.make('gym_anm:ANM6Easy-v0')
obs, _ = env.reset()

for i in range(100):
    action = env.action_space.sample()
    obs, reward, terminated, truncated, info = env.step(action)
    env.render()  # This enables and updates the visualization
    time.sleep(0.5)  # Add delay to make visualization easier to follow

env.close()  # This closes the rendering servers
```

Sources: [docs/source/topics/quickstart.rst:1-34]()

### Render Method Parameters

The `render()` method accepts two parameters:

1. `mode`: Currently only supports `"human"` (renders in a browser window)
2. `skip_frames`: Controls how often the visualization updates (e.g., `skip_frames=3` updates every 4 calls)

```python
env.render(mode="human", skip_frames=3)
```

Note that setting `skip_frames` to a non-zero value can make the visualization easier to follow, as the state changes might be too fast to observe otherwise.

Sources: [gym_anm/envs/anm6_env/anm6.py:46-95]()

## Implementation Details

### Initialization Process

When `render()` is first called, the following steps occur:

1. The render mode is set and the frame skip counter is initialized
2. The `_init_render()` method is called to set up the visualization
3. The HTTP and WebSocket servers are started in separate processes
4. The HTML file for the visualization is generated
5. A browser window is opened with the visualization URL
6. An initialization message with network specifications is sent to the browser

Sources: [gym_anm/envs/anm6_env/anm6.py:148-187]()

### Update Process

When `render()` is called after initialization:

1. The frame skip counter is updated
2. If it's time to update the visualization (based on `skip_frames`):
   - The current state information is gathered from the simulator
   - The `_update_render()` method sends this information to the WebSocket server
   - The browser receives the update and refreshes the visualization

Sources: [gym_anm/envs/anm6_env/anm6.py:96-111](), [gym_anm/envs/anm6_env/anm6.py:189-227]()

### Data Format

The data sent to the browser consists of JSON messages with the following information:

1. **Initialization data**:
   - Device types
   - Power limits (P, Q)
   - Line ratings
   - Voltage bounds
   - Battery capacity limits
   - Reward scaling information
   - Environment title

2. **Update data**:
   - Current date and time
   - Year count
   - Real power injections (P)
   - Reactive power injections (Q)
   - Line flows (S)
   - Battery state of charge (SOC)
   - Potential renewable generation
   - Bus voltage magnitudes
   - Reward components
   - Network convergence status

Sources: [gym_anm/envs/anm6_env/rendering/py/rendering.py:88-158]()

### Closing the Rendering

When `close()` is called on the environment:

1. Both the HTTP and WebSocket server processes are terminated
2. The render mode is reset to None

Sources: [gym_anm/envs/anm6_env/anm6.py:229-239]()

## Integration with Environment Classes

The rendering system is integrated into the `ANM6` environment class, which serves as the base for specific environment implementations like `ANM6Easy`. The class handles:

1. Storing and updating the date/time for rendering purposes
2. Tracking the year count for long-running simulations
3. Maintaining rendering state between environment resets
4. Converting simulator state into a format suitable for visualization

Sources: [gym_anm/envs/anm6_env/anm6.py:30-44](), [gym_anm/envs/anm6_env/anm6.py:113-141]()

## Summary

The rendering and visualization system in `gym-anm` provides a way to observe the state of the power grid during environment interactions. It uses a client-server architecture with HTTP and WebSocket servers to communicate between the environment and a web-based visualization. The system is designed to:

1. Run in parallel with the environment without blocking simulation
2. Provide real-time updates of the network state
3. Allow control over update frequency for better human comprehension
4. Display key metrics such as power flows, voltage levels, device states, and rewards

This visualization capability is particularly valuable for debugging, understanding agent behavior, and presentations or demonstrations of reinforcement learning algorithms for power grid control.

---

# Page: Rendering Architecture

# Rendering Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_anm/envs/anm6_env/anm6.py](gym_anm/envs/anm6_env/anm6.py)
- [gym_anm/envs/anm6_env/rendering/py/rendering.py](gym_anm/envs/anm6_env/rendering/py/rendering.py)
- [gym_anm/envs/anm6_env/rendering/py/servers.py](gym_anm/envs/anm6_env/rendering/py/servers.py)

</details>



## Purpose and Scope

This document describes the rendering architecture of the gym-anm framework, which provides web-based visualization of the power grid's state during environment simulation. The architecture enables users to visually observe the behavior of electrical distribution networks during the training and evaluation of reinforcement learning agents. For information about the frontend visualization details, see [Visualization Frontend](#5.2).

## Overview

The rendering system in gym-anm uses a web-based approach to visualize the state of the power grid. This architecture consists of two server components running in separate processes, along with a browser-based frontend that displays the network state graphically.

```mermaid
flowchart TD
    subgraph "Environment"
        ANMEnv["ANMEnv/ANM6 Class"]
        render["render() Method"]
        _update_render["_update_render() Method"]
        _init_render["_init_render() Method"]
    end
    
    subgraph "Rendering System"
        rendering["rendering Module"]
        start["start() Function"]
        update["update() Function"]
        close["close() Function"]
    end
    
    subgraph "Server Components"
        HttpServer["HttpServer Class"]
        WsServer["WsServer Class"]
    end
    
    subgraph "Frontend"
        Browser["Web Browser"]
        NetworkSVG["Network SVG Visualization"]
        JavaScriptHandlers["JavaScript Event Handlers"]
    end

    ANMEnv --> render
    render --> _init_render
    render --> _update_render
    
    _init_render --> start
    _update_render --> update
    
    start --> HttpServer
    start --> WsServer
    start --> Browser
    
    update --> WsServer
    
    HttpServer --> Browser
    WsServer --> Browser
    
    Browser --> NetworkSVG
    Browser --> JavaScriptHandlers
```

Sources: [gym_anm/envs/anm6_env/anm6.py:143-187](), [gym_anm/envs/anm6_env/rendering/py/rendering.py:12-107]()

## Server Components

The rendering architecture uses two server components running in separate processes:

### HTTP Server

The HTTP server is responsible for serving the static web content, including HTML, CSS, JavaScript files, and SVG network diagrams. It allows the browser to load the visualization interface.

Key characteristics:
- Implemented by the `HttpServer` class in `servers.py`
- Runs on localhost (127.0.0.1) by default on port 8000
- Uses Python's built-in `HTTPServer` and `SimpleHTTPRequestHandler`
- Runs in a separate process to avoid blocking the main simulation

### WebSocket Server

The WebSocket server handles real-time bidirectional communication between the environment and the browser-based visualization. It receives state updates from the environment and broadcasts them to all connected clients (browsers).

Key characteristics:
- Implemented by the `WsServer` class in `servers.py`
- Runs on localhost (127.0.0.1) by default on port 9001
- Uses the `websocket_server` library
- Maintains a list of connected clients
- Runs in a separate process to avoid blocking the main simulation

```mermaid
classDiagram
    class HttpServer {
        +HOST: str
        +PORT: int
        +address: str
        +process: Process
        +__init__()
        -_start_http_process()
        -_start_http_server()
    }
    
    class WsServer {
        +HOST: str
        +PORT: int
        +address: str
        +clients: dict
        +init_message: str
        +init_client: dict
        +process: Process
        +__init__()
        -_start_process()
        -_start_server()
        +new_client()
        +msg_received()
        +client_left()
    }
    
    class Process {
        +start()
        +terminate()
    }
    
    HttpServer --> Process: uses
    WsServer --> Process: uses
```

Sources: [gym_anm/envs/anm6_env/rendering/py/servers.py:14-209]()

## Message Flow

The rendering system communicates through a series of messages between the environment, server components, and browser frontend:

```mermaid
sequenceDiagram
    participant Env as ANMEnv
    participant Render as rendering module
    participant WS as WebSocket Server
    participant HTTP as HTTP Server
    participant Browser

    Env->>Render: start(network_specs)
    Render->>HTTP: create HttpServer
    Render->>WS: create WsServer
    Render->>Render: write_html(ws_address)
    Render->>Browser: open browser window
    Render->>WS: send "init" message
    
    Browser->>HTTP: GET /index.html
    HTTP-->>Browser: return HTML
    Browser->>HTTP: GET static assets (CSS, JS)
    HTTP-->>Browser: return assets
    Browser->>WS: connect
    WS-->>Browser: send "init" message
    
    loop For each environment step
        Env->>Render: update(state_data)
        Render->>WS: send "update" message
        WS-->>Browser: broadcast "update" message
        Browser->>Browser: update visualization
    end
    
    Env->>Render: close()
    Render->>HTTP: terminate process
    Render->>WS: terminate process
```

Sources: [gym_anm/envs/anm6_env/rendering/py/rendering.py:12-107](), [gym_anm/envs/anm6_env/rendering/py/rendering.py:110-165]()

## Initialization Process

The rendering system initialization occurs when the `render()` method is first called on an environment instance:

1. The `render()` method in the environment class calls `_init_render()` to set up the visualization
2. `_init_render()` collects network specifications and calls `rendering.start()`
3. `rendering.start()` performs the following actions:
   - Creates an HTTP server
   - Creates a WebSocket server
   - Generates an HTML file with the WebSocket server address
   - Opens a browser window pointing to the HTTP server
   - Sends an initialization message to the WebSocket server

The initialization message includes essential network information:
- Device types
- Power limits (P_max, Q_max)
- Line ratings (s_rate)
- Voltage limits (v_magn_min, v_magn_max)
- Storage capacity (soc_max)
- Cost range for visualization scaling

```mermaid
flowchart TD
    subgraph "Environment"
        render["env.render()"]
        _init_render["env._init_render()"]
    end
    
    subgraph "Rendering Module"
        start["rendering.start()"]
        write_html["rendering.write_html()"]
    end
    
    subgraph "Server Creation"
        http_server["new HttpServer()"]
        ws_server["new WsServer()"]
    end
    
    subgraph "WebSocket Communication"
        init_message["Send init message"]
    end
    
    subgraph "Browser"
        open_browser["webbrowser.open()"]
    end
    
    render --> _init_render
    _init_render --> start
    
    start --> http_server
    start --> ws_server
    start --> write_html
    start --> open_browser
    start --> init_message
    
    write_html --> generate_html["Generate index.html with WS address"]
```

Sources: [gym_anm/envs/anm6_env/anm6.py:148-187](), [gym_anm/envs/anm6_env/rendering/py/rendering.py:12-107]()

## Update Process

After initialization, the rendering system updates the visualization whenever the environment's `render()` method is called:

1. The `render()` method checks if frames should be skipped (for performance/visualization clarity)
2. If not skipped, it collects the current state data and calls `_update_render()`
3. `_update_render()` calls `rendering.update()`
4. `rendering.update()` connects to the WebSocket server and sends an update message
5. The WebSocket server broadcasts the message to all connected browsers
6. The browser's JavaScript code updates the visualization based on the new data

The update message includes the current state of the network:
- Time information (date, year count)
- Power injections (P, Q)
- Power flows
- Storage state of charge
- Potential generation
- Bus voltage magnitudes
- Reward information
- Network status

Sources: [gym_anm/envs/anm6_env/anm6.py:46-112](), [gym_anm/envs/anm6_env/rendering/py/rendering.py:110-165]()

## Termination Process

When the environment is closed or reset, the rendering system is terminated:

1. The environment's `close()` method is called
2. This calls `rendering.close()` with the HTTP and WebSocket server instances
3. `rendering.close()` terminates the server processes
4. The rendering state is reset

Sources: [gym_anm/envs/anm6_env/anm6.py:229-239](), [gym_anm/envs/anm6_env/rendering/py/rendering.py:168-181]()

## WebSocket Server Implementation

The WebSocket server is implemented using the `websocket_server` library and handles three main events:

1. **New Client Connection**: When a new client connects, it's added to the client list. If an initialization message exists, it's sent to the new client.

2. **Message Received**: The server processes two types of messages:
   - `init` messages: Stored for sending to new clients
   - `update` messages: Broadcast to all connected clients

3. **Client Disconnection**: Removes the client from the client list

```mermaid
flowchart TD
    subgraph "WsServer Events"
        new_client["new_client()"]
        msg_received["msg_received()"]
        client_left["client_left()"]
    end
    
    subgraph "Message Types"
        init["'init' message"]
        update["'update' message"]
    end
    
    subgraph "Actions"
        add_client["Add client to list"]
        send_init["Send init message to new client"]
        store_init["Store init message"]
        broadcast["Broadcast to all clients"]
        remove_client["Remove client from list"]
    end
    
    new_client --> add_client
    new_client --> send_init
    
    msg_received --> init
    msg_received --> update
    
    init --> store_init
    update --> broadcast
    
    client_left --> remove_client
```

Sources: [gym_anm/envs/anm6_env/rendering/py/servers.py:83-142]()

## HTML Generation

The rendering system dynamically generates an HTML file that serves as the entry point for the visualization. This file is created with the WebSocket server's address embedded, allowing the JavaScript code to connect to the correct server.

The generated HTML file:
- Links to CSS stylesheets for styling
- Includes JavaScript files for handling visualization logic
- Sets up the WebSocket connection information
- Loads the SVG network diagram
- Initializes the visualization when the page loads

Sources: [gym_anm/envs/anm6_env/rendering/py/rendering.py:184-222]()

## Integration with Environment Classes

The rendering architecture is integrated into the environment classes through several methods:

1. **Initialization**: Environment constructors set up rendering-related variables

2. **render()**: The main entry point for visualization
   - First call initializes the rendering system
   - Subsequent calls update the visualization
   - Supports frame skipping for better visualization

3. **reset()**: Preserves rendering setup and resets visualization state

4. **step()**: Updates time information used in rendering

5. **close()**: Terminates the rendering system

The `ANM6` environment class maintains additional state information specifically for rendering, including:
- Current date and time
- Year count
- Frame skipping configuration
- Render mode
- Rendering status

```mermaid
flowchart TD
    subgraph "ANM6 Environment"
        constructor["__init__()"]
        reset["reset()"]
        step["step()"]
        render["render()"]
        close["close()"]
        _init_render["_init_render()"]
        _update_render["_update_render()"]
    end
    
    subgraph "Rendering Module"
        rendering_start["rendering.start()"]
        rendering_update["rendering.update()"]
        rendering_close["rendering.close()"]
    end
    
    render --> first_call{"First call?"}
    first_call -->|Yes| _init_render
    first_call -->|No| skip_check{"Skip frame?"}
    
    skip_check -->|No| _update_render
    
    _init_render --> rendering_start
    _update_render --> rendering_update
    close --> rendering_close
    
    step --> update_date["Update date/time"]
    reset --> preserve_rendering["Preserve rendering state"]
```

Sources: [gym_anm/envs/anm6_env/anm6.py:32-141](), [gym_anm/envs/anm6_env/anm6.py:229-239]()

## Port Management

The rendering system includes intelligent port management to handle situations where default ports are already in use:

1. Default ports are:
   - 8000 for the HTTP server
   - 9001 for the WebSocket server

2. If a default port is in use:
   - The system selects a random free port using OS allocation
   - This ensures the rendering system can run alongside other applications without port conflicts

Sources: [gym_anm/envs/anm6_env/rendering/py/servers.py:199-209]()

## Summary

The rendering architecture in gym-anm provides a flexible, web-based visualization system that operates independently from the main simulation process. By utilizing separate processes for HTTP and WebSocket servers, the system ensures that visualization doesn't interfere with the simulation performance. The architecture allows users to observe the power grid's state during training and evaluation of reinforcement learning agents, making it easier to understand agent behavior and network dynamics.

---

# Page: Visualization Frontend

# Visualization Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/topics/quickstart.rst](docs/source/topics/quickstart.rst)
- [gym_anm/envs/anm6_env/rendering/index.html](gym_anm/envs/anm6_env/rendering/index.html)

</details>



This document explains the web-based visualization frontend of the gym-anm framework. The visualization system provides a graphical representation of the power grid simulation in real-time through a browser interface. For information about the underlying rendering architecture and server components, see [Rendering Architecture](#5.1).

## Overview

The visualization frontend is a web application that connects to a WebSocket server to receive real-time updates about the state of the power grid simulation. It displays the network topology, device states, and performance metrics in a visual format that makes it easier to understand the system's behavior during simulation.

```mermaid
graph TD
    subgraph "Backend"
        ANMEnv["ANMEnv Environment"]
        RenderServer["HTTP/WebSocket Servers"]
    end
    
    subgraph "Frontend"
        HTML["index.html"]
        CSS["styles.css"]
        SVG["network.svg"]
        JS["JavaScript Modules"]
    end
    
    ANMEnv -->|"env.render()"| RenderServer
    RenderServer -->|"WebSocket"| JS
    HTML -->|"loads"| CSS
    HTML -->|"loads"| SVG
    HTML -->|"loads"| JS
    JS -->|"updates"| SVG
```

**Diagram: Visualization System Architecture**

Sources: [gym_anm/envs/anm6_env/rendering/index.html:1-27]()

## Frontend Structure

The visualization frontend consists of HTML, CSS, JavaScript files, and SVG resources that work together to display the power grid state.

### HTML Entry Point

The main entry point is an HTML file that loads all necessary resources and sets up the visualization container. It establishes a WebSocket connection to the backend server and loads an SVG representation of the network.

```mermaid
classDiagram
    class IndexHTML {
        +wsServerAddress
        +SVG container
        +init() onload
    }
    
    class StylesCSS {
        +Network styling
        +UI element styling
    }
    
    class NetworkSVG {
        +Grid topology visualization
        +Bus nodes
        +Branch connections
        +Device icons
    }
    
    IndexHTML --> StylesCSS : loads
    IndexHTML --> NetworkSVG : embeds
```

**Diagram: Frontend File Structure**

Sources: [gym_anm/envs/anm6_env/rendering/index.html:1-27]()

### JavaScript Modules

The frontend's functionality is organized into several JavaScript modules, each responsible for a specific aspect of the visualization:

| Module | Purpose |
|--------|---------|
| `init.js` | Initializes the visualization, establishes WebSocket connection |
| `devices.js` | Handles rendering and updating of grid devices (generators, loads, storage) |
| `graph.js` | Manages charts and graphs for visualizing metrics |
| `dateTime.js` | Updates and displays simulation time information |
| `reward.js` | Renders the reward signal visualization |
| `text.js` | Manages text elements and labels in the visualization |
| `svgLabels.js` | Provides labels for SVG elements specific to the environment |

Sources: [gym_anm/envs/anm6_env/rendering/index.html:4-12]()

## Communication Flow

The visualization frontend communicates with the backend through a WebSocket connection. This allows for real-time updates to be pushed to the browser whenever the environment state changes.

```mermaid
sequenceDiagram
    participant Agent
    participant Environment as ANMEnv
    participant Server as WebSocketServer
    participant Frontend as Browser
    
    Agent->>Environment: step(action)
    Environment->>Environment: update state
    Environment->>Server: send_update(state)
    Server->>Frontend: WebSocket message (JSON)
    Frontend->>Frontend: update visualization
    
    Note over Frontend: update SVG elements
    Note over Frontend: update metrics display
    Note over Frontend: update datetime
    Note over Frontend: update reward graph
```

**Diagram: Visualization Communication Flow**

Sources: [gym_anm/envs/anm6_env/rendering/index.html:5](), [docs/source/topics/quickstart.rst:23-25]()

## SVG Network Visualization

The core of the visualization is an SVG file that represents the power grid topology. This SVG is loaded into the HTML document and then dynamically updated by the JavaScript modules based on state data received from the WebSocket server.

```mermaid
graph TD
    subgraph "SVG Network Visualization"
        SVGContainer["SVG Container"]
        BusNodes["Bus Nodes"]
        BranchLines["Branch Lines"]
        DeviceIcons["Device Icons"]
        Labels["Text Labels"]
        
        SVGContainer --> BusNodes
        SVGContainer --> BranchLines
        SVGContainer --> DeviceIcons
        SVGContainer --> Labels
    end
    
    subgraph "JavaScript Modules"
        InitModule["init.js"]
        DevicesModule["devices.js"]
        GraphModule["graph.js"]
        
        InitModule -->|"initializes"| SVGContainer
        DevicesModule -->|"updates"| DeviceIcons
        DevicesModule -->|"updates"| BusNodes
        GraphModule -->|"creates charts"| SVGContainer
    end
    
    WebSocket["WebSocket Connection"]
    WebSocket -->|"state updates"| InitModule
```

**Diagram: SVG Network Visualization Components**

Sources: [gym_anm/envs/anm6_env/rendering/index.html:20-22]()

## Usage

To enable the visualization in your gym-anm environment, you simply need to call the `render()` method after each environment step:

```python
import gymnasium as gym
import time

env = gym.make('gym_anm:ANM6Easy-v0')
observation, _ = env.reset()

for i in range(100):
    action = env.action_space.sample()  # or your agent's action
    observation, reward, terminated, _, _ = env.step(action)
    env.render()  # This triggers the visualization update
    time.sleep(0.5)  # Add delay to slow down visualization for human viewing

env.close()  # Important: closes the servers when done
```

When `render()` is called, the environment will:
1. Start the HTTP and WebSocket servers if they're not already running
2. Send the current state to the WebSocket server
3. Open a browser tab with the visualization if it's not already open

Sources: [docs/source/topics/quickstart.rst:17-31]()

## User Interface Elements

The frontend visualization typically includes the following UI elements:

1. **Network Diagram**: Central SVG showing the power grid topology with:
   - Buses (nodes in the network)
   - Branches (connections between buses)
   - Devices (generators, loads, storage units)

2. **Status Indicators**: Visual indicators showing:
   - Device operational status
   - Line loading levels
   - Bus voltage levels

3. **Performance Metrics**:
   - Current reward value
   - Cumulative reward graph
   - Constraint violation indicators

4. **Simulation Time**: Display of the current time step in the simulation

The visual representation provides an intuitive way to understand the complex state of the power grid system and helps in debugging control algorithms during development.

Sources: [gym_anm/envs/anm6_env/rendering/index.html:7-11]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/topics/_autosummary/gym_anm.errors.EnvNextVarsError.rst](docs/source/topics/_autosummary/gym_anm.errors.EnvNextVarsError.rst)
- [examples/__init__.py](examples/__init__.py)
- [examples/custom_anm6.py](examples/custom_anm6.py)
- [examples/new_env_template.py](examples/new_env_template.py)
- [examples/random_agent.py](examples/random_agent.py)
- [examples/simple_env.py](examples/simple_env.py)
- [gym_anm/envs/anm6_env/network.py](gym_anm/envs/anm6_env/network.py)
- [gym_anm/errors.py](gym_anm/errors.py)
- [gym_anm/simulator/solve_load_flow.py](gym_anm/simulator/solve_load_flow.py)

</details>



This page provides practical examples and tutorials for using the gym-anm library, demonstrating how to interact with existing environments and create custom ones for Active Network Management tasks in electricity distribution networks.

For information on the system architecture, see [System Architecture](#2). For details on available environments, see [Environments](#3). For information about agents, see [Agents](#4).

## Basic Usage with Random Agent

The simplest way to interact with a gym-anm environment is to use a random agent that samples actions from the environment's action space. The following example demonstrates this basic interaction pattern.

```python
# Create an ANM6Easy-v0 environment
env = gym.make("gym_anm:ANM6Easy-v0")
o, _ = env.reset()

for i in range(10):
    # Sample a random action from the action space
    a = env.action_space.sample()
    # Take a step in the environment
    o, r, terminated, _, _ = env.step(a)
    # Render the current state
    env.render()
    time.sleep(0.5)  # slow down rendering for visualization
    
    # Reset if a terminal state is reached
    if terminated:
        o, _ = env.reset()
env.close()
```

This code creates an environment, samples random actions, and steps through the environment for 10 timesteps. The environment is rendered after each step, and reset if a terminal state is reached.

Sources: [examples/random_agent.py:12-24]()

## Agent-Environment Interaction Flow

To understand how agents interact with gym-anm environments, let's look at the interaction flow:

```mermaid
sequenceDiagram
    participant "Agent" as Agent
    participant "Environment (ANMEnv)" as Env
    participant "Simulator" as Sim
    
    Agent->>Env: reset()
    Env->>Env: init_state()
    Env->>Sim: reset(init_state)
    Sim-->>Env: initial state
    Env-->>Agent: initial observation, info
    
    loop Episode
        Agent->>Agent: compute action
        Agent->>Env: step(action)
        Env->>Env: next_vars(state)
        Env->>Sim: transition(P_load, P_potential, P_set_points, Q_set_points)
        Sim->>Sim: solve_pfe_newton_raphson()
        Sim-->>Env: new state, stability info
        Env->>Env: compute reward
        Env-->>Agent: observation, reward, terminated, truncated, info
        
        alt If terminated or truncated
            Agent->>Env: reset()
            Env->>Env: init_state()
            Env->>Sim: reset(init_state)
            Sim-->>Env: initial state
            Env-->>Agent: initial observation, info
        end
    end
```

The interaction follows these steps:
1. The agent resets the environment, which initializes its state and returns an observation
2. For each timestep:
   - The agent computes an action and passes it to the environment
   - The environment updates stochastic variables through `next_vars()`
   - The simulator computes the power flow solution using the Newton-Raphson method
   - The environment computes rewards and returns observation, reward, and other information to the agent
3. If a terminal state is reached, the environment is reset

Sources: [examples/random_agent.py:12-24](), [gym_anm/simulator/solve_load_flow.py:7-81]()

## Creating Custom Environments

gym-anm allows you to create custom environments by extending the `ANMEnv` base class. There are several approaches:

1. Start from scratch with a new network topology
2. Customize an existing environment like ANM6

### Environment Structure

When creating a custom environment, you need to implement the following key components:

```mermaid
classDiagram
    class ANMEnv {
        +__init__(network, observation, K, delta_t, gamma, lamb, aux_bounds, costs_clipping, seed)
        +init_state()
        +next_vars(s_t)
        +reset()
        +step(action)
        +observation_bounds()
        +render(mode)
        +close()
    }
    
    class "CustomEnvironment" {
        +__init__()
        +init_state()
        +next_vars(s_t)
    }
    
    ANMEnv <|-- "CustomEnvironment" : extends
    
    note for "CustomEnvironment" "Must implement:\n- init_state()\n- next_vars(s_t)"
```

The mandatory methods to implement are:

1. `__init__()`: Define the network topology and environment parameters
2. `init_state()`: Define how the environment is initialized
3. `next_vars(s_t)`: Define how stochastic variables evolve

Sources: [examples/new_env_template.py:9-36]()

### Using the Environment Template

When creating a new environment, you can use the provided template:

```python
class CustomEnvironment(ANMEnv):
    def __init__(self):
        network = {...}  # power grid specs
        observation = ...  # observation space
        K = ...  # number of auxiliary variables
        delta_t = ...  # time interval between timesteps
        gamma = ...  # discount factor
        lamb = ...  # penalty weighting hyperparameter
        aux_bounds = ...  # bounds on auxiliary variable (optional)
        costs_clipping = ...  # reward clipping parameters (optional)
        seed = ...  # random seed (optional)

        super().__init__(network, observation, K, delta_t, gamma, lamb, aux_bounds, costs_clipping, seed)

    def init_state(self):
        # Define initial state
        ...

    def next_vars(self, s_t):
        # Define how stochastic variables evolve
        ...
```

Sources: [examples/new_env_template.py:9-36]()

### Simple 2-Bus Environment Example

Let's look at a minimal example of a custom environment with just two buses:

```mermaid
graph LR
    B0["Bus 0 (Slack Generator)"] --- B1["Bus 1 (Load)"]
```

The network topology is defined with a dictionary containing bus, device, and branch information:

```python
network = {
    "baseMVA": 100,
    "bus": np.array([[0, 0, 132, 1.0, 1.0], [1, 1, 33, 1.1, 0.9]]),
    "device": np.array([
        [0, 0, 0, None, 200, -200, 200, -200, None, None, None, None, None, None, None],
        [1, 1, -1, 0.2, 0, -10, None, None, None, None, None, None, None, None, None],
    ]),
    "branch": np.array([[0, 1, 0.01, 0.1, 0.0, 3, 1, 0]]),
}
```

The environment implementation includes methods for initializing the state and generating stochastic variables:

```python
class SimpleEnvironment(ANMEnv):
    def __init__(self):
        observation = "state"  # fully observable environment
        K = 1  # 1 auxiliary variable
        delta_t = 0.25  # 15min intervals
        gamma = 0.9  # discount factor
        lamb = 100  # penalty weighting hyperparameter
        aux_bounds = np.array([[0, 10]])  # bounds on auxiliary variable
        costs_clipping = (1, 100)  # reward clipping parameters
        seed = 1  # random seed

        super().__init__(network, observation, K, delta_t, gamma, lamb, aux_bounds, costs_clipping, seed)

    def init_state(self):
        """Return a state vector with random values in [0, 1]."""
        n_dev = self.simulator.N_device  # number of devices
        n_des = self.simulator.N_des  # number of DES units
        n_gen = self.simulator.N_non_slack_gen  # number of non-slack generators
        N_vars = 2 * n_dev + n_des + n_gen + self.K  # size of state vectors

        return np.random.rand(N_vars)  # random state vector

    def next_vars(self, s_t):
        """Return a random load injection in [-10, 0] and a random aux variable in [0,10]."""
        P_load = -10 * np.random.rand(1)[0]  # Random demand in [-10, 0]
        aux = np.random.randint(0, 10)  # Random auxiliary variable in [0, 10]

        return np.array([P_load, aux])
```

Sources: [examples/simple_env.py:20-62]()

### Custom ANM6 Environment

You can also customize existing environments by inheriting from them. Here's an example extending the ANM6 environment:

```mermaid
graph TD
    subgraph "ANM6 Network Topology"
        B0["Bus 0 (Slack)"] --- B1["Bus 1"]
        B1 --- B2["Bus 2"]
        B1 --- B3["Bus 3"]
        B2 --- B4["Bus 4"]
        B2 --- B5["Bus 5"]
        
        B0 --- D0["Device 0: Slack Generator"]
        B3 --- D1["Device 1: Residential Load"]
        B3 --- D2["Device 2: Solar PV"]
        B4 --- D3["Device 3: Industrial Load"]
        B4 --- D4["Device 4: Wind Farm"]
        B5 --- D5["Device 5: EV Charging Station"]
        B5 --- D6["Device 6: Battery Storage"]
    end
```

Here's how to extend the ANM6 environment:

```python
class CustomANM6Environment(ANM6):
    """A gym-anm task built on top of the ANM6 grid."""

    def __init__(self):
        observation = "state"  # fully observable environment
        K = 1  # 1 auxiliary variable
        delta_t = 0.25  # 15min intervals
        gamma = 0.9  # discount factor
        lamb = 100  # penalty weighting hyperparameter
        aux_bounds = np.array([[0, 10]])  # bounds on auxiliary variable
        costs_clipping = (1, 100)  # reward clipping parameters
        seed = 1  # random seed

        super().__init__(observation, K, delta_t, gamma, lamb, aux_bounds, costs_clipping, seed)

    def init_state(self):
        """Return a state vector with random values in [0, 1]."""
        n_dev = self.simulator.N_device  # number of devices
        n_des = self.simulator.N_des  # number of DES units
        n_gen = self.simulator.N_non_slack_gen  # number of non-slack generators
        s = np.random.rand(2 * n_dev + n_des + n_gen)  # random state vector

        # Let the auxiliary variable be a time of day index
        aux = 0

        return np.hstack((s, aux))  # initial state vector s0

    def next_vars(self, s_t):
        """Generate the next stochastic variables and auxiliary variables."""
        next_var = []

        # Random demand for residential area in [-10, 0] MW.
        next_var.append(-10 * np.random.rand(1)[0])

        # Random PV max generation in [0, 30] MW.
        next_var.append(30 * np.random.rand(1)[0])

        # Random demand for industrial complex in [-30, 0] MW.
        next_var.append(-30 * np.random.rand(1)[0])

        # Random wind farm max generation in [0, 50] MW.
        next_var.append(50 * np.random.rand(1)[0])

        # Random load from EV charging station in [-30, 0] MW.
        next_var.append(-30 * np.random.rand(1)[0])

        # Auxiliary variable is the time of day index in [0, 96].
        aux = int((s_t[-1] + 1) % (24 / self.delta_t))
        next_var.append(aux)

        return np.array(next_var)
```

This custom environment:
- Uses the same 6-bus power grid as ANM6
- Customizes the initial state to be random
- Generates random values for loads and maximum generation capacities
- Uses an auxiliary variable to track the time of day

Sources: [examples/custom_anm6.py:20-72](), [gym_anm/envs/anm6_env/network.py:48-82]()

## Running the Examples

To run any of the examples, you can execute the Python scripts directly:

```bash
# Run the random agent example
python examples/random_agent.py

# Run the simple environment example
python examples/simple_env.py

# Run the custom ANM6 environment example
python examples/custom_anm6.py
```

Each example will create an environment, run for a few timesteps, and print rewards or other information.

Sources: [examples/random_agent.py:27-28](), [examples/simple_env.py:65-72](), [examples/custom_anm6.py:74-82]()

## Common Errors and Troubleshooting

When working with custom environments, you might encounter some common errors:

| Error Type | Description | Prevention |
|------------|-------------|------------|
| `ANMEnvConfigurationError` | Base class for environment configuration exceptions | Ensure proper environment setup |
| `ArgsError` | Invalid environment argument | Verify argument types and values |
| `ObsSpaceError` | Improperly specified observation space | Check observation space definition |
| `EnvNextVarsError` | Issue with the `next_vars()` function | Ensure correct return format and values |

To avoid these errors:
- Ensure network specifications follow the correct format
- Verify that observation spaces are properly defined
- Make sure `next_vars()` returns the correct number of variables
- Check that auxiliary variables stay within their defined bounds

Sources: [gym_anm/errors.py:1-46]()

## Power Flow Solution Process

Understanding how the power flow equations are solved can help you debug custom environments. The simulator uses the Newton-Raphson method to solve the AC power flow equations:

```mermaid
flowchart TD
    A["Environment step(action)"] --> B["next_vars(state)"]
    B --> C["Simulator.transition()"]
    C --> D["solve_pfe_newton_raphson()"]
    D --> E["_newton_raphson_sparse()"]
    E --> F["Construct V vector"]
    F --> G["Update bus values"]
    G --> H["Update device values"]
    H --> I["Compute branch flows"]
    I --> J["Return new state and stability info"]
    J --> K["Environment computes reward"]
    K --> L["Return observation, reward, etc."]
```

The process involves:
1. Constructing initial guesses for voltage magnitudes and angles
2. Iteratively solving the power flow equations
3. Updating bus voltages, device injections, and branch flows
4. Checking for convergence and stability

Sources: [gym_anm/simulator/solve_load_flow.py:7-226]()

## Next Steps

Now that you've learned how to use existing environments and create custom ones, you might want to:

1. Implement reinforcement learning agents to solve the ANM tasks
2. Experiment with different network topologies
3. Create more complex environment dynamics by customizing `next_vars()`
4. Explore the MPC agents provided in the library (see [MPC Agents](#4.1))

---

# Page: Random Agent Example

# Random Agent Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/topics/_autosummary/gym_anm.errors.EnvNextVarsError.rst](docs/source/topics/_autosummary/gym_anm.errors.EnvNextVarsError.rst)
- [examples/custom_anm6.py](examples/custom_anm6.py)
- [examples/new_env_template.py](examples/new_env_template.py)
- [examples/random_agent.py](examples/random_agent.py)
- [examples/simple_env.py](examples/simple_env.py)
- [gym_anm/errors.py](gym_anm/errors.py)
- [gym_anm/simulator/solve_load_flow.py](gym_anm/simulator/solve_load_flow.py)

</details>



This page demonstrates how to implement and use a simple random agent with a gym-anm environment. A random agent takes random actions from the environment's action space without using any information from observations to make decisions. This serves as a basic introduction to the agent-environment interaction pattern in gym-anm and can be used as a baseline for comparing more sophisticated agents.

For more advanced agent implementations, see [MPC Agent Examples](#6.2).

## Basic Concept

A random agent represents the simplest possible agent implementation. It samples random actions from the environment's action space and applies them without any decision-making process. While not effective for solving Active Network Management problems, it provides a useful baseline and demonstrates the core interaction pattern between agents and environments.

```mermaid
graph TD
    subgraph "Agent-Environment Interaction"
        Agent["RandomAgent"] -->|"1. Sample action"| ActionSpace["env.action_space.sample()"]
        ActionSpace -->|"2. Return random action"| Agent
        Agent -->|"3. Apply action"| Env["gym_anm:ANM6Easy-v0"]
        Env -->|"4. Return observation, reward, terminated"| Agent
        Agent -->|"5. If terminated, reset"| Env
    end
```

Sources: [examples/random_agent.py:16-23]()

## Implementation Overview

The random agent example is implemented in `examples/random_agent.py`. The code is straightforward and demonstrates the fundamental Gymnasium interaction pattern.

```mermaid
sequenceDiagram
    participant Main as "Main Program"
    participant Gym as "gymnasium.make()"
    participant Env as "ANM6Easy-v0"
    participant ActionSpace as "env.action_space"
    
    Main->>Gym: gym.make("gym_anm:ANM6Easy-v0")
    Gym->>Env: Create environment
    Gym-->>Main: Return environment instance
    Main->>Env: env.reset()
    Env-->>Main: Return initial observation
    
    loop For 10 iterations
        Main->>ActionSpace: sample()
        ActionSpace-->>Main: Return random action
        Main->>Env: env.step(action)
        Env-->>Main: Return observation, reward, terminated, etc.
        Main->>Env: env.render()
        
        alt If terminated
            Main->>Env: env.reset()
            Env-->>Main: Return new initial observation
        end
    end
    
    Main->>Env: env.close()
```

Sources: [examples/random_agent.py:12-24]()

## Code Walkthrough

The implementation consists of the following key steps:

### 1. Environment Creation and Initialization

```python
env = gym.make("gym_anm:ANM6Easy-v0")
o, _ = env.reset()
```

This creates an instance of the `ANM6Easy-v0` environment and initializes it with `reset()`, which returns the initial observation.

Sources: [examples/random_agent.py:13-14]()

### 2. Interaction Loop

```python
for i in range(10):
    a = env.action_space.sample()
    o, r, terminated, _, _ = env.step(a)
    env.render()
    time.sleep(0.5)  # otherwise the rendering is too fast for the human eye

    if terminated:
        o, _ = env.reset()
```

This loop:
1. Samples a random action from the environment's action space
2. Takes a step in the environment with that action
3. Receives an observation, reward, and termination flag
4. Renders the environment state
5. Adds a delay for better visualization
6. Resets the environment if a terminal state is reached

Sources: [examples/random_agent.py:16-23]()

### 3. Environment Cleanup

```python
env.close()
```

This ensures proper cleanup of the environment resources, particularly the rendering system.

Sources: [examples/random_agent.py:24]()

## Running the Example

To run the random agent example, execute the `examples/random_agent.py` script:

```
python examples/random_agent.py
```

When executed, the script will:
1. Create an `ANM6Easy-v0` environment
2. Run for 10 steps with random actions
3. Render the environment state after each step
4. Reset if a terminal state is reached
5. Close the environment when finished

## Comparison with Other Agent Types

The following table compares the random agent with other types of agents available in gym-anm:

| Agent Type | Implementation | Decision Strategy | Use Case |
|------------|----------------|-------------------|----------|
| Random Agent | `examples/random_agent.py` | Takes random actions | Baseline testing, environment validation |
| MPC Agent | `gym_anm.agents.mpc.py` | Uses model predictive control | Optimized control with forecasting |
| MPC Constant Agent | `gym_anm.agents.mpc_constant.py` | MPC with constant forecasts | Optimized control with simplified forecasts |
| MPC Perfect Agent | `gym_anm.agents.mpc_perfect.py` | MPC with perfect forecasts | Upper bound on performance |

Sources: [examples/random_agent.py]()

## Application in Environment Testing

The random agent serves several important purposes:

1. **Environment Validation**: Ensures the environment API works correctly
2. **Baseline Comparisons**: Provides a performance floor to compare against
3. **Debugging**: Helps identify issues in environment dynamics or rewards
4. **Rendering Testing**: Validates the visualization components

When developing custom environments as shown in [examples/custom_anm6.py]() or [examples/simple_env.py](), a random agent is typically the first integration test to ensure the environment behaves as expected.

## Summary

The random agent example demonstrates the minimal implementation required to interact with gym-anm environments. While not practical for solving real Active Network Management problems, it illustrates the core Gymnasium interaction pattern and provides a useful testing tool. More sophisticated agents, particularly the MPC-based agents included in the gym-anm package, should be used for actual ANM tasks.

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci_checks.yml](.github/workflows/ci_checks.yml)
- [.github/workflows/ci_release.yml](.github/workflows/ci_release.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page provides information for developers who want to contribute to or work with the gym-anm codebase. It covers the development environment setup, build system, dependencies, testing, and CI/CD workflows. For information about using the package as a user, see [Quick Start Guide](#1.2).

## Development Environment Setup

Setting up a development environment for gym-anm involves configuring Poetry, installing dependencies, and setting up appropriate tools.

### Poetry Installation

gym-anm uses Poetry for dependency management and packaging. To set up the development environment:

1. Install Poetry following the [official installation instructions](https://python-poetry.org/docs/#installation)
2. Clone the repository:
```bash
git clone https://github.com/robinhenry/gym-anm
cd gym-anm
```
3. Install dependencies:
```bash
poetry install
```

This will create a virtual environment and install all dependencies, including development dependencies.

Sources: [pyproject.toml:1-59]()

### Editor Configuration

The project uses several tools for code quality and formatting:

- **Black**: For code formatting (line length: 120)
- **Mypy**: For static type checking
- **Pytest**: For testing

Configure your editor to use these tools for a better development experience.

Sources: [pyproject.toml:51-58]()

## Build System and Dependencies

```mermaid
graph TD
    subgraph "Build System"
        poetry["Poetry"]
        dynamic_versioning["Dynamic Versioning"]
        
        poetry --> dynamic_versioning
        dynamic_versioning --> version["Version from Git Tags"]
    end
    
    subgraph "Dependencies"
        main_deps["Main Dependencies"]
        dev_deps["Development Dependencies"]
        docs_deps["Documentation Dependencies"]
    end
    
    poetry --> main_deps
    poetry --> dev_deps
    poetry --> docs_deps
    
    main_deps --> numpy["numpy (^2.1)"]
    main_deps --> pandas["pandas (^2.0)"]
    main_deps --> cvxpy["cvxpy (^1.2.2)"]
    main_deps --> gymnasium["gymnasium (^1.0.0)"]
    main_deps --> websocket["websocket-client (0.56.0)"]
    main_deps --> websocket_server["websocket-server (0.4)"]
    main_deps --> requests["requests (^2.28.1)"]
    
    dev_deps --> black["black (^22.8.0)"]
    dev_deps --> mypy["mypy (^0.981)"]
    dev_deps --> pytest["pytest (^7.1.3)"]
    dev_deps --> pytest_cov["pytest-cov (^3.0.0)"]
    
    docs_deps --> sphinx["sphinx_rtd_theme (^3.0)"]
```

### Dependencies Management

gym-anm uses Poetry for dependency management. Dependencies are defined in the `pyproject.toml` file:

- **Core Dependencies**: Required for running the package
- **Development Dependencies**: Required for development and testing
- **Documentation Dependencies**: Required for building the documentation

To add a new dependency:
```bash
poetry add package-name
```

To add a development dependency:
```bash
poetry add --group dev package-name
```

Sources: [pyproject.toml:17-38]()

### Version Management

The project uses `poetry-dynamic-versioning` to automatically generate version numbers from git tags:

- When a new release is created on GitHub, the version is automatically derived from the git tag
- The pattern follows PEP 440 versioning style
- This ensures that the package version always matches the release tag

Sources: [pyproject.toml:39-45](), [pyproject.toml:47-49]()

## Testing

```mermaid
flowchart LR
    A["Write Tests"] --> B["Run Tests Locally"]
    B --> C{"All Tests Pass?"}
    C -->|"No"| D["Fix Issues"]
    D --> B
    C -->|"Yes"| E["Push to Repository"]
    E --> F["CI Runs Tests"]
    F --> G{"CI Tests Pass?"}
    G -->|"No"| D
    G -->|"Yes"| H["Merge Changes"]
```

### Running Tests

Tests are written using pytest and can be run using:

```bash
poetry run pytest
```

To run tests with coverage reporting:

```bash
poetry run pytest --cov
```

This will generate a coverage report showing which parts of the code are covered by tests.

### Test Coverage Configuration

Coverage is configured in the `pyproject.toml` file to only measure the `gym_anm` package:

```
[tool.coverage.run]
source = ["gym_anm"]
```

Sources: [pyproject.toml:57-58]()

### Writing Tests

Tests are located in the `tests/` directory. When adding new features, corresponding tests should be added to ensure functionality and prevent regressions.

## CI/CD Workflows

gym-anm uses GitHub Actions for continuous integration and deployment.

```mermaid
flowchart TD
    subgraph "Continuous Integration"
        push["Push to Repository"] --> ci["CI Workflow"]
        ci --> checks["Checks Job"]
        checks --> python_matrix["Python Matrix: 3.10, 3.11, 3.13"]
        python_matrix --> install["Install Poetry & Dependencies"]
        install --> black["Run Black Formatter Check"]
        black --> tests["Run Tests with Coverage"]
        tests --> coverage["Upload Coverage Reports"]
    end
    
    subgraph "Continuous Deployment"
        release["Create GitHub Release"] --> release_workflow["Release Workflow"]
        release_workflow --> build["Build Package"]
        build --> publish["Publish to PyPI"]
    end
```

### Continuous Integration

The CI workflow is triggered on every push to the repository. It performs the following actions:

1. Runs on multiple Python versions (3.10, 3.11, 3.13)
2. Installs dependencies using Poetry
3. Checks code formatting with Black
4. Runs tests with pytest and collects coverage information
5. Uploads coverage reports

This ensures that code changes maintain compatibility across Python versions and meet code quality standards.

Sources: [.github/workflows/ci_checks.yml:1-34]()

### Release Process

The release workflow is triggered when a new release is created on GitHub:

1. Builds the package using Poetry
2. Publishes the package to PyPI

To create a new release:

1. Create a new tag following semantic versioning (e.g., `v1.0.0`)
2. Create a GitHub release from this tag
3. The release workflow will automatically build and publish the package

Sources: [.github/workflows/ci_release.yml:1-33]()

## Documentation

gym-anm uses Sphinx for documentation with Read the Docs for hosting.

```mermaid
flowchart TD
    subgraph "Documentation Build"
        docs_source["Documentation Source"] --> rtd["Read the Docs"]
        rtd --> build_env["Build Environment"]
        build_env --> install_poetry["Install Poetry"]
        install_poetry --> configure_poetry["Configure Poetry"]
        configure_poetry --> install_deps["Install Dependencies with Docs Group"]
        install_deps --> sphinx["Build with Sphinx"]
        sphinx --> html["HTML Documentation"]
    end
```

### Building Documentation Locally

To build the documentation locally:

1. Install documentation dependencies:
   ```bash
   poetry install --with docs
   ```

2. Build the documentation:
   ```bash
   cd docs
   make html
   ```

3. View the documentation in your browser by opening `docs/build/html/index.html`

### Read the Docs Configuration

The project is configured to build documentation on Read the Docs using the configuration in `.readthedocs.yaml`:

1. Uses Ubuntu 22.04 as the build environment
2. Configures Python 3.11
3. Installs Poetry
4. Installs project dependencies with the `docs` group
5. Builds the documentation using Sphinx

Sources: [.readthedocs.yaml:1-28]()

## Contributing Guidelines

When contributing to gym-anm, please follow these guidelines:

1. **Code Style**: Follow PEP 8 and use Black for formatting
2. **Type Hints**: Add type hints to new code and run mypy for type checking
3. **Tests**: Add tests for new functionality and ensure existing tests pass
4. **Documentation**: Update documentation when changing or adding features
5. **Commit Messages**: Write clear and descriptive commit messages

### Pull Request Workflow

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests locally
5. Submit a pull request
6. Ensure CI checks pass
7. Address review comments

By following these development guidelines, you can contribute effectively to the gym-anm project and maintain code quality and compatibility.

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a detailed technical overview of the build system and dependencies used in the gym-anm repository. It covers the package configuration, dependency management, build tools, and documentation setup. For information about CI/CD workflows, see [CI/CD Workflows](#7.2), and for testing procedures, see [Testing](#7.3).

## Project Configuration

The gym-anm project uses Poetry as its build system and dependency manager. The project configuration is defined in the `pyproject.toml` file, which follows the PEP 518 standard for Python project configuration.

### Project Metadata

The project metadata includes basic information about the package:

```mermaid
graph TD
    subgraph "Project Metadata"
        name["name = gym-anm"]
        version["version = dynamic"]
        description["description = RL environments for ANM"]
        license["license = MIT"]
        authors["authors = Robin Henry"]
        repo["repository = GitHub URL"]
        docs["documentation = readthedocs"]
    end
```

Sources: [pyproject.toml:1-15]()

### Package Structure

The package structure defined in the configuration specifies what should be included in the distribution:

```mermaid
graph TD
    project["pyproject.toml"]
    packages["packages = gym_anm"]
    exclude["exclude = tests, tests.*"]
    
    project --> packages
    project --> exclude
```

Sources: [pyproject.toml:12-15]()

## Dependency Management

gym-anm uses Poetry to manage all dependencies, which are organized into different groups based on their purpose.

### Core Dependencies

The main package dependencies are defined in the `tool.poetry.dependencies` section:

```mermaid
graph TD
    subgraph "Core Dependencies"
        python["python ^3.10"]
        numpy["numpy ^2.1"]
        pandas["pandas ^2.0"]
        cvxpy["cvxpy ^1.2.2"]
        gymnasium["gymnasium ^1.0.0"]
        websocket_client["websocket-client 0.56.0"]
        websocket_server["websocket-server 0.4"]
        requests["requests ^2.28.1"]
    end
```

Sources: [pyproject.toml:17-25]()

### Development Dependencies

Development dependencies are organized in a separate group and are only installed in development environments:

```mermaid
graph TD
    subgraph "Development Dependencies"
        black["black ^22.8.0"]
        mypy["mypy ^0.981"]
        pytest["pytest ^7.1.3"]
        pytest_cov["pytest-cov ^3.0.0"]
    end
```

Sources: [pyproject.toml:27-31]()

### Documentation Dependencies

Documentation dependencies are optional and only needed when building documentation:

```mermaid
graph TD
    subgraph "Documentation Dependencies"
        sphinx_rtd_theme["sphinx_rtd_theme ^3.0"]
    end
```

Sources: [pyproject.toml:33-37]()

## Build System Configuration

The build system configuration specifies how the package is built and distributed.

### Poetry Core and Dynamic Versioning

The project uses Poetry Core as the build backend, with Poetry Dynamic Versioning to automatically determine the version number from git tags:

```mermaid
flowchart TD
    subgraph "Build System"
        requires["requires = poetry-core, poetry-dynamic-versioning"]
        backend["build-backend = poetry_dynamic_versioning.backend"]
    end
    
    subgraph "Dynamic Versioning"
        enable["enable = true"]
        vcs["vcs = git"]
        style["style = pep440"]
        pattern["pattern = ^v?(?P<base>\d+(\.\d+)*)"]
    end
    
    requires --> backend
    enable --> vcs
    vcs --> style
    style --> pattern
```

Sources: [pyproject.toml:40-49]()

### Version Management

The package version is dynamically determined from git tags using poetry-dynamic-versioning:

| Configuration | Value | Description |
|---------------|-------|-------------|
| enable | true | Enables dynamic versioning |
| vcs | git | Uses git for version control |
| style | pep440 | Follows PEP 440 version standard |
| pattern | ^v?(?P<base>\d+(\.\d+)*) | Extracts version from git tags |
| bump | true | Automatically increments version numbers |

Sources: [pyproject.toml:40-45]()

## Development Tools Configuration

The project includes configuration for various development tools to maintain code quality.

### Code Formatting with Black

Black is configured with a line length of 120 characters:

```
[tool.black]
line-length = 120
```

Sources: [pyproject.toml:51-52]()

### Static Type Checking with MyPy

MyPy is configured to check all Python files in the gym_anm directory:

```
[tool.mypy]
files = ["gym_anm/**/*.py"]
```

Sources: [pyproject.toml:54-55]()

### Test Coverage

Coverage configuration is set to track test coverage for the gym_anm source code:

```
[tool.coverage.run]
source = ["gym_anm"]
```

Sources: [pyproject.toml:57-58]()

## Documentation Building

The project uses Read the Docs for hosting documentation, with configuration defined in `.readthedocs.yaml`.

### Read the Docs Configuration

```mermaid
flowchart TD
    subgraph "Read the Docs Build Process"
        build["Build Environment:
        Ubuntu 22.04
        Python 3.11"]
        install["Install:
        1. Install Poetry
        2. Configure poetry virtualenvs
        3. Install dependencies with docs group"]
        sphinx["Sphinx Configuration:
        docs/source/conf.py"]
    end
    
    build --> install
    install --> sphinx
```

Sources: [.readthedocs.yaml:5-27]()

### Documentation Setup

The documentation is built using Sphinx with the following configuration:

1. The build environment uses Ubuntu 22.04 with Python 3.11
2. Poetry is installed in the Read the Docs environment
3. Poetry is configured not to create a virtual environment
4. Dependencies are installed with the "docs" group enabled
5. Sphinx configuration is located at `docs/source/conf.py`

Sources: [.readthedocs.yaml:8-27]()

## Dependency Version Management

gym-anm uses various version specifiers to control dependency versions:

```mermaid
graph TD
    subgraph "Version Specifiers"
        caret["^ (caret) = Compatible updates"]
        pinned["No prefix = Exact version"]
    end
    
    subgraph "Examples"
        py["python ^3.10"]
        numpy["numpy ^2.1"]
        websocket["websocket-client 0.56.0"]
    end
    
    caret --> py
    caret --> numpy
    pinned --> websocket
```

Explanation of version specifiers:
- `^x.y.z`: Allows updates to any version compatible with x.y.z (same major version)
- `x.y.z`: Pins to exactly version x.y.z

Sources: [pyproject.toml:17-25]()

## Complete Dependency Flow

This diagram shows the complete structure of dependencies in the gym-anm project:

```mermaid
flowchart TD
    subgraph "gym-anm Package"
        core["Core Package"]
        dev["Development"]
        docs["Documentation"]
    end
    
    subgraph "Core Dependencies"
        python["python ^3.10"]
        numpy["numpy ^2.1"]
        pandas["pandas ^2.0"]
        cvxpy["cvxpy ^1.2.2"]
        gymnasium["gymnasium ^1.0.0"]
        websocket_client["websocket-client 0.56.0"]
        websocket_server["websocket-server 0.4"]
        requests["requests ^2.28.1"]
    end
    
    subgraph "Dev Dependencies"
        black["black ^22.8.0"]
        mypy["mypy ^0.981"]
        pytest["pytest ^7.1.3"]
        pytest_cov["pytest-cov ^3.0.0"]
    end
    
    subgraph "Docs Dependencies"
        sphinx["sphinx_rtd_theme ^3.0"]
    end
    
    core --> python
    core --> numpy
    core --> pandas
    core --> cvxpy
    core --> gymnasium
    core --> websocket_client
    core --> websocket_server
    core --> requests
    
    dev --> black
    dev --> mypy
    dev --> pytest
    dev --> pytest_cov
    
    docs --> sphinx
```

Sources: [pyproject.toml:17-37]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci_checks.yml](.github/workflows/ci_checks.yml)
- [.github/workflows/ci_release.yml](.github/workflows/ci_release.yml)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) workflows implemented in the gym-anm repository. It covers the automated processes that ensure code quality, test functionality, and handle package releases. For information about the build system and dependencies, see [Build System and Dependencies](#7.1), and for details about testing, see [Testing](#7.3).

## Overview

The gym-anm repository implements two main GitHub Actions workflows:

1. **Checks Workflow**: Runs on every push to verify code quality and test functionality
2. **Release Workflow**: Triggered when a new release is created to publish the package to PyPI

These workflows automate critical development processes to maintain code quality and streamline deployment.

```mermaid
flowchart TB
    subgraph "CI/CD Workflows"
        direction TB
        push["Git Push"]
        release["GitHub Release Creation"]
        
        checks["Checks Workflow"]
        publish["Release Workflow"]
        
        push --> checks
        release --> publish
    end
```

Sources: [.github/workflows/ci_checks.yml:1-2](), [.github/workflows/ci_release.yml:1-5]()

## Checks Workflow

The Checks workflow runs on every push to the repository and performs code quality checks and testing across multiple Python versions.

### Configuration and Matrix Strategy

The workflow uses a matrix strategy to test across multiple environments:

| Parameter | Values |
|-----------|--------|
| Python versions | 3.10, 3.11, 3.13 |
| Poetry version | 1.8 |
| Operating system | Ubuntu Latest |

The matrix strategy allows for parallel execution of up to 6 jobs, ensuring efficient testing across different Python versions.

```mermaid
flowchart TB
    subgraph "Checks Workflow"
        direction TB
        trigger["Push Event"]
        
        subgraph "Matrix"
            py310["Python 3.10"]
            py311["Python 3.11"]
            py313["Python 3.13"]
        end
        
        checkout["Checkout Repository"]
        setup["Setup Python & Poetry"]
        deps["Install Dependencies"]
        black["Run Black Code Formatter"]
        pytest["Run Tests with PyTest"]
        coverage["Upload Coverage to Codecov"]
        
        trigger --> Matrix
        Matrix --> checkout
        checkout --> setup
        setup --> deps
        deps --> black
        black --> pytest
        pytest --> coverage
    end
```

Sources: [.github/workflows/ci_checks.yml:4-13]()

### Workflow Steps

1. **Repository Checkout**: Fetches the latest code from the repository
2. **Environment Setup**: Installs the specified Python version and Poetry
3. **Dependency Installation**: Uses Poetry to install all project dependencies
4. **Code Formatting Check**: Runs Black to verify code formatting standards
5. **Testing**: Executes pytest with code coverage generation
6. **Coverage Reporting**: Uploads coverage reports to Codecov

Sources: [.github/workflows/ci_checks.yml:13-33]()

## Release Workflow

The Release workflow is triggered when a new release is created in GitHub. It builds and publishes the package to PyPI.

```mermaid
flowchart TB
    subgraph "Release Workflow"
        direction TB
        trigger["Release Creation Event"]
        checkout["Checkout Repository"]
        setup["Setup Python 3.11 & Poetry 1.8"]
        build["Build Wheel Package"]
        publish["Publish to PyPI"]
        
        trigger --> checkout
        checkout --> setup
        setup --> build
        build --> publish
    end
```

Sources: [.github/workflows/ci_release.yml:1-32]()

### Configuration

The release workflow uses a more specific configuration:

| Parameter | Value |
|-----------|-------|
| Python version | 3.11 |
| Poetry version | 1.8 |
| Operating system | Ubuntu Latest |

Unlike the Checks workflow, the Release workflow is configured with `fail-fast: false`, ensuring that if one job fails, others will still continue.

Sources: [.github/workflows/ci_release.yml:8-15]()

### Workflow Steps

1. **Repository Checkout**: Fetches the latest code from the repository
2. **Environment Setup**: Installs Python 3.11 and Poetry 1.8
3. **Package Building**: Uses Python's build module to create a wheel package
4. **PyPI Publication**: Publishes the built package to PyPI using the PyPI token

Sources: [.github/workflows/ci_release.yml:16-32]()

## Integrated CI/CD Pipeline

The following diagram shows how both workflows integrate to form a complete CI/CD pipeline:

```mermaid
flowchart LR
    subgraph "Development"
        dev["Developer"]
        repo["gym-anm Repository"]
        
        dev -->|"Make Changes"| repo
        repo -->|"Push"| checks
    end
    
    subgraph "Continuous Integration"
        checks["ci_checks.yml Workflow"]
        checks_result["Tests & Quality Checks"]
        
        checks --> checks_result
    end
    
    subgraph "Release Process"
        gh_release["Create GitHub Release"]
        release_flow["ci_release.yml Workflow"]
        
        checks_result -->|"All Checks Pass"| gh_release
        gh_release --> release_flow
    end
    
    subgraph "Deployment"
        build["Build Wheel Package"]
        pypi["PyPI Repository"]
        
        release_flow --> build
        build --> pypi
        pypi -->|"Available for Installation"| users["End Users"]
    end
```

Sources: [.github/workflows/ci_checks.yml](), [.github/workflows/ci_release.yml]()

## Required Secrets

The workflows rely on repository secrets to function properly:

| Secret | Purpose | Used In |
|--------|---------|---------|
| `CODECOV_TOKEN` | Authentication token for Codecov integration | Checks workflow |
| `PYPI_TOKEN` | API token for PyPI publication | Release workflow |

These secrets must be configured in the repository settings for the workflows to function correctly.

Sources: [.github/workflows/ci_checks.yml:32-33](), [.github/workflows/ci_release.yml:31-32]()

## Code Elements to Workflow Mapping

The following diagram maps specific code elements to the CI/CD workflows that validate and process them:

```mermaid
flowchart TD
    subgraph "Code Elements"
        code_format["Python Code Formatting"]
        tests["Test Files in tests/"]
        cov_report["Coverage Reports"]
        pkg_build["Package Build Config"]
    end
    
    subgraph "CI Workflow Elements"
        black_check["black --check"]
        pytest_run["pytest --cov"]
        codecov["codecov-action"]
    end
    
    subgraph "CD Workflow Elements"
        build_wheel["python -m build --wheel"]
        pypi_publish["gh-action-pypi-publish"]
    end
    
    code_format --> black_check
    tests --> pytest_run
    pytest_run --> cov_report
    cov_report --> codecov
    pkg_build --> build_wheel
    build_wheel --> pypi_publish
```

Sources: [.github/workflows/ci_checks.yml:26-33](), [.github/workflows/ci_release.yml:27-32]()

## Workflow Files

The gym-anm repository contains two GitHub Actions workflow files in the `.github/workflows` directory:

1. **ci_checks.yml**: Defines the CI workflow for code quality and testing
2. **ci_release.yml**: Defines the release workflow for publishing to PyPI

These files are written in YAML and follow GitHub Actions workflow syntax.

Sources: [.github/workflows/ci_checks.yml](), [.github/workflows/ci_release.yml]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/topics/rendering.rst](docs/source/topics/rendering.rst)
- [gym_anm/simulator/check_network.py](gym_anm/simulator/check_network.py)
- [gym_anm/simulator/components/__init__.py](gym_anm/simulator/components/__init__.py)
- [tests/envs/__init__.py](tests/envs/__init__.py)
- [tests/envs/custom_obs_space.py](tests/envs/custom_obs_space.py)
- [tests/simulator/test_branch.py](tests/simulator/test_branch.py)
- [tests/simulator/test_bus.py](tests/simulator/test_bus.py)
- [tests/simulator/test_devices.py](tests/simulator/test_devices.py)
- [tests/simulator/test_simulator_basics.py](tests/simulator/test_simulator_basics.py)
- [tests/simulator/test_simulator_transitions.py](tests/simulator/test_simulator_transitions.py)

</details>



This page provides comprehensive documentation on the testing framework and practices used in the gym-anm codebase. It covers the organization of tests, how to run existing tests, and guidelines for writing new tests when extending the codebase.

## Overview of the Testing Framework

The gym-anm library uses Python's built-in `unittest` framework for testing the codebase. Tests are organized hierarchically to mirror the package structure, with dedicated test files for specific components and functionality.

Sources: [tests/simulator/test_simulator_transitions.py:1-9](), [tests/simulator/test_simulator_basics.py:1-8]()

## Test Directory Structure

The tests are organized in a directory structure that parallels the main package structure. This organization makes it easy to locate tests for specific components or functionality.

### Test Directory Hierarchy

```mermaid
graph TD
    subgraph "Project Root"
        tests["tests/"]
        gym_anm["gym_anm/"]
    end

    subgraph "Test Directories"
        tests --> simulator_tests["simulator/"]
        tests --> envs_tests["envs/"]
        tests --> base_test["base_test.py"]
    end

    subgraph "Simulator Tests"
        simulator_tests --> test_simulator_basics["test_simulator_basics.py"]
        simulator_tests --> test_simulator_transitions["test_simulator_transitions.py"]
        simulator_tests --> test_branch["test_branch.py"]
        simulator_tests --> test_devices["test_devices.py"]
        simulator_tests --> test_bus["test_bus.py"]
    end

    subgraph "Environment Tests"
        envs_tests --> custom_obs_space["custom_obs_space.py"]
        envs_tests --> init["__init__.py"]
    end
```

Sources: [tests/simulator/test_simulator_transitions.py](), [tests/simulator/test_simulator_basics.py](), [tests/simulator/test_branch.py](), [tests/simulator/test_devices.py](), [tests/simulator/test_bus.py](), [tests/envs/custom_obs_space.py](), [tests/envs/__init__.py]()

## Running Tests

There are several ways to run the tests in the gym-anm repository.

### Running Individual Test Files

You can run individual test files using Python's unittest module:

```bash
python -m unittest tests/simulator/test_simulator_basics.py
```

### Running Test Classes or Methods

To run a specific test class or method, use the following syntax:

```bash
python -m unittest tests.simulator.test_simulator_basics.TestSimulator
python -m unittest tests.simulator.test_simulator_basics.TestSimulator.test_load_case
```

### Running All Tests

To run all tests in the repository:

```bash
python -m unittest discover tests
```

## Test Components and Organization

The test suite is organized around the major components of the gym-anm framework. Each component has dedicated test files that verify its functionality.

### Key Test Components

```mermaid
classDiagram
    class BaseTest {
        +assert_dict_all_close()
    }
    
    class TestSimulator {
        +setUp()
        +test_load_case()
        +test_admittance_matrix()
        +test_bus_bounds()
        +test_get_action_space()
        +test_get_state_space_buses()
        +test_get_state_space_devices()
        +test_get_state_space_branches()
        +test_get_bus_total_injections()
        +test_get_rendering_specs()
        +test_reward_no_penalty()
        +test_reward_with_penalty()
    }
    
    class TestSimulatorTransition {
        +setUp()
        +test_2bus_2dev()
        +test_3bus_4dev()
        +test_3bus_4dev_1transformer()
        +test_reset()
        +_check_pfe_solution()
    }
    
    class TestBus {
        +setUp()
        +test_simple_bus()
        +test_simple_slack()
        +test_bad_type()
        +test_negative_baskV()
        +test_negative_v_bounds()
        +test_infeasible_v_bounds()
    }
    
    class TestBranch {
        +setUp()
        +test_simple_branch()
        +test_bad_bus_ids()
        +test_default_values()
        +test_infinite_impedance()
        +test_bad_rxb()
        +test_bad_rate()
        +test_bad_transformer()
        +test_compute_currents()
        +test_compute_power_flows()
    }
    
    class TestDevice {
        +setUp()
        +test_bad_bus_id()
        +test_bad_type()
    }
    
    class TestLoad {
        +setUp()
        +test_simple_load()
        +test_slack_load()
        +test_positive_p_max()
        +test_infeasible_p_bounds()
        +test_map_pq()
    }
    
    class TestGenerator {
        +setUp()
        +test_simple_gen()
        +test_slack_gen()
        +test_negative_p_min()
        +test_infeasible_p_bounds()
        +test_infeasible_q_bounds()
        +test_defaut_p_values()
        +test_default_q_values()
        +test_p_plus()
        +test_p_minus()
        +test_q_plus()
        +test_q_minus()
        +test_infeasible_q_plus_minus()
        +test_setting_infeasible_ppot()
        +test_no_flexibility_limits()
        +test_map_pq_no_flexibility_limits()
        +test_map_pq_with_flex_limits()
    }
    
    class TestStorageUnit {
        +setUp()
        +test_simple_storage()
        +test_infeasible_p_bounds()
        +test_infeasible_q_bounds()
        +test_defaut_p_values()
        +test_default_q_values()
        +test_p_plus()
        +test_p_minus()
        +test_q_plus()
        +test_q_minus()
        +test_infeasible_q_plus_minus()
        +test_negative_soc_bounds()
        +test_infeasible_soc_bounds()
        +test_bad_eff()
        +test_update_soc_simple()
        +test_update_soc_clipping()
        +test_no_flexibility_limits()
        +test_map_pq_no_flexibility_limits()
        +test_map_pq_with_flex_limits()
    }
    
    class TestCustomObservationSpace {
        +setUp()
        +test_simple_builtin_obs_space()
    }
    
    BaseTest <|-- TestSimulator
    unittest.TestCase <|-- TestSimulatorTransition
    unittest.TestCase <|-- TestBus
    unittest.TestCase <|-- TestBranch
    unittest.TestCase <|-- TestDevice
    unittest.TestCase <|-- TestLoad
    unittest.TestCase <|-- TestGenerator
    unittest.TestCase <|-- TestStorageUnit
    unittest.TestCase <|-- TestCustomObservationSpace
```

Sources: [tests/simulator/test_simulator_basics.py:9-294](), [tests/simulator/test_simulator_transitions.py:9-267](), [tests/simulator/test_bus.py:9-62](), [tests/simulator/test_branch.py:8-138](), [tests/simulator/test_devices.py:9-567](), [tests/envs/custom_obs_space.py:8-74]()

## Key Test Files and Their Purpose

The following table summarizes the main test files and what they verify:

| Test File | Purpose |
|-----------|---------|
| `test_simulator_transitions.py` | Tests the power flow simulation calculations and transitions between states |
| `test_simulator_basics.py` | Tests basic functionality of the simulator including admittance matrix calculation, action and state spaces, and reward computation |
| `test_branch.py` | Tests transmission line component initialization, validation, and calculations |
| `test_devices.py` | Tests device components (Generator, Load, StorageUnit) for correct initialization, validation, and power flow mapping |
| `test_bus.py` | Tests bus component initialization and validation |
| `custom_obs_space.py` | Tests custom observation space functionality in environments |

Sources: [tests/simulator/test_simulator_transitions.py](), [tests/simulator/test_simulator_basics.py](), [tests/simulator/test_branch.py](), [tests/simulator/test_devices.py](), [tests/simulator/test_bus.py](), [tests/envs/custom_obs_space.py]()

## Test Case Structure

Most test classes in the gym-anm codebase follow a common structure:

1. **Setup**: The `setUp` method initializes test fixtures
2. **Test methods**: Individual methods that test specific functionality
3. **Helper methods**: Private helper methods for common validation tasks

### Common Test Setup Pattern

```mermaid
sequenceDiagram
    participant TestCase as "Test Case"
    participant setUp as "setUp() Method"
    participant SystemUnderTest as "System Under Test"
    participant TestMethod as "Test Method"
    participant Assertions as "Assertions"
    
    TestCase->>setUp: Initialize
    setUp->>SystemUnderTest: Create test fixture
    setUp->>TestCase: Store fixture and test parameters
    
    TestCase->>TestMethod: Run test
    TestMethod->>SystemUnderTest: Perform operations
    SystemUnderTest-->>TestMethod: Return results
    TestMethod->>Assertions: Verify results
    Assertions-->>TestMethod: Pass/Fail
    TestMethod-->>TestCase: Report test status
```

Sources: [tests/simulator/test_simulator_basics.py:10-33](), [tests/simulator/test_simulator_transitions.py:10-17]()

## Example Test Case: Simulator Transitions

The `TestSimulatorTransition` class in `test_simulator_transitions.py` is a good example of a comprehensive test case. It tests the power flow equations and state transitions in the simulator.

### Key Methods in TestSimulatorTransition

1. **`setUp`**: Initializes test parameters such as time step and base MVA
2. **`test_2bus_2dev`**: Tests a simple 2-bus network with 2 devices
3. **`test_3bus_4dev`**: Tests a more complex network with 3 buses and 4 devices
4. **`test_3bus_4dev_1transformer`**: Tests a network with a transformer
5. **`test_reset`**: Tests the reset functionality
6. **`_check_pfe_solution`**: Helper method that validates power flow equation solutions

### Testing Network Creation and Transitions

```mermaid
flowchart TD
    subgraph "Test Setup"
        A["Define network parameters"] --> B["Create Simulator instance"]
        B --> C["Set device power injections"]
    end
    
    subgraph "Power Flow Solution"
        C --> D["Set bus injections"]
        D --> E["Solve power flow equations"]
        E --> F["Check solution"]
    end
    
    subgraph "Solution Validation"
        F --> G["Verify slack bus voltage"]
        G --> H["Verify bus power injections"]
        H --> I["Verify bus complex power"]
        I --> J["Verify bus currents"]
        J --> K["Verify branch currents"]
        K --> L["Verify branch power flows"]
    end
```

Sources: [tests/simulator/test_simulator_transitions.py:18-146](), [tests/simulator/test_simulator_transitions.py:189-265]()

## Network Specification Testing

The `check_network_specs` function in `check_network.py` is used to validate network specifications before they are used in simulations. Test cases verify that this validation works correctly.

Key validations include:

1. Positive base MVA value
2. Single slack bus specified
3. Single slack device specified
4. Matching slack bus and device
5. Unique bus IDs
6. Unique device IDs
7. No parallel branches
8. Valid branch connections

Sources: [gym_anm/simulator/check_network.py:7-64]()

## Component Testing

### Bus Component Testing

The `TestBus` class tests the initialization and validation of the `Bus` class, verifying:

- Correct parameter assignment
- Slack bus identification
- Validation of bus type, voltage base, and voltage bounds

Sources: [tests/simulator/test_bus.py:9-62]()

### Device Component Testing

The device tests verify the behavior of different types of devices:

- `TestDevice`: Base device validation
- `TestLoad`: Load device with power consumption
- `TestGenerator`: Generator with power production
- `TestStorageUnit`: Storage unit with charge/discharge capabilities

Each test class verifies initialization, parameter validation, and device-specific functionality like power mapping and state-of-charge updates.

Sources: [tests/simulator/test_devices.py:9-567]()

### Branch Component Testing

The `TestBranch` class verifies the transmission line component:

- Parameter initialization and validation
- Current calculation
- Power flow calculation
- Handling of transformers

Sources: [tests/simulator/test_branch.py:8-138]()

## Environment Testing

Tests for the environment components verify:

- Custom observation space functionality
- Proper mapping of simulator states to observations
- Bounds calculation for observation spaces

Sources: [tests/envs/custom_obs_space.py:8-74]()

## Writing New Tests

When extending the gym-anm codebase with new functionality, you should follow these guidelines for writing tests:

1. **Mirror the package structure**: Create test files in the appropriate test directory
2. **Use `unittest.TestCase`**: Extend this class for your test cases
3. **Use `setUp` for common initialization**: Initialize test fixtures in the `setUp` method
4. **Name test methods with `test_` prefix**: This allows unittest to discover them
5. **Use descriptive method names**: Names should describe what is being tested
6. **Test both normal and edge cases**: Verify behavior with valid inputs and error cases
7. **Use parameterized testing**: Test multiple input values where appropriate
8. **Document test purpose**: Add docstrings to explain what each test is verifying

## Conclusion

The testing framework in gym-anm provides comprehensive verification of the codebase functionality. By following the established patterns when adding new tests, you can ensure that the framework remains robust and reliable when making changes or adding features.

For information about continuous integration and deployment workflows, see [CI/CD Workflows](#7.2).