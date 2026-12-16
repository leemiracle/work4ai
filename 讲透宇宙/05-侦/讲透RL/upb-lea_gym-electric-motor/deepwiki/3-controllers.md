<!-- source: DeepWiki mcp.deepwiki.com · repo upb-lea/gym-electric-motor · page 3 Controllers · fetched 2026-12-07 -->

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

