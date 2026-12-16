# Page: Overview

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

# Page: Core System Architecture

# Core System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py](examples/classic_controllers/integration_test_classic_controllers_dc_motor.py)

</details>



## Purpose and Scope

This document explains the overall architecture of the gym-electric-motor (GEM) library, focusing on the core components and their interactions. It provides a technical overview of how the system is designed, the relationships between major components, and the flow of data during simulation. For more detailed information about specific physical systems like motors and converters, see [Physical Systems](#2.1). For environment components like observers and reference generators, see [Environment Components](#2.2).

## High-Level Architecture

GEM is built on a modular architecture that follows the OpenAI Gym (now Gymnasium) interface pattern, enabling seamless integration with reinforcement learning algorithms while supporting classical control approaches.

```mermaid
graph TD
    subgraph "GEM Core Architecture"
        ENV["ElectricMotorEnvironment"] --> PS["PhysicalSystem"]
        ENV --> RG["ReferenceGenerator"]
        ENV --> RF["RewardFunction"]
        ENV --> OB["StateObserver"]
        ENV --> VZ["Visualization"]
        
        PS --> VS["VoltageSupply"]
        PS --> CV["PowerElectronicConverter"]
        PS --> EM["ElectricMotor"]
        PS --> ML["MechanicalLoad"]
        PS --> ODE["ODESolver"]
    end
```

The diagram illustrates the main components and their hierarchical relationships. The `ElectricMotorEnvironment` serves as the central coordinator, orchestrating the interaction between all other components to create a cohesive simulation environment.

Sources:
- [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py:44-49]()

## Core Components

### ElectricMotorEnvironment

The environment implements the Gymnasium interface, providing the standard `reset()`, `step()`, and `close()` methods. It coordinates all other components and manages the simulation flow.

```mermaid
classDiagram
    class ElectricMotorEnvironment {
        +physical_system: PhysicalSystem
        +reference_generator: ReferenceGenerator
        +reward_function: RewardFunction
        +state_observer: StateObserver
        +visualization: Visualization
        +reset(seed=None)
        +step(action)
        +render()
        +close()
    }
    
    ElectricMotorEnvironment --> PhysicalSystem
    ElectricMotorEnvironment --> ReferenceGenerator
    ElectricMotorEnvironment --> RewardFunction
    ElectricMotorEnvironment --> StateObserver
    ElectricMotorEnvironment --> Visualization
```

The environment is typically created using the `gem.make()` function, which accepts the environment ID and various configuration parameters to customize the simulation components.

Sources:
- [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py:44-49]()

### PhysicalSystem

The `PhysicalSystem` simulates the behavior of the electric motor drive system, integrating multiple physical components:

```mermaid
classDiagram
    class PhysicalSystem {
        +voltage_supply: VoltageSupply
        +converter: PowerElectronicConverter
        +electrical_motor: ElectricMotor
        +mechanical_load: MechanicalLoad
        +ode_solver: ODESolver
        +simulate(action, time_step)
        +reset(states=None)
        +get_state_space()
        +get_action_space()
    }
    
    PhysicalSystem --> VoltageSupply
    PhysicalSystem --> PowerElectronicConverter
    PhysicalSystem --> ElectricMotor
    PhysicalSystem --> MechanicalLoad
    PhysicalSystem --> ODESolver
    
    class ElectricMotor {
        +MOTOR_PARAMETER
        +LIMITS
        +electrical_ode()
        +mechanical_ode()
        +get_state_space()
    }
    
    class PowerElectronicConverter {
        +set_action(action)
        +convert_to_motor_input(voltage)
        +get_action_space()
    }
```

The `PhysicalSystem` handles the simulation of the motor's dynamic behavior based on the actions provided by the agent or controller.

Sources:
- [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py:26-30]()

### ReferenceGenerator

The `ReferenceGenerator` provides reference signals (setpoints) for the controller to track. These can be various patterns like step functions, sinusoidal waves, or custom trajectories.

```mermaid
classDiagram
    class ReferenceGenerator {
        +reset(initial_state)
        +get_reference(state)
        +get_reference_state()
        +set_modules(modules)
    }
    
    ReferenceGenerator <|-- ConstantReferenceGenerator
    ReferenceGenerator <|-- WienerProcessReferenceGenerator
    ReferenceGenerator <|-- SinusoidalReferenceGenerator
    ReferenceGenerator <|-- StepReferenceGenerator
    
    class SinusoidalReferenceGenerator {
        +amplitude_range: tuple
        +frequency_range: tuple
        +offset_range: tuple
        +episode_lengths: tuple
    }
```

The `ReferenceGenerator` creates the target signals that the controller aims to track, such as speed or current setpoints.

Sources:
- [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py:36-41]()

### RewardFunction

The `RewardFunction` calculates the reward signal for reinforcement learning agents based on tracking performance and constraint satisfaction.

```mermaid
graph TD
    subgraph "RewardFunction Hierarchy"
        RF["RewardFunction"] --> WS["WeightedSumReward"]
        RF --> ER["ElectricMotorReward"]
        
        WS --> S1["RewardTerm1"]
        WS --> S2["RewardTerm2"]
        WS --> S3["RewardTermN"]
        
        ER --> TR["TargetReward"]
        ER --> CVR["ConstraintViolationReward"]
    end
```

The `RewardFunction` evaluates the performance of the control action by comparing the system state to the reference and checking for constraint violations.

### StateObserver

The `StateObserver` processes the raw system state to create observations for the agent or controller. It can normalize states, filter them, or add noise to simulate real-world sensor conditions.

```mermaid
classDiagram
    class StateObserver {
        +observe(system_state)
        +reset()
        +get_observation_space()
    }
    
    StateObserver <|-- ElectricMotorObserver
    
    class ElectricMotorObserver {
        +noise_function
        +state_filter
        +observation_space
    }
```

The `StateObserver` transforms the internal system state into the format expected by the agent or controller, applying transformations like normalization or noise addition.

### Visualization

The `Visualization` component provides real-time feedback on the simulation, showing the system state, reference signals, and other relevant information.

```mermaid
classDiagram
    class Visualization {
        +render(system_state, reference, reward, done)
        +reset()
        +close()
    }
    
    Visualization <|-- MotorDashboard
    
    class MotorDashboard {
        +render_mode: RenderMode
        +additional_plots: list
        +show_and_hold()
        +save_to_file(filename)
    }
    
    MotorDashboard --> StatePlot
    MotorDashboard --> ExternallyReferencedStatePlot
```

The `Visualization` component displays the simulation data in real-time, allowing users to monitor the behavior of the system.

Sources:
- [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py:42]()
- [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py:85-86]()

## System Flow and Execution

The execution flow in GEM follows the standard Gymnasium interface pattern with initialization, reset, and step phases.

```mermaid
sequenceDiagram
    participant Agent
    participant Env as ElectricMotorEnvironment
    participant PS as PhysicalSystem
    participant RG as ReferenceGenerator
    participant RF as RewardFunction
    participant OB as StateObserver
    participant VZ as Visualization
    
    Note over Agent,VZ: Initialization Phase
    Agent->>Env: gem.make(env_id, **kwargs)
    Env->>PS: initialize()
    Env->>RG: initialize()
    Env->>RF: initialize()
    Env->>OB: initialize()
    Env->>VZ: initialize()
    
    Note over Agent,VZ: Reset Phase
    Agent->>Env: reset(seed=1337)
    Env->>PS: reset()
    PS-->>Env: initial_state
    Env->>RG: reset(initial_state)
    RG-->>Env: reference
    Env->>OB: observe(initial_state, reference)
    OB-->>Env: observation
    Env-->>Agent: (state, reference), info
    
    Note over Agent,VZ: Simulation Loop
    loop For each step
        Agent->>Env: step(action)
        Env->>PS: simulate(action)
        PS-->>Env: next_state
        Env->>RG: get_reference(next_state)
        RG-->>Env: reference
        Env->>RF: get_reward(next_state, reference)
        RF-->>Env: reward
        Env->>OB: observe(next_state, reference)
        OB-->>Env: observation
        Env->>VZ: render(next_state, reference, reward)
        Env-->>Agent: (next_state, reference), reward, terminated, truncated, info
    end
```

This sequence diagram illustrates the execution flow of a GEM environment, from initialization through each simulation step.

Sources:
- [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py:66]()
- [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py:69-82]()

## Integration Example

The following table outlines the typical steps to set up and run a GEM environment:

| Step | Description | Example Code |
|------|-------------|--------------|
| 1. Motor Configuration | Define the motor type, control type, and action type | `motor = Motor(MotorType.PermanentlyExcitedDcMotor, ControlType.SpeedControl, ActionType.Continuous)` |
| 2. Reference Generator | Configure the reference signals | `ref_generator = SinusoidalReferenceGenerator(amplitude_range=(1, 1), frequency_range=(5, 5))` |
| 3. Visualization | Set up visualization components | `motor_dashboard = MotorDashboard(additional_plots=external_ref_plots)` |
| 4. Environment Creation | Create the GEM environment | `env = gem.make(motor.env_id(), visualization=motor_dashboard, reference_generator=ref_generator)` |
| 5. Controller Initialization | Create a controller | `controller = Controller.make(env)` |
| 6. Simulation Loop | Run the simulation | `(state, reference), _ = env.reset(seed=1337)` <br> `for i in range(10001):` <br> `    action = controller.control(state, reference)` <br> `    (state, reference), reward, terminated, truncated, _ = env.step(action)` |

This example demonstrates how the different components interact to create a complete motor control simulation.

Sources:
- [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py:26-82]()

## Configuration Options

GEM provides extensive configuration options for each component through the `gem.make()` function parameters:

| Component | Key Parameters | Description |
|-----------|----------------|-------------|
| Environment | `env_id` | Identifier for the specific environment (motor type, control type, action type) |
| | `render_mode` | How to render the environment (human, rgb_array, etc.) |
| | `visualization` | Custom visualization component |
| Physical System | `motor_parameter` | Custom motor parameters |
| | `converter_parameter` | Custom converter parameters |
| | `load_parameter` | Custom load parameters |
| | `ode_solver` | ODE solver and parameters for the system dynamics |
| Reference Generator | `reference_generator` | Custom reference generator |
| | `reference_state` | Which state to use for reference generation |
| Reward Function | `reward_function` | Custom reward function |
| | `reward_weights` | Weights for different reward components |
| StateObserver | `state_filter` | Function to filter or transform states |
| | `observation_space` | Custom observation space |

These configuration options allow users to customize every aspect of the simulation to match their specific requirements.

Sources:
- [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py:44-49]()

## Motor and Control Type Definition

GEM uses enumerations to define the possible motor types, control types, and action types:

```mermaid
graph TD
    subgraph "Motor and Control Types"
        MT["MotorType"] --> DC["DC Motors"]
        MT --> SM["Synchronous Motors"]
        MT --> IM["Induction Motors"]
        
        DC --> PDC["PermanentlyExcitedDcMotor"]
        DC --> EDC["ExternallyExcitedDcMotor"]
        DC --> SDC["SeriesDcMotor"]
        DC --> SHDC["ShuntDcMotor"]
        
        CT["ControlType"] --> SC["SpeedControl (SC)"]
        CT --> TC["TorqueControl (TC)"]
        CT --> CC["CurrentControl (CC)"]
        
        AT["ActionType"] --> CO["Continuous"]
        AT --> FI["Finite"]
    end
```

The environment ID is typically constructed by combining these types, for example, `'Cont-CC-PermExDc'` for a continuous-action current control environment with a permanently excited DC motor.

Sources:
- [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py:6]()
- [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py:12-24]()

## Summary

The Core System Architecture of GEM provides a flexible, modular framework for simulating electric motor control systems. The main components (Environment, Physical System, Reference Generator, Reward Function, State Observer, and Visualization) work together to create a comprehensive simulation environment that can be used for both classical control and reinforcement learning applications. The design follows the Gymnasium interface, making it compatible with a wide range of reinforcement learning algorithms while also supporting traditional control approaches.

---

# Page: Physical Systems

# Physical Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conf.py](tests/conf.py)
- [tests/test_physical_systems/test_converters.py](tests/test_physical_systems/test_converters.py)
- [tests/test_physical_systems/test_electric_motors.py](tests/test_physical_systems/test_electric_motors.py)
- [tests/test_physical_systems/test_voltage_supplies.py](tests/test_physical_systems/test_voltage_supplies.py)

</details>



## Purpose and Scope

This document describes the Physical Systems component of the gym-electric-motor (GEM) framework. Physical Systems simulate the core electromechanical behavior of electric motor drives, including electric motors, power electronic converters, mechanical loads, voltage supplies, and the ODE solver that ties them together. 

The Physical System forms the foundation of the GEM simulation environment and interacts with controllers, reference generators, and other components to create a complete motor control simulation. For information about the overall environment structure, see [Core System Architecture](#2) and for details about the controllers, see [Controllers](#3).

## Overview

A Physical System in GEM represents a complete electromechanical drive system. It encapsulates all the physical components necessary to model the behavior of an electric motor drive, from the power supply to the mechanical load.

```mermaid
graph TD
    subgraph "PhysicalSystem"
        VS["Voltage Supply"] --> PC["Power Electronic Converter"]
        PC --> EM["Electric Motor"]
        EM --> ML["Mechanical Load"]
        ODE["ODE Solver"] --- VS
        ODE --- PC
        ODE --- EM
        ODE --- ML
    end
    
    subgraph "Interfaces"
        A["Action"] --> PC
        EM --> S["State"]
    end
```

Sources: tests/test_physical_systems/test_converters.py, tests/test_physical_systems/test_voltage_supplies.py

The Physical System defines the state transitions of the motor drive based on the actions (control inputs) applied. Each component addresses a specific aspect of the electromechanical behavior:

1. **Voltage Supply**: Provides power to the system
2. **Power Electronic Converter**: Converts supply voltage to motor voltage based on control signals
3. **Electric Motor**: Converts electrical energy to mechanical energy
4. **Mechanical Load**: Represents the mechanical resistance/load on the motor
5. **ODE Solver**: Numerically solves the differential equations that model the system dynamics

## System Components

### Voltage Supplies

Voltage supplies provide the input power to the motor drive system. GEM implements several types of voltage supplies to model different power sources.

```mermaid
classDiagram
    class VoltageSupply {
        +u_nominal
        +supply_range
        +reset()
        +get_voltage()
    }
    
    VoltageSupply <|-- IdealVoltageSupply
    VoltageSupply <|-- RCVoltageSupply
    VoltageSupply <|-- AC1PhaseSupply
    VoltageSupply <|-- AC3PhaseSupply
    
    class IdealVoltageSupply {
        +u_nominal
    }
    
    class RCVoltageSupply {
        +u_0
        +r
        +c
        +system_equation()
    }
    
    class AC1PhaseSupply {
        +max_amp
        +f
        +phi
    }
    
    class AC3PhaseSupply {
        +max_amp
        +f
        +phi
    }
```

Sources: tests/test_physical_systems/test_voltage_supplies.py

#### Voltage Supply Types

1. **IdealVoltageSupply**: Provides a constant voltage output
   - Simplest voltage supply model
   - Returns a constant nominal voltage (default: 600V)

2. **RCVoltageSupply**: Models a DC voltage supply with RC filter characteristics
   - Includes resistance and capacitance parameters
   - Models voltage sag under load
   - Parameters: `R` (resistance), `C` (capacitance)

3. **AC1PhaseSupply**: Models a single-phase AC voltage supply
   - Produces sinusoidal voltage
   - Parameters: `frequency` (default: 50Hz), optional `phase`

4. **AC3PhaseSupply**: Models a three-phase AC voltage supply
   - Produces three-phase sinusoidal voltages with 120° phase shifts
   - Parameters: `frequency` (default: 50Hz), optional `phase`

Each voltage supply type is configured with parameters like nominal voltage (`u_nominal`), and specific parameters for its behavior.

Sources: tests/test_physical_systems/test_voltage_supplies.py

### Power Electronic Converters

Power electronic converters transform the supply voltage into controlled voltages for the motor, based on the control inputs (actions). GEM offers a range of converters with different levels of fidelity.

```mermaid
classDiagram
    class PowerElectronicConverter {
        +action_space
        +voltages
        +currents
        +reset()
        +set_action()
        +convert()
        +i_sup()
    }
    
    PowerElectronicConverter <|-- ContDynamicallyAveragedConverter
    PowerElectronicConverter <|-- FiniteConverter
    
    ContDynamicallyAveragedConverter <|-- ContOneQuadrantConverter
    ContDynamicallyAveragedConverter <|-- ContTwoQuadrantConverter
    ContDynamicallyAveragedConverter <|-- ContFourQuadrantConverter
    ContDynamicallyAveragedConverter <|-- ContB6BridgeConverter
    
    FiniteConverter <|-- FiniteOneQuadrantConverter
    FiniteConverter <|-- FiniteTwoQuadrantConverter
    FiniteConverter <|-- FiniteFourQuadrantConverter
    FiniteConverter <|-- FiniteB6BridgeConverter
    
    class ContDynamicallyAveragedConverter {
        +_interlock()
        +_convert()
    }
    
    class FiniteConverter {
        +_switching_state
        +_switching_pattern
        +_set_switching_pattern()
    }
```

Sources: tests/test_physical_systems/test_converters.py

Converters are broadly categorized into two types:

1. **Continuous Converters**: Use averaged models without switching behavior
   - Faster simulation, less accurate for switching effects
   - Include:
     - **Cont1QC (One Quadrant)**: Allows only positive voltage and current
     - **Cont2QC (Two Quadrant)**: Allows positive/negative voltage or current
     - **Cont4QC (Four Quadrant)**: Allows both positive/negative voltage and current
     - **ContB6C (Six-Pulse Bridge)**: Three-phase bridge converter for AC motors

2. **Finite Converters**: Model the discrete switching states
   - More accurate for switching effects, slower simulation
   - Include:
     - **Finite1QC**: Discrete one quadrant converter
     - **Finite2QC**: Discrete two quadrant converter
     - **Finite4QC**: Discrete four quadrant converter
     - **FiniteB6C**: Discrete three-phase bridge converter

Multi-converters combine multiple converters to control motors with separate circuits (e.g., separately excited DC motors):
- **FiniteMultiConverter**: Combines multiple finite converters
- **ContMultiConverter**: Combines multiple continuous converters

Key parameters for converters include:
- `tau`: Sampling time
- `interlocking_time`: Time delay between switching states to prevent short circuits

Sources: tests/test_physical_systems/test_converters.py

### Electric Motors

Electric motors convert electrical energy to mechanical energy. GEM supports a wide range of motor types with different characteristics and control requirements.

```mermaid
classDiagram
    class ElectricMotor {
        +electrical_ode()
        +mechanical_ode()
        +reset()
        +initialize()
    }
    
    ElectricMotor <|-- DcMotor
    ElectricMotor <|-- AcMotor
    
    DcMotor <|-- DcSeriesMotor
    DcMotor <|-- DcShuntMotor
    DcMotor <|-- DcPermExMotor
    DcMotor <|-- DcExtExMotor
    
    AcMotor <|-- SynchronousMotor
    AcMotor <|-- InductionMotor
    
    SynchronousMotor <|-- PermanentMagnetSynchronousMotor
    SynchronousMotor <|-- ExternallyExcitedSynchronousMotor
    SynchronousMotor <|-- SynchronousReluctanceMotor
    
    InductionMotor <|-- SquirrelCageInductionMotor
    InductionMotor <|-- DoublyFedInductionMotor
    
    class DcMotor {
        +motor_parameter
    }
    
    class AcMotor {
        +motor_parameter
        +abc_to_dq_transformation()
        +dq_to_abc_transformation()
    }
```

Sources: tests/conf.py

Motor types are organized into two main categories:

1. **DC Motors**:
   - **Series DC**: Field and armature circuits are in series
   - **Shunt DC**: Field and armature circuits are in parallel
   - **Permanently Excited DC**: Fixed field from permanent magnets
   - **Externally Excited DC**: Separate control of field and armature currents

2. **AC Motors**:
   - **Synchronous Motors**:
     - **PMSM** (Permanent Magnet Synchronous Motor)
     - **EESM** (Externally Excited Synchronous Motor)
     - **SynRM** (Synchronous Reluctance Motor)
   - **Induction Motors**:
     - **SCIM** (Squirrel Cage Induction Motor)
     - **DFIM** (Doubly Fed Induction Motor)

Each motor type is configured with parameters describing its electrical and mechanical characteristics:

| Parameter Category | Description | Example Parameters |
|--------------------|-------------|---------------------|
| Motor Parameters | Physical constants of the motor | resistance (`r_a`, `r_e`), inductance (`l_a`, `l_e`), inertia (`j_rotor`) |
| Limit Values | Maximum allowed values for states | `omega` (angular velocity), `torque`, `i` (current), `u` (voltage) |
| Nominal Values | Rated operating values | Nominal speed, torque, current, voltage |

Sources: tests/conf.py

### Mechanical Loads

Mechanical loads model the resistive forces acting on the motor shaft. They determine how the motor's speed changes in response to the generated torque.

```mermaid
graph TD
    subgraph "MechanicalLoad"
        Load["Base Load"] --> PSL["Polynomial Static Load"]
        Load --> CSL["Constant Speed Load"]
        Load --> ESL["External Speed Load"]
    end
    
    TM["Torque from Motor"] --> Load
    Load --> OMD["dΩ/dt (Angular Acceleration)"]
```

Sources: tests/conf.py

GEM includes several types of mechanical loads:

1. **Polynomial Static Load**: Models load torque as a polynomial function of speed
   - Parameters: Coefficients `a`, `b`, `c` for polynomial terms
   - Load torque = a + b·ω + c·ω²

2. **Constant Speed Load**: Forces motor to maintain a constant speed
   - Useful for studying motor behavior at specific speeds

3. **External Speed Load**: Speed profile is provided externally
   - Allows testing motor control during predefined speed trajectories

The mechanical load parameters include the moment of inertia (`j_load`), which affects how quickly the motor can accelerate or decelerate.

Sources: tests/conf.py

### ODE Solver

The ODE (Ordinary Differential Equation) solver numerically integrates the system's differential equations to simulate its dynamic behavior over time.

```mermaid
graph TD
    subgraph "ODE Solver"
        EM["Electrical Model"] --> OS["ODE Solver"]
        MM["Mechanical Model"] --> OS
        OS --> NS["Next State"]
    end
    
    CS["Current State"] --> EM
    CS --> MM
    A["Action"] --> EM
    NS --> CS
```

Sources: tests/conf.py

The ODE solver handles:
- Electrical ODEs from the motor model
- Mechanical ODEs from the motor and load interaction
- Voltage supply dynamics (for non-ideal supplies)

The system uses these equations to compute state transitions based on the current state and applied actions (control inputs).

## Integration in GEM Architecture

The Physical System is integrated into the GEM environment, which manages the entire simulation process.

```mermaid
sequenceDiagram
    participant Env as GEM Environment
    participant PS as Physical System
    participant VS as Voltage Supply
    participant PC as Power Converter
    participant EM as Electric Motor
    participant ML as Mechanical Load
    
    Env->>PS: initialize()
    PS->>VS: initialize()
    PS->>PC: initialize()
    PS->>EM: initialize()
    PS->>ML: initialize()
    
    Env->>PS: reset()
    PS->>VS: reset()
    PS->>PC: reset()
    PS->>EM: reset()
    PS->>ML: reset()
    PS-->>Env: initial_state
    
    loop Simulation
        Env->>PS: simulate(action)
        PS->>PC: set_action(action)
        PS->>VS: get_voltage()
        VS-->>PS: supply_voltage
        PS->>PC: convert(i_in)
        PC-->>PS: motor_voltage
        PS->>EM: electrical_ode(voltage)
        EM-->>PS: new_currents
        PS->>EM: mechanical_ode(currents)
        EM-->>PS: new_torque
        PS->>ML: mechanical_ode(torque)
        ML-->>PS: new_omega
        PS-->>Env: next_state
    end
```

Sources: tests/test_physical_systems/test_converters.py, tests/test_physical_systems/test_voltage_supplies.py

During simulation:
1. The environment passes actions to the Physical System
2. The converter translates actions into voltage signals
3. The voltage supply provides power to the converter
4. The motor model calculates electrical and mechanical responses
5. The mechanical load determines the resulting motor speed
6. The ODE solver integrates these dynamics to compute the next state

## Customizing Physical Systems

Physical systems can be customized by selecting specific components and setting their parameters:

```python
# Example of creating a custom physical system
physical_system = PhysicalSystem(
    supply=IdealVoltageSupply(u_nominal=400.0),
    converter=Cont4QC(tau=1e-4),
    motor=DcPermExMotor(**motor_parameters),
    load=PolynomialStaticLoad(**load_parameters),
    ode_solver=ScipyOdeSolver()
)
```

Key customization options include:

1. **Selecting components**: Choose the appropriate voltage supply, converter, motor, and load models
2. **Setting parameters**: Configure component-specific parameters
3. **Defining limits**: Set operational boundaries for state variables
4. **Setting initial conditions**: Define the starting state of the system

## Conclusion

The Physical System component is the core simulation engine of GEM, responsible for accurately modeling the electromechanical behavior of electric motor drives. By combining different voltage supplies, converters, motors, loads, and numerical solvers, GEM can simulate a wide range of electric drive systems with varying levels of fidelity.

For details on how to create environments with these physical systems, see [Environment Components](#2.2).

---

# Page: Environment Components

# Environment Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [examples/gem_controllers/example.py](examples/gem_controllers/example.py)
- [examples/observers/state_observer_example.py](examples/observers/state_observer_example.py)
- [pyproject.toml](pyproject.toml)
- [src/gym_electric_motor/observers/__init__.py](src/gym_electric_motor/observers/__init__.py)
- [src/gym_electric_motor/observers/observer.py](src/gym_electric_motor/observers/observer.py)
- [tests/test_reference_generators/test_reference_generators.py](tests/test_reference_generators/test_reference_generators.py)

</details>



This page explains the core components that make up a GEM environment. These components work together to create a comprehensive simulation environment for electric motor control. For information about the physical systems (motors, converters, loads), see [Physical Systems](#2.1).

## Overview

The GEM environment follows the Gymnasium interface pattern and consists of several interconnected components that work together to create a cohesive simulation framework. These components allow for the definition of control tasks, reference tracking, state observation, and performance evaluation.

```mermaid
graph TD
    A["GEM Environment"] --> B["Physical System"]
    A --> C["Reference Generator"]
    A --> D["Reward Function"]
    A --> E["Visualization"]
    A --> F["Constraint Monitor"]
    A --> G["State Observer"]
    
    B --> B1["Electric Motor"]
    B --> B2["Power Converter"]
    B --> B3["Mechanical Load"]
    B --> B4["Voltage Supply"]
    
    C --> C1["ConstReferenceGenerator"]
    C --> C2["SinusoidalReferenceGenerator"]
    C --> C3["StepReferenceGenerator"]
    C --> C4["Other Reference Generators..."]
    
    G --> G1["State Access"]
    G --> G2["Error Checking"]
```

Sources: [CHANGELOG.md:18-26](), [examples/observers/state_observer_example.py:1-15]()

## Reference Generators

Reference generators are responsible for creating the desired state trajectories (references) that controllers aim to follow. In motor control, these references might be desired speeds, torques, or currents depending on the control mode.

### Reference Generator Architecture

All reference generators inherit from the base `ReferenceGenerator` class, which defines the common interface:

```mermaid
classDiagram
    class ReferenceGenerator {
        +set_modules(physical_system)
        +reset(initial_state, initial_reference)
        +get_reference(state, **kwargs)
        +get_reference_observation(state, **kwargs)
    }
    
    ReferenceGenerator <|-- ConstReferenceGenerator
    ReferenceGenerator <|-- SubepisodedReferenceGenerator
    ReferenceGenerator <|-- MultipleReferenceGenerator
    ReferenceGenerator <|-- ZeroReferenceGenerator
    
    SubepisodedReferenceGenerator <|-- SinusoidalReferenceGenerator
    SubepisodedReferenceGenerator <|-- StepReferenceGenerator
    SubepisodedReferenceGenerator <|-- TriangularReferenceGenerator
    SubepisodedReferenceGenerator <|-- SawtoothReferenceGenerator
    SubepisodedReferenceGenerator <|-- WienerProcessReferenceGenerator
    
    ReferenceGenerator <|-- SwitchedReferenceGenerator
```

Sources: [tests/test_reference_generators/test_reference_generators.py:13-40]()

The key methods of a reference generator include:

- `set_modules(physical_system)`: Initializes the reference generator with the physical system
- `reset(initial_state, initial_reference)`: Resets the reference generator to an initial state
- `get_reference(state, **kwargs)`: Returns the current reference value for a state
- `get_reference_observation(state, **kwargs)`: Returns the reference observation (may include more information)

### Types of Reference Generators

GEM provides several reference generators for different control scenarios:

#### SubepisodedReferenceGenerator

The `SubepisodedReferenceGenerator` serves as a base class for generators that operate in episodes of fixed length:

```mermaid
graph TD
    subgraph "SubepisodedReferenceGenerator"
        A["Episode Management"] --> B["Current Episode Length"]
        A --> C["Episode Length Range"]
        A --> D["Reference Reset"]
        A --> E["Episode Step Counter"]
    end
```

Sources: [tests/test_reference_generators/test_reference_generators.py:629-682]()

The subepisoded reference generators include:

1. **SinusoidalReferenceGenerator**: Generates sinusoidal waveforms
2. **StepReferenceGenerator**: Generates step changes in reference values
3. **TriangularReferenceGenerator**: Produces triangular waveforms
4. **SawtoothReferenceGenerator**: Creates sawtooth waveforms
5. **WienerProcessReferenceGenerator**: Generates random walk references

#### SwitchedReferenceGenerator

The `SwitchedReferenceGenerator` alternates between different reference generators during simulation, enabling complex reference patterns:

```mermaid
graph LR
    A["SwitchedReferenceGenerator"] --> B["Sub-Generator 1"]
    A --> C["Sub-Generator 2"]
    A --> D["Sub-Generator n"]
    E["Probability Distribution"] --> A
    F["Episode Length"] --> A
```

Sources: [tests/test_reference_generators/test_reference_generators.py:48-102]()

#### Other Reference Generators

- **ConstReferenceGenerator**: Provides a fixed reference value throughout the simulation
- **MultipleReferenceGenerator**: Generates references for multiple states simultaneously
- **ZeroReferenceGenerator**: Provides zero reference values, useful for initialization

### Example: Using Reference Generators

Reference generators are specified when creating an environment:

```python
import gym_electric_motor as gem
from gym_electric_motor.reference_generators import SinusoidalReferenceGenerator

ref_generator = SinusoidalReferenceGenerator(
    amplitude_range=(1, 1),
    frequency_range=(5, 5),
    offset_range=(0, 0),
    episode_lengths=(10001, 10001)
)

env = gem.make(
    'Cont-SC-PermExDc-v0',
    reference_generator=ref_generator
)
```

Sources: [examples/observers/state_observer_example.py:43-56]()

## State Observers

The State Observer pattern in GEM provides a structured way to access and monitor the internal states of the environment with built-in error checking.

### Observer Pattern Implementation

```mermaid
classDiagram
    class Observer {
        +env: ElectricMotorEnvironment
        +observe(*args, **kwargs): any
        +pull(*args, **kwargs): any
        +push(result)
    }
    
    class StateObserver {
        +state_names: list
        +fuse_state_and_next_reference()
        +pull(state: str): any
        +push(value)
    }
    
    Observer <|-- StateObserver
```

Sources: [src/gym_electric_motor/observers/observer.py:1-56](), [src/gym_electric_motor/observers/__init__.py:1-2]()

The `Observer` class is an abstract base class that defines:
- `observe()`: Main method that calls `pull()` to retrieve data and `push()` to process it
- `pull()`: Abstract method for retrieving data from the environment
- `push()`: Abstract method for processing or storing retrieved data

### StateObserver

The `StateObserver` class extends the `Observer` base class to provide access to the environment's states:

1. It automatically fuses state and reference values for a unified interface
2. It performs error checking to ensure the requested state exists and has a valid value
3. It provides a clean API to access specific states by name

Key implementation details:
- On initialization, it fuses the state names from the environment with reference names
- The `pull()` method validates the requested state and returns its value with error checking
- The method detects if a state value is `None` or if the state doesn't exist

Sources: [src/gym_electric_motor/observers/observer.py:26-56]()

### Example: Using State Observers

```python
import gym_electric_motor as gem
from gym_electric_motor.observers import StateObserver

# Create environment
env = gem.make('Cont-SC-PermExDc-v0')

# Create state observer
state_observer = StateObserver(env)

# Reset environment
(state, reference), _ = env.reset()

# Simulation loop
for i in range(100):
    # Get action (from controller or random)
    action = env.action_space.sample()
    
    # Step environment
    (state, reference), reward, terminated, truncated, _ = env.step(action)
    
    # Access specific state with error checking
    torque = state_observer.observe("torque")
    print(f"Torque: {torque}")
```

Sources: [examples/observers/state_observer_example.py:74-83]()

## Environment Execution Flow

The components described above work together during the execution of a GEM environment:

```mermaid
sequenceDiagram
    participant Agent
    participant Env as "GEM Environment"
    participant PS as "Physical System"
    participant RG as "Reference Generator"
    participant SO as "State Observer"
    
    Note over Agent,SO: Initialization Phase
    Agent->>Env: gem.make(env_id)
    Env->>PS: initialize
    Env->>RG: initialize
    Agent->>SO: StateObserver(env)
    
    Note over Agent,SO: Reset Phase
    Agent->>Env: reset()
    Env->>PS: reset()
    PS-->>Env: initial_state
    Env->>RG: reset(initial_state)
    RG-->>Env: reference
    Env-->>Agent: observation=(state, reference)
    
    Note over Agent,SO: Simulation Loop
    loop For each step
        Agent->>Env: step(action)
        Env->>PS: simulate(action)
        PS-->>Env: next_state
        Env->>RG: get_reference(next_state)
        RG-->>Env: reference
        Env-->>Agent: (next_state, reference), reward, terminated, truncated, info
        Agent->>SO: observe("state_name")
        SO->>Env: retrieve state value
        SO-->>Agent: state value
    end
```

Sources: [examples/observers/state_observer_example.py:76-84](), [examples/gem_controllers/example.py:19-37]()

This execution flow implements the standard Gymnasium interface, making GEM compatible with reinforcement learning algorithms and classical control approaches. The state observer can be used at any point in the loop to access specific state values with error checking.

## Integration with Controllers

The environment components, particularly the reference generators and state observers, are designed to integrate seamlessly with controllers:

```mermaid
graph LR
    A["Environment"] --> B["Physical System"]
    A --> C["Reference Generator"]
    
    D["Controller"] --> E["Action"]
    E --> A
    
    A --> F["State"]
    F --> D
    
    C --> G["Reference"]
    G --> D
    
    H["State Observer"] --> I["Specific State Values"]
    A --> H
    I --> D
```

Sources: [examples/observers/state_observer_example.py:67-90](), [examples/gem_controllers/example.py:26-37]()

Controllers receive the current state and reference values from the environment and compute actions that are then fed back to the environment. The state observer can be used by the controller to access specific state values with error checking, which is particularly useful for complex control algorithms.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/integration_tests/test_integration.py](tests/integration_tests/test_integration.py)
- [tests/test_core.py](tests/test_core.py)
- [tests/test_environments/test_environments.py](tests/test_environments/test_environments.py)
- [tests/test_physical_systems/test_physical_systems.py](tests/test_physical_systems/test_physical_systems.py)
- [tests/testing_utils.py](tests/testing_utils.py)

</details>



This page describes the testing infrastructure used within the gym-electric-motor (GEM) library. The testing framework provides utilities, mock components, and standardized approaches for testing the various components of the system. This document focuses on the testing machinery itself rather than the implemented tests; for information about developing and contributing to GEM, see [Development and Contributing](#5.2).

## Overview of the Testing Framework

The GEM testing framework consists of several key components:

1. **Testing Utilities** - Mock classes that implement the same interfaces as production components
2. **Unit Tests** - Tests for individual components like environments, physical systems, and core modules
3. **Integration Tests** - Tests that verify the interaction between multiple components
4. **Test Configuration** - Common configuration used throughout the tests

```mermaid
graph TD
    subgraph "GEM Testing Framework"
        A["Testing Utilities<br>(tests/testing_utils.py)"] --> B["Unit Tests"]
        A --> C["Integration Tests"]
        D["Test Configuration<br>(tests/conf.py)"] --> A
        D --> B
        D --> C
        
        B --> B1["Core Tests<br>(tests/test_core.py)"]
        B --> B2["Environment Tests<br>(tests/test_environments/*.py)"]
        B --> B3["Physical System Tests<br>(tests/test_physical_systems/*.py)"]
        
        C --> C1["Environment Simulation Test<br>(tests/integration_tests/test_integration.py)"]
    end
```

Sources: [tests/testing_utils.py:1-691](), [tests/test_core.py:1-470](), [tests/test_environments/test_environments.py:1-36](), [tests/test_physical_systems/test_physical_systems.py:1-186](), [tests/integration_tests/test_integration.py:1-108]()

## Mock Components

The testing framework provides mock implementations of all major components in the GEM system. These mock objects are defined in `testing_utils.py` and are used throughout the test suite to isolate components under test from their dependencies.

```mermaid
graph TD
    subgraph "Mock Components (testing_utils.py)"
        MPS["DummyPhysicalSystem"]
        MRG["DummyReferenceGenerator"]
        MRF["DummyRewardFunction"]
        MVS["DummyVoltageSupply"]
        MCV["DummyConverter"]
        MEM["DummyElectricMotor"]
        MML["DummyLoad"]
        MOD["DummyOdeSolver"]
        MVZ["DummyVisualization"]
        MCM["DummyConstraintMonitor"]
        MCN["DummyConstraint"]
        MEC["DummyElectricMotorEnvironment"]
        MCB["DummyCallback"]
        MRD["DummyRandom"]
        
        MEC --> MPS
        MEC --> MRG
        MEC --> MRF
        
        MCM --> MCN
        
        MPS -.-> MEM
        MPS -.-> MCV
        MPS -.-> MML
        MPS -.-> MVS
        MPS -.-> MOD
    end
```

Sources: [tests/testing_utils.py:26-691]()

### Core Mock Components

The core mock components include:

1. **DummyPhysicalSystem** - A simplified physical system that returns predefined values for state simulation.
   ```python
   class DummyPhysicalSystem(PhysicalSystem):
       # Simplified implementation with controllable behavior
   ```

2. **DummyReferenceGenerator** - Generates reference values for the controller to track.
   ```python
   class DummyReferenceGenerator(ReferenceGenerator):
       # Returns predefined reference values
   ```

3. **DummyRewardFunction** - Returns fixed rewards based on state values.
   ```python
   class DummyRewardFunction(RewardFunction):
       # Returns predetermined rewards
   ```

4. **DummyElectricMotorEnvironment** - A test environment that exposes callback mechanisms.
   ```python
   class DummyElectricMotorEnvironment(ElectricMotorEnvironment):
       # Simplified environment with exposed callback mechanisms
   ```

Each mock component implements the same interface as its production counterpart but with simplified, deterministic behavior to facilitate testing.

Sources: [tests/testing_utils.py:26-158](), [tests/testing_utils.py:645-667]()

### Physical System Mock Components

The physical system mock components include:

1. **DummyVoltageSupply** - A simplified voltage supply that returns a fixed nominal voltage.
   ```python
   class DummyVoltageSupply(VoltageSupply):
       # Returns a fixed nominal voltage
   ```

2. **DummyConverter** - A power electronic converter with controllable behavior.
   ```python
   class DummyConverter(PowerElectronicConverter):
       # Simulates converter action with counters for testing
   ```

3. **DummyElectricMotor** - A motor model with simplified electrical and mechanical behavior.
   ```python
   class DummyElectricMotor(ElectricMotor):
       # Simplified motor model for testing
   ```

4. **DummyLoad** - A mechanical load with controllable mechanical state dynamics.
   ```python
   class DummyLoad(MechanicalLoad):
       # Simplified mechanical load for testing
   ```

5. **DummyOdeSolver** - A simplified ODE solver for testing.
   ```python
   class DummyOdeSolver(OdeSolver):
       # Simplified ODE solver with deterministic behavior
   ```

These mock components allow for testing physical system interactions without the complexity of real-world dynamics.

Sources: [tests/testing_utils.py:186-431](), [tests/testing_utils.py:433-446]()

### Supporting Mock Components

Additional mock components include:

1. **DummyConstraint** and **DummyConstraintMonitor** - For testing constraint checking.
   ```python
   class DummyConstraint(Constraint):
       # Returns a predetermined violation degree
   
   class DummyConstraintMonitor(ConstraintMonitor):
       # Contains multiple DummyConstraints for testing
   ```

2. **DummyCallback** - For testing callback mechanisms in environments.
   ```python
   class DummyCallback(Callback):
       # Counts callback invocations
   ```

3. **DummyRandom** - For deterministic "random" number generation in tests.
   ```python
   class DummyRandom:
       # Returns predetermined values for random calls
   ```

These supporting components facilitate testing of more complex behaviors and interactions within the GEM system.

Sources: [tests/testing_utils.py:449-467](), [tests/testing_utils.py:669-691](), [tests/testing_utils.py:530-642]()

## Unit Testing Structure

The unit tests in GEM verify the behavior of individual components. The test structure follows a hierarchy that mirrors the system architecture, with tests for core components, environments, and physical systems.

```mermaid
graph LR
    subgraph "Unit Tests"
        C["Core Tests<br>(test_core.py)"] --> C1["TestElectricMotorEnvironment"]
        C --> C2["TestReferenceGenerator"]
        C --> C3["TestPhysicalSystem"]
        C --> C4["TestConstraintMonitor"]
        
        E["Environment Tests<br>(test_environments.py)"] --> E1["Test Environment Creation"]
        E --> E2["Test Reference States"]
        E --> E3["Test Tau Values"]
        
        P["Physical System Tests<br>(test_physical_systems.py)"] --> P1["TestSCMLSystem"]
    end
```

Sources: [tests/test_core.py:27-470](), [tests/test_environments/test_environments.py:1-36](), [tests/test_physical_systems/test_physical_systems.py:21-186]()

### Core Tests

The core tests verify the behavior of central components like `ElectricMotorEnvironment`, `ReferenceGenerator`, `PhysicalSystem`, and `ConstraintMonitor`. These tests focus on:

1. **Initialization** - Verifying components are properly initialized
2. **Reset Behavior** - Testing the reset functionality of components
3. **Step Behavior** - Verifying the step function behaves correctly
4. **Component Interaction** - Testing how components interact with each other

Key test classes include:

- **TestElectricMotorEnvironment** - Tests for the core environment class
- **TestReferenceGenerator** - Tests for the reference generator functionality
- **TestPhysicalSystem** - Tests for the physical system base class
- **TestConstraintMonitor** - Tests for the constraint monitoring system

Sources: [tests/test_core.py:27-268](), [tests/test_core.py:281-322](), [tests/test_core.py:324-336](), [tests/test_core.py:338-466]()

### Environment Tests

The environment tests verify that the pre-built environments in GEM are properly configured. These tests check:

1. **Timing Parameters** - Verifying that environments have the correct sampling time
2. **Reference States** - Testing that environments track the correct state variables
3. **Environment Creation** - Verifying that environments can be created from their ids

The tests use parameterization to check all combinations of:
- Motor types (DC and AC motors)
- Control tasks (Torque Control, Speed Control, Current Control)
- Action types (Continuous, Finite)
- Versions

Sources: [tests/test_environments/test_environments.py:1-36]()

### Physical System Tests

The physical system tests verify the behavior of the physical system components, including:

1. **SCMLSystem Tests** - Testing the Supply-Converter-Motor-Load system
2. **Reset Behavior** - Verifying proper reset of all components
3. **Simulation Behavior** - Testing the simulation dynamics
4. **System Equations and Jacobians** - Verifying the mathematical models

These tests ensure that the physical models behave as expected and that components interact correctly within the physical system.

Sources: [tests/test_physical_systems/test_physical_systems.py:21-186]()

## Integration Testing Approach

Integration tests in GEM verify that the components work together correctly as a system. The main integration test simulates a complete environment and compares the results with reference data.

```mermaid
sequenceDiagram
    participant TestFunction as "test_simulate_env()"
    participant Environment as "gem.make(env_id)"
    participant Controller as "Controller.make(env)"
    participant RefData as "Reference Data (ref_data.npz)"
    
    TestFunction->>Environment: Create with fixed seed (1337)
    TestFunction->>Controller: Create for environment
    TestFunction->>Environment: Reset(seed=1337)
    
    loop 2000 steps
        TestFunction->>Controller: control(state, reference)
        Controller-->>TestFunction: action
        TestFunction->>Environment: step(action)
        Environment-->>TestFunction: state, reference, reward, terminated, truncated
        TestFunction->>TestFunction: Save test data
        
        alt If terminated
            TestFunction->>Environment: reset()
            TestFunction->>Controller: reset()
        end
    end
    
    TestFunction->>TestFunction: Save test data to NPZ file
    TestFunction->>RefData: Compare test data with reference data
    RefData-->>TestFunction: Verify match
    
    Note over TestFunction, RefData: Anti-test with different seed (1234) to ensure it fails
```

Sources: [tests/integration_tests/test_integration.py:18-108]()

### Integration Test Flow

The integration test follows these steps:

1. **Environment Setup**
   - Create a specific environment (`Cont-SC-PermExDc-v0`)
   - Configure a reference generator with fixed parameters
   - Initialize a controller for the environment

2. **Simulation**
   - Reset the environment with a fixed seed
   - Run the environment for 2000 steps
   - Collect state, reference, reward, and termination data

3. **Verification**
   - Save the simulation data to a file
   - Compare with reference data to verify consistency
   - Run an "anti-test" with a different seed to ensure the test catches changes

4. **Cleanup**
   - Remove the test data file

This approach ensures that changes to the system do not unintentionally alter the behavior of the environments.

Sources: [tests/integration_tests/test_integration.py:18-108]()

## Test Utilities Usage

The testing utilities in GEM are designed to be reused across different tests. Here's how they are typically used:

### Using Mock Components in Tests

```python
# Example of using mock components in a test
def test_environment():
    # Create mock components
    ps = DummyPhysicalSystem()
    rg = DummyReferenceGenerator()
    rf = DummyRewardFunction()
    
    # Create environment with mock components
    env = ElectricMotorEnvironment(ps, rg, rf)
    
    # Test environment behavior
    (state, ref), _ = env.reset()
    assert ps.state is not None
    assert rg.get_reference_state is not None
    
    # Test step behavior
    (next_state, next_ref), reward, done, truncated, _ = env.step(0)
    assert ps.action == 0
```

### Testing Component Interactions

```python
# Example of testing component interactions
def test_reward_function_interaction():
    ps = DummyPhysicalSystem()
    rg = DummyReferenceGenerator()
    rf = DummyRewardFunction()
    
    # Connect components
    rf.set_modules(ps, rg)
    
    # Test interaction
    state = ps.reset()
    reference = rg.reset(state)[0]
    reward = rf.reward(state, reference)
    
    # Verify behavior
    assert rf.last_state is state
    assert rf.last_reference is reference
```

Sources: [tests/test_core.py:32-217](), [tests/test_core.py:219-254]()

## Extending the Testing Framework

When adding new components to GEM, it's important to extend the testing framework to cover these components. Here are the key steps:

1. **Create Mock Implementations**
   - Add new mock classes to `testing_utils.py`
   - Implement the same interface as the real component
   - Add counters and state tracking for verification

2. **Add Unit Tests**
   - Create test classes for new components
   - Test initialization, reset, and core functionality
   - Use parameterization for testing different configurations

3. **Update Integration Tests**
   - If the new component affects system behavior, update the reference data
   - Add specific integration tests for new component interactions

4. **Follow Test Patterns**
   - Use fixtures for common test setup
   - Use parameterization for testing multiple configurations
   - Use monkeypatching for testing complex interactions

Sources: [tests/testing_utils.py:26-691](), [tests/test_core.py:27-470]()

## Summary

The GEM testing framework provides a comprehensive approach to testing electric motor control environments. It includes mock components for isolating units under test, unit tests for individual components, and integration tests for verifying system behavior.

The framework is designed to be extensible, allowing new components to be easily incorporated into the testing infrastructure. By following the established patterns and utilizing the mock components, developers can ensure that new additions to GEM maintain the quality and reliability of the system.

This testing approach helps ensure that GEM provides a consistent and accurate simulation environment for electric motor control research and development.

Sources: [tests/testing_utils.py:1-691](), [tests/test_core.py:1-470](), [tests/test_environments/test_environments.py:1-36](), [tests/test_physical_systems/test_physical_systems.py:1-186](), [tests/integration_tests/test_integration.py:1-108]()

---

# Page: Controllers

# Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/classic_controllers/classic_controllers.py](examples/classic_controllers/classic_controllers.py)
- [examples/classic_controllers/classic_controllers_dc_motor_example.py](examples/classic_controllers/classic_controllers_dc_motor_example.py)
- [examples/classic_controllers/classic_controllers_ind_motor_example.py](examples/classic_controllers/classic_controllers_ind_motor_example.py)
- [examples/classic_controllers/classic_controllers_synch_motor_example.py](examples/classic_controllers/classic_controllers_synch_motor_example.py)
- [examples/classic_controllers/controllers/cascaded_controller.py](examples/classic_controllers/controllers/cascaded_controller.py)
- [examples/classic_controllers/controllers/cascaded_foc_controller.py](examples/classic_controllers/controllers/cascaded_foc_controller.py)
- [examples/classic_controllers/controllers/continuous_action_controller.py](examples/classic_controllers/controllers/continuous_action_controller.py)
- [examples/classic_controllers/controllers/dicrete_action_controller.py](examples/classic_controllers/controllers/dicrete_action_controller.py)
- [examples/classic_controllers/controllers/foc_controller.py](examples/classic_controllers/controllers/foc_controller.py)
- [examples/classic_controllers/controllers/induction_motor_cascaded_foc.py](examples/classic_controllers/controllers/induction_motor_cascaded_foc.py)
- [examples/classic_controllers/controllers/induction_motor_foc.py](examples/classic_controllers/controllers/induction_motor_foc.py)
- [examples/classic_controllers/controllers/induction_motor_torque_to_current_conversion.py](examples/classic_controllers/controllers/induction_motor_torque_to_current_conversion.py)
- [examples/classic_controllers/controllers/plot_external_data.py](examples/classic_controllers/controllers/plot_external_data.py)
- [examples/classic_controllers/custom_classic_controllers_dc_motor_example.py](examples/classic_controllers/custom_classic_controllers_dc_motor_example.py)
- [examples/classic_controllers/custom_classic_controllers_ind_motor_example.py](examples/classic_controllers/custom_classic_controllers_ind_motor_example.py)
- [examples/classic_controllers/custom_classic_controllers_synch_motor_example.py](examples/classic_controllers/custom_classic_controllers_synch_motor_example.py)
- [src/gym_electric_motor/envs/motors.py](src/gym_electric_motor/envs/motors.py)

</details>



This page provides an overview of the controllers available in the gym-electric-motor (GEM) framework. Controllers are a key component that implement control algorithms for electric motors, allowing users to regulate motor states such as current, torque, or speed to follow specified reference values. 

For information about the physical systems being controlled, including motors, converters, and loads, see [Physical Systems](#2.1). For information about environment components such as reference generators and observers, see [Environment Components](#2.2).

## Controller Overview and Architecture

Controllers in GEM serve as the bridge between the environment (which simulates the motor behavior) and the agent or user who wants to control the motor. Controllers take the current motor state and reference values as inputs and produce control actions that drive the motor toward the desired behavior.

```mermaid
graph LR
    subgraph "Controller Integration"
        Agent["Agent/User"] --> Controller["Controller"]
        Controller -- "reads" --> State["Motor State"]
        Controller -- "reads" --> Reference["Reference Values"]
        Controller -- "outputs" --> Action["Control Actions"]
        
        State --> Controller
        Reference --> Controller
        Controller --> Environment["GEM Environment"]
        Environment --> PhysicalSystem["Physical System"]
        PhysicalSystem --> State
        Environment --> Reference
        Environment -- "executes" --> Action
    end
```

The controller system in GEM is designed to be modular and adaptable to different motor types and control tasks. The `Controller` class provides a unified interface for creating and using controllers, with specialized implementations for various motor types and control strategies.

Sources:
- [examples/classic_controllers/classic_controllers.py:37-94]()
- [examples/classic_controllers/classic_controllers_dc_motor_example.py:58-59]()

## Controller Types and Hierarchy

GEM includes a variety of controller types organized in a hierarchy that reflects their functionality and application:

```mermaid
graph TD
    subgraph "Controller Type Hierarchy"
        Controller["Controller"] --> CC["Continuous Controllers"]
        Controller --> DC["Discrete Controllers"]
        Controller --> CascadedC["Cascaded Controllers"]
        Controller --> FOC["Field-Oriented Controllers"]
        
        CC --> PIC["PI Controller"]
        CC --> PIDC["PID Controller"]
        
        DC --> OnOff["On/Off Controller"]
        DC --> ThreePoint["Three-Point Controller"]
        
        FOC --> BasicFOC["Basic FOC"]
        FOC --> CascadedFOC["Cascaded FOC"]
        FOC --> IMFOC["Induction Motor FOC"]
        FOC --> IMCFOC["Induction Motor Cascaded FOC"]
    end
```

### Classical Controllers

**Continuous and Discrete Action Controllers**: These implement basic control algorithms:
- `PIController`: Proportional-Integral control for continuous systems
- `PIDController`: Proportional-Integral-Derivative control for continuous systems
- `OnOffController`: Binary control for discrete systems
- `ThreePointController`: Three-state control (positive, zero, negative) for discrete systems

**Cascaded Controllers**: Implement multi-loop control structures where the output of one controller serves as the reference for another:

```mermaid
graph TD
    subgraph "Cascaded Speed Control Example"
        SpeedRef["Speed Reference"] --> SpeedController["Speed Controller"]
        SpeedController --> TorqueRef["Torque Reference"]
        TorqueRef --> TorqueController["Torque Controller"]
        TorqueController --> CurrentRef["Current Reference"]
        CurrentRef --> CurrentController["Current Controller"]
        CurrentController --> VoltageOut["Voltage Output"]
    end
```

The `CascadedController` class provides:
- Support for multi-stage control hierarchies
- Different controller types at each stage
- Automatic reference generation between stages

### Field-Oriented Controllers

Field-Oriented Control (FOC) is an advanced technique for controlling AC motors by transforming three-phase quantities into a rotating reference frame:

```mermaid
graph LR
    subgraph "Field-Oriented Control Structure"
        RefValues["Reference Values"] --> TC["Torque Controller"]
        TC --> CurrentRefs["dq Current References"]
        CurrentRefs --> CurrentCtrl["dq Current Controllers"]
        CurrentCtrl --> VoltageRef["dq Voltage References"]
        VoltageRef --> Transform["dq to abc Transformation"]
        Transform --> ActionOut["abc Voltage Actions"]
        
        MotorState["Motor State"] --> FluxCalc["Flux/Angle Calculation"]
        FluxCalc --> FluxAngle["Flux Angle"]
        FluxAngle --> Transform
    end
```

GEM implements several FOC variants:
- `FieldOrientedController`: Basic FOC for synchronous motors
- `CascadedFieldOrientedController`: FOC with outer speed/torque control loops
- `InductionMotorFieldOrientedController`: FOC with rotor flux observer for induction motors
- `InductionMotorCascadedFieldOrientedController`: Cascaded FOC for induction motors

Sources:
- [examples/classic_controllers/classic_controllers.py:57-78]()
- [examples/classic_controllers/controllers/cascaded_controller.py:10-242]()
- [examples/classic_controllers/controllers/foc_controller.py:7-200]()
- [examples/classic_controllers/controllers/cascaded_foc_controller.py:8-314]()
- [examples/classic_controllers/controllers/induction_motor_foc.py:7-173]()
- [examples/classic_controllers/controllers/induction_motor_cascaded_foc.py:11-279]()

## Controller Design and Automatic Tuning

GEM provides sophisticated capabilities for automatic controller design and tuning, simplifying the process of creating effective controllers for different motors and tasks.

### Automated Controller Design

The `automated_controller_design` method automatically selects appropriate controller types and structures based on:
- Motor type (DC, synchronous, induction)
- Control task (current, torque, speed)
- Action space type (continuous, discrete)

```mermaid
graph TD
    subgraph "Automated Controller Design"
        Start["Start"] --> CheckMotor["Check Motor Type"]
        CheckMotor --> |"DC Motor"| CheckDCTask["Check Control Task"]
        CheckMotor --> |"Synchronous Motor"| CheckSyncTask["Check Control Task"]
        CheckMotor --> |"Induction Motor"| CheckIndTask["Check Control Task"]
        
        CheckDCTask --> |"Current"| CheckDCAction["Check Action Type"]
        CheckDCTask --> |"Torque/Speed"| SetupCascadedDC["Setup Cascaded Controller"]
        
        CheckDCAction --> |"Continuous"| SetupPI["Setup PI Controller"]
        CheckDCAction --> |"Discrete"| SetupTP["Setup Three-Point Controller"]
        
        CheckSyncTask --> |"Current"| SetupFOC["Setup FOC"]
        CheckSyncTask --> |"Torque"| SetupTorqueFOC["Setup Cascaded FOC"]
        CheckSyncTask --> |"Speed"| SetupSpeedFOC["Setup Speed Cascaded FOC"]
        
        CheckIndTask --> |"Current"| SetupIndFOC["Setup Induction FOC"]
        CheckIndTask --> |"Torque"| SetupIndTorqueFOC["Setup Induction Torque FOC"]
        CheckIndTask --> |"Speed"| SetupIndSpeedFOC["Setup Induction Speed FOC"]
    end
```

### Automated Gain Calculation

The `automated_gain` method calculates controller gains based on motor parameters using the Symmetric Optimum method:

- For PI controllers: proportional and integral gains
- For cascaded controllers: appropriate gains for each stage
- For FOC controllers: gains for d-axis and q-axis controllers

This method considers:
- Motor electrical and mechanical time constants
- Converter limitations
- Desired control dynamics (specified by parameter `a`)

Sources:
- [examples/classic_controllers/classic_controllers.py:186-294]()
- [examples/classic_controllers/classic_controllers.py:298-627]()

## Using Controllers

### Creating and Initializing Controllers

The main entry point for creating controllers is the `Controller.make()` method:

```python
controller = Controller.make(
    environment,                # GEM environment to control
    stages=None,                # Optional controller structure
    automated_gain=True,        # Whether to auto-tune controller
    a=4,                        # Tuning parameter for Symmetric Optimum
    # Additional controller parameters...
)
```

When `stages` is not provided, the controller structure is automatically designed based on the environment. When provided, `stages` defines the controller structure:

```python
# Example for DC motor speed control
current_controller = {"controller_type": "pi_controller", "p_gain": 0.3, "i_gain": 50}
speed_controller = {"controller_type": "pi_controller", "p_gain": 1, "i_gain": 40}
stages = [current_controller, speed_controller]

controller = Controller.make(env, stages=stages)
```

For FOC controllers with synchronous motors:

```python
# FOC for synchronous motor
current_d_controller = {"controller_type": "pi_controller", "p_gain": 1, "i_gain": 500}
current_q_controller = {"controller_type": "pi_controller", "p_gain": 3, "i_gain": 1400}
current_controller = [current_d_controller, current_q_controller]

# For speed control, add an outer loop
speed_controller = {"controller_type": "pi_controller", "p_gain": 12, "i_gain": 1300}
overlaid_controller = [speed_controller]

stages = [current_controller, overlaid_controller]
controller = Controller.make(env, stages=stages)
```

### Control Loop Implementation

To use a controller in a control loop:

```python
# Initialize environment and controller
env = gem.make(motor.env_id())
controller = Controller.make(env)

# Reset the environment
(state, reference), _ = env.reset()

# Control loop
for i in range(max_steps):
    # Calculate control action
    action = controller.control(state, reference)
    
    # Apply action and get new state
    (state, reference), reward, terminated, truncated, _ = env.step(action)
    
    # Handle episode termination
    if terminated:
        env.reset()
        controller.reset()
```

Sources:
- [examples/classic_controllers/classic_controllers.py:40-94]()
- [examples/classic_controllers/classic_controllers_dc_motor_example.py:61-68]()
- [examples/classic_controllers/custom_classic_controllers_synch_motor_example.py:111-137]()

## Controller Examples by Motor Type

### DC Motor Controllers

For DC motors, GEM provides controllers for different types and control tasks:

| Motor Type | Control Task | Controller Type | Notes |
|------------|--------------|----------------|-------|
| Permanently Excited | Current | PI or Three-Point | Basic control |
| Permanently Excited | Torque/Speed | Cascaded | Multi-stage control |
| Externally Excited | Current | Dual PI | Separate armature and field control |
| Series/Shunt | Current | PI or Three-Point | Basic control |

Example for externally excited DC motor:

```python
motor = Motor(
    MotorType.ExternallyExcitedDcMotor,
    ControlType.CurrentControl,
    ActionType.Continuous
)

# Custom controller for armature and field windings
current_a_controller = {"controller_type": "pi_controller", "p_gain": 0.3, "i_gain": 50}
current_e_controller = {"controller_type": "pi_controller", "p_gain": 5, "i_gain": 300}

stages_a = [current_a_controller]
stages_e = [current_e_controller]
stages = [stages_a, stages_e]

controller = Controller.make(env, stages=stages)
```

### Synchronous Motor Controllers

For synchronous motors (PMSM, SynRM, EESM), GEM implements Field-Oriented Control:

| Control Task | Controller Components | Notes |
|--------------|----------------------|-------|
| Current | dq-Current Controllers | Basic FOC |
| Torque | FOC + Torque to Current | Optional MTPA optimization |
| Speed | Cascaded FOC | Speed → Torque → Current |

Example for PMSM torque control:

```python
motor = Motor(
    MotorType.PermanentMagnetSynchronousMotor,
    ControlType.TorqueControl,
    ActionType.Continuous
)

# Create controller with analytical torque control
controller = Controller.make(env, torque_control="analytical")
```

### Induction Motor Controllers

For induction motors (SCIM, DFIM), GEM provides FOC with rotor flux estimation:

| Control Task | Controller Components | Notes |
|--------------|----------------------|-------|
| Current | FOC + Flux Observer | Basic vector control |
| Torque | Cascaded FOC + Flux Observer | With torque optimization |
| Speed | Multi-Cascaded FOC + Flux Observer | Speed → Torque → Current |

Example for SCIM speed control:

```python
motor = Motor(
    MotorType.SquirrelCageInductionMotor,
    ControlType.SpeedControl,
    ActionType.Continuous
)

# Custom controller with specific gains
current_controller = [
    {"controller_type": "pi_controller", "p_gain": 40, "i_gain": 15000},
    {"controller_type": "pi_controller", "p_gain": 25, "i_gain": 10000},
]
speed_controller = [
    {"controller_type": "pi_controller", "p_gain": 1, "i_gain": 100}
]
stages = [current_controller, speed_controller]

controller = Controller.make(env, stages=stages)
```

Sources:
- [examples/classic_controllers/classic_controllers_dc_motor_example.py:10-71]()
- [examples/classic_controllers/custom_classic_controllers_dc_motor_example.py:8-96]()
- [examples/classic_controllers/classic_controllers_synch_motor_example.py:8-76]()
- [examples/classic_controllers/custom_classic_controllers_synch_motor_example.py:8-149]()
- [examples/classic_controllers/classic_controllers_ind_motor_example.py:11-72]()
- [examples/classic_controllers/custom_classic_controllers_ind_motor_example.py:9-82]()

## Controller Selection Guide

The following table summarizes which controller type to use based on motor type and control task:

| Motor Type | Control Task | Recommended Controller | Auto-designed? |
|------------|--------------|------------------------|----------------|
| DC Motors | Current | PI (Continuous) or Three-Point (Discrete) | Yes |
| DC Motors | Torque/Speed | Cascaded PI | Yes |
| Synchronous Motors | Current | Field-Oriented Control | Yes |
| Synchronous Motors | Torque | Cascaded FOC | Yes |
| Synchronous Motors | Speed | Cascaded FOC with Speed Controller | Yes |
| Induction Motors | Current | FOC with Flux Observer | Yes |
| Induction Motors | Torque | Cascaded FOC with Flux Observer | Yes |
| Induction Motors | Speed | Cascaded FOC with Speed and Flux Control | Yes |

For most use cases, the `Controller.make()` method with automatic design and tuning will create an appropriate controller. For specialized requirements, custom controller stages can be specified as shown in the examples.

Sources:
- [examples/classic_controllers/classic_controllers.py:136-184]()
- [examples/classic_controllers/classic_controllers.py:186-294]()

---

# Page: Classical Controllers

# Classical Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/classic_controllers/classic_controllers.py](examples/classic_controllers/classic_controllers.py)
- [examples/classic_controllers/classic_controllers_dc_motor_example.py](examples/classic_controllers/classic_controllers_dc_motor_example.py)
- [examples/classic_controllers/classic_controllers_ind_motor_example.py](examples/classic_controllers/classic_controllers_ind_motor_example.py)
- [examples/classic_controllers/classic_controllers_synch_motor_example.py](examples/classic_controllers/classic_controllers_synch_motor_example.py)
- [examples/classic_controllers/controllers/cascaded_controller.py](examples/classic_controllers/controllers/cascaded_controller.py)
- [examples/classic_controllers/controllers/cascaded_foc_controller.py](examples/classic_controllers/controllers/cascaded_foc_controller.py)
- [examples/classic_controllers/controllers/continuous_action_controller.py](examples/classic_controllers/controllers/continuous_action_controller.py)
- [examples/classic_controllers/controllers/dicrete_action_controller.py](examples/classic_controllers/controllers/dicrete_action_controller.py)
- [examples/classic_controllers/controllers/foc_controller.py](examples/classic_controllers/controllers/foc_controller.py)
- [examples/classic_controllers/controllers/induction_motor_cascaded_foc.py](examples/classic_controllers/controllers/induction_motor_cascaded_foc.py)
- [examples/classic_controllers/controllers/induction_motor_foc.py](examples/classic_controllers/controllers/induction_motor_foc.py)
- [examples/classic_controllers/controllers/induction_motor_torque_to_current_conversion.py](examples/classic_controllers/controllers/induction_motor_torque_to_current_conversion.py)
- [examples/classic_controllers/controllers/plot_external_data.py](examples/classic_controllers/controllers/plot_external_data.py)
- [examples/classic_controllers/custom_classic_controllers_dc_motor_example.py](examples/classic_controllers/custom_classic_controllers_dc_motor_example.py)
- [examples/classic_controllers/custom_classic_controllers_ind_motor_example.py](examples/classic_controllers/custom_classic_controllers_ind_motor_example.py)
- [examples/classic_controllers/custom_classic_controllers_synch_motor_example.py](examples/classic_controllers/custom_classic_controllers_synch_motor_example.py)
- [src/gym_electric_motor/envs/motors.py](src/gym_electric_motor/envs/motors.py)

</details>



This page documents the classical control approaches available in the gym-electric-motor (GEM) framework. Classical controllers provide proven, robust control strategies for electric motor systems and serve as both practical control solutions and baselines against which to compare reinforcement learning controllers. For model predictive control approaches, see [Model Predictive Control](#3.2), and for reinforcement learning controllers, see [Reinforcement Learning Controllers](#3.3).

## Overview

The classical controllers in GEM implement established motor control techniques ranging from simple PI control to advanced field-oriented control for various motor types. These controllers are designed with an extensible architecture that supports different control tasks (current, torque, and speed control) for all motor types supported by GEM.

```mermaid
graph TD
    subgraph "Classical Controller Types"
        A["Controller"] --> B["PI/PID Controllers"]
        A --> C["On/Off Controllers"]
        A --> D["Three-Point Controllers"]
        A --> E["Cascaded Controllers"]
        A --> F["Field-Oriented Controllers (FOC)"]
        A --> G["Cascaded FOC"]
        A --> H["Induction Motor FOC"]
    end
    
    subgraph "Control Tasks"
        I["Current Control"]
        J["Torque Control"]
        K["Speed Control"]
    end
    
    subgraph "Motor Types"
        L["DC Motors"]
        M["Synchronous Motors"]
        N["Induction Motors"]
    end
    
    B --> I
    C --> I
    D --> I
    E --> J
    E --> K
    F --> I
    G --> J
    G --> K
    H --> I
    H --> J
    H --> K
    
    L --- B
    L --- C
    L --- D
    L --- E
    M --- F
    M --- G
    N --- H
```

Sources: [examples/classic_controllers/classic_controllers.py:37-93](), [examples/classic_controllers/controllers/foc_controller.py:7-15](), [examples/classic_controllers/controllers/cascaded_foc_controller.py:8-16](), [examples/classic_controllers/controllers/induction_motor_foc.py:7-13](), [examples/classic_controllers/controllers/induction_motor_cascaded_foc.py:11-18]()

## Controller Architecture

The classical controllers in GEM follow a unified architecture with a common interface but specialized implementations for different motor types and control tasks. The main entry point is the `Controller.make()` method which creates and configures appropriate controller objects.

### Controller Creation Process

```mermaid
sequenceDiagram
    participant User
    participant Controller
    participant Environment
    participant PhysicalSystem
    
    User->>Controller: "Controller.make(environment)"
    Controller->>Environment: "Get reference states"
    Controller->>Environment: "Get visualization components"
    Controller->>Controller: "find_controller_type()"
    alt Manual configuration
        Controller->>Controller: "Use provided stages"
    else Automatic configuration
        Controller->>Controller: "automated_controller_design()"
    end
    Controller->>Controller: "automated_gain()"
    Controller->>Environment: "Get motor parameters"
    Controller->>Controller: "Create controller instance"
    Controller-->>User: "Return configured controller"
    
    Note over User,PhysicalSystem: Runtime Control Loop
    
    User->>Controller: "control(state, reference)"
    Controller->>Controller: "Calculate control action"
    Controller-->>User: "Return action"
    User->>Environment: "step(action)"
    Environment-->>User: "next_state, reference, reward, etc."
```

Sources: [examples/classic_controllers/classic_controllers.py:40-93](), [examples/classic_controllers/classic_controllers_dc_motor_example.py:59-65]()

### Controller Components and Stages

GEM's classical controllers are organized in stages, with each stage representing a control loop. Controllers can be simple (single-stage) or cascaded (multi-stage). This architecture allows for flexible control design, from basic current control to sophisticated multi-loop control strategies.

```mermaid
graph TD
    subgraph "Controller Components"
        A["Controller"] --> B["Controller Stages"]
        A --> C["Reference Handling"]
        A --> D["Gain Calculation"]
        A --> E["Visualization"]
    end
    
    subgraph "Controller Types"
        F["ContinuousActionController"]
        G["DiscreteActionController"]
        H["CascadedController"]
        I["FieldOrientedController"]
        J["CascadedFieldOrientedController"]
    end
    
    subgraph "Base Controller Classes"
        K["PIController"]
        L["PIDController"]
        M["OnOffController"]
        N["ThreePointController"]
    end
    
    B --> F
    B --> G
    B --> H
    B --> I
    B --> J
    
    F --> K
    F --> L
    G --> M
    G --> N
```

Sources: [examples/classic_controllers/classic_controllers.py:57-79](), [examples/classic_controllers/custom_classic_controllers_synch_motor_example.py:80-103]()

## Controller Types

### PI and PID Controllers

PI (Proportional-Integral) and PID (Proportional-Integral-Derivative) controllers are fundamental control algorithms used primarily for current control in DC motors and as components within more complex controllers.

#### Controller Structure

```mermaid
graph LR
    A["Reference"] --> B["Error Calculation"]
    B --> C["P Term"]
    B --> D["I Term"]
    B --> E["D Term (PID only)"]
    C --> F["Sum"]
    D --> F
    E --> F
    F --> G["Motor Input"]
    G --> H["Motor"]
    H -- "Feedback" --> B
```

Sources: [examples/classic_controllers/classic_controllers.py:58-66]()

### Cascaded Controllers

Cascaded controllers consist of multiple control loops arranged in a hierarchical structure. They are primarily used for speed and torque control of DC motors.

#### Cascaded Control Structure

```mermaid
graph LR
    subgraph "Speed Control Loop"
        A["Speed Reference"] --> B["Speed Controller"]
        B --> C["Torque Reference"]
    end
    
    subgraph "Current Control Loop"
        C --> D["Current Controller"]
        D --> E["Voltage Output"]
        E --> F["Motor"]
        F -- "Current Feedback" --> D
        F -- "Speed Feedback" --> B
    end
```

Sources: [examples/classic_controllers/controllers/cascaded_controller.py:10-16](), [examples/classic_controllers/classic_controllers.py:74]()

### Field-Oriented Controllers (FOC)

Field-Oriented Control is an advanced technique for controlling AC motors by transforming the stator currents into a rotating reference frame synchronized with the rotor flux. This transformation simplifies the control problem and enables efficient torque control.

#### FOC Structure for Synchronous Motors

```mermaid
graph TD
    A["Current References (dq)"] --> B["dq Current Controllers"]
    B --> C["dq to abc Transformation"]
    C --> D["Voltage Output (abc)"]
    D --> E["Motor"]
    E -- "Current Feedback (abc)" --> F["abc to dq Transformation"]
    F -- "Current Feedback (dq)" --> B
    G["Rotor Position"] --> F
    G --> C
    E -- "Position Feedback" --> G
```

Sources: [examples/classic_controllers/controllers/foc_controller.py:7-15](), [examples/classic_controllers/classic_controllers.py:75-76]()

### Cascaded Field-Oriented Controllers

Cascaded FOC combines the principles of cascaded control and field-oriented control to provide comprehensive speed and torque control for AC motors.

#### Cascaded FOC Structure

```mermaid
graph TD
    subgraph "Speed Control Loop"
        A["Speed Reference"] --> B["Speed Controller"]
        B --> C["Torque Reference"]
    end
    
    subgraph "Torque Control"
        C --> D["Torque to Current Conversion"]
        D --> E["Current References (dq)"]
    end
    
    subgraph "Current Control Loop"
        E --> F["FOC Current Controllers"]
        F --> G["dq to abc Transformation"]
        G --> H["Voltage Output (abc)"]
        H --> I["Motor"]
        I -- "Current Feedback" --> J["abc to dq Transformation"]
        J -- "dq Currents" --> F
        I -- "Speed Feedback" --> B
    end
    
    K["Rotor Position"] --> J
    K --> G
    I -- "Position Feedback" --> K
```

Sources: [examples/classic_controllers/controllers/cascaded_foc_controller.py:8-16](), [examples/classic_controllers/classic_controllers.py:76-77]()

### Induction Motor Controllers

Induction motors require specialized controllers that incorporate rotor flux estimation since the rotor flux cannot be directly measured.

#### Induction Motor FOC

```mermaid
graph TD
    A["Current References (dq)"] --> B["dq Current Controllers"]
    B --> C["dq to abc Transformation"]
    C --> D["Voltage Output (abc)"]
    D --> E["Motor"]
    E -- "Current Feedback (abc)" --> F["abc to dq Transformation"]
    F -- "Current Feedback (dq)" --> B
    G["Rotor Flux Observer"] --> F
    G --> C
    E -- "Current and Voltage States" --> G
```

Sources: [examples/classic_controllers/controllers/induction_motor_foc.py:7-13](), [examples/classic_controllers/classic_controllers.py:77-78]()

## Automatic Controller Design and Tuning

GEM provides automatic controller design and tuning capabilities which select appropriate controller types and parameters based on the motor type, control task, and motor parameters.

### Controller Type Selection

The controller type is automatically selected based on:
1. Motor type (DC, synchronous, or induction)
2. Control task (current, torque, or speed)
3. Action space type (continuous or discrete)

```mermaid
graph TD
    A["Controller.make()"] --> B["Determine Motor Type"]
    B --> C{Motor Type?}
    C -- "DC Motor" --> D["DC Controller Selection"]
    C -- "Synchronous Motor" --> E["Synchronous Motor Controller Selection"] 
    C -- "Induction Motor" --> F["Induction Motor Controller Selection"]
    
    D --> G{Control Task?}
    G -- "Current Control" --> H["PI or On/Off Controller"]
    G -- "Torque Control" --> I["Cascaded Controller"]
    G -- "Speed Control" --> J["Cascaded Controller"]
    
    E --> K{Control Task?}
    K -- "Current Control" --> L["FOC Controller"]
    K -- "Torque Control" --> M["Cascaded FOC"]
    K -- "Speed Control" --> N["Cascaded FOC"]
    
    F --> O{Control Task?}
    O -- "Current Control" --> P["IM FOC"]
    O -- "Torque Control" --> Q["IM Cascaded FOC"]
    O -- "Speed Control" --> R["IM Cascaded FOC"]
```

Sources: [examples/classic_controllers/classic_controllers.py:186-296]()

### Controller Tuning

Controller gains are automatically calculated using the Symmetric Optimum method, which provides optimal control performance for electrical drives. Users can also manually specify controller gains if needed.

Sources: [examples/classic_controllers/classic_controllers.py:298-628]()

## Using Classical Controllers

### Basic Usage

Controllers are created using the `Controller.make()` method, which accepts a GEM environment and optional configuration parameters:

```python
import gym_electric_motor as gem
from classic_controllers import Controller

# Create environment
env = gem.make('Cont-TC-PermExDc-v0')

# Create controller with automatic design and tuning
controller = Controller.make(env)

# Simulation loop
(state, reference), _ = env.reset()
for i in range(10000):
    action = controller.control(state, reference)
    (state, reference), reward, terminated, truncated, _ = env.step(action)
    if terminated:
        env.reset()
        controller.reset()
```

Sources: [examples/classic_controllers/classic_controllers_dc_motor_example.py:43-71]()

### Custom Controller Configuration

For more control over the controller design, users can specify controller stages manually:

```python
# Define PI controllers for current control
current_d_controller = {
    "controller_type": "pi_controller",
    "p_gain": 1,
    "i_gain": 500,
}
current_q_controller = {
    "controller_type": "pi_controller",
    "p_gain": 3,
    "i_gain": 1400,
}

# Define PI controller for speed control
speed_controller = {
    "controller_type": "pi_controller",
    "p_gain": 12,
    "i_gain": 1300,
}

# Combine controllers into stages
current_controller = [current_d_controller, current_q_controller]
overlaid_controller = [speed_controller]
stages = [current_controller, overlaid_controller]

# Create controller with manual configuration
controller = Controller.make(env, stages=stages)
```

Sources: [examples/classic_controllers/custom_classic_controllers_synch_motor_example.py:111-137]()

## Motor-Specific Controller Examples

### DC Motor Controllers

For DC motors, GEM provides PI and three-point controllers for current control, and cascaded controllers for torque and speed control.

```mermaid
graph TD
    A["DC Motor Controller"] --> B{Action Type?}
    B -- "Continuous" --> C["ContinuousActionController"]
    B -- "Discrete" --> D["DiscreteActionController"]
    
    C --> E{Control Task?}
    E -- "Current Control" --> F["PI Controller"]
    E -- "Torque/Speed Control" --> G["Cascaded Controller"]
    
    D --> H{Control Task?}
    H -- "Current Control" --> I["Three-Point Controller"]
    H -- "Torque/Speed Control" --> J["Cascaded Controller with Three-Point"]
    
    subgraph "Motor Types"
        K["PermExDc (Permanently Excited)"]
        L["ExtExDc (Externally Excited)"]
        M["SeriesDc (Series)"]
        N["ShuntDc (Shunt)"]
    end
```

Sources: [examples/classic_controllers/classic_controllers_dc_motor_example.py:1-71](), [examples/classic_controllers/custom_classic_controllers_dc_motor_example.py:1-97]()

### Synchronous Motor Controllers

Synchronous motors (PMSM, SynRM, EESM) are controlled using field-oriented control techniques that operate in the dq reference frame.

```mermaid
graph TD
    A["Synchronous Motor Controller"] --> B{Action Type?}
    B -- "Continuous" --> C["FOC in dq Frame"]
    B -- "Discrete" --> D["FOC in abc Frame"]
    
    C --> E{Control Task?}
    E -- "Current Control" --> F["FOC Controller"]
    E -- "Torque Control" --> G["Torque to Current + FOC"]
    E -- "Speed Control" --> H["Speed to Torque + Torque to Current + FOC"]
    
    subgraph "Motor Types"
        I["PMSM (Permanent Magnet)"]
        J["SynRM (Synchronous Reluctance)"]
        K["EESM (Externally Excited)"]
    end
```

Sources: [examples/classic_controllers/classic_controllers_synch_motor_example.py:1-76](), [examples/classic_controllers/custom_classic_controllers_synch_motor_example.py:1-149]()

### Induction Motor Controllers

Induction motors (SCIM, DFIM) require specialized FOC controllers that incorporate rotor flux estimation.

```mermaid
graph TD
    A["Induction Motor Controller"] --> B["FOC with Flux Observer"]
    
    B --> C{Control Task?}
    C -- "Current Control" --> D["IM FOC Controller"]
    C -- "Torque Control" --> E["IM Torque to Current + FOC"]
    C -- "Speed Control" --> F["Speed to Torque + IM Torque to Current + FOC"]
    
    subgraph "Motor Types"
        G["SCIM (Squirrel Cage)"]
        H["DFIM (Doubly Fed)"]
    end
```

Sources: [examples/classic_controllers/classic_controllers_ind_motor_example.py:1-72](), [examples/classic_controllers/custom_classic_controllers_ind_motor_example.py:1-82]()

## Controller Dictionary

The following table lists the main controller types available in GEM:

| Controller Type | Description | Application |
|-----------------|-------------|-------------|
| `pi_controller` | Proportional-Integral controller | Current control for continuous action spaces |
| `pid_controller` | Proportional-Integral-Derivative controller | Enhanced current control with derivative term |
| `on_off` | Simple on/off (bang-bang) controller | Current control for discrete action spaces |
| `three_point` | Three-state controller (+1, 0, -1) | Current control for discrete action spaces |
| `cascaded_controller` | Multi-stage control structure | Torque and speed control for DC motors |
| `foc_controller` | Field-oriented current control | Current control for synchronous motors |
| `cascaded_foc_controller` | Cascaded field-oriented control | Torque and speed control for synchronous motors |
| `foc_rotor_flux_observer` | FOC with rotor flux estimation | Current control for induction motors |
| `cascaded_foc_rotor_flux_observer` | Cascaded FOC with flux estimation | Torque and speed control for induction motors |

Sources: [examples/classic_controllers/classic_controllers.py:57-78]()

## Conclusion

The classical controllers in GEM provide a comprehensive toolset for controlling various types of electric motors using established control techniques. These controllers can be used directly for practical applications or as benchmarks for more advanced control strategies like reinforcement learning.

For practical examples, see the example scripts in the `examples/classic_controllers` directory:
- DC motor examples: [examples/classic_controllers/classic_controllers_dc_motor_example.py]()
- Synchronous motor examples: [examples/classic_controllers/classic_controllers_synch_motor_example.py]()
- Induction motor examples: [examples/classic_controllers/classic_controllers_ind_motor_example.py]()
- Custom controller examples: [examples/classic_controllers/custom_classic_controllers_dc_motor_example.py](), [examples/classic_controllers/custom_classic_controllers_synch_motor_example.py](), [examples/classic_controllers/custom_classic_controllers_ind_motor_example.py]()

---

# Page: Model Predictive Control

# Model Predictive Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/environment_features/external_speed_profile.py](examples/environment_features/external_speed_profile.py)
- [examples/environment_features/scim_ideal_grid_simulation.py](examples/environment_features/scim_ideal_grid_simulation.py)
- [examples/environment_features/userdefined_initialization.py](examples/environment_features/userdefined_initialization.py)
- [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb](examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb)
- [examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb](examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb)
- [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb](examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb)

</details>



This page provides a detailed explanation of the Model Predictive Control (MPC) implementation within the gym-electric-motor (GEM) framework. MPC is one of the advanced control strategies available in GEM, alongside Classical Controllers ([Classical Controllers](#3.1)) and Reinforcement Learning approaches ([Reinforcement Learning Controllers](#3.3)).

## 1. Introduction to Model Predictive Control

Model Predictive Control is an advanced control technique that uses a mathematical model of the system to predict its future behavior and optimize control actions accordingly. In the context of electric motor control, MPC offers several advantages:

- Explicit handling of constraints (voltage and current limits)
- Optimization-based decision making
- Ability to handle multi-variable systems
- Proactive control through prediction

```mermaid
graph TD
    subgraph "MPC in GEM Framework"
        A["Model Predictive Control"] --- B["System Model"]
        A --- C["Cost Function"]
        A --- D["Prediction Horizon"]
        A --- E["Constraints"]
        A --- F["Optimizer"]
        
        B --> G["Motor Dynamics"]
        B --> H["Converter Dynamics"]
        
        C --> I["Quadratic Control Error"]
        
        E --> J["Voltage Limits"]
        E --> K["Current Limits"]
        
        F --> L["GEKKO Toolbox"]
    end
```

Sources: [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:104-246]()

## 2. MPC Operating Principle

Model Predictive Control operates by iteratively solving an optimization problem at each control step. The controller uses a model of the system to predict its future behavior over a specified time horizon and determines the optimal control actions to minimize a cost function while respecting constraints.

```mermaid
sequenceDiagram
    participant ENV as "GEM Environment"
    participant MPC as "MPC Controller"
    participant GEKKO as "GEKKO Optimizer"
    participant SYS as "Physical System"
    
    Note over ENV,SYS: Control Loop Iteration
    ENV->>MPC: State (current, position, speed)
    ENV->>MPC: Reference (target values)
    
    MPC->>GEKKO: System Model
    MPC->>GEKKO: Current State
    MPC->>GEKKO: Reference Trajectory
    MPC->>GEKKO: Constraints
    MPC->>GEKKO: Cost Function
    
    activate GEKKO
    GEKKO-->>GEKKO: Optimize over Prediction Horizon
    deactivate GEKKO
    
    GEKKO->>MPC: Optimal Control Actions
    
    MPC->>ENV: Control Actions (voltages)
    ENV->>SYS: Apply Voltages
    SYS-->>ENV: System Response
    
    Note over ENV,SYS: Next Time Step
```

Sources: [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:14-23](), [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:134-238]()

## 3. Implementation in GEM

The GEM framework implements MPC through a specialized controller class that interfaces with the GEKKO optimization toolbox. The main components are:

### 3.1 Controller Class Structure

```mermaid
classDiagram
    class Controller {
        +make(controller_type, environment, **kwargs)
        +control(state, reference)
        +reset()
    }
    
    class MPC {
        -_backward_transformation
        -ref_idx_i_q
        -ref_idx_i_d
        -motor_parameters
        -ph_
        +__init__(environment, ph, ref_idx_q, ref_idx_d)
        +control(state, reference)
        +reset()
    }
    
    Controller <|-- MPC
```

The `Controller` class serves as a base class with a factory method `make()` for creating controller instances. The `MPC` class extends this base class and implements the specific logic for model predictive control.

Sources: [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:76-89](), [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:104-246]()

### 3.2 Key Components

The MPC implementation consists of several key components:

| Component | Description |
|-----------|-------------|
| Prediction Horizon | Number of future time steps to predict and optimize (parameter `ph`) |
| System Model | Differential equations describing motor dynamics implemented in GEKKO |
| Cost Function | Typically the quadratic control error between actual and reference values |
| Constraints | Physical limitations like voltage and current limits |
| Optimizer | GEKKO's interior-point solver that computes optimal control actions |

Sources: [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:104-246]()

### 3.3 Integration with GEKKO

The MPC controller uses the GEKKO optimization toolbox to solve the constrained optimization problem. GEKKO provides facilities for defining:

- Variables (states, inputs)
- Differential equations (system dynamics)
- Constraints (operational limits)
- Objective functions (control goals)

```mermaid
graph LR
    subgraph "MPC Implementation"
        A["MPC Controller"] --> B["GEKKO Model"]
        
        B --> C["Variables"]
        B --> D["Equations"]
        B --> E["Constraints"]
        B --> F["Objective"]
        
        C --> C1["Manipulated Variables u_d, u_q"]
        C --> C2["State Variables i_d, i_q"]
        C --> C3["Reference Trajectory"]
        
        D --> D1["Motor Dynamics"]
        
        E --> E1["Voltage Limits"]
        
        F --> F1["Control Error"]
        
        B --> G["Solver"]
        G --> H["Optimal Control Action"]
    end
```

Sources: [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:152-217]()

## 4. PMSM Current Control Example

The most comprehensive example of MPC in GEM is the dq current control of a Permanent Magnet Synchronous Motor (PMSM). This example demonstrates:

- Setting up the MPC controller with a specific prediction horizon
- Defining the motor dynamics in GEKKO
- Handling voltage constraints
- Minimizing current tracking error

### 4.1 System Model

For the PMSM, the MPC controller uses the following differential equations to model the system dynamics:

```
ld * i_d.dt() = u_d - rs * i_d + omega * lq * i_q
lq * i_q.dt() = u_q - rs * i_q - omega * ld * i_d - omega * psi
```

Where:
- `i_d`, `i_q`: d-axis and q-axis currents
- `u_d`, `u_q`: d-axis and q-axis voltages (control inputs)
- `rs`: stator resistance
- `ld`, `lq`: d-axis and q-axis inductances
- `omega`: electrical angular velocity
- `psi`: permanent magnet flux

Sources: [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:197-200]()

### 4.2 Voltage Constraints

One of the key advantages of MPC is its ability to handle constraints explicitly. The voltage constraints for the PMSM are defined as:

```python
# Voltage limitations
m.Equation(u_a_lim_up >= 3/2 * m.cos(epsilon) * u_d - 3/2 * m.sin(epsilon) * u_q - sq3/2 * m.sin(epsilon) * u_d - sq3/2 * m.cos(epsilon) * u_q)
m.Equation(u_a_lim_low <= 3 / 2 * m.cos(epsilon) * u_d - 3 / 2 * m.sin(epsilon) * u_q - sq3 / 2 * m.sin(epsilon) * u_d - sq3 / 2 * m.cos(epsilon) * u_q)
m.Equation(u_a_lim_up >= sq3 * m.sin(epsilon) * u_d + sq3 * m.cos(epsilon) * u_q)
m.Equation(u_a_lim_low <= sq3 * m.sin(epsilon) * u_d + sq3 * m.cos(epsilon) * u_q)
m.Equation(u_a_lim_up >= -3 / 2 * m.cos(epsilon) * u_d + 3 / 2 * m.sin(epsilon) * u_q - sq3 / 2 * m.sin(epsilon) * u_d - sq3 / 2 * m.cos(epsilon) * u_q)
m.Equation(u_a_lim_low <= -3 / 2 * m.cos(epsilon) * u_d + 3 / 2 * m.sin(epsilon) * u_q - sq3 / 2 * m.sin(epsilon) * u_d - sq3 / 2 * m.cos(epsilon) * u_q)
```

These equations represent the hexagonal voltage limits in the dq-coordinate system, which are time-variant due to the rotation.

Sources: [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:205-210]()

### 4.3 Usage Example

To use the MPC controller with a GEM environment, the following steps are required:

1. Create the GEM environment with appropriate motor parameters
2. Initialize the MPC controller with a prediction horizon
3. Run the control loop

```mermaid
flowchart TB
    A["Create Environment"] --> B["Initialize MPC Controller"]
    B --> C["Reset Environment"]
    C --> D["Get State and Reference"]
    D --> E["Calculate Control Action"]
    E --> F["Apply Control Action to Environment"]
    F --> G["Get New State, Reference, and Reward"]
    G --> H["Check Termination"]
    H -->|"Not Terminated"| E
    H -->|"Terminated"| C
```

Sources: [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:317-367]()

Example configuration of the MPC controller:

```python
controller = Controller.make('mpc', env, ph=3)  # Initialize MPC with prediction horizon of 3
```

Sources: [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:354]()

## 5. Performance and Considerations

### 5.1 Advantages of MPC in Motor Control

- Explicit handling of constraints (voltage and current limits)
- Optimization-based control providing near-optimal performance
- Ability to handle multi-variable systems
- Predictive capability for better tracking performance

### 5.2 Computational Considerations

The MPC approach has higher computational requirements than classical controllers:

```python
# The numerical effort of MPC is large
for i in range(10000):  # simulate the PMSM for 10000 steps (1 second)
    env.render()  # function for visualization
    action = controller.control(state, reference)  # calculation of the manipulated variables
    (state, reference), reward, terminated, truncated, _ = env.step(action)  # simulate one step of the PMSM
```

This is noted in the comments of the example notebook, which mentions that the simulation "takes a long time, because the numerical effort of the MPC is large."

Sources: [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:305-306](), [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:358-363]()

### 5.3 Tuning Parameters

The key tuning parameter for the MPC controller is the prediction horizon (`ph`). A longer horizon can provide better performance but increases computational load. In the provided example, a prediction horizon of 3 is used.

Sources: [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:354]()

## 6. Comparison with Other Control Approaches

The GEM framework supports three main control approaches:

| Control Approach | Advantages | Disadvantages | Use Cases |
|------------------|------------|--------------|-----------|
| Classical Control | Low computational effort, well-established theory | Limited constraint handling, reactive control | Simple control tasks, real-time applications |
| Model Predictive Control | Explicit constraint handling, predictive capability | High computational load | Complex control tasks with constraints |
| Reinforcement Learning | Adaptivity, potential for optimality | Training overhead, black-box nature | Complex systems with changing dynamics |

Sources: [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:14-24](), [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:40-95]()

## 7. Summary

Model Predictive Control in GEM provides an advanced control approach for electric motor applications. It leverages the GEKKO optimization toolbox to solve constrained optimization problems for optimal control. The key advantages include explicit constraint handling, predictive capability, and systematic optimization.

The MPC implementation is particularly well-suited for applications where:
- Multiple control objectives must be balanced
- System constraints must be strictly respected
- Optimal performance is critical
- The system dynamics are well-understood

However, it does come with higher computational requirements compared to classical control approaches.

---

# Page: Reinforcement Learning Controllers

# Reinforcement Learning Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/environment_features/external_speed_profile.py](examples/environment_features/external_speed_profile.py)
- [examples/environment_features/scim_ideal_grid_simulation.py](examples/environment_features/scim_ideal_grid_simulation.py)
- [examples/environment_features/userdefined_initialization.py](examples/environment_features/userdefined_initialization.py)
- [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb](examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb)
- [examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb](examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb)
- [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb](examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb)

</details>



This page documents the reinforcement learning (RL) controllers available in the GEM (gym-electric-motor) framework. RL controllers provide a model-free approach to motor control, enabling systems to learn optimal control policies through interaction with the environment. For information about classical control approaches, see [Classical Controllers](#3.1), and for model-based approaches, see [Model Predictive Control](#3.2).

## 1. Overview

Reinforcement learning controllers in GEM utilize the environment's interface to learn control policies through experience. Unlike classical controllers that rely on mathematical models or rules, RL controllers discover control strategies by maximizing a reward signal provided by the environment.

```mermaid
flowchart TB
    subgraph "Reinforcement Learning Control Loop"
        RL["RL Agent"] -->|"action (u_a, u_b, u_c or duty cycles)"| ENV["GEM Environment"]
        ENV -->|"observation (state, reference)"| RL
        ENV -->|"reward"| RL
        
        subgraph "Environment Components"
            PS["Physical System"] 
            RG["Reference Generator"]
            RF["Reward Function"]
            CM["Constraint Monitor"]
        end
        
        ENV --- PS
        ENV --- RG
        ENV --- RF
        ENV --- CM
    end
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px
    class RL,ENV,PS,RG,RF,CM component
```

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:48-121]()

## 2. Supported RL Algorithms

GEM supports integration with various RL algorithms, primarily through external frameworks like Stable-Baselines3 and Keras-RL2. The choice of algorithm depends on the action space of the motor control problem.

### 2.1 Discrete Action Space Algorithms

For motors with finite control sets (discrete switching states):

- **Deep Q-Network (DQN)**: Learns the value of state-action pairs and selects actions with the highest expected return
- **PPO (Proximal Policy Optimization)**: Policy gradient method that performs well with discrete actions

```mermaid
flowchart LR
    subgraph "Discrete Action Space Control"
        Agent["DQN Agent"] -->|"Select action (0-6)"| Env["Environment"]
        Env -->|"state, reference, reward"| Agent
        
        subgraph "Action Space Example"
            A0["Action 0: [1,1,1]"]
            A1["Action 1: [1,1,-1]"]
            A2["Action 2: [1,-1,1]"]
            A3["Action 3: [1,-1,-1]"]
            A4["Action 4: [-1,1,1]"]
            A5["Action 5: [-1,1,-1]"]
            A6["Action 6: [-1,-1,1]"]
        end
        
        Agent -.-> A0
        Agent -.-> A1
        Agent -.-> A2
        Agent -.-> A3
        Agent -.-> A4
        Agent -.-> A5
        Agent -.-> A6
        
    end
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px
    class Agent,Env,A0,A1,A2,A3,A4,A5,A6 component
```

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:216-299]()

### 2.2 Continuous Action Space Algorithms

For motors with continuous control sets (duty cycles):

- **Deep Deterministic Policy Gradient (DDPG)**: Actor-critic method designed for continuous action spaces
- **TD3 (Twin Delayed DDPG)**: Enhanced version of DDPG with reduced overestimation bias
- **SAC (Soft Actor-Critic)**: Off-policy actor-critic method with entropy regularization

```mermaid
flowchart LR
    subgraph "Continuous Action Space Control"
        Agent["DDPG Agent"] -->|"action (duty cycles):\nu_a, u_b, u_c ∈ [-1,1]"| Env["Environment"]
        Env -->|"state, reference, reward"| Agent
        
        subgraph "Agent Components"
            Actor["Actor Network\n(Policy)"]
            Critic["Critic Network\n(Q-Value)"]
            Agent --- Actor
            Agent --- Critic
        end
    end
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px
    class Agent,Env,Actor,Critic component
```

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb:95-184](), [examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb:307-323]()

## 3. Environment Setup for RL

Creating an effective RL controller requires proper environment configuration for successful learning.

### 3.1 Motor and Environment Configuration

```python
# Define the motor environment
motor = Motor(
    motor_type=MotorType.PermanentMagnetSynchronousMotor,
    control_type=ControlType.CurrentControl,
    action_type=ActionType.Finite  # or ActionType.Continuous
)

# Create environment
env = gem.make(
    motor.env_id(),
    visualization=MotorDashboard(state_plots=['i_sq', 'i_sd'], reward_plot=True),
    motor=dict(
        motor_parameter=motor_parameter,
        limit_values=limit_values,
        nominal_values=nominal_values,
        motor_initializer=motor_initializer,
    ),
    load=dict(load_initializer={'random_init': 'uniform'}),
    reward_function=reward_function,
    reference_generator=reference_generator,
    tau=tau,  # Sampling time
    ode_solver=EulerSolver(),
)
```

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:216-299]()

### 3.2 Observation Space Enhancement

RL controllers benefit from specialized wrappers that transform raw observations into more learnable features:

```mermaid
flowchart LR
    Raw["Raw Observation\n(state, reference)"] --> FW["FeatureWrapper"]
    FW --> Cos["cos(epsilon)"]
    FW --> Sin["sin(epsilon)"]
    FW --> IS["i_sd, i_sq"]
    FW --> Add["Additional Features\n(i_sd² + i_sq²)"]
    
    Raw --> TL["TimeLimit\nWrapper"]
    TL --> Max["max_episode_steps"]
    
    Raw --> LA["LastAction\nWrapper"]
    LA --> Prev["Previous Action\nAdded to State"]
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px
    class Raw,FW,Cos,Sin,IS,Add,TL,Max,LA,Prev component
```

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:156-207](), [examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb:128-182]()

### 3.3 Reward Function Design

Reward functions guide the learning process by providing feedback on control performance:

```python
# Example reward function for current control
reward_function = gem.reward_functions.WeightedSumOfErrors(
    reward_weights={'i_sq': 10, 'i_sd': 10},  # Emphasize both current components
    gamma=0.99,  # Discount rate
    reward_power=1  # Linear error penalty
)
```

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:246-251]()

## 4. Integration with RL Frameworks

GEM is designed to work with external RL frameworks through the standard Gymnasium interface.

### 4.1 Stable-Baselines3 Integration

```python
# Import Stable-Baselines3 components
from stable_baselines3 import DQN  # or DDPG, TD3, etc.
from stable_baselines3.dqn import MlpPolicy

# Define RL agent
model = DQN(
    MlpPolicy, 
    env, 
    buffer_size=buffer_size,
    learning_starts=learning_starts,
    train_freq=train_freq, 
    batch_size=batch_size,
    gamma=gamma,
    policy_kwargs=policy_kwargs,
    exploration_fraction=exploration_fraction,
    target_update_interval=target_update_interval,
    verbose=verbose
)

# Train the agent
model.learn(total_timesteps=nb_steps)

# Save the trained model
model.save("trained_motor_controller")

# Use the trained agent
obs, _ = env.reset()
for i in range(evaluation_steps):
    action, _states = model.predict(obs, deterministic=True)
    obs, reward, done, truncated, _ = env.step(action)
    env.render()
    if done or truncated:
        obs, _ = env.reset()
```

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:344-427](), [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:489-493]()

### 4.2 Custom Neural Network Architectures

For advanced applications, custom neural network architectures can be defined:

```python
# Create custom actor network
actor_network = create_network(
    input_dim=state_dim,
    output_dim=action_dim,
    hidden_sizes=[100, 100],
    activations=[('ReLU',), ('LeakyReLU', 0.2), ('Tanh',)]
)

# Create custom critic network
critic_network = create_network(
    input_dim=state_dim + action_dim,
    output_dim=1,
    hidden_sizes=[100, 100],
    activations=[('ReLU',), ('LeakyReLU', 0.1), None]
)
```

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb:332-397]()

## 5. Common RL Control Scenarios

GEM supports multiple reinforcement learning use cases for electric motor control.

### 5.1 Current Control

Current control is one of the most common RL applications, where the agent learns to regulate motor currents to follow reference trajectories.

```mermaid
sequenceDiagram
    participant Agent as RL Agent
    participant Env as Environment
    participant PS as Physical System
    participant Ref as Reference Generator
    participant Rew as Reward Calculator
    
    Note over Agent,Rew: Current Control Sequence
    
    Agent->>Env: Request initial observation
    Env->>PS: Get motor state (i_sd, i_sq, omega, epsilon)
    PS-->>Env: Current state
    Env->>Ref: Get reference (i_sd_ref, i_sq_ref)
    Ref-->>Env: Current reference
    Env-->>Agent: (state, reference)
    
    loop Control Cycle
        Agent->>Agent: Compute action using policy
        Agent->>Env: Apply action (voltages or switching states)
        Env->>PS: Update physical system
        PS-->>Env: New state (i_sd, i_sq, omega, epsilon)
        Env->>Ref: Get new reference
        Ref-->>Env: Updated reference
        Env->>Rew: Calculate reward based on tracking error
        Rew-->>Env: Reward value
        Env-->>Agent: (new_state, new_reference), reward, done, info
        Agent->>Agent: Update policy using experience
    end
```

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:48-121](), [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:554-562]()

### 5.2 Speed Control

For speed control, the RL agent learns to regulate motor speed according to a reference trajectory:

```python
# Define a speed control environment
motor = Motor(
    motor_type=MotorType.SeriesDc,
    control_type=ControlType.SpeedControl,
    action_type=ActionType.Continuous
)

# Create environment
env = gem.make(
    motor.env_id(),
    visualization=MotorDashboard(state_plots=['omega', 'i'], reward_plot=True),
    reward_function=dict(
        reward_weights={'omega': 1},  # Focus on speed control
        reward_power=0.5  # Square root error penalty
    ),
    # Other parameters...
)
```

Sources: [examples/README.md:18-19]()

## 6. Training and Evaluating RL Controllers

### 6.1 Training Parameters

Key parameters for training RL controllers:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `buffer_size` | Replay buffer capacity | 100,000 - 1,000,000 |
| `learning_starts` | Steps before learning begins | 1,000 - 10,000 |
| `train_freq` | Policy update frequency | 1 - 4 steps |
| `batch_size` | Batch size for updates | 32 - 256 |
| `gamma` | Discount factor | 0.95 - 0.99 |
| `learning_rate` | Learning rate | 1e-4 - 1e-3 |
| `exploration_fraction` | Exploration schedule length | 0.1 - 0.3 |
| `target_update_interval` | Target network update frequency | 1,000 - 10,000 steps |

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:369-379](), [examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb:506-514]()

### 6.2 Evaluation Metrics

Evaluating RL controller performance:

```python
# Example evaluation loop
test_steps = int(1e5)
cum_rew = 0
episode_step = 0
episode_lengths = []
obs, _ = env.reset()

for i in range(test_steps):
    episode_step += 1
    action, _states = model.predict(obs, deterministic=True)
    obs, reward, done, truncated, _ = env.step(action)
    cum_rew += reward
    if done or truncated:
        episode_lengths.append(episode_step)
        episode_step = 0
        obs, _ = env.reset()

# Calculate metrics
avg_reward_per_step = cum_rew / test_steps
avg_episode_length = np.mean(episode_lengths)
```

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:583-600]()

### 6.3 Visualizing Results

GEM provides visualization tools to analyze RL controller performance:

```python
# Visualize training progress
rewards = reward_logger.mean_episode_rewards
plt.figure()
plt.grid(True)
plt.xlabel('#Episode')
plt.ylabel('Mean Reward per Episode')
plt.plot(rewards)
plt.show()

# Visualize controller performance
i_ds = []
i_qs = []
i_ds_ref = []
i_qs_ref = []
obs, _ = env.reset()
for i in range(visualization_steps):
    action, _states = model.predict(obs, deterministic=True)
    obs, reward, done, trun, _ = env.step(action)
    env.render()  # Using MotorDashboard
    i_ds.append(obs[i_sd_idx])
    i_qs.append(obs[i_sq_idx])
    i_ds_ref.append(obs[i_sd_ref_idx])
    i_qs_ref.append(obs[i_sq_ref_idx])
    if done or trun:
        obs, _ = env.reset()
```

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:511-523](), [examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb:572-595]()

## 7. Use Cases and Examples

The GEM repository provides several examples demonstrating RL controllers:

1. **DQN for Series DC Motor Current Control**
   - Discrete action space control
   - Current regulation in series DC motors

2. **DDPG for PMSM dq Current Control**
   - Continuous action space control
   - Field-oriented current control in PMSM

3. **DDPG for Series DC Motor Speed Control**
   - Continuous action space control
   - Speed regulation in series DC motors

4. **Framework Integration Examples**
   - Keras-RL2 integration examples
   - Stable-Baselines3 integration examples

Sources: [examples/README.md:16-21]()

## 8. Advanced Topics

### 8.1 Custom Wrappers for Enhanced Learning

Custom environment wrappers can significantly improve learning efficiency:

```python
class FeatureWrapper(ObservationWrapper):
    """
    Transforms angles to trigonometric features and adds derived features
    for better learning efficiency.
    """
    def __init__(self, env, epsilon_idx, i_sd_idx, i_sq_idx):
        super(FeatureWrapper, self).__init__(env)
        self.EPSILON_IDX = epsilon_idx
        self.I_SQ_IDX = i_sq_idx
        self.I_SD_IDX = i_sd_idx
        # Modify observation space to include new features
        # ...

    def observation(self, observation):
        # Convert epsilon to cos/sin representation
        cos_eps = np.cos(observation[self.EPSILON_IDX] * np.pi)
        sin_eps = np.sin(observation[self.EPSILON_IDX] * np.pi)
        # Add derived feature for current magnitude
        currents_squared = observation[self.I_SQ_IDX]**2 + observation[self.I_SD_IDX]**2
        # Create new observation vector
        # ...
        return observation
```

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:156-207]()

### 8.2 Physical System Wrappers

GEM provides specialized physical system wrappers to enhance control capabilities:

```python
physical_system_wrappers = [
    # Transform angle to cos/sin at the physical system level
    CosSinProcessor(angle='epsilon'),
    # Convert dq control to abc voltages
    DqToAbcActionProcessor.make('PMSM'),
    # Add dead time to model real-world delay
    DeadTimeProcessor(steps=1)
]
```

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb:226-231]()

### 8.3 Custom Neural Network Policies

Custom policies can be implemented for specialized control requirements:

```python
class CustomActor(Actor):
    """
    Custom actor network for DDPG/TD3.
    """
    def __init__(self, *args, **kwargs):
        super(CustomActor, self).__init__(*args, **kwargs)
        # Define custom network architecture
        self.mu = actor_network

class CustomContinuousCritic(BaseModel):
    """
    Custom critic network for DDPG/TD3/SAC.
    """
    def __init__(self, observation_space, action_space, net_arch, features_extractor, 
                 features_dim, activation_fn=nn.ReLU, normalize_images=True, 
                 n_critics=2, share_features_extractor=True):
        super().__init__(observation_space, action_space, features_extractor, normalize_images)
        # Define critic networks
        self.q_networks = []
        for idx in range(n_critics):
            q_net = critic_network
            self.add_module(f"qf{idx}", q_net)
            self.q_networks.append(q_net)
        # ...
```

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb:405-483]()

## Conclusion

Reinforcement learning controllers provide a powerful model-free approach to motor control in the GEM framework. By leveraging the standard Gymnasium interface, GEM enables seamless integration with popular RL frameworks like Stable-Baselines3 and Keras-RL2. The framework supports both discrete and continuous action spaces, making it suitable for a wide range of motor control applications.

---

# Page: Usage and Examples

# Usage and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py](examples/classic_controllers/integration_test_classic_controllers_dc_motor.py)

</details>



This document provides practical guidance on how to use the gym-electric-motor (GEM) framework with concrete examples. It demonstrates common usage patterns, workflows, and example implementations for various motor control scenarios. For detailed information about specific components like physical systems, see [Core System Architecture](#2), or for controllers, see [Controllers](#3).

## Basic Usage Pattern

Using GEM follows a consistent pattern that aligns with the Gymnasium interface while incorporating electric motor domain concepts. The typical workflow involves setting up a motor environment, configuring reference generators and visualization, initializing controllers, and running a simulation loop.

```mermaid
flowchart LR
    A["Environment Configuration"] --> B["Environment Creation"]
    B --> C["Controller Setup"]
    C --> D["Simulation Loop"]
    D --> E["Visualization/Analysis"]
    
    A --> A1["Motor Type Selection"]
    A --> A2["Control Type Selection"]
    A --> A3["Action Type Selection"]
    
    B --> B1["Reference Generator"]
    B --> B2["Visualization Tools"]
    B --> B3["Reward Function"]
    
    C --> C1["Classical Controllers"]
    C --> C2["MPC Controllers"]
    C --> C3["RL Controllers"]
    
    D --> D1["Reset Environment"]
    D --> D2["Controller Actions"]
    D --> D3["Environment Steps"]
    D --> D4["State Processing"]
```

### Environment Setup

Setting up a GEM environment involves specifying the motor type, control type, and action type. The environment can be created using the `gem.make()` function, similar to the standard Gymnasium API.

```python
# Define motor configuration
motor = Motor(
    MotorType.PermanentlyExcitedDcMotor,  # Motor type
    ControlType.SpeedControl,              # Control type
    ActionType.Continuous,                 # Action type
)

# Create environment
env = gem.make(
    motor.env_id(),                      # Environment ID based on motor config
    visualization=motor_dashboard,       # Visualization component
    reference_generator=ref_generator,   # Reference generator
)
```

Sources: [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py:26-49]()

### Environment Interaction

Interacting with a GEM environment follows the standard Gymnasium interface with some domain-specific adaptations:

```mermaid
sequenceDiagram
    participant A as "User Code"
    participant E as "GEM Environment"
    participant C as "Controller"
    participant V as "Visualization"
    
    A->>E: env.reset()
    E-->>A: (state, reference), info
    
    loop Simulation Loop
        A->>C: controller.control(state, reference)
        C-->>A: action
        A->>E: env.step(action)
        E->>V: update visualization
        E-->>A: (state, reference), reward, terminated, truncated, info
        
        alt if terminated or truncated
            A->>E: env.reset()
            A->>C: controller.reset()
        end
    end
    
    A->>E: env.close()
```

The key difference from standard Gymnasium environments is that GEM returns a tuple of `(state, reference)` in both the reset and step functions, where:
- `state` contains the current physical system state
- `reference` contains the reference values the controller should track

Sources: [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py:66-86]()

## Example Categories

GEM provides several categories of examples to demonstrate different approaches to motor control:

```mermaid
graph TD
    A["GEM Examples"] --> B["Classical Control"]
    A --> C["Model Predictive Control"]
    A --> D["Reinforcement Learning"]
    A --> E["Feature Showcases"]
    
    B --> B1["PI Controllers"]
    B --> B2["Cascaded Controllers"]
    B --> B3["Field-Oriented Control"]
    
    C --> C1["GEKKO MPC for PMSM"]
    
    D --> D1["DQN - Discrete Actions"]
    D --> D2["DDPG - Continuous Actions"]
    D --> D3["Integration with RL Libraries"]
    
    E --> E1["External Speed Profiles"]
    E --> E2["Custom Initialization"]
    E --> E3["Specialized System Configurations"]
```

### Classical Control Examples

GEM provides a suite of classical controllers that can be used with different motor types. These examples demonstrate traditional control approaches like PI control, cascaded control, and field-oriented control.

The typical structure of a classical control example is:

1. Configure the motor environment
2. Set up reference generators
3. Create visualization components
4. Initialize the environment
5. Set up the controller
6. Run the simulation loop

For example, to control a DC motor with a classical controller:

```python
# Create a controller for the environment
controller = Controller.make(env, external_ref_plots=external_ref_plots)

# Simulation loop
(state, reference), _ = env.reset()
for i in range(num_steps):
    action = controller.control(state, reference)
    (state, reference), reward, terminated, truncated, _ = env.step(action)
    
    if terminated:
        env.reset()
        controller.reset()
```

Sources: [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py:63-81]()

### Model Predictive Control Examples

Model Predictive Control (MPC) examples demonstrate how to use optimization-based control techniques with GEM. These controllers use a model of the system to predict future behavior and optimize control actions.

GEM provides examples using the GEKKO optimization framework for MPC implementation, particularly for permanent magnet synchronous motors (PMSM) with continuous control sets.

Sources: [examples/README.md:13-14]()

### Reinforcement Learning Examples

GEM is particularly well-suited for reinforcement learning applications since it implements the Gymnasium interface. The examples in this category demonstrate:

1. **DQN (Deep Q-Network)** for discrete action spaces (finite control set)
2. **DDPG (Deep Deterministic Policy Gradient)** for continuous action spaces
3. Integration with popular RL libraries like **Keras-RL2** and **Stable Baselines3**

Examples include:
- Current control of DC motors using DQN
- DQ-current control of PMSM using DDPG
- Speed control of series DC motors using DDPG

Sources: [examples/README.md:16-21]()

### Feature Showcase Examples

GEM includes several examples that demonstrate specific features of the framework:

1. **External Speed Profiles**: Demonstrate how to define arbitrary speed profiles for scenarios like generator operation
2. **User-Defined Initialization**: Show how to set custom initial states for the motor, useful for exploring starts in RL
3. **Specialized System Configurations**: Examples of specific setups like squirrel cage induction motors connected to ideal three-phase grids

Sources: [examples/README.md:23-27]()

## Common Workflows

Most GEM examples follow a similar workflow, with variations depending on the specific use case:

```mermaid
graph TD
    subgraph "1. Environment Configuration"
        A1["Define Motor Type"] --> A2["Define Control Type"]
        A2 --> A3["Define Action Type"]
        A3 --> A4["Configure Reference Generator"]
        A4 --> A5["Configure Visualization"]
    end
    
    subgraph "2. Controller Setup"
        B1["Choose Controller Type"] --> B2["Initialize Controller"]
        B2 --> B3["Configure Controller Parameters"]
    end
    
    subgraph "3. Simulation Loop"
        C1["Reset Environment"] --> C2["Get Initial State"]
        C2 --> C3["Controller Action"]
        C3 --> C4["Environment Step"]
        C4 --> C5["Process Results"]
        C5 --> C6["Check Termination"]
        C6 -->|"Not Terminated"| C3
        C6 -->|"Terminated"| C7["Reset or End"]
    end
    
    A5 --> D["Create Environment with gem.make()"]
    D --> B1
    B3 --> C1
```

### Visualizing Results

GEM provides visualization tools to monitor the simulation results in real-time or save them for later analysis. The `MotorDashboard` is the primary visualization component, which can be configured with additional plots:

```python
# Create custom plots
external_ref_plots = [ExternallyReferencedStatePlot(state) for state in motor.states()]

# Create dashboard
motor_dashboard = MotorDashboard(
    additional_plots=external_ref_plots, 
    render_mode=RenderMode.Figure
)

# Configure environment with dashboard
env = gem.make(
    motor.env_id(),
    visualization=motor_dashboard,
    scale_plots=True,
    reference_generator=ref_generator,
)

# At the end of simulation, display results
motor_dashboard.show_and_hold()
```

Sources: [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py:33-42](), [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py:86]()

## Example Integration with RL Libraries

GEM environments can be easily integrated with popular reinforcement learning libraries since they implement the Gymnasium interface. For example, integration with Stable Baselines3 or Keras-RL2 follows a standard pattern:

```mermaid
graph LR
    A["Create GEM Environment"] --> B["Configure RL Agent"]
    B --> C["Train Agent"]
    C --> D["Evaluate Agent"]
    
    A --> A1["Motor Type"]
    A --> A2["Reference Generator"]
    A --> A3["Reward Function"]
    
    B --> B1["Policy Network"]
    B --> B2["Hyperparameters"]
    
    C --> C1["Learning Loop"]
    C --> C2["Checkpointing"]
    
    D --> D1["Run Episodes"]
    D --> D2["Visualize Results"]
```

GEM examples demonstrate integration with:
- **Stable Baselines3** for implementing DQN controllers for PMSM
- **Keras-RL2** for implementing various RL controllers

Sources: [examples/README.md:20-21]()

## Customizing Examples

Most examples can be customized by modifying:

1. **Motor type**: Change the motor model (DC, synchronous, induction)
2. **Control type**: Switch between speed, torque, or current control
3. **Action type**: Choose between continuous or discrete action spaces
4. **Reference generators**: Modify the reference signal patterns (sinusoidal, step, custom)
5. **Reward functions**: Customize the optimization objectives
6. **Visualization**: Add or remove plots, change rendering modes

For example, to change from a DC motor to a PMSM, or from speed control to current control, modify the motor configuration:

```python
# DC motor with speed control
motor = Motor(
    MotorType.PermanentlyExcitedDcMotor,
    ControlType.SpeedControl,
    ActionType.Continuous,
)

# PMSM with current control
motor = Motor(
    MotorType.PMSM,
    ControlType.CurrentControl,
    ActionType.Continuous,
)
```

Sources: [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py:12-24](), [examples/classic_controllers/integration_test_classic_controllers_dc_motor.py:26-30]()

## Running Examples

Most examples can be run directly from the command line. Examples in the repository are organized by category:

- `/examples/classic_controllers/`: Classical control examples
- `/examples/model_predictive_controllers/`: MPC examples
- `/examples/reinforcement_learning_controllers/`: RL examples
- `/examples/environment_features/`: Feature showcase examples

Interactive notebooks (Jupyter/Colab) are also available for some examples, providing a guided experience with explanatory text.

For more specific examples focused on particular motor types, see:
- [DC Motor Examples](#4.1) for DC motor control scenarios
- [Synchronous Motor Examples](#4.2) for synchronous motor control scenarios

Sources: [examples/README.md:1-27]()

---

# Page: DC Motor Examples

# DC Motor Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [src/gym_electric_motor/envs/gym_dcm/series_dc_motor_env/cont_tc_series_dc_env.py](src/gym_electric_motor/envs/gym_dcm/series_dc_motor_env/cont_tc_series_dc_env.py)
- [src/gym_electric_motor/physical_systems/__init__.py](src/gym_electric_motor/physical_systems/__init__.py)
- [src/gym_electric_motor/physical_systems/converters.py](src/gym_electric_motor/physical_systems/converters.py)
- [src/gym_electric_motor/reference_generators/__init__.py](src/gym_electric_motor/reference_generators/__init__.py)
- [src/gym_electric_motor/reference_generators/multiple_reference_generator.py](src/gym_electric_motor/reference_generators/multiple_reference_generator.py)
- [src/gym_electric_motor/reference_generators/switched_reference_generator.py](src/gym_electric_motor/reference_generators/switched_reference_generator.py)
- [src/gym_electric_motor/reward_functions/__init__.py](src/gym_electric_motor/reward_functions/__init__.py)
- [src/gym_electric_motor/utils.py](src/gym_electric_motor/utils.py)
- [src/gym_electric_motor/visualization/__init__.py](src/gym_electric_motor/visualization/__init__.py)

</details>



## Purpose and Scope

This page documents the DC motor examples available in the gym-electric-motor (GEM) library. It covers ready-to-use DC motor environments, control examples, and customization options for DC motor simulations. This document focuses specifically on direct current (DC) motor environments - for synchronous motor examples, see [Synchronous Motor Examples](#4.2).

## 1. DC Motor Types and Environments

GEM supports multiple DC motor types, each with its own physical characteristics and control requirements.

```mermaid
flowchart TD
    A["DC Motors in GEM"] --> B["Series DC Motor"]
    A --> C["Shunt DC Motor"]
    A --> D["Permanently Excited DC Motor"]
    A --> E["Externally Excited DC Motor"]
    
    B --> B1["Current Control Tasks"]
    B --> B2["Speed Control Tasks"]  
    B --> B3["Torque Control Tasks"]
    
    C --> C1["Current Control Tasks"]
    C --> C2["Speed Control Tasks"]
    
    D --> D1["Current Control Tasks"]
    D --> D2["Speed Control Tasks"]
    
    E --> E1["Current Control Tasks"]
    E --> E2["Speed Control Tasks"]
    
    classDef default stroke-width:1px;
```

Sources: [src/gym_electric_motor/physical_systems/__init__.py:27-31]()

GEM provides pre-configured environments for these motor types with different reference quantities (current, speed, torque) and converter types (continuous or finite action spaces).

### 1.1 Available DC Motor Environments

The environments follow a naming convention:

```
{ActionSpace}-{ControlTask}-{MotorType}-v0
```

Where:
- **ActionSpace**: `Cont` for continuous or `Finite` for discrete actions
- **ControlTask**: `CC` (current), `SC` (speed), or `TC` (torque) control
- **MotorType**: `SeriesDc`, `ShuntDc`, `PermExDc`, or `ExtExDc`

Examples of available environments:

| Environment Key | Action Space | Control Task | Motor Type | 
|-----------------|--------------|--------------|------------|
| `Cont-CC-SeriesDc-v0` | Continuous | Current Control | Series DC |
| `Finite-CC-SeriesDc-v0` | Discrete | Current Control | Series DC |
| `Cont-SC-PermExDc-v0` | Continuous | Speed Control | Permanently Excited DC |
| `Cont-TC-SeriesDc-v0` | Continuous | Torque Control | Series DC |

Sources: [src/gym_electric_motor/envs/gym_dcm/series_dc_motor_env/cont_tc_series_dc_env.py:1-186]()

## 2. DC Motor System Components

Each DC motor environment consists of the following physical components:

```mermaid
flowchart LR
    A["DC Motor Environment"] --> B["Voltage Supply"]
    A --> C["Power Electronic Converter"]
    A --> D["DC Motor"]
    A --> E["Mechanical Load"]
    A --> F["ODE Solver"]
    
    B --> B1["IdealVoltageSupply"] 
    B --> B2["RCVoltageSupply"]
    
    C --> C1["Continuous Converters"]
    C --> C2["Finite Converters"]
    
    C1 --> C11["Cont1QC"]
    C1 --> C12["Cont2QC"]
    C1 --> C13["Cont4QC"]
    
    C2 --> C21["Finite1QC"]
    C2 --> C22["Finite2QC"]
    C2 --> C23["Finite4QC"]
    
    D --> D1["DcSeriesMotor"]
    D --> D2["DcShuntMotor"]
    D --> D3["DcPermanentlyExcitedMotor"]
    D --> D4["DcExternallyExcitedMotor"]
    
    E --> E1["ConstantSpeedLoad"]
    E --> E2["PolynomialStaticLoad"]
    E --> E3["ExternalSpeedLoad"]
    
    F --> F1["EulerSolver"]
    F --> F2["ScipyOdeSolver"]
    
    classDef default stroke-width:1px;
```

Sources: [src/gym_electric_motor/physical_systems/__init__.py:1-68](), [src/gym_electric_motor/physical_systems/converters.py:1-912]()

### 2.1 Converters for DC Motors

Power electronic converters transform the voltage supply output to control the motor. For DC motors, GEM provides:

- **One Quadrant Converters (1QC)**: Allow positive voltages and currents only
- **Two Quadrant Converters (2QC)**: Allow positive voltages with both current directions
- **Four Quadrant Converters (4QC)**: Allow positive/negative voltages and currents

Each converter type comes in continuous (`Cont-`) or finite (`Finite-`) variants, determining the action space type:

| Converter | Voltage Range | Current Range | Action Space | Use Case |
|-----------|---------------|---------------|--------------|----------|
| `Finite1QC` | [0, 1] | [0, 1] | `Discrete(2)` | Simple on/off control |
| `Finite2QC` | [0, 1] | [-1, 1] | `Discrete(3)` | Braking capability |
| `Finite4QC` | [-1, 1] | [-1, 1] | `Discrete(4)` | Full four-quadrant operation |
| `Cont1QC` | [0, 1] | [0, 1] | `Box(0, 1, shape=(1,))` | Variable duty cycle forward |
| `Cont2QC` | [0, 1] | [-1, 1] | `Box(0, 1, shape=(1,))` | Variable duty cycle with braking |
| `Cont4QC` | [-1, 1] | [-1, 1] | `Box(-1, 1, shape=(1,))` | Full variable speed and direction |

Sources: [src/gym_electric_motor/physical_systems/converters.py:218-462]()

## 3. Example Usage

### 3.1 Creating a DC Motor Environment

To create a DC motor environment, use the `gym.make()` function with the appropriate environment key:

```python
import gym_electric_motor as gem

# Create a continuous torque-controlled series DC motor environment
env = gem.make('Cont-TC-SeriesDc-v0')

# Reset the environment to start a new episode
state, reference = env.reset()

# Run the environment for one episode
for _ in range(1000):
    # Perform a random action
    action = env.action_space.sample()
    # Step the environment
    (state, reference), reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        state, reference = env.reset()
```

Sources: [src/gym_electric_motor/envs/gym_dcm/series_dc_motor_env/cont_tc_series_dc_env.py:63-87]()

### 3.2 Customizing DC Motor Environments

GEM allows customization of the motor environment by passing parameters to the `make()` function:

```python
import gym_electric_motor as gem
from gym_electric_motor.reference_generators import LaplaceProcessReferenceGenerator

# Change the converter type
my_converter = 'Finite-2QC'

# Update voltage supply parameters
my_voltage_supply_args = {'u_nominal': 400.0}

# Use a custom reference generator
my_ref_gen = LaplaceProcessReferenceGenerator(
    reference_state='torque',
    sigma_range=(1e-3, 1e-2)
)

# Create customized environment
env = gem.make(
    'Cont-TC-SeriesDc-v0',
    voltage_supply=my_voltage_supply_args,
    converter=my_converter,
    reference_generator=my_ref_gen
)
```

Sources: [src/gym_electric_motor/envs/gym_dcm/series_dc_motor_env/cont_tc_series_dc_env.py:63-87]()

## 4. Control Examples for DC Motors

GEM provides several example implementations for DC motor control:

```mermaid
flowchart LR
    A["DC Motor Control Examples"] --> B["Classical Control"]
    A --> C["Reinforcement Learning Control"]
    
    B --> B1["PI Current Controllers"]
    B --> B2["Cascaded Speed Controllers"]
    
    C --> C1["DQN Current Control"]
    C --> C2["DDPG Speed Control"]
    
    C1 --> C11["dqn_series_current_control.py"]
    C2 --> C21["ddpg_series_omega_control.py"]
    
    classDef default stroke-width:1px;
```

Sources: [examples/README.md:1-28]()

### 4.1 Classical Control Examples

The classic controller suite provides expert-designed controllers for DC motors:

- PI controllers for current control
- Cascaded controllers for speed control (outer speed loop + inner current loop)

These controllers are tuned either automatically or manually and serve as baseline controllers.

### 4.2 Reinforcement Learning Examples

For DC motors, GEM provides the following RL control examples:

1. **DQN Series Current Control**: Uses Deep Q-Networks for finite-control-set current control of a series DC motor.
   - Example file: `reinforcement_learning_controllers/dqn_series_current_control.py`

2. **DDPG Series Speed Control**: Uses Deep Deterministic Policy Gradient for continuous-control-set speed control of a series DC motor.
   - Example file: `reinforcement_learning_controllers/ddpg_series_omega_control.py`

Sources: [examples/README.md:16-20]()

## 5. DC Motor Reference Generation

Reference generators define the target values for the controller to track. For DC motor examples, GEM provides several reference generators:

```mermaid
flowchart TD
    A["Reference Generators for DC Motors"] --> B["Constant References"]
    A --> C["Dynamic References"]
    A --> D["Composite References"]
    
    B --> B1["ConstReferenceGenerator"]
    B --> B2["ZeroReferenceGenerator"]
    
    C --> C1["WienerProcessReferenceGenerator"]
    C --> C2["SinusoidalReferenceGenerator"]
    C --> C3["StepReferenceGenerator"]
    C --> C4["TriangularReferenceGenerator"]
    C --> C5["SawtoothReferenceGenerator"]
    
    D --> D1["SwitchedReferenceGenerator"]
    D --> D2["MultipleReferenceGenerator"]
    D --> D3["SubepisodedReferenceGenerator"]
    
    classDef default stroke-width:1px;
```

Sources: [src/gym_electric_motor/reference_generators/__init__.py:1-12](), [src/gym_electric_motor/reference_generators/switched_reference_generator.py:1-96](), [src/gym_electric_motor/reference_generators/multiple_reference_generator.py:1-93]()

The most commonly used reference generators for DC motor examples are:

1. **WienerProcessReferenceGenerator**: Generates a random walk reference (default in torque control examples)
2. **StepReferenceGenerator**: Generates step-like changes in references (useful for testing controller response)
3. **SwitchedReferenceGenerator**: Switches between multiple reference patterns

## 6. Example Environment: Continuous Torque Control Series DC Motor

Let's examine the `Cont-TC-SeriesDc-v0` environment in detail:

### 6.1 Environment Components

- **Supply**: `IdealVoltageSupply` (default 60.0V nominal voltage)
- **Converter**: `ContFourQuadrantConverter` (continuous action space)
- **Motor**: `DcSeriesMotor`
- **Load**: `ConstantSpeedLoad` (default 100.0 rad/s fixed speed)
- **ODE Solver**: `ScipyOdeSolver`
- **Reference Generator**: `WienerProcessReferenceGenerator` (for torque reference)
- **Reward Function**: `WeightedSumOfErrors` (weight 1.0 on torque error)
- **Visualization**: `MotorDashboard` (plots for torque and actions)

### 6.2 State and Action Spaces

- **State Space**: `['omega', 'torque', 'i', 'u', 'u_sup']`
- **Reference Space**: `['torque']`
- **Action Space**: Continuous Box(-1, 1)

### 6.3 Example Configuration

```python
physical_system = DcMotorSystem(
    supply=IdealVoltageSupply(u_nominal=60.0),
    converter=ContFourQuadrantConverter(),
    motor=DcSeriesMotor(),
    load=ConstantSpeedLoad(omega_fixed=100.0),
    ode_solver=ScipyOdeSolver(),
    tau=1e-4  # Simulation step size
)

reference_generator = WienerProcessReferenceGenerator(
    reference_state="torque"
)

reward_function = WeightedSumOfErrors(
    reward_weights=dict(torque=1.0)
)
```

Sources: [src/gym_electric_motor/envs/gym_dcm/series_dc_motor_env/cont_tc_series_dc_env.py:144-169]()

## Conclusion

The DC motor examples in GEM provide a flexible framework for experimenting with various control methods for different DC motor types. By combining different converters, reference generators, and control algorithms, users can simulate a wide range of DC motor control scenarios. The library's modular architecture allows for easy customization while providing ready-to-use environments for common control tasks.

---

# Page: Synchronous Motor Examples

# Synchronous Motor Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/parts/environments/eesm/finite_sc_eesm.rst](docs/parts/environments/eesm/finite_sc_eesm.rst)
- [examples/environment_features/external_speed_profile.py](examples/environment_features/external_speed_profile.py)
- [examples/environment_features/scim_ideal_grid_simulation.py](examples/environment_features/scim_ideal_grid_simulation.py)
- [examples/environment_features/userdefined_initialization.py](examples/environment_features/userdefined_initialization.py)
- [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb](examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb)
- [examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb](examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb)
- [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb](examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb)

</details>



## Purpose and Scope

This page documents the synchronous motor examples available in the gym-electric-motor (GEM) framework. The examples demonstrate how to use different control strategies for synchronous motors, including Model Predictive Control (MPC) and Reinforcement Learning (RL). This document focuses on Permanent Magnet Synchronous Motors (PMSM) and their control methods. For information about other motor types like DC motors, see [DC Motor Examples](#4.1), and for environment customization details, see [Environment Customization](#4.3).

## Synchronous Motor Types in GEM

GEM supports multiple types of synchronous motors, each with its unique characteristics and control requirements.

### Synchronous Motor Models

```mermaid
graph TD
    subgraph "Synchronous Motors"
        A["Synchronous Motors"] --> B["PMSM\n(Permanent Magnet\nSynchronous Motor)"]
        A --> C["EESM\n(Externally Excited\nSynchronous Motor)"]
        A --> D["SynRM\n(Synchronous\nReluctance Motor)"]

        B --> B1["Motor Parameters"]
        B1 --> B1a["r_s: Stator Resistance"]
        B1 --> B1b["l_d: d-axis inductance"]
        B1 --> B1c["l_q: q-axis inductance"]
        B1 --> B1d["psi_p: Permanent Magnet Flux"]
        B1 --> B1e["p: Number of Pole Pairs"]
        B1 --> B1f["j_rotor: Rotor Inertia"]

        B --> B2["State Variables"]
        B2 --> B2a["i_sd, i_sq: dq currents"]
        B2 --> B2b["epsilon: Rotor Position"]
        B2 --> B2c["omega: Angular Velocity"]
    end

    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:196-223](), [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:262-264](), [docs/parts/environments/eesm/finite_sc_eesm.rst:1-4]()

### PMSM Dynamics

The Permanent Magnet Synchronous Motor (PMSM) dynamics in the dq reference frame are described by the following differential equations:

```mermaid
graph LR
    subgraph "PMSM Differential Equations"
        E1["d(i_sd)/dt = (u_sd + p×ω×Lq×i_sq - Rs×i_sd)/Ld"]
        E2["d(i_sq)/dt = (u_sq - p×ω×(Ld×i_sd + Ψp) - Rs×i_sq)/Lq"]
        E3["d(ε)/dt = p×ω"]
    end
```

Where:
- `i_sd`, `i_sq`: d-axis and q-axis currents
- `u_sd`, `u_sq`: d-axis and q-axis voltages
- `ω`: mechanical angular velocity
- `ε`: rotor angle position
- `Rs`: stator resistance
- `Ld`, `Lq`: d-axis and q-axis inductances
- `Ψp`: permanent magnet flux
- `p`: number of pole pairs

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:65-92]()

## Control Architectures for Synchronous Motors

GEM provides different control approaches for synchronous motors, with examples demonstrating their implementation.

```mermaid
graph TD
    subgraph "Synchronous Motor Control Approaches"
        A["Control Approaches"] --> B["Model Predictive Control (MPC)"]
        A --> C["Reinforcement Learning (RL)"]
        A --> D["Classical Control"]

        B --> B1["PMSM MPC dq Current Control"]
        B1 --> B1a["Continuous Control Set"]
        B1 --> B1b["Optimization using GEKKO"]

        C --> C1["DQN for Discrete Action Control"]
        C --> C2["DDPG for Continuous Action Control"]

        C1 --> C1a["Stable-Baselines3 Implementation"]
        C1 --> C1b["Current Control in dq-Frame"]

        C2 --> C2a["Stable-Baselines3 Implementation"]
        C2 --> C2b["Current Control in dq-Frame"]
    end

    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:7-24](), [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:7-96](), [examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb:7-96]()

## Example 1: PMSM MPC dq Current Control

This example demonstrates how to implement a Model Predictive Control (MPC) approach for current control of a PMSM in rotor field-oriented coordinates.

### MPC Control Structure

```mermaid
flowchart TD
    subgraph "MPC for PMSM Current Control"
        A["System Model"] --> B["Optimizer (GEKKO)"]
        B --> C["Cost Function Minimization"]
        C --> D["Voltage Limits Consideration"]
        D --> E["Control Actions"]
        E --> F["Motor System"]
        F --> G["Measured States"]
        G --> A
    end

    subgraph "Controller Components"
        H["MPC Controller Class"] --> H1["Control Method"]
        H1 --> H2["predict: Calculate optimal voltages"]
        H2 --> H3["apply: Transform to 3-phase"]
        
        I["GEKKO Optimization"] --> I1["Define Variables"]
        I1 --> I2["Define Constraints"]
        I2 --> I3["Define Cost Function"]
        I3 --> I4["Solve Optimization Problem"]
    end
```

Sources: [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:14-23](), [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:104-246]()

### Implementation Details

This example uses the GEKKO optimization library to create an MPC controller. The key implementation components are:

1. **Controller Class**: Inherits from the base Controller class and implements the `control` method for MPC calculations.

2. **MPC Parameters**:
   - Prediction horizon (`ph`)
   - Motor parameters (`l_d`, `l_q`, `psi_p`, `r_s`, `p`)
   - Sampling time (`tau`)

3. **Optimization Problem**:
   - State variables: `i_d`, `i_q`, `epsilon`
   - Control variables: `u_d`, `u_q`
   - Constraints: Voltage limits in the form of a hexagon
   - Cost function: Quadratic error between actual and reference currents

4. **Environment Setup**:
   - Permanent magnet synchronous motor with continuous control
   - Reference generators for d and q current components
   - Visualization using MotorDashboard

Sources: [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:104-246](), [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:262-368]()

## Example 2: Reinforcement Learning for PMSM with Discrete Actions

This example demonstrates how to train a Deep Q-Network (DQN) agent using Stable-Baselines3 to control a PMSM with discrete actions.

### RL Control Architecture

```mermaid
flowchart LR
    subgraph "GEM Environment Components"
        A["PMSM Environment"] --> B["Physical System"]
        B --> B1["Electrical Motor"]
        B --> B2["Power Converter"]
        B --> B3["Mechanical Load"]
        
        A --> C["Reference Generator"]
        A --> D["Reward Function"]
        A --> E["Visualization"]
    end

    subgraph "RL Agent Components"
        F["DQN Agent"] --> F1["MLP Policy"]
        F1 --> F2["State Processing"]
        F2 --> F3["Action Selection"]
        
        G["Training Process"] --> G1["Experience Collection"]
        G1 --> G2["Replay Buffer"]
        G2 --> G3["Network Update"]
    end

    A -- "state, reference" --> F
    F -- "action (discrete)" --> A
    A -- "reward" --> G
```

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:49-96](), [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:305-342]()

### Implementation Details

This example demonstrates discrete control of a PMSM using reinforcement learning:

1. **Environment Configuration**:
   - PMSM with discrete action space (B6 converter with 8 possible switching states)
   - Current control in dq-frame
   - Custom reward function weighted for d and q currents

2. **RL Agent Configuration**:
   - Deep Q-Network (DQN) algorithm from Stable-Baselines3
   - MLP policy with 64-node hidden layers
   - Custom observation wrapper for feature engineering

3. **Training Process**:
   - Experience collection in the environment
   - Training the agent for a specified number of steps
   - Evaluating performance by visualizing current tracking

4. **Evaluation**:
   - Visualization of d and q currents
   - Comparison between reference and actual values
   - Calculation of average reward and episode length

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:216-299](), [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:369-600]()

## Example 3: DDPG for PMSM with Continuous Actions

This example demonstrates the use of Deep Deterministic Policy Gradient (DDPG) for continuous control of a PMSM.

### DDPG Control Structure

```mermaid
flowchart TD
    subgraph "DDPG for PMSM Control"
        A["Environment"] --> B["State/Reference"]
        B --> C["Feature Wrapper"]
        C --> D["Last Action Wrapper"]
        D --> E["DDPG Agent"]
        
        E --> E1["Actor Network"]
        E --> E2["Critic Network"]
        
        E --> F["Continuous Actions"]
        F --> A
    end

    subgraph "Neural Network Architecture"
        G["Actor Network"] --> G1["100-node layer with ReLU"]
        G1 --> G2["100-node layer with LeakyReLU"]
        G2 --> G3["Output layer with Tanh"]
        
        H["Critic Network"] --> H1["100-node layer with ReLU"]
        H1 --> H2["100-node layer with LeakyReLU"]
        H2 --> H3["Output layer (Q-value)"]
    end
```

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb:128-182](), [examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb:332-397]()

### Implementation Details

This example shows how to use DDPG for continuous control of PMSM currents:

1. **Environment Setup**:
   - PMSM with continuous action space
   - Current control in dq-frame
   - Custom physical system wrappers:
     - CosSinProcessor: Converts angle to sine and cosine components
     - DqToAbcActionProcessor: Transforms actions from dq to three-phase abc
     - DeadTimeProcessor: Simulates time delays in the converter

2. **RL Agent Configuration**:
   - Custom DDPG implementation with separate learning rates for actor and critic
   - Custom neural network architectures for both actor and critic
   - Experience replay buffer for stable training

3. **Network Architecture**:
   - Actor: 2-layer network with ReLU and LeakyReLU activations, Tanh output activation
   - Critic: 2-layer network with ReLU and LeakyReLU activations

4. **Training and Evaluation**:
   - Training for a specified number of steps
   - Visualization of current tracking performance
   - Analysis of control quality through plotting

Sources: [examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb:192-265](), [examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb:504-564]()

## Configuration and Customization

### Motor Parameter Configuration

Motor parameters can be configured to model specific PMSM types. Here's an example configuration:

```
motor_parameter = dict(
    p=3,                # Number of pole pairs
    r_s=17.932e-3,      # Stator resistance (Ohm)
    l_d=0.37e-3,        # d-axis inductance (H)
    l_q=1.2e-3,         # q-axis inductance (H)
    psi_p=65.65e-3,     # Permanent magnet flux (Vs)
    j_rotor=0.06        # Rotor inertia (kg·m²)
)
```

### Reference Generators

Reference generators create trajectory signals that the controller should follow:

```mermaid
graph TD
    subgraph "Reference Generators for Synchronous Motors"
        A["MultipleReferenceGenerator"] --> B["Q-Current Generator"]
        A --> C["D-Current Generator"]
        
        B --> B1["SinusoidalReferenceGenerator"]
        B --> B2["StepReferenceGenerator"]
        B --> B3["TriangularReferenceGenerator"]
        
        C --> C1["SinusoidalReferenceGenerator"]
        C --> C2["StepReferenceGenerator"]
        C --> C3["TriangularReferenceGenerator"]
        
        D["SwitchedReferenceGenerator"] --> D1["Switches between generators"]
        D1 --> D2["Based on episode length"]
        D1 --> D3["Based on probabilities"]
    end
```

Sources: [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:280-298](), [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:110-111]()

### Initialization Strategies

GEM supports customized initial states for motors:

1. **Specific State Initialization**:
   ```
   pmsm_init = {
       "states": {
           "i_sd": 0.0,
           "i_sq": 0.0,
           "epsilon": 0.0,
       }
   }
   ```

2. **Random Initialization**:
   ```
   gaussian_init = {
       "random_init": "gaussian",
       "random_params": (mean, sigma),
       "states": {"i": 0}
   }
   
   uniform_init = {
       "random_init": "uniform",
       "interval": [[min1, max1], [min2, max2]],
       "states": {"omega": 0, "i_sd": 0, "i_sq": 0}
   }
   ```

Sources: [examples/environment_features/userdefined_initialization.ipynb:21-39](), [examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb:218-224]()

### Speed Profiles

External speed profiles can be defined for motor control scenarios:

```python
# Constant speed
constant_lambda = lambda t, value: value

# Sine oscillation
sinus_lambda = lambda t, frequency, amplitude, bias: amplitude * np.sin(2 * np.pi * frequency * t) + bias

# Triangle oscillation
triangle_lambda = lambda t, amplitude, frequency, bias: amplitude * signal.sawtooth(2 * np.pi * frequency * t, width=0.5) + bias
```

These can be used with `ExternalSpeedLoad` to define the speed profile the drive will follow:

```python
load = ExternalSpeedLoad(
    speed_profile=saw_lambda,
    tau=sampling_time,
    speed_profile_kwargs=dict(amplitude=40, frequency=5, bias=40),
)
```

Sources: [examples/environment_features/external_speed_profile.py:41-61](), [examples/environment_features/external_speed_profile.py:90-94]()

## Creating a Synchronous Motor Environment

To create a synchronous motor environment in GEM, you can use the following approach:

```python
# Define the motor type
motor = Motor(
    MotorType.PermanentMagnetSynchronousMotor,  # Motor type
    ControlType.CurrentControl,                  # Control type
    ActionType.Continuous                        # Action type (Continuous or Finite)
)

# Create the environment
env = gem.make(
    motor.env_id(),                            # Environment ID
    visualization=MotorDashboard(...),         # Visualization component
    motor=dict(                                # Motor configuration
        motor_parameter=motor_parameter,
        limit_values=limit_values,
        nominal_values=nominal_values,
        motor_initializer=initializer
    ),
    load=load_config,                          # Load configuration
    reference_generator=reference_generator,   # Reference generator
    reward_function=reward_function,           # Reward function
    tau=sampling_time,                         # Sampling time
    # Additional parameters...
)
```

This flexible approach allows for creating environments for various control scenarios with different synchronous motor types.

Sources: [examples/model_predictive_controllers/pmsm_mpc_dq_current_control.ipynb:323-345](), [examples/reinforcement_learning_controllers/stable_baselines3_dqn_disc_pmsm_example.ipynb:259-299](), [examples/reinforcement_learning_controllers/stable_baselines3_ddpg_pmsm_dq_current_control.ipynb:241-264]()

---

# Page: Environment Customization

# Environment Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/classic_controllers/controllers/torque_to_current_conversion.py](examples/classic_controllers/controllers/torque_to_current_conversion.py)
- [requirements.txt](requirements.txt)
- [tests/integration_tests/test_environment_seeding.py](tests/integration_tests/test_environment_seeding.py)
- [tests/test_callbacks.py](tests/test_callbacks.py)
- [tests/test_physical_systems/test_mechanical_loads.py](tests/test_physical_systems/test_mechanical_loads.py)

</details>



This document explains how to customize the gym-electric-motor (GEM) environments to fit specific application requirements. GEM provides various ways to modify environment behavior, physical components, constraints, and other aspects to create tailored simulation scenarios for electric motor control. For information about specific motor types, see [DC Motor Examples](#4.1) and [Synchronous Motor Examples](#4.2).

## Overview of Customizable Components

GEM environments consist of multiple components that can be customized independently. Understanding this architecture is key to effective customization.

```mermaid
graph TD
    EMEnv["ElectricMotorEnvironment"] --> PS["Physical System"]
    EMEnv --> RG["Reference Generator"]
    EMEnv --> RF["Reward Function"]
    EMEnv --> VS["Visualization System"]
    EMEnv --> CO["Constraints"]
    EMEnv --> CB["Callbacks"]
    
    PS --> Motor["Electric Motor"]
    PS --> Conv["Power Converter"]
    PS --> Load["Mechanical Load"]
    PS --> Supply["Voltage Supply"]
    PS --> Solver["ODE Solver"]
    
    RG --> SRG["Stepped Reference"]
    RG --> SWRG["Switched Reference"]
    RG --> STRG["Sinusoidal Reference"]
    
    RF --> ARS["Absolute Reward"]
    RF --> WRS["Weighted Sum Reward"]
```

Sources: `tests/test_callbacks.py`, `tests/test_physical_systems/test_mechanical_loads.py`

## Customization Methods

GEM offers several approaches to customize environments, from simple parameter adjustments to complete component replacements.

### 1. Using Environment Creation Parameters

The simplest way to customize an environment is by passing parameters to the `gem.make()` function:

```python
import gym_electric_motor as gem

# Create an environment with custom parameters
env = gem.make(
    "Cont-TC-PermExDc-v0",
    visualization=None,              # Disable visualization
    motor_parameter=dict(r_a=0.5),   # Set motor armature resistance
    reward_function="WeightedSum",   # Use weighted sum reward function
    reward_weights=dict(omega=2.0)   # Prioritize speed tracking
)
```

### 2. Replacing Environment Components

For more extensive customization, you can replace entire components during environment creation:

```python
from gym_electric_motor.physical_systems import MechanicalLoad
from gym_electric_motor.reference_generators import WienerProcessReferenceGenerator

# Create custom components
custom_load = MechanicalLoad(...)
custom_ref_gen = WienerProcessReferenceGenerator(...)

# Create environment with custom components
env = gem.make(
    "Cont-TC-PermExDc-v0",
    mechanical_load=custom_load,
    reference_generator=custom_ref_gen
)
```

## Customizing Physical System Components

### Mechanical Loads

GEM provides several mechanical load types that can be customized to simulate different mechanical behaviors.

```mermaid
classDiagram
    MechanicalLoad <|-- PolynomialStaticLoad
    MechanicalLoad <|-- ConstantSpeedLoad
    MechanicalLoad <|-- ExternalSpeedLoad
    
    class MechanicalLoad {
        +state_names
        +j_load
        +set_j_rotor(j_rotor)
        +mechanical_ode()
        +reset()
        +get_state_space()
    }
    
    class PolynomialStaticLoad {
        +load_parameter
        +a, b, c coefficients
        +mechanical_ode()
    }
    
    class ConstantSpeedLoad {
        +omega_fixed
        +mechanical_ode()
        +reset()
    }
    
    class ExternalSpeedLoad {
        +speed_profile
        +speed_profile_kwargs
        +mechanical_ode()
        +reset()
    }
```

#### Polynomial Static Load

Create a load with polynomial torque-speed characteristics:

```python
from gym_electric_motor.physical_systems import PolynomialStaticLoad

# Define load parameters (a, b, c coefficients for T = a*ω² + b*ω + c)
load_params = dict(a=0.01, b=0.05, c=0.1, j_load=0.1)

# Define initialization parameters
load_initializer = {
    "states": {"omega": 15.0},  # Initial speed
    "interval": None,
    "random_init": None,
    "random_params": (None, None)
}

# Create the load
custom_load = PolynomialStaticLoad(
    load_parameter=load_params,
    load_initializer=load_initializer
)
```

#### External Speed Load

For applications requiring predefined speed trajectories:

```python
import numpy as np
from scipy import signal
from gym_electric_motor.physical_systems import ExternalSpeedLoad

# Define a custom speed profile function
def custom_speed_profile(t, amp, freq, bias):
    return amp * signal.sawtooth(2 * np.pi * freq * t, width=0.5) + bias

# Create the load with the custom profile
external_load = ExternalSpeedLoad(
    speed_profile=custom_speed_profile,
    speed_profile_kwargs=dict(amp=20, bias=10, freq=2)
)
```

Sources: `tests/test_physical_systems/test_mechanical_loads.py:63-327`

## Using Callbacks

Callbacks provide a powerful way to dynamically modify environment behavior during training or simulation.

```mermaid
sequenceDiagram
    participant Agent
    participant Env as Environment
    participant Callback
    participant Component
    
    Note over Agent,Component: Initialization
    Agent->>Env: gem.make(callbacks=[callback])
    Env->>Callback: register
    
    Note over Agent,Component: Episode Loop
    Agent->>Env: reset()
    Env->>Callback: on_reset()
    Callback->>Component: modify behavior
    Env-->>Agent: initial observation
    
    loop Each step
        Agent->>Env: step(action)
        Env->>Callback: on_step()
        Callback->>Component: modify behavior
        Env-->>Agent: next observation, reward, etc.
    end
```

### Built-in Callbacks

#### RampingLimitMargin

This callback gradually increases the reference generator's limit margin, useful for curriculum learning:

```python
from gym_electric_motor.callbacks import RampingLimitMargin

# Create callback that increases limit margin by 0.1 every 10 episodes
callback = RampingLimitMargin(
    initial_limit_margin=(-0.1, 0.1),  # Starting margin
    maximum_limit_margin=(-1, 1),      # Maximum margin
    step_size=0.1,                     # Increment size
    update_time="episode",             # When to update: "episode" or "step"
    update_freq=10                     # Update frequency
)

# Use the callback when creating an environment
env = gem.make("Cont-TC-PermExDc-v0", callbacks=[callback])
```

The callback will progressively increase the reference generator's limit margin from (-0.1, 0.1) to (-1, 1) in steps of 0.1, making the control task gradually more challenging.

Sources: `tests/test_callbacks.py:10-126`

## Environment Seeding and Reproducibility

GEM environments support seeding for reproducible episodes, which is essential for debugging and comparing control algorithms.

```mermaid
sequenceDiagram
    participant Agent
    participant Env as GemEnvironment
    participant RNG as RandomNumberGenerator
    
    Agent->>Env: reset(seed=123)
    Env->>RNG: seed(123)
    RNG-->>Env: initialized state
    Env-->>Agent: initial observation
    
    loop Episode
        Agent->>Env: step(action)
        Env->>RNG: use seeded randomness
        Env-->>Agent: next observation, reward, etc.
    end
```

Example usage:

```python
import gym_electric_motor as gem

# Create an environment
env = gem.make("Cont-TC-PermExDc-v0")

# Set a seed for reproducibility
seed = 123
observation, reference = env.reset(seed=seed)

# The environment will now produce reproducible sequences
```

Sources: `tests/integration_tests/test_environment_seeding.py:22-123`

## Advanced Customization: Specialized Controllers

GEM allows integration of specialized control components like the `TorqueToCurrentConversion` class, which handles torque-to-current conversions in synchronous motors.

```mermaid
graph TD
    CFC["CascadedFieldOrientedController"] --> TCC["TorqueToCurrentConversion"]
    TCC --> MTPC["MaximumTorquePerCurrent"]
    TCC --> MTPF["MaximumTorquePerFlux"]
    TCC --> MC["ModulationController"]
    
    MTPC --> OptimalCurrents["OptimalCurrentReferences"]
    MC --> VoltageLimit["VoltageLimit"]
    MTPF --> FieldWeakening["FieldWeakening"]
```

Example integration:

```python
from examples.classic_controllers.controllers.torque_to_current_conversion import TorqueToCurrentConversion

# Create the conversion component
torque_converter = TorqueToCurrentConversion(
    environment=env,
    plot_torque=True,
    update_interval=1000,
    torque_control="interpolate"
)

# Use in a controller to convert torque references to current references
i_q_ref, i_d_ref = torque_converter.control(state, torque_reference)
```

Sources: `examples/classic_controllers/controllers/torque_to_current_conversion.py:7-713`

## Constraint Customization

Constraints define the boundaries of valid operation. GEM allows customizing these constraints and how they are enforced.

### Physical Limits

Define the operating ranges for state variables:

```python
limits = {
    'omega': (-100, 100),      # Speed limits in rad/s
    'torque': (-50, 50),       # Torque limits in Nm
    'i': (-100, 100),          # Current limits in A
    'u': (-600, 600),          # Voltage limits in V
}

env = gem.make("Cont-TC-PermExDc-v0", physical_system_limits=limits)
```

### Termination Handling

Customize how constraint violations are handled:

```python
env = gem.make(
    "Cont-TC-PermExDc-v0",
    terminate_on_constraints=True,    # End episode on constraint violation
    constraint_penalty=-10.0,         # Penalty for violations
)
```

## Summary: Customization Workflow

The typical workflow for customizing a GEM environment is:

1. **Identify requirements**: Determine which aspects need customization
2. **Select customization approach**: 
   - Simple parameter adjustments
   - Component replacement
   - Callbacks for dynamic behavior
3. **Create custom components**: Implement specialized components if needed
4. **Build the environment**: Use `gem.make()` with appropriate parameters
5. **Test and iterate**: Verify that customized environment behaves as expected

This flexible customization system allows GEM to simulate a wide range of electric motor control scenarios, from basic educational examples to advanced research applications.

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [docs/JOSS/Literature.bib](docs/JOSS/Literature.bib)
- [docs/JOSS/Literature.bib.bak](docs/JOSS/Literature.bib.bak)
- [docs/JOSS/Literature.bib.sav](docs/JOSS/Literature.bib.sav)
- [docs/JOSS/paper.md](docs/JOSS/paper.md)
- [docs/conf.py](docs/conf.py)
- [docs/plots/SCIM_Example.eps](docs/plots/SCIM_Example.eps)
- [docs/plots/SCML_Setting.eps](docs/plots/SCML_Setting.eps)

</details>



This page covers more advanced aspects of the GEM (gym-electric-motor) framework, focusing on the scientific foundation of electric motor simulation and how to extend or contribute to the codebase. Unlike the more basic usage documentation, this section delves into implementation details, mathematical models, and development practices. For basic usage examples and getting started guides, see [Usage and Examples](#4).

## Scientific Background

The GEM library implements mathematical models for various motor types, power electronic converters, and mechanical loads. Understanding these models is crucial for advanced users who want to extend the framework with new motor types or controllers.

### Motor Modeling Principles

Electric motors in GEM are modeled using ordinary differential equations (ODEs) that represent the electrical and mechanical behavior of the system. The physical system is simulated by solving these ODEs at each time step.

```mermaid
flowchart TB
    subgraph "Motor Model Structure"
        A["Physical System"] --> B["State Space Representation"]
        B --> C["ODE System"]
        C --> D["Numerical Integration"]
        D --> E["State Update"]
        E --> F["System Outputs"]
        F --> |"Feedback Loop"| A
    end
    
    subgraph "State Variables (Examples)"
        G["Currents (i)"]
        H["Flux Linkages (ψ)"]
        I["Angular Velocity (ω)"]
        J["Position (θ)"]
    end
    
    subgraph "Input Variables"
        K["Voltages (u)"]
        L["Load Torque (TL)"]
    end
    
    K --> A
    L --> A
    B --- G
    B --- H
    B --- I
    B --- J
```

Sources: docs/JOSS/paper.md

### Coordinate Transformations

For three-phase AC machines, coordinate transformations play a crucial role in simplifying the motor models. GEM supports both the physical three-phase system (abc-coordinates) and the simplified field-oriented system (dq-coordinates).

```mermaid
graph TD
    subgraph "Coordinate Transformations"
        A["abc-coordinates"] -->|"Clarke Transformation"| B["αβ-coordinates"]
        B -->|"Park Transformation"| C["dq-coordinates"]
        C -->|"Inverse Park"| B
        B -->|"Inverse Clarke"| A
    end
    
    subgraph "Application"
        D["Physical Voltages/Currents"]
        E["Field-Oriented Control"]
        F["Torque/Flux Control"]
    end
    
    A --- D
    C --- E
    C --- F
```

The transformations enable:
1. Simplified control design (constant references in steady state)
2. Decoupled control of flux and torque
3. More intuitive system analysis

Sources: docs/JOSS/paper.md

### Numerical Integration Methods

GEM uses numerical integration to solve the system of ODEs. The accuracy and stability of the simulation depend on the chosen integration method and step size.

```mermaid
flowchart LR
    subgraph "Integration Process"
        A["System Model"] --> B["State Space Equations"]
        B --> C["ODE Solver"]
        C --> D["Updated States"]
        D --> |"Next Time Step"| A
    end
    
    subgraph "ODE Solvers"
        E["Euler Method (simplest)"]
        F["Runge-Kutta Methods"]
        G["Adaptive Step Methods"]
    end
    
    C --- E
    C --- F
    C --- G
```

Key considerations for numerical integration:
- Smaller step sizes increase accuracy but reduce computational efficiency
- Stiff systems (common in power electronics) require specific solvers
- Trade-off between accuracy and speed

Sources: docs/JOSS/paper.md

## Advanced Customization

GEM provides extensive customization options for users who need specific behaviors not covered by the built-in components.

### Creating Custom Components

The modular architecture allows users to create custom implementations for any component in the system.

```mermaid
classDiagram
    class PhysicalSystem {
        <<interface>>
        +reset()
        +simulate(action)
        +get_state()
    }
    
    class ElectricMotor {
        <<interface>>
        +electrical_ode()
        +mechanical_ode()
        +get_state_space()
    }
    
    class PowerConverter {
        <<interface>>
        +convert(input)
        +get_output()
    }
    
    class MechanicalLoad {
        <<interface>>
        +mechanical_ode()
        +get_state()
    }
    
    class CustomMotor {
        +specific_motor_parameters
        +specialized_dynamics()
    }
    
    class CustomConverter {
        +specific_converter_parameters
        +custom_switching_logic()
    }
    
    PhysicalSystem --> ElectricMotor
    PhysicalSystem --> PowerConverter
    PhysicalSystem --> MechanicalLoad
    ElectricMotor <|-- CustomMotor
    PowerConverter <|-- CustomConverter
```

To implement a custom component:
1. Identify the appropriate base class or interface
2. Override the required methods
3. Ensure compatibility with connected components
4. Register the component if needed for use with environment builders

Sources: docs/JOSS/paper.md

### Advanced Reward Function Design

For reinforcement learning applications, carefully designed reward functions are essential. GEM allows for custom reward functions that can capture complex control objectives.

```mermaid
flowchart LR
    subgraph "Reward Function Components"
        A["Reference Tracking"] --> E["Total Reward"]
        B["Constraint Handling"] --> E
        C["Energy Efficiency"] --> E
        D["Custom Objectives"] --> E
    end
    
    subgraph "Implementation Flow"
        F["State & Reference"] --> G["Reward Calculation"]
        G --> H["Normalized Reward"]
        H --> I["Agent Learning"]
    end
```

Example reward designs:
- Weighted sum of multiple objectives
- Constraint violation penalties
- Exponential/logarithmic scaling for specific behaviors
- Time-dependent rewards for multi-stage tasks

Sources: docs/JOSS/paper.md

## Development and Contributing

This section covers how to contribute to the GEM project, including development environment setup, coding standards, and the CI/CD pipeline.

### Development Environment Setup

Setting up a development environment for GEM involves the following steps:

1. Fork the repository
2. Clone your fork locally
3. Install dependencies
4. Set up pre-commit hooks (if used)
5. Configure a virtual environment

### CI/CD Pipeline

GEM uses GitHub Actions for continuous integration and deployment. The pipeline ensures that code changes maintain quality and compatibility.

```mermaid
flowchart TD
    A["Code Change / PR"] --> B["Build & Test Workflow"]
    B --> C{"Tests Pass?"}
    C -->|"Yes"| D["Documentation Build"]
    C -->|"No"| E["Fix Issues"]
    E --> A
    D --> F{"Docs Build?"}
    F -->|"Yes"| G["Merge to Master"]
    F -->|"No"| H["Fix Docs"]
    H --> A
    G --> I["Deploy to PyPI (Release)"]
    G --> J["Update Documentation"]
```

The CI/CD pipeline includes:
- Automated testing across multiple Python versions (3.9, 3.10, 3.11, 3.12, 3.13)
- Documentation generation and validation
- Deployment of documentation to GitHub Pages

Sources: .github/workflows/build_and_test.yml

### Testing Framework

Tests are crucial for ensuring the stability and correctness of GEM. The testing framework uses pytest and covers various aspects:

1. Unit tests for individual components
2. Integration tests for component interactions
3. System tests for complete environments
4. Performance benchmarks

Key testing concepts:
- Parameterized tests for multiple configurations
- Mocks for isolating components
- Fixtures for test setup and teardown
- Coverage reporting

### Documentation Standards

GEM uses Sphinx for documentation generation, with both docstring-based API documentation and standalone guides.

Documentation components:
- Python docstrings in NumPy format
- Restructured Text (RST) files for guides
- Markdown files for GitHub display
- Generated HTML deployed to GitHub Pages

The build process converts docstrings and RST files to HTML documentation, which is then published to the project website.

Sources: docs/conf.py

## Performance Optimization

Optimizing performance is important for complex simulations or when using GEM in resource-constrained environments.

### Simulation Performance Tips

```mermaid
graph TD
    A["Performance Considerations"] --> B["Step Size Selection"]
    A --> C["Model Complexity"]
    A --> D["Vectorization"]
    A --> E["Caching"]
    
    B --> B1["Larger step = Faster but less accurate"]
    B --> B2["Variable step for dynamic situations"]
    
    C --> C1["Simplified models when appropriate"]
    C --> C2["Reduced-order models"]
    
    D --> D1["Batch processing of simulations"]
    D --> D2["NumPy vectorization"]
    
    E --> E1["Precompute common values"]
    E --> E2["Store intermediate results"]
```

Optimization approaches:
1. **Appropriate step size**: Balance between accuracy and speed
2. **Model selection**: Use simpler models when detailed dynamics aren't needed
3. **Vectorized operations**: Leverage NumPy for efficient computation
4. **Caching**: Avoid redundant calculations
5. **Parallel execution**: Run multiple simulations simultaneously

### Profiling and Benchmarking

To identify performance bottlenecks:
1. Use Python profilers (cProfile, line_profiler)
2. Time critical sections with `timeit`
3. Compare different configurations systematically
4. Monitor memory usage for large simulations

## Integration with External Tools

GEM can be integrated with various external tools for enhanced functionality.

### Integration with RL Frameworks

```mermaid
flowchart LR
    A["GEM Environment"] <--> B["Gymnasium Interface"]
    B --> C["Stable Baselines3"]
    B --> D["TF-Agents"]
    B --> E["Keras-RL"]
    B --> F["Custom RL Algorithm"]
    
    subgraph "Learning Process"
        G["Environment Reset"] --> H["Agent Action"]
        H --> I["Environment Step"]
        I --> J["Observation & Reward"]
        J --> K["Agent Update"]
        K --> H
    end
```

GEM environments implement the Gymnasium interface, allowing seamless integration with popular reinforcement learning frameworks:
- Stable Baselines3
- TF-Agents
- Keras-RL
- Custom RL implementations

Sources: docs/JOSS/paper.md, docs/JOSS/Literature.bib

### Hardware-in-the-Loop Integration

For testing controllers in real-world scenarios, GEM can be adapted for hardware-in-the-loop (HIL) setups:

```mermaid
flowchart TB
    A["GEM Simulation"] --> B["Interface Layer"]
    B <--> C["Hardware Interface"]
    C <--> D["Physical Hardware"]
    
    subgraph "Data Flow"
        E["Simulated States"] --> F["Output Adaptation"]
        F --> G["Hardware Inputs"]
        H["Hardware Outputs"] --> I["Input Adaptation"]
        I --> J["Simulation Inputs"]
    end
```

Key considerations for HIL:
- Real-time constraints
- I/O latency and synchronization
- Signal conditioning and scaling
- Safety mechanisms

## Conclusion

This page covered advanced topics in the GEM framework, including scientific foundations, customization options, development workflows, and performance optimization. These concepts are essential for users who want to extend the framework, contribute to its development, or optimize its performance for specific applications.

For more specific details about the scientific background of motor modeling and simulation, see [Scientific Background](#5.1). For information about development processes and contributing to GEM, refer to [Development and Contributing](#5.2).

---

# Page: Scientific Background

# Scientific Background

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/JOSS/Literature.bib](docs/JOSS/Literature.bib)
- [docs/JOSS/Literature.bib.bak](docs/JOSS/Literature.bib.bak)
- [docs/JOSS/Literature.bib.sav](docs/JOSS/Literature.bib.sav)
- [docs/JOSS/paper.md](docs/JOSS/paper.md)
- [docs/plots/SCIM_Example.eps](docs/plots/SCIM_Example.eps)
- [docs/plots/SCML_Setting.eps](docs/plots/SCML_Setting.eps)

</details>



This document explains the mathematical and physical foundations that underpin the simulation capabilities of the gym-electric-motor (GEM) framework. Understanding these principles is essential for users who want to develop custom motor models, create advanced control algorithms, or extend GEM's functionality.

For information about practical usage of GEM environments, see [Usage and Examples](#4). For details on implementing custom components, see [Development and Contributing](#5.2).

## Physical System Modeling

Electric drive systems in GEM are modeled as a combination of four interconnected components that form the foundation of the simulation environment:

```mermaid
flowchart LR
    VS["Voltage Supply"] --> PC["Power Electronic Converter"]
    PC --> EM["Electric Motor"]
    EM --> ML["Mechanical Load"]
    EM -- "Torque (T)" --> ML
    ML -- "Angular Velocity (ω_me)" --> EM
    PC -- "Input Voltage (u_in)" --> EM
    EM -- "Current (i)" --> PC
    VS -- "Supply Voltage (u_sup)" --> PC
    PC -- "Supply Current (i_sup)" --> VS
```

Sources: [docs/JOSS/paper.md:80-96]()

Each component is described by mathematical equations, primarily ordinary differential equations (ODEs), that capture the system's dynamic behavior. The simulation proceeds by numerically solving these equations at each time step.

## Ordinary Differential Equations (ODEs)

At the core of GEM's motor models are systems of ODEs that describe the electrical and mechanical behavior of the motors.

### Electrical System ODEs

For electric motors, the electrical dynamics are described by ODEs that generally take the form:

```
di/dt = f(i, u, ω, parameters)
```

Where:
- `i` represents the electrical states (currents)
- `u` represents the input voltages
- `ω` represents the angular velocity
- `parameters` include resistances, inductances, and other motor-specific constants

### Mechanical System ODEs

The mechanical dynamics are captured by the equation of motion:

```
dω_me/dt = (T - T_L)/J
```

Where:
- `ω_me` is the angular velocity
- `T` is the electromagnetic torque produced by the motor
- `T_L` is the load torque
- `J` is the moment of inertia

Sources: [docs/JOSS/paper.md:90-96]()

## Coordinate Systems and Transformations

GEM implements two coordinate systems for three-phase motor modeling:

```mermaid
graph TD
    subgraph "Coordinate Systems"
        ABC["abc Coordinates"] <-->|"Park/Clarke Transformations"| DQ["dq Coordinates"]
    end
    
    subgraph "abc Properties"
        ABC1["Three-dimensional system"]
        ABC2["Physical phase quantities"]
        ABC3["Time-varying in steady state"]
    end
    
    subgraph "dq Properties"
        DQ1["Two-dimensional system"]
        DQ2["Field-oriented quantities"]
        DQ3["Constant in steady state"]
    end
```

1. **Physical three-phase (abc) coordinates**: Represents the actual physical quantities in the three phases of the motor, useful for detailed analysis.

2. **Field-oriented (dq) coordinates**: A simplified two-dimensional representation where:
   - d-axis: aligned with the rotor flux (flux-producing component)
   - q-axis: perpendicular to the flux (torque-producing component)

The transformation between these coordinate systems is mathematically defined by Park's transformation, which depends on the rotor angle. This transformation significantly simplifies motor control design.

Sources: [docs/JOSS/paper.md:91-93]()

## Motor Types and Their Models

GEM supports a variety of electric motor types, each with specific mathematical models:

```mermaid
graph TD
    EM["ElectricMotor"] --> DC["DC Motors"]
    EM --> SM["Synchronous Motors"]
    EM --> IM["Induction Motors"]
    
    DC --> SDC["SeriesDcMotor"]
    DC --> ShDC["ShuntDcMotor"]
    DC --> PMDC["PermExDcMotor"]
    DC --> EEDC["ExtExDcMotor"]
    
    SM --> PMSM["PermanentMagnetSynchronousMotor"]
    SM --> EESM["ExternallyExcitedSynchronousMotor"]
    SM --> SynRM["SynchronousReluctanceMotor"]
    
    IM --> SCIM["SquirrelCageInductionMotor"]
    IM --> DFIM["DoublyFedInductionMotor"]
```

### DC Motor Example

For a permanent magnet DC motor, the simplified ODEs are:

```
di/dt = (u - R·i - k·ω)/L
dω/dt = (k·i - T_L)/J
```

Where:
- `i` is the armature current
- `ω` is the angular velocity
- `u` is the applied voltage
- `R` is the armature resistance
- `L` is the armature inductance
- `k` is the motor constant
- `T_L` is the load torque
- `J` is the moment of inertia

### AC Motor Example

For synchronous motors in dq-coordinates, the basic ODEs include:

```
di_d/dt = (u_d - R·i_d + ω_e·L_q·i_q)/L_d
di_q/dt = (u_q - R·i_q - ω_e·L_d·i_d - ω_e·ψ_PM)/L_q
dω_me/dt = (T - T_L)/J
```

Where:
- `i_d`, `i_q` are d-axis and q-axis currents
- `u_d`, `u_q` are d-axis and q-axis voltages
- `R` is the stator resistance
- `L_d`, `L_q` are d-axis and q-axis inductances
- `ω_e` is the electrical angular velocity
- `ψ_PM` is the permanent magnet flux linkage
- `T` is the electromagnetic torque

Sources: [docs/JOSS/paper.md:100-104]()

## Power Electronic Converters

GEM models power electronic converters with two distinct approaches:

```mermaid
graph TD
    PC["PowerElectronicConverter"] --> FCS["Finite Control Set Models"]
    PC --> CCS["Continuous Control Set Models"]
    
    subgraph "Converter Topologies"
        CONV["Converter Types"] --> Q1["OneQuadrantConverter (1QC)"]
        CONV --> Q2["TwoQuadrantConverter (2QC)"]
        CONV --> Q4["FourQuadrantConverter (4QC)"]
        CONV --> B6["B6BridgeConverter (B6C)"]
    end
```

### Finite Control Set (FCS)

This approach models converters with discrete switching states, representing the actual physical behavior of power electronics. Actions correspond to specific combinations of semiconductor switch states.

### Continuous Control Set (CCS)

This approach uses dynamic averaging to model the converter as a continuous voltage source controlled by duty cycles (values between 0 and 1). This simplification is useful for many control algorithms.

Sources: [docs/JOSS/paper.md:85-89]()

## Mechanical Load Models

GEM supports various mechanical load models to simulate different operating conditions:

```mermaid
graph TD
    ML["MechanicalLoad"] --> PSL["PolynomialStaticLoad"]
    ML --> CSL["ConstantSpeedLoad"]
    ML --> ESL["ExternalSpeedLoad"]
    
    PSL --> CT["Constant Torque"]
    PSL --> LT["Linear Torque (∝ ω)"]
    PSL --> QT["Quadratic Torque (∝ ω²)"]
    PSL --> COM["Combined Models"]
```

1. **Polynomial Static Load**: Torque depends on speed
   - Constant: `T_L = T_const`
   - Linear: `T_L = c₁·ω`
   - Quadratic: `T_L = c₂·ω²`
   - Combined: `T_L = T_const + c₁·ω + c₂·ω²`

2. **Constant Speed Load**: Speed is fixed regardless of motor torque (useful for generator studies)

3. **External Speed Load**: Speed follows a predefined trajectory (useful for traction applications)

Sources: [docs/JOSS/paper.md:94-98]()

## ODE Solvers and Numerical Methods

GEM uses numerical integration methods to solve the ODEs that describe the motor dynamics. The choice of integration method affects simulation accuracy, stability, and computational efficiency.

```mermaid
flowchart TD
    INIT["Initialize System States"] --> STEP["Apply Control Input"]
    STEP --> SOLVE["Solve ODEs using Numerical Integration"]
    SOLVE --> UPDATE["Update States and Outputs"]
    UPDATE --> CHECK{"Simulation Complete?"}
    CHECK -- "No" --> STEP
    CHECK -- "Yes" --> END["End Simulation"]
```

The simulation process at each time step involves:
1. Taking the action (voltage or switching state) from the controller
2. Solving the ODEs to determine state evolution
3. Updating the states (currents, fluxes, angular velocity)
4. Calculating outputs (observable quantities)
5. Repeating until the simulation is complete

Sources: [docs/JOSS/paper.md:40-46]()

## GEM Code Structure and Mathematical Mapping

The scientific principles are implemented in the GEM codebase through various Python classes:

```mermaid
graph TD
    subgraph "Mathematical Concepts"
        ODEs["Ordinary Differential Equations"]
        CT["Coordinate Transformations"]
        MT["Motor Type Models"]
        PC["Power Converter Models"]
        ML["Mechanical Load Models"]
    end
    
    subgraph "GEM Code Implementation"
        PhysSys["PhysicalSystem"]
        Motors["ElectricMotor Subclasses"]
        Conv["PowerElectronicConverter Subclasses"]
        Loads["MechanicalLoad Subclasses"]
        Solvers["ODE Solver Methods"]
    end
    
    ODEs --> PhysSys
    ODEs --> Solvers
    CT --> Motors
    MT --> Motors
    PC --> Conv
    ML --> Loads
```

Understanding the scientific background helps users to:
1. Select appropriate motor models for their applications
2. Configure models with realistic parameters
3. Design effective control strategies
4. Interpret simulation results correctly
5. Extend GEM with new motor models or components

## Reference Generator and Reward Functions

While not strictly part of the physical modeling, reference generators and reward functions are essential components in the GEM framework:

```mermaid
graph LR
    subgraph "Control Loop Components"
        RG["ReferenceGenerator"] --> ENV["GEM Environment"]
        ENV --> PS["PhysicalSystem"]
        PS --> RF["RewardFunction"]
        RF --> ENV
        ENV --> CTRL["Controller/Agent"]
        CTRL --> ENV
    end
```

**Reference Generator**: Creates target trajectories for motor variables (speed, current, torque) that the control system attempts to follow.

**Reward Function**: Evaluates control performance by calculating rewards based on:
- Tracking error (difference between reference and actual values)
- Control effort
- Physical constraints (penalizing operation outside safe limits)

These components bridge the physical simulation and the control/learning algorithms.

Sources: [docs/JOSS/paper.md:105-110]()

## Conclusion

The scientific principles described in this page form the foundation of the GEM simulation framework. By understanding these principles, users can effectively utilize GEM for motor control research, education, and development of advanced control strategies.

For practical usage examples, see [Usage and Examples](#4). For information on extending GEM with new components, see [Development and Contributing](#5.2).

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [.gitignore](.gitignore)
- [docs/conf.py](docs/conf.py)

</details>



This document provides comprehensive guidelines for developers who want to contribute to the gym-electric-motor (GEM) framework. It covers the development environment setup, coding standards, testing procedures, documentation guidelines, and the contribution workflow. For information about using GEM in your projects, please refer to [Usage and Examples](#4).

## Table of Contents

- [Development Environment Setup](#development-environment-setup)
- [Project Structure](#project-structure)
- [Contributing Process](#contributing-process)
- [Testing Guidelines](#testing-guidelines)
- [Documentation Guidelines](#documentation-guidelines)
- [CI/CD Pipeline](#cicd-pipeline)

## Development Environment Setup

Setting up your development environment is the first step toward contributing to GEM.

### Prerequisites

- Python 3.9 or higher
- Git
- A GitHub account

### Setup Process

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Create Virtual Environment"]
    C --> D["Install Dependencies"]
    D --> E["Install Development Version"]
    E --> F["Run Tests"]
    
    B --> |"git clone https://github.com/yourusername/gym-electric-motor.git"| B1["Local Repository"]
    C --> |"python -m venv venv"| C1["Virtual Environment"]
    D --> |"pip install -r requirements.txt"| D1["Dependencies Installed"]
    E --> |"pip install -e ."| E1["Editable Installation"]
    F --> |"pytest"| F1["Tests Pass"]
```

1. **Fork the Repository**: First, navigate to the [GEM GitHub repository](https://github.com/upb-lea/gym-electric-motor) and fork it to your account.

2. **Clone the Repository**: Clone your forked repository to your local machine.
   ```bash
   git clone https://github.com/yourusername/gym-electric-motor.git
   cd gym-electric-motor
   ```

3. **Create a Virtual Environment**: Set up a virtual environment to isolate dependencies.
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. **Install Dependencies**: Install the project dependencies.
   ```bash
   pip install -r requirements.txt
   ```

5. **Install in Development Mode**: Install the package in editable mode.
   ```bash
   pip install -e .
   ```

6. **Verify Setup**: Run tests to ensure your setup is working correctly.
   ```bash
   pytest
   ```

Sources: [.github/workflows/build_and_test.yml:26-35]()

## Project Structure

Understanding the structure of the GEM codebase is essential for effective contribution.

```mermaid
flowchart TD
    A["gym-electric-motor"] --> B["gym_electric_motor/"]
    A --> C["examples/"]
    A --> D["tests/"]
    A --> E["docs/"]
    A --> F[".github/"]
    
    B --> B1["envs/"]
    B --> B2["physical_systems/"]
    B --> B3["reference_generators/"]
    B --> B4["reward_functions/"]
    B --> B5["visualizations/"]
    B --> B6["constraints/"]
    
    B1 --> B1a["core.py"]
    B1 --> B1b["electric_motor_env.py"]
    
    B2 --> B2a["electric_motors/"]
    B2 --> B2b["converters/"]
    B2 --> B2c["mechanical_loads/"]
    B2 --> B2d["voltage_supplies/"]
    
    F --> F1["workflows/"]
    F1 --> F1a["build_and_test.yml"]
    
    E --> E1["conf.py"]
    E --> E2["index.rst"]
    E --> E3["modules/"]
```

The GEM repository is organized into the following key directories:

- **gym_electric_motor/**: Core package containing the environments and components
  - **envs/**: Environment classes and definitions
  - **physical_systems/**: Models for motors, converters, loads, etc.
  - **reference_generators/**: Classes for generating reference signals
  - **reward_functions/**: Reward function implementations
  - **visualizations/**: Visualization tools
  - **constraints/**: System constraints implementations

- **examples/**: Contains various usage examples
- **tests/**: Test suite for the codebase
- **docs/**: Documentation source files
- **.github/**: GitHub-specific files, including CI/CD workflows

Sources: [.gitignore:1-34]()

## Contributing Process

The GEM project follows a standard GitHub workflow for contributions.

### Contribution Workflow

```mermaid
sequenceDiagram
    participant C as Contributor
    participant F as Forked Repo
    participant O as Official Repo
    participant CI as CI/CD Pipeline
    
    C->>F: Create branch
    Note over C,F: git checkout -b feature/new-feature
    C->>F: Implement changes
    C->>F: Run tests locally
    C->>F: Commit changes
    Note over C,F: git commit -m "Add new feature"
    C->>F: Push changes
    Note over C,F: git push origin feature/new-feature
    F->>O: Create Pull Request
    O->>CI: Trigger CI pipeline
    CI->>O: Run tests and build docs
    
    alt Tests pass
        CI->>O: Report success
        O->>F: Merge changes
        F->>C: Sync fork
    else Tests fail
        CI->>O: Report failure
        O->>C: Request changes
        C->>F: Make fixes
        F->>O: Update PR
    end
```

### Guidelines for Contribution

1. **Branch Naming**: Use descriptive names for your branches:
   - `feature/description` for new features
   - `bugfix/description` for bug fixes
   - `docs/description` for documentation changes
   - `refactor/description` for code refactoring

2. **Commit Messages**: Write clear, concise commit messages that describe the change.

3. **Pull Requests**: 
   - Provide a detailed description of your changes
   - Reference any related issues
   - Ensure all tests pass before submitting

4. **Code Review**:
   - Be responsive to feedback
   - Make requested changes promptly
   - Be respectful and collaborative

Sources: [.github/workflows/build_and_test.yml:3-8]()

## Testing Guidelines

Testing is a critical part of the contribution process to ensure code quality and stability.

### Testing Framework

GEM uses pytest for testing. Tests are located in the `tests/` directory and mirror the structure of the main package.

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_file.py

# Run tests with coverage report
pytest --cov=gym_electric_motor
```

### Writing Tests

1. **Test Location**: Place tests in the appropriate subdirectory of `tests/` that corresponds to the module being tested.

2. **Test Naming**: 
   - Name test files with the prefix `test_`
   - Name test functions with the prefix `test_`

3. **Test Coverage**: Ensure your changes are covered by tests. Aim for high coverage of new code.

4. **Test Categories**:
   - **Unit Tests**: Test individual functions and classes
   - **Integration Tests**: Test interactions between components
   - **End-to-End Tests**: Test complete workflows

Sources: [.github/workflows/build_and_test.yml:31-35](), [.gitignore:27-28]()

## Documentation Guidelines

Documentation is essential for the usability and maintainability of the project. GEM uses Sphinx for documentation generation.

### Documentation Structure

The documentation is organized in the `docs/` directory:
- `conf.py`: Sphinx configuration
- `index.rst`: Main documentation page
- Various `.rst` and `.md` files containing documentation content

### Writing Documentation

1. **Code Documentation**:
   - Use docstrings for all public classes, methods, and functions
   - Follow the NumPy docstring format
   - Include parameters, return values, and examples where appropriate

2. **Sphinx Documentation**:
   - Use reStructuredText (`.rst`) or Markdown (`.md`) for documentation files
   - Include examples and explanations for complex features
   - Keep documentation up-to-date with code changes

### Building Documentation Locally

```bash
# Navigate to the docs directory
cd docs

# Build HTML documentation
sphinx-build -b html . _build/html

# View documentation in browser
# Open _build/html/index.html in your browser
```

Sources: [docs/conf.py:1-172](), [.github/workflows/build_and_test.yml:36-45]()

## CI/CD Pipeline

GEM uses GitHub Actions for continuous integration and deployment. The CI/CD pipeline ensures code quality and automates documentation updates.

```mermaid
flowchart TD
    A["GitHub Event"] --> B{"Event Type"}
    B -->|"Push to master/nightly"| C["Run CI Pipeline"]
    B -->|"Pull Request"| C
    B -->|"Manual Trigger"| C
    
    C --> D["Test Job"]
    C --> E["Documentation Job"]
    
    D --> D1["Setup Python Matrix"]
    D1 --> D2["Install Dependencies"]
    D2 --> D3["Run Tests"]
    
    E --> E1["Setup Python"]
    E1 --> E2["Install Sphinx Dependencies"]
    E2 --> E3["Build Documentation"]
    E3 --> E4["Deploy to GitHub Pages"]
    
    D3 -->|"Success/Failure"| F["Report Status"]
    E4 -->|"Success/Failure"| F
```

### CI Pipeline Components

1. **Test Job**:
   - Runs on multiple Python versions (3.9, 3.10, 3.11, 3.12, 3.13)
   - Installs dependencies
   - Runs pytest to verify code functionality

2. **Documentation Job**:
   - Builds Sphinx documentation
   - Deploys documentation to GitHub Pages on successful builds
   - Ensures documentation stays up-to-date with code changes

### CI Triggers

The CI pipeline is triggered by:
- Pushes to the `master` or `nightly` branches
- Pull requests to these branches
- Manual trigger via GitHub Actions interface

Sources: [.github/workflows/build_and_test.yml:1-66]()

## Conclusion

Contributing to the GEM project involves following standard open-source development practices. By adhering to the guidelines outlined in this document, you can help maintain code quality, improve documentation, and enhance the functionality of the GEM framework.

For any questions or issues not covered here, please open an issue on the GitHub repository or contact the project maintainers.