<!-- source: DeepWiki mcp.deepwiki.com · repo upb-lea/gym-electric-motor · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [examples/environment_features/GEM_cookbook.ipynb](examples/environment_features/GEM_cookbook.ipynb)
- [examples/gem_controllers/example.py](examples/gem_controllers/example.py)
- [examples/observers/state_observer_example.py](examples/observers/state_observer_example.py)
- [pyproject.toml](pyproject.toml)
- [src/gym_electric_motor/observers/__init__.py](src/gym_electric_motor/observers/__init__.py)
- [src/gym_electric_motor/observers/observer.py](src/gym_electric_motor/observers/observer.py)

</details>



Gym-Electric-Motor (GEM) is a Python toolbox designed for the simulation and control of various electric motors. This document provides a high-level introduction to the GEM framework, explaining its purpose, architecture, and main components.

GEM is built upon [Farama Gymnasium Environments](https://gymnasium.farama.org/) and provides a standardized interface for both classical control simulation and reinforcement learning experiments. It allows users to construct a typical drive train with standard building blocks (supply voltages, converters, electric motors, and load models) and offers a rich interface for implementing various control algorithms, from traditional PI controllers to advanced reinforcement learning agents.

## Purpose and Scope

The core purpose of GEM is to provide a unified, flexible, and extensible environment for electric motor control research, education, and development. GEM aims to:

1. Simulate various types of electric motors with realistic dynamics
2. Support different control strategies, from classical control to reinforcement learning
3. Provide a standardized interface for algorithm development and benchmarking
4. Facilitate rapid prototyping and testing of motor control algorithms

GEM supports multiple types of electric motors, including DC motors (permanent magnet, series, shunt), synchronous motors (PMSM, SynRM, EESM), and induction motors (SCIM, DFIM), along with different power electronic converters, load models, and control structures.

For detailed information about specific components:
- For physical system components, see [Physical Systems](#2.1)
- For different controller types and implementations, see [Controllers](#3)
- For usage examples with different motor types, see [Usage and Examples](#4)

Sources: [README.md:20-23](), [examples/environment_features/GEM_cookbook.ipynb:18-22]()

## System Architecture

GEM follows a modular architecture with clearly defined components and interfaces. The main components are:

```mermaid
graph TD
    A["GEM Environment"] --> B["Physical System"]
    A --> C["Reference Generator"]
    A --> D["Reward Function"]
    A --> E["Visualization"]
    A --> F["Constraint Monitor"]
    A --> G["Observers"]
    
    B --> B1["Voltage Supply"]
    B --> B2["Converter"]
    B --> B3["Electric Motor"]
    B --> B4["Mechanical Load"]
    B --> B5["ODE Solver"]
    
    C --> C1["Step Reference"]
    C --> C2["Sinusoidal Reference"]
    C --> C3["Wiener Process"]
    C --> C4["Switched Reference"]
    
    D --> D1["Weighted Sum"]
    D --> D2["Constraint Reward"]
    
    E --> E1["Motor Dashboard"]
    
    G --> G1["State Observer"]
    
    classDef core fill:#f9f,stroke:#333,stroke-width:1px
    class A,B,C,D,E,F,G core
```

The system centers around the **GEM Environment**, which coordinates all components and provides the Gymnasium interface. The **Physical System** simulates the electric motor drive train, the **Reference Generator** provides target values, the **Reward Function** evaluates performance, and the **Visualization** displays the system state.

Sources: [README.md:70-77](), [examples/environment_features/GEM_cookbook.ipynb:42-49]()

## Workflow and Interaction

The following sequence diagram illustrates how components interact during a typical GEM simulation:

```mermaid
sequenceDiagram
    participant Agent
    participant Env as GEM Environment
    participant PS as Physical System
    participant RG as Reference Generator
    participant RF as Reward Function
    participant CM as Constraint Monitor
    participant Viz as Visualization
    
    Note over Agent,Viz: Initialization Phase
    Agent->>Env: gem.make(env_id)
    Env->>PS: initialize
    Env->>RG: initialize
    Env->>RF: initialize
    Env->>CM: initialize
    Env->>Viz: initialize
    
    Note over Agent,Viz: Reset Phase
    Agent->>Env: reset()
    Env->>PS: reset()
    PS-->>Env: initial_state
    Env->>RG: reset(initial_state)
    RG-->>Env: reference
    Env-->>Agent: observation=(state, reference)
    
    Note over Agent,Viz: Simulation Loop
    loop For each step
        Agent->>Env: step(action)
        Env->>PS: simulate(action)
        PS-->>Env: next_state
        Env->>RG: get_reference(next_state)
        RG-->>Env: reference
        Env->>CM: check_constraints(next_state)
        CM-->>Env: violation_degree
        Env->>RF: reward(next_state, reference, violation_degree)
        RF-->>Env: reward
        Env->>Viz: step(next_state, reference, reward)
        Env-->>Agent: observation=(next_state, reference), reward, terminated, truncated, info
    end
```

This workflow follows the standard Gymnasium interface, making GEM compatible with various reinforcement learning frameworks and control approaches.

Sources: [README.md:35-47](), [examples/environment_features/GEM_cookbook.ipynb:101-127]()

## Physical System Components

GEM provides comprehensive models for all components of an electric drive train:

```mermaid
graph LR
    subgraph "Physical System"
        PS["Physical System"] --> VS["Voltage Supply"]
        PS --> C["Converter"]
        PS --> EM["Electric Motor"]
        PS --> ML["Mechanical Load"]
        PS --> ODE["ODE Solver"]
        
        VS --> VS1["Ideal Supply"]
        VS --> VS2["RC Supply"]
        VS --> VS3["AC Supply"]
        
        C --> C1["Continuous Converters"]
        C --> C2["Finite Converters"]
        
        C1 --> C1a["1QC (One Quadrant)"]
        C1 --> C1b["2QC (Two Quadrant)"]
        C1 --> C1c["4QC (Four Quadrant)"]
        C1 --> C1d["B6C (Six-Pulse Bridge)"]
        
        EM --> EM1["DC Motors"]
        EM --> EM2["AC Motors"]
        
        EM1 --> EM1a["Permanently Excited"]
        EM1 --> EM1b["Externally Excited"]
        EM1 --> EM1c["Series"]
        EM1 --> EM1d["Shunt"]
        
        EM2 --> EM2a["PMSM"]
        EM2 --> EM2b["SynRM"]
        EM2 --> EM2c["EESM"]
        EM2 --> EM2d["SCIM"]
        EM2 --> EM2e["DFIM"]
        
        ML --> ML1["Polynomial Load"]
        ML --> ML2["Constant Speed"]
        ML --> ML3["External Speed"]
    end
```

The **Physical System** integrates these components to simulate realistic motor behavior, including electromagnetic dynamics and mechanical interactions.

Sources: [README.md:82-87](), [examples/environment_features/GEM_cookbook.ipynb:54-72]()

## Environment Interface

GEM environments follow the Gymnasium interface, providing a standardized way to interact with electric motor simulations:

```python
import gym_electric_motor as gem

# Create environment
env = gem.make("Finite-CC-PMSM-v0")

# Reset environment to get initial state
(state, reference), info = env.reset()

# Simulation loop
for _ in range(10000):
    # Take action (here using random actions)
    (states, references), rewards, terminated, truncated, info = env.step(env.action_space.sample())
    
    # Check if episode is done
    if terminated or truncated:
        (states, references), info = env.reset()

# Close environment when finished
env.close()
```

Environment IDs follow the pattern `{Cont|Finite}-{CC|TC|SC}-{MotorType}-v0`, where:
- `Cont` or `Finite` specifies continuous or discrete action space
- `CC`, `TC`, or `SC` specifies Current Control, Torque Control, or Speed Control
- `MotorType` is the motor type (e.g., PMSM, SCIM, PermExDc)

Sources: [README.md:36-48](), [examples/environment_features/GEM_cookbook.ipynb:128-159]()

## Key Capabilities

### Supported Motor Types

GEM supports a wide range of electric motors:

| Category | Motor Types |
|----------|-------------|
| DC Motors | Permanently Excited (PermExDc), Externally Excited (ExtExDc), Series (SeriesDc), Shunt (ShuntDc) |
| Synchronous Motors | Permanent Magnet (PMSM), Synchronous Reluctance (SynRM), Externally Excited (EESM) |
| Induction Motors | Squirrel Cage (SCIM), Doubly-Fed (DFIM) |

### Control Approaches

GEM facilitates various control approaches:

1. **Classical Control**: PI controllers, field-oriented control, cascaded control structures
2. **Model Predictive Control**: Optimization-based control using physics models
3. **Reinforcement Learning**: Deep learning-based control using frameworks like Stable-Baselines3

### Observer System

GEM provides an observer system to access and monitor state variables:

```python
from gym_electric_motor.observers import StateObserver

# Create environment and observer
env = gem.make("Cont-CC-PMSM-v0")
state_observer = StateObserver(env)

# Reset environment
(state, reference), _ = env.reset()

# Observe specific state variable
torque = state_observer.observe("torque")
print(f"Torque: {torque}")
```

The StateObserver provides error-checking and easy access to normalized or denormalized state values.

Sources: [examples/observers/state_observer_example.py:72-83](), [src/gym_electric_motor/observers/observer.py:26-55]()

## Integration with Control Systems

GEM seamlessly integrates with various control approaches:

```mermaid
graph TD
    subgraph "GEM Environment"
        E["Environment Interface"]
        P["Physical System"]
        R["Reference Generator"]
        O["Observer"]
    end
    
    subgraph "Control Systems"
        C["Controller Interface"]
        C --> C1["Classical Controllers"]
        C --> C2["Model Predictive Control"]
        C --> C3["Reinforcement Learning"]
        
        C1 --> C1a["PI Controllers"]
        C1 --> C1b["Cascaded Control"]
        C1 --> C1c["Field Oriented Control"]
        
        C2 --> C2a["GEKKO MPC"]
        
        C3 --> C3a["DQN"]
        C3 --> C3b["DDPG"]
    end
    
    E <--> C
    C --> A["Action"]
    A --> P
    P --> S["State"]
    R --> Ref["Reference"]
    S --> O
    Ref --> O
    O --> C
```

The system provides a unified interface for different control approaches, allowing researchers to compare various techniques on the same motor models and tasks.

Sources: [README.md:31-33](), [examples/gem_controllers/example.py:9-37]()

## Getting Started

GEM can be installed using pip:

```
pip install gym-electric-motor
```

The project provides interactive notebooks and example scripts to help users get started:
- GEM cookbook for exploring basic features
- Examples of reinforcement learning controllers (DDPG, DQN)
- Examples of model predictive control implementations
- Standalone example scripts for minimalistic demonstrations

These resources demonstrate how to create environments, implement controllers, and run simulations for various motor types and control tasks.

Sources: [README.md:25-33](), [README.md:52-57]()

---

