<!-- source: DeepWiki mcp.deepwiki.com · repo upb-lea/gym-electric-motor · page 2 Core System Architecture · fetched 2026-12-07 -->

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

