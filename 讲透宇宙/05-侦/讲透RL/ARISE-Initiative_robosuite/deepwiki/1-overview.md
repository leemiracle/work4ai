<!-- source: DeepWiki mcp.deepwiki.com · repo ARISE-Initiative/robosuite · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update-pypi.yaml](.github/workflows/update-pypi.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [docs/basicusage.md](docs/basicusage.md)
- [docs/changelog.md](docs/changelog.md)
- [docs/index.rst](docs/index.rst)
- [docs/modules/controllers.rst](docs/modules/controllers.rst)
- [requirements.txt](requirements.txt)
- [robosuite/__init__.py](robosuite/__init__.py)
- [robosuite/controllers/config/default/composite/whole_body_mink_ik.json](robosuite/controllers/config/default/composite/whole_body_mink_ik.json)
- [robosuite/renderers/context/egl_context.py](robosuite/renderers/context/egl_context.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the **robosuite** simulation framework, a modular platform built on MuJoCo for robot learning research. robosuite enables researchers to create, customize, and benchmark robotic manipulation tasks with diverse robot embodiments, from single-arm manipulators to humanoid robots.

The framework serves as both a standardized benchmark suite and a flexible development platform for robotics research. For specific installation instructions, see [Installation](#1.1). For immediate usage examples, see [Basic Usage](#1.2).

Sources: [setup.py:34](), [README.md:22-28]()

## System Architecture

The robosuite framework consists of four primary subsystems that work together to provide a complete robot simulation platform:

```mermaid
graph TB
    subgraph "Core Simulation Framework"
        ENV["Environment System<br/>MujocoEnv → RobotEnv → ManipulationEnv"]
        ROBOT["Robot System<br/>Robot classes, RobotModel hierarchy"]
        CTRL["Controller System<br/>CompositeController + PartControllers"]
        PHYSICS["MuJoCo Physics Engine<br/>Simulation backend"]
    end
    
    subgraph "Human Interaction"
        DEVICES["Input Devices<br/>Keyboard, SpaceMouse, DualSense"]
        DEMO["Demo Collection<br/>collect_human_demonstrations.py"]
        TELEOP["Teleoperation Pipeline"]
    end
    
    subgraph "Data & Integration"
        WRAPPERS["Environment Wrappers<br/>GymWrapper, DataCollectionWrapper"]
        UTILS["Utilities<br/>mjcf_utils, observables"]
        EXPORT["Export Systems<br/>USD, Video, HDF5"]
    end
    
    subgraph "Package Infrastructure"
        MAKE["robosuite.make<br/>Environment factory"]
        INIT["Package Interface<br/>__init__.py exports"]
        CI["CI/CD & Testing<br/>GitHub Actions, pytest"]
    end
    
    ENV --> ROBOT
    ENV --> CTRL
    ENV --> PHYSICS
    ROBOT --> CTRL
    
    DEVICES --> DEMO
    DEVICES --> TELEOP
    TELEOP --> ENV
    DEMO --> ENV
    
    ENV --> WRAPPERS
    WRAPPERS --> UTILS
    ENV --> EXPORT
    
    MAKE --> ENV
    INIT --> MAKE
    CI --> INIT
```

Sources: [robosuite/__init__.py:1-26](), [README.md:32-41](), [setup.py:14-16]()

## Core Code Entities

The framework's modular design centers around key Python classes and factory functions that users interact with directly:

```mermaid
graph TD
    subgraph "Entry Points"
        MAKE_FUNC["robosuite.make()"]
        LOAD_CTRL["load_composite_controller_config()"]
        LOAD_PART["load_part_controller_config()"]
    end
    
    subgraph "Environment Hierarchy"
        MUJOCO_ENV["MujocoEnv<br/>Base simulation class"]
        ROBOT_ENV["RobotEnv<br/>Robot management"]
        MANIP_ENV["ManipulationEnv<br/>Task-specific logic"]
        TASK_ENVS["Lift, Stack, NutAssembly<br/>PickPlace, Door, Wipe, etc."]
    end
    
    subgraph "Robot System"
        ROBOT_CLASS["Robot<br/>Base robot interface"]
        ROBOT_MODEL["RobotModel<br/>MJCF model definition"]
        ALL_ROBOTS["ALL_ROBOTS<br/>Registry dict"]
        ROBOT_FACTORY["ROBOT_CLASS_MAPPING<br/>Factory dict"]
    end
    
    subgraph "Controller System"
        COMPOSITE["CompositeController<br/>Whole-robot control"]
        PART_CTRL["PartController<br/>Body-part control"]
        ALL_COMPOSITE["ALL_COMPOSITE_CONTROLLERS"]
        ALL_PART["ALL_PART_CONTROLLERS"]
    end
    
    subgraph "Device System"
        DEVICE_BASE["Device<br/>Base input class"]
        KEYBOARD["Keyboard"]
        SPACEMOUSE["SpaceMouse"]
        DUALSENSE["DualSense"]
    end
    
    MAKE_FUNC --> MUJOCO_ENV
    MUJOCO_ENV --> ROBOT_ENV
    ROBOT_ENV --> MANIP_ENV
    MANIP_ENV --> TASK_ENVS
    
    LOAD_CTRL --> ALL_COMPOSITE
    LOAD_PART --> ALL_PART
    ALL_COMPOSITE --> COMPOSITE
    ALL_PART --> PART_CTRL
    
    ROBOT_ENV --> ALL_ROBOTS
    ALL_ROBOTS --> ROBOT_FACTORY
    ROBOT_FACTORY --> ROBOT_CLASS
    ROBOT_CLASS --> ROBOT_MODEL
    
    DEVICE_BASE --> KEYBOARD
    DEVICE_BASE --> SPACEMOUSE
    DEVICE_BASE --> DUALSENSE
```

Sources: [robosuite/__init__.py:1](), [robosuite/__init__.py:17-24](), [robosuite/environments/base.py](), [robosuite/robots/__init__.py](), [robosuite/controllers/__init__.py]()

## Key Capabilities

### Standardized Manipulation Tasks

robosuite provides a suite of benchmark environments accessible through the `robosuite.make()` function:

| Environment Class | Task Description | Robot Compatibility |
|-------------------|------------------|-------------------|
| `Lift` | Single-object lifting | Single-arm robots |
| `Stack` | Block stacking | Single-arm robots |
| `NutAssembly` | Precision assembly | Single-arm robots |
| `TwoArmLift` | Collaborative lifting | Dual-arm robots |
| `Door` | Door opening | Single/dual-arm robots |
| `Wipe` | Surface cleaning | Single-arm robots |

Sources: [robosuite/__init__.py:4-14](), [robosuite/environments/manipulation/]()

### Robot Embodiment Support

The framework supports diverse robot types through a hierarchical class system:

```mermaid
graph TD
    ROBOT["Robot<br/>Base interface"]
    FIXED["FixedBaseRobot<br/>Stationary manipulators"]
    MOBILE["MobileRobot<br/>Mobile platforms"]
    WHEELED["WheeledRobot<br/>Ground mobility"]
    LEGGED["LeggedRobot<br/>Walking robots"]
    
    PANDA["Panda<br/>7-DOF arm"]
    UR5E["UR5e<br/>6-DOF arm"]
    TIAGO["Tiago<br/>Mobile manipulator"]
    GR1["GR1<br/>Humanoid robot"]
    
    ROBOT --> FIXED
    ROBOT --> MOBILE
    MOBILE --> WHEELED
    MOBILE --> LEGGED
    
    FIXED --> PANDA
    FIXED --> UR5E
    WHEELED --> TIAGO
    LEGGED --> GR1
```

Sources: [robosuite/robots/robot.py](), [robosuite/robots/__init__.py](), [README.md:28]()

### Controller Architecture

The framework uses a two-tier controller system where `CompositeController` instances coordinate multiple `PartController` instances:

| Controller Type | Control Space | Action Dimensions |
|----------------|---------------|-------------------|
| `JOINT_TORQUE` | Joint torques | n (num joints) |
| `JOINT_VELOCITY` | Joint velocities | n (num joints) |
| `JOINT_POSITION` | Joint positions | n (num joints) |
| `OSC_POSE` | End-effector pose | 6 (position + orientation) |
| `OSC_POSITION` | End-effector position | 3 (xyz position) |
| `WHOLE_BODY_IK` | Multi-target IK | Variable |

Sources: [robosuite/__init__.py:17-22](), [docs/modules/controllers.rst:90-108]()

### Human Interaction Pipeline

The teleoperation system uses the `Device` base class to abstract different input modalities:

```mermaid
graph LR
    INPUT["Human Input"]
    DEVICE["Device.input2action()"]
    ACTION["Action Dictionary"]
    ROBOT["Robot.control()"]
    MJSIM["MuJoCo Simulation"]
    
    KEYBOARD["Keyboard Device"]
    SPACEMOUSE["SpaceMouse Device"] 
    DUALSENSE["DualSense Device"]
    MJGUI["MJGUI Device"]
    
    INPUT --> KEYBOARD
    INPUT --> SPACEMOUSE
    INPUT --> DUALSENSE
    INPUT --> MJGUI
    
    KEYBOARD --> DEVICE
    SPACEMOUSE --> DEVICE
    DUALSENSE --> DEVICE
    MJGUI --> DEVICE
    
    DEVICE --> ACTION
    ACTION --> ROBOT
    ROBOT --> MJSIM
```

Sources: [robosuite/devices/](), [README.md:37]()

## Package Structure

The robosuite package follows a modular organization with clear separation of concerns:

| Module | Purpose | Key Exports |
|--------|---------|-------------|
| `robosuite.environments` | Task definitions | `ALL_ENVIRONMENTS`, task classes |
| `robosuite.robots` | Robot implementations | `ALL_ROBOTS`, robot classes |
| `robosuite.controllers` | Control systems | `ALL_PART_CONTROLLERS`, `ALL_COMPOSITE_CONTROLLERS` |
| `robosuite.models` | MJCF model definitions | Gripper models, robot models |
| `robosuite.devices` | Input device support | Device classes |
| `robosuite.wrappers` | Environment extensions | `GymWrapper`, data collection |
| `robosuite.utils` | Shared utilities | `mjcf_utils`, observables |

The main entry point `robosuite.make()` serves as a factory function that instantiates environments with specified robots and controllers.

Sources: [robosuite/__init__.py:1-35](), [setup.py:15-16](), [MANIFEST.in:1-4]()

## Dependencies and Platform Support

robosuite requires Python 3+ and depends on several key libraries:

- **MuJoCo** (≥3.3.0): Physics simulation engine
- **NumPy** (≥1.13.3): Numerical computations  
- **mink** (≥0.0.5): Third-party IK solver integration
- **OpenCV**: Computer vision and image processing
- **Pillow**: Image manipulation

The framework supports headless rendering through EGL for server environments and provides OpenAI Gym compatibility through wrapper classes.

Sources: [setup.py:17-30](), [robosuite/renderers/context/egl_context.py](), [requirements.txt:1]()

---

