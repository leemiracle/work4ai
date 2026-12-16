<!-- source: DeepWiki mcp.deepwiki.com · repo upb-lea/gym-electric-motor · page 4 Usage and Examples · fetched 2026-12-07 -->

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

