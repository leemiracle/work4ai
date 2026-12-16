<!-- source: DeepWiki mcp.deepwiki.com · repo ARISE-Initiative/robosuite · page 4 Controller System · fetched 2026-11-13 -->

# Controller System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robosuite/controllers/composite/__init__.py](robosuite/controllers/composite/__init__.py)
- [robosuite/controllers/composite/composite_controller_factory.py](robosuite/controllers/composite/composite_controller_factory.py)
- [robosuite/controllers/config/robots/default_panda_dex.json](robosuite/controllers/config/robots/default_panda_dex.json)
- [robosuite/controllers/parts/controller_factory.py](robosuite/controllers/parts/controller_factory.py)
- [robosuite/demos/demo_control.py](robosuite/demos/demo_control.py)
- [robosuite/models/grippers/__init__.py](robosuite/models/grippers/__init__.py)
- [robosuite/models/robots/compositional.py](robosuite/models/robots/compositional.py)
- [robosuite/models/robots/manipulators/__init__.py](robosuite/models/robots/manipulators/__init__.py)
- [robosuite/models/robots/manipulators/manipulator_model.py](robosuite/models/robots/manipulators/manipulator_model.py)
- [robosuite/models/robots/manipulators/panda_robot.py](robosuite/models/robots/manipulators/panda_robot.py)
- [robosuite/robots/__init__.py](robosuite/robots/__init__.py)
- [robosuite/robots/fixed_base_robot.py](robosuite/robots/fixed_base_robot.py)
- [robosuite/robots/legged_robot.py](robosuite/robots/legged_robot.py)
- [robosuite/robots/robot.py](robosuite/robots/robot.py)
- [robosuite/robots/wheeled_robot.py](robosuite/robots/wheeled_robot.py)
- [tests/test_robots/test_all_robots.py](tests/test_robots/test_all_robots.py)

</details>



The Controller System in robosuite provides a hierarchical architecture for translating high-level action commands into low-level joint torques that control simulated robots. This document explains the design, components, and workflow of the controller system, including both composite controllers and part controllers.

For information about the Robot System that uses these controllers, see [Robot System](#3). For details about specific part controllers, see [Part Controllers](#4.1).

## Controller Architecture Overview

The robosuite controller architecture employs a hierarchical design with two main types of controllers:

1. **Composite Controllers**: High-level controllers that orchestrate multiple body part controllers
2. **Part Controllers**: Low-level controllers that handle specific robot parts (arms, grippers, base, etc.)

This architecture allows for flexible composition of control strategies for different robot types, from fixed-base manipulators to mobile robots and humanoids.

Diagram: Hierarchical Controller System Architecture

```mermaid
graph TB
    subgraph "Action Input"
        USER_ACTION[User Action]
    end
    
    subgraph "Composite Controller Layer"
        COMP_FACTORY[composite_controller_factory]
        BASIC[CompositeController BASIC]
        WHOLE_BODY[WholeBodyIK WHOLE_BODY_IK]
        HYBRID[HybridMobileBase HYBRID_MOBILE_BASE]
    end
    
    subgraph "Part Controller Layer"
        PART_FACTORY[controller_factory]
        ARM_CTRL[Arm Controllers OSC_POSE OSC_POSITION IK_POSE]
        JOINT_CTRL[Joint Controllers JOINT_POSITION JOINT_VELOCITY JOINT_TORQUE]
        GRIPPER_CTRL[Gripper Controllers GRIP]
        BASE_CTRL[Base Controllers]
    end
    
    subgraph "Robot Execution"
        ROBOT_CTRL[Robot.control]
        SIM_CTRL[sim.data.ctrl]
        MUJOCO[MuJoCo Simulation]
    end
    
    USER_ACTION --> COMP_FACTORY
    COMP_FACTORY --> BASIC
    COMP_FACTORY --> WHOLE_BODY
    COMP_FACTORY --> HYBRID
    
    BASIC --> PART_FACTORY
    WHOLE_BODY --> PART_FACTORY
    HYBRID --> PART_FACTORY
    
    PART_FACTORY --> ARM_CTRL
    PART_FACTORY --> JOINT_CTRL
    PART_FACTORY --> GRIPPER_CTRL
    PART_FACTORY --> BASE_CTRL
    
    ARM_CTRL --> ROBOT_CTRL
    JOINT_CTRL --> ROBOT_CTRL
    GRIPPER_CTRL --> ROBOT_CTRL
    BASE_CTRL --> ROBOT_CTRL
    
    ROBOT_CTRL --> SIM_CTRL
    SIM_CTRL --> MUJOCO
```

Sources: [robosuite/controllers/composite/__init__.py:1-20](), [robosuite/controllers/parts/controller_factory.py:145-159](), [robosuite/robots/robot.py:492-503]()

## Composite Controllers

Composite controllers act as orchestrators that manage multiple part controllers to control the entire robot. They handle action space splitting, goal setting, and coordination between different robot parts.

### Types of Composite Controllers

1. **CompositeController (BASIC)**: The default composite controller that independently passes actions to each part controller
2. **WholeBodyIK (WHOLE_BODY_IK)**: Uses inverse kinematics to convert end-effector targets to joint positions  
3. **HybridMobileBase (HYBRID_MOBILE_BASE)**: Specialized for controlling robots with mobile bases

### Controller Registration and Factory

Composite controllers are created through the `composite_controller_factory` function defined in [robosuite/controllers/composite/__init__.py:7-19]():

```mermaid
graph TD
    FACTORY[composite_controller_factory] --> TYPE_CHECK{"type parameter"}
    TYPE_CHECK -->|"BASIC"| BASIC_CTRL[CompositeController]
    TYPE_CHECK -->|"WHOLE_BODY_IK"| WB_CTRL[WholeBodyIK]
    TYPE_CHECK -->|"HYBRID_MOBILE_BASE"| HYBRID_CTRL[HybridMobileBase]
    TYPE_CHECK -->|"Other"| REG_DICT[REGISTERED_COMPOSITE_CONTROLLERS_DICT]
    
    BASIC_CTRL --> LOAD_CONFIG[load_controller_config]
    WB_CTRL --> LOAD_CONFIG
    HYBRID_CTRL --> LOAD_CONFIG
    REG_DICT --> LOAD_CONFIG
    
    LOAD_CONFIG --> INSTANCE[Controller Instance]
```

The factory function takes parameters `sim`, `robot_model`, and `grippers` to initialize the appropriate composite controller class.

Sources: [robosuite/controllers/composite/__init__.py:7-19](), [robosuite/controllers/composite/composite_controller.py:1-2]()

## Part Controllers

Part controllers handle specific robot parts like arms, grippers, base, torso, etc. They convert high-level commands into joint torques. The `controller_factory` function in [robosuite/controllers/parts/controller_factory.py:145-159]() routes to specialized factory functions based on the part name.

### Controller Factory Routing

```mermaid
graph TD
    CONTROLLER_FACTORY[controller_factory] --> PART_CHECK{"part_name"}
    PART_CHECK -->|"right, left"| ARM_FACTORY[arm_controller_factory]
    PART_CHECK -->|"right_gripper, left_gripper"| GRIPPER_FACTORY[gripper_controller_factory]
    PART_CHECK -->|"base"| BASE_FACTORY[mobile_base_controller_factory]
    PART_CHECK -->|"torso"| TORSO_FACTORY[torso_controller_factory]
    PART_CHECK -->|"head"| HEAD_FACTORY[head_controller_factory]
    PART_CHECK -->|"legs"| LEGS_FACTORY[legs_controller_factory]
    
    ARM_FACTORY --> ARM_CONTROLLERS[OperationalSpaceController InverseKinematicsController JointControllers]
    GRIPPER_FACTORY --> GRIPPER_CONTROLLERS[SimpleGripController JointPositionController]
    BASE_FACTORY --> BASE_CONTROLLERS[MobileBaseJointVelocityController]
    TORSO_FACTORY --> TORSO_CONTROLLERS[JointVelocityController JointPositionController]
    HEAD_FACTORY --> HEAD_CONTROLLERS[JointVelocityController JointPositionController]
    LEGS_FACTORY --> LEGS_CONTROLLERS[JointPositionController JointTorqueController]
```

### Controller Types by Body Part

| Body Part | Available Controllers | Factory Function |
|-----------|----------------------|------------------|
| Arm (`right`, `left`) | `OSC_POSE`, `OSC_POSITION`, `JOINT_POSITION`, `JOINT_VELOCITY`, `JOINT_TORQUE`, `IK_POSE` | `arm_controller_factory` |
| Gripper (`right_gripper`, `left_gripper`) | `GRIP`, `JOINT_POSITION` | `gripper_controller_factory` |
| Base (`base`) | `JOINT_VELOCITY` | `mobile_base_controller_factory` |
| Torso (`torso`) | `JOINT_POSITION`, `JOINT_VELOCITY` | `torso_controller_factory` |
| Head (`head`) | `JOINT_POSITION`, `JOINT_VELOCITY` | `head_controller_factory` |
| Legs (`legs`) | `JOINT_POSITION`, `JOINT_TORQUE` | `legs_controller_factory` |

### Operational Space Controllers (OSC)

OSC controllers use the operational space formulation to control the robot's end-effector in Cartesian space:

- **OSC_POSE**: Creates `OperationalSpaceController` with `control_ori=True` for both position and orientation control
- **OSC_POSITION**: Creates `OperationalSpaceController` with `control_ori=False` for position-only control

### Joint-Space Controllers

Joint-space controllers directly control the robot's joints using generic controllers:

- **JOINT_POSITION**: Uses `JointPositionController` for PD control
- **JOINT_VELOCITY**: Uses `JointVelocityController` for P control  
- **JOINT_TORQUE**: Uses `JointTorqueController` for direct torque control

### Gripper Controllers

- **GRIP**: Uses `SimpleGripController` for binary open/close control
- **JOINT_POSITION**: Uses `JointPositionController` for precise joint control

Sources: [robosuite/controllers/parts/controller_factory.py:145-231](), [robosuite/controllers/parts/controller_factory.py:73-142](), [robosuite/controllers/parts/controller_factory.py:162-168]()

## Controller Configuration System

Controller configurations are defined in JSON files and loaded at runtime. The `load_composite_controller_config` function in [robosuite/controllers/composite/composite_controller_factory.py:73-138]() handles loading configurations from various sources.

Diagram: Controller Configuration Loading Flow

```mermaid
flowchart TD
    SUITE_MAKE[suite.make] --> ROBOT_INIT[Robot.__init__]
    ROBOT_INIT --> LOAD_CONFIG[load_composite_controller_config]
    LOAD_CONFIG --> CONFIG_SOURCE{"Config Source?"}
    
    CONFIG_SOURCE -->|"controller=None robot=specified"| DEFAULT_PATH[Default Robot Config controllers/config/robots/default_robotname.json]
    CONFIG_SOURCE -->|"controller=path.json"| CUSTOM_PATH[Custom JSON File Path]
    CONFIG_SOURCE -->|"controller=name"| STANDARD_PATH[Standard Config controllers/config/default/composite/name.json]
    
    DEFAULT_PATH --> VALIDATE[validate_composite_controller_config]
    CUSTOM_PATH --> VALIDATE
    STANDARD_PATH --> VALIDATE
    
    VALIDATE --> PROCESS_PARTS[Process body_parts Dictionary]
    PROCESS_PARTS --> FINAL_CONFIG[Final Controller Config]
    
    ROBOT_INIT --> LOAD_CONTROLLER[Robot._load_controller]
    FINAL_CONFIG --> LOAD_CONTROLLER
    LOAD_CONTROLLER --> COMP_FACTORY[composite_controller_factory]
    COMP_FACTORY --> CONTROLLER_INSTANCE[Composite Controller Instance]
    CONTROLLER_INSTANCE --> LOAD_PART_CONFIG[composite_controller.load_controller_config]
    FINAL_CONFIG --> LOAD_PART_CONFIG
```

### Configuration File Structure

The `validate_composite_controller_config` function requires specific top-level keys: `type` and `body_parts`. The configuration structure follows this pattern:

```
{
    "type": "BASIC",
    "body_parts": {
        "right": {
            "type": "OSC_POSE",
            "input_max": 1,
            "input_min": -1,
            "output_max": [...],
            "output_min": [...],
            "kp": 150,
            "damping_ratio": 1,
            ...
            "gripper": {
                "type": "GRIP",
                ...
            }
        },
        "base": { ... },
        "torso": { ... }
    }
}
```

### Legacy Configuration Support  

The `refactor_composite_controller_config` function in [robosuite/controllers/composite/composite_controller_factory.py:40-70]() provides backward compatibility by converting older part controller configurations to the new composite controller format.

Sources: [robosuite/controllers/composite/composite_controller_factory.py:73-138](), [robosuite/controllers/composite/composite_controller_factory.py:13-20](), [robosuite/robots/robot.py:69-72]()

### Configuration Structure

A typical composite controller configuration has this structure:

```
{
    "type": "BASIC",
    "body_parts": {
        "right": {
            "type": "OSC_POSE",
            "input_max": 1,
            "input_min": -1,
            "output_max": [...],
            "output_min": [...],
            "kp": 150,
            "damping_ratio": 1,
            ...
            "gripper": {
                "type": "GRIP",
                ...
            }
        },
        "left": { ... },
        "torso": { ... },
        "base": { ... }
    }
}
```

Sources: [docs/modules/controllers.rst:45-86](), [robosuite/controllers/config/robots/default_panda_dex.json:1-30]()

## Controller Integration with Robot Types

The controller system integrates with different robot types through the robot class hierarchy. Each robot type implements its own `_load_controller` method to load appropriate controllers for its body parts.

Diagram: Robot-Controller Integration Class Hierarchy

```mermaid
classDiagram
    Robot <|-- FixedBaseRobot
    Robot <|-- MobileRobot
    MobileRobot <|-- WheeledRobot
    MobileRobot <|-- LeggedRobot
    
    class Robot {
        +composite_controller
        +part_controller_config
        +composite_controller_config
        +_load_controller()*
        +control(action, policy_step)
        +_load_arm_controllers()
        +_postprocess_part_controller_config()
        +enable_parts()
    }
    
    class FixedBaseRobot {
        +_load_controller()
        +control(action, policy_step)
        +setup_references()
    }
    
    class MobileRobot {
        +_load_base_controller()
        +_load_torso_controller()
        +_load_head_controller()
        +has_part(part_name)
    }
    
    class WheeledRobot {
        +_load_controller()
        +control(action, policy_step)
    }
    
    class LeggedRobot {
        +_load_controller()
        +_load_leg_controllers()
        +control(action, policy_step)
        +is_legs_actuated
    }
```

### Controller Loading Process by Robot Type

Each robot type follows a specific pattern in its `_load_controller` implementation:

| Robot Type | Controllers Loaded | Method Calls |
|------------|-------------------|--------------|
| `FixedBaseRobot` | Arms, Grippers | `_load_arm_controllers()` |
| `WheeledRobot` | Arms, Grippers, Base, Torso, Head | `_load_arm_controllers()`, `_load_base_controller()`, `_load_torso_controller()`, `_load_head_controller()` |
| `LeggedRobot` | Arms, Grippers, Base, Torso, Head, Legs | `_load_arm_controllers()`, `_load_base_controller()`, `_load_torso_controller()`, `_load_head_controller()`, `_load_leg_controllers()` |

### Robot Part Detection

The `MobileRobot` class provides `has_part` method to check if a robot has specific body parts based on actuator availability. This is used to conditionally load controllers.

Sources: [robosuite/robots/robot.py:22-298](), [robosuite/robots/fixed_base_robot.py:41-60](), [robosuite/robots/wheeled_robot.py:42-67](), [robosuite/robots/legged_robot.py:83-111]()

### Controller Loading Implementation Details

Each robot type implements its own `_load_controller()` method following a consistent pattern:

1. **Create Composite Controller**: Call `composite_controller_factory` with robot type from `composite_controller_config.get("type", "BASIC")`
2. **Load Part Controllers**: Call part-specific loading methods (`_load_arm_controllers`, `_load_base_controller`, etc.)
3. **Process Configuration**: Call `_postprocess_part_controller_config()` to merge composite and part configurations
4. **Initialize Controller**: Call `composite_controller.load_controller_config()` with processed configuration
5. **Enable Parts**: Call `enable_parts()` to activate controller parts

Example implementation pattern from `FixedBaseRobot._load_controller()`:

```python
self.composite_controller = composite_controller_factory(
    type=self.composite_controller_config.get("type", "BASIC"),
    sim=self.sim,
    robot_model=self.robot_model,
    grippers={self.get_gripper_name(arm): self.gripper[arm] for arm in self.arms}
)
self._load_arm_controllers()
self._postprocess_part_controller_config()
self.composite_controller.load_controller_config(
    self.part_controller_config,
    self.composite_controller_config.get("composite_controller_specific_configs", {})
)
self.enable_parts()
```

Sources: [robosuite/robots/fixed_base_robot.py:41-60](), [robosuite/robots/wheeled_robot.py:42-67](), [robosuite/robots/legged_robot.py:83-111]()

## Controller Action Flow

The controller action flow illustrates how high-level actions are processed through the hierarchical controller system to produce joint torques.

Diagram: Controller Action Processing Sequence

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Robot as Robot  
    participant CC as CompositeController
    participant PC as PartController
    participant Sim as MjSim
    
    Env->>Robot: control(action, policy_step)
    Robot->>CC: update_state()
    Robot->>CC: set_goal(action) 
    Robot->>CC: run_controller(_enabled_parts)
    CC->>PC: update_state()
    CC->>PC: set_goal(part_action)
    CC->>PC: run_controller()
    PC-->>CC: applied_action
    CC-->>Robot: applied_action_dict
    
    loop For each part_name, applied_action
        Robot->>Robot: Clip to actuator_ctrlrange
        Robot->>Sim: sim.data.ctrl[actuator_indexes] = applied_action
    end
    
    alt policy_step == True
        Robot->>Robot: Update recent_qpos buffer
        Robot->>Robot: Update recent_actions buffer  
        Robot->>Robot: Update recent_torques buffer
        Robot->>Robot: Update arm-specific buffers
    end
```

### Key Control Methods

The control flow is primarily handled by these methods across the robot hierarchy:

1. **`Robot.control(action, policy_step)`**: Main entry point that validates action dimensions and coordinates controller execution
2. **`CompositeController.update_state()`**: Updates internal state based on current simulation state  
3. **`CompositeController.set_goal(action)`**: Sets target commands for all enabled parts
4. **`CompositeController.run_controller(enabled_parts)`**: Executes part controllers and returns applied actions
5. **Actuator Control**: Final step applies torques to `sim.data.ctrl` with proper clipping to `actuator_ctrlrange`

The `policy_step` parameter determines whether to update internal state buffers for proprioceptive feedback.

Sources: [robosuite/robots/robot.py:492-503](), [robosuite/robots/fixed_base_robot.py:121-153](), [robosuite/robots/wheeled_robot.py:96-128](), [robosuite/robots/legged_robot.py:158-192]()

### Actuator Control and Reference Mapping

The robot classes maintain mapping dictionaries to efficiently apply controller outputs to the simulation:

- **`_ref_actuators_indexes_dict`**: Maps part names to MuJoCo actuator indices
- **`_ref_joints_indexes_dict`**: Maps part names to joint indices
- **`actuator_ctrlrange`**: Provides min/max limits for actuator commands

Each robot type populates these mappings in `setup_references()` method during initialization. The control loop then uses these mappings to apply part controller outputs to the correct actuators.

For `LeggedRobot`, additional gear scaling is applied: `applied_action / actuator_gears` before clipping to control range.

Sources: [robosuite/robots/robot.py:492-503](), [robosuite/robots/fixed_base_robot.py:149-153](), [robosuite/robots/legged_robot.py:185-192]()

## Using the Controller System

### Loading Controller Configurations

Controllers can be loaded using the `load_composite_controller_config` function with different approaches:

```python
# Load default robot-specific controller
from robosuite.controllers import load_composite_controller_config
config = load_composite_controller_config(robot="Panda")

# Load standard controller by name
config = load_composite_controller_config(controller="BASIC")

# Load custom controller from file path
config = load_composite_controller_config(controller="/path/to/custom_controller.json")
```

### Creating an Environment with a Specific Controller

```python
import robosuite as suite

# Load the desired controller config
config = load_composite_controller_config(controller="WHOLE_BODY_IK")

# Create environment with specified controller
env = suite.make(
    "Lift",
    robots="Panda",
    controller_configs=config,
    has_renderer=True,
    control_freq=20
)
```

### Legacy Part Controller Configuration

For backward compatibility, part controller configurations can be automatically converted using `refactor_composite_controller_config`:

```python
from robosuite.controllers.composite.composite_controller_factory import refactor_composite_controller_config
from robosuite import load_part_controller_config

# Load old-style part controller
arm_controller_config = load_part_controller_config(default_controller="OSC_POSE")

# Convert to new composite controller format
options["controller_configs"] = refactor_composite_controller_config(
    arm_controller_config, robot="Panda", arms=["right", "left"]
)
```

### Testing Controllers

The `demo_control.py` script demonstrates systematic controller testing by exercising each action dimension:

- Tests individual controller action dimensions sequentially
- Supports different controller types with appropriate test parameters
- Uses `controller_settings` dictionary to define action dimensions and test values for each controller type

Sources: [robosuite/controllers/composite/composite_controller_factory.py:73-138](), [robosuite/demos/demo_control.py:96-103](), [robosuite/demos/demo_control.py:105-118]()

## Summary

The Controller System in robosuite provides a flexible and modular architecture for controlling robots in simulation. The two-level hierarchy of composite controllers and part controllers allows for controlling various robot types with different control strategies.

Key features of the controller system include:

1. Composite controllers for orchestrating multiple part controllers
2. Part controllers for specific robot parts with different control strategies
3. Configuration system for customizing controller behavior
4. Integration with different robot types
5. Efficient action processing flow

Understanding this system is essential for effectively using robosuite for robot simulation and control.

---

