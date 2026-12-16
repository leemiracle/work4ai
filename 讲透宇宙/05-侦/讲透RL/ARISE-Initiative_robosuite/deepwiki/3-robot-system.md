<!-- source: DeepWiki mcp.deepwiki.com · repo ARISE-Initiative/robosuite · page 3 Robot System · fetched 2026-11-13 -->

# Robot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/algorithms/sim2real.md](docs/algorithms/sim2real.md)
- [docs/images/robots_module_v15.png](docs/images/robots_module_v15.png)
- [docs/modeling/robot_model.rst](docs/modeling/robot_model.rst)
- [docs/modules/robots.rst](docs/modules/robots.rst)
- [docs/simulation/robot.rst](docs/simulation/robot.rst)
- [robosuite/controllers/composite/__init__.py](robosuite/controllers/composite/__init__.py)
- [robosuite/robots/fixed_base_robot.py](robosuite/robots/fixed_base_robot.py)
- [robosuite/robots/legged_robot.py](robosuite/robots/legged_robot.py)
- [robosuite/robots/robot.py](robosuite/robots/robot.py)
- [robosuite/robots/wheeled_robot.py](robosuite/robots/wheeled_robot.py)

</details>



This document provides a comprehensive overview of robosuite's robot class hierarchy, models, and instantiation system. The robot system serves as the central abstraction for representing physical robots in simulation, handling everything from model loading to control execution. For information about specific robot base classes, see [Robot Base Classes](#3.1). For details about robot models and registration, see [Robot Models](#3.2). For custom robot composition examples, see [Compositional Robots](#3.3). For gripper-specific information, see [Grippers](#3.4).

## Robot Class Hierarchy

The robot system is built around a hierarchical class structure that separates concerns between robot types, models, and control interfaces.

### Robot Class Architecture

```mermaid
graph TB
    subgraph "Base Classes"
        Robot["Robot<br/>(robot.py)"]
    end
    
    subgraph "Robot Types"
        FixedBase["FixedBaseRobot<br/>(fixed_base_robot.py)"]
        Mobile["MobileRobot<br/>(mobile_robot.py)"]
    end
    
    subgraph "Mobile Robot Subtypes"  
        Wheeled["WheeledRobot<br/>(wheeled_robot.py)"]
        Legged["LeggedRobot<br/>(legged_robot.py)"]
    end
    
    subgraph "Key Components"
        RobotModel["RobotModel<br/>create_robot()"]
        CompositeController["CompositeController<br/>composite_controller_factory()"]
        GripperModel["GripperModel<br/>gripper_factory()"]
        BaseModel["RobotBaseModel<br/>robot_base_factory()"]
    end
    
    Robot --> FixedBase
    Robot --> Mobile
    Mobile --> Wheeled  
    Mobile --> Legged
    
    Robot --> RobotModel
    Robot --> CompositeController
    Robot --> GripperModel
    Robot --> BaseModel
```

Sources: [robosuite/robots/robot.py:22-53](), [robosuite/robots/fixed_base_robot.py:12-15](), [robosuite/robots/wheeled_robot.py:13-16](), [robosuite/robots/legged_robot.py:17-20]()

The `Robot` class defines the core interface and shared functionality, while subclasses implement mobility-specific behavior. The `FixedBaseRobot` class represents traditional manipulators with static bases, while `MobileRobot` and its subclasses handle robots with mobile capabilities.

### Robot Instantiation and Composition

```mermaid
graph LR
    subgraph "Factory Methods"
        create_robot["create_robot()<br/>(robot_model.py)"]
        gripper_factory["gripper_factory()<br/>(gripper_model.py)"]
        robot_base_factory["robot_base_factory()<br/>(robot_base_model.py)"]
        composite_controller_factory["composite_controller_factory()<br/>(composite/__init__.py)"]
    end
    
    subgraph "Registration Systems"
        REGISTERED_ROBOTS["REGISTERED_ROBOTS<br/>(robot_model.py)"]
        ROBOT_CLASS_MAPPING["ROBOT_CLASS_MAPPING<br/>(__init__.py)"]
    end
    
    subgraph "Robot Instance"
        robot_instance["Robot Instance"]
        robot_model["robot_model"]
        gripper["gripper[arm]"]
        base["robot_model.base"]
        controller["composite_controller"]
    end
    
    create_robot --> robot_model
    gripper_factory --> gripper
    robot_base_factory --> base
    composite_controller_factory --> controller
    
    REGISTERED_ROBOTS --> create_robot
    ROBOT_CLASS_MAPPING --> robot_instance
    
    robot_model --> robot_instance
    gripper --> robot_instance
    base --> robot_instance
    controller --> robot_instance
```

Sources: [robosuite/robots/robot.py:165-175](), [robosuite/robots/robot.py:180-215](), [robosuite/controllers/composite/__init__.py:7-19]()

## Key Components

### Robot Model System

The robot model system separates the physical robot definition from the simulation instance. Each robot type is registered in `REGISTERED_ROBOTS` and instantiated through the `create_robot()` factory function.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `RobotModel` | Base robot physical definition | `load_model()`, `add_base()`, `add_gripper()` |
| `ManipulatorModel` | Armed robots with grippers | `eef_name`, `default_gripper` |
| `REGISTERED_ROBOTS` | Robot type registry | Maps robot names to model classes |

Sources: [robosuite/models/robots/robot_model.py:14](), [robosuite/robots/robot.py:165]()

### Control Integration

The robot system integrates with the controller hierarchy through the `CompositeController` interface, which coordinates control across multiple robot parts.

```mermaid
graph TB
    subgraph "Robot Control Flow"
        action["User Action"]
        robot_control["Robot.control()"]
        composite_controller["composite_controller"]
        
        subgraph "Part Controllers"
            arm_controllers["Arm Controllers"]
            gripper_controllers["Gripper Controllers"] 
            base_controllers["Base Controllers"]
        end
        
        actuator_commands["MuJoCo Actuator Commands"]
    end
    
    action --> robot_control
    robot_control --> composite_controller
    composite_controller --> arm_controllers
    composite_controller --> gripper_controllers
    composite_controller --> base_controllers
    arm_controllers --> actuator_commands
    gripper_controllers --> actuator_commands
    base_controllers --> actuator_commands
```

Sources: [robosuite/robots/robot.py:492-503](), [robosuite/robots/fixed_base_robot.py:121-153]()

The `control()` method serves as the main entry point, taking high-level actions and converting them to low-level actuator commands through the controller hierarchy.

### Multi-Arm Support

The robot system natively supports multi-arm configurations through the `arms` property and arm-specific data structures.

```python
# Key multi-arm data structures
self.arms = REGISTERED_ROBOTS[robot_type].arms  # ["right", "left"]
self.gripper = self._input2dict(None)           # {arm: gripper_instance}
self.eef_rot_offset = self._input2dict(None)    # {arm: rotation_offset}
```

Sources: [robosuite/robots/robot.py:66](), [robosuite/robots/robot.py:76-86](), [robosuite/robots/robot.py:538-555]()

The `_input2dict()` helper method converts single values or lists into arm-specific dictionaries, enabling consistent handling of both single-arm and dual-arm robots.

### Observable System Integration

Robots provide sensor data through the observable system, with automatic generation of proprioceptive and end-effector sensors.

| Observable Type | Data Source | Example Names |
|-----------------|-------------|---------------|
| Joint states | `sim.data.qpos`, `sim.data.qvel` | `robot0_joint_pos`, `robot0_joint_vel` |
| End-effector | Site and body transforms | `robot0_eef_pos`, `robot0_eef_quat` |
| Gripper states | Gripper joint positions | `robot0_gripper_qpos` |
| Force/torque | Force sensors | Accessed via `ee_force`, `ee_torque` |

Sources: [robosuite/robots/robot.py:330-390](), [robosuite/robots/robot.py:392-480]()

### Initialization and Reset Process

Robot initialization follows a multi-stage process coordinated between model loading, reference setup, and controller initialization.

```mermaid
graph TD
    subgraph "Robot Lifecycle"
        init["Robot.__init__()"]
        load_model["load_model()"]
        reset_sim["reset_sim(sim)"]
        setup_references["setup_references()"]
        reset["reset()"]
        
        subgraph "Reset Substeps"
            load_controller["_load_controller()"]
            setup_observables["setup_observables()"]
            init_buffers["Initialize Buffers"]
        end
    end
    
    init --> load_model
    load_model --> reset_sim
    reset_sim --> setup_references
    setup_references --> reset
    reset --> load_controller
    reset --> setup_observables
    reset --> init_buffers
```

Sources: [robosuite/robots/robot.py:234-298](), [robosuite/robots/robot.py:161-224](), [robosuite/robots/robot.py:300-328]()

The initialization process ensures that robot models are loaded, simulation references are established, and controllers are properly configured before the robot can be used in the environment.

---

