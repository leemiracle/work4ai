# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yaml](.github/workflows/pre-commit.yaml)
- [.github/workflows/run-tests.yaml](.github/workflows/run-tests.yaml)
- [.github/workflows/update-pypi.yaml](.github/workflows/update-pypi.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [docs/changelog.md](docs/changelog.md)
- [requirements-extra.txt](requirements-extra.txt)
- [requirements.txt](requirements.txt)
- [robosuite/__init__.py](robosuite/__init__.py)
- [robosuite/demos/demo_gym_functionality.py](robosuite/demos/demo_gym_functionality.py)
- [robosuite/renderers/context/egl_context.py](robosuite/renderers/context/egl_context.py)
- [robosuite/scripts/print_robosuite_info.py](robosuite/scripts/print_robosuite_info.py)
- [robosuite/wrappers/gym_wrapper.py](robosuite/wrappers/gym_wrapper.py)
- [setup.py](setup.py)

</details>



This page provides comprehensive instructions for installing robosuite and its dependencies. Robosuite is a simulation framework powered by the MuJoCo physics engine for robot learning research. For information about using robosuite after installation, see [Basic Usage](#1.2).

## Overview

```mermaid
flowchart TD
    A["Installation Process"] --> B["System Requirements"]
    A --> C["Installation Methods"]
    A --> D["Dependencies"]
    
    C --> C1["pip install"]
    C --> C2["From Source"]
    
    D --> D1["Core Dependencies"]
    D --> D2["Optional Dependencies"]
    
    D1 --> E1["MuJoCo (Physics Engine)"]
    D1 --> E2["NumPy/SciPy (Math)"]
    D1 --> E3["OpenGL Libraries (Rendering)"]
    
    D2 --> F1["gymnasium (Gym API)"]
    D2 --> F2["robosuite-models (Extra Robots)"]
    D2 --> F3["USD tools (Rendering)"]
    D2 --> F4["h5py (Demonstrations)"]
```

Sources: [setup.py:14-40](), [requirements-extra.txt:1-18]()

## System Requirements

### Python Version
- Python 3.x (Python 3.10 recommended and used in CI)

### Operating Systems
- **Linux**: Fully supported (primary development platform)
- **macOS**: Supported with additional requirements
- **Windows**: Limited support

### Hardware Requirements
- Any modern CPU
- GPU recommended for accelerated rendering (NVIDIA GPU recommended for EGL rendering)

Sources: [.github/workflows/run-tests.yaml:18-21](), [setup.py:32]()

## Basic Installation

### Option 1: Install from PyPI (Recommended)

The simplest way to install robosuite is through pip:

```bash
pip install robosuite
```

This will install the core package with minimal dependencies.

### Option 2: Install from Source

For the latest features or development:

```bash
git clone https://github.com/ARISE-Initiative/robosuite.git
cd robosuite
pip install -e .
```

The `-e` flag installs the package in "editable" mode, allowing you to modify the code and have changes take effect without reinstallation.

Sources: [.github/workflows/run-tests.yaml:35-36](), [.github/workflows/update-pypi.yaml:31-35]()

## Dependencies

### Core Dependencies

Robosuite automatically installs the following core dependencies:

| Dependency | Purpose | Version Requirement |
|------------|---------|---------------------|
| mujoco | Physics engine | >=3.2.3 |
| numpy | Mathematical operations | >=1.13.3 |
| numba | JIT compilation | >=0.49.1 |
| scipy | Scientific computing | >=1.2.3 |
| mink | Inverse kinematics | >=0.0.5 |
| Pillow | Image processing | Any |
| opencv-python | Computer vision | Any |
| pynput | Input handling | Any |
| termcolor | Terminal coloring | Any |
| tqdm | Progress bars | Any |

### Additional Dependencies

For full functionality, install extra dependencies:

```bash
pip install -r requirements-extra.txt
```

Key optional packages include:

| Package | Purpose |
|---------|---------|
| gymnasium | For GymWrapper integration |
| h5py | For demonstration recording/playback |
| robosuite-models | Additional robot models |
| usd-core | For USD export and photorealistic rendering |
| hidapi | For macOS input devices support |

Sources: [setup.py:17-30](), [requirements-extra.txt:1-18](), [robosuite/__init__.py:27-34]()

## Platform-Specific Installation

### Linux

On Linux (Ubuntu/Debian), install the required system packages:

```bash
sudo apt update
sudo apt install -y libglx-mesa0 libgl1-mesa-dev libosmesa6-dev python3-opengl mesa-utils
```

These packages provide OpenGL support required for rendering.

### macOS

macOS users should install:

```bash
brew install mesa
pip install hidapi  # For SpaceMouse support
```

### Headless Rendering

For headless servers or when running without a display (e.g., in Docker containers), set these environment variables:

```bash
export PYOPENGL_PLATFORM="osmesa"
export MUJOCO_GL="osmesa"
```

Sources: [.github/workflows/run-tests.yaml:24-29](), [.github/workflows/run-tests.yaml:58-60](), [robosuite/renderers/context/egl_context.py:21-30]()

## Verifying Installation

You can verify your installation by running:

```bash
python -m robosuite.scripts.print_robosuite_info
```

This will show available environments and robots, confirming that robosuite is correctly installed.

To run the provided tests:

```bash
python -m pytest
```

Sources: [robosuite/scripts/print_robosuite_info.py:1-52](), [CONTRIBUTING.md:22-26]()

## Using with Gymnasium/Gym

Robosuite provides a wrapper for compatibility with Gymnasium and Gym:

```mermaid
flowchart LR
    A["robosuite Environment"] --> B["GymWrapper"]
    B --> C["Gymnasium/Gym Compatible API"]
    C --> D["RL Libraries<br>(Stable Baselines, etc.)"]
    
    E["def reset()"] --> F["obs, info = env.reset()"]
    G["def step(action)"] --> H["obs, reward, terminated, truncated, info = env.step(action)"]
```

The wrapper converts robosuite environments to follow the Gymnasium interface, enabling seamless integration with reinforcement learning libraries.

Sources: [robosuite/wrappers/gym_wrapper.py:1-185](), [robosuite/demos/demo_gym_functionality.py:1-62]()

## Troubleshooting

### Missing OpenGL
If you encounter OpenGL-related errors, ensure you have installed the required system libraries and set the appropriate environment variables for your rendering backend.

### robosuite_models Not Found
Some robots require the `robosuite-models` package:

```bash
pip install robosuite-models
```

If you see warnings about missing models, this additional package needs to be installed.

### SpaceMouse Issues on macOS
If you're using a SpaceMouse on macOS and encounter connectivity issues, ensure `hidapi` is installed:

```bash
pip install hidapi
```

Sources: [robosuite/__init__.py:27-34](), [robosuite/__init__.py:36-42](), [requirements-extra.txt:5](), [docs/changelog.md:19-21]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/basicusage.md](docs/basicusage.md)
- [docs/index.rst](docs/index.rst)
- [docs/modules/controllers.rst](docs/modules/controllers.rst)
- [robosuite/controllers/config/default/composite/whole_body_mink_ik.json](robosuite/controllers/config/default/composite/whole_body_mink_ik.json)
- [robosuite/demos/demo_collect_and_playback_data.py](robosuite/demos/demo_collect_and_playback_data.py)
- [robosuite/demos/demo_composite_robot.py](robosuite/demos/demo_composite_robot.py)
- [robosuite/demos/demo_domain_randomization.py](robosuite/demos/demo_domain_randomization.py)
- [robosuite/demos/demo_gripper_selection.py](robosuite/demos/demo_gripper_selection.py)
- [robosuite/demos/demo_random_action.py](robosuite/demos/demo_random_action.py)
- [robosuite/demos/demo_renderers.py](robosuite/demos/demo_renderers.py)
- [robosuite/demos/demo_segmentation.py](robosuite/demos/demo_segmentation.py)
- [robosuite/utils/log_utils.py](robosuite/utils/log_utils.py)
- [robosuite/utils/mjmod.py](robosuite/utils/mjmod.py)
- [robosuite/wrappers/domain_randomization_wrapper.py](robosuite/wrappers/domain_randomization_wrapper.py)

</details>



This document covers the fundamental patterns for creating and interacting with robosuite environments. It demonstrates the core API for environment instantiation, basic simulation loops, and common configuration options. For information about specific robot systems, see [Robot System](#3). For details on controller configuration, see [Controller System](#4). For teleoperation and demonstration collection, see [Teleoperation and Devices](#5).

## Environment Creation and Core Workflow

The primary entry point for robosuite is the `suite.make()` function, which creates environment instances with specified configurations. This follows a factory pattern similar to OpenAI Gym environments.

```mermaid
graph TD
    subgraph "User Code"
        USER["User Script"]
        MAKE_CALL["suite.make()"]
        CONFIG["Environment Config<br/>robots, controllers, etc."]
    end
    
    subgraph "Core Environment System"
        MAKE_FUNC["robosuite.make<br/>function"]
        ENV_FACTORY["Environment Factory<br/>ALL_ENVIRONMENTS"]
        ROBOT_FACTORY["Robot Factory<br/>ROBOT_CLASS_MAPPING"]
        CTRL_FACTORY["Controller Factory<br/>load_composite_controller_config"]
    end
    
    subgraph "Environment Instance"
        ENV_INSTANCE["Environment Instance<br/>MujocoEnv subclass"]
        ROBOTS["Robot Objects"]
        CONTROLLERS["Controller Objects"]
        SIM["MuJoCo Simulation<br/>MjSim"]
    end
    
    USER --> MAKE_CALL
    MAKE_CALL --> CONFIG
    CONFIG --> MAKE_FUNC
    MAKE_FUNC --> ENV_FACTORY
    MAKE_FUNC --> ROBOT_FACTORY
    MAKE_FUNC --> CTRL_FACTORY
    
    ENV_FACTORY --> ENV_INSTANCE
    ROBOT_FACTORY --> ROBOTS
    CTRL_FACTORY --> CONTROLLERS
    
    ENV_INSTANCE --> ROBOTS
    ENV_INSTANCE --> CONTROLLERS
    ENV_INSTANCE --> SIM
```

**Sources:** [robosuite/__init__.py](), [robosuite/demos/demo_random_action.py:42-49](), [docs/basicusage.md:12-23]()

## Basic Simulation Loop

All robosuite environments follow a standard simulation loop pattern with `reset()`, `step()`, and `render()` methods. The `step()` function returns a tuple containing observations, rewards, done flags, and additional information.

```mermaid
graph TD
    subgraph "Simulation Loop Flow"
        START["Start"]
        RESET["env.reset()<br/>Returns: observations"]
        STEP["env.step(action)<br/>Returns: (obs, reward, done, info)"]
        RENDER["env.render()<br/>Display simulation"]
        ACTION["Generate Action<br/>np.random.randn() or policy"]
        CHECK["Episode Done?"]
        END["End Episode"]
    end
    
    START --> RESET
    RESET --> ACTION
    ACTION --> STEP
    STEP --> RENDER
    RENDER --> CHECK
    CHECK -->|No| ACTION
    CHECK -->|Yes| RESET
    CHECK -->|Terminate| END
```

**Sources:** [robosuite/demos/demo_random_action.py:50-67](), [docs/basicusage.md:25-34](), [robosuite/demos/demo_collect_and_playback_data.py:31-47]()

## Action Spaces and Observations

Robosuite environments provide action specifications through the `action_spec` property, which returns bounds for valid actions. Actions are typically continuous vectors whose dimensions depend on the robot and controller configuration.

| Component | Type | Description | Access Method |
|-----------|------|-------------|---------------|
| Action Bounds | `tuple[np.array, np.array]` | (low, high) bounds for action vector | `env.action_spec` |
| Action Dimension | `int` | Total action vector length | `env.action_dim` |
| Observations | `OrderedDict` | Named observation arrays | `obs` from `env.step()` |
| Reward | `float` | Scalar reward signal | `reward` from `env.step()` |

```mermaid
graph LR
    subgraph "Action Space"
        USER_ACTION["User Action Vector<br/>np.array"]
        ACTION_SPEC["env.action_spec<br/>(low_bounds, high_bounds)"]
        ACTION_DIM["env.action_dim<br/>int"]
    end
    
    subgraph "Environment Processing"
        CONTROLLERS["Controller System<br/>Action Interpretation"]
        ROBOTS["Robot System<br/>Joint Commands"]
        PHYSICS["MuJoCo Physics<br/>Simulation Step"]
    end
    
    subgraph "Observation Space"
        OBS_DICT["OrderedDict<br/>Named Observations"]
        REWARD["Scalar Reward<br/>float"]
        DONE["Episode Done<br/>bool"]
        INFO["Additional Info<br/>dict"]
    end
    
    USER_ACTION --> CONTROLLERS
    ACTION_SPEC --> USER_ACTION
    ACTION_DIM --> USER_ACTION
    
    CONTROLLERS --> ROBOTS
    ROBOTS --> PHYSICS
    
    PHYSICS --> OBS_DICT
    PHYSICS --> REWARD
    PHYSICS --> DONE
    PHYSICS --> INFO
```

**Sources:** [robosuite/demos/demo_random_action.py:59](), [robosuite/demos/demo_segmentation.py:92-98](), [robosuite/demos/demo_composite_robot.py:37-46]()

## Robot and Controller Selection

Environments require specification of robots and controllers. Robots are selected by name from `ROBOT_CLASS_MAPPING`, while controllers are loaded using `load_composite_controller_config()`.

```mermaid
graph TD
    subgraph "Robot Selection"
        ROBOT_NAMES["Robot Names<br/>'Panda', 'Sawyer', 'UR5e'"]
        ROBOT_MAPPING["ROBOT_CLASS_MAPPING<br/>Name → Class mapping"]
        ROBOT_CLASSES["Robot Classes<br/>FixedBaseRobot, MobileRobot"]
    end
    
    subgraph "Controller Selection"
        CTRL_TYPES["Controller Types<br/>'BASIC', 'WHOLE_BODY_IK'"]
        CTRL_CONFIG["load_composite_controller_config()<br/>Returns: controller dict"]
        CTRL_OBJECTS["Controller Objects<br/>CompositeController instances"]
    end
    
    subgraph "Environment Creation"
        MAKE_PARAMS["suite.make() Parameters<br/>robots, controller_configs"]
        ENV["Environment Instance"]
    end
    
    ROBOT_NAMES --> ROBOT_MAPPING
    ROBOT_MAPPING --> ROBOT_CLASSES
    
    CTRL_TYPES --> CTRL_CONFIG
    CTRL_CONFIG --> CTRL_OBJECTS
    
    ROBOT_CLASSES --> MAKE_PARAMS
    CTRL_OBJECTS --> MAKE_PARAMS
    MAKE_PARAMS --> ENV
```

**Sources:** [robosuite/demos/demo_composite_robot.py:76-81](), [robosuite/demos/demo_renderers.py:91-92](), [docs/modules/controllers.rst:254-261]()

## Common Configuration Parameters

The `suite.make()` function accepts numerous parameters for customizing environment behavior. Key parameters control rendering, observation types, simulation frequency, and environment-specific settings.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `env_name` | `str` | Required | Environment name from `ALL_ENVIRONMENTS` |
| `robots` | `str` or `list` | Required | Robot name(s) from `ROBOT_CLASS_MAPPING` |
| `has_renderer` | `bool` | `True` | Enable on-screen rendering |
| `has_offscreen_renderer` | `bool` | `False` | Enable off-screen rendering for images |
| `use_camera_obs` | `bool` | `False` | Include camera observations |
| `control_freq` | `int` | `20` | Control frequency in Hz |
| `ignore_done` | `bool` | `False` | Continue simulation after episode termination |
| `controller_configs` | `dict` | `None` | Controller configuration dictionary |

**Sources:** [robosuite/demos/demo_random_action.py:42-49](), [robosuite/demos/demo_segmentation.py:75-87](), [robosuite/demos/demo_collect_and_playback_data.py:105-113]()

## Simple Usage Examples

### Basic Random Action Example

The most basic usage pattern involves creating an environment, resetting it, and running a loop with random actions:

```python
import numpy as np
import robosuite as suite

# Create environment
env = suite.make(
    env_name="Lift",
    robots="Panda",
    has_renderer=True,
    has_offscreen_renderer=False,
    use_camera_obs=False,
)

# Reset environment
env.reset()

# Run simulation loop
for i in range(1000):
    action = np.random.randn(*env.action_spec[0].shape)
    obs, reward, done, info = env.step(action)
    env.render()
```

**Sources:** [robosuite/demos/demo_random_action.py:42-67](), [docs/basicusage.md:12-32]()

### Multi-Robot Environment Example

For environments supporting multiple robots, specify robots as a list:

```python
env = suite.make(
    env_name="TwoArmHandover",
    robots=["Panda", "Panda"],
    env_configuration="single-robot",
    has_renderer=True,
)
```

**Sources:** [robosuite/demos/demo_segmentation.py:64-87](), [robosuite/demos/demo_random_action.py:21-39]()

### Custom Controller Configuration

Load specific controller configurations for different control schemes:

```python
from robosuite.controllers import load_composite_controller_config

controller_config = load_composite_controller_config(controller="BASIC")
env = suite.make(
    "Lift",
    robots="Panda",
    controller_configs=controller_config,
)
```

**Sources:** [robosuite/demos/demo_composite_robot.py:81](), [docs/modules/controllers.rst:254-280]()

## Environment Selection and Robot Compatibility

Different environments support different robot configurations. The framework includes utilities for interactive selection of compatible combinations.

```mermaid
graph TD
    subgraph "Environment Categories"
        SINGLE["Single Robot<br/>Lift, Stack, Door"]
        DUAL["Dual Robot<br/>TwoArmLift, TwoArmHandover"]
        HUMANOID["Humanoid<br/>HumanoidStandUp"]
    end
    
    subgraph "Robot Categories"
        FIXED["Fixed Base<br/>Panda, Sawyer, UR5e"]
        MOBILE["Mobile Base<br/>TiagoRobot"]
        BIMANUAL["Bimanual<br/>Baxter"]
        HUMANOID_ROBOTS["Humanoid<br/>GR1Robot"]
    end
    
    subgraph "Selection Functions"
        CHOOSE_ENV["choose_environment()"]
        CHOOSE_ROBOTS["choose_robots()"]
        CHOOSE_CONFIG["choose_multi_arm_config()"]
    end
    
    SINGLE --> FIXED
    SINGLE --> MOBILE
    DUAL --> FIXED
    DUAL --> BIMANUAL
    HUMANOID --> HUMANOID_ROBOTS
    
    CHOOSE_ENV --> SINGLE
    CHOOSE_ENV --> DUAL
    CHOOSE_ENV --> HUMANOID
    
    CHOOSE_ROBOTS --> FIXED
    CHOOSE_ROBOTS --> MOBILE
    CHOOSE_ROBOTS --> BIMANUAL
    CHOOSE_ROBOTS --> HUMANOID_ROBOTS
    
    CHOOSE_CONFIG --> DUAL
```

**Sources:** [robosuite/demos/demo_random_action.py:18-39](), [robosuite/demos/demo_renderers.py:65-89](), [robosuite/utils/input_utils.py]()

---

# Page: Core Environment System

# Core Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [docs/modules/environments.md](docs/modules/environments.md)
- [docs/modules/objects.md](docs/modules/objects.md)
- [docs/modules/sensors.md](docs/modules/sensors.md)
- [docs/source/robosuite.renderers.rst](docs/source/robosuite.renderers.rst)
- [robosuite/environments/base.py](robosuite/environments/base.py)
- [robosuite/environments/manipulation/door.py](robosuite/environments/manipulation/door.py)
- [robosuite/environments/manipulation/lift.py](robosuite/environments/manipulation/lift.py)
- [robosuite/environments/manipulation/manipulation_env.py](robosuite/environments/manipulation/manipulation_env.py)
- [robosuite/environments/manipulation/nut_assembly.py](robosuite/environments/manipulation/nut_assembly.py)
- [robosuite/environments/manipulation/pick_place.py](robosuite/environments/manipulation/pick_place.py)
- [robosuite/environments/manipulation/stack.py](robosuite/environments/manipulation/stack.py)
- [robosuite/environments/manipulation/tool_hang.py](robosuite/environments/manipulation/tool_hang.py)
- [robosuite/environments/manipulation/two_arm_handover.py](robosuite/environments/manipulation/two_arm_handover.py)
- [robosuite/environments/manipulation/two_arm_lift.py](robosuite/environments/manipulation/two_arm_lift.py)
- [robosuite/environments/manipulation/two_arm_peg_in_hole.py](robosuite/environments/manipulation/two_arm_peg_in_hole.py)
- [robosuite/environments/manipulation/wipe.py](robosuite/environments/manipulation/wipe.py)
- [robosuite/environments/robot_env.py](robosuite/environments/robot_env.py)
- [robosuite/scripts/print_robot_action_info.py](robosuite/scripts/print_robot_action_info.py)
- [robosuite/utils/observables.py](robosuite/utils/observables.py)
- [tests/test_environments/test_all_environments.py](tests/test_environments/test_all_environments.py)

</details>



The Core Environment System provides the foundational architecture for all robosuite simulation environments. This system implements a hierarchical class structure that progressively adds functionality from basic MuJoCo simulation management to sophisticated manipulation task environments.

For information about specific robot implementations, see [Robot System](#3). For details about controller integration, see [Controller System](#4). For human interaction capabilities, see [Teleoperation and Devices](#5).

## Environment Class Hierarchy

The environment system follows a three-tier inheritance hierarchy where each layer adds specific capabilities:

```mermaid
graph TD
    MujocoEnv["MujocoEnv<br/>Base simulation management"]
    RobotEnv["RobotEnv<br/>Robot-aware environments"]
    ManipulationEnv["ManipulationEnv<br/>Manipulation-specific features"]
    
    TaskEnvs["Task Environments<br/>Lift, Door, Stack, etc."]
    TwoArmEnv["TwoArmEnv<br/>Multi-robot coordination"]
    TwoArmTasks["Two-Arm Tasks<br/>TwoArmLift, TwoArmHandover, etc."]
    
    MujocoEnv --> RobotEnv
    RobotEnv --> ManipulationEnv
    RobotEnv --> TwoArmEnv
    ManipulationEnv --> TaskEnvs
    TwoArmEnv --> TwoArmTasks
```

**Sources:** [robosuite/environments/base.py:59-814](), [robosuite/environments/robot_env.py:13-624](), [robosuite/environments/manipulation/manipulation_env.py:12-492]()

### Core Responsibilities by Layer

| Layer | Primary Responsibilities | Key Methods |
|-------|-------------------------|-------------|
| `MujocoEnv` | Simulation lifecycle, rendering, observables | `step()`, `reset()`, `_get_observations()` |
| `RobotEnv` | Robot instantiation, action distribution | `_load_robots()`, `_pre_action()` |
| `ManipulationEnv` | Gripper utilities, manipulation sensors | `_check_grasp()`, `_gripper_to_target()` |

## Environment Registration and Creation

Environments are automatically registered using a metaclass system and created through a factory function:

```mermaid
graph LR
    EnvClass["Environment Class<br/>@register_env decorator"]
    EnvMeta["EnvMeta<br/>Metaclass registration"]
    Registry["REGISTERED_ENVS<br/>Global registry dict"]
    MakeFunc["make()<br/>Factory function"]
    EnvInstance["Environment Instance"]
    
    EnvClass --> EnvMeta
    EnvMeta --> Registry
    Registry --> MakeFunc
    MakeFunc --> EnvInstance
```

The registration process excludes base classes and only registers concrete task environments:

```python
# Automatic registration via metaclass
_unregistered_envs = ["MujocoEnv", "RobotEnv", "ManipulationEnv", "TwoArmEnv"]
```

**Sources:** [robosuite/environments/base.py:16-56]()

## Environment Lifecycle and Simulation Flow

The environment follows a standard lifecycle with specialized hooks at each inheritance level:

```mermaid
graph TD
    Create["robosuite.make()"]
    Init["__init__()"]
    LoadModel["_load_model()"]
    InitSim["_initialize_sim()"]
    SetupRefs["_setup_references()"]
    SetupObs["_setup_observables()"]
    Ready["Environment Ready"]
    
    Reset["reset()"]
    ResetInternal["_reset_internal()"]
    
    Step["step(action)"]
    PreAction["_pre_action()"]
    SimStep["MuJoCo sim.step()"]
    PostAction["_post_action()"]
    GetObs["_get_observations()"]
    
    Create --> Init
    Init --> LoadModel
    LoadModel --> InitSim
    InitSim --> SetupRefs
    SetupRefs --> SetupObs
    SetupObs --> Ready
    
    Ready --> Reset
    Reset --> ResetInternal
    ResetInternal --> Ready
    
    Ready --> Step
    Step --> PreAction
    PreAction --> SimStep
    SimStep --> PostAction
    PostAction --> GetObs
    GetObs --> Ready
```

**Sources:** [robosuite/environments/base.py:92-814](), [robosuite/environments/robot_env.py:123-624]()

## Key Interfaces and Data Flow

### Action Processing
Actions flow from user input through robot controllers to MuJoCo actuators:

```mermaid
graph LR
    UserAction["User Action<br/>np.array"]
    PreAction["_pre_action()<br/>Robot distribution"]
    RobotControl["robot.control()<br/>Controller processing"]
    SimData["sim.data.ctrl<br/>MuJoCo actuators"]
    
    UserAction --> PreAction
    PreAction --> RobotControl
    RobotControl --> SimData
```

### Observation Processing
Observations are computed through the observable system with caching and modality grouping:

```mermaid
graph LR
    Sensors["Raw Sensors<br/>Joint positions, cameras"]
    ObsCache["_obs_cache<br/>Shared computation cache"]
    Observables["Observable objects<br/>Sensor + processing"]
    ObsDict["Observation Dict<br/>Grouped by modality"]
    
    Sensors --> ObsCache
    ObsCache --> Observables
    Observables --> ObsDict
```

**Sources:** [robosuite/environments/base.py:378-425](), [robosuite/environments/robot_env.py:329-376]()

## Environment Configuration System

Environments support extensive configuration through initialization parameters that control simulation behavior, rendering, and observation modalities:

| Configuration Category | Key Parameters | Purpose |
|------------------------|----------------|---------|
| **Simulation** | `control_freq`, `horizon`, `hard_reset` | Physics and episode control |
| **Rendering** | `has_renderer`, `render_camera`, `render_gpu_device_id` | Visualization settings |
| **Observations** | `use_camera_obs`, `camera_names`, `use_object_obs` | Sensor configuration |
| **Robot Setup** | `robots`, `controller_configs`, `gripper_types` | Robot and control specification |

### Camera and Observation Handling

The system provides flexible camera observation capabilities with automatic sensor creation:

```mermaid
graph TD
    CameraSpec["Camera Specification<br/>names, heights, widths"]
    SensorCreation["_create_camera_sensors()<br/>RGB, depth, segmentation"]
    ObservableReg["Observable Registration<br/>Automatic modality grouping"]
    ObsUpdate["Observation Updates<br/>Per-timestep rendering"]
    
    CameraSpec --> SensorCreation
    SensorCreation --> ObservableReg
    ObservableReg --> ObsUpdate
```

**Sources:** [robosuite/environments/robot_env.py:378-513]()

## Error Handling and Validation

The environment system includes comprehensive validation and error handling:

- **Robot Configuration Validation**: Ensures compatible robot-task combinations
- **Action Dimension Checking**: Validates action vector dimensions match robot requirements  
- **Simulation State Verification**: Prevents operations on terminated episodes
- **Resource Management**: Proper cleanup of MuJoCo simulation and rendering resources

**Sources:** [robosuite/environments/base.py:580-583](), [robosuite/environments/manipulation/manipulation_env.py:477-491]()

This hierarchical architecture enables robosuite to support diverse manipulation tasks while maintaining consistent interfaces and extensible functionality across all environment types.

---

# Page: MujocoEnv

# MujocoEnv

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robosuite/environments/base.py](robosuite/environments/base.py)
- [robosuite/environments/manipulation/door.py](robosuite/environments/manipulation/door.py)
- [robosuite/environments/manipulation/lift.py](robosuite/environments/manipulation/lift.py)
- [robosuite/environments/manipulation/manipulation_env.py](robosuite/environments/manipulation/manipulation_env.py)
- [robosuite/environments/manipulation/nut_assembly.py](robosuite/environments/manipulation/nut_assembly.py)
- [robosuite/environments/manipulation/pick_place.py](robosuite/environments/manipulation/pick_place.py)
- [robosuite/environments/manipulation/stack.py](robosuite/environments/manipulation/stack.py)
- [robosuite/environments/manipulation/tool_hang.py](robosuite/environments/manipulation/tool_hang.py)
- [robosuite/environments/manipulation/two_arm_handover.py](robosuite/environments/manipulation/two_arm_handover.py)
- [robosuite/environments/manipulation/two_arm_lift.py](robosuite/environments/manipulation/two_arm_lift.py)
- [robosuite/environments/manipulation/two_arm_peg_in_hole.py](robosuite/environments/manipulation/two_arm_peg_in_hole.py)
- [robosuite/environments/manipulation/wipe.py](robosuite/environments/manipulation/wipe.py)
- [robosuite/environments/robot_env.py](robosuite/environments/robot_env.py)

</details>



`MujocoEnv` serves as the foundational base class for all MuJoCo-based simulation environments in robosuite. It provides core simulation management, rendering capabilities, and observable systems that higher-level environment classes build upon. This class handles the fundamental physics simulation loop, time management, and environment state tracking.

For robot-specific environments, see [RobotEnv](#2.2). For task-specific manipulation environments, see [Manipulation Environments](#2.3).

## Environment Class Hierarchy

```mermaid
graph TD
    MujocoEnv["MujocoEnv<br/>(base.py)"]
    RobotEnv["RobotEnv<br/>(robot_env.py)"]
    ManipulationEnv["ManipulationEnv<br/>(manipulation_env.py)"]
    TwoArmEnv["TwoArmEnv<br/>(two_arm_env.py)"]
    
    TaskEnvs["Task Environments<br/>(Lift, Door, Stack, etc.)"]
    TwoArmTasks["Two-Arm Tasks<br/>(TwoArmLift, TwoArmHandover, etc.)"]
    
    MujocoEnv --> RobotEnv
    RobotEnv --> ManipulationEnv
    ManipulationEnv --> TaskEnvs
    ManipulationEnv --> TwoArmEnv
    TwoArmEnv --> TwoArmTasks
    
    classDef baseClass fill:#e1f5fe
    classDef intermediateClass fill:#f3e5f5
    classDef taskClass fill:#e8f5e8
    
    class MujocoEnv baseClass
    class RobotEnv,ManipulationEnv,TwoArmEnv intermediateClass
    class TaskEnvs,TwoArmTasks taskClass
```

**Sources:** [robosuite/environments/base.py:59-814](), [robosuite/environments/robot_env.py:13-624](), [robosuite/environments/manipulation/manipulation_env.py:12-492]()

## Core Responsibilities

`MujocoEnv` manages four primary areas of functionality:

### Simulation Management
- Creates and maintains `MjSim` instances from XML model definitions
- Handles physics stepping with configurable control frequency
- Manages simulation state including reset and termination logic
- Processes XML models through customizable processor functions

### Rendering System
- Supports multiple renderer backends (`mjviewer`, `mujoco`)
- Manages on-screen and off-screen rendering
- Handles camera configuration and viewport management
- Provides pixel observation capabilities

### Observable Framework
- Implements sensor data collection and processing system
- Manages observation caches for efficient data access
- Supports modality-based observation organization
- Enables observation filtering, corruption, and sampling rate control

### Time and Control Management
- Maintains simulation time tracking with `cur_time` and `timestep`
- Implements control frequency timing with `control_timestep`
- Supports lite physics optimization for performance
- Manages episode horizons and termination conditions

**Sources:** [robosuite/environments/base.py:92-161](), [robosuite/environments/base.py:427-481]()

## Key Components Architecture

```mermaid
graph TB
    subgraph "MujocoEnv Core Components"
        sim["sim<br/>(MjSim instance)"]
        model["model<br/>(Environment model)"]
        viewer["viewer<br/>(Renderer instance)"]
        observables["_observables<br/>(Observable dict)"]
        obsCache["_obs_cache<br/>(Observation cache)"]
    end
    
    subgraph "Configuration"
        controlFreq["control_freq"]
        horizon["horizon"]
        renderConfig["render_camera<br/>has_renderer<br/>has_offscreen_renderer"]
        physicsConfig["lite_physics<br/>hard_reset"]
    end
    
    subgraph "Time Management"
        curTime["cur_time"]
        timestep["timestep"]
        modelTimestep["model_timestep"]
        controlTimestep["control_timestep"]
    end
    
    subgraph "XML Processing"
        xmlProcessors["_xml_processors<br/>(List of functions)"]
        editModelXml["edit_model_xml()"]
    end
    
    model --> sim
    renderConfig --> viewer
    observables --> obsCache
    controlFreq --> controlTimestep
    xmlProcessors --> editModelXml
    editModelXml --> model
    
    sim -.-> curTime
    sim -.-> timestep
```

**Sources:** [robosuite/environments/base.py:122-158](), [robosuite/environments/base.py:194-208]()

## Environment Lifecycle

The `MujocoEnv` follows a structured lifecycle pattern for initialization, episode management, and simulation stepping:

```mermaid
sequenceDiagram
    participant User
    participant MujocoEnv
    participant MjSim
    participant Renderer
    participant Observables
    
    User->>MujocoEnv: __init__()
    MujocoEnv->>MujocoEnv: _load_model()
    MujocoEnv->>MujocoEnv: _initialize_sim()
    MujocoEnv->>MjSim: from_xml_string()
    MujocoEnv->>Renderer: initialize_renderer()
    MujocoEnv->>MujocoEnv: _setup_observables()
    MujocoEnv->>Observables: create Observable instances
    
    User->>MujocoEnv: reset()
    MujocoEnv->>MujocoEnv: _reset_internal()
    MujocoEnv->>MjSim: reset() or reload
    MujocoEnv->>Observables: reset observables
    MujocoEnv->>User: return observations
    
    loop Episode Steps
        User->>MujocoEnv: step(action)
        MujocoEnv->>MujocoEnv: _pre_action(action)
        MujocoEnv->>MjSim: step() (multiple times)
        MujocoEnv->>Observables: _update_observables()
        MujocoEnv->>MujocoEnv: _post_action()
        MujocoEnv->>User: return obs, reward, done, info
    end
```

**Sources:** [robosuite/environments/base.py:146-171](), [robosuite/environments/base.py:261-307](), [robosuite/environments/base.py:427-481]()

### Initialization Sequence

1. **Constructor** [robosuite/environments/base.py:92-161](): Sets configuration parameters and initializes core attributes
2. **Model Loading** [robosuite/environments/base.py:218-220](): Calls `_load_model()` to create the environment model
3. **Simulation Creation** [robosuite/environments/base.py:239-259](): Processes XML and creates `MjSim` instance
4. **Renderer Setup** [robosuite/environments/base.py:172-193](): Initializes rendering backend based on configuration
5. **Observable Setup** [robosuite/environments/base.py:231-237](): Creates sensor and observation management system

### Reset Process

The reset mechanism supports both hard and soft resets:

- **Hard Reset** [robosuite/environments/base.py:274-279](): Reloads model and recreates simulation
- **Soft Reset** [robosuite/environments/base.py:282-282](): Only calls `sim.reset()` preserving model
- **Internal Reset** [robosuite/environments/base.py:319-355](): Resets observables and internal state tracking

### Step Execution

Each simulation step follows this pattern [robosuite/environments/base.py:427-481]():

1. **Pre-action Processing**: Apply action to simulation via `_pre_action()`
2. **Physics Integration**: Step simulation multiple times based on control frequency
3. **Observable Updates**: Update all enabled observables with current simulation state
4. **Post-action Processing**: Compute rewards and check termination via `_post_action()`

**Sources:** [robosuite/environments/base.py:427-481](), [robosuite/environments/base.py:483-508]()

## Configuration Parameters

### Rendering Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `has_renderer` | bool | Enable on-screen rendering |
| `has_offscreen_renderer` | bool | Enable off-screen rendering for observations |
| `render_camera` | str/list | Camera name(s) for rendering |
| `render_collision_mesh` | bool | Render collision geometries |
| `render_visual_mesh` | bool | Render visual geometries |
| `renderer` | str | Renderer backend ("mjviewer", "mujoco") |

### Simulation Configuration  

| Parameter | Type | Description |
|-----------|------|-------------|
| `control_freq` | float | Control signals per second |
| `lite_physics` | bool | Optimize physics calls for performance |
| `horizon` | int | Maximum episode length |
| `ignore_done` | bool | Disable episode termination |
| `hard_reset` | bool | Full model reload on reset |

**Sources:** [robosuite/environments/base.py:92-108]()

## Observable System Integration

`MujocoEnv` provides the foundation for robosuite's observable framework:

```mermaid
graph LR
    subgraph "Observable Management"
        observables["_observables<br/>(Dict[str, Observable])"]
        obsCache["_obs_cache<br/>(Dict[str, Any])"]
        setupObs["_setup_observables()"]
        updateObs["_update_observables()"]
        getObs["_get_observations()"]
    end
    
    subgraph "Observable Operations"
        addObs["add_observable()"]
        modifyObs["modify_observable()"]
        enabledObs["enabled_observables"]
        activeObs["active_observables"]
    end
    
    setupObs --> observables
    observables --> updateObs
    updateObs --> obsCache
    obsCache --> getObs
    observables --> addObs
    observables --> modifyObs
    observables --> enabledObs
    observables --> activeObs
```

The observable system supports:
- **Sensor Functions**: Custom functions that extract data from simulation state
- **Modality Organization**: Group observations by type (proprioception, vision, etc.)
- **Caching**: Efficient storage and retrieval of computed observation values
- **Dynamic Configuration**: Runtime modification of observable properties

**Sources:** [robosuite/environments/base.py:378-425](), [robosuite/environments/base.py:668-717]()

## Integration Points

`MujocoEnv` provides key extension points for subclasses:

### Abstract Methods
- `_load_model()`: Must implement model creation logic
- `reward()`: Must implement reward computation
- `_check_success()`: Must implement task success criteria
- `action_spec` and `action_dim`: Must define action space

### Extensible Methods
- `_setup_observables()`: Add environment-specific sensors
- `_setup_references()`: Set up simulation data references  
- `_pre_action()` and `_post_action()`: Customize step behavior
- `edit_model_xml()`: Modify XML before simulation creation

### Registration System
The `EnvMeta` metaclass automatically registers environment subclasses in `REGISTERED_ENVS`, enabling creation via `robosuite.make()`.

**Sources:** [robosuite/environments/base.py:45-56](), [robosuite/environments/base.py:23-42](), [robosuite/environments/base.py:510-518](), [robosuite/environments/base.py:719-725]()

---

# Page: RobotEnv

# RobotEnv

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robosuite/environments/base.py](robosuite/environments/base.py)
- [robosuite/environments/manipulation/door.py](robosuite/environments/manipulation/door.py)
- [robosuite/environments/manipulation/lift.py](robosuite/environments/manipulation/lift.py)
- [robosuite/environments/manipulation/manipulation_env.py](robosuite/environments/manipulation/manipulation_env.py)
- [robosuite/environments/manipulation/nut_assembly.py](robosuite/environments/manipulation/nut_assembly.py)
- [robosuite/environments/manipulation/pick_place.py](robosuite/environments/manipulation/pick_place.py)
- [robosuite/environments/manipulation/stack.py](robosuite/environments/manipulation/stack.py)
- [robosuite/environments/manipulation/tool_hang.py](robosuite/environments/manipulation/tool_hang.py)
- [robosuite/environments/manipulation/two_arm_handover.py](robosuite/environments/manipulation/two_arm_handover.py)
- [robosuite/environments/manipulation/two_arm_lift.py](robosuite/environments/manipulation/two_arm_lift.py)
- [robosuite/environments/manipulation/two_arm_peg_in_hole.py](robosuite/environments/manipulation/two_arm_peg_in_hole.py)
- [robosuite/environments/manipulation/wipe.py](robosuite/environments/manipulation/wipe.py)
- [robosuite/environments/robot_env.py](robosuite/environments/robot_env.py)

</details>



## Purpose and Scope

The `RobotEnv` class provides an abstraction layer for robot-based environments in robosuite. It extends the base `MujocoEnv` class by adding robot-specific functionality and serves as the foundation for more specialized environments such as `ManipulationEnv`. This class handles robot initialization, controller management, robot-specific observations, and integration with the MuJoCo physics engine.

For information about specific manipulation environments, see [Manipulation Environments](#2.3).

## Class Hierarchy

`RobotEnv` sits in the middle of robosuite's environment inheritance chain, adding robot-specific functionality on top of the base MuJoCo environment.

```mermaid
graph TD
    A["MujocoEnv"] --> B["RobotEnv"]
    B --> C["ManipulationEnv"]
    C --> D1["Lift"]
    C --> D2["Stack"]
    C --> D3["Door"]
    C --> D4["NutAssembly"]
    C --> D5["PickPlace"]
    C --> D6["Wipe"]
    B --> E["TwoArmEnv"]
    E --> F1["TwoArmLift"]
    E --> F2["TwoArmHandover"]
    E --> F3["TwoArmPegInHole"]
```

Sources: [robosuite/environments/base.py:45-59](), [robosuite/environments/robot_env.py:12-14](), [robosuite/environments/manipulation/manipulation_env.py:12-13]()

## Architecture

`RobotEnv` manages the integration between robots and environments, with robot objects being created and controlled within the environment.

```mermaid
graph LR
    A["RobotEnv"] --> B["Robots Array"]
    A --> C["Observables Dict"]
    A --> D["Action Space"]
    
    B --> E1["Robot1"]
    B --> E2["Robot2..."]
    
    E1 --> F1["Robot Model"]
    E1 --> G1["Controllers"]
    E1 --> H1["Grippers"]
    
    C --> I["Robot Observables"]
    C --> J["Camera Observables"]
    
    D --> K["Robot Action Limits"]
```

Sources: [robosuite/environments/robot_env.py:123-169](), [robosuite/environments/robot_env.py:329-376]()

## Key Components

### Robot Configuration

`RobotEnv` is responsible for initializing and configuring robots within the environment. It supports:

- Single or multiple robots
- Different robot types (e.g., Sawyer, Panda)
- Custom base types
- Custom gripper types
- Various controller configurations
- Robot-specific initialization noise

The robot configuration is defined through the `robots` parameter along with various configuration options in the constructor.

```python
def __init__(
    self,
    robots,
    env_configuration="default",
    base_types="default",
    controller_configs=None,
    initialization_noise=None,
    use_camera_obs=True,
    # ... other parameters
):
```

Sources: [robosuite/environments/robot_env.py:123-151]()

### Robot Integration

The integration between robots and the environment occurs through several key steps:

1. Robot instances are created and stored in the `self.robots` array
2. During initialization, the environment loads robot models and sets up references
3. Robot controllers are initialized for handling actions
4. Robot observables are set up to provide sensor information
5. The environment's action space is defined by the concatenated robot action spaces

Sources: [robosuite/environments/robot_env.py:307-328](), [robosuite/environments/robot_env.py:329-376]()

## Table of Robot Types and Classes

| Robot Type | Base Class | Mobile | Specialized For |
|------------|------------|--------|-----------------|
| FixedBaseRobot | Robot | No | Stationary manipulation tasks |
| MobileRobot | Robot | Yes | Mobile tasks with base movement |
| WheeledRobot | MobileRobot | Yes | Tasks requiring wheeled motion |
| LeggedRobot | MobileRobot | Yes | Tasks requiring legged locomotion |

Sources: [robosuite/robots/fixed_base_robot.py:12-13](), [robosuite/robots/wheeled_robot.py:13-14](), [robosuite/robots/legged_robot.py:17-18]()

## Core Methods

### _load_model

This method loads the robot models into the environment. It's called during environment initialization and handles the creation of robot instances.

```python
def _load_model(self):
    """
    Loads an xml model, puts it in self.model
    """
    super()._load_model()

    # Load robots
    self._load_robots()
```

Sources: [robosuite/environments/robot_env.py:307-315]()

### _setup_references

Sets up references to important components in the simulation for each robot, connecting robot models to the underlying simulation data.

```python
def _setup_references(self):
    """
    Sets up references to important components. A reference is typically an
    index or a list of indices that point to the corresponding elements
    in a flatten array, which is how MuJoCo stores physical simulation data.
    """
    super()._setup_references()

    # Setup robot-specific references as well (note: requires resetting of sim for robot first)
    for robot in self.robots:
        robot.reset_sim(self.sim)
        robot.setup_references()
```

Sources: [robosuite/environments/robot_env.py:316-328]()

### _setup_observables

This method sets up the observation space for the environment, including robot-specific observations and camera observations if enabled.

```python
def _setup_observables(self):
    """
    Sets up observables to be used for this environment. Loops through all robots and grabs their corresponding
    observables to add to the procedurally generated dict of observables
    """
    observables = super()._setup_observables()
    # Loop through all robots and grab their observables, adding it to the proprioception modality
    for robot in self.robots:
        robot_obs = robot.setup_observables()
        observables.update(robot_obs)
        
    # ... set up camera observables if using camera obs
```

Sources: [robosuite/environments/robot_env.py:329-376]()

### Reset Method Flow

When `reset()` is called on a RobotEnv instance, the following sequence occurs:

```mermaid
sequenceDiagram
    participant Env as RobotEnv
    participant MjEnv as MujocoEnv
    participant Rob as Robot(s)
    
    Env->>MjEnv: Reset (hard_reset=True/False)
    MjEnv->>MjEnv: Re-initialize simulation if hard_reset
    MjEnv-->>Env: Return control
    Env->>Rob: reset_sim(self.sim)
    Env->>Rob: setup_references()
    Env->>Rob: reset(deterministic)
    Env->>Env: _setup_observables()
    Env->>MjEnv: Get initial observations
    MjEnv-->>Env: Return observations
```

Sources: [robosuite/environments/base.py:261-307](), [robosuite/robots/robot.py:225-299]()

## Observation System

RobotEnv sets up a comprehensive observation system that combines:

1. Robot proprioceptive observations (joint positions, velocities, etc.)
2. Camera observations (if enabled)
3. Task-specific observations (added by subclasses)

The observation system uses an Observable pattern:

```mermaid
classDiagram
    class Observable {
        +name: str
        +sensor: function
        +active: bool
        +enabled: bool
        +update()
        +get_obs()
    }
    
    class RobotEnv {
        +_observables: dict
        +_setup_observables()
        +_get_observations()
        +_update_observables()
    }
    
    class Robot {
        +setup_observables()
        +_create_arm_sensors()
        +_create_base_sensors()
    }
    
    RobotEnv "1" -- "many" Observable: contains
    RobotEnv "1" -- "many" Robot: manages
    Robot -- Observable: creates
```

Sources: [robosuite/environments/robot_env.py:329-376](), [robosuite/robots/robot.py:329-387]()

## Action Processing

RobotEnv handles action processing by:

1. Receiving actions from the user/agent
2. Validating and scaling actions according to robot limits
3. Passing actions to appropriate robot controllers
4. Updating the simulation state based on controller outputs

The action space of the environment is defined by the concatenated action spaces of all robots in the environment.

```python
@property
def action_spec(self):
    """
    Action space (low, high) for this environment
    """
    low, high = [], []
    for robot in self.robots:
        lo, hi = robot.action_limits
        low, high = np.concatenate([low, lo]), np.concatenate([high, hi])
    return low, high
```

Sources: [robosuite/environments/robot_env.py:265-280](), [robosuite/environments/base.py:427-481]()

## Extending RobotEnv

When creating a new environment type that extends `RobotEnv`, you typically need to override the following methods:

1. `__init__`: Set up environment-specific parameters
2. `_load_model`: Add custom objects/setup to the environment
3. `_setup_observables`: Add environment-specific observations
4. `reward`: Define the reward function for the task
5. `_check_success`: Define success criteria for the task

For example, most environments in robosuite like `Lift`, `Stack`, and `Door` extend the `ManipulationEnv` class (which itself extends `RobotEnv`) to implement specific tasks.

Sources: [robosuite/environments/manipulation/lift.py:15-16](), [robosuite/environments/manipulation/door.py:13-14]()

## Usage Example

To create a RobotEnv-based environment:

```python
import robosuite as suite

# Create a basic Lift environment with a Panda robot
env = suite.make(
    env_name="Lift",         # try other tasks like "Stack" or "Door"
    robots="Panda",          # try "Sawyer" or ["Panda", "Panda"]
    has_renderer=True,
    has_offscreen_renderer=False,
    use_camera_obs=False,
    control_freq=20,
)

# Reset the environment
obs = env.reset()

# Step the environment with random actions
for i in range(1000):
    action = env.action_space.sample()
    obs, reward, done, info = env.step(action)
    env.render()
    
    if done:
        obs = env.reset()
```

Sources: [robosuite/environments/base.py:23-42]()

---

# Page: Manipulation Environments

# Manipulation Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robosuite/environments/base.py](robosuite/environments/base.py)
- [robosuite/environments/manipulation/door.py](robosuite/environments/manipulation/door.py)
- [robosuite/environments/manipulation/lift.py](robosuite/environments/manipulation/lift.py)
- [robosuite/environments/manipulation/manipulation_env.py](robosuite/environments/manipulation/manipulation_env.py)
- [robosuite/environments/manipulation/nut_assembly.py](robosuite/environments/manipulation/nut_assembly.py)
- [robosuite/environments/manipulation/pick_place.py](robosuite/environments/manipulation/pick_place.py)
- [robosuite/environments/manipulation/stack.py](robosuite/environments/manipulation/stack.py)
- [robosuite/environments/manipulation/tool_hang.py](robosuite/environments/manipulation/tool_hang.py)
- [robosuite/environments/manipulation/two_arm_handover.py](robosuite/environments/manipulation/two_arm_handover.py)
- [robosuite/environments/manipulation/two_arm_lift.py](robosuite/environments/manipulation/two_arm_lift.py)
- [robosuite/environments/manipulation/two_arm_peg_in_hole.py](robosuite/environments/manipulation/two_arm_peg_in_hole.py)
- [robosuite/environments/manipulation/wipe.py](robosuite/environments/manipulation/wipe.py)
- [robosuite/environments/robot_env.py](robosuite/environments/robot_env.py)

</details>



This document covers the task-specific manipulation environments in robosuite and their specialized features. These environments build upon the RobotEnv foundation to provide complete manipulation tasks with objects, reward functions, and task-specific logic.

For information about the base robot environment system, see [RobotEnv](#2.2). For the fundamental MuJoCo simulation environment, see [MujocoEnv](#2.1).

## Architecture Overview

Manipulation environments represent the highest level of the robosuite environment hierarchy, implementing complete manipulation tasks that combine robots, objects, arenas, and task-specific logic.

```mermaid
graph TD
    MujocoEnv["MujocoEnv<br/>Base simulation"]
    RobotEnv["RobotEnv<br/>Robot management"]
    ManipulationEnv["ManipulationEnv<br/>Manipulation base class"]
    
    SingleArmTasks["Single-Arm Tasks"]
    TwoArmTasks["Two-Arm Tasks"]
    
    Door["Door"]
    Lift["Lift"] 
    Stack["Stack"]
    PickPlace["PickPlace"]
    NutAssembly["NutAssembly"]
    Wipe["Wipe"]
    ToolHang["ToolHang"]
    
    TwoArmEnv["TwoArmEnv"]
    TwoArmLift["TwoArmLift"]
    TwoArmHandover["TwoArmHandover"] 
    TwoArmPegInHole["TwoArmPegInHole"]
    
    MujocoEnv --> RobotEnv
    RobotEnv --> ManipulationEnv
    ManipulationEnv --> SingleArmTasks
    ManipulationEnv --> TwoArmEnv
    TwoArmEnv --> TwoArmTasks
    
    SingleArmTasks --> Door
    SingleArmTasks --> Lift
    SingleArmTasks --> Stack
    SingleArmTasks --> PickPlace
    SingleArmTasks --> NutAssembly
    SingleArmTasks --> Wipe
    SingleArmTasks --> ToolHang
    
    TwoArmTasks --> TwoArmLift
    TwoArmTasks --> TwoArmHandover
    TwoArmTasks --> TwoArmPegInHole
```

**Manipulation Environment Class Hierarchy**

Sources: [robosuite/environments/manipulation/manipulation_env.py:12-492](), [robosuite/environments/manipulation/door.py:13-474](), [robosuite/environments/manipulation/two_arm_handover.py:14-553]()

## ManipulationEnv Base Class

The `ManipulationEnv` class provides the foundation for all manipulation tasks, extending `RobotEnv` with manipulation-specific functionality.

### Core Features

The base class implements several key manipulation capabilities:

| Feature | Purpose | Key Methods |
|---------|---------|-------------|
| Gripper Management | Handle gripper types and configurations | `_input2list()` for gripper_types |
| Grasp Detection | Check if objects are being grasped | `_check_grasp()` |
| Distance Calculations | Compute gripper-to-target distances | `_gripper_to_target()` |
| Visualization | Color-code gripper sites based on distance | `_visualize_gripper_to_target()` |
| Relative Observations | Generate object-relative sensor data | `_get_obj_eef_sensor()` |

```mermaid
graph LR
    ManipulationEnv["ManipulationEnv"]
    
    GripperMgmt["Gripper Management<br/>gripper_types handling"]
    GraspCheck["Grasp Detection<br/>_check_grasp()"]
    DistCalc["Distance Calculation<br/>_gripper_to_target()"]
    RelObs["Relative Observations<br/>_get_obj_eef_sensor()"]
    Visualization["Visualization<br/>_visualize_gripper_to_target()"]
    
    ManipulationEnv --> GripperMgmt
    ManipulationEnv --> GraspCheck
    ManipulationEnv --> DistCalc
    ManipulationEnv --> RelObs
    ManipulationEnv --> Visualization
```

**ManipulationEnv Core Components**

Sources: [robosuite/environments/manipulation/manipulation_env.py:326-456]()

### Gripper Integration

The `ManipulationEnv` class handles gripper configuration through the initialization process:

```python
# Robot configurations include gripper types
robot_configs = [
    {
        "gripper_type": gripper_types[idx],
    }
    for idx in range(num_robots)
]
```

The `_check_robot_configuration()` method ensures only compatible robot types are used, validating that robots inherit from `FixedBaseRobot`, `MobileRobot`, or `LeggedRobot`.

Sources: [robosuite/environments/manipulation/manipulation_env.py:164-169](), [robosuite/environments/manipulation/manipulation_env.py:477-492]()

## Single-Arm Manipulation Tasks

Single-arm manipulation environments implement specific tasks using one robot arm. Each environment provides unique objects, rewards, and success criteria.

### Common Task Structure

All single-arm tasks follow a consistent pattern:

```mermaid
graph TD
    TaskInit["Task Initialization<br/>__init__()"]
    ModelLoad["Model Loading<br/>_load_model()"]
    RefSetup["Reference Setup<br/>_setup_references()"]
    ObsSetup["Observable Setup<br/>_setup_observables()"]
    RewardCalc["Reward Calculation<br/>reward()"]
    SuccessCheck["Success Check<br/>_check_success()"]
    Reset["Reset Logic<br/>_reset_internal()"]
    
    TaskInit --> ModelLoad
    ModelLoad --> RefSetup
    RefSetup --> ObsSetup
    ObsSetup --> RewardCalc
    RewardCalc --> SuccessCheck
    SuccessCheck --> Reset
    Reset --> ModelLoad
```

**Single-Arm Task Lifecycle**

Sources: [robosuite/environments/manipulation/lift.py:273-340](), [robosuite/environments/manipulation/door.py:266-323]()

### Task Examples

#### Lift Task
The `Lift` environment implements a cube lifting task:

- **Object**: `BoxObject` with custom material
- **Arena**: `TableArena` with configurable size and friction
- **Success Criteria**: Cube height above table threshold
- **Reward Components**: Reaching, grasping, lifting

```python
def _check_success(self):
    cube_height = self.sim.data.body_xpos[self.cube_body_id][2]
    table_height = self.model.mujoco_arena.table_offset[2]
    return cube_height > table_height + 0.04
```

#### Door Task
The `Door` environment implements a door opening task:

- **Object**: `DoorObject` with optional latch mechanism
- **Success Criteria**: Hinge rotation angle > 0.3 radians
- **Unique Features**: Spring-loaded handle option via `use_latch` parameter

```python
def _check_success(self):
    hinge_qpos = self.sim.data.qpos[self.hinge_qpos_addr]
    return hinge_qpos > 0.3
```

Sources: [robosuite/environments/manipulation/lift.py:429-441](), [robosuite/environments/manipulation/door.py:422-431]()

### Observable Patterns

Manipulation environments implement common observable patterns for task-specific sensors:

| Observable Type | Purpose | Implementation |
|----------------|---------|----------------|
| Object Position | Track object world coordinates | `cube_pos`, `door_pos` sensors |
| Object Orientation | Monitor object rotation | `cube_quat`, `hinge_qpos` sensors |
| Relative Distance | Gripper-to-object distances | `_get_obj_eef_sensor()` method |
| Task-Specific | Custom task observables | `handle_pos` for door, etc. |

Sources: [robosuite/environments/manipulation/lift.py:352-396](), [robosuite/environments/manipulation/door.py:342-402]()

## Two-Arm Manipulation Tasks

Two-arm manipulation tasks extend the `TwoArmEnv` base class to implement coordination between multiple robot arms or bimanual robots.

### TwoArmEnv Foundation

The `TwoArmEnv` class provides infrastructure for multi-arm coordination:

```mermaid
graph TD
    ManipulationEnv["ManipulationEnv"]
    TwoArmEnv["TwoArmEnv<br/>Multi-arm coordination"]
    
    ConfigMgmt["Configuration Management<br/>parallel vs opposed"]
    RobotSetup["Robot Setup<br/>Positioning and orientation"]
    ActionDist["Action Distribution<br/>Split actions between arms"]
    ObsAgg["Observation Aggregation<br/>Combine arm observations"]
    
    ManipulationEnv --> TwoArmEnv
    TwoArmEnv --> ConfigMgmt
    TwoArmEnv --> RobotSetup  
    TwoArmEnv --> ActionDist
    TwoArmEnv --> ObsAgg
```

**TwoArmEnv Architecture**

Sources: [robosuite/environments/manipulation/two_arm_handover.py:14-226]()

### Environment Configurations

Two-arm environments support different robot arrangements:

| Configuration | Description | Use Cases |
|--------------|-------------|-----------|
| `"parallel"` | Robots side-by-side on -x side | Collaborative lifting |
| `"opposed"` | Robots on opposite +/-y sides | Handover tasks |
| `"single-robot"` | One bimanual robot | Bimanual manipulation |

### Coordination Examples

#### TwoArmHandover
Implements object handover between two arms:

- **Task Flow**: Arm0 grasps → lifts → Arm1 approaches → mutual grasp → Arm0 releases
- **Success Criteria**: Only Arm1 grasping handle above threshold
- **Reward Stages**: Reaching, grasping, lifting, hovering, mutual grasping, handover

#### TwoArmPegInHole  
Implements precise insertion task requiring coordination:

- **Objects**: `CylinderObject` (peg) and `PlateWithHoleObject` (hole)
- **Gripper Requirement**: None (objects attached to end-effectors)
- **Success Criteria**: Peg insertion with proper alignment (cos(θ) > 0.95)

Sources: [robosuite/environments/manipulation/two_arm_handover.py:228-299](), [robosuite/environments/manipulation/two_arm_peg_in_hole.py:238-288]()

## Specialized Task Features

### Reward Shaping Patterns

Manipulation environments implement sophisticated reward shaping with common patterns:

```mermaid
graph LR
    SparseReward["Sparse Reward<br/>Task completion only"]
    ShapedReward["Shaped Reward<br/>Dense guidance"]
    
    Reaching["Reaching<br/>Distance to target"]
    Grasping["Grasping<br/>Contact detection"] 
    Lifting["Lifting<br/>Height above surface"]
    Alignment["Alignment<br/>Orientation matching"]
    Completion["Completion<br/>Task success"]
    
    ShapedReward --> Reaching
    ShapedReward --> Grasping
    ShapedReward --> Lifting
    ShapedReward --> Alignment
    ShapedReward --> Completion
```

**Reward Shaping Components**

### Object Placement Systems

Environments use placement initializers for object positioning:

- **UniformRandomSampler**: Random placement within bounds
- **SequentialCompositeSampler**: Multiple objects with constraints  
- **Custom Samplers**: Task-specific placement logic

### Task-Specific Utilities

#### Wipe Environment
The `Wipe` task implements surface cleaning with specialized features:

- **Arena**: `WipeArena` with dirt particles to clean
- **Gripper**: Mandatory `WipingGripper` for contact detection
- **Metrics**: Contact pressure, force thresholds, coverage tracking
- **Configuration**: Extensive task configuration via `DEFAULT_WIPE_CONFIG`

#### NutAssembly Environment  
The `NutAssembly` task provides configurable object complexity:

- **Objects**: `SquareNutObject` and `RoundNutObject` with matching pegs
- **Modes**: Full task (mode 0), single random (mode 1), single fixed (mode 2)
- **Success**: Proper nut placement on corresponding pegs

Sources: [robosuite/environments/manipulation/wipe.py:12-43](), [robosuite/environments/manipulation/nut_assembly.py:156-245]()

## Registration and Factory Pattern

Manipulation environments automatically register with the environment factory through the `EnvMeta` metaclass:

```python
class EnvMeta(type):
    def __new__(meta, name, bases, class_dict):
        cls = super().__new__(meta, name, bases, class_dict)
        _unregistered_envs = ["MujocoEnv", "RobotEnv", "ManipulationEnv", "TwoArmEnv"]
        if cls.__name__ not in _unregistered_envs:
            register_env(cls)
        return cls
```

This enables environment creation via `robosuite.make(env_name)` for all concrete manipulation task implementations.

Sources: [robosuite/environments/base.py:45-56](), [robosuite/environments/base.py:23-42]()

---

# Page: Robot System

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

# Page: Robot Base Classes

# Robot Base Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robosuite/controllers/composite/__init__.py](robosuite/controllers/composite/__init__.py)
- [robosuite/robots/fixed_base_robot.py](robosuite/robots/fixed_base_robot.py)
- [robosuite/robots/legged_robot.py](robosuite/robots/legged_robot.py)
- [robosuite/robots/robot.py](robosuite/robots/robot.py)
- [robosuite/robots/wheeled_robot.py](robosuite/robots/wheeled_robot.py)

</details>



This document explains the core robot class hierarchy in robosuite, which defines different types of robots (fixed base, wheeled, legged) and provides a unified interface for controlling them. These base classes handle robot initialization, state management, controller integration, and sensor data processing. For information about specific robot models, see [Robot Models](#3.2).

## 1. Class Hierarchy Overview

Robosuite implements a flexible robot architecture with a clear inheritance hierarchy that separates robots by mobility type.

**Robot Class Hierarchy**

```mermaid
classDiagram
    class Robot {
        +robot_type: str
        +arms: List[str]
        +composite_controller_config: dict
        +part_controller_config: dict
        +gripper: dict
        +has_gripper: dict
        +sim: MjSim
        +load_model()
        +reset(deterministic)
        +control(action, policy_step)*
        +setup_references()
        +setup_observables()
        +_load_controller()*
        +is_mobile: bool*
        +action_limits: tuple*
    }
    
    class FixedBaseRobot {
        +is_mobile: False
        +_load_controller()
        +control(action, policy_step)
        +_action_split_indexes: dict
    }
    
    class MobileRobot {
        +is_mobile: True
        +_load_controller()
        +control(action, policy_step)
        +_load_base_controller()
        +_load_head_controller()
        +_load_torso_controller()
    }
    
    class WheeledRobot {
        +_load_controller()
        +control(action, policy_step)
    }
    
    class LeggedRobot {
        +legs: str
        +_load_controller()
        +_load_leg_controllers()
        +control(action, policy_step)
        +is_legs_actuated: bool
        +num_leg_joints: int
    }
    
    Robot <|-- FixedBaseRobot
    Robot <|-- MobileRobot
    MobileRobot <|-- WheeledRobot
    MobileRobot <|-- LeggedRobot
```

Sources: [robosuite/robots/robot.py:22-137](), [robosuite/robots/fixed_base_robot.py:12-40](), [robosuite/robots/wheeled_robot.py:13-40](), [robosuite/robots/legged_robot.py:17-44]()

## 2. The Robot Base Class

The `Robot` class serves as the foundation for all robot implementations in robosuite. It's an abstract class that defines the common interface and functionality for all robot types.

### 2.1 Key Attributes

**Robot Core Attributes and State Management**

```mermaid
graph TD
    subgraph "Robot_Initialization"
        Robot["Robot Class"] -->|"From REGISTERED_ROBOTS"| arms["arms: List[str]"]
        Robot -->|"Configuration"| composite_controller_config["composite_controller_config: dict"]
        Robot -->|"Per-Part Config"| part_controller_config["part_controller_config: dict"]
        Robot -->|"Per-Arm Dict"| gripper["gripper: dict"]
        Robot -->|"Per-Arm Dict"| has_gripper["has_gripper: dict"]
        Robot -->|"Per-Arm Dict"| gripper_type["gripper_type: dict"]
    end
    
    subgraph "Robot_Runtime_State"
        Robot -->|"Simulation"| sim["sim: MjSim"]
        Robot -->|"Model Instance"| robot_model["robot_model: RobotModel"]
        Robot -->|"Controller Instance"| composite_controller["composite_controller: CompositeController"]
        Robot -->|"World Position"| base_pos["base_pos: np.ndarray"]
        Robot -->|"World Orientation"| base_ori["np.ndarray"]
    end
    
    subgraph "Robot_Joint_References"
        Robot -->|"Joint Names"| robot_joints["robot_joints: List[str]"]
        Robot -->|"MuJoCo Indices"| _ref_joint_indexes["_ref_joint_indexes: List[int]"]
        Robot -->|"Position Indices"| _ref_joint_pos_indexes["_ref_joint_pos_indexes: List[int]"]
        Robot -->|"Velocity Indices"| _ref_joint_vel_indexes["_ref_joint_vel_indexes: List[int]"]
        Robot -->|"Actuator Indices"| _ref_arm_joint_actuator_indexes["_ref_arm_joint_actuator_indexes: List[int]"]
    end
    
    subgraph "Robot_State_Buffers"
        Robot -->|"Position History"| recent_qpos["recent_qpos: DeltaBuffer"]
        Robot -->|"Action History"| recent_actions["recent_actions: DeltaBuffer"]
        Robot -->|"Torque History"| recent_torques["recent_torques: DeltaBuffer"]
        Robot -->|"Per-Arm Force/Torque"| recent_ee_forcetorques["recent_ee_forcetorques: Dict[str, DeltaBuffer]"]
        Robot -->|"Per-Arm EEF Pose"| recent_ee_pose["recent_ee_pose: Dict[str, DeltaBuffer]"]
        Robot -->|"Per-Arm EEF Velocity"| recent_ee_vel["recent_ee_vel: Dict[str, DeltaBuffer]"]
    end
```

Sources: [robosuite/robots/robot.py:66-135](), [robosuite/robots/robot.py:304-328]()

### 2.2 Initialization and Configuration

When a `Robot` is instantiated, the following steps occur:

1. Store robot type, ID, and configuration parameters
2. Load controller configuration (composite and part-specific)
3. Initialize gripper dictionaries and related attributes
4. Set up buffers for recording robot state (joint positions, EEF poses, etc.)

The robot is fully initialized when:
- `load_model()` is called to create the robot model
- `setup_references()` is called to establish references to joint indices in the simulation
- `reset()` is called to set initial positions and initialize controllers

Sources: [robosuite/robots/robot.py:54-137](), [robosuite/robots/robot.py:161-224](), [robosuite/robots/robot.py:234-299]()

### 2.3 Key Methods

The `Robot` class defines several essential methods that all robot types must implement:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `load_model()` | Creates robot model and adds base and grippers | Concrete in Robot |
| `reset(deterministic)` | Sets initial pose and initializes controllers | Concrete in Robot |
| `setup_references()` | Establishes references to simulation indices | Concrete in Robot |
| `setup_observables()` | Sets up proprioceptive sensors for the robot | Concrete in Robot |
| `control(action, policy_step)` | Applies control actions to the robot | **Abstract method** |
| `_load_controller()` | Initializes appropriate controllers | **Abstract method** |
| `is_mobile` | Returns whether robot has mobile base | **Abstract property** |
| `action_limits` | Returns action space bounds | **Abstract property** |

**Robot Lifecycle Methods**

```mermaid
graph TD
    subgraph "Robot_Lifecycle"
        init["__init__(robot_type, ...)"] --> load_model["load_model()"]
        load_model --> create_robot["create_robot(robot_type)"]
        create_robot --> add_base["robot_model.add_base()"]
        add_base --> add_gripper["robot_model.add_gripper()"]
        add_gripper --> set_mujoco["robot_model.set_mujoco_model()"]
        
        set_mujoco --> reset_sim["reset_sim(sim)"]
        reset_sim --> setup_references["setup_references()"]
        setup_references --> reset["reset(deterministic)"]
        reset --> load_controller["_load_controller()"]
        load_controller --> setup_observables["setup_observables()"]
        
        setup_observables --> ready["Ready for control()"]
    end
```

Sources: [robosuite/robots/robot.py:161-224](), [robosuite/robots/robot.py:234-299](), [robosuite/robots/robot.py:300-328](), [robosuite/robots/robot.py:330-390](), [robosuite/robots/robot.py:492-503](), [robosuite/robots/robot.py:137-142]()

## 3. Specialized Robot Types

### 3.1 FixedBaseRobot

The `FixedBaseRobot` class implements robots with a static base, such as industrial manipulators. Key characteristics:

- Always returns `False` for `is_mobile` property
- Implements `_load_controller()` to load arm controllers only
- Implements `control()` to handle arm and gripper actions
- Provides `_action_split_indexes` property for action space organization

**FixedBaseRobot Controller Architecture**

```mermaid
graph TD
    subgraph "FixedBaseRobot__load_controller"
        start["_load_controller()"] --> factory["composite_controller_factory()"]
        factory --> load_arms["_load_arm_controllers()"]
        load_arms --> postprocess["_postprocess_part_controller_config()"]
        postprocess --> configure["composite_controller.load_controller_config()"]
        configure --> enable["enable_parts()"]
    end
    
    subgraph "FixedBaseRobot_control_flow"
        action["action input"] --> update_state["composite_controller.update_state()"]
        update_state --> set_goal["composite_controller.set_goal(action)"]
        set_goal --> run_controller["composite_controller.run_controller(_enabled_parts)"]
        run_controller --> applied_actions["applied_action_dict"]
        applied_actions --> clip["np.clip(action, low, high)"]
        clip --> apply["sim.data.ctrl[actuator_indexes] = action"]
        apply --> buffers["Update recent_qpos, recent_actions, recent_torques"]
        buffers --> arm_buffers["Update per-arm EE buffers"]
    end
```

**FixedBaseRobot Setup References**

```mermaid
graph TD
    subgraph "FixedBaseRobot_setup_references"
        super_setup["super().setup_references()"] --> arm_loop["For each arm in self.arms"]
        arm_loop --> joint_split["Determine joint split (right vs left)"]
        joint_split --> ref_joints["_ref_joints_indexes_dict[arm]"]
        ref_joints --> ref_actuators["_ref_actuators_indexes_dict[arm]"]
        ref_actuators --> gripper_check["if has_gripper[arm]"]
        gripper_check --> gripper_refs["Setup gripper joint/actuator references"]
        gripper_refs --> eef_sites["Setup eef_site_id, eef_cylinder_id"]
    end
```

Sources: [robosuite/robots/fixed_base_robot.py:41-60](), [robosuite/robots/fixed_base_robot.py:121-177](), [robosuite/robots/fixed_base_robot.py:80-119](), [robosuite/robots/fixed_base_robot.py:205-216]()

### 3.2 MobileRobot

The `MobileRobot` class (intermediate base class for mobile robots) extends `Robot` to add mobile base capabilities. While the implementation file is not shown in the provided files, its functionality is inherited by `WheeledRobot` and `LeggedRobot`.

#### 3.2.1 WheeledRobot

`WheeledRobot` extends `MobileRobot` for robots with wheeled bases:

- Implements `_load_controller()` loading arm, base, head, and torso controllers
- Inherits composite controller coordination for base and arm motion
- Action limits delegated to `composite_controller.action_limits`

**WheeledRobot Controller Loading Process**

```mermaid
graph TD
    subgraph "WheeledRobot__load_controller"
        start["_load_controller()"] --> create_composite["composite_controller_factory()"]
        create_composite --> load_arms["_load_arm_controllers()"]
        load_arms --> load_base["_load_base_controller()"]
        load_base --> load_head["_load_head_controller()"]
        load_head --> load_torso["_load_torso_controller()"]
        load_torso --> postprocess["_postprocess_part_controller_config()"]
        postprocess --> configure["composite_controller.load_controller_config()"]
        configure --> enable["enable_parts()"]
    end
```

#### 3.2.2 LeggedRobot

`LeggedRobot` extends `MobileRobot` for robots with legged locomotion:

- Adds `_load_leg_controllers()` for leg joint control
- Provides properties `is_legs_actuated` and `num_leg_joints`
- Handles leg joint references in `setup_references()`

**LeggedRobot Leg Controller Setup**

```mermaid
graph TD
    subgraph "LeggedRobot_leg_controller_setup"
        check_legs["Check legs not None"] --> check_config["Validate part_controller_config[legs] is dict"]
        check_config --> setup_config["Setup legs controller config"]
        setup_config --> ref_joints["ref_legs_joint_indexes from robot_model.legs_joints"]
        ref_joints --> ref_pos["ref_legs_joint_pos_indexes"]
        ref_pos --> ref_vel["ref_legs_joint_vel_indexes"]
        ref_vel --> actuator_range["Set actuator_range from sim.model.actuator_ctrlrange"]
        
        setup_config --> set_props["Set naming_prefix, ndim=num_leg_joints, policy_freq"]
    end
```

Sources: [robosuite/robots/wheeled_robot.py:42-67](), [robosuite/robots/legged_robot.py:46-82](), [robosuite/robots/legged_robot.py:83-111](), [robosuite/robots/legged_robot.py:248-253]()

## 4. Integration with Robot Models

Robot base classes work closely with corresponding model classes that define the physical structure of the robot.

```mermaid
graph TD
    subgraph "Robot-Model Integration"
        Robot["Robot Class"] -->|"Creates"| RM["RobotModel"]
        RM -->|"Can Add"| BM["Base Model"]
        RM -->|"Can Add"| GM["Gripper Model"]
        BM -->|"Types"| B1["MountModel (fixed)"]
        BM -->|"Types"| B2["MobileBaseModel (wheels)"]
        BM -->|"Types"| B3["LegBaseModel (legs)"]
        BM -->|"Types"| B4["NullBaseModel (no base)"]
        
        Robot -->|"Uses"| RC["RobotController"]
        RC -->|"Configured for"| PCT["Part Controllers"]
        RC -->|"Or"| CPC["Composite Controllers"]
    end
```

The model hierarchy matches the robot class hierarchy, with specialized models for different base types:

| Base Model Type | Description | Used By |
|-----------------|-------------|---------|
| `MountModel` | Fixed mounting base | `FixedBaseRobot` |
| `MobileBaseModel` | Base with wheels | `WheeledRobot` |
| `LegBaseModel` | Base with legs | `LeggedRobot` |
| `NullBaseModel` | No physical base | Any robot type |

Sources: [robosuite/models/robots/robot_model.py:57-127](), [robosuite/models/bases/__init__.py:1-37](), [robosuite/models/bases/leg_base_model.py:12-155](), [robosuite/models/bases/null_base_model.py:8-12]()

## 5. Controller Integration

Robot classes integrate with the controller system through a composite controller pattern.

```mermaid
graph TD
    subgraph "Robot-Controller Architecture"
        Robot["Robot"] -->|"Uses"| CC["CompositeController"]
        CC -->|"Contains"| PC1["Part Controller: Arm"]
        CC -->|"Contains"| PC2["Part Controller: Gripper"]
        CC -->|"Contains"| PC3["Part Controller: Base"]
        CC -->|"Contains"| PC4["Part Controller: Legs"]
        
        PC1 -->|"Types"| C1["JointPositionController"]
        PC1 -->|"Types"| C2["JointVelocityController"]
        PC1 -->|"Types"| C3["JointTorqueController"]
        PC1 -->|"Types"| C4["OSCPoseController"]
        
        CC -->|"Types"| CCT1["Basic Composite"]
        CC -->|"Types"| CCT2["WholeBodyIK"]
        CC -->|"Types"| CCT3["HybridMobileBase"]
    end
```

Key aspects of controller integration:

1. Each robot loads a composite controller based on configuration
2. Robot parts (arms, base, gripper, legs) get their own controllers
3. The composite controller coordinates the part controllers
4. Robot's `control()` method passes actions to the composite controller

Sources: [robosuite/controllers/composite/__init__.py:1-19](), [robosuite/controllers/parts/generic/joint_pos.py:12-312](), [robosuite/controllers/parts/generic/joint_vel.py:7-223](), [robosuite/controllers/parts/generic/joint_tor.py:7-182]()

## 6. Robot Instantiation and Factory Pattern

Robot classes are instantiated through a factory pattern using the `REGISTERED_ROBOTS` mapping and the `create_robot()` function.

**Robot Creation Flow**

```mermaid
graph TD
    subgraph "Robot_Factory_Pattern"
        user_request["User requests robot_type"] --> lookup["REGISTERED_ROBOTS[robot_type]"]
        lookup --> model_class["Get RobotModel class"]
        model_class --> create_robot["create_robot(robot_type, idn)"]
        create_robot --> robot_instance["RobotModel instance"]
        
        user_request --> robot_class["Determine Robot class"]
        robot_class --> robot_init["Robot.__init__(robot_type, ...)"]
        robot_init --> load_model["robot.load_model()"]
        load_model --> robot_instance
        load_model --> add_base["robot_model.add_base()"]
        load_model --> add_gripper["robot_model.add_gripper()"]
    end
```

### 6.1 Robot Registration System

The robot system uses `REGISTERED_ROBOTS` to map robot type strings to model classes:

| Registration Component | Purpose |
|------------------------|---------|
| `REGISTERED_ROBOTS` | Maps robot_type strings to RobotModel classes |
| `create_robot()` | Factory function creating RobotModel instances |
| `robot_base_factory()` | Creates base models for robots |
| `gripper_factory()` | Creates gripper models for robots |

### 6.2 Creating New Robot Types

To create a new robot type, you need:

1. Create a robot class inheriting from appropriate base class
2. Create a corresponding model class with `RobotModelMeta` metaclass  
3. Register the model in `REGISTERED_ROBOTS`
4. Implement required abstract methods

**Required Abstract Methods by Base Class**

| Base Class | Required Methods |
|------------|------------------|
| `Robot` | `_load_controller()`, `control()`, `is_mobile`, `action_limits` |
| `FixedBaseRobot` | None (implements all abstract methods) |
| `MobileRobot` | None (implements all abstract methods) |
| `WheeledRobot` | None (inherits implementations) |
| `LeggedRobot` | None (inherits implementations) |

Sources: [robosuite/robots/robot.py:66-67](), [robosuite/robots/robot.py:165-166](), [robosuite/robots/robot.py:137-142](), [robosuite/robots/robot.py:521-536]()

## 7. Summary

The robot base classes in robosuite create a flexible framework for simulating different robot types with a consistent interface. The class hierarchy reflects the physical differences between robots (fixed vs. mobile, wheeled vs. legged) while providing a unified control approach.

This architecture allows users to work with diverse robot types through a common API while still accessing specialized functionality for each robot category. The separation of robot logic (in the robot classes) from physical representation (in the model classes) and control (in the controller classes) creates a modular design that facilitates extension with new robot types.

---

# Page: Robot Models

# Robot Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robosuite/controllers/composite/composite_controller_factory.py](robosuite/controllers/composite/composite_controller_factory.py)
- [robosuite/controllers/config/robots/default_panda_dex.json](robosuite/controllers/config/robots/default_panda_dex.json)
- [robosuite/controllers/parts/controller_factory.py](robosuite/controllers/parts/controller_factory.py)
- [robosuite/controllers/parts/generic/joint_pos.py](robosuite/controllers/parts/generic/joint_pos.py)
- [robosuite/controllers/parts/generic/joint_tor.py](robosuite/controllers/parts/generic/joint_tor.py)
- [robosuite/controllers/parts/generic/joint_vel.py](robosuite/controllers/parts/generic/joint_vel.py)
- [robosuite/demos/demo_control.py](robosuite/demos/demo_control.py)
- [robosuite/models/assets/bases/null_base.xml](robosuite/models/assets/bases/null_base.xml)
- [robosuite/models/bases/__init__.py](robosuite/models/bases/__init__.py)
- [robosuite/models/bases/leg_base_model.py](robosuite/models/bases/leg_base_model.py)
- [robosuite/models/bases/null_base.py](robosuite/models/bases/null_base.py)
- [robosuite/models/bases/null_base_model.py](robosuite/models/bases/null_base_model.py)
- [robosuite/models/grippers/__init__.py](robosuite/models/grippers/__init__.py)
- [robosuite/models/robots/compositional.py](robosuite/models/robots/compositional.py)
- [robosuite/models/robots/manipulators/__init__.py](robosuite/models/robots/manipulators/__init__.py)
- [robosuite/models/robots/manipulators/legged_manipulator_model.py](robosuite/models/robots/manipulators/legged_manipulator_model.py)
- [robosuite/models/robots/manipulators/manipulator_model.py](robosuite/models/robots/manipulators/manipulator_model.py)
- [robosuite/models/robots/manipulators/panda_robot.py](robosuite/models/robots/manipulators/panda_robot.py)
- [robosuite/models/robots/robot_model.py](robosuite/models/robots/robot_model.py)
- [robosuite/robots/__init__.py](robosuite/robots/__init__.py)
- [tests/test_robots/test_all_robots.py](tests/test_robots/test_all_robots.py)

</details>



This document covers the robot model system in robosuite, which defines the XML-based robot descriptions, their properties, and registration mechanisms. Robot models serve as the foundational data structures that define robot kinematics, dynamics, and default configurations. For information about robot classes that instantiate and control these models, see [Robot Base Classes](#3.1). For controller configuration, see [Controller System](#4).

## Robot Model Class Hierarchy

The robot model system is built around a hierarchical class structure that extends the base `MujocoXMLModel` class to provide robot-specific functionality.

### Core Robot Model Architecture

```mermaid
graph TD
    MujocoXMLModel["MujocoXMLModel<br/>(Base MJCF Model)"]
    RobotModel["RobotModel<br/>(Base Robot Model)"]
    ManipulatorModel["ManipulatorModel<br/>(Arm + Gripper)"]
    LeggedManipulatorModel["LeggedManipulatorModel<br/>(Legged + Arms)"]
    
    ConcreteManips["Concrete Manipulators<br/>Panda, Sawyer, Baxter, etc."]
    LeggedRobots["Legged Robots<br/>GR1, SpotArm, etc."]
    CompositionalRobots["Compositional Robots<br/>PandaOmron, SpotWithArm, etc."]
    
    MujocoXMLModel --> RobotModel
    RobotModel --> ManipulatorModel
    ManipulatorModel --> LeggedManipulatorModel
    
    ManipulatorModel --> ConcreteManips
    LeggedManipulatorModel --> LeggedRobots
    ManipulatorModel --> CompositionalRobots
```

Sources: [robosuite/models/robots/robot_model.py:57-475](), [robosuite/models/robots/manipulators/manipulator_model.py:11-377](), [robosuite/models/robots/manipulators/legged_manipulator_model.py:9-74]()

### Robot Model Registration System

Robot models are automatically registered using a metaclass system that maintains a global registry for instantiation.

```mermaid
graph LR
    RobotModelMeta["RobotModelMeta<br/>(Metaclass)"]
    REGISTERED_ROBOTS["REGISTERED_ROBOTS<br/>(Global Dict)"]
    register_robot["register_robot()<br/>(Registration Function)"]
    create_robot["create_robot()<br/>(Factory Function)"]
    
    RobotModelMeta --> register_robot
    register_robot --> REGISTERED_ROBOTS
    REGISTERED_ROBOTS --> create_robot
    
    ConcreteRobot["Concrete Robot Class<br/>(e.g., Panda)"]
    ConcreteRobot --> RobotModelMeta
```

Sources: [robosuite/models/robots/robot_model.py:12-41](), [robosuite/models/robots/robot_model.py:43-55]()

The registration system works as follows:

| Component | Purpose | Location |
|-----------|---------|----------|
| `RobotModelMeta` | Metaclass that auto-registers robot classes | [robot_model.py:43-55]() |
| `REGISTERED_ROBOTS` | Global dictionary mapping robot names to classes | [robot_model.py:12]() |
| `register_robot()` | Manual registration function | [robot_model.py:15-16]() |
| `create_robot()` | Factory function for instantiation | [robot_model.py:19-40]() |

## Robot Model Properties and Configuration

All robot models must implement several abstract properties that define their default configuration and behavior.

### Required Abstract Properties

```mermaid
graph TB
    RobotModel["RobotModel<br/>(Abstract Base)"]
    
    default_base["default_base<br/>(Base/Mount Type)"]
    default_controller_config["default_controller_config<br/>(Controller Config)"]
    init_qpos["init_qpos<br/>(Initial Joint Positions)"]
    base_xpos_offset["base_xpos_offset<br/>(Arena Positioning)"]
    top_offset["top_offset<br/>(Model Dimensions)"]
    horizontal_radius["_horizontal_radius<br/>(Collision Radius)"]
    
    RobotModel --> default_base
    RobotModel --> default_controller_config
    RobotModel --> init_qpos
    RobotModel --> base_xpos_offset
    RobotModel --> top_offset
    RobotModel --> horizontal_radius
```

Sources: [robosuite/models/robots/robot_model.py:359-427]()

### ManipulatorModel Additional Properties

For manipulator robots, additional properties define gripper and arm configuration:

| Property | Type | Purpose |
|----------|------|---------|
| `default_gripper` | `Dict[str, str]` | Default gripper type per arm |
| `arm_type` | `str` | "single" or "bimanual" |
| `eef_name` | `Dict[str, str]` | End-effector names per arm |
| `gripper_mount_pos_offset` | `Dict` | Gripper mounting position offsets |
| `gripper_mount_quat_offset` | `Dict` | Gripper mounting orientation offsets |

Sources: [robosuite/models/robots/manipulators/manipulator_model.py:193-231]()

## Base and Gripper Integration

Robot models support modular composition through base and gripper attachment systems.

### Base Integration System

```mermaid
graph TD
    RobotModel["RobotModel"]
    add_base["add_base()<br/>(Dispatcher)"]
    
    MountModel["MountModel<br/>(Fixed Mount)"]
    MobileBaseModel["MobileBaseModel<br/>(Wheeled Base)"]
    LegBaseModel["LegBaseModel<br/>(Legged Base)"]
    NullBaseModel["NullBaseModel<br/>(No Base)"]
    
    add_mount["add_mount()"]
    add_mobile_base["add_mobile_base()"]
    add_leg_base["add_leg_base()"]
    add_null_base["add_null_base()"]
    
    RobotModel --> add_base
    add_base --> add_mount
    add_base --> add_mobile_base
    add_base --> add_leg_base
    add_base --> add_null_base
    
    MountModel --> add_mount
    MobileBaseModel --> add_mobile_base
    LegBaseModel --> add_leg_base
    NullBaseModel --> add_null_base
```

Sources: [robosuite/models/robots/robot_model.py:130-294](), [robosuite/models/bases/__init__.py:1-38]()

### Gripper Integration

For manipulator models, grippers are attached through the `add_gripper()` method:

```mermaid
graph LR
    ManipulatorModel["ManipulatorModel"]
    grippers["grippers<br/>(OrderedDict)"]
    add_gripper["add_gripper()"]
    GripperModel["GripperModel"]
    
    ManipulatorModel --> grippers
    ManipulatorModel --> add_gripper
    add_gripper --> grippers
    GripperModel --> add_gripper
```

Sources: [robosuite/models/robots/manipulators/manipulator_model.py:64-94]()

## Compositional Robot Models

The system supports creating new robot configurations by extending existing models and overriding properties.

### Example: PandaOmron (Mobile Manipulator)

```mermaid
graph TD
    Panda["Panda<br/>(Base Manipulator)"]
    PandaOmron["PandaOmron<br/>(Mobile Version)"]
    
    default_base_panda["default_base: 'RethinkMount'"]
    default_arms_panda["default_arms: {'right': 'Panda'}"]
    
    default_base_omron["default_base: 'OmronMobileBase'"]
    default_arms_omron["default_arms: {'right': 'Panda'}"]
    base_xpos_offset["base_xpos_offset<br/>(Custom positioning)"]
    
    Panda --> PandaOmron
    Panda --> default_base_panda
    Panda --> default_arms_panda
    
    PandaOmron --> default_base_omron
    PandaOmron --> default_arms_omron
    PandaOmron --> base_xpos_offset
```

Sources: [robosuite/models/robots/compositional.py:6-30]()

### Example: PandaDexRH (Dexterous Hand)

```mermaid
graph TD
    Panda["Panda<br/>(Standard Gripper)"]
    PandaDexRH["PandaDexRH<br/>(Dexterous Hand)"]
    
    default_gripper_panda["default_gripper: {'right': 'PandaGripper'}"]
    default_gripper_dex["default_gripper: {'right': 'InspireRightHand'}"]
    gripper_offsets["Gripper Mount Offsets<br/>(Position + Orientation)"]
    
    Panda --> PandaDexRH
    Panda --> default_gripper_panda
    PandaDexRH --> default_gripper_dex
    PandaDexRH --> gripper_offsets
```

Sources: [robosuite/models/robots/compositional.py:79-91]()

## Integration with Robot Classes

Robot models are instantiated and used by robot classes through the robot class mapping system.

### Robot Model to Robot Class Mapping

```mermaid
graph TD
    ROBOT_CLASS_MAPPING["ROBOT_CLASS_MAPPING<br/>(Name to Class Type)"]
    
    FixedBaseRobot["FixedBaseRobot"]
    MobileRobot["MobileRobot"] 
    WheeledRobot["WheeledRobot"]
    LeggedRobot["LeggedRobot"]
    
    PandaModel["Panda Model"]
    PandaOmronModel["PandaOmron Model"]
    SpotWithArmModel["SpotWithArm Model"]
    
    ROBOT_CLASS_MAPPING --> FixedBaseRobot
    ROBOT_CLASS_MAPPING --> MobileRobot
    ROBOT_CLASS_MAPPING --> WheeledRobot
    ROBOT_CLASS_MAPPING --> LeggedRobot
    
    PandaModel --> FixedBaseRobot
    PandaOmronModel --> WheeledRobot
    SpotWithArmModel --> LeggedRobot
```

Sources: [robosuite/robots/__init__.py:12-34]()

### Model Instantiation Flow

```mermaid
sequenceDiagram
    participant User
    participant RobotClass as "Robot Class"
    participant create_robot as "create_robot()"
    participant REGISTERED_ROBOTS as "REGISTERED_ROBOTS"
    participant RobotModel as "Robot Model"
    participant Base as "Base Model"
    participant Gripper as "Gripper Model"
    
    User->>RobotClass: Instantiate robot
    RobotClass->>create_robot: create_robot(name)
    create_robot->>REGISTERED_ROBOTS: Lookup model class
    REGISTERED_ROBOTS->>RobotModel: Instantiate model
    RobotModel->>Base: add_base()
    RobotModel->>Gripper: add_gripper()
    RobotModel->>RobotClass: Return configured model
```

Sources: [robosuite/models/robots/robot_model.py:19-40](), [robosuite/robots/__init__.py:12-34]()

### Key Integration Points

| Component | Role | File Location |
|-----------|------|---------------|
| `REGISTERED_ROBOTS` | Model registry | [robot_model.py:12]() |
| `ROBOT_CLASS_MAPPING` | Class type mapping | [robots/__init__.py:15-34]() |
| `ALL_ROBOTS` | Available robot names | [robots/__init__.py:10]() |
| `create_robot()` | Model factory | [robot_model.py:19-40]() |

The robot model system provides the foundational layer for robot definitions in robosuite, enabling modular composition of arms, bases, and grippers while maintaining consistent interfaces for configuration and instantiation.

---

# Page: Compositional Robots

# Compositional Robots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robosuite/controllers/composite/composite_controller_factory.py](robosuite/controllers/composite/composite_controller_factory.py)
- [robosuite/controllers/config/robots/default_gr1_fixed_lower_body.json](robosuite/controllers/config/robots/default_gr1_fixed_lower_body.json)
- [robosuite/controllers/config/robots/default_panda_dex.json](robosuite/controllers/config/robots/default_panda_dex.json)
- [robosuite/controllers/parts/controller_factory.py](robosuite/controllers/parts/controller_factory.py)
- [robosuite/demos/demo_control.py](robosuite/demos/demo_control.py)
- [robosuite/models/assets/robots/gr1/robot.xml](robosuite/models/assets/robots/gr1/robot.xml)
- [robosuite/models/grippers/__init__.py](robosuite/models/grippers/__init__.py)
- [robosuite/models/robots/compositional.py](robosuite/models/robots/compositional.py)
- [robosuite/models/robots/manipulators/__init__.py](robosuite/models/robots/manipulators/__init__.py)
- [robosuite/models/robots/manipulators/gr1_robot.py](robosuite/models/robots/manipulators/gr1_robot.py)
- [robosuite/models/robots/manipulators/manipulator_model.py](robosuite/models/robots/manipulators/manipulator_model.py)
- [robosuite/models/robots/manipulators/panda_robot.py](robosuite/models/robots/manipulators/panda_robot.py)
- [robosuite/models/robots/manipulators/tiago_robot.py](robosuite/models/robots/manipulators/tiago_robot.py)
- [robosuite/robots/__init__.py](robosuite/robots/__init__.py)
- [robosuite/scripts/make_reset_video.py](robosuite/scripts/make_reset_video.py)
- [tests/test_robots/test_all_robots.py](tests/test_robots/test_all_robots.py)

</details>



This document describes the compositional robot system in robosuite, which enables the creation of robots by combining different bases, arms, and end-effectors. This modular approach allows researchers to experiment with various robot configurations without implementing a new robot class from scratch. For information about specific robot models, see [Robot Models](#3.2), and for details about grippers, see [Grippers](#3.4).

## Robot Composition Architecture

The compositional robot system enables creating robots by combining different components through inheritance and property overriding. Compositional robots inherit from a base manipulator class but override key properties to specify different bases, arms, or grippers.

### Class Hierarchy and Composition Pattern

```mermaid
classDiagram
    direction TB
    class Robot {
        <<ABC from robots/__init__.py>>
        +load_model()
        +setup_references()
        +initialize_controller()
    }
    class RobotModel {
        <<ABC from models/robots/robot_model.py>>
        +default_base
        +default_arms
        +default_gripper
        +init_qpos
    }
    class ManipulatorModel {
        <<Base from manipulator_model.py>>
        +add_gripper(gripper, arm_name)
        +arm_type
        +eef_name
        +grippers: OrderedDict
    }
    class Panda {
        <<Base Robot from panda_robot.py>>
        +default_base: "RethinkMount"
        +default_gripper: "PandaGripper"
        +arm_type: "single"
    }
    class SpotArm {
        <<Base Robot from spot_arm.py>>
        +default_base: str
        +default_gripper: dict
    }
    class GR1 {
        <<Base Robot from gr1_robot.py>>
        +default_base: "NoActuationBase"
        +default_gripper: dict
        +arm_type: "bimanual"
        +arms: ["right", "left"]
    }
    
    Robot <|-- FixedBaseRobot
    Robot <|-- MobileRobot
    MobileRobot <|-- WheeledRobot
    MobileRobot <|-- LeggedRobot
    RobotModel <|-- ManipulatorModel
    ManipulatorModel <|-- Panda
    ManipulatorModel <|-- SpotArm
    ManipulatorModel <|-- GR1
    
    %% Compositional Robots
    Panda <|-- PandaOmron
    Panda <|-- PandaDexRH
    Panda <|-- PandaDexLH
    SpotArm <|-- SpotWithArm
    SpotArm <|-- SpotWithArmFloating
    GR1 <|-- GR1FixedLowerBody
    GR1 <|-- GR1ArmsOnly
    GR1 <|-- GR1FloatingBody
    
    class PandaOmron {
        +default_base: "OmronMobileBase"
        +default_arms: {"right": "Panda"}
        +base_xpos_offset: dict
    }
    class PandaDexRH {
        +default_gripper: {"right": "InspireRightHand"}
        +gripper_mount_quat_offset: dict
    }
    class GR1FixedLowerBody {
        +_remove_joint_actuation("leg")
        +_remove_free_joint()
        +init_qpos: array[20]
    }
```

Sources:
- [robosuite/robots/__init__.py:15-34]()
- [robosuite/models/robots/compositional.py:1-105]()
- [robosuite/models/robots/manipulators/manipulator_model.py:11-377]()
- [robosuite/models/robots/manipulators/gr1_robot.py:7-196]()
- [robosuite/models/robots/manipulators/panda_robot.py:7-58]()

The compositional approach works by overriding key properties in the derived classes, such as:
- `default_base`: Specifies the base type for the robot
- `default_arms`: Defines the arm types and their placements (e.g., left, right)
- `default_gripper`: Sets the gripper type for each arm
- `init_qpos`: Provides the initial joint positions

These properties are used during the robot instantiation process to assemble the complete robot from its components.

## Component Structure and Assembly Process

The compositional robot assembly process uses property overrides to select components. The `ManipulatorModel.add_gripper()` method dynamically merges gripper models, while base and arm configurations are resolved through the `default_*` properties.

### Component Assembly Architecture

```mermaid
graph TD
    subgraph Robot_Assembly["Robot Assembly Process"]
        Robot_Class["Robot Class<br>(e.g., PandaOmron)"] --> Property_Resolution["Property Resolution"]
        Property_Resolution --> Component_Loading["Component Loading"]
        Component_Loading --> Model_Merge["Model Merge"]
        
        subgraph Properties["Override Properties"]
            default_base["default_base<br>@property"]
            default_arms["default_arms<br>@property"] 
            default_gripper["default_gripper<br>@property"]
            init_qpos["init_qpos<br>@property"]
            base_xpos_offset["base_xpos_offset<br>@property"]
        end
        
        Property_Resolution --> Properties
    end
    
    subgraph Component_Registry["Component Registry"]
        Base_Models["Base Models"]
        Arm_Models["Arm Models"]
        Gripper_Models["Gripper Models from GRIPPER_MAPPING"]
        
        Base_Models --> RethinkMount
        Base_Models --> OmronMobileBase
        Base_Models --> Spot
        Base_Models --> SpotFloating
        Base_Models --> NoActuationBase
        Base_Models --> FloatingLeggedBase
        
        Arm_Models --> Panda_Arm["Panda"]
        Arm_Models --> SpotArm_Arm["SpotArm"]
        Arm_Models --> GR1_Arms["GR1 Arms"]
        
        Gripper_Models --> PandaGripper
        Gripper_Models --> InspireRightHand
        Gripper_Models --> InspireLeftHand
        Gripper_Models --> FourierRightHand
        Gripper_Models --> FourierLeftHand
    end
    
    Component_Loading --> Component_Registry
    
    subgraph Final_Assembly["Final Assembly"]
        Model_Merge --> grippers_OrderedDict["self.grippers: OrderedDict"]
        Model_Merge --> merged_xml["Merged MJCF XML"]
        Model_Merge --> actuator_lists["Actuator Lists<br>(arm_actuators, base_actuators, etc.)"]
    end
```

Sources:
- [robosuite/models/robots/manipulators/manipulator_model.py:64-94]()
- [robosuite/models/robots/compositional.py:1-105]()
- [robosuite/models/grippers/__init__.py:19-36]()

## Available Compositional Robots

Robosuite provides several predefined compositional robots that showcase different combinations of bases, arms, and grippers:

| Robot Name | Base Type | Arm Type(s) | Gripper Type(s) | Robot Class |
|------------|-----------|-------------|----------------|-------------|
| PandaOmron | OmronMobileBase | Panda | PandaGripper | WheeledRobot |
| SpotWithArm | Spot | SpotArm | (Default) | LeggedRobot |
| SpotWithArmFloating | SpotFloating | SpotArm | (Default) | LeggedRobot |
| PandaDexRH | RethinkMount | Panda | InspireRightHand | FixedBaseRobot |
| PandaDexLH | RethinkMount | Panda | InspireLeftHand | FixedBaseRobot |
| GR1 | NoActuationBase | Bimanual (2 arms) | FourierRightHand, FourierLeftHand | LeggedRobot |
| GR1FixedLowerBody | NoActuationBase | Bimanual (2 arms) | FourierRightHand, FourierLeftHand | LeggedRobot |
| GR1FloatingBody | FloatingLeggedBase | Bimanual (2 arms) | FourierRightHand, FourierLeftHand | LeggedRobot |
| GR1ArmsOnly | NoActuationBase | Bimanual (2 arms) | FourierRightHand, FourierLeftHand | LeggedRobot |

Sources:
- [robosuite/robots/__init__.py:15-33]()
- [robosuite/models/robots/compositional.py:1-104]()
- [robosuite/models/robots/manipulators/gr1_robot.py:1-196]()

### Example: PandaOmron

The PandaOmron combines a Panda robotic arm with an Omron mobile base, enabling the arm to be mobile:

```python
class PandaOmron(Panda):
    @property
    def default_base(self):
        return "OmronMobileBase"

    @property
    def default_arms(self):
        return {"right": "Panda"}

    @property
    def init_qpos(self):
        return np.array([0, np.pi / 16.0 - 0.2, 0.00, -np.pi / 2.0 - np.pi / 3.0, 0.00, np.pi - 0.4, np.pi / 4])

    @property
    def init_torso_qpos(self):
        return np.array([0.2])

    @property
    def base_xpos_offset(self):
        return {
            "bins": (-0.6, -0.1, 0),
            "empty": (-0.6, 0, 0),
            "table": lambda table_length: (-0.16 - table_length / 2, 0, 0),
        }
```

Sources:
- [robosuite/models/robots/compositional.py:6-29]()

### Example: GR1 Humanoid Robot Variants

The GR1 humanoid robot demonstrates advanced compositional techniques using the `_remove_joint_actuation()` and `_remove_free_joint()` methods to create different actuation configurations from the same base model.

#### GR1 Variant Actuation Matrix

| Variant | Arms | Torso | Head | Legs | Base Type | init_qpos Size |
|---------|------|-------|------|------|-----------|----------------|
| `GR1` | ✓ (14 DOF) | ✓ (3 DOF) | ✓ (3 DOF) | ✓ (12 DOF) | `NoActuationBase` | 32 |
| `GR1FixedLowerBody` | ✓ (14 DOF) | ✓ (3 DOF) | ✓ (3 DOF) | ✗ | `NoActuationBase` | 20 |
| `GR1FloatingBody` | ✓ (14 DOF) | ✓ (3 DOF) | ✓ (3 DOF) | ✗ | `FloatingLeggedBase` | 20 |
| `GR1ArmsOnly` | ✓ (14 DOF) | ✗ | ✗ | ✗ | `NoActuationBase` | 14 |

#### Implementation Pattern

```mermaid
graph TD
    subgraph GR1_Base["GR1 Base Class"]
        GR1_full["GR1<br>Complete Robot"] --> full_actuators["32 Actuators<br>All Body Parts"]
        GR1_full --> full_init["init_qpos: array[32]"]
    end
    
    subgraph Variant_Creation["Variant Creation Process"]
        GR1_full --> remove_methods["_remove_joint_actuation()<br>_remove_free_joint()"]
        remove_methods --> variant_configs["Variant Configurations"]
    end
    
    subgraph GR1FixedLowerBody_Class["GR1FixedLowerBody"]
        fixed_remove["self._remove_joint_actuation('leg')<br>self._remove_free_joint()"]
        fixed_init["init_qpos: array[20]<br>(arms + torso + head only)"]
        fixed_base["default_base: 'NoActuationBase'"]
    end
    
    subgraph GR1FloatingBody_Class["GR1FloatingBody"] 
        floating_remove["self._remove_joint_actuation('leg')<br>self._remove_free_joint()"]
        floating_init["init_qpos: array[20]<br>(arms + torso + head only)"]
        floating_base["default_base: 'FloatingLeggedBase'"]
    end
    
    subgraph GR1ArmsOnly_Class["GR1ArmsOnly"]
        arms_remove["self._remove_joint_actuation('leg')<br>self._remove_joint_actuation('head')<br>self._remove_joint_actuation('torso')<br>self._remove_free_joint()"]
        arms_init["init_qpos: array[14]<br>(arms only)"]
    end
    
    variant_configs --> GR1FixedLowerBody_Class
    variant_configs --> GR1FloatingBody_Class  
    variant_configs --> GR1ArmsOnly_Class
```

#### Joint Actuation Removal Implementation

The GR1 variants use the `_remove_joint_actuation()` method to selectively disable actuators:

```python
class GR1FixedLowerBody(GR1):
    def __init__(self, idn=0):
        super().__init__(idn=idn)
        # Remove leg actuation but keep joints for structural integrity
        self._remove_joint_actuation("leg")
        self._remove_free_joint()  # Fix the base in place

class GR1ArmsOnly(GR1):
    def __init__(self, idn=0):
        super().__init__(idn=idn)
        # Remove all actuation except arms
        self._remove_joint_actuation("leg")
        self._remove_joint_actuation("head") 
        self._remove_joint_actuation("torso")
        self._remove_free_joint()
```

Sources:
- [robosuite/models/robots/manipulators/gr1_robot.py:102-196]()
- [robosuite/models/assets/robots/gr1/robot.xml:295-327]()

## Creating Custom Compositional Robots

### Required Property Overrides

To create a custom compositional robot, subclass an existing `ManipulatorModel` and override these key properties:

| Property | Type | Purpose | Example |
|----------|------|---------|---------|
| `default_base` | `str` | Base type identifier | `"OmronMobileBase"` |
| `default_arms` | `dict` | Arm configuration mapping | `{"right": "Panda", "left": "Panda"}` |
| `default_gripper` | `dict` | Gripper type per arm | `{"right": "InspireRightHand"}` |
| `init_qpos` | `np.array` | Initial joint positions | `np.array([0, 0.1, 0, -1.2, ...])` |
| `base_xpos_offset` | `dict` | Environment positioning | `{"table": lambda l: (-0.16-l/2, 0, 0)}` |

### Implementation Pattern

```python
class CustomPandaRobot(Panda):
    @property
    def default_base(self):
        return "CustomBase"  # Must exist in base registry
    
    @property
    def default_gripper(self):
        return {"right": "CustomGripper"}  # Must exist in GRIPPER_MAPPING
    
    @property
    def init_qpos(self):
        # Must match total DOF after composition
        return np.array([0, 0.1, 0, -1.2, 0, 1.5, 0.7])
    
    @property
    def gripper_mount_pos_offset(self):
        # Optional: Custom gripper mounting position
        return {"right": [0.0, 0.0, 0.05]}
    
    @property
    def gripper_mount_quat_offset(self):
        # Optional: Custom gripper orientation (w, x, y, z)
        return {"right": [0.707, 0, 0, 0.707]}
```

### Registration and Class Mapping

After defining the robot class, register it in the `ROBOT_CLASS_MAPPING`:

```python
from robosuite.robots import register_robot_class

@register_robot_class("WheeledRobot")  # Choose appropriate robot type
class CustomPandaRobot(Panda):
    # Implementation here
    pass
```

The `@register_robot_class` decorator automatically updates `ROBOT_CLASS_MAPPING` with the new robot:

```python
# Internally updates:
ROBOT_CLASS_MAPPING.update({"CustomPandaRobot": target_type_mapping["WheeledRobot"]})
```

### Advanced Customization: Joint Actuation Control

For advanced robots like humanoids, use `_remove_joint_actuation()` to selectively disable actuators:

```python
class CustomHumanoid(GR1):
    def __init__(self, idn=0):
        super().__init__(idn=idn)
        # Remove specific body part actuation
        self._remove_joint_actuation("leg")     # Remove leg actuators
        self._remove_joint_actuation("torso")   # Remove torso actuators
        self._remove_free_joint()               # Fix base position
    
    @property
    def init_qpos(self):
        # Adjust array size for removed actuators
        return np.array([...])  # Reduced size array
```

Sources:
- [robosuite/robots/__init__.py:44-51]()
- [robosuite/models/robots/compositional.py:79-105]()
- [robosuite/models/robots/manipulators/manipulator_model.py:202-222]()
- [robosuite/models/robots/manipulators/gr1_robot.py:102-196]()

## Robot Type Resolution

When a compositional robot is instantiated, the system automatically determines its robot type (FixedBaseRobot, WheeledRobot, LeggedRobot) based on the mapping in `ROBOT_CLASS_MAPPING`. This mapping associates each robot name with its correct robot class.

```mermaid
flowchart TD
    A["Robot Instantiation<br>suite.make(..., robots=['PandaOmron'])"] --> B["Look up in ROBOT_CLASS_MAPPING"]
    B --> C{"Robot Type?"}
    C -->|"WheeledRobot"| D["Initialize as WheeledRobot"]
    C -->|"LeggedRobot"| E["Initialize as LeggedRobot"]
    C -->|"FixedBaseRobot"| F["Initialize as FixedBaseRobot"]
    D --> G["Load Model<br>Assemble from Components"]
    E --> G
    F --> G
    G --> H["Initialize Controller"]
    H --> I["Return Robot Instance"]
```

Sources:
- [robosuite/robots/__init__.py:15-33]()
- [tests/test_robots/test_all_robots.py:1-32]()

## Integration with Controller System

### Controller Configuration Resolution

Compositional robots integrate with the controller system through the `composite_controller_factory.py` system. The factory uses robot-specific configuration files and supports automatic config refactoring for legacy compatibility.

#### Controller Factory Integration Flow

```mermaid
graph TD
    subgraph Robot_Init["Robot Initialization"]
        robot_name["Robot Name<br>(e.g., 'GR1FixedLowerBody')"] --> factory_lookup["composite_controller_factory.py"]
        factory_lookup --> get_robot_name["_get_robot_name()"]
        get_robot_name --> config_lookup["Load Config"]
    end
    
    subgraph Config_Resolution["Configuration Resolution"]
        config_lookup --> robot_configs["Robot-Specific Configs<br>controllers/config/robots/"]
        robot_configs --> default_gr1_fixed_lower_body["default_gr1_fixed_lower_body.json"]
        robot_configs --> default_panda_dex["default_panda_dex.json"]
        robot_configs --> fallback_basic["fallback: basic.json"]
        
        config_lookup --> validate["validate_composite_controller_config()"]
        validate --> body_parts_expand["Expand 'arms' to individual arms"]
    end
    
    subgraph Legacy_Support["Legacy Controller Support"]
        old_config["Pre-v1.5 Config"] --> is_part_config["is_part_controller_config()"]
        is_part_config --> refactor_config["refactor_composite_controller_config()"]
        refactor_config --> new_format["New Composite Format"]
    end
    
    subgraph Controller_Creation["Controller Creation"]
        body_parts_expand --> part_factories["Part Controller Factories"]
        part_factories --> arm_controller_factory
        part_factories --> gripper_controller_factory  
        part_factories --> torso_controller_factory
        part_factories --> head_controller_factory
        part_factories --> legs_controller_factory
    end
```

#### GR1 Whole-Body Controller Configuration

The GR1 variants use a `WHOLE_BODY_MINK_IK` controller that coordinates all body parts:

```mermaid
graph TD
    subgraph WHOLE_BODY_MINK_IK["WHOLE_BODY_MINK_IK Controller"]
        controller_type["type: 'WHOLE_BODY_MINK_IK'"] --> composite_configs["composite_controller_specific_configs"]
        composite_configs --> ref_sites["ref_name: ['gripper0_right_grip_site', 'gripper0_left_grip_site']"]
        composite_configs --> actuation_parts["actuation_part_names: ['torso', 'head', 'right', 'left']"]
        composite_configs --> ik_params["IK Parameters"]
        
        subgraph IK_Config["IK Configuration"]
            ik_params --> max_dq["max_dq: 4"]
            ik_params --> damping["ik_pseudo_inverse_damping: 5e-2"]
            ik_params --> integration_dt["ik_integration_dt: 1e-1"]
            ik_params --> input_frame["ik_input_ref_frame: 'base'"]
            ik_params --> rotation_repr["ik_input_rotation_repr: 'axis_angle'"]
        end
        
        subgraph Posture_Weights["ik_posture_weights"]
            torso_weights["Torso: 10.0-200.0"]
            shoulder_weights["Shoulders: 3.0-4.0"]
            arm_weights["Arms: 2.0"]
        end
        
        ik_params --> Posture_Weights
    end
    
    subgraph Body_Parts["body_parts Configuration"]
        arms_config["arms: {right, left}"] --> joint_position["type: 'JOINT_POSITION'"]
        torso_config["torso"] --> joint_position_torso["type: 'JOINT_POSITION'"]  
        head_config["head"] --> joint_position_head["type: 'JOINT_POSITION'"]
        
        joint_position --> gripper_config["gripper: {type: 'GRIP'}"]
        
        subgraph Joint_Params["Joint Controller Parameters"]
            kp["kp: 1000"]
            kd["kd: 200"] 
            kv["kv: 200"]
            limits["velocity_limits: [-1,1]"]
            ramp["ramp_ratio: 0.2"]
        end
        
        joint_position --> Joint_Params
        joint_position_torso --> Joint_Params
        joint_position_head --> Joint_Params
    end
    
    WHOLE_BODY_MINK_IK --> Body_Parts
```

#### Robot Name Resolution for Configs

The `_get_robot_name()` function maps compositional robot names to configuration file names:

```python
def _get_robot_name(robot: str) -> str:
    if "GR1FloatingBody" in robot:
        return "gr1_floating_body"
    elif "GR1FixedLowerBody" in robot:
        return "gr1_fixed_lower_body"  
    elif "GR1" in robot:
        return "gr1"
    elif "PandaDex" in robot:
        return "panda_dex"
    else:
        return robot.lower()
```

This maps to controller configuration files like:
- `controllers/config/robots/default_gr1_fixed_lower_body.json`
- `controllers/config/robots/default_panda_dex.json`

Sources:
- [robosuite/controllers/composite/composite_controller_factory.py:73-157]()
- [robosuite/controllers/config/robots/default_gr1_fixed_lower_body.json:1-102]()
- [robosuite/controllers/config/robots/default_panda_dex.json:1-30]()
- [robosuite/controllers/parts/controller_factory.py:145-160]()

## Conclusion

The compositional robot system in robosuite provides a flexible framework for creating diverse robot configurations by combining different bases, arms, and end-effectors. This modular approach simplifies experimentation with new robot designs and enables researchers to focus on developing control policies rather than implementing robot models from scratch.

For more information on how to control these robots, see the [Controller System](#4) documentation, particularly [Composite Controllers](#4.2) which are often used to coordinate movement across the different components of compositional robots.

---

# Page: Grippers

# Grippers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robosuite/controllers/parts/gripper/simple_grip.py](robosuite/controllers/parts/gripper/simple_grip.py)
- [robosuite/models/grippers/fourier_hands.py](robosuite/models/grippers/fourier_hands.py)
- [robosuite/models/grippers/inspire_hands.py](robosuite/models/grippers/inspire_hands.py)

</details>



This document covers the gripper system in robosuite, focusing on gripper models and their integration with the robot system. Grippers in robosuite represent end-effectors for manipulation robots, ranging from simple two-finger grippers to complex dexterous hands with multiple degrees of freedom.

For information about gripper controllers and control strategies, see the controller system documentation in [Part Controllers](#4.1). For robot model integration and registration, see [Robot Models](#3.2).

## Gripper Model Architecture

The gripper system in robosuite is built around the `GripperModel` base class, which provides a standardized interface for all gripper implementations. This architecture supports both simple grippers and complex dexterous hands with multiple fingers and joints.

### GripperModel Base Class Interface

The `GripperModel` class defines the core interface that all gripper implementations must follow:

```mermaid
classDiagram
    class GripperModel {
        +xml_path_completion()
        +format_action(action)
        +init_qpos: np.array
        +grasp_qpos: dict
        +speed: float
        +dof: int
        +_important_geoms: dict
    }
    
    class InspireLeftHand {
        +format_action(action)
        +init_qpos: np.array
        +grasp_qpos: dict
        +speed: 0.15
        +dof: 6
        +_important_geoms: dict
    }
    
    class InspireRightHand {
        +format_action(action)
        +init_qpos: np.array
        +grasp_qpos: dict
        +speed: 0.15
        +dof: 6
        +_important_geoms: dict
    }
    
    class FourierLeftHand {
        +format_action(action)
        +init_qpos: np.array
        +grasp_qpos: dict
        +speed: 0.15
        +dof: 6
        +_important_geoms: dict
    }
    
    class FourierRightHand {
        +format_action(action)
        +init_qpos: np.array
        +grasp_qpos: dict
        +speed: 0.15
        +dof: 6
        +_important_geoms: dict
    }
    
    GripperModel <|-- InspireLeftHand
    GripperModel <|-- InspireRightHand
    GripperModel <|-- FourierLeftHand
    GripperModel <|-- FourierRightHand
```

**Sources:** [robosuite/models/grippers/inspire_hands.py:6-19](), [robosuite/models/grippers/fourier_hands.py:6-19]()

## Dexterous Hand Implementations

Robosuite includes several dexterous hand implementations designed for complex manipulation tasks. These hands feature multiple fingers with independent joint control.

### Inspire Hands

The Inspire hand system provides left and right dexterous hands with 6 degrees of freedom each, designed for the GR1 robot platform.

| Property | InspireLeftHand | InspireRightHand |
|----------|-----------------|------------------|
| XML File | `grippers/inspire_left_hand.xml` | `grippers/inspire_right_hand.xml` |
| DOF | 6 | 6 |
| Actual Joints | 12 | 12 |
| Speed | 0.15 | 0.15 |
| Init Position | `[0.0] * 12` | `[0.0] * 12` |

The Inspire hands implement a sophisticated action mapping system where 6 DOF actions are expanded to control 12 actual joints through finger coupling:

```mermaid
graph LR
    subgraph "Action Space"
        A0["action[0]<br/>thumb_rot"]
        A1["action[1]<br/>thumb_bend"]
        A2["action[2]<br/>index"]
        A3["action[3]<br/>middle"]
        A4["action[4]<br/>ring"]
        A5["action[5]<br/>pinky"]
    end
    
    subgraph "Joint Mapping"
        J0["joint[0]: thumb_rot"]
        J1["joint[1]: thumb_rot"]
        J2["joint[2]: thumb_bend"]
        J3["joint[3]: thumb_bend"]
        J4["joint[4]: index"]
        J5["joint[5]: index"]
        J6["joint[6]: middle"]
        J7["joint[7]: middle"]
        J8["joint[8]: ring"]
        J9["joint[9]: ring"]
        J10["joint[10]: ring"]
        J11["joint[11]: pinky"]
    end
    
    A0 --> J0
    A0 --> J1
    A1 --> J2
    A1 --> J3
    A2 --> J4
    A2 --> J5
    A3 --> J6
    A3 --> J7
    A4 --> J8
    A4 --> J9
    A4 --> J10
    A5 --> J11
```

The action mapping is implemented using index arrays: `indices = [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 4, 5]` where thumb bend controls 3 joints and other fingers control 2 joints each.

**Sources:** [robosuite/models/grippers/inspire_hands.py:21-28](), [robosuite/models/grippers/inspire_hands.py:98-105]()

### Fourier Hands

The Fourier hand system provides an alternative dexterous hand implementation with similar capabilities but different mechanical design.

| Property | FourierLeftHand | FourierRightHand |
|----------|-----------------|------------------|
| XML File | `grippers/fourier_left_hand.xml` | `grippers/fourier_right_hand.xml` |
| DOF | 6 | 6 |
| Actual Joints | 11 | 11 |
| Speed | 0.15 | 0.15 |
| Action Mapping | `[0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5]` | `[0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5]` |

**Sources:** [robosuite/models/grippers/fourier_hands.py:21-28](), [robosuite/models/grippers/fourier_hands.py:96-103]()

### Grasp Configurations

Both gripper families support predefined grasp configurations accessible through the `grasp_qpos` property:

| Configuration | Action Value | Joint Positions |
|--------------|--------------|-----------------|
| Open | -1 | `[-1.5, -1.5, -1.5, -1.5, -3, 3]` |
| Close | 1 | `[1.5, 1.5, 1.5, 1.5, 3, 3]` |

**Sources:** [robosuite/models/grippers/inspire_hands.py:35-39](), [robosuite/models/grippers/fourier_hands.py:35-39]()

## Gripper Control

Gripper control is handled through specialized gripper controllers that interface with the part controller system. The primary controller for basic gripper operations is `SimpleGripController`.

### SimpleGripController

The `SimpleGripController` provides naive gripping behavior where all fingers move in the same direction regardless of the gripper's complexity:

```mermaid
graph TB
    subgraph "Controller Input"
        ACTION["User Action<br/>[-1 to 1]"]
    end
    
    subgraph "SimpleGripController"
        SCALE["scale_action()"]
        INTERP["interpolator<br/>(optional)"]
        GOAL["goal_qvel"]
    end
    
    subgraph "Control Output"
        VELS["Joint Velocities"]
        ACTUATORS["Actuator Commands"]
    end
    
    ACTION --> SCALE
    SCALE --> INTERP
    INTERP --> GOAL
    GOAL --> VELS
    VELS --> ACTUATORS
```

Key properties of `SimpleGripController`:

- **Control Type**: `JOINT_VELOCITY`
- **Input Range**: Configurable min/max values (default -1 to 1)
- **Output**: Joint velocity commands
- **Interpolation**: Optional linear interpolation support
- **Action Scaling**: Configurable scaling between input and actuator ranges

**Sources:** [robosuite/controllers/parts/gripper/simple_grip.py:11-61](), [robosuite/controllers/parts/gripper/simple_grip.py:150-186]()

### Integration with Composite Controllers

Gripper controllers integrate with the composite controller system to provide coordinated whole-robot control:

```mermaid
graph TB
    subgraph "Composite Controller Layer"
        COMP["CompositeController"]
        BASIC["BASIC Controller"]
        WHOLE_BODY["WHOLE_BODY_IK"]
    end
    
    subgraph "Part Controller Layer"
        ARM["Arm Controller"]
        GRIPPER["Gripper Controller<br/>SimpleGripController"]
        BASE["Base Controller"]
    end
    
    subgraph "Robot Hardware"
        ARM_JOINTS["Arm Joints"]
        GRIPPER_JOINTS["Gripper Joints"]
        BASE_JOINTS["Base Joints"]
    end
    
    COMP --> BASIC
    COMP --> WHOLE_BODY
    BASIC --> ARM
    BASIC --> GRIPPER
    BASIC --> BASE
    WHOLE_BODY --> ARM
    WHOLE_BODY --> GRIPPER
    ARM --> ARM_JOINTS
    GRIPPER --> GRIPPER_JOINTS
    BASE --> BASE_JOINTS
```

**Sources:** [robosuite/controllers/parts/gripper/simple_grip.py:1-2]()

## Important Geometries and Collision Detection

Gripper models define important geometries for contact detection and collision handling through the `_important_geoms` property:

### Geometry Classification

Each gripper defines geometries in four categories:

- **left_finger**: Geometries for the thumb or primary finger
- **right_finger**: Geometries for index, middle, ring, and pinky fingers  
- **left_fingerpad**: Contact surfaces for the thumb
- **right_fingerpad**: Contact surfaces for other fingers

### Example Geometry Mapping (Inspire Left Hand)

| Category | Geometries |
|----------|------------|
| left_finger | `l_thumb_proximal_col`, `l_thumb_proximal_2_col`, `l_thumb_middle_col`, `l_thumb_distal_col` |
| right_finger | `l_index_proximal_col`, `l_index_distal_col`, `l_middle_proximal_col`, `l_middle_distal_col`, `l_ring_proximal_col`, `l_ring_distal_col`, `l_pinky_proximal_col`, `l_pinky_distal_col` |

**Sources:** [robosuite/models/grippers/inspire_hands.py:50-84](), [robosuite/models/grippers/fourier_hands.py:50-82]()

## Integration with Robot System

Grippers integrate with the broader robot system through the robot model hierarchy. ManipulatorModel classes can specify gripper models that are automatically instantiated and configured:

```mermaid
graph TB
    subgraph "Robot Model Layer"
        ROBOT_MODEL["RobotModel"]
        MANIP_MODEL["ManipulatorModel"]
    end
    
    subgraph "Gripper Integration"
        GRIPPER_MODEL["GripperModel"]
        INSPIRE_LEFT["InspireLeftHand"]
        INSPIRE_RIGHT["InspireRightHand"]
        FOURIER_LEFT["FourierLeftHand"]
        FOURIER_RIGHT["FourierRightHand"]
    end
    
    subgraph "MJCF Assembly"
        XML_PATH["XML Path Completion"]
        MJCF_UTILS["mjcf_utils"]
        MUJOCO_MODEL["MuJoCo Model"]
    end
    
    ROBOT_MODEL --> MANIP_MODEL
    MANIP_MODEL --> GRIPPER_MODEL
    GRIPPER_MODEL --> INSPIRE_LEFT
    GRIPPER_MODEL --> INSPIRE_RIGHT
    GRIPPER_MODEL --> FOURIER_LEFT
    GRIPPER_MODEL --> FOURIER_RIGHT
    
    INSPIRE_LEFT --> XML_PATH
    INSPIRE_RIGHT --> XML_PATH
    FOURIER_LEFT --> XML_PATH
    FOURIER_RIGHT --> XML_PATH
    
    XML_PATH --> MJCF_UTILS
    MJCF_UTILS --> MUJOCO_MODEL
```

**Sources:** [robosuite/models/grippers/inspire_hands.py:7](), [robosuite/models/grippers/fourier_hands.py:7]()

---

# Page: Controller System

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

# Page: Part Controllers

# Part Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robosuite/controllers/parts/arm/__init__.py](robosuite/controllers/parts/arm/__init__.py)
- [robosuite/controllers/parts/arm/ik.py](robosuite/controllers/parts/arm/ik.py)
- [robosuite/controllers/parts/arm/osc.py](robosuite/controllers/parts/arm/osc.py)
- [robosuite/controllers/parts/controller.py](robosuite/controllers/parts/controller.py)
- [robosuite/controllers/parts/generic/joint_pos.py](robosuite/controllers/parts/generic/joint_pos.py)
- [robosuite/controllers/parts/generic/joint_tor.py](robosuite/controllers/parts/generic/joint_tor.py)
- [robosuite/controllers/parts/generic/joint_vel.py](robosuite/controllers/parts/generic/joint_vel.py)
- [robosuite/controllers/parts/gripper/gripper_controller.py](robosuite/controllers/parts/gripper/gripper_controller.py)
- [robosuite/controllers/parts/mobile_base/__init__.py](robosuite/controllers/parts/mobile_base/__init__.py)
- [robosuite/controllers/parts/mobile_base/joint_vel.py](robosuite/controllers/parts/mobile_base/joint_vel.py)
- [robosuite/controllers/parts/mobile_base/mobile_base_controller.py](robosuite/controllers/parts/mobile_base/mobile_base_controller.py)
- [robosuite/models/assets/bases/null_base.xml](robosuite/models/assets/bases/null_base.xml)
- [robosuite/models/bases/__init__.py](robosuite/models/bases/__init__.py)
- [robosuite/models/bases/leg_base_model.py](robosuite/models/bases/leg_base_model.py)
- [robosuite/models/bases/null_base.py](robosuite/models/bases/null_base.py)
- [robosuite/models/bases/null_base_model.py](robosuite/models/bases/null_base_model.py)
- [robosuite/models/robots/manipulators/legged_manipulator_model.py](robosuite/models/robots/manipulators/legged_manipulator_model.py)
- [robosuite/models/robots/robot_model.py](robosuite/models/robots/robot_model.py)

</details>



Part controllers are the fundamental building blocks of robosuite's hierarchical control system. They provide low-level control interfaces for individual robot components such as arms, grippers, and mobile bases. Each part controller converts high-level action commands into torques or control signals that can be executed in the MuJoCo simulation environment.

For information about higher-level coordination of multiple part controllers, see [Composite Controllers](#4.2). For details about inverse kinematics solvers used by some part controllers, see [Inverse Kinematics](#4.3).

## Controller Architecture Overview

Part controllers follow a standardized interface that allows them to be composed into more complex control schemes. The architecture separates concerns between different robot components while providing consistent APIs for action processing, state updates, and torque generation.

```mermaid
graph TD
    UserAction["User Action Input"] --> PartController["Part Controller"]
    
    subgraph "Part Controller Components"
        ActionScaling["Action Scaling & Clipping"]
        GoalSetting["Goal Setting"]
        StateUpdate["State Update from Simulation"]
        ControlComputation["Control Law Computation"]
        TorqueGeneration["Torque Generation"]
    end
    
    PartController --> ActionScaling
    ActionScaling --> GoalSetting
    GoalSetting --> StateUpdate
    StateUpdate --> ControlComputation
    ControlComputation --> TorqueGeneration
    
    SimState["MuJoCo Simulation State"] --> StateUpdate
    TorqueGeneration --> OutputTorques["Output Torques"]
    OutputTorques --> MujocoSim["MuJoCo Simulation"]
```

**Sources:** [robosuite/controllers/parts/controller.py:10-348]()

## Base Controller Class

All part controllers inherit from the abstract `Controller` class which defines the common interface and functionality shared across different controller types.

### Core Interface

The base `Controller` class provides several key methods and properties:

| Method | Purpose |
|--------|---------|
| `run_controller()` | Abstract method to compute control torques |
| `set_goal(action)` | Set controller goal based on input action |
| `update()` | Update internal state from simulation |
| `scale_action()` | Scale and clip input actions |
| `reset_goal()` | Reset controller to default state |

### State Management

Controllers maintain several categories of state information:

```mermaid
graph LR
    subgraph "Joint State"
        JointPos["joint_pos"]
        JointVel["joint_vel"]
        JointIndex["joint_index"]
    end
    
    subgraph "Reference State"
        RefPos["ref_pos"]
        RefOri["ref_ori_mat"]
        RefPosVel["ref_pos_vel"]
        RefOriVel["ref_ori_vel"]
    end
    
    subgraph "Control State"
        Torques["torques"]
        MassMatrix["mass_matrix"]
        Jacobians["J_pos, J_ori, J_full"]
    end
    
    subgraph "MuJoCo Simulation"
        SimData["sim.data"]
        SimModel["sim.model"]
    end
    
    SimData --> JointState
    SimData --> ReferenceState
    SimData --> ControlState
```

**Sources:** [robosuite/controllers/parts/controller.py:77-135]()

## Arm Controllers

Arm controllers provide high-level control for robot manipulators through operational space control and inverse kinematics.

### Operational Space Controller (OSC)

The `OperationalSpaceController` implements end-effector pose control using operational space control theory. It supports both position-only and full pose (position + orientation) control.

```mermaid
graph TD
    Action["6D Action (x,y,z,rx,ry,rz)"] --> InputProcessing["Input Processing"]
    
    subgraph "OSC Components"
        GoalComputation["Goal Position/Orientation Computation"]
        ErrorCalculation["Position/Orientation Error Calculation"]
        ForceComputation["Desired Force/Torque Computation"]
        JacobianComputation["Jacobian & Mass Matrix Computation"]
        NullspaceControl["Nullspace Control"]
    end
    
    InputProcessing --> GoalComputation
    GoalComputation --> ErrorCalculation
    ErrorCalculation --> ForceComputation
    ForceComputation --> JacobianComputation
    JacobianComputation --> NullspaceControl
    NullspaceControl --> OutputTorques["Joint Torques"]
    
    SimState["Simulation State"] --> ErrorCalculation
    SimState --> JacobianComputation
```

Key features include:
- Variable impedance control modes (`fixed`, `variable`, `variable_kp`)
- Support for both delta and absolute command types
- Configurable position and orientation limits
- Decoupled position and orientation control

**Sources:** [robosuite/controllers/parts/arm/osc.py:16-585]()

### Inverse Kinematics Controller (IK)

The `InverseKinematicsController` provides pose control by solving inverse kinematics to compute desired joint positions, which are then tracked using joint position control.

Supported robots: `Baxter`, `Sawyer`, `Panda`, `GR1FixedLowerBody`

```mermaid
graph TD
    PoseAction["6D Pose Action"] --> IKSolver["IK Solver"]
    IKSolver --> DesiredJointPos["Desired Joint Positions"]
    DesiredJointPos --> JointPosController["Joint Position Controller"]
    JointPosController --> Torques["Output Torques"]
    
    subgraph "IK Components"
        DifferentialIK["Differential IK"]
        NullspaceControl["Nullspace Posture Control"]
        ConvergenceIteration["Convergence Iterations"]
    end
    
    IKSolver --> DifferentialIK
    DifferentialIK --> NullspaceControl
    NullspaceControl --> ConvergenceIteration
```

**Sources:** [robosuite/controllers/parts/arm/ik.py:32-585]()

## Generic Joint Controllers

Generic joint controllers provide direct control over robot joints using different control modes.

### Joint Position Controller

Controls joints by tracking desired position setpoints using PD control with gravity compensation.

```mermaid
graph TD
    PositionAction["Joint Position Commands"] --> GoalSetting["Goal Position Setting"]
    GoalSetting --> PositionError["Position Error Computation"]
    PositionError --> PDControl["PD Control Law"]
    PDControl --> GravityComp["Gravity Compensation"]
    GravityComp --> Torques["Joint Torques"]
    
    CurrentJointPos["Current Joint Positions"] --> PositionError
    CurrentJointVel["Current Joint Velocities"] --> PDControl
    MassMatrix["Mass Matrix"] --> GravityComp
```

Control law: `τ = M * (kp * (q_desired - q_current) + kd * (0 - q_vel)) + τ_gravity`

**Sources:** [robosuite/controllers/parts/generic/joint_pos.py:12-313]()

### Joint Velocity Controller

Controls joints by tracking desired velocity setpoints using PID control.

Features:
- PID control with anti-windup
- Velocity limiting
- Automatic gain scaling based on actuator range

**Sources:** [robosuite/controllers/parts/generic/joint_vel.py:7-224]()

### Joint Torque Controller

Provides direct torque control with optional gravity compensation. Essentially a pass-through controller with scaling and limiting.

**Sources:** [robosuite/controllers/parts/generic/joint_tor.py:6-182]()

## Mobile Base Controllers

Mobile base controllers handle locomotion for wheeled and legged robots.

### Mobile Base Joint Velocity Controller

The `MobileBaseJointVelocityController` controls mobile base movement through velocity commands, with coordinate frame transformations to handle base orientation changes.

```mermaid
graph TD
    BaseAction["Base Action (forward, side, yaw)"] --> FrameTransform["Coordinate Frame Transformation"]
    FrameTransform --> VelocityControl["Velocity Control"]
    VelocityControl --> ActuatorCommands["Actuator Commands"]
    
    BaseOrientation["Current Base Orientation"] --> FrameTransform
    InitialOrientation["Initial Base Orientation"] --> FrameTransform
```

**Sources:** [robosuite/controllers/parts/mobile_base/joint_vel.py:11-303]()

## Gripper Controllers

Gripper controllers manage end-effector grasping mechanisms. The base `GripperController` class provides the interface for gripper-specific control implementations.

**Sources:** [robosuite/controllers/parts/gripper/gripper_controller.py:10-235]()

## Controller Factory and Registration

Part controllers are instantiated through factory functions that map controller names to their implementations:

```mermaid
graph TD
    ControllerName["Controller Name String"] --> Factory["controller_factory()"]
    Factory --> ControllerConfig["Controller Configuration"]
    ControllerConfig --> ControllerInstance["Controller Instance"]
    
    subgraph "Available Controllers"
        OSC_POSE["OSC_POSE"]
        OSC_POSITION["OSC_POSITION"] 
        IK_POSE["IK_POSE"]
        JOINT_POSITION["JOINT_POSITION"]
        JOINT_VELOCITY["JOINT_VELOCITY"]
        JOINT_TORQUE["JOINT_TORQUE"]
    end
    
    Factory --> OSC_POSE
    Factory --> OSC_POSITION
    Factory --> IK_POSE
    Factory --> JOINT_POSITION
    Factory --> JOINT_VELOCITY
    Factory --> JOINT_TORQUE
```

**Sources:** [robosuite/controllers/parts/controller.py:1-348](), [robosuite/controllers/parts/arm/__init__.py:1-3](), [robosuite/controllers/parts/mobile_base/__init__.py:1-2]()

## Integration with Robot Systems

Part controllers integrate with the robot system through several key interfaces:

1. **Joint Indexing**: Controllers receive joint index mappings (`joints`, `qpos`, `qvel`) that specify which simulation joints they control
2. **Actuator Ranges**: Define the torque/force limits for safe operation
3. **Reference Sites**: Specify which MuJoCo sites to use for pose feedback (primarily for arm controllers)
4. **Naming Conventions**: Support robot-specific naming prefixes for multi-robot scenarios

The robot model provides default controller configurations through the `default_controller_config` property, allowing easy instantiation of appropriate controllers for each robot type.

**Sources:** [robosuite/models/robots/robot_model.py:369-378]()

---

# Page: Composite Controllers

# Composite Controllers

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



## Overview

Composite Controllers in robosuite coordinate multiple part-specific controllers to control entire robots. The `CompositeController` class acts as the top-level orchestrator that receives unified action vectors and distributes them to appropriate part controllers for arms, grippers, base, torso, and other robot components.

The system follows a hierarchical structure where the `Robot` class instantiates a composite controller via `composite_controller_factory()`, which then manages individual part controllers created through `controller_factory()`. This architecture enables coordinated whole-robot control while maintaining modularity for individual robot parts.

Sources: [robosuite/controllers/composite/__init__.py:1-19](), [robosuite/robots/robot.py:135-141](), [robosuite/controllers/composite/composite_controller_factory.py:7-19]()

## Architecture and Workflow

Composite Controllers sit between the environment action space and the low-level part controllers, acting as coordinators that distribute portions of the action vector to the appropriate part controllers.

#### Composite Controller Architecture

```mermaid
flowchart TD
    ENV["Environment.step()"] -->|"action"| ROBOT["Robot.control()"]
    ROBOT -->|"action"| CC["CompositeController"]
    
    subgraph "Composite Controller Types"
        BASIC["CompositeController (BASIC)"]
        WB_IK["WholeBodyIK"]
        WB_MINK["WholeBodyMinkIK"] 
        HYBRID["HybridMobileBase"]
    end
    
    CC --> BASIC
    CC --> WB_IK
    CC --> WB_MINK
    CC --> HYBRID
    
    CC -->|"set_goal()"| PARTS["Part Controllers"]
    CC -->|"run_controller()"| PARTS
    
    subgraph "Part Controllers (controller_factory)"
        ARM["arm_controller_factory()"]
        GRIP["gripper_controller_factory()"]
        BASE["mobile_base_controller_factory()"]
        TORSO["torso_controller_factory()"]
        HEAD["head_controller_factory()"]
        LEGS["legs_controller_factory()"]
    end
    
    PARTS --> ARM
    PARTS --> GRIP
    PARTS --> BASE
    PARTS --> TORSO
    PARTS --> HEAD
    PARTS --> LEGS
    
    ARM -->|"torques"| SIM["sim.data.ctrl"]
    GRIP -->|"torques"| SIM
    BASE -->|"torques"| SIM
    TORSO -->|"torques"| SIM
    HEAD -->|"torques"| SIM
    LEGS -->|"torques"| SIM
```

Sources: [robosuite/controllers/composite/__init__.py:7-19](), [robosuite/robots/robot.py:492-503](), [robosuite/controllers/parts/controller_factory.py:145-159]()

#### Controller Initialization and Action Flow

```mermaid
sequenceDiagram
    participant ENV as "Environment.__init__()"
    participant ROBOT as "Robot.__init__()"
    participant CC_FACTORY as "composite_controller_factory()"
    participant CC as "CompositeController"
    participant PC_FACTORY as "controller_factory()"
    
    ENV->>ROBOT: "Robot(composite_controller_config)"
    ROBOT->>ROBOT: "_load_controller()"
    ROBOT->>CC_FACTORY: "composite_controller_factory(type, sim, robot_model, grippers)"
    CC_FACTORY->>CC: "CompositeController(sim, robot_model, grippers)"
    ROBOT->>ROBOT: "_load_arm_controllers()"
    ROBOT->>PC_FACTORY: "controller_factory(part_name, type, params)"
    ROBOT->>CC: "load_controller_config(part_controller_config)"
    ROBOT->>ROBOT: "enable_parts()"
    
    ENV->>ROBOT: "control(action, policy_step=True)"
    ROBOT->>CC: "update_state()"
    ROBOT->>CC: "set_goal(action)"
    ROBOT->>CC: "run_controller(enabled_parts)"
    CC->>PC_FACTORY: "controller.run_controller()"
    PC_FACTORY->>ROBOT: "applied_action_dict"
    ROBOT->>ROBOT: "sim.data.ctrl[actuator_indexes] = applied_action"
```

Sources: [robosuite/robots/robot.py:137-141](), [robosuite/robots/fixed_base_robot.py:46-60](), [robosuite/controllers/composite/__init__.py:7-19](), [robosuite/robots/fixed_base_robot.py:144-153]()

## Controller Types

Robosuite provides several composite controller implementations in `REGISTERED_COMPOSITE_CONTROLLERS_DICT`:

### 1. CompositeController (BASIC)

The base `CompositeController` class provides basic coordination by distributing action vector segments to individual part controllers without imposing higher-level control policies. Each part controller operates independently using its configured control algorithm.

Example configuration for a bimanual robot:
- `OSC_POSE` for right/left arms
- `JOINT_POSITION` for torso
- `JOINT_VELOCITY` for mobile base

### 2. WholeBodyIK

The `WholeBodyIK` class extends `CompositeController` to provide inverse kinematics control across the entire robot body. It computes coordinated joint positions for multiple body parts to achieve specified end-effector poses.

### 3. WholeBodyMinkIK

An advanced IK controller using the `mink` library for more sophisticated whole-body inverse kinematics with constraints and optimization.

### 4. HybridMobileBase

The `HybridMobileBase` class coordinates arm control with mobile base movement, enabling smooth transitions between stationary manipulation and mobile navigation.

| Controller Type | Class | Use Case |
|-----------------|-------|----------|
| `BASIC` | `CompositeController` | Independent part control |
| `WHOLE_BODY_IK` | `WholeBodyIK` | Coordinated IK control |
| `WHOLE_BODY_MINK_IK` | `WholeBodyMinkIK` | Advanced IK with constraints |
| `HYBRID_MOBILE_BASE` | `HybridMobileBase` | Mobile manipulation |

Sources: [robosuite/controllers/composite/__init__.py:1-19](), [robosuite/controllers/composite/composite_controller_factory.py:107-113]()

## Controller Configuration

Composite controllers are configured through JSON configuration files that specify the controller type and parameters for each body part.

### Configuration Structure

A typical configuration file contains:
1. The composite controller type
2. Controller-specific configurations
3. Body part definitions with their respective controller types and parameters

Example of a configuration structure:

```
{
    "type": "BASIC",
    "body_parts": {
        "right": {
            "type": "OSC_POSE",
            "input_max": 1,
            "input_min": -1,
            ...
        },
        "left": {
            "type": "OSC_POSE",
            ...
        },
        "torso": {
            "type": "JOINT_POSITION",
            ...
        },
        ...
    }
}
```

Sources: [robosuite/controllers/config/robots/default_panda_dex.json:1-30](), [robosuite/controllers/config/default/composite/whole_body_mink_ik.json:1-101]()

### Loading Controller Configurations

The `load_composite_controller_config()` function loads configurations from three sources:

1. **Default controllers**: Located in `robosuite/controllers/config/default/composite/`
2. **Robot-specific defaults**: Located in `robosuite/controllers/config/robots/default_{robot_name}.json`
3. **Custom configuration files**: User-specified JSON paths

```python
# Loading a default controller by name
config = load_composite_controller_config(controller="BASIC")

# Loading robot's default controller
config = load_composite_controller_config(robot="Panda")

# Loading custom configuration file
config = load_composite_controller_config(controller="/path/to/config.json")
```

The function performs validation using `validate_composite_controller_config()` and handles legacy configurations via `refactor_composite_controller_config()` for backward compatibility with robosuite versions ≤1.4.1.

Sources: [robosuite/controllers/composite/composite_controller_factory.py:73-138](), [robosuite/controllers/composite/composite_controller_factory.py:13-20](), [robosuite/controllers/composite/composite_controller_factory.py:40-70]()

## Integration with Robot Types

Different robot types initialize composite controllers in specific ways:

#### Robot Class Hierarchy and Controller Integration

```mermaid
classDiagram
    class Robot {
        +composite_controller_config : dict
        +composite_controller : CompositeController
        +_load_controller() : abstract
        +control(action, policy_step)
        +_load_arm_controllers()
        +_postprocess_part_controller_config()
        +enable_parts()
    }
    
    class FixedBaseRobot {
        +_load_controller()
        +setup_references()
        +action_limits
    }
    
    class MobileRobot {
        +_load_controller()
        +_load_base_controller()
        +_load_torso_controller()
        +_load_head_controller()
    }
    
    class WheeledRobot {
        +_load_controller()
    }
    
    class LeggedRobot {
        +_load_controller()
        +_load_leg_controllers()
        +is_legs_actuated
    }
    
    Robot <|-- FixedBaseRobot
    Robot <|-- MobileRobot
    MobileRobot <|-- WheeledRobot
    MobileRobot <|-- LeggedRobot
    
    class CompositeController {
        +load_controller_config(part_configs, composite_configs)
        +update_state()
        +set_goal(action)
        +run_controller(enabled_parts)
        +action_limits
        +_action_split_indexes
    }
    
    Robot o-- CompositeController : "self.composite_controller"
    
    note for Robot "Lines 135-141: Creates composite_controller\nvia composite_controller_factory()"
    note for FixedBaseRobot "Lines 46-60: Arms + grippers only"
    note for MobileRobot "Adds base, torso, head controllers"
    note for LeggedRobot "Lines 100-101: Adds leg controllers"
```

Sources: [robosuite/robots/robot.py:135-141](), [robosuite/robots/fixed_base_robot.py:41-60](), [robosuite/robots/mobile_robot.py:1-300](), [robosuite/robots/wheeled_robot.py:42-67](), [robosuite/robots/legged_robot.py:83-111]()

### Robot-specific Controller Loading

Each robot class implements `_load_controller()` to configure appropriate part controllers:

| Robot Type | Method Calls | Parts Controlled |
|------------|--------------|------------------|
| `FixedBaseRobot` | `_load_arm_controllers()` | Arms, grippers |
| `WheeledRobot` | `_load_arm_controllers()` + `_load_base_controller()` + `_load_torso_controller()` + `_load_head_controller()` | Arms, grippers, wheeled base, torso, head |
| `LeggedRobot` | Same as wheeled + `_load_leg_controllers()` | Arms, grippers, legs, torso, head |

The initialization sequence is:
1. `composite_controller_factory()` creates the composite controller
2. `_load_[part]_controllers()` configure individual part controllers
3. `_postprocess_part_controller_config()` validates configurations
4. `composite_controller.load_controller_config()` initializes the composite controller
5. `enable_parts()` activates relevant body parts

Sources: [robosuite/robots/fixed_base_robot.py:46-60](), [robosuite/robots/wheeled_robot.py:54-67](), [robosuite/robots/legged_robot.py:95-111](), [robosuite/robots/robot.py:143-160]()

## Action Processing Flow

The action processing follows a precise sequence in the `Robot.control()` method:

### Control Flow Steps

```mermaid
sequenceDiagram
    participant ENV as "Environment"
    participant ROBOT as "Robot.control()"
    participant CC as "CompositeController"
    participant PC as "Part Controllers"
    participant SIM as "sim.data.ctrl"
    
    ENV->>ROBOT: "control(action, policy_step=True)"
    ROBOT->>CC: "update_state()"
    
    alt policy_step == True
        ROBOT->>CC: "set_goal(action)"
    end
    
    ROBOT->>CC: "run_controller(enabled_parts)"
    CC->>PC: "controller.run_controller() for each part"
    PC->>CC: "applied_action per part"
    CC->>ROBOT: "applied_action_dict"
    
    loop for each part_name, applied_action in dict
        ROBOT->>ROBOT: "actuator_indexes = _ref_actuators_indexes_dict[part_name]"
        ROBOT->>ROBOT: "applied_action = np.clip(applied_action, low, high)"
        ROBOT->>SIM: "sim.data.ctrl[actuator_indexes] = applied_action"
    end
    
    alt policy_step == True
        ROBOT->>ROBOT: "recent_qpos.push(_joint_positions)"
        ROBOT->>ROBOT: "recent_actions.push(action)"
        ROBOT->>ROBOT: "recent_torques.push(torques)"
    end
```

### Implementation Details

The actual implementation varies by robot type but follows this pattern:

1. **State Update**: `composite_controller.update_state()` refreshes internal state
2. **Goal Setting**: `composite_controller.set_goal(action)` distributes action to parts
3. **Control Execution**: `composite_controller.run_controller(enabled_parts)` runs part controllers
4. **Actuator Application**: Results applied to `sim.data.ctrl[actuator_indexes]`
5. **Buffer Updates**: If `policy_step=True`, update tracking buffers

Sources: [robosuite/robots/fixed_base_robot.py:144-177](), [robosuite/robots/wheeled_robot.py:119-157](), [robosuite/robots/legged_robot.py:181-220]()

## Usage Examples

### Creating Environment with Composite Controller

```python
import robosuite as suite
from robosuite.controllers.composite.composite_controller_factory import load_composite_controller_config

# Method 1: Load default controller for robot
config = load_composite_controller_config(robot="Panda")

# Method 2: Load specific controller type
config = load_composite_controller_config(controller="WHOLE_BODY_IK")

# Method 3: Load custom configuration file
config = load_composite_controller_config(controller="path/to/custom_config.json")

# Create environment with composite controller
env = suite.make(
    "Lift",
    robots="Panda",
    controller_configs=config,
    has_renderer=True,
    control_freq=20
)
```

Sources: [robosuite/controllers/composite/composite_controller_factory.py:73-138](), [robosuite/demos/demo_control.py:99-103]()

### Converting Legacy Part Controller Configs

For backward compatibility with robosuite ≤1.4.1, use `refactor_composite_controller_config()`:

```python
from robosuite.controllers.composite.composite_controller_factory import refactor_composite_controller_config

# Load legacy part controller config
arm_controller_config = suite.load_part_controller_config(default_controller="OSC_POSE")

# Convert to composite controller format
robot_type = "Panda"
arms = ["right"]  # or ["right", "left"] for bimanual
composite_config = refactor_composite_controller_config(
    arm_controller_config, robot_type, arms
)

# Use in environment creation
env = suite.make(
    env_name="Lift",
    robots=robot_type,
    controller_configs=composite_config
)
```

Sources: [robosuite/demos/demo_control.py:101-103](), [robosuite/controllers/composite/composite_controller_factory.py:40-70]()

## Common Issues and Solutions

| Issue | Possible Cause | Solution | Code Reference |
|-------|---------------|----------|----------------|
| `AssertionError: [controller] not found` | Invalid controller name | Check `REGISTERED_COMPOSITE_CONTROLLERS_DICT.keys()` | [robosuite/controllers/composite/__init__.py:8]() |
| `FileNotFoundError: Error opening controller filepath` | Missing config file | Verify path in `load_composite_controller_config()` | [robosuite/controllers/composite/composite_controller_factory.py:122-126]() |
| `ValueError: Missing top-level key: type` | Invalid config format | Ensure config has required keys: `type`, `body_parts` | [robosuite/controllers/composite/composite_controller_factory.py:14-19]() |
| Action dimension mismatch | Wrong action space | Check `robot.action_limits` and `composite_controller.action_limits` | [robosuite/robots/robot.py:574-578]() |
| Part not controlled | Part not enabled | Call `robot.enable_parts()` or check `_enabled_parts` | [robosuite/robots/robot.py:134]() |

### Debugging Controller Issues

1. **Check available controllers**: `from robosuite.controllers.composite import ALL_COMPOSITE_CONTROLLERS`
2. **Validate configuration**: Use `validate_composite_controller_config(config)`
3. **Inspect action dimensions**: Check `robot.action_dim` and `robot.action_limits`
4. **Enable debug logging**: Use `ROBOSUITE_DEFAULT_LOGGER` for detailed error messages

Sources: [robosuite/controllers/composite/composite_controller_factory.py:13-26](), [robosuite/robots/robot.py:574-578](), [robosuite/utils/log_utils.py:1-50]()

## Conclusion

Composite Controllers are a powerful abstraction in robosuite that allow coordinated control of complex robots with multiple body parts. By selecting the appropriate composite controller and configuring it correctly, you can achieve a wide range of robot behaviors from simple independent joint control to coordinated whole-body movements.

For more details on the specific part controllers used by composite controllers, see [Part Controllers](#4.1). For information about inverse kinematics controllers specifically, see [Inverse Kinematics](#4.3).

---

# Page: Inverse Kinematics

# Inverse Kinematics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robosuite/controllers/composite/composite_controller.py](robosuite/controllers/composite/composite_controller.py)
- [robosuite/controllers/config/default/composite/whole_body_ik.json](robosuite/controllers/config/default/composite/whole_body_ik.json)
- [robosuite/controllers/config/robots/default_gr1.json](robosuite/controllers/config/robots/default_gr1.json)
- [robosuite/controllers/config/robots/default_tiago_whole_body_ik.json](robosuite/controllers/config/robots/default_tiago_whole_body_ik.json)
- [robosuite/devices/mjgui.py](robosuite/devices/mjgui.py)
- [robosuite/examples/third_party_controller/default_mink_ik_gr1.json](robosuite/examples/third_party_controller/default_mink_ik_gr1.json)
- [robosuite/examples/third_party_controller/mink_controller.py](robosuite/examples/third_party_controller/mink_controller.py)
- [robosuite/examples/third_party_controller/teleop_mink.py](robosuite/examples/third_party_controller/teleop_mink.py)
- [robosuite/scripts/check_custom_robot_model.py](robosuite/scripts/check_custom_robot_model.py)
- [robosuite/scripts/collect_human_demonstrations.py](robosuite/scripts/collect_human_demonstrations.py)
- [robosuite/utils/ik_utils.py](robosuite/utils/ik_utils.py)
- [tests/test_controllers/test_composite_controllers.py](tests/test_controllers/test_composite_controllers.py)

</details>



This document covers the inverse kinematics (IK) systems in robosuite that convert Cartesian space targets (end-effector poses) to joint space commands. For information about the broader controller architecture, see [Controller System](#4). For details about individual part controllers that receive IK outputs, see [Part Controllers](#4.1).

## Overview

Robosuite provides two inverse kinematics solutions for whole-body robot control:

1. **Built-in IK Solver** - A damped least-squares implementation with nullspace control
2. **Mink Integration** - Third-party library integration for advanced IK capabilities

Both IK solvers are used within composite controllers to enable high-level Cartesian control of robot end-effectors while automatically handling joint-level coordination.

```mermaid
graph TD
    subgraph "IK System Architecture"
        USER_INPUT["User Cartesian Commands<br/>(poses, deltas)"]
        
        subgraph "IK Solvers"
            IK_SOLVER["IKSolver<br/>(Built-in)"]
            IK_MINK["IKSolverMink<br/>(Third-party)"]
        end
        
        subgraph "Composite Controllers"
            WB_IK["WholeBodyIK"]
            WB_MINK["WholeBodyMinkIK"]
        end
        
        subgraph "Part Controllers"
            JOINT_POS["JOINT_POSITION"]
            JOINT_VEL["JOINT_VELOCITY"]
            JOINT_TOR["JOINT_TORQUE"]
        end
        
        ROBOT_JOINTS["Robot Joint Commands"]
    end
    
    USER_INPUT --> IK_SOLVER
    USER_INPUT --> IK_MINK
    
    IK_SOLVER --> WB_IK
    IK_MINK --> WB_MINK
    
    WB_IK --> JOINT_POS
    WB_MINK --> JOINT_POS
    
    JOINT_POS --> ROBOT_JOINTS
    JOINT_VEL --> ROBOT_JOINTS
    JOINT_TOR --> ROBOT_JOINTS
```

Sources: [robosuite/utils/ik_utils.py:15-328](), [robosuite/examples/third_party_controller/mink_controller.py:135-581](), [robosuite/controllers/composite/composite_controller.py:406-479]()

## Built-in IK Solver

The `IKSolver` class provides a damped least-squares inverse kinematics implementation with nullspace control for redundancy resolution.

### Core Implementation

The solver computes joint velocities using the equation:
```
dq = J^T (JJ^T + λI)^(-1) * twist + (I - J^+ J) * K_n * (q_0 - q)
```

Where:
- `J` is the Jacobian matrix
- `λ` is the damping parameter  
- `twist` is the desired end-effector velocity
- `K_n` are nullspace gains
- `q_0` is the reference posture

```mermaid
graph LR
    subgraph "IKSolver Process Flow"
        TARGET_POSE["Target Poses<br/>(position + orientation)"]
        CURRENT_STATE["Current Robot State<br/>(joint positions)"]
        
        COMPUTE_ERROR["Compute Pose Error<br/>dx = target - current"]
        COMPUTE_JAC["Compute Jacobian<br/>mj_jacSite()"]
        COMPUTE_TWIST["Convert to Twist<br/>linear + angular velocity"]
        
        SOLVE_IK["Damped Least Squares<br/>dq = J^T(JJ^T + λI)^(-1) * twist"]
        NULLSPACE["Nullspace Control<br/>+ (I - J^+J) * K_n * (q_0 - q)"]
        
        INTEGRATE["Integrate Joint Velocities<br/>q_des = q + dq * dt"]
        CLIP_JOINTS["Clip to Joint Limits<br/>np.clip(q_des, q_min, q_max)"]
        
        JOINT_TARGETS["Joint Position Targets"]
    end
    
    TARGET_POSE --> COMPUTE_ERROR
    CURRENT_STATE --> COMPUTE_ERROR
    CURRENT_STATE --> COMPUTE_JAC
    
    COMPUTE_ERROR --> COMPUTE_TWIST
    COMPUTE_JAC --> SOLVE_IK
    COMPUTE_TWIST --> SOLVE_IK
    
    SOLVE_IK --> NULLSPACE
    NULLSPACE --> INTEGRATE
    INTEGRATE --> CLIP_JOINTS
    CLIP_JOINTS --> JOINT_TARGETS
```

Sources: [robosuite/utils/ik_utils.py:264-327]()

### Input Modes and Reference Frames

The `IKSolver` supports multiple input representations and coordinate frames:

| Parameter | Options | Description |
|-----------|---------|-------------|
| `input_action_repr` | `absolute`, `relative`, `relative_pose` | How target poses are specified |
| `input_rotation_repr` | `axis_angle`, `quat_wxyz` | Rotation representation format |
| `input_type` | `keyboard`, `mocap`, `pkl` | Input source type |

Sources: [robosuite/utils/ik_utils.py:65-66](), [robosuite/utils/ik_utils.py:228-262]()

### Configuration Parameters

Key configuration parameters for the built-in IK solver:

| Parameter | Type | Description |
|-----------|------|-------------|
| `damping` | float | Pseudo-inverse damping (default: 5e-2) |
| `integration_dt` | float | Integration timestep (default: 0.1) |
| `max_dq` | float | Maximum joint velocity limit |
| `max_dq_torso` | float | Specific limit for torso joints |
| `nullspace_gains` | Dict[str, float] | Per-joint nullspace weights |

Sources: [robosuite/utils/ik_utils.py:21-24](), [robosuite/controllers/config/default/composite/whole_body_ik.json:19-25]()

## Mink Integration

The `IKSolverMink` class integrates the third-party `mink` library for advanced inverse kinematics with additional features like center-of-mass control and weighted posture tasks.

### Advanced Features

```mermaid
graph TD
    subgraph "Mink IK Solver Features"
        FRAME_TASKS["Frame Tasks<br/>(end-effector poses)"]
        POSTURE_TASK["Weighted Posture Task<br/>(joint angle preferences)"]
        COM_TASK["Center of Mass Task<br/>(balance control)"]
        
        MINK_CONFIG["Mink Configuration<br/>(costs, weights, damping)"]
        
        SOLVE_QP["Quadratic Program Solver<br/>mink.solve_ik()"]
        
        JOINT_VEL["Joint Velocities"]
        INTEGRATE["Configuration.integrate_inplace()"]
        JOINT_POS["Joint Positions"]
    end
    
    FRAME_TASKS --> SOLVE_QP
    POSTURE_TASK --> SOLVE_QP
    COM_TASK --> SOLVE_QP
    MINK_CONFIG --> SOLVE_QP
    
    SOLVE_QP --> JOINT_VEL
    JOINT_VEL --> INTEGRATE
    INTEGRATE --> JOINT_POS
```

Sources: [robosuite/examples/third_party_controller/mink_controller.py:235-258](), [robosuite/examples/third_party_controller/mink_controller.py:449-451]()

### Task Hierarchy

The mink solver uses a task-based approach with different cost functions:

| Task Type | Purpose | Configuration |
|-----------|---------|---------------|
| `FrameTask` | End-effector pose control | `hand_pos_cost`, `hand_ori_cost` |
| `WeightedPostureTask` | Joint angle preferences | `posture_weights` per joint |
| `ComTask` | Center of mass control | `com_cost` (optional) |

Sources: [robosuite/examples/third_party_controller/mink_controller.py:250-257](), [robosuite/examples/third_party_controller/default_mink_ik_gr1.json:14-27]()

### Reference Frame Transformations

The mink solver supports coordinate frame transformations for different input reference frames:

```mermaid
graph LR
    subgraph "Coordinate Frame Support"
        INPUT_FRAME["Input Frame<br/>(world, base, eef)"]
        
        TRANSFORM_CHECK{"Frame != world?"}
        APPLY_TRANSFORM["Apply Transformation<br/>transform_pose()"]
        
        WORLD_FRAME["World Frame Coordinates"]
        MINK_SOLVER["Mink IK Solver"]
    end
    
    INPUT_FRAME --> TRANSFORM_CHECK
    TRANSFORM_CHECK -->|Yes| APPLY_TRANSFORM
    TRANSFORM_CHECK -->|No| WORLD_FRAME
    APPLY_TRANSFORM --> WORLD_FRAME
    WORLD_FRAME --> MINK_SOLVER
```

Sources: [robosuite/examples/third_party_controller/mink_controller.py:370-397]()

## Composite Controllers Using IK

Both IK solvers are integrated into composite controllers that coordinate whole-body robot control.

### WholeBodyIK Controller

The `WholeBodyIK` class uses the built-in `IKSolver` as its joint action policy:

```mermaid
graph TD
    subgraph "WholeBodyIK Controller"
        USER_ACTION["User Action Vector"]
        
        IK_SOLVER_BUILTIN["IKSolver<br/>(Built-in)"]
        ACTION_SPLIT["Action Split<br/>IK vs other parts"]
        
        PART_CONTROLLERS["Part Controllers<br/>(arms, torso, head, etc.)"]
        
        JOINT_COMMANDS["Joint Commands"]
    end
    
    USER_ACTION --> ACTION_SPLIT
    ACTION_SPLIT --> IK_SOLVER_BUILTIN
    ACTION_SPLIT --> PART_CONTROLLERS
    
    IK_SOLVER_BUILTIN --> PART_CONTROLLERS
    PART_CONTROLLERS --> JOINT_COMMANDS
```

Sources: [robosuite/controllers/composite/composite_controller.py:406-479]()

### WholeBodyMinkIK Controller  

The `WholeBodyMinkIK` class uses the mink-based `IKSolverMink`:

```mermaid
graph TD
    subgraph "WholeBodyMinkIK Controller"
        USER_ACTION_MINK["User Action Vector"]
        
        IK_SOLVER_MINK_INST["IKSolverMink<br/>(Mink-based)"]
        ACTION_SPLIT_MINK["Action Split<br/>IK vs other parts"]
        
        PART_CONTROLLERS_MINK["Part Controllers<br/>(arms, torso, head, etc.)"]
        
        JOINT_COMMANDS_MINK["Joint Commands"]
    end
    
    USER_ACTION_MINK --> ACTION_SPLIT_MINK
    ACTION_SPLIT_MINK --> IK_SOLVER_MINK_INST
    ACTION_SPLIT_MINK --> PART_CONTROLLERS_MINK
    
    IK_SOLVER_MINK_INST --> PART_CONTROLLERS_MINK
    PART_CONTROLLERS_MINK --> JOINT_COMMANDS_MINK
```

Sources: [robosuite/examples/third_party_controller/mink_controller.py:490-581]()

## Configuration Examples

### Built-in IK Configuration

Example configuration for the built-in IK solver:

```json
{
    "type": "WHOLE_BODY_IK",
    "composite_controller_specific_configs": {
        "ref_name": ["gripper0_right_grip_site", "gripper0_left_grip_site"],
        "actuation_part_names": ["torso", "head", "right", "left"],
        "nullspace_joint_weights": {
            "robot0_torso_waist_yaw": 100.0,
            "robot0_l_shoulder_pitch": 4.0
        },
        "ik_pseudo_inverse_damping": 5e-2,
        "ik_integration_dt": 1e-1,
        "ik_input_rotation_repr": "axis_angle"
    }
}
```

Sources: [robosuite/controllers/config/default/composite/whole_body_ik.json:1-26]()

### Mink IK Configuration

Example configuration for the mink IK solver:

```json
{
    "type": "WHOLE_BODY_MINK_IK",
    "composite_controller_specific_configs": {
        "ref_name": ["gripper0_right_grip_site", "gripper0_left_grip_site"],
        "actuation_part_names": ["torso", "head", "right", "left"],
        "ik_posture_weights": {
            "robot0_torso_waist_roll": 200.0,
            "robot0_l_shoulder_pitch": 4.0
        },
        "ik_hand_pos_cost": 1.0,
        "ik_hand_ori_cost": 0.5,
        "ik_input_ref_frame": "base"
    }
}
```

Sources: [robosuite/examples/third_party_controller/default_mink_ik_gr1.json:1-28]()

## Usage in Teleoperation

Both IK solvers are commonly used in teleoperation scenarios where human operators specify Cartesian targets:

```mermaid
graph LR
    subgraph "Teleoperation with IK"
        DEVICE_INPUT["Device Input<br/>(mouse, keyboard, spacemouse)"]
        MOCAP_TARGETS["Mocap Target Poses<br/>(world coordinates)"]
        
        IK_TRANSFORM["Reference Frame Transform<br/>(if needed)"]
        IK_SOLVE["IK Solver<br/>(built-in or mink)"]
        
        JOINT_TARGETS_TELE["Joint Targets"]
        ROBOT_CONTROL["Robot Control"]
    end
    
    DEVICE_INPUT --> MOCAP_TARGETS
    MOCAP_TARGETS --> IK_TRANSFORM
    IK_TRANSFORM --> IK_SOLVE
    IK_SOLVE --> JOINT_TARGETS_TELE
    JOINT_TARGETS_TELE --> ROBOT_CONTROL
```

Sources: [robosuite/devices/mjgui.py:119-188](), [robosuite/scripts/collect_human_demonstrations.py:74-84](), [robosuite/examples/third_party_controller/teleop_mink.py:22-84]()

---

# Page: Teleoperation and Devices

# Teleoperation and Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robosuite/controllers/composite/composite_controller.py](robosuite/controllers/composite/composite_controller.py)
- [robosuite/devices/device.py](robosuite/devices/device.py)
- [robosuite/devices/keyboard.py](robosuite/devices/keyboard.py)
- [robosuite/devices/mjgui.py](robosuite/devices/mjgui.py)
- [robosuite/devices/spacemouse.py](robosuite/devices/spacemouse.py)
- [robosuite/examples/third_party_controller/teleop_mink.py](robosuite/examples/third_party_controller/teleop_mink.py)
- [robosuite/scripts/check_custom_robot_model.py](robosuite/scripts/check_custom_robot_model.py)
- [robosuite/scripts/collect_human_demonstrations.py](robosuite/scripts/collect_human_demonstrations.py)
- [robosuite/utils/ik_utils.py](robosuite/utils/ik_utils.py)
- [robosuite/utils/input_utils.py](robosuite/utils/input_utils.py)

</details>



This page documents the teleoperation system in robosuite, which enables users to control robots using various input devices. The system provides a unified interface for different input devices while handling the conversion of human inputs to robot control commands. For information about collecting human demonstrations with these devices, see [Human Demonstration Collection](#5.3).

## 1. Teleoperation System Overview

The teleoperation system enables real-time control of simulated robots using physical input devices. It supports different control schemes and input devices, allowing users to interact with robots in an intuitive manner.

```mermaid
flowchart TD
    subgraph "Teleoperation System"
        A["Input Device"] --> B["Device Interface"]
        B --> C["input2action()"]
        C --> D["Robot Actions"]
        D --> E["Environment step()"]
        E --> F["Robot Movement"]
        F --> G["Visual Feedback"]
        G --> A
    end
    
    subgraph "Input Devices"
        H["Keyboard"] --> A
        I["SpaceMouse"] --> A
        J["DualSense"] --> A
        K["MJGUI"] --> A
    end
    
    subgraph "Robot Control"
        D --> L["Controller System"]
        L --> M["IK or OSC Controller"]
        M --> N["Joint Commands"]
    end
```

The teleoperation system provides:
1. A unified interface for various input devices
2. Input mapping from device space to robot action space
3. Support for multiple robots and multi-armed robots
4. Integration with different controllers (OSC, IK, etc.)

Sources: [robosuite/devices/device.py:10-271](), [robosuite/demos/demo_device_control.py:1-307]()

## 2. Device Interface

The core of the teleoperation system is the abstract `Device` class that defines a common interface for all input devices.

```mermaid
classDiagram
    class Device {
        <<abstract>>
        +env: RobotEnv
        +all_robot_arms: List
        +num_robots: int
        +active_robot: int
        +active_arm_index: int
        +grasp_states: List
        +base_modes: List
        +_reset_internal_state()
        +start_control()
        +get_controller_state()*
        +_postprocess_device_outputs(dpos, drotation)*
        +input2action(mirror_actions)
        +get_arm_action(robot, arm, norm_delta, goal_update_mode)
    }
    
    Device <|-- Keyboard
    Device <|-- SpaceMouse
    Device <|-- DualSense
    
    class Keyboard {
        +pos_sensitivity: float
        +rot_sensitivity: float
        +on_press(key)
        +on_release(key)
    }
    
    class SpaceMouse {
        +device: HID
        +thread: Thread
        +run()
        +control: array
        +control_gripper: float
    }
    
    class DualSense {
        +device: HID
        +thread: Thread
        +state: DSState
        +run()
        +control: array
        +control_gripper: float
    }
```

The `Device` class provides:

1. **State Management**
   - Tracking multiple robots and robot arms
   - Managing active robot and arm selection
   - Tracking gripper states

2. **Input Processing**
   - `get_controller_state()`: Abstract method to retrieve raw device inputs
   - `input2action()`: Converts device inputs to normalized robot actions
   - `get_arm_action()`: Generates appropriate actions based on controller type

3. **Control Flow**
   - `start_control()`: Initializes the device for control
   - `_reset_internal_state()`: Resets internal tracking state

Sources: [robosuite/devices/device.py:10-271]()

## 3. Supported Devices

The teleoperation system currently supports three main input devices, each with its own characteristics and control schemes.

### 3.1 Keyboard

The `Keyboard` device provides a simple way to control robots using standard keyboard inputs.

| Key | Command |
|-----|---------|
| Arrow keys | Move horizontally in x-y plane |
| ., ; | Move vertically |
| e, r | Rotate (roll) |
| y, h | Rotate (pitch) |
| o, p | Rotate (yaw) |
| Space | Toggle gripper (open/close) |
| Ctrl+q | Reset simulation |
| b | Toggle arm/base mode (if applicable) |
| s | Switch active arm (if multi-armed robot) |
| = | Switch active robot (if multi-robot environment) |

The keyboard input is captured using a key listener, with callbacks for key press and release events.

Sources: [robosuite/devices/keyboard.py:1-199]()

### 3.2 SpaceMouse

The `SpaceMouse` device supports the 3DConnexion SpaceMouse, a 6-DOF input device that allows intuitive 3D navigation.

```mermaid
flowchart LR
    A["SpaceMouse\nHardware"] --> B["HID Interface"]
    B --> C["Raw Input Data"]
    C --> D["convert()"]
    D --> E["scale_to_control()"]
    E --> F["Control Values\n(x, y, z, roll, pitch, yaw)"]
    F --> G["Device.input2action()"]
    
    subgraph "Button Controls"
        H["Left Button"] --> I["Toggle Gripper"]
        J["Right Button"] --> K["Reset Simulation"]
    end
```

Key features:
- 6-DOF control (x, y, z, roll, pitch, yaw)
- Side buttons for gripper control and reset
- Continuous input via dedicated thread
- Sensitivity adjustment for position and rotation

Sources: [robosuite/devices/spacemouse.py:1-379](), [robosuite/macros.py:37-39]()

### 3.3 DualSense

The `DualSense` device supports the PlayStation DualSense controller, providing an ergonomic input option.

| Control | Command |
|---------|---------|
| Left joystick (LX/LY) | Move horizontally in x-y plane |
| L2 Trigger (+ L1) | Move vertically (up/down) |
| Right joystick (RX/RY) | Rotate (roll/pitch) |
| R2 Trigger (+ R1) | Rotate (yaw) |
| Circle button | Close gripper (when held) |
| Square button | Reset simulation |
| Triangle button | Toggle arm/base mode |
| Direction pad (Left/Right) | Switch active arm |
| Direction pad (Up/Down) | Switch active robot |

The implementation supports both USB and Bluetooth connections, with automatic detection of the connection type.

Sources: [robosuite/devices/dualsense.py:1-596](), [robosuite/macros.py:41-43]()

## 4. Implementation Details

### 4.1 Input to Action Pipeline

The process of converting device inputs to robot actions follows a consistent pipeline:

```mermaid
flowchart TD
    A["Raw Device Input"] --> B["get_controller_state()"]
    B --> C["dpos, rotation, raw_drotation, grasp, reset"]
    C --> D["_postprocess_device_outputs()"]
    D --> E["input2action()"]
    E --> F["get_arm_action()"]
    F --> G["Normalized Actions"]
    G --> H["Controller-Specific Actions"]
    H --> I["Robot Joint Commands"]
```

1. **Raw Input Acquisition**:
   Each device implementation reads raw inputs through its own mechanism (keyboard callbacks, HID interface, etc.)

2. **State Extraction**:
   `get_controller_state()` extracts standardized values:
   - `dpos`: Change in position (x, y, z)
   - `rotation`: Absolute orientation matrix
   - `raw_drotation`: Raw rotation changes (roll, pitch, yaw)
   - `grasp`: Gripper state (open/close)
   - `reset`: Reset signal

3. **Input Processing**:
   `_postprocess_device_outputs()` scales and normalizes inputs

4. **Action Mapping**:
   `input2action()` converts normalized inputs to robot-specific actions

5. **Controller Integration**:
   Different controller types (OSC, IK) interpret actions accordingly

Sources: [robosuite/devices/device.py:74-178](), [robosuite/demos/demo_device_control.py:262-307]()

### 4.2 Multi-Robot and Multi-Arm Support

The teleoperation system can control environments with multiple robots or multi-armed robots.

```mermaid
flowchart TD
    A["Device"] --> B["active_robot"]
    A --> C["active_arm_index"]
    B --> D["env.robots[active_robot]"]
    C --> E["robot.arms[active_arm_index]"]
    D --> F["Create Action Vectors"]
    E --> G["Apply Actions to\nSpecific Robot/Arm"]
    
    H["Input Commands"] --> I{"Switch Robot/Arm?"}
    I -- "Switch Arm\n(s key)" --> J["Increment active_arm_index"]
    I -- "Switch Robot\n(= key)" --> K["Increment active_robot"]
    J --> C
    K --> B
```

Key implementation details:
- Each device tracks the active robot and arm indices
- Devices provide methods to switch between robots and arms
- Actions are only applied to the active robot/arm
- State for inactive robots/arms is maintained between switches

Sources: [robosuite/devices/device.py:16-56](), [robosuite/demos/demo_device_control.py:275-297]()

## 5. Usage Examples

The teleoperation system is designed to be easy to use in a variety of scenarios.

### 5.1 Basic Device Control

```python
# Initialize environment
env = suite.make(
    "Lift",
    robots="Panda",
    has_renderer=True,
    control_freq=20
)

# Create device (Keyboard, SpaceMouse, or DualSense)
from robosuite.devices import Keyboard
device = Keyboard(env=env)

# If using keyboard, add callback to viewer
env.viewer.add_keypress_callback(device.on_press)

# Start control loop
device.start_control()
while True:
    # Get action from device
    action_dict = device.input2action()
    
    # Check for reset
    if action_dict is None:
        break
        
    # Apply action to robot
    action = robot.create_action_vector(action_dict)
    obs, reward, done, info = env.step(action)
    env.render()
```

For a complete example, see [demo_device_control.py](robosuite/demos/demo_device_control.py).

Sources: [robosuite/demos/demo_device_control.py:100-234]()

### 5.2 Advanced Use Cases

The teleoperation system can be extended for various specialized use cases:

1. **Sensor Corruption Simulation**:
   - Introduce delay and noise to sensor data
   - Test controller robustness to real-world sensor limitations
   - See [demo_sensor_corruption.py](robosuite/demos/demo_sensor_corruption.py)

2. **USD Export**:
   - Record teleoperated trajectories in USD format
   - Export to external renderers for high-quality visualization
   - See [demo_usd_export.py](robosuite/demos/demo_usd_export.py)

3. **Custom Device Integration**:
   - Extend the `Device` class to support new input devices
   - Implement required methods: `start_control()`, `get_controller_state()`, `_postprocess_device_outputs()`

Sources: [robosuite/demos/demo_sensor_corruption.py:1-305](), [robosuite/demos/demo_usd_export.py:1-231]()

## 6. System Requirements and Limitations

### 6.1 Requirements

- For SpaceMouse and DualSense: 
  - HID library (`hid` Python package)
  - Device drivers installed on the host system
  - For SpaceMouse: macOS officially supported (Linux support possible)
  - For DualSense: Requires additional setup for different connection modes

### 6.2 Limitations

- SpaceMouse implementation primarily supports macOS
- DualSense requires different handling for USB vs. Bluetooth connections
- Some controller types may not be fully supported with all devices
- Simulation frame rate affects control responsiveness

Sources: [robosuite/devices/spacemouse.py:13-35](), [robosuite/devices/__init__.py:3-13]()

## 7. Future Enhancements

Potential enhancements to the teleoperation system could include:

1. Support for additional input devices (VR controllers, haptic devices)
2. Improved force feedback mechanisms
3. Enhanced multi-user collaborative teleoperation
4. Integration with learning from demonstration systems
5. Better cross-platform support for all devices

Sources: [robosuite/demos/demo_device_control.py:1-89]()

---

# Page: Device Interface

# Device Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robosuite/devices/device.py](robosuite/devices/device.py)
- [robosuite/devices/keyboard.py](robosuite/devices/keyboard.py)
- [robosuite/devices/spacemouse.py](robosuite/devices/spacemouse.py)
- [robosuite/utils/input_utils.py](robosuite/utils/input_utils.py)

</details>



This document covers the Device Interface system in robosuite, which provides an abstraction layer for human input devices to control robots during teleoperation. The Device Interface enables consistent integration of various input devices (keyboard, SpaceMouse, etc.) with robosuite environments through a standardized API.

For information about specific device implementations, see [Supported Devices](#5.2). For demonstration collection workflows that use devices, see [Human Demonstration Collection](#5.3).

## Device Base Class Architecture

The `Device` class serves as an abstract base class defining the interface that all input devices must implement. It provides shared functionality for managing multi-armed and multi-robot environments while requiring concrete implementations to handle device-specific input processing.

```mermaid
classDiagram
    class Device {
        <<abstract>>
        +env: RobotEnv
        +all_robot_arms: List
        +num_robots: int
        +grasp_states: List[List[bool]]
        +active_arm_indices: List[int]
        +active_robot: int
        +base_modes: List[bool]
        +start_control()* 
        +get_controller_state()* Dict
        +input2action() Optional[Dict]
        +get_arm_action() Dict
        +_reset_internal_state()
        +_postprocess_device_outputs()* 
    }
    
    class SpaceMouse {
        +vendor_id: int
        +product_id: int
        +pos_sensitivity: float
        +rot_sensitivity: float
        +device: hid.device
        +x, y, z: float
        +roll, pitch, yaw: float
        +start_control()
        +get_controller_state() Dict
        +run()
        +on_press()
        +on_release()
        +_postprocess_device_outputs()
    }
    
    class Keyboard {
        +pos_sensitivity: float
        +rot_sensitivity: float
        +listener: Listener
        +rotation: ndarray
        +pos: ndarray
        +start_control()
        +get_controller_state() Dict
        +on_press()
        +on_release()
        +_postprocess_device_outputs()
    }

    Device <|-- SpaceMouse
    Device <|-- Keyboard
```

Sources: [robosuite/devices/device.py:10-271](), [robosuite/devices/spacemouse.py:104-372](), [robosuite/devices/keyboard.py:12-200]()

## Device State Management

Each device maintains internal state to track robot configuration and user input. The state management system handles multi-robot and multi-arm scenarios through indexed tracking.

| State Variable | Type | Purpose |
|---|---|---|
| `grasp_states` | `List[List[bool]]` | Gripper open/closed state per robot arm |
| `active_arm_indices` | `List[int]` | Currently active arm index per robot |
| `active_robot` | `int` | Currently active robot index |
| `base_modes` | `List[bool]` | Mobile base control mode per robot |
| `_prev_target` | `Dict` | Previous target poses for IK-based control |

```mermaid
stateDiagram-v2
    [*] --> DeviceCreated : __init__(env)
    DeviceCreated --> ControlStarted : start_control()
    ControlStarted --> ControlStarted : get_controller_state()
    ControlStarted --> ActionGenerated : input2action()
    ActionGenerated --> ControlStarted : continue
    ControlStarted --> Reset : reset signal
    Reset --> ControlStarted : _reset_internal_state()
    ControlStarted --> [*] : device shutdown
```

Sources: [robosuite/devices/device.py:27-37](), [robosuite/devices/device.py:195-209]()

## Input to Action Conversion Pipeline

The core functionality of the Device Interface is converting raw device input into robot action dictionaries through the `input2action` method. This pipeline processes device state and generates actions compatible with robosuite's controller system.

### Controller State Structure

The `get_controller_state` method returns a standardized dictionary:

```python
{
    "dpos": np.array([dx, dy, dz]),           # position delta
    "rotation": np.array([[...], [...], [...]]), # absolute rotation matrix  
    "raw_drotation": np.array([roll, pitch, yaw]), # rotation deltas
    "grasp": bool,                            # gripper state
    "reset": int,                            # reset signal
    "base_mode": int                         # mobile base control mode
}
```

### Action Dictionary Generation

The `input2action` method processes controller state and generates action dictionaries with keys for each robot component:

```mermaid
flowchart TD
    A["get_controller_state()"] --> B["Raw Device State"]
    B --> C["Mirror Actions Check"]
    C --> D["Reset Signal Check"]
    D --> E{Reset?}
    E -->|Yes| F["Return None"]
    E -->|No| G["Process Position/Rotation"]
    G --> H["_postprocess_device_outputs()"]
    H --> I["Generate Arm Actions"]
    I --> J["Generate Base Actions"]
    J --> K["Clip Actions [-1, 1]"]
    K --> L["Return Action Dict"]
    
    L --> M["Action Dict Keys:"]
    M --> N["{arm}_abs: absolute pose"]
    M --> O["{arm}_delta: delta pose"] 
    M --> P["{arm}_gripper: gripper action"]
    M --> Q["base: mobile base action"]
    M --> R["base_mode: base control mode"]
```

Sources: [robosuite/devices/device.py:74-178](), [robosuite/devices/device.py:180-271]()

## Device Implementation Pattern

Concrete device classes follow a consistent implementation pattern when extending the `Device` base class:

### Required Abstract Method Implementation

1. **`start_control()`** - Initialize device and reset internal state
2. **`get_controller_state()`** - Return current device state dictionary  
3. **`_postprocess_device_outputs()`** - Apply device-specific scaling and clipping

### Device-Specific Input Handling

Each device implements its own input capture mechanism:

```mermaid
graph TD
    subgraph "SpaceMouse Implementation"
        A["HID Device Thread"] --> B["run() method"]
        B --> C["Parse HID Messages"]
        C --> D["Update 6-DOF Values"]
        D --> E["Button State Processing"]
    end
    
    subgraph "Keyboard Implementation" 
        F["PyInput Listener"] --> G["on_press() / on_release()"]
        G --> H["Key Mapping Logic"]
        H --> I["Update Position/Rotation"]
        I --> J["Toggle State Management"]
    end
    
    subgraph "Common Interface"
        K["get_controller_state()"]
        L["Device State Dict"]
    end
    
    E --> K
    J --> K
    K --> L
```

### Sensitivity and Scaling Configuration

Device implementations include configurable sensitivity parameters and device-specific output scaling:

| Device | Position Scaling | Rotation Scaling | Implementation |
|---|---|---|---|
| SpaceMouse | `dpos * 125` | `drotation * 50` | [spacemouse.py:364-371]() |
| Keyboard | `dpos * 75` | `drotation * 1.5` | [keyboard.py:192-199]() |

Sources: [robosuite/devices/spacemouse.py:210-218](), [robosuite/devices/spacemouse.py:219-244](), [robosuite/devices/keyboard.py:77-85](), [robosuite/devices/keyboard.py:86-106]()

## Multi-Robot and Multi-Arm Support

The Device Interface provides built-in support for controlling multiple robots and multi-armed robots through indexed state management and dynamic switching:

### Active Component Selection

- **Active Robot**: `active_robot` property selects which robot receives commands
- **Active Arm**: `active_arm_index` property selects which arm on the active robot  
- **Base Mode**: `base_mode` property toggles between arm and mobile base control

### Runtime Switching

Devices support runtime switching between components via keyboard shortcuts:
- `s` key: Switch active arm
- `=` key: Switch active robot  
- `b` key: Toggle base mode (mobile robots)

Sources: [robosuite/devices/device.py:38-57](), [robosuite/devices/spacemouse.py:354-362](), [robosuite/devices/keyboard.py:174-187]()

---

# Page: Supported Devices

# Supported Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robosuite/demos/demo_device_control.py](robosuite/demos/demo_device_control.py)
- [robosuite/demos/demo_sensor_corruption.py](robosuite/demos/demo_sensor_corruption.py)
- [robosuite/demos/demo_usd_export.py](robosuite/demos/demo_usd_export.py)
- [robosuite/devices/__init__.py](robosuite/devices/__init__.py)
- [robosuite/devices/device.py](robosuite/devices/device.py)
- [robosuite/devices/dualsense.py](robosuite/devices/dualsense.py)
- [robosuite/devices/keyboard.py](robosuite/devices/keyboard.py)
- [robosuite/devices/spacemouse.py](robosuite/devices/spacemouse.py)
- [robosuite/macros.py](robosuite/macros.py)
- [robosuite/utils/input_utils.py](robosuite/utils/input_utils.py)

</details>



This document covers the input device system in robosuite, detailing the supported hardware devices for teleoperation and human demonstration collection. For information about the teleoperation pipeline and demonstration collection workflows, see [Device Interface](#5.1) and [Human Demonstration Collection](#5.3).

## Device Architecture Overview

The robosuite device system provides a unified interface for various input hardware through the `Device` base class. All supported devices implement the same core interface, enabling consistent robot control across different input modalities.

```mermaid
graph TD
    subgraph "Device Implementations"
        KB["Keyboard"]
        SM["SpaceMouse"] 
        DS["DualSense"]
        MJ["MJGUI"]
    end
    
    subgraph "Device Interface"
        DEV["Device"]
        STATE["get_controller_state()"]
        I2A["input2action()"]
        START["start_control()"]
    end
    
    subgraph "Robot Control Integration"
        ENV["RobotEnv"]
        ROBOT["Robot"]
        CTRL["Controllers"]
    end
    
    KB --> DEV
    SM --> DEV
    DS --> DEV
    MJ --> DEV
    
    DEV --> STATE
    DEV --> I2A
    DEV --> START
    
    I2A --> ENV
    ENV --> ROBOT
    ROBOT --> CTRL
```

**Device Control Flow**
```mermaid
sequenceDiagram
    participant User
    participant Device
    participant Environment
    participant Robot
    
    User->>Device: Hardware Input
    Device->>Device: get_controller_state()
    Device->>Device: input2action()
    Device->>Environment: Action Dictionary
    Environment->>Robot: Robot Action Vector
    Robot->>Robot: Execute Control
```

Sources: [robosuite/devices/device.py:10-271](), [robosuite/devices/__init__.py:1-14]()

## Device Base Class Interface

The `Device` class defines the core interface that all input devices must implement:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `start_control()` | Initialize device for control | None |
| `get_controller_state()` | Get raw device state | Dict |
| `input2action()` | Convert input to robot actions | Optional[Dict] |
| `_postprocess_device_outputs()` | Scale and clip outputs | Tuple |

**Key Device Properties:**
- `active_robot`: Currently controlled robot index
- `active_arm`: Currently controlled arm name  
- `grasp`: Current gripper state
- `base_mode`: Mobile base control mode flag

Sources: [robosuite/devices/device.py:58-69](), [robosuite/devices/device.py:74-178]()

## Keyboard Device

The `Keyboard` class provides basic teleoperation using standard keyboard inputs. It implements 6-DOF control through key mappings for position and orientation.

**Key Mappings:**
```mermaid
graph LR
    subgraph "Position Control"
        UP["↑ (Up Arrow)"] --> DX["-X Position"]
        DOWN["↓ (Down Arrow)"] --> PX["+X Position"] 
        LEFT["← (Left Arrow)"] --> DY["-Y Position"]
        RIGHT["→ (Right Arrow)"] --> PY["+Y Position"]
        DOT[". (Period)"] --> DZ["-Z Position"]
        SEMI["; (Semicolon)"] --> PZ["+Z Position"]
    end
    
    subgraph "Orientation Control"
        E["e"] --> RX1["+Roll"]
        R["r"] --> RX2["-Roll"]
        Y["y"] --> RY1["+Pitch"]
        H["h"] --> RY2["-Pitch"]
        P["p"] --> RZ1["+Yaw"]
        O["o"] --> RZ2["-Yaw"]
    end
    
    subgraph "Action Control"
        SPACE["Space"] --> GRIP["Toggle Gripper"]
        Q["Ctrl+q"] --> RESET["Reset"]
        B["b"] --> BASE["Toggle Base Mode"]
        S["s"] --> ARM["Switch Arm"]
        EQ["="] --> ROB["Switch Robot"]
    end
```

**Implementation Details:**
- Maintains absolute rotation matrix updated incrementally
- Position commands are delta-based with configurable step size
- Supports sensitivity scaling for both position and rotation

Sources: [robosuite/devices/keyboard.py:12-200](), [robosuite/devices/keyboard.py:42-63]()

## SpaceMouse Device

The `SpaceMouse` class interfaces with 3Dconnexion SpaceMouse devices for intuitive 6-DOF control. It provides the most natural teleoperation experience for manipulation tasks.

**Hardware Requirements:**
- 3Dconnexion SpaceMouse (tested with SpaceMouse Wireless)
- HID library: `pip install hidapi`
- 3Dconnexion driver installation required
- macOS officially supported (Linux possible with open-source drivers)

**Control Mapping:**
```mermaid
graph TD
    subgraph "SpaceMouse Hardware"
        TRANS["Translation (X,Y,Z)"]
        ROT["Rotation (Roll,Pitch,Yaw)"]
        LB["Left Button"]
        RB["Right Button"]
    end
    
    subgraph "Robot Actions"
        EEF_POS["End-Effector Position"]
        EEF_ORI["End-Effector Orientation"]
        GRIPPER["Gripper Control"]
        RESET_SIG["Reset Signal"]
    end
    
    TRANS --> EEF_POS
    ROT --> EEF_ORI
    LB --> GRIPPER
    RB --> RESET_SIG
```

**Configuration Parameters:**
- Vendor ID: `macros.SPACEMOUSE_VENDOR_ID` (9583)
- Product ID: `macros.SPACEMOUSE_PRODUCT_ID` (50734)
- Position sensitivity: Default 1.0, configurable
- Rotation sensitivity: Default 1.0, configurable

Sources: [robosuite/devices/spacemouse.py:104-372](), [robosuite/macros.py:37-39](), [robosuite/devices/spacemouse.py:172-193]()

## DualSense Controller

The `DualSense` class provides PlayStation 5 controller support, mapping joysticks and triggers to robot control commands.

**Connection Types:**
- **USB**: Direct USB connection (64-byte reports)
- **Bluetooth**: Wireless connection (78-byte reports for full functionality)
- **Legacy Bluetooth**: Limited functionality (10-byte reports)

**Control Scheme:**
```mermaid
graph TD
    subgraph "DualSense Inputs"
        LX["Left Stick X"]
        LY["Left Stick Y"] 
        RX["Right Stick X"]
        RY["Right Stick Y"]
        L2["L2 Trigger"]
        R2["R2 Trigger"]
        L1["L1 Button"]
        R1["R1 Button"]
        CIRCLE["Circle Button"]
        SQUARE["Square Button"]
        TRIANGLE["Triangle Button"]
        DPAD["D-Pad"]
    end
    
    subgraph "Robot Commands"
        POS_X["Position X"]
        POS_Y["Position Y"]
        POS_Z["Position Z (±L2)"]
        ROLL["Roll"]
        PITCH["Pitch"]
        YAW["Yaw (±R2)"]
        GRIP["Gripper"]
        RST["Reset"]
        BASE_TOG["Base Toggle"]
        ARM_SW["Arm Switch"]
        ROB_SW["Robot Switch"]
    end
    
    LX --> POS_X
    LY --> POS_Y
    L2 --> POS_Z
    RX --> ROLL
    RY --> PITCH
    R2 --> YAW
    CIRCLE --> GRIP
    SQUARE --> RST
    TRIANGLE --> BASE_TOG
    DPAD --> ARM_SW
    DPAD --> ROB_SW
```

**Advanced Features:**
- Connection type auto-detection
- Report parsing for USB/Bluetooth variants
- Configurable axis reversal (`reverse_xy` parameter)
- Button state change detection

Sources: [robosuite/devices/dualsense.py:176-597](), [robosuite/macros.py:41-43](), [robosuite/devices/dualsense.py:266-288]()

## MJGUI Device

The `MJGUI` device integrates with MuJoCo's built-in GUI for direct simulation control. This device is primarily used for debugging and development purposes.

**Integration Points:**
- Direct MuJoCo viewer interaction
- GUI-based parameter adjustment
- Real-time visualization controls

Sources: [robosuite/demos/demo_device_control.py:231-234]()

## Device Integration Patterns

**Device Initialization in Demo Scripts:**
```mermaid
graph LR
    subgraph "Demo Script Pattern"
        ARGS["Command Line Args"]
        COND["Device Type Check"] 
        IMPORT["Conditional Import"]
        INIT["Device Initialization"]
        LOOP["Control Loop"]
    end
    
    ARGS --> COND
    COND --> IMPORT
    IMPORT --> INIT
    INIT --> LOOP
    
    subgraph "Device Options"
        KB_OPT["--device keyboard"]
        SM_OPT["--device spacemouse"] 
        DS_OPT["--device dualsense"]
        MJ_OPT["--device mjgui"]
    end
    
    KB_OPT --> COND
    SM_OPT --> COND
    DS_OPT --> COND
    MJ_OPT --> COND
```

**Action Processing Pipeline:**
```mermaid
graph TD
    DEV_INPUT["Device Raw Input"]
    GET_STATE["get_controller_state()"]
    PROCESS["_postprocess_device_outputs()"]
    I2A["input2action()"]
    ARM_ACTION["get_arm_action()"]
    ENV_ACTION["Environment Action Vector"]
    
    DEV_INPUT --> GET_STATE
    GET_STATE --> PROCESS
    PROCESS --> I2A
    I2A --> ARM_ACTION
    ARM_ACTION --> ENV_ACTION
    
    subgraph "Action Dictionary Components"
        ARM_ABS["arm_abs"]
        ARM_DELTA["arm_delta"] 
        GRIPPER["arm_gripper"]
        BASE["base (if mobile)"]
        BASE_MODE["base_mode"]
    end
    
    I2A --> ARM_ABS
    I2A --> ARM_DELTA
    I2A --> GRIPPER
    I2A --> BASE
    I2A --> BASE_MODE
```

Sources: [robosuite/demos/demo_device_control.py:205-236](), [robosuite/devices/device.py:74-178]()

## Configuration and Dependencies

**Dependency Management:**
- Core devices (Keyboard) have no external dependencies
- Hardware devices (SpaceMouse, DualSense) require `hidapi` library
- Optional imports prevent import errors when dependencies unavailable
- Extra requirements installable via `pip install -r requirements-extra.txt`

**Hardware Configuration:**
- Vendor/Product IDs defined in `macros.py`
- Sensitivity parameters configurable per device
- Connection type auto-detection for advanced devices
- Platform-specific considerations (macOS officially supported)

**Multi-Robot Support:**
- Device tracks active robot index
- Arm switching for multi-armed robots
- Base mode toggling for mobile robots
- Consistent interface across robot types

Sources: [robosuite/devices/__init__.py:4-13](), [robosuite/macros.py:37-43](), [robosuite/devices/device.py:24-56]()

---

# Page: Human Demonstration Collection

# Human Demonstration Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robosuite/controllers/composite/composite_controller.py](robosuite/controllers/composite/composite_controller.py)
- [robosuite/devices/mjgui.py](robosuite/devices/mjgui.py)
- [robosuite/examples/third_party_controller/teleop_mink.py](robosuite/examples/third_party_controller/teleop_mink.py)
- [robosuite/scripts/check_custom_robot_model.py](robosuite/scripts/check_custom_robot_model.py)
- [robosuite/scripts/collect_human_demonstrations.py](robosuite/scripts/collect_human_demonstrations.py)
- [robosuite/utils/ik_utils.py](robosuite/utils/ik_utils.py)

</details>



This document covers the human demonstration collection system in robosuite, which enables recording robot trajectories through teleoperation for use in imitation learning and other applications. The system captures human-guided robot behavior and stores it in structured formats for later analysis and learning.

For information about input devices used in teleoperation, see [Supported Devices](#5.2). For information about playing back collected demonstrations, see [Demonstration Playback](#5.4).

## Overview

The human demonstration collection system provides a complete pipeline for recording robot demonstrations through teleoperation. The system integrates input devices, robot controllers, and data storage to capture high-quality trajectory data along with environment state information.

**Core Collection Pipeline**

```mermaid
graph TD
    START["Demo Collection Start"] --> SETUP["Environment Setup"]
    SETUP --> DEVICE["Device Initialization"]
    DEVICE --> WRAPPER["DataCollectionWrapper"]
    WRAPPER --> LOOP["Collection Loop"]
    
    LOOP --> INPUT["device.input2action()"]
    INPUT --> ACTION["Action Processing"]
    ACTION --> STEP["env.step()"]
    STEP --> RECORD["Record State/Action"]
    RECORD --> CHECK{"Task Complete?"}
    CHECK -->|No| LOOP
    CHECK -->|Yes| SAVE["Save NPZ Files"]
    SAVE --> HDF5["gather_demonstrations_as_hdf5()"]
    HDF5 --> END["Demo Collection Complete"]
```

Sources: [robosuite/scripts/collect_human_demonstrations.py:23-118]()

## Main Collection Script

The primary entry point for demonstration collection is [`collect_human_demonstrations.py`](robosuite/scripts/collect_human_demonstrations.py:1-371). This script orchestrates the entire collection process, from environment setup to data storage.

**Key Script Components**

| Component | Function | Lines |
|-----------|----------|--------|
| `collect_human_trajectory` | Core collection loop | [23-118]() |
| `gather_demonstrations_as_hdf5` | Data aggregation | [120-208]() |
| Argument parsing | Configuration setup | [210-282]() |
| Environment creation | Setup with wrappers | [305-326]() |
| Device initialization | Input device setup | [328-360]() |

The script supports multiple robots, controllers, cameras, and input devices through command-line arguments:

```bash
python robosuite/scripts/collect_human_demonstrations.py \
    --environment Lift \
    --robots Panda \
    --controller WHOLE_BODY_IK \
    --device spacemouse
```

Sources: [robosuite/scripts/collect_human_demonstrations.py:210-371]()

## Collection Loop Architecture

The `collect_human_trajectory` function implements the core demonstration recording logic, handling device input translation, action processing, and state management.

**Action Processing Flow**

```mermaid
graph TD
    RESET["env.reset()"] --> CONTROL["device.start_control()"]
    CONTROL --> LOOP_START["Collection Loop Start"]
    
    LOOP_START --> GET_INPUT["input_ac_dict = device.input2action()"]
    GET_INPUT --> CHECK_RESET{"input_ac_dict is None?"}
    CHECK_RESET -->|Yes| BREAK["Break Loop"]
    
    CHECK_RESET -->|No| PROCESS["Process Action Dict"]
    PROCESS --> ARM_ACTION["Set arm actions by controller type"]
    ARM_ACTION --> GRIPPER["Maintain gripper states"]
    GRIPPER --> CREATE["robot.create_action_vector()"]
    CREATE --> STEP["env.step(env_action)"]
    STEP --> RENDER["env.render()"]
    RENDER --> SUCCESS{"_check_success()"}
    SUCCESS -->|Yes| COUNT["task_completion_hold_count"]
    SUCCESS -->|No| LOOP_START
    COUNT --> COMPLETE{"Hold count == 0?"}
    COMPLETE -->|Yes| BREAK
    COMPLETE -->|No| LOOP_START
    
    BREAK --> CLOSE["env.close()"]
```

Sources: [robosuite/scripts/collect_human_demonstrations.py:23-118]()

### Controller Integration

The collection system adapts to different controller types, particularly `WholeBody` composite controllers that use inverse kinematics:

```python
# Controller-specific action processing
if isinstance(active_robot.composite_controller, WholeBody):
    controller_input_type = active_robot.composite_controller.joint_action_policy.input_type
else:
    controller_input_type = active_robot.part_controllers[arm].input_type
```

The system handles both `"delta"` and `"absolute"` controller input types, mapping device inputs to appropriate robot actions.

Sources: [robosuite/scripts/collect_human_demonstrations.py:74-84]()

## Data Storage Architecture

The demonstration collection system uses a two-stage storage approach: temporary NPZ files during collection, followed by aggregation into a structured HDF5 format.

**Data Storage Pipeline**

```mermaid
graph TD
    COLLECT["Collection Loop"] --> NPZ["Temporary NPZ Files"]
    NPZ --> EPISODE["Per-Episode Directory"]
    EPISODE --> STATES["state_*.npz files"]
    EPISODE --> MODEL["model.xml file"]
    
    STATES --> GATHER["gather_demonstrations_as_hdf5()"]
    MODEL --> GATHER
    GATHER --> VALIDATE["Success Validation"]
    VALIDATE --> HDF5["demo.hdf5 File"]
    
    subgraph "HDF5 Structure"
        HDF5 --> DATA["data group"]
        DATA --> META["Metadata attributes"]
        DATA --> DEMO1["demo_1 group"]
        DATA --> DEMO2["demo_2 group"]
        DEMO1 --> STATES_DS["states dataset"]
        DEMO1 --> ACTIONS_DS["actions dataset"]
        DEMO1 --> MODEL_ATTR["model_file attribute"]
    end
```

Sources: [robosuite/scripts/collect_human_demonstrations.py:120-208]()

### HDF5 Format Structure

The final HDF5 file follows a standardized structure for compatibility with learning frameworks:

```
demo.hdf5
├── data/
│   ├── @date: "MM-DD-YYYY"
│   ├── @time: "HH:MM:SS"  
│   ├── @repository_version: robosuite version
│   ├── @env: environment name
│   ├── @env_info: JSON-encoded config
│   ├── demo_1/
│   │   ├── @model_file: XML string
│   │   ├── states: numpy array
│   │   └── actions: numpy array
│   └── demo_2/
│       └── ...
```

Only successful demonstrations (where `env._check_success()` returns `True`) are included in the final dataset.

Sources: [robosuite/scripts/collect_human_demonstrations.py:147-207]()

## Environment Wrappers

The collection system relies on two key wrappers that extend the base environment functionality:

**Wrapper Integration**

```mermaid
graph TD
    BASE["Base Environment"] --> VIZ["VisualizationWrapper"]
    VIZ --> DATA["DataCollectionWrapper"]
    DATA --> COLLECT["Collection Script"]
    
    subgraph "DataCollectionWrapper Functions"
        DATA --> RECORD["Record states/actions"]
        DATA --> SAVE["Save NPZ files"]
        DATA --> RESET["Episode management"]
    end
    
    subgraph "VisualizationWrapper Functions"  
        VIZ --> RENDER["Enhanced rendering"]
        VIZ --> CAMERA["Camera management"]
        VIZ --> DISPLAY["Visual feedback"]
    end
```

### DataCollectionWrapper

The `DataCollectionWrapper` automatically records environment states and actions during trajectory collection. It creates episode directories and saves intermediate NPZ files containing:

- Flattened MuJoCo states
- Action information dictionaries  
- Success flags
- Environment metadata

### VisualizationWrapper

The `VisualizationWrapper` enhances the visual feedback during collection, providing better camera controls and rendering options for the human operator.

Sources: [robosuite/scripts/collect_human_demonstrations.py:18-21](), [robosuite/scripts/collect_human_demonstrations.py:318-326]()

## Multi-Robot and Multi-Arm Support

The collection system supports complex robot configurations including multiple robots and multi-arm setups:

**Multi-Robot Action Management**

```mermaid
graph TD
    DEVICE["Device Input"] --> ACTIVE["active_robot selection"]
    ACTIVE --> INPUT["input2action()"]
    INPUT --> PROCESS["Process active robot actions"]
    
    PROCESS --> GRIPPER["all_prev_gripper_actions"]
    GRIPPER --> CREATE["Per-robot create_action_vector()"]
    CREATE --> CONCAT["Concatenate all robot actions"]
    CONCAT --> STEP["env.step(env_action)"]
    
    subgraph "Gripper State Management"
        GRIPPER --> ROBOT0["Robot 0 grippers"]
        GRIPPER --> ROBOT1["Robot 1 grippers"]
        GRIPPER --> ROBOTN["Robot N grippers"]
    end
```

The system maintains separate gripper states for each robot while only updating the currently active robot with new actions:

```python
# Maintain gripper state for each robot but only update the active robot
env_action = [robot.create_action_vector(all_prev_gripper_actions[i]) 
              for i, robot in enumerate(env.robots)]
env_action[device.active_robot] = active_robot.create_action_vector(action_dict)
```

Sources: [robosuite/scripts/collect_human_demonstrations.py:42-92]()

## Integration with Third-Party Controllers

The collection system supports advanced controllers like the Mink IK solver through the composite controller framework:

**Controller Configuration**

```python
controller_config = load_composite_controller_config(
    controller=args.controller,
    robot=args.robots[0],
)

if controller_config["type"] == "WHOLE_BODY_MINK_IK":
    from robosuite.examples.third_party_controller.mink_controller import WholeBodyMinkIK
```

This enables collection with sophisticated whole-body inverse kinematics controllers for complex robots like humanoids.

Sources: [robosuite/scripts/collect_human_demonstrations.py:284-293](), [robosuite/examples/third_party_controller/teleop_mink.py:17-19]()

## Usage Examples

**Basic Collection**

```bash
# Collect demonstrations for Lift task with Panda robot using keyboard
python robosuite/scripts/collect_human_demonstrations.py \
    --environment Lift \
    --robots Panda \
    --device keyboard
```

**Advanced Collection with Whole-Body IK**

```bash
# Collect with humanoid robot using Mink IK controller and SpaceMouse
python robosuite/scripts/collect_human_demonstrations.py \
    --environment Lift \
    --robots GR1FixedLowerBody \
    --controller WHOLE_BODY_MINK_IK \
    --device spacemouse
```

**Multi-Camera Collection**

```bash
# Collect with multiple camera views
python robosuite/scripts/collect_human_demonstrations.py \
    --environment Lift \
    --robots Panda \
    --camera agentview frontview \
    --renderer mujoco
```

Sources: [robosuite/scripts/collect_human_demonstrations.py:210-371]()

---

# Page: Demonstration Playback

# Demonstration Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [robosuite/scripts/playback_demonstrations_from_hdf5.py](robosuite/scripts/playback_demonstrations_from_hdf5.py)
- [robosuite/scripts/tune_joints.py](robosuite/scripts/tune_joints.py)
- [robosuite/utils/mjcf_utils.py](robosuite/utils/mjcf_utils.py)
- [robosuite/wrappers/data_collection_wrapper.py](robosuite/wrappers/data_collection_wrapper.py)
- [robosuite/wrappers/demo_sampler_wrapper.py](robosuite/wrappers/demo_sampler_wrapper.py)

</details>



This documentation explains how to use collected demonstrations for environment resets and learning in robosuite. The system provides two primary mechanisms: direct playback for visualization and verification, and demonstration sampling for training algorithms. For information on collecting demonstrations, see [Human Demonstration Collection](5.3).

## HDF5 Demonstration Data Structure

Demonstrations are stored in HDF5 files with a specific hierarchical structure. The `playback_demonstrations_from_hdf5.py` script expects this format for playback operations.

**HDF5 File Structure**
```mermaid
flowchart TD
    A["demo.hdf5"] --> B["data"]
    B --> B1["@env: environment class name"]
    B --> B2["@env_info: JSON environment configuration"]
    B --> C1["demo_0"]
    B --> C2["demo_1"]
    B --> C3["demo_N"]
    
    C1 --> D1["@model_file: XML filename"]
    C1 --> D2["states: np.array"]
    C1 --> D3["actions: np.array"]
    
    D2 --> E1["flattened MuJoCo state vectors"]
    D3 --> E2["environment action vectors"]
```

**Key Data Components**

| Component | Type | Description |
|-----------|------|-------------|
| `f["data"].attrs["env"]` | string | Environment class name for validation |
| `f["data"].attrs["env_info"]` | JSON | Environment configuration parameters |
| `f["data/{ep}"].attrs["model_file"]` | string | MuJoCo model XML content |
| `f["data/{ep}/states"]` | np.array | Flattened MuJoCo simulation states |
| `f["data/{ep}/actions"]` | np.array | Environment actions taken |

The system stores flattened MuJoCo states rather than high-level observations, enabling exact state reproduction and flexible observation derivation during playback.

Sources: [robosuite/scripts/playback_demonstrations_from_hdf5.py:42-77](), [robosuite/wrappers/data_collection_wrapper.py:75-118]()

## Playback Script Operations

The `playback_demonstrations_from_hdf5.py` script provides two distinct playback modes for demonstration visualization and verification.

### State-Based Playback (Default Mode)

The default playback mode directly sets simulator states from recorded data:

**State Playback Flow**
```mermaid
sequenceDiagram
    participant Script as "playback_demonstrations_from_hdf5.py"
    participant HDF5 as "h5py.File"
    participant Env as "robosuite.make()"
    participant Sim as "env.sim"
    
    Script->>HDF5: f["data/{ep}"].attrs["model_file"]
    Script->>Env: env.reset_from_xml_string(xml)
    Script->>HDF5: f["data/{ep}/states"][()]
    
    loop "for state in states"
        Script->>Sim: sim.set_state_from_flattened(state)
        Script->>Sim: sim.forward()
        Script->>Env: env.render()
    end
```

This mode ensures exact reproduction by directly setting the recorded state vectors at each timestep.

### Action-Based Playback

With the `--use-actions` flag, the script replays the recorded actions:

**Action Playback Flow**
```mermaid
sequenceDiagram
    participant Script as "playback_demonstrations_from_hdf5.py"
    participant HDF5 as "h5py.File"
    participant Env as "robosuite.make()"
    participant Sim as "env.sim"
    
    Script->>Sim: sim.set_state_from_flattened(states[0])
    Script->>HDF5: f["data/{ep}/actions"][()]
    
    loop "for action in actions"
        Script->>Env: env.step(action)
        Script->>Env: env.render()
        Note over Script: Check divergence with recorded states
    end
```

Action playback includes divergence detection that compares the resulting states with the original recorded states and warns if simulation drift occurs.

**Usage Examples**
```bash
# State playback (default)
python playback_demonstrations_from_hdf5.py --folder path/to/demonstrations

# Action playback with divergence checking
python playback_demonstrations_from_hdf5.py --folder path/to/demonstrations --use-actions
```

Sources: [robosuite/scripts/playback_demonstrations_from_hdf5.py:79-109](), [robosuite/scripts/playback_demonstrations_from_hdf5.py:100-109]()

## DemoSamplerWrapper for Learning

The `DemoSamplerWrapper` class enables learning algorithms to initialize environments from demonstration states rather than default reset states. This wrapper intercepts `reset()` calls and probabilistically samples initial states from collected demonstrations.

### Wrapper Architecture

**DemoSamplerWrapper Integration**
```mermaid
flowchart TD
    A["Learning Algorithm"] --> B["DemoSamplerWrapper"]
    B --> C["Base Environment"]
    D["demo.hdf5"] --> B
    
    B --> E["reset()"]
    E --> F["sample()"]
    F --> G["sample_method_dict"]
    
    G --> H1["_random_sample()"]
    G --> H2["_uniform_sample()"]
    G --> H3["_forward_sample_open_loop()"]
    G --> H4["_reverse_sample_open_loop()"]
    
    H1 --> I1["env.reset()"]
    H2 --> I2["sim.set_state_from_flattened()"]
    H3 --> I2
    H4 --> I2
```

### Sampling Method Implementation

The wrapper implements four distinct sampling strategies in the `sample_method_dict`:

| Method | Function | Behavior |
|--------|----------|----------|
| `"random"` | `_random_sample()` | Returns `None` to trigger normal environment reset |
| `"uniform"` | `_uniform_sample()` | Uniform sampling across all demonstration states |
| `"forward"` | `_forward_sample_open_loop()` | Curriculum starting from demonstration beginnings |
| `"reverse"` | `_reverse_sample_open_loop()` | Curriculum starting from demonstration endings |

**Sampling Strategy Selection**
```mermaid
flowchart TD
    A["reset()"] --> B["sample()"]
    B --> C["random.uniform(0, 1)"]
    C --> D["np.cumsum(scheme_ratios)"]
    D --> E["Select sampling_schemes[i]"]
    E --> F["getattr(self, sample_method_dict[scheme])"]
    F --> G["Execute selected method"]
```

### Curriculum Learning with Open-Loop Methods

The forward and reverse sampling methods implement curriculum learning by progressively expanding the sampling window:

**Open-Loop Window Expansion**
```mermaid
graph TD
    A["Initial Window"] --> B["demo_sampled += 1"]
    B --> C{"demo_sampled >= open_loop_increment_freq?"}
    C -->|"Yes"| D["open_loop_window_size += open_loop_window_increment"]
    C -->|"No"| E["Continue current window"]
    D --> F["demo_sampled = 0"]
    F --> E
    E --> G["Sample from current window"]
```

### Wrapper Configuration

```python
from robosuite.wrappers import DemoSamplerWrapper

# Initialize wrapper with curriculum learning
wrapper = DemoSamplerWrapper(
    env=base_env,
    demo_path="path/to/demo/folder",
    sampling_schemes=("reverse", "uniform", "random"),
    scheme_ratios=(0.5, 0.3, 0.2),
    open_loop_increment_freq=100,
    open_loop_initial_window_width=25,
    open_loop_window_increment=25,
    need_xml=False  # Set True if demos have varying model XMLs
)

# Reset behavior now samples from demonstrations
obs = wrapper.reset()  # May initialize from demo state
```

Sources: [robosuite/wrappers/demo_sampler_wrapper.py:78-169](), [robosuite/wrappers/demo_sampler_wrapper.py:225-297]()

## Integration Patterns for Learning

### Reinforcement Learning Integration

The `DemoSamplerWrapper` provides several patterns for integrating demonstrations into RL training:

**Reverse Curriculum for Sparse Rewards**
```mermaid
graph LR
    A["Episode 1-100"] --> B["Sample near task completion"]
    B --> C["Learn final steps"]
    C --> D["Episode 101-200"]
    D --> E["Expand window backward"]
    E --> F["Learn intermediate steps"]
    F --> G["Episode 201+"]
    G --> H["Full demonstration coverage"]
```

**Mixed Sampling Strategy**
```python
# Configuration for sparse reward tasks
demo_wrapper = DemoSamplerWrapper(
    env=env,
    demo_path="path/to/demos", 
    sampling_schemes=("reverse", "uniform", "random"),
    scheme_ratios=(0.6, 0.3, 0.1),  # Favor reverse curriculum
    open_loop_increment_freq=50,    # Expand window frequently
)
```

### State Distribution Analysis

The wrapper maintains compatibility with learning algorithms by preserving the original environment interface while modifying the initial state distribution:

**Learning Algorithm Compatibility**
```mermaid
flowchart TD
    A["RL Algorithm"] --> B["env.reset()"]
    B --> C["DemoSamplerWrapper.reset()"]
    C --> D["sample()"]
    D --> E{"Sampling Strategy"}
    E -->|"random"| F["Standard env.reset()"]
    E -->|"demo-based"| G["sim.set_state_from_flattened()"]
    F --> H["Standard Observation"]
    G --> I["env._get_observation()"]
    I --> H
    H --> J["RL Algorithm continues normally"]
```

### External Framework Integration

For imitation learning frameworks, the HDF5 demonstration format is designed for direct consumption:

**Robomimic Integration Pipeline**
```mermaid
flowchart LR
    A["DataCollectionWrapper"] --> B["demo.hdf5"]
    B --> C["robomimic.load_data()"]
    C --> D["BC/IBC/CQL Algorithms"]
    D --> E["Trained Policy"]
    E --> F["robosuite Environment"]
```

The demonstration format includes all necessary metadata (`env_info`, `model_file`) for external frameworks to recreate the correct environment configuration.

Sources: [robosuite/wrappers/demo_sampler_wrapper.py:143-168](), [robosuite/wrappers/data_collection_wrapper.py:111-114]()

## Implementation Limitations

### Action Playback Divergence

The action playback mode includes divergence detection that compares the simulated trajectory with recorded states:

```python
# From playback_demonstrations_from_hdf5.py
state_playback = env.sim.get_state().flatten()
if not np.all(np.equal(states[j + 1], state_playback)):
    err = np.linalg.norm(states[j + 1] - state_playback)
    print(f"[warning] playback diverged by {err:.2f} for ep {ep} at step {j}")
```

Divergence occurs due to:
- Floating-point precision differences across platforms
- MuJoCo version differences
- Hardware-specific simulation behavior

State playback avoids these issues by directly setting recorded states.

### Environment Version Compatibility

The `DemoSamplerWrapper` validates environment compatibility during initialization:

```python
# From demo_sampler_wrapper.py
env_name = self.demo_file["data"].attrs["env"]
assert (
    env_name == self.unwrapped.__class__.__name__
), "Wrapped env {} does not match env on which demos were collected ({})".format(
    env.__class__.__name__, env_name
)
```

Mismatches between demonstration collection and playback environments can cause:
- Action space incompatibilities
- Observation space changes  
- Model configuration differences

### Memory and Performance Considerations

The `DemoSamplerWrapper` loads demonstration data into memory:

- Large demonstration datasets may consume significant RAM
- The `num_traj` parameter can limit memory usage by subsampling demonstrations
- HDF5 file access patterns should be considered for large-scale training

Sources: [robosuite/scripts/playback_demonstrations_from_hdf5.py:94-98](), [robosuite/wrappers/demo_sampler_wrapper.py:96-102]()

## Example Scripts

Robosuite provides two main scripts for working with demonstrations:

1. **Collection**: [collect_human_demonstrations.py](robosuite/scripts/collect_human_demonstrations.py) for collecting and saving demonstrations
2. **Playback**: [playback_demonstrations_from_hdf5.py](robosuite/scripts/playback_demonstrations_from_hdf5.py) for visualizing collected demonstrations

These scripts can be used as a starting point for custom demonstration-based workflows.

---

# Page: Rendering and Visualization

# Rendering and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/renderers.md](docs/modules/renderers.md)
- [robosuite/scripts/render_dataset_with_omniverse.py](robosuite/scripts/render_dataset_with_omniverse.py)
- [robosuite/utils/usd/camera.py](robosuite/utils/usd/camera.py)
- [robosuite/utils/usd/demo.py](robosuite/utils/usd/demo.py)
- [robosuite/utils/usd/exporter.py](robosuite/utils/usd/exporter.py)
- [robosuite/utils/usd/lights.py](robosuite/utils/usd/lights.py)
- [robosuite/utils/usd/objects.py](robosuite/utils/usd/objects.py)
- [robosuite/utils/usd/shapes.py](robosuite/utils/usd/shapes.py)
- [robosuite/utils/usd/utils.py](robosuite/utils/usd/utils.py)

</details>



This document covers the rendering and visualization systems in robosuite, from basic MuJoCo rendering capabilities to photorealistic USD export for external rendering engines. The system provides multiple rendering backends optimized for different use cases, from real-time interaction to high-quality data generation.

## Rendering System Architecture

The robosuite rendering system consists of three main components: standard MuJoCo rendering, USD export capabilities, and observable/sensor data processing.

```mermaid
graph TB
    subgraph "MuJoCo Rendering"
        MjRC["MjRenderContext"]
        MjRCOff["MjRenderContextOffscreen"]
        SCENE["MjvScene"]
        CAM["MjvCamera"]
    end
    
    subgraph "USD Export System"
        USDEXP["USDExporter"]
        USDOBJ["USDObject"]
        USDMESH["USDMesh"]
        USDLIGHT["USDSphereLight"]
        USDCAM["USDCamera"]
    end
    
    subgraph "Rendering Backends"
        MUJOCO["MuJoCo OpenGL"]
        ISAAC["Isaac Sim"]
        RAYTRACING["RayTracedLighting"]
        PATHTRACING["PathTracing"]
    end
    
    MjRC --> MUJOCO
    MjRCOff --> MUJOCO
    USDEXP --> ISAAC
    ISAAC --> RAYTRACING
    ISAAC --> PATHTRACING
    
    USDEXP --> USDOBJ
    USDOBJ --> USDMESH
    USDEXP --> USDLIGHT
    USDEXP --> USDCAM
```

Sources:
- [docs/modules/renderers.md:1-75]()
- [robosuite/utils/usd/exporter.py:51-124]()
- [robosuite/scripts/render_dataset_with_omniverse.py:1-104]()

## Standard Rendering

The standard rendering system in robosuite is built on MuJoCo's OpenGL-based renderer, providing efficient real-time visualization and image capture capabilities.

### MuJoCo Rendering Architecture

The core MuJoCo rendering functionality is encapsulated in the `MjRenderContext` classes, which manage the OpenGL context and rendering pipeline.

```mermaid
classDiagram
    class MjRenderContext {
        +scene: MjvScene
        +cam: MjvCamera  
        +vopt: MjvOption
        +con: MjrContext
        +gl_ctx: GLContext
        +render(width, height, camera_id, segmentation)
        +read_pixels(width, height, depth, segmentation)
        +update_offscreen_size(width, height)
    }
    
    class MjRenderContextOffscreen {
        +device_id: int
        +max_width: int
        +max_height: int
        +__init__(sim, device_id, max_width, max_height)
    }
    
    class MjvScene {
        +ngeom: int
        +geoms: MjvGeom[]
        +nlight: int
        +lights: MjvLight[]
        +camera: MjvGLCamera[]
    }
    
    MjRenderContext <|-- MjRenderContextOffscreen
    MjRenderContext --> MjvScene
```

Key rendering components:
- **MjRenderContext**: Base rendering context managing OpenGL state
- **MjRenderContextOffscreen**: Specialized for headless rendering
- **MjvScene**: Scene representation containing geometry, lights, and cameras
- **MjvCamera**: Camera configuration for viewpoint control

Sources:
- [robosuite/utils/binding_utils.py:47-215]()
- [docs/modules/renderers.md:16-21]()

### Camera System and Vision Modalities

The MuJoCo renderer supports multiple vision modalities through the camera system:

```mermaid
flowchart TB
    subgraph "Camera Configuration"
        CAMID["camera_id"]
        WIDTH["width"]
        HEIGHT["height"]
        SEGTYPE["segmentation_type"]
    end
    
    subgraph "MjRenderContext.render()"
        RENDER["render()"]
        READPIX["read_pixels()"]
    end
    
    subgraph "Vision Modalities"
        RGB["RGB: [0,255] uint8"]
        DEPTH["Depth: [0,1] float32"]
        SEG["Segmentation: int32 IDs"]
    end
    
    CAMID --> RENDER
    WIDTH --> RENDER
    HEIGHT --> RENDER
    SEGTYPE --> RENDER
    
    RENDER --> READPIX
    READPIX --> RGB
    READPIX --> DEPTH
    READPIX --> SEG
    
    SEG --> GEOM["Geom-based"]
    SEG --> INSTANCE["Instance-based"]
    SEG --> CLASS["Class-based"]
```

Supported vision modalities:
- **RGB**: 3-channel color images with pixel values in `[0, 255]`
- **Depth**: Single-channel depth maps with normalized values in `[0, 1]`  
- **Segmentation**: Integer ID maps supporting geom, instance, or class-based segmentation

Sources:
- [docs/modules/renderers.md:5-10]()
- [robosuite/utils/binding_utils.py:165-189]()

### Rendering Performance

The MuJoCo renderer provides real-time performance suitable for interactive applications:

| Renderer       | Estimated FPS |
|----------------|---------------|
| MuJoCo OpenGL  | 3500          |
| Ray Tracing    | 58            |
| Path Tracing   | 2.8           |

Sources:
- [docs/modules/renderers.md:68-74]()

## USD Export and Photorealistic Rendering

The USD export system enables high-quality photorealistic rendering by converting MuJoCo scenes to Universal Scene Description format for use with NVIDIA Isaac Sim.

### USDExporter System

The `USDExporter` class provides the core functionality for converting MuJoCo simulations to USD format:

```mermaid
classDiagram
    class USDExporter {
        +model: MjModel
        +max_geom: int
        +output_directory_name: str
        +light_intensity: int
        +framerate: int
        +shareable: bool
        +online: bool
        +camera_names: List[str]
        +stage: Usd.Stage
        +scene: MjvScene
        +geom_refs: Dict
        +usd_lights: List
        +usd_cameras: Dict
        +update_scene(data, camera, scene_option)
        +_update_geoms()
        +_update_lights()  
        +_update_cameras()
        +_load_geom(geom)
        +save_scene(filetype)
        +add_light(pos, intensity, color, light_type)
        +add_camera(pos, rotation_xyz)
    }
    
    class USDObject {
        <<abstract>>
        +stage: Usd.Stage
        +model: MjModel
        +geom: MjvGeom
        +obj_name: str
        +rgba: ndarray
        +texture_file: str
        +xform_path: str
        +usd_xform: UsdGeom.Xform
        +transform_op: UsdGeom.XformOp
        +scale_op: UsdGeom.XformOp
        +update(pos, mat, visible, frame, scale)
        +_get_uv_geometry()
        +_get_mesh_geometry()
        +attach_image_material(usd_mesh)
        +attach_solid_material(usd_mesh)
    }
    
    class USDMesh {
        +dataid: int
        +usd_mesh: UsdGeom.Mesh
        +usd_prim: Usd.Prim
        +_get_mesh_geometry()
        +_get_uv_geometry()
    }
    
    class USDPrimitiveMesh {
        +mesh_config: Dict
        +prim_mesh: TriangleMesh
        +generate_primitive_mesh()
    }
    
    class USDTendon {
        +tendon_parts: Dict
        +usd_refs: Dict
        +generate_primitive_mesh()
    }
    
    USDObject <|-- USDMesh
    USDObject <|-- USDPrimitiveMesh  
    USDObject <|-- USDTendon
    USDExporter --> USDObject
```

The `USDExporter` manages:
- **Scene conversion**: Converting MuJoCo `MjvScene` to USD `Stage`
- **Geometry export**: Handling meshes, primitives, and tendon visualization
- **Animation**: Creating keyframe animations for object motion
- **Asset management**: Texture and material export with relative/absolute paths

Sources:
- [robosuite/utils/usd/exporter.py:51-541]()
- [robosuite/utils/usd/objects.py:32-187]()

### USD Object Hierarchy

The USD export system handles different types of scene objects:

```mermaid
flowchart TB
    subgraph "MuJoCo Scene Objects"
        MJGEOM["MjvGeom (meshes)"]
        MJLIGHT["MjvLight (lighting)"] 
        MJCAM["MjvCamera (cameras)"]
        MJTENDON["Tendons"]
    end
    
    subgraph "USD Object Types"
        USDMESH["USDMesh"]
        USDPRIM["USDPrimitiveMesh"]
        USDTENDON["USDTendon"]
        USDLIGHT["USDSphereLight<br/>USDDomeLight<br/>USDRectLight<br/>USDCylinderLight"]
        USDCAMERA["USDCamera"]
    end
    
    subgraph "USD Stage Elements"
        STAGE["Usd.Stage"]
        XFORM["UsdGeom.Xform"]
        MESH["UsdGeom.Mesh"]
        MATERIAL["UsdShade.Material"]
        LIGHT["UsdLux.Light"]
        CAMERA["UsdGeom.Camera"]
    end
    
    MJGEOM --> USDMESH
    MJGEOM --> USDPRIM
    MJTENDON --> USDTENDON
    MJLIGHT --> USDLIGHT
    MJCAM --> USDCAMERA
    
    USDMESH --> XFORM
    USDPRIM --> XFORM
    USDTENDON --> XFORM
    XFORM --> MESH
    MESH --> MATERIAL
    USDLIGHT --> LIGHT
    USDCAMERA --> CAMERA
    
    STAGE --> XFORM
    STAGE --> LIGHT  
    STAGE --> CAMERA
```

Sources:
- [robosuite/utils/usd/objects.py:188-362]()
- [robosuite/utils/usd/lights.py:26-136]()
- [robosuite/utils/usd/camera.py:26-52]()

### Isaac Sim Integration

The `render_dataset_with_omniverse.py` script provides integration with Isaac Sim for photorealistic rendering:

```mermaid
flowchart TB
    subgraph "Dataset Processing"
        HDF5["HDF5 Dataset"]
        ENVMETA["get_env_metadata_from_dataset()"]
        ROBOSUITE_ENV["RobosuiteEnvInterface"]
    end
    
    subgraph "USD Generation"
        USDEXP["USDExporter"]
        USDSTAGE["USD Stage"]
        GEOMUPDATE["update_scene()"]
    end
    
    subgraph "Isaac Sim Rendering"
        DATAGENERATOR["DataGenerator"]
        RENDERPRODUCTS["rep.create.render_product()"]
        WRITER["RobosuiteWriter"]
        ANNOTATORS["Annotators"]
    end
    
    subgraph "Output Modalities"
        RGB_OUT["RGB Images"]
        NORMALS["Normal Maps"] 
        SEMANTIC["Semantic Segmentation"]
        VIDEO["MP4 Videos"]
    end
    
    HDF5 --> ENVMETA
    ENVMETA --> ROBOSUITE_ENV
    ROBOSUITE_ENV --> USDEXP
    USDEXP --> USDSTAGE
    USDSTAGE --> GEOMUPDATE
    
    USDSTAGE --> DATAGENERATOR
    DATAGENERATOR --> RENDERPRODUCTS
    RENDERPRODUCTS --> WRITER
    WRITER --> ANNOTATORS
    
    ANNOTATORS --> RGB_OUT
    ANNOTATORS --> NORMALS
    ANNOTATORS --> SEMANTIC
    RGB_OUT --> VIDEO
```

Key classes in the Isaac Sim integration:
- **RobosuiteEnvInterface**: Manages robosuite environment loading and state management
- **DataGenerator**: Orchestrates the rendering pipeline using Isaac Sim's replicator
- **RobosuiteWriter**: Custom writer for handling multiple rendering modalities

Rendering modes available:
- **RayTracedLighting**: Real-time ray tracing (~58 FPS)
- **PathTracing**: High-quality path tracing (~2.8 FPS)

Sources:
- [robosuite/scripts/render_dataset_with_omniverse.py:262-400]()
- [robosuite/scripts/render_dataset_with_omniverse.py:405-474]()
- [robosuite/scripts/render_dataset_with_omniverse.py:483-684]()

## Observables and Sensors

The observables system in robosuite provides structured access to sensor data from cameras and other sensors, with support for data processing, corruption, and filtering.

### Camera Observables

Camera-based observables provide the primary visual sensor data in robosuite environments:

```mermaid
flowchart TB
    subgraph "Camera Configuration"
        CAMNAMES["camera_names: List[str]"]
        CAMOBS["use_camera_obs: bool"]
        CAMDEPTHS["camera_depths: bool"]
        CAMSEGS["camera_segmentations: List[str]"]
        CAMHEIGHTS["camera_heights: int"]
        CAMWIDTHS["camera_widths: int"]
    end
    
    subgraph "Observable Generation"
        RENDER["MjRenderContext.render()"]
        READPIX["read_pixels()"]
        OBSKEYS["Observable Keys"]
    end
    
    subgraph "Vision Modalities"
        RGB["'{camera}_image'<br/>RGB uint8[H,W,3]"]
        DEPTH["'{camera}_depth'<br/>float32[H,W,1]"]
        SEG["'{camera}_segmentation'<br/>int32[H,W,1]"]
    end
    
    CAMNAMES --> RENDER
    CAMOBS --> RENDER
    CAMDEPTHS --> RENDER
    CAMSEGS --> RENDER
    CAMHEIGHTS --> RENDER
    CAMWIDTHS --> RENDER
    
    RENDER --> READPIX
    READPIX --> OBSKEYS
    
    OBSKEYS --> RGB
    OBSKEYS --> DEPTH  
    OBSKEYS --> SEG
```

Camera observables are generated with standardized naming:
- **RGB images**: `{camera_name}_image` with shape `[height, width, 3]` and dtype `uint8`
- **Depth maps**: `{camera_name}_depth` with shape `[height, width, 1]` and dtype `float32`
- **Segmentation**: `{camera_name}_segmentation` with shape `[height, width, 1]` and dtype `int32`

Sources:
- [docs/modules/renderers.md:5-10]()

### Segmentation Types

The segmentation observable supports multiple segmentation modes:

| Segmentation Type | Description | Use Case |
|-------------------|-------------|----------|
| `"instance"` | Each object instance gets unique ID | Object detection, tracking |
| `"class"` | Objects of same class share ID | Semantic segmentation |
| `"geom"` | Each geometry element gets unique ID | Fine-grained part segmentation |

```mermaid
flowchart LR
    subgraph "Segmentation Pipeline"
        GEOMID["geom.objid"]
        CLASSMAP["env.model._geom_ids_to_classes"]
        SEGTYPE["segmentation_type"]
    end
    
    subgraph "Segmentation Output"
        INSTID["Instance IDs"]
        CLASSID["Class IDs"] 
        GEOMIDS["Geometry IDs"]
    end
    
    GEOMID --> INSTID
    GEOMID --> CLASSMAP
    CLASSMAP --> CLASSID
    GEOMID --> GEOMIDS
    
    SEGTYPE --> INSTID
    SEGTYPE --> CLASSID
    SEGTYPE --> GEOMIDS
```

For Isaac Sim rendering, semantic information is attached to USD primitives:

```python
# Semantic segmentation setup in Isaac Sim
if args.semantic_segmentation:
    for geom in exp.scene.geoms:
        geom_id = geom.objid
        geom_name = exp._get_geom_name(geom)
        if geom_id in self.env.model._geom_ids_to_classes:
            semantic_value = self.env.model._geom_ids_to_classes[geom_id]
            prim = exp.geom_refs[geom_name].usd_prim
            instance_name = f"class_{semantic_value}"
            sem = Semantics.SemanticsAPI.Apply(prim, instance_name)
```

Sources:
- [robosuite/scripts/render_dataset_with_omniverse.py:369-384]()

### Observable Data Processing

The rendering system provides various modalities for Isaac Sim that include data processing and normalization:

```mermaid
flowchart TB
    subgraph "Isaac Sim Annotators"
        RGBANN["rep.AnnotatorRegistry.get_annotator('rgb')"]
        NORMALANN["rep.AnnotatorRegistry.get_annotator('normals')"]
        SEGANN["rep.AnnotatorRegistry.get_annotator('semantic_segmentation')"]
    end
    
    subgraph "Data Processing"
        NORMALPROC["Normal Processing<br/>normals_normalized = normals / clip(norm_lengths, 1e-8, None)<br/>img = ((normals_normalized + 1) / 2 * 255).astype(uint8)"]
        RGBPROC["RGB Processing<br/>Direct uint8 output"]
        SEGPROC["Segmentation Processing<br/>Colorized output"]
    end
    
    subgraph "Output Files"
        RGBFILES["rgb_{frame_id}.png"]
        NORMALFILES["normals_{frame_id}.png"] 
        SEGFILES["semantic_segmentation_{frame_id}.png"]
    end
    
    RGBANN --> RGBPROC
    NORMALANN --> NORMALPROC
    SEGANN --> SEGPROC
    
    RGBPROC --> RGBFILES
    NORMALPROC --> NORMALFILES
    SEGPROC --> SEGFILES
```

The `RobosuiteWriter` class handles the processing pipeline:
- **RGB**: Direct passthrough of annotator data
- **Normals**: Normalization and conversion to uint8 range `[0, 255]`
- **Segmentation**: Colorized segmentation maps for visualization

Sources:
- [robosuite/scripts/render_dataset_with_omniverse.py:429-470]()

## Object Visualization Control

Robosuite provides fine-grained control over how objects are visualized through the MuJoCo XML format and object classes.

### Object Geom Groups

Object visualization is controlled through geom groups:

```mermaid
flowchart TB
    A["MujocoObject"]
    A --> B["obj_type = collision"]
    A --> C["obj_type = visual"]
    A --> D["obj_type = all"]
    
    B --> E["Physics only\nGroup 0"]
    C --> F["Visualization only\nGroup 1"]
    D --> G["Physics + Visualization\nGroups 0 and 1"]
    
    H["duplicate_collision_geoms"]
    H --> I["TRUE: Create visual copy\nof each collision geom"]
    H --> J["FALSE: No duplication"]
```

Source:
- [robosuite/models/objects/objects.py:22-28]()
- [robosuite/models/objects/objects.py:31-102]()

### Composite Objects

Robosuite allows creating complex visual objects by composing primitive shapes:

```mermaid
flowchart TB
    A["CompositeObject"]
    A --> B["geom_types"]
    A --> C["geom_locations"]
    A --> D["geom_sizes"]
    A --> E["geom_rgbas"]
    A --> F["geom_materials"]
    
    G["MujocoGeneratedObject"]
    G --> A
    G --> H["CompositeBodyObject"]
    
    I["Examples"]
    I --> J["HammerObject"]
    I --> K["PotWithHandlesObject"]
    I --> L["HingedBoxObject"]
```

Source:
- [robosuite/models/objects/generated_objects.py:19-290]()
- [robosuite/models/objects/generated_objects.py:293-772]()
- [robosuite/models/objects/composite/pot_with_handles.py:8-349]()

## Using the Rendering System

### Standard MuJoCo Rendering

To use the default MuJoCo renderer for visualization:

1. Create an environment with appropriate rendering flags:
   ```python
   env = suite.make(
       "Lift",
       robots="Panda",
       has_renderer=True,  # Enable on-screen rendering
       has_offscreen_renderer=False,
       use_camera_obs=False,
   )
   ```

2. Call the render method in your loop:
   ```python
   for i in range(1000):
       action = ...
       obs, reward, done, info = env.step(action)
       env.render()
   ```

### Offscreen Rendering for Observations

To collect visual observations:

1. Create an environment with appropriate rendering flags:
   ```python
   env = suite.make(
       "Lift",
       robots="Panda",
       has_renderer=False,
       has_offscreen_renderer=True,
       use_camera_obs=True,
       camera_names=["frontview", "agentview"],
       camera_depths=True,  # Enable depth observations
       camera_segmentations=["instance"],  # Enable segmentation
   )
   ```

2. Observations will include image data:
   ```python
   obs, reward, done, info = env.step(action)
   rgb_frontview = obs["frontview_image"]
   depth_frontview = obs["frontview_depth"]
   segmentation_frontview = obs["frontview_segmentation"]
   ```

### Photorealistic Rendering with USD Export

To render a dataset with high-quality Isaac Sim rendering:

```bash
python robosuite/scripts/render_dataset_with_omniverse.py \
  --dataset path/to/dataset.hdf5 \
  --ds_format robosuite \
  --episode 0 \
  --camera agentview frontview \
  --width 1920 --height 1080 \
  --renderer RayTracedLighting \
  --save_video \
  --rgb --normals
```

Sources:
- [docs/modules/renderers.md:60-64]()
- [robosuite/scripts/render_dataset_with_omniverse.py:37-92]()

## Advanced Features

### Scene Modification and Visualization

Robosuite allows for programmatic modification of objects and their visual properties:

```python
# Changing object visibility
env.sim.model.geom_rgba[geom_id, 3] = 0.0  # Make transparent

# Changing object color
env.sim.model.geom_rgba[geom_id, :3] = [1.0, 0.0, 0.0]  # Red

# Adding visualization markers
env.visualize_grip_site = True  # Show robot grip sites
```

### Custom Camera Angles

You can define and use custom camera angles when rendering:

```python
env.viewer.set_camera(camera_id=0)  # Use a predefined camera
env.viewer.set_camera(distance=2.0, azimuth=45, elevation=-30)  # Custom angle
```

Source:
- [robosuite/utils/binding_utils.py:98-125]()

### Scene Inspection

For debugging purposes, robosuite provides a script to browse MJCF models:

```bash
python robosuite/scripts/browse_mjcf_model.py --filepath path/to/model.xml
```

This opens a viewer to inspect the model visually.

Source:
- [robosuite/scripts/browse_mjcf_model.py:1-68]()

## Conclusion

The rendering and visualization system in robosuite provides flexible options for different use cases, from fast real-time rendering for interactive applications to high-quality photorealistic rendering for generating training data. The modular design allows users to choose the appropriate rendering method based on their specific requirements.

---

# Page: Standard Rendering

# Standard Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/renderers.md](docs/modules/renderers.md)
- [robosuite/scripts/render_dataset_with_omniverse.py](robosuite/scripts/render_dataset_with_omniverse.py)
- [robosuite/utils/usd/camera.py](robosuite/utils/usd/camera.py)
- [robosuite/utils/usd/demo.py](robosuite/utils/usd/demo.py)
- [robosuite/utils/usd/exporter.py](robosuite/utils/usd/exporter.py)
- [robosuite/utils/usd/lights.py](robosuite/utils/usd/lights.py)
- [robosuite/utils/usd/objects.py](robosuite/utils/usd/objects.py)
- [robosuite/utils/usd/shapes.py](robosuite/utils/usd/shapes.py)
- [robosuite/utils/usd/utils.py](robosuite/utils/usd/utils.py)

</details>



This section covers the basic MuJoCo rendering capabilities and camera systems in robosuite. It explains how visual observations are generated using MuJoCo's built-in OpenGL renderer and how cameras are configured to capture different vision modalities. For information about photorealistic rendering using USD export and Isaac Sim, see [USD Export and Photorealistic Rendering](#6.2). For details about the observable system that processes sensor data, see [Observables and Sensors](#6.3).

## Overview

Robosuite's standard rendering system is built on MuJoCo's OpenGL-based renderer, which provides real-time visualization and image generation capabilities. The system supports multiple vision modalities and camera configurations for both on-screen display and headless operation. Renderers are responsible for generating image-based observations that environments return and computing virtual images based on camera properties.

**Rendering System Architecture**

```mermaid
graph TB
    subgraph "Environment Layer"
        ENV["MujocoEnv"]
        ROBOT_ENV["RobotEnv"] 
        MANIP_ENV["ManipulationEnv"]
    end
    
    subgraph "MuJoCo Rendering Core"
        MUJOCO_MODEL["MjModel"]
        MUJOCO_DATA["MjData"]
        MUJOCO_SIM["MjSim"]
        RENDERER["MjRenderContext"]
    end
    
    subgraph "Camera System"
        CAMERAS["Fixed Cameras"]
        CAM_CONFIG["Camera Configuration"]
        VIEWPORTS["Render Viewports"]
    end
    
    subgraph "Vision Modalities"
        RGB["RGB Images"]
        DEPTH["Depth Maps"] 
        SEGMENTATION["Segmentation Maps"]
    end
    
    subgraph "Output"
        OBSERVATIONS["Environment Observations"]
        DISPLAY["On-screen Display"]
        OFFSCREEN["Headless Rendering"]
    end
    
    ENV --> ROBOT_ENV
    ROBOT_ENV --> MANIP_ENV
    MANIP_ENV --> MUJOCO_SIM
    
    MUJOCO_SIM --> MUJOCO_MODEL
    MUJOCO_SIM --> MUJOCO_DATA
    MUJOCO_SIM --> RENDERER
    
    RENDERER --> CAMERAS
    CAMERAS --> CAM_CONFIG
    CAM_CONFIG --> VIEWPORTS
    
    VIEWPORTS --> RGB
    VIEWPORTS --> DEPTH  
    VIEWPORTS --> SEGMENTATION
    
    RGB --> OBSERVATIONS
    DEPTH --> OBSERVATIONS
    SEGMENTATION --> OBSERVATIONS
    
    RENDERER --> DISPLAY
    RENDERER --> OFFSCREEN
```

Sources: [docs/modules/renderers.md:1-18]()

## MuJoCo Rendering System

The standard rendering system uses MuJoCo's built-in OpenGL renderer to generate visual content. This renderer has been optimized for the robosuite assets and provides good visual quality for robotics applications while maintaining real-time performance.

**Key Characteristics:**
- **OpenGL-based**: Built on MuJoCo's OpenGL context for hardware-accelerated rendering
- **Real-time Performance**: Capable of running at high frame rates (3500+ FPS according to benchmarks)
- **Asset Optimization**: Environment definitions and assets are tuned specifically for this renderer
- **Cross-platform**: Works consistently across different operating systems

The renderer operates in two primary modes:
- **On-screen Mode**: Displays rendered frames in a window using OpenCV's `imshow` functionality
- **Headless Mode**: Generates images without displaying them, suitable for training and data collection

Sources: [docs/modules/renderers.md:16-18](), [docs/modules/renderers.md:70-74]()

## Camera System

Robosuite environments support multiple camera configurations for capturing different viewpoints of the scene. Cameras are defined in the MuJoCo model and can be accessed through the rendering system.

**Camera Configuration Flow**

```mermaid
graph LR
    subgraph "Camera Definition"
        MJCF["MJCF Camera Definition"]
        FIXED_CAMS["Fixed Cameras"]
        CAM_PROPS["Camera Properties"]
    end
    
    subgraph "Rendering Pipeline"
        SCENE_UPDATE["mjv_updateScene()"]
        CAMERA_SELECT["Camera Selection"]
        VIEWPORT_CONFIG["Viewport Configuration"]
    end
    
    subgraph "Image Generation"
        RENDER_CONTEXT["MjRenderContext"]
        IMAGE_BUFFER["Image Buffer"]
        MODALITY_PROC["Modality Processing"]
    end
    
    MJCF --> FIXED_CAMS
    FIXED_CAMS --> CAM_PROPS
    CAM_PROPS --> SCENE_UPDATE
    
    SCENE_UPDATE --> CAMERA_SELECT
    CAMERA_SELECT --> VIEWPORT_CONFIG
    VIEWPORT_CONFIG --> RENDER_CONTEXT
    
    RENDER_CONTEXT --> IMAGE_BUFFER
    IMAGE_BUFFER --> MODALITY_PROC
```

**Camera Properties:**
- **Position and Orientation**: Defined in the MuJoCo model MJCF specification
- **Field of View**: Controls the viewing angle and perspective
- **Resolution**: Configurable width and height for rendered images
- **Near/Far Planes**: Clipping distances for depth rendering

Sources: [robosuite/utils/usd/exporter.py:100-104](), [robosuite/utils/usd/exporter.py:224-253]()

## Vision Modalities

The standard rendering system supports three primary vision modalities that provide different types of visual information about the simulation state.

### RGB Images

Standard 3-channel color frames with pixel values in the range [0, 255]. RGB images provide natural color information about the scene and are the most commonly used modality for visual observations.

**Configuration:**
- Enabled during environment construction with the `use_camera_obs` argument
- Default resolution and camera names can be specified
- Supports multiple simultaneous camera viewpoints

### Depth Maps

Single-channel frames with normalized depth values in the range [0, 1], where closer objects have lower values and farther objects have higher values.

**Configuration:**
- Enabled during environment construction with the `camera_depths` argument
- Provides geometric information about scene structure
- Useful for spatial reasoning and 3D perception tasks

### Segmentation Maps

Single-channel frames where pixel values correspond to integer IDs for different objects in the scene. Segmentation enables precise object identification and tracking.

**Segmentation Types:**
- **Class Segmentation**: Groups objects by semantic class
- **Instance Segmentation**: Unique ID per object instance  
- **Geom Segmentation**: ID per geometric primitive

**Configuration:**
- Enabled during environment construction with the `camera_segmentations` argument
- Segmentation type specified as part of the argument
- Object IDs are consistent across frames for tracking

**Vision Modality Processing Pipeline**

```mermaid
graph TB
    subgraph "MuJoCo Render Core"
        SCENE["MjvScene"]
        CAMERA["MjvCamera"] 
        CONTEXT["MjrContext"]
    end
    
    subgraph "Modality Rendering"
        RGB_RENDER["RGB Rendering"]
        DEPTH_RENDER["Depth Rendering"]
        SEG_RENDER["Segmentation Rendering"]
    end
    
    subgraph "Post-Processing"
        RGB_BUFFER["RGB Buffer (0-255)"]
        DEPTH_BUFFER["Depth Buffer (0-1)"]
        SEG_BUFFER["Segmentation Buffer (object IDs)"]
    end
    
    subgraph "Environment Integration"
        OBS_DICT["Observation Dictionary"]
        CAM_OBS["Camera Observations"]
    end
    
    SCENE --> RGB_RENDER
    CAMERA --> RGB_RENDER
    CONTEXT --> RGB_RENDER
    
    SCENE --> DEPTH_RENDER
    CAMERA --> DEPTH_RENDER
    CONTEXT --> DEPTH_RENDER
    
    SCENE --> SEG_RENDER
    CAMERA --> SEG_RENDER  
    CONTEXT --> SEG_RENDER
    
    RGB_RENDER --> RGB_BUFFER
    DEPTH_RENDER --> DEPTH_BUFFER
    SEG_RENDER --> SEG_BUFFER
    
    RGB_BUFFER --> OBS_DICT
    DEPTH_BUFFER --> OBS_DICT
    SEG_BUFFER --> OBS_DICT
    
    OBS_DICT --> CAM_OBS
```

Sources: [docs/modules/renderers.md:5-10]()

## Environment Integration

The rendering system is tightly integrated with robosuite's environment hierarchy, providing visual observations through the standard environment interface.

### Environment Construction Arguments

When creating environments using `robosuite.make()`, several arguments control rendering behavior:

| Argument | Type | Description |
|----------|------|-------------|
| `has_renderer` | bool | Enable on-screen rendering window |
| `has_offscreen_renderer` | bool | Enable headless image generation |
| `use_camera_obs` | bool | Include RGB camera observations |
| `camera_names` | list | Specific cameras to render |
| `camera_heights` | int | Image height in pixels |
| `camera_widths` | int | Image width in pixels |
| `camera_depths` | bool | Include depth observations |
| `camera_segmentations` | str/list | Include segmentation observations |

### Observation Integration

Camera observations are integrated into the environment's observation space and returned as part of the observation dictionary:

```python
# Example observation structure with camera data
obs = {
    'robot0_robot-state': [...],           # Robot state
    'robot0_gripper_qpos': [...],          # Gripper position  
    'agentview_image': [...],              # RGB image from agentview camera
    'agentview_depth': [...],              # Depth map from agentview camera
    'agentview_segmentation_instance': [...] # Instance segmentation
}
```

**Environment-Renderer Integration**

```mermaid
graph TB
    subgraph "Environment Creation"
        MAKE_ENV["robosuite.make()"]
        ENV_ARGS["Rendering Arguments"]
        ENV_INIT["Environment.__init__()"]
    end
    
    subgraph "Renderer Setup"
        RENDERER_INIT["Renderer Initialization"]
        CAMERA_SETUP["Camera Configuration"]
        MODALITY_CONFIG["Modality Setup"]
    end
    
    subgraph "Runtime Operation"
        STEP["env.step()"]
        RENDER_CALL["_get_observations()"]
        IMAGE_GEN["Image Generation"]
        OBS_RETURN["Observation Return"]
    end
    
    MAKE_ENV --> ENV_ARGS
    ENV_ARGS --> ENV_INIT
    ENV_INIT --> RENDERER_INIT
    
    RENDERER_INIT --> CAMERA_SETUP
    CAMERA_SETUP --> MODALITY_CONFIG
    
    STEP --> RENDER_CALL
    RENDER_CALL --> IMAGE_GEN
    IMAGE_GEN --> OBS_RETURN
```

Sources: [docs/modules/renderers.md:5-10]()

## Performance Considerations

The standard MuJoCo renderer provides excellent performance for real-time applications and training scenarios:

- **High Frame Rate**: Capable of 3500+ FPS for basic scenarios
- **Hardware Acceleration**: Leverages GPU through OpenGL
- **Configurable Quality**: Balance between visual quality and performance
- **Memory Efficient**: Optimized memory usage for batch operations

For applications requiring photorealistic rendering quality, consider the USD export system covered in [USD Export and Photorealistic Rendering](#6.2), though this comes with significant performance trade-offs.

Sources: [docs/modules/renderers.md:70-74]()

---

# Page: USD Export and Photorealistic Rendering

# USD Export and Photorealistic Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/renderers.md](docs/modules/renderers.md)
- [robosuite/scripts/render_dataset_with_omniverse.py](robosuite/scripts/render_dataset_with_omniverse.py)
- [robosuite/utils/usd/camera.py](robosuite/utils/usd/camera.py)
- [robosuite/utils/usd/demo.py](robosuite/utils/usd/demo.py)
- [robosuite/utils/usd/exporter.py](robosuite/utils/usd/exporter.py)
- [robosuite/utils/usd/lights.py](robosuite/utils/usd/lights.py)
- [robosuite/utils/usd/objects.py](robosuite/utils/usd/objects.py)
- [robosuite/utils/usd/shapes.py](robosuite/utils/usd/shapes.py)
- [robosuite/utils/usd/utils.py](robosuite/utils/usd/utils.py)

</details>



## Purpose and Scope

This document covers robosuite's USD export system and photorealistic rendering capabilities. The Universal Scene Description (USD) export functionality allows users to convert MuJoCo scenes into USD format for high-quality rendering using NVIDIA's Isaac Sim. This enables the creation of photorealistic images and videos of robot simulations, which can be used for machine learning datasets, visualization, or demonstration purposes.

For information about standard MuJoCo rendering, see [Standard Rendering](#6.1). For details on using segmentation and other computer vision modalities, see [Segmentation and Vision Modalities](#6.3).

## Overview of USD Export

USD (Universal Scene Description) is a high-performance extensible framework for 3D scene interchange developed by Pixar. Robosuite's USD exporter converts MuJoCo simulations to USD format, allowing scenes to be rendered with advanced renderers like NVIDIA's Isaac Sim. This enables photorealistic rendering with features like ray tracing and path tracing that aren't available in MuJoCo's built-in renderer.

```mermaid
flowchart TB
    subgraph "Robosuite Simulation"
        A["MujocoEnv"] --> B["MjModel/MjData"]
        B --> C["MjvScene"]
    end
    
    subgraph "USD Export System"
        D["USDExporter"] --> E["Mesh Export"]
        D --> F["Texture Export"]
        D --> G["Light Export"]
        D --> H["Camera Export"]
    end
    
    subgraph "Rendering Options"
        I["MuJoCo Default\nRenderer"]
        J["Isaac Sim\nRay Tracing"]
        K["Isaac Sim\nPath Tracing"]
    end
    
    C --> D
    C --> I
    D --> L["USD File"]
    L --> J
    L --> K
```

Sources: [robosuite/utils/usd/exporter.py:51-542](), [docs/modules/renderers.md:22-36]()

## USD Exporter Architecture

The USD export system is built around the `USDExporter` class, which handles the conversion of MuJoCo scene elements to USD components. The exporter provides functionality to:

1. Convert MuJoCo geoms to USD meshes
2. Transfer textures and materials
3. Set up lights and cameras
4. Export animations as frame sequences

**MuJoCo Version Compatibility Note**: For MuJoCo versions 3.2 and above, the official MuJoCo repository provides its own USD exporter that should be used instead of the robosuite implementation.

#### USD Exporter Class Hierarchy

```mermaid
classDiagram
    class USDExporter {
        +model: MjModel
        +_scene: MjvScene
        +geom_refs: dict
        +texture_files: list
        +update_scene(data, camera, scene_option)
        +save_scene(filetype)
        +add_light(pos, intensity, color, light_type)
        +add_camera(pos, rotation_xyz, camera_name)
        +_load_assets()
        +_update_geoms()
        +_load_lights()
        +_update_cameras()
    }
    
    class USDObject {
        <<abstract>>
        +stage: Usd.Stage
        +usd_xform: UsdGeom.Xform
        +transform_op: XformOp
        +scale_op: XformOp
        +update(pos, mat, visible, frame, scale)
        +update_visibility(visible, frame)
        +attach_image_material(usd_mesh)
        +attach_solid_material(usd_mesh)
        +_get_mesh_geometry()*
        +_get_uv_geometry()*
    }
    
    class USDMesh {
        +dataid: int
        +usd_mesh: UsdGeom.Mesh
        +_get_mesh_geometry()
        +_get_uv_geometry()
        +_get_facetexcoord_ranges()
    }
    
    class USDPrimitiveMesh {
        +mesh_config: Dict
        +prim_mesh: TriangleMesh
        +generate_primitive_mesh()
        +_get_mesh_geometry()
        +_get_uv_geometry()
    }
    
    class USDTendon {
        +tendon_parts: dict
        +usd_refs: defaultdict
        +generate_primitive_mesh()
        +update_scale(scale, frame)
    }
    
    class USDSphereLight {
        +usd_light: UsdLux.SphereLight
        +translate_op: XformOp
        +update(pos, intensity, color, frame)
    }
    
    class USDCamera {
        +usd_camera: UsdGeom.Camera
        +transform_op: XformOp
        +update(cam_pos, cam_mat, frame)
    }
    
    USDExporter --> USDObject : creates
    USDObject <|-- USDMesh
    USDObject <|-- USDPrimitiveMesh  
    USDObject <|-- USDTendon
    USDExporter --> USDSphereLight : creates
    USDExporter --> USDCamera : creates
```

Sources: [robosuite/utils/usd/exporter.py:43-48](), [robosuite/utils/usd/exporter.py:51-542](), [robosuite/utils/usd/objects.py:32-487](), [robosuite/utils/usd/lights.py:26-136](), [robosuite/utils/usd/camera.py:26-52]()

## Key Components

### USDExporter

The `USDExporter` class is the main entry point for converting MuJoCo scenes to USD format. It handles:

- Initializing a USD stage with `Usd.Stage.CreateInMemory()`
- Exporting textures from MuJoCo to PNG files via `_load_assets()`
- Converting MuJoCo geoms to USD meshes through `_update_geoms()`
- Setting up lights and cameras with `_load_lights()` and `_load_cameras()`
- Updating the scene over time for animations via `update_scene()`

#### Constructor Parameters

| Parameter | Description | Default | Constraints |
|-----------|-------------|---------|-------------|
| model | `mujoco.MjModel` instance | (required) | - |
| max_geom | Maximum geoms in `MjvScene` | 10000 | - |
| output_directory_name | Directory to store output files | "robosuite_usd" | - |
| light_intensity | Default intensity for `USDSphereLight` | 10000 | - |
| framerate | USD stage `TimeCodesPerSecond` | 60 | - |
| shareable | Use relative asset paths | False | Cannot be True if online=True |
| online | Enable online rendering mode | False | Requires `stage_utils.get_current_stage()` |
| camera_names | Fixed cameras from MuJoCo model | None | Must exist in `model.ncam` |
| stage | Predefined `pxr.Usd.Stage` | None | - |
| verbose | Print progress via `termcolor` | True | - |

#### Core Methods

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `update_scene(data, camera, scene_option)` | Update scene with simulation state | `mjv_updateScene()`, `_update_geoms()`, `_update_lights()` |
| `save_scene(filetype)` | Export USD file | `stage.Export()`, visibility post-processing |
| `add_light(pos, intensity, color, light_type)` | Add custom lighting | Create `USDSphereLight`, `USDDomeLight`, etc. |
| `add_camera(pos, rotation_xyz, camera_name)` | Add custom camera | Create `USDCamera` with `scipy.spatial.transform.Rotation` |

Sources: [robosuite/utils/usd/exporter.py:54-98](), [robosuite/utils/usd/exporter.py:255-284](), [robosuite/utils/usd/exporter.py:436-507](), [robosuite/utils/usd/exporter.py:509-523]()

### Object Representation

The USD exporter converts different MuJoCo geometry types through specialized classes:

#### Geometry Type Mapping

```mermaid
flowchart TD
    MuJoCo["MuJoCo mjtGeom Types"] --> USDObjects["USD Object Classes"]
    
    subgraph "MuJoCo Geometry"
        MESH["mjGEOM_MESH"]
        BOX["mjGEOM_BOX"]
        SPHERE["mjGEOM_SPHERE"] 
        CYLINDER["mjGEOM_CYLINDER"]
        CAPSULE["mjGEOM_CAPSULE"]
        PLANE["mjGEOM_PLANE"]
        ELLIPSOID["mjGEOM_ELLIPSOID"]
        TENDON["mjOBJ_TENDON"]
    end
    
    subgraph "USD Classes"
        USDMESH["USDMesh<br/>Direct mesh conversion"]
        USDPRIM["USDPrimitiveMesh<br/>Generated mesh"]
        USDTENDON["USDTendon<br/>Multi-part mesh"]
    end
    
    MESH --> USDMESH
    BOX --> USDPRIM
    SPHERE --> USDPRIM
    CYLINDER --> USDPRIM
    CAPSULE --> USDPRIM
    PLANE --> USDPRIM
    ELLIPSOID --> USDPRIM
    TENDON --> USDTENDON
```

#### USDMesh Implementation
- Directly converts MuJoCo mesh data using `model.mesh_vert`, `model.mesh_face`
- Handles UV coordinates via `model.mesh_texcoord`, `model.mesh_facetexcoord`
- Preserves original mesh topology and texture mapping

#### USDPrimitiveMesh Implementation
- Generates meshes using `shapes_module.mesh_factory()`
- Creates `TriangleMesh` objects with vertices, triangles, and UV coordinates
- Primitive-to-mesh mapping:
  - `mjGEOM_BOX` → `TriangleMesh.create_box()`
  - `mjGEOM_SPHERE` → `TriangleMesh.create_sphere()`
  - `mjGEOM_CYLINDER` → `TriangleMesh.create_cylinder()`
  - `mjGEOM_CAPSULE` → Cylinder + two `TriangleMesh.create_hemisphere()`
  - `mjGEOM_PLANE` → `TriangleMesh.create_box()` with minimal depth

#### Materials and Textures
- Texture extraction: `model.tex_rgb` → PNG files via `PIL.Image`
- Material creation: `UsdShade.Material.Define()` with `UsdPreviewSurface`
- Properties mapping:
  - `geom.rgba` → diffuse color and opacity
  - `geom.shininess` → metallic and roughness values
  - `geom.texrepeat` → UV scaling for texture tiling

Sources: [robosuite/utils/usd/objects.py:188-274](), [robosuite/utils/usd/objects.py:276-361](), [robosuite/utils/usd/objects.py:364-486](), [robosuite/utils/usd/shapes.py:286-352](), [robosuite/utils/usd/shapes.py:355-411]()

### Lights and Cameras

The exporter supports adding various light types to enhance scene lighting:

#### Light Types
- Sphere lights: Omnidirectional point-like sources
- Dome lights: Environment lighting from all directions
- Rectangle lights: Area lights with defined width and height
- Cylinder lights: Linear light sources

#### Cameras
The exporter supports both:
- Exporting existing MuJoCo cameras
- Adding new cameras with specified positions and orientations

```mermaid
flowchart LR
    subgraph "Scene Lighting Types"
        A["Sphere Light"] --> E["USDSphereLight"]
        B["Dome Light"] --> F["USDDomeLight"]
        C["Rectangle Light"] --> G["USDRectLight"]
        D["Cylinder Light"] --> H["USDCylinderLight"]
    end
    
    I["Scene with Lights"] --> J["Light Position/Color"]
    J --> K["Light Intensity Settings"]
    
    L["Camera Setup"] --> M["Camera Position"]
    L --> N["Camera Orientation"]
    L --> O["Camera Parameters\n(focal length, aperture)"]
```

Sources: [robosuite/utils/usd/lights.py:26-136](), [robosuite/utils/usd/camera.py:26-52](), [robosuite/utils/usd/exporter.py:436-507]()

## Rendering with Isaac Sim

After exporting a MuJoCo scene to USD, it can be rendered using NVIDIA's Isaac Sim. The robosuite package includes a script `render_dataset_with_omniverse.py` to render datasets of demonstrations with photorealistic quality.

### Rendering Options

Isaac Sim provides two main rendering modes:

| Renderer | Description | Performance | Use Case |
|----------|-------------|------------|----------|
| Ray Tracing | Real-time ray tracing | ~58 FPS | Interactive visualization |
| Path Tracing | High-quality rendering with global illumination | ~2.8 FPS | Offline rendering for datasets |

Performance numbers measured on NVIDIA GeForce RTX 4090 for the Lift task.

### Rendering Modalities

The renderer supports multiple output modalities:

- **RGB**: Standard color images
- **Normals**: Surface normal vectors visualized as RGB
- **Semantic Segmentation**: Object segmentation based on class identifiers

```mermaid
flowchart TB
    A["Robosuite Dataset\n(HDF5)"] --> B["render_dataset_with_omniverse.py"]
    
    B --> C["USD Exporter"]
    C --> D["USD Scene Files"]
    
    D --> E["Isaac Sim Rendering Pipeline"]
    
    E --> F["RGB Images"]
    E --> G["Normal Maps"]
    E --> H["Semantic Segmentation"]
    
    F --> I["Video Export\n(Optional)"]
    G --> I
    H --> I
    
    subgraph "render_dataset_with_omniverse.py"
        J["RobosuiteEnvInterface"]
        K["DataGenerator"]
        L["Isaac Sim Integration"]
    end
```

Sources: [docs/modules/renderers.md:22-74](), [robosuite/scripts/render_dataset_with_omniverse.py:1-736]()

## Using the Rendering Pipeline

### Basic Usage

To render a dataset of demonstrations with photorealistic quality:

```bash
python robosuite/scripts/render_dataset_with_omniverse.py --dataset [path_to_hdf5] --ds_format robosuite --episode 1 --camera agentview frontview --width 1920 --height 1080 --renderer RayTracedLighting --save_video --rgb --normals
```

### Key Parameters

| Parameter | Description |
|-----------|-------------|
| dataset | Path to HDF5 dataset with demonstrations |
| ds_format | Dataset format ('robosuite' or 'robomimic') |
| episode | Episode number(s) to render |
| output_directory | Directory to store outputs |
| cameras | Cameras to render from |
| width, height | Resolution of rendered output |
| renderer | Renderer to use ('RayTracedLighting' or 'PathTracing') |
| save_video | Save outputs as video |
| online | Enable online rendering (no USD file saved) |
| rgb, normals, semantic_segmentation | Enable specific rendering modalities |

Sources: [docs/modules/renderers.md:38-64](), [robosuite/scripts/render_dataset_with_omniverse.py:5-92]()

## Implementation Workflow

The USD rendering pipeline follows this workflow:

1. Load an HDF5 dataset containing robot demonstrations
2. For each episode:
   - Create a robosuite environment matching the demonstration settings
   - Generate a USD representation of the scene
   - Export textures and materials
   - Add lights for improved rendering
   - Render the scene using Isaac Sim
   - Save images and/or videos of the rendered output

#### Detailed Implementation Flow

```mermaid
sequenceDiagram
    participant User
    participant Script as "render_dataset_with_omniverse.py"
    participant RobosuiteEnv as "RobosuiteEnvInterface"
    participant USDExporter as "USDExporter"
    participant DataGen as "DataGenerator"
    participant RobosuiteWriter as "RobosuiteWriter"
    participant IsaacSim as "Isaac Sim"
    
    User->>Script: "python render_dataset_with_omniverse.py --dataset path"
    Script->>Script: "AppLauncher.add_app_launcher_args()"
    Script->>RobosuiteEnv: "RobosuiteEnvInterface(dataset, episode)"
    RobosuiteEnv->>RobosuiteEnv: "load_robosuite_environment()"
    RobosuiteEnv->>RobosuiteEnv: "get_states()"
    RobosuiteEnv->>USDExporter: "USDExporter(model, camera_names, online)"
    USDExporter->>USDExporter: "_load_assets(), _load_lights(), _load_cameras()"
    
    Script->>DataGen: "DataGenerator(robosuite_env)"
    DataGen->>DataGen: "init_recorder()"
    DataGen->>RobosuiteWriter: "rep.WriterRegistry.get('RobosuiteWriter')"
    DataGen->>IsaacSim: "rep.create.render_product(camera_path)"
    
    loop "For each frame in trajectory"
        DataGen->>RobosuiteEnv: "update_simulation(index)"
        RobosuiteEnv->>USDExporter: "update_scene(data, scene_option)"
        USDExporter->>USDExporter: "_update_geoms(), _update_lights(), _update_cameras()"
        DataGen->>IsaacSim: "rep.orchestrator.step()"
        RobosuiteWriter->>RobosuiteWriter: "write(data)"
    end
    
    USDExporter->>USDExporter: "save_scene(filetype='usd')"
    DataGen->>DataGen: "process_folders() [if save_video]"
    Script->>User: "Save rendered outputs to directory"
```

Sources: [robosuite/scripts/render_dataset_with_omniverse.py:262-399](), [robosuite/scripts/render_dataset_with_omniverse.py:405-474](), [robosuite/scripts/render_dataset_with_omniverse.py:483-737]()

## Integration Requirements

To use the USD export and photorealistic rendering:

1. **Required Dependencies**:
   - USD Python bindings (`pip install usd-core`)
   - NVIDIA Isaac Sim (follow installation instructions [here](https://isaac-sim.github.io/IsaacLab/main/source/setup/installation/pip_installation.html))
   - Both Isaac Sim and Isaac Lab must be installed

2. **Hardware Requirements**:
   - NVIDIA GPU for optimal performance
   - Linux or Windows operating system (Isaac renderers not available on MacOS)

3. **Compatibility**:
   - Works with datasets created by robosuite or robomimic
   - Supports various camera configurations defined in robosuite environments

Sources: [docs/modules/renderers.md:25-27](), [robosuite/utils/usd/exporter.py:23-29]()

## Conclusion

The USD export and photorealistic rendering system in robosuite provides a powerful way to create high-quality visual output from robot simulations. By converting MuJoCo scenes to USD format and leveraging NVIDIA's Isaac Sim renderer, it enables the creation of photorealistic images and videos suitable for machine learning datasets, visualization, and demonstrations.

The system is flexible, allowing customization of lights, cameras, and rendering parameters, and supports multiple output modalities including RGB, normals, and semantic segmentation.

---

# Page: Observables and Sensors

# Observables and Sensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [docs/modules/environments.md](docs/modules/environments.md)
- [docs/modules/objects.md](docs/modules/objects.md)
- [docs/modules/sensors.md](docs/modules/sensors.md)
- [docs/source/robosuite.renderers.rst](docs/source/robosuite.renderers.rst)
- [robosuite/scripts/print_robot_action_info.py](robosuite/scripts/print_robot_action_info.py)
- [robosuite/utils/observables.py](robosuite/utils/observables.py)
- [tests/test_environments/test_all_environments.py](tests/test_environments/test_all_environments.py)

</details>



This document describes the Observable system in robosuite, which provides a realistic sensor interface for processing robot and environment state data. The system models realistic sensor behavior including sampling rates, corruption, filtering, and delays to bridge the gap between perfect simulation state and realistic sensor measurements.

## 1. Observable System Overview

The Observable system in robosuite provides a realistic sensor interface that models real-world sensor characteristics. Each observable wraps a sensor function with configurable corruption, filtering, delay, and sampling rate properties.

| Component | Purpose | Configuration Options |
|-----------|---------|----------------------|
| Sensor | Raw data extraction from simulation | Function decorated with `@sensor(modality)` |
| Corrupter | Add realistic noise and corruption | Deterministic, uniform, gaussian noise |
| Filter | Post-process sensor data | Custom filtering functions |
| Delayer | Simulate sensor transmission delays | Deterministic, uniform, gaussian delays |
| Sampling Rate | Control sensor update frequency | Hz-based timing control |

**Observable Pipeline Architecture**

```mermaid
graph LR
    A["simulation_state"] --> B["sensor()"]
    B --> C["corrupter()"]
    C --> D["filter()"]
    D --> E["observed_value"]
    
    F["delayer()"] --> G["sampling_delay"]
    H["sampling_rate"] --> I["sampling_timestep"]
    
    G --> J["timing_control"]
    I --> J
    J --> K["observable.update()"]
```

Sources: [robosuite/utils/observables.py:157-181]()

## 2. Sensor Decorator and Functions

The `@sensor` decorator marks functions as sensors and assigns them modalities. Sensor functions must handle empty observation caches and return consistent data types.

**Sensor Decorator Usage**

```python
@sensor(modality="proprio")
def joint_pos(obs_cache):
    # Always handle case if obs_cache is empty
    if not obs_cache:
        return np.zeros(7)
    # Otherwise, run necessary calculations and return output
    joint_positions = get_joint_positions_from_simulation()
    return joint_positions
```

**Common Sensor Modalities**

| Modality | Description | Typical Data |
|----------|-------------|--------------|
| `"proprio"` | Proprioceptive robot state | Joint positions, velocities, forces |
| `"object"` | Object state information | Object poses, contact states |
| `"image"` | Visual sensor data | Camera RGB, depth, segmentation |
| `"force"` | Force/torque measurements | Wrench data from F/T sensors |

The sensor decorator adds the `__modality__` attribute to functions, which is used by the Observable class for organization and validation.

Sources: [robosuite/utils/observables.py:4-40]()

## 3. Observable Class Architecture

The `Observable` class wraps sensor functions with realistic behavior modeling including corruption, filtering, delays, and sampling rates.

**Observable Class Structure**

```mermaid
graph TD
    subgraph "Observable Class Components"
        A["Observable.__init__()"] --> B["_sensor"]
        A --> C["_corrupter"]
        A --> D["_filter"]
        A --> E["_delayer"]
        A --> F["_sampling_timestep"]
        A --> G["_enabled/_active"]
    end
    
    H["Observable.update()"] --> I["_time_since_last_sample"]
    H --> J["_current_delay"]
    H --> K["_current_observed_value"]
    
    L["Observable.obs"] --> M["returns _current_observed_value if _active"]
    
    N["Observable.set_sensor()"]
    O["Observable.set_corrupter()"]
    P["Observable.set_filter()"]
    Q["Observable.set_delayer()"]
    R["Observable.set_sampling_rate()"]
```

**Observable State Management**

| Attribute | Purpose | Type |
|-----------|---------|------|
| `_enabled` | Controls whether observable updates during `update()` calls | `bool` |
| `_active` | Controls whether `obs` property returns data or `None` | `bool` |
| `_time_since_last_sample` | Tracks timing for sampling rate control | `float` |
| `_current_delay` | Current delay value from delayer function | `float` |
| `_current_observed_value` | Most recent processed sensor value | `float/np.array` |

Sources: [robosuite/utils/observables.py:157-213]()

## 4. Sensor Corruption Functions

Robosuite provides built-in corruption functions to simulate realistic sensor noise and degradation effects.

### 4.1 Deterministic Corruption

The `create_deterministic_corrupter()` function applies a fixed offset to sensor readings:

```python
# Creates a corrupter that adds 0.1 to all sensor values
corrupter = create_deterministic_corrupter(corruption=0.1, low=0.0, high=1.0)
```

### 4.2 Uniform Noise Corruption

The `create_uniform_noise_corrupter()` function adds uniformly distributed random noise:

```python
# Adds uniform noise between -0.05 and +0.05
corrupter = create_uniform_noise_corrupter(
    min_noise=-0.05, 
    max_noise=0.05, 
    low=-np.inf, 
    high=np.inf
)
```

### 4.3 Gaussian Noise Corruption

The `create_gaussian_noise_corrupter()` function adds Gaussian-distributed noise:

```python
# Adds Gaussian noise with mean=0, std=0.02
corrupter = create_gaussian_noise_corrupter(
    mean=0.0, 
    std=0.02, 
    low=-1.0, 
    high=1.0
)
```

**Corruption Pipeline**

```mermaid
graph LR
    A["raw_sensor_data"] --> B["corrupter(inp)"]
    B --> C["noise_addition"]
    C --> D["np.clip(result, low, high)"]
    D --> E["corrupted_data"]
    
    F["corruption_parameters"] --> B
    G["clipping_bounds"] --> D
```

Sources: [robosuite/utils/observables.py:43-104]()

## 5. Sensor Delay Functions

Delay functions simulate transmission and processing delays in sensor systems. These functions return delay values in seconds.

### 5.1 Deterministic Delays

The `create_deterministic_delayer()` function returns a fixed delay value:

```python
# Always delays sensor readings by 0.05 seconds
delayer = create_deterministic_delayer(delay=0.05)
```

### 5.2 Uniform Random Delays

The `create_uniform_sampled_delayer()` function samples delays uniformly:

```python
# Randomly delays between 0.01 and 0.1 seconds
delayer = create_uniform_sampled_delayer(min_delay=0.01, max_delay=0.1)
```

### 5.3 Gaussian Random Delays

The `create_gaussian_sampled_delayer()` function samples delays from a Gaussian distribution:

```python
# Gaussian delay with mean=0.05s, std=0.01s, minimum 0.0s
delayer = create_gaussian_sampled_delayer(mean=0.05, std=0.01)
```

**Delay and Sampling Control**

```mermaid
graph TD
    A["Observable.update(timestep)"] --> B["_time_since_last_sample += timestep"]
    B --> C["check: _sampling_timestep - _current_delay >= _time_since_last_sample"]
    C --> D["if True: sample new sensor value"]
    C --> E["if False: keep current value"]
    
    D --> F["call _sensor(), _corrupter(), _filter()"]
    F --> G["update _current_observed_value"]
    G --> H["_current_delay = _delayer()"]
    
    I["_time_since_last_sample >= _sampling_timestep"] --> J["reset timer, _sampled = False"]
```

Sources: [robosuite/utils/observables.py:107-149]()

## 6. Observable Update Cycle

The Observable update cycle coordinates sensor sampling, corruption, filtering, and delay processing within the environment timestep loop.

### 6.1 Update Method Behavior

The `Observable.update()` method implements the core sampling logic:

**Update Cycle Flow**

```mermaid
graph TD
    A["env.step()"] --> B["for each observable: obs.update(timestep, obs_cache)"]
    
    B --> C["increment _time_since_last_sample"]
    C --> D["check if sampling time reached"]
    
    D --> E["if Yes: sample new value"]
    D --> F["if No: keep current value"]
    
    E --> G["_sensor(obs_cache)"]
    G --> H["_corrupter(sensor_output)"]
    H --> I["_filter(corrupted_output)"]
    I --> J["update _current_observed_value"]
    J --> K["update obs_cache[name]"]
    K --> L["set _sampled = True"]
    L --> M["_current_delay = _delayer()"]
    
    N["check if sampling period complete"] --> O["reset timer and _sampled flag"]
```

### 6.2 Observable States

| Property | Description | Access Method |
|----------|-------------|---------------|
| `enabled` | Whether observable updates during step | `observable.is_enabled()` |
| `active` | Whether observable returns data in `obs` | `observable.is_active()` |
| `obs` | Current observed value or `None` | `observable.obs` |
| `modality` | Sensor modality string | `observable.modality` |

The `force=True` parameter in `update()` bypasses timing controls and immediately samples a new value.

Sources: [robosuite/utils/observables.py:214-260]()

## 7. Creating Custom Observables

### 7.1 Basic Observable Creation

To create an observable, define a sensor function with the `@sensor` decorator and wrap it with the `Observable` class:

```python
@sensor(modality="custom")
def my_sensor(obs_cache):
    if not obs_cache:
        return np.zeros(3)  # Handle empty cache case
    # Extract custom data from simulation
    return get_custom_sensor_data()

# Create observable with corruption and delay
my_observable = Observable(
    name="my_custom_sensor",
    sensor=my_sensor,
    corrupter=create_gaussian_noise_corrupter(mean=0.0, std=0.01),
    delayer=create_uniform_sampled_delayer(min_delay=0.01, max_delay=0.05),
    sampling_rate=10,  # 10 Hz
    enabled=True,
    active=True
)
```

### 7.2 Runtime Configuration

Observables can be modified during runtime using setter methods:

```python
# Change corruption during runtime
new_corrupter = create_deterministic_corrupter(corruption=0.05)
my_observable.set_corrupter(new_corrupter)

# Adjust sampling rate
my_observable.set_sampling_rate(20)  # Change to 20 Hz

# Toggle active state
my_observable.set_active(False)  # Observable won't return data
```

**Observable Configuration Pattern**

```mermaid
graph LR
    A["sensor_function"] --> B["Observable()"]
    C["corrupter_function"] --> B
    D["filter_function"] --> B
    E["delayer_function"] --> B
    F["sampling_rate"] --> B
    
    B --> G["my_observable"]
    
    H["my_observable.set_*()"] --> I["runtime_modification"]
    I --> J["updated_behavior"]
```

Sources: [robosuite/utils/observables.py:311-365]()

## 8. Conclusion

Robosuite offers comprehensive vision and segmentation capabilities that can be used for a variety of robotics applications, from simple visual control to advanced perception tasks. The system integrates with external renderers like Isaac Sim for high-quality outputs and includes domain randomization features for robust sim-to-real transfer.

By combining segmentation data with other modalities like RGB and depth, developers can create sophisticated perception systems for robot learning and control.

---

# Page: Wrappers and Utilities

# Wrappers and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [robosuite/scripts/playback_demonstrations_from_hdf5.py](robosuite/scripts/playback_demonstrations_from_hdf5.py)
- [robosuite/scripts/tune_joints.py](robosuite/scripts/tune_joints.py)
- [robosuite/utils/mjcf_utils.py](robosuite/utils/mjcf_utils.py)
- [robosuite/wrappers/data_collection_wrapper.py](robosuite/wrappers/data_collection_wrapper.py)
- [robosuite/wrappers/demo_sampler_wrapper.py](robosuite/wrappers/demo_sampler_wrapper.py)

</details>



Robosuite provides an extensive system of wrappers and utilities that extend core environment functionality for research applications. These include environment adapters for external frameworks, data collection tools for demonstration learning, domain randomization for sim-to-real transfer, and utilities for MJCF model manipulation. The system is designed to be modular and composable.

## Architecture Overview

### Wrapper System Design

The wrapper system follows a decorator pattern where each wrapper extends environment functionality while preserving the base interface. All wrappers inherit from the base `Wrapper` class in `robosuite.wrappers`.

```mermaid
graph TB
    subgraph "Core Environment Hierarchy"
        A[MujocoEnv] --> B[RobotEnv] 
        B --> C[ManipulationEnv]
        C --> D["Task Environments<br/>(Lift, Stack, etc.)"]
    end
    
    subgraph "Wrapper Layer"
        E[Wrapper] --> F1[DataCollectionWrapper]
        E --> F2[GymWrapper] 
        E --> F3[DemoSamplerWrapper]
        E --> F4[DomainRandomizationWrapper]
        E --> F5[VisualizationWrapper]
    end
    
    subgraph "Utility Modules"
        G[mjcf_utils] --> H1[new_element]
        G --> H2[add_prefix]
        G --> H3[CustomMaterial]
        I[log_utils] --> J1[ROBOSUITE_DEFAULT_LOGGER]
        I --> J2[rs_assert]
    end
    
    D --> E
    F1 --> K["Demo Collection Pipeline"]
    F2 --> L["RL Framework Integration"]
    F3 --> M["Learning from Demonstrations"]
```

### Core Wrapper Methods

All wrappers implement the standard environment interface by forwarding calls to the wrapped environment and optionally modifying behavior:

| Method | Purpose |
|--------|---------|
| `reset()` | Environment initialization with wrapper-specific logic |
| `step(action)` | Action execution with data capture or modification |
| `render()` | Visualization with potential wrapper enhancements |
| `close()` | Cleanup including wrapper-specific resource management |

Sources: [robosuite/wrappers/data_collection_wrapper.py:16-27](), [robosuite/wrappers/demo_sampler_wrapper.py:18-90]()

## Key Wrappers

### GymWrapper

The `GymWrapper` adapts robosuite environments to be compatible with the OpenAI Gym/Gymnasium API, making it easy to use robosuite with learning frameworks that expect Gym-like interfaces.

```mermaid
classDiagram
    class Wrapper {
        +env
        +reset()
        +step(action)
        +render()
        +close()
    }
    
    class GymWrapper {
        +env
        +observation_space
        +action_space
        +flatten_obs
        +keys
        +reset(seed)
        +step(action)
        +compute_reward()
        +close()
        -_flatten_obs()
        -_filter_obs()
    }
    
    Wrapper <|-- GymWrapper
    GymWrapper --|> gym.Env
```

Key features:
- Supports both Gymnasium and legacy Gym interfaces
- Handles flattening of observation dictionaries if desired
- Properly converts action and observation spaces to Gym format
- Provides standardized reset and step methods that return data in Gym format

Example usage:

```python
# Create a robosuite environment with the GymWrapper
env = GymWrapper(
    suite.make(
        "Lift",
        robots="Panda",
        has_renderer=True,
        use_camera_obs=False
    )
)

# Now usable with standard Gym/Gymnasium patterns
obs, info = env.reset(seed=0)
action = env.action_space.sample()
obs, reward, terminated, truncated, info = env.step(action)
```

Sources: [robosuite/wrappers/gym_wrapper.py:26-179](robosuite/wrappers/gym_wrapper.py:26-179), [robosuite/demos/demo_gym_functionality.py:30-61](robosuite/demos/demo_gym_functionality.py:30-61)

## Data Collection System

### DataCollectionWrapper Implementation

The `DataCollectionWrapper` captures simulation trajectories for demonstration collection and imitation learning. It implements a sophisticated episode management system with configurable data collection and storage frequencies.

```mermaid
flowchart TD
    A[reset] --> B["_start_new_episode()"]
    B --> C["Store _current_task_instance_xml"]
    B --> D["Store _current_task_instance_state"]  
    B --> E[has_interaction = False]
    
    F[step] --> G{has_interaction?}
    G -->|No| H["_on_first_interaction()"]
    G -->|Yes| I["Normal step processing"]
    
    H --> J["Create ep_directory with timestamp"]
    H --> K["Save model.xml to disk"]
    H --> L["Save ep_meta.json"]
    H --> M["Store initial state"]
    
    I --> N{t % collect_freq == 0?}
    N -->|Yes| O["Append sim state to self.states"]
    N -->|Yes| P["Store action info to self.action_infos"]
    
    I --> Q{env._check_success()?}
    Q -->|Yes| R["Set self.successful = True"]
    
    I --> S{t % flush_freq == 0?}
    S -->|Yes| T["_flush() - Save data to .npz file"]
    T --> U["Clear self.states and self.action_infos"]
```

### Data Storage Format

The wrapper creates a structured directory layout for each episode:

| File | Content |
|------|---------|
| `model.xml` | MuJoCo model definition for the episode |
| `ep_meta.json` | Episode metadata from `env.get_ep_meta()` |
| `state_*.npz` | Simulation states, actions, and success flag |

### Key Implementation Details

The `DataCollectionWrapper` implements several critical features:

- **Deterministic Playback**: Uses `env.reset_from_xml_string()` and `env.sim.set_state_from_flattened()` to ensure recorded trajectories can be replayed deterministically [robosuite/wrappers/data_collection_wrapper.py:78-84]()

- **Memory Management**: Flushes data to disk every `flush_freq` steps to prevent memory overflow during long collection sessions [robosuite/wrappers/data_collection_wrapper.py:194-196]()

- **Episode Tracking**: Creates unique episode directories using timestamps to avoid conflicts [robosuite/wrappers/data_collection_wrapper.py:100-104]()

- **Action Information**: Stores both relative actions and absolute actions (if available) for comprehensive replay capability [robosuite/wrappers/data_collection_wrapper.py:180-188]()

### Integration with Demonstration Scripts

The collected data integrates with `playback_demonstrations_from_hdf5.py` for trajectory visualization and verification:

```mermaid
graph LR
    A[DataCollectionWrapper] --> B[Episode directories]
    B --> C[model.xml + states.npz]
    C --> D[convert_to_hdf5.py]
    D --> E[demo.hdf5]
    E --> F[playback_demonstrations_from_hdf5.py]
    F --> G[Trajectory visualization]
```

Sources: [robosuite/wrappers/data_collection_wrapper.py:16-207](), [robosuite/scripts/playback_demonstrations_from_hdf5.py:26-110]()

### DomainRandomizationWrapper

The `DomainRandomizationWrapper` adds support for domain randomization, which is crucial for sim-to-real transfer by randomizing visual and physical properties of the simulation.

```mermaid
graph TD
    subgraph "DomainRandomizationWrapper"
        A["Randomize Domain"] --> B1["TextureModder"]
        A --> B2["CameraModder"]
        A --> B3["LightingModder"]
        A --> B4["DynamicsModder"]
        
        B1 --> C1["Randomize Colors"]
        B1 --> C2["Randomize Textures"]
        
        B2 --> D1["Randomize Position"]
        B2 --> D2["Randomize Rotation"]
        B2 --> D3["Randomize FOV"]
        
        B3 --> E1["Randomize Light Position"]
        B3 --> E2["Randomize Light Direction"]
        B3 --> E3["Randomize Light Properties"]
        
        B4 --> F1["Randomize Mass/Inertia"]
        B4 --> F2["Randomize Friction"]
        B4 --> F3["Randomize Joint Properties"]
    end
```

Key features:
- Supports randomization of visual elements (colors, textures, camera parameters, lighting)
- Supports randomization of physical properties (mass, friction, joint parameters)
- Can randomize on reset or at specified intervals during episodes
- Provides control over randomization parameters
- Maintains default values to restore original environment state

Example usage:

```python
# Create a robosuite environment with the DomainRandomizationWrapper
env = DomainRandomizationWrapper(
    suite.make(
        "Lift",
        robots="Panda",
        has_renderer=True
    ),
    randomize_color=True,
    randomize_camera=True,
    randomize_lighting=True,
    randomize_dynamics=True,
    randomize_on_reset=True
)

# Environment interaction with randomization
env.reset()  # Domain is randomized on reset
for _ in range(1000):
    action = ...  # Your control policy
    obs, reward, done, info = env.step(action)  # Domain may be randomized during steps
    if done:
        break
```

Sources: [robosuite/wrappers/domain_randomization_wrapper.py:84-275](robosuite/wrappers/domain_randomization_wrapper.py:84-275), [robosuite/demos/demo_domain_randomization.py:1-78](robosuite/demos/demo_domain_randomization.py:1-78), [robosuite/utils/mjmod.py:20-779](robosuite/utils/mjmod.py:20-779)

### DemoSamplerWrapper

The `DemoSamplerWrapper` provides functionality to initialize environment states from demonstrations, which is useful for learning from demonstration or curriculum learning approaches.

```mermaid
graph TD
    subgraph "DemoSamplerWrapper Sampling Methods"
        A["sample()"] --> B{{"Sampling Scheme"}}
        B -->|"random"| C["_random_sample()"]
        B -->|"uniform"| D["_uniform_sample()"]
        B -->|"forward"| E["_forward_sample_open_loop()"]
        B -->|"reverse"| F["_reverse_sample_open_loop()"]
        
        C --> G["Normal env.reset()"]
        D --> H["Uniform state from demonstrations"]
        E --> I["States from beginning window"]
        F --> J["States from ending window"]
        
        I --> K["Growing window size"]
        J --> K
    end
```

Key features:
- Supports multiple sampling schemes for initializing environments from demonstrations
- Can mix normal environment resets with demonstration sampling
- Provides curriculum-like functionality with "forward" and "reverse" sampling schemes
- Compatible with demonstrations collected using the DataCollectionWrapper

Example usage:

```python
# Create a robosuite environment with the DemoSamplerWrapper
env = DemoSamplerWrapper(
    suite.make(
        "Lift",
        robots="Panda",
        has_renderer=True
    ),
    demo_path="path/to/demos",
    sampling_schemes=("uniform", "random"),
    scheme_ratios=(0.8, 0.2)
)

# Environment states will be sampled from demonstrations on reset
obs = env.reset()  # 80% chance of sampling from demonstrations, 20% normal reset
```

Sources: [robosuite/wrappers/demo_sampler_wrapper.py:18-316](robosuite/wrappers/demo_sampler_wrapper.py:18-316)

## Utilities for Domain Randomization

Robosuite includes several utility classes for domain randomization that are used by the `DomainRandomizationWrapper`. These modders provide fine-grained control over different aspects of the simulation.

```mermaid
classDiagram
    class BaseModder {
        +sim
        +random_state
        +update_sim(sim)
        +model
    }
    
    class TextureModder {
        +randomize()
        +save_defaults()
        +restore_defaults()
        +rand_rgb()
        +rand_checker()
        +rand_noise()
        +rand_gradient()
        +whiten_materials()
    }
    
    class LightingModder {
        +randomize()
        +save_defaults()
        +restore_defaults()
        +get_pos()
        +set_pos()
        +get_dir()
        +set_dir()
        +get_active()
        +set_active()
        +get_specular()
        +set_specular()
        +get_ambient()
        +set_ambient()
        +get_diffuse()
        +set_diffuse()
    }
    
    class CameraModder {
        +randomize()
        +save_defaults()
        +restore_defaults()
        +get_fovy()
        +set_fovy()
        +get_quat()
        +set_quat()
        +get_pos()
        +set_pos()
    }
    
    class DynamicsModder {
        +randomize()
        +save_defaults()
        +restore_defaults()
        +randomize_density()
        +randomize_body()
        +randomize_geom()
        +randomize_joint()
    }
    
    BaseModder <|-- TextureModder
    BaseModder <|-- LightingModder
    BaseModder <|-- CameraModder
    BaseModder <|-- DynamicsModder
```

Each modder follows a common pattern:
1. `save_defaults()` - Records the original parameters
2. `randomize()` - Applies randomization to the simulation
3. `restore_defaults()` - Reverts back to the original parameters

These utilities can be used independently or in combination with the `DomainRandomizationWrapper`.

Sources: [robosuite/utils/mjmod.py:20-779](robosuite/utils/mjmod.py:20-779)

## MJCF Utilities System

### XML Model Manipulation

The `mjcf_utils` module provides comprehensive tools for programmatic MJCF (MuJoCo XML Format) manipulation, essential for model generation and modification in robosuite.

```mermaid
graph TB
    subgraph "mjcf_utils Core Functions"
        A[new_element] --> B["Create ET.Element with attributes"]
        C[new_joint] --> D["Generate joint XML elements"]
        E[new_actuator] --> F["Create actuator elements with transmission"]
        G[new_site] --> H["Generate site markers for visualization"]
        I[new_geom] --> J["Create geometry elements"]
        K[new_body] --> L["Generate body containers"]
        M[new_inertial] --> N["Define mass and inertia properties"]
    end
    
    subgraph "Material and Texture System"
        O[CustomMaterial] --> P["Procedural material generation"]
        P --> Q["texture + material attribute pairs"]
        R[add_material] --> S["Apply materials to visual geoms"]
        T[recolor_collision_geoms] --> U["Modify collision geometry colors"]
    end
    
    subgraph "XML Tree Operations"
        V[add_prefix] --> W["Namespace management for model composition"]
        X[sort_elements] --> Y["Group elements by type and properties"]
        Z[find_elements] --> AA["Search XML tree by tag/attributes"]
        BB[find_parent] --> CC["Navigate XML hierarchy"]
    end
```

### Material and Texture Management

The `CustomMaterial` class enables procedural generation of textures and materials with sophisticated attribute handling:

| Texture Type | Implementation | Use Case |
|--------------|----------------|----------|
| File-based | `TEXTURES` dictionary mapping | Pre-defined textures from assets |
| RGBA procedural | PIL Image generation | Runtime color specification |
| Built-in patterns | `builtin="flat"` etc. | MuJoCo native patterns |

### XML Element Factory Functions

The utility provides factory functions for all major MuJoCo elements with automatic attribute conversion:

```mermaid
classDiagram
    class ElementFactory {
        +new_element(tag, name, **kwargs)
        +convert_to_string(inp)
        +array_to_string(array)
        +string_to_array(string)
    }
    
    class SpecificFactories {
        +new_joint(name, **kwargs)
        +new_actuator(name, joint, act_type)
        +new_site(name, rgba, pos, size)
        +new_geom(name, type, size, pos, group)
        +new_body(name, pos)
        +new_inertial(pos, mass)
    }
    
    ElementFactory <|-- SpecificFactories
```

### Advanced XML Manipulation

#### Prefix Management for Model Composition

The `add_prefix()` function enables safe model composition by adding namespace prefixes to named attributes:

- Searches through `MUJOCO_NAMED_ATTRIBUTES` set [robosuite/utils/mjcf_utils.py:61-91]()
- Applies prefixes to prevent naming conflicts during model merging
- Supports exclude filters for selective prefix application

#### Element Sorting and Organization  

The `sort_elements()` function uses `_element_filter()` to categorize XML elements:

| Category | Elements | Purpose |
|----------|----------|---------|
| `root_body` | Top-level body | Main robot/object structure |
| `bodies` | Nested body elements | Kinematic hierarchy |
| `joints` | Joint definitions | DOF specification |
| `actuators` | Motor elements | Control interface |
| `contact_geoms` | Group 0 geoms | Collision detection |
| `visual_geoms` | Group 1 geoms | Rendering |
| `sensors` | Sensor elements | Observation interface |

### Utilities for Model Persistence

The module includes functions for saving and loading simulation models:

- `save_sim_model(sim, fname)` - Exports current simulation state to XML [robosuite/utils/mjcf_utils.py:861-870]()
- `xml_path_completion(xml_path, root)` - Resolves relative asset paths [robosuite/utils/mjcf_utils.py:236-255]()
- `get_ids(sim, elements, element_type)` - Converts element names to MuJoCo IDs [robosuite/utils/mjcf_utils.py:873-912]()

Sources: [robosuite/utils/mjcf_utils.py:1-913]()

## Integration and Usage Patterns

The wrappers in robosuite are designed to be composable, allowing you to stack multiple wrappers to achieve combined functionality.

```mermaid
graph LR
    A["Base Environment"] --> B["DataCollectionWrapper"]
    B --> C["DomainRandomizationWrapper"]
    C --> D["GymWrapper"]
    D --> E["RL Training Loop"]
```

Common usage patterns include:

1. **Using GymWrapper for RL frameworks**:
   ```python
   env = GymWrapper(suite.make("Lift", robots="Panda"))
   # Now compatible with Stable Baselines, RLlib, etc.
   ```

2. **Collecting demonstrations**:
   ```python
   env = DataCollectionWrapper(
       suite.make("Lift", robots="Panda"),
       directory="demos"
   )
   # Run environment with human or scripted policy
   ```

3. **Learning from demonstrations**:
   ```python
   env = DemoSamplerWrapper(
       suite.make("Lift", robots="Panda"),
       demo_path="demos"
   )
   # Train policy with states sampled from demonstrations
   ```

4. **Sim-to-real transfer with domain randomization**:
   ```python
   env = DomainRandomizationWrapper(
       suite.make("Lift", robots="Panda"),
       randomize_dynamics=True
   )
   # Train robust policy that can handle parameter variations
   ```

5. **Combined usage for imitation learning with domain randomization**:
   ```python
   base_env = suite.make("Lift", robots="Panda")
   env = GymWrapper(
       DomainRandomizationWrapper(
           DemoSamplerWrapper(
               base_env,
               demo_path="demos"
           ),
           randomize_dynamics=True
       )
   )
   # Train with demonstrations, domain randomization, and Gym compatibility
   ```

Sources: [robosuite/wrappers/gym_wrapper.py:26-179](robosuite/wrappers/gym_wrapper.py:26-179), [robosuite/wrappers/data_collection_wrapper.py:16-206](robosuite/wrappers/data_collection_wrapper.py:16-206), [robosuite/wrappers/domain_randomization_wrapper.py:84-275](robosuite/wrappers/domain_randomization_wrapper.py:84-275), [robosuite/wrappers/demo_sampler_wrapper.py:18-316](robosuite/wrappers/demo_sampler_wrapper.py:18-316), [robosuite/demos/demo_gym_functionality.py:30-61](robosuite/demos/demo_gym_functionality.py:30-61)

## Demonstration and Utility Tools

### Demonstration Playback System

The `playback_demonstrations_from_hdf5.py` script provides comprehensive demonstration replay capabilities with two operational modes:

```mermaid
flowchart TD
    A[Load demo.hdf5] --> B[Extract env_name and env_info]
    B --> C[Create robosuite environment]
    C --> D{Playback Mode}
    
    D -->|"--use-actions"| E[Action Replay Mode]
    D -->|Default| F[State Replay Mode]
    
    E --> G["Load initial state with sim.set_state_from_flattened()"]
    G --> H["Execute actions with env.step()"]
    H --> I["Verify state consistency with recorded states"]
    
    F --> J["Iterate through recorded states"]
    J --> K["Force states with sim.set_state_from_flattened()"]
    K --> L["Update visualization with sim.forward()"]
```

#### Implementation Details

**Action Replay Mode** (`--use-actions` flag):
- Loads initial state from `states[0]` [robosuite/scripts/playback_demonstrations_from_hdf5.py:82-83]()
- Executes recorded actions through `env.step()` [robosuite/scripts/playback_demonstrations_from_hdf5.py:89-91]()
- Validates deterministic execution by comparing resulting states [robosuite/scripts/playback_demonstrations_from_hdf5.py:95-98]()

**State Replay Mode** (default):
- Directly applies recorded states without action execution [robosuite/scripts/playback_demonstrations_from_hdf5.py:103-105]()
- Useful for visualization when action determinism is not required

### Interactive Joint Tuning

The `tune_joints.py` script provides real-time robot joint position adjustment through keyboard control:

```mermaid
classDiagram
    class KeyboardHandler {
        +env: MujocoEnv
        +delta: float
        +active_robot_num: int
        +active_arm_joint: int
        +active_arm: str
        +current_joints_pos: np.array
        +listener: Listener
        +on_press(key)
        +on_release(key)
        +set_joint_positions(qpos)
        -_check_valid_joint(i)
        -_toggle_arm()
        -_update_joint_position(i, delta)
    }
    
    class ControlMapping {
        +"1-9": "Select active joint"
        +"UP/DOWN": "Increment/decrement joint"
        +"LEFT/RIGHT": "Adjust delta value"
        +"t": "Toggle robot/arm"
        +"r": "Reset joints to zero"
    }
    
    KeyboardHandler --> ControlMapping
```

#### Multi-Robot and Multi-Arm Support

The system handles complex robot configurations:

- **Single-arm robots**: Toggle between different robots using `active_robot_num` [robosuite/scripts/tune_joints.py:182-183]()
- **Dual-arm robots**: Toggle between left/right arms using `active_arm` [robosuite/scripts/tune_joints.py:184-186]()
- **Joint indexing**: 1-indexed joint selection with validation [robosuite/scripts/tune_joints.py:160-175]()

### Demonstration Sampling Integration

The `DemoSamplerWrapper` enables curriculum learning through configurable demonstration sampling schemes:

```mermaid
graph TB
    A[DemoSamplerWrapper] --> B[Load demo.hdf5]
    B --> C[Validate environment compatibility]
    C --> D{Sampling Scheme Selection}
    
    D -->|"random"| E["_random_sample()"]
    D -->|"uniform"| F["_uniform_sample()"]  
    D -->|"forward"| G["_forward_sample_open_loop()"]
    D -->|"reverse"| H["_reverse_sample_open_loop()"]
    
    E --> I["Return None - normal env.reset()"]
    F --> J["Uniform random state from any demonstration"]
    G --> K["Sample from growing window at demo start"]
    H --> L["Sample from growing window at demo end"]
    
    J --> M[sim.set_state_from_flattened]
    K --> M
    L --> M
```

#### Curriculum Learning Implementation

**Open-loop sampling schemes** provide progressive difficulty:

- `forward`: Starts from demonstration beginnings, gradually exposes later states [robosuite/wrappers/demo_sampler_wrapper.py:276-290]()
- `reverse`: Starts from demonstration endings, gradually exposes earlier states [robosuite/wrappers/demo_sampler_wrapper.py:239-253]()
- Window size increases every `open_loop_increment_freq` samples [robosuite/wrappers/demo_sampler_wrapper.py:249-253]()

#### XML Model Handling

For demonstrations with varied object properties (`need_xml=True`):
- Retrieves model XML from `demo_file["data/{}"].attrs["model_file"]` [robosuite/wrappers/demo_sampler_wrapper.py:312]()
- Applies model through `env.reset_from_xml_string()` [robosuite/wrappers/demo_sampler_wrapper.py:159]()
- Ensures environment matches demonstration conditions

Sources: [robosuite/scripts/playback_demonstrations_from_hdf5.py:26-110](), [robosuite/scripts/tune_joints.py:26-316](), [robosuite/wrappers/demo_sampler_wrapper.py:18-317]()

## Logging Utilities

Robosuite provides logging utilities for structured logging, error handling, and assertions. These utilities help with debugging and tracking the execution of your application.

```mermaid
classDiagram
    class DefaultLogger {
        +logger_name
        +__init__(logger_name, console_logging_level, file_logging_level)
        +get_logger()
    }
    
    class FileFormatter {
        +format(record)
    }
    
    class ConsoleFormatter {
        +format(record)
    }
    
    DefaultLogger --> FileFormatter
    DefaultLogger --> ConsoleFormatter
```

Key features:
- Color-coded log levels for better readability
- File logging for persistent records
- Console logging for immediate feedback
- Assertion utilities for validating conditions

Example usage:

```python
from robosuite.utils.log_utils import rs_assert, ROBOSUITE_DEFAULT_LOGGER

# Use the default logger
ROBOSUITE_DEFAULT_LOGGER.info("Starting simulation")

# Use the assertion utility
rs_assert(valid_condition, "Invalid condition encountered")
```

Sources: [robosuite/utils/log_utils.py:1-150](robosuite/utils/log_utils.py:1-150)

## Summary

Robosuite's wrappers and utilities provide a comprehensive toolkit for:
- Framework compatibility (GymWrapper)
- Data collection and demonstration learning (DataCollectionWrapper, DemoSamplerWrapper)
- Domain randomization for sim-to-real transfer (DomainRandomizationWrapper)
- MuJoCo model manipulation (MJCF utilities)
- Debugging and logging (Logging utilities)

These components can be used individually or combined to create sophisticated robotics research applications. They are designed to be modular, composable, and easy to use, extending the core functionality of robosuite environments.

---

# Page: Gym Integration

# Gym Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yaml](.github/workflows/pre-commit.yaml)
- [.github/workflows/run-tests.yaml](.github/workflows/run-tests.yaml)
- [requirements-extra.txt](requirements-extra.txt)
- [robosuite/demos/demo_gym_functionality.py](robosuite/demos/demo_gym_functionality.py)
- [robosuite/scripts/print_robosuite_info.py](robosuite/scripts/print_robosuite_info.py)
- [robosuite/wrappers/gym_wrapper.py](robosuite/wrappers/gym_wrapper.py)

</details>



## Purpose and Scope

The Gym Integration system provides compatibility between robosuite environments and the OpenAI Gym/Gymnasium API standard. This wrapper enables the use of robosuite environments with learning frameworks and libraries that expect the standard gym interface, such as OpenAI Baselines, Stable Baselines3, and other reinforcement learning toolkits.

For information about other environment wrappers and utilities, see [Data Collection](#7.2) and [Domain Randomization](#7.3).

## Architecture Overview

The gym integration is implemented through the `GymWrapper` class, which acts as an adapter between robosuite's native environment interface and the standardized gym API. The wrapper handles observation space conversion, action space mapping, and API method translation.

### Integration Architecture

```mermaid
graph TB
    subgraph "External RL Frameworks"
        RL["RL Libraries<br/>(Stable Baselines3, etc.)"]
        BASELINE["OpenAI Baselines"]
        CUSTOM["Custom RL Code"]
    end
    
    subgraph "Gym Integration Layer"
        GYMWRAPPER["GymWrapper"]
        OBSFILTER["Observation Filtering"]
        SPACEMAP["Space Mapping"]
    end
    
    subgraph "Robosuite Core"
        SUITE_ENV["robosuite.make()"]
        MUJOCO_ENV["MujocoEnv"]
        ROBOT_ENV["RobotEnv"]
        MANIP_ENV["ManipulationEnv"]
    end
    
    RL --> GYMWRAPPER
    BASELINE --> GYMWRAPPER
    CUSTOM --> GYMWRAPPER
    
    GYMWRAPPER --> OBSFILTER
    GYMWRAPPER --> SPACEMAP
    OBSFILTER --> SUITE_ENV
    SPACEMAP --> SUITE_ENV
    
    SUITE_ENV --> MUJOCO_ENV
    MUJOCO_ENV --> ROBOT_ENV  
    ROBOT_ENV --> MANIP_ENV
```

Sources: [robosuite/wrappers/gym_wrapper.py:1-185](), [robosuite/demos/demo_gym_functionality.py:1-62]()

## GymWrapper Implementation

The `GymWrapper` class provides the core integration functionality by inheriting from both the robosuite `Wrapper` base class and the gym `Env` interface.

### Class Structure

```mermaid
graph TB
    subgraph "Inheritance Hierarchy"
        GYM_ENV["gym.Env"]
        WRAPPER["robosuite.Wrapper"]
        GYMWRAPPER["GymWrapper"]
    end
    
    subgraph "Key Methods"
        RESET["reset(seed, options)"]
        STEP["step(action)"]
        CLOSE["close()"]
        COMPUTE_REWARD["compute_reward()"]
    end
    
    subgraph "Observation Processing"
        FLATTEN["_flatten_obs()"]
        FILTER["_filter_obs()"]
        OBS_SPACE["observation_space"]
    end
    
    subgraph "Action Processing"
        ACTION_SPACE["action_space"]
        ACTION_SPEC["env.action_spec"]
    end
    
    GYM_ENV --> GYMWRAPPER
    WRAPPER --> GYMWRAPPER
    
    GYMWRAPPER --> RESET
    GYMWRAPPER --> STEP
    GYMWRAPPER --> CLOSE
    GYMWRAPPER --> COMPUTE_REWARD
    
    GYMWRAPPER --> FLATTEN
    GYMWRAPPER --> FILTER
    GYMWRAPPER --> OBS_SPACE
    
    GYMWRAPPER --> ACTION_SPACE
    ACTION_SPEC --> ACTION_SPACE
```

Sources: [robosuite/wrappers/gym_wrapper.py:26-27](), [robosuite/wrappers/gym_wrapper.py:45-101]()

### Library Compatibility

The wrapper handles compatibility with both OpenAI Gym and Gymnasium libraries through dynamic imports:

| Library | Version Requirement | Priority |
|---------|-------------------|----------|
| Gymnasium | Any | Preferred |
| OpenAI Gym | >= 0.26.0 | Fallback |

The compatibility check is implemented at import time with appropriate error handling for unsupported versions.

Sources: [robosuite/wrappers/gym_wrapper.py:9-22](), [requirements-extra.txt:1-2]()

## Observation Space Handling

The wrapper provides flexible observation space conversion to accommodate different learning frameworks and use cases.

### Observation Processing Pipeline

```mermaid
graph TD
    subgraph "Robosuite Environment"
        ENV_RESET["env.reset()"]
        ENV_STEP["env.step()"]
        OBS_DICT["OrderedDict Observations"]
    end
    
    subgraph "Key Selection"
        DEFAULT_KEYS["Default Key Selection<br/>- robot*_proprio-state<br/>- object-state<br/>- *_image"]
        CUSTOM_KEYS["Custom Keys<br/>(user provided)"]
        KEY_FILTER["Key Filtering"]
    end
    
    subgraph "Output Format"
        FLATTEN_CHECK{"flatten_obs?"}
        FLAT_OBS["Flattened np.array"]
        DICT_OBS["Filtered Dict"]
        BOX_SPACE["spaces.Box"]
        DICT_SPACE["spaces.Dict"]
    end
    
    ENV_RESET --> OBS_DICT
    ENV_STEP --> OBS_DICT
    
    OBS_DICT --> DEFAULT_KEYS
    OBS_DICT --> CUSTOM_KEYS
    DEFAULT_KEYS --> KEY_FILTER
    CUSTOM_KEYS --> KEY_FILTER
    
    KEY_FILTER --> FLATTEN_CHECK
    FLATTEN_CHECK -->|True| FLAT_OBS
    FLATTEN_CHECK -->|False| DICT_OBS
    
    FLAT_OBS --> BOX_SPACE
    DICT_OBS --> DICT_SPACE
```

Sources: [robosuite/wrappers/gym_wrapper.py:55-82](), [robosuite/wrappers/gym_wrapper.py:102-126]()

### Default Observation Keys

When no keys are specified, the wrapper automatically selects observation components based on environment configuration:

- **Proprioceptive State**: `robot{idx}_proprio-state` for each robot
- **Object State**: `object-state` (if `use_object_obs=True`)
- **Camera Images**: `{camera_name}_image` (if `use_camera_obs=True`)

Sources: [robosuite/wrappers/gym_wrapper.py:55-66]()

## Usage Patterns

### Basic Integration Example

The most common usage pattern involves wrapping a robosuite environment during creation:

```python
# From demo_gym_functionality.py
env = GymWrapper(
    suite.make(
        "Lift",
        robots="Sawyer",
        use_camera_obs=False,
        has_offscreen_renderer=False,
        has_renderer=True,
        reward_shaping=True,
        control_freq=20,
    )
)
```

### API Method Mapping

| Gym Method | Robosuite Equivalent | Notes |
|------------|---------------------|-------|
| `reset(seed, options)` | `env.reset()` | Returns `(obs, info)` tuple |
| `step(action)` | `env.step(action)` | Returns `(obs, reward, terminated, truncated, info)` |
| `close()` | `env.close()` | Direct passthrough |
| `compute_reward()` | `env.reward()` | Compatibility method |

Sources: [robosuite/wrappers/gym_wrapper.py:127-184](), [robosuite/demos/demo_gym_functionality.py:49-61]()

## Configuration Options

### Constructor Parameters

The `GymWrapper` constructor accepts several configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `env` | `MujocoEnv` | Required | Base robosuite environment |
| `keys` | `list[str]` or `None` | `None` | Observation keys to include |
| `flatten_obs` | `bool` | `True` | Whether to flatten observations |

### Observation Space Configuration

**Flattened Mode (`flatten_obs=True`)**:
- Concatenates selected observations into a 1D numpy array
- Creates `spaces.Box` with infinite bounds
- Suitable for algorithms expecting vector observations

**Dictionary Mode (`flatten_obs=False`)**:
- Preserves observation structure as dictionary
- Creates `spaces.Dict` with appropriate sub-spaces
- Suitable for algorithms supporting structured observations

Sources: [robosuite/wrappers/gym_wrapper.py:45-98]()

## Integration Testing

The gym integration is validated through automated testing in the CI/CD pipeline, ensuring compatibility across different environments and configurations.

### Test Environment Configuration

The testing infrastructure uses specific environment variables for headless operation:

- `PYOPENGL_PLATFORM="osmesa"`
- `MUJOCO_GL="osmesa"`
- `NUMBA_DISABLE_JIT=1`

Sources: [.github/workflows/run-tests.yaml:56-61](), [.github/workflows/run-tests.yaml:33-44]()

## Compatibility Considerations

### Version Requirements

- **Gymnasium**: Recommended for new projects
- **OpenAI Gym**: Requires version >= 0.26.0 due to API changes
- **Python**: Compatible with Python 3.10+ (based on CI configuration)

### Known Limitations

1. The `compute_reward()` method is a compatibility stub and returns the environment's current reward
2. Goal-based RL interfaces are not fully implemented
3. Some gym-specific metadata fields may not be populated

Sources: [robosuite/wrappers/gym_wrapper.py:165-178](), [.github/workflows/run-tests.yaml:18-21]()

---

# Page: Data Collection

# Data Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [robosuite/scripts/playback_demonstrations_from_hdf5.py](robosuite/scripts/playback_demonstrations_from_hdf5.py)
- [robosuite/scripts/tune_joints.py](robosuite/scripts/tune_joints.py)
- [robosuite/utils/mjcf_utils.py](robosuite/utils/mjcf_utils.py)
- [robosuite/wrappers/data_collection_wrapper.py](robosuite/wrappers/data_collection_wrapper.py)
- [robosuite/wrappers/demo_sampler_wrapper.py](robosuite/wrappers/demo_sampler_wrapper.py)

</details>



## Purpose and Scope

This document describes the data collection wrappers and MJCF utilities in robosuite, which provide comprehensive simulation data management capabilities. These systems enable recording, storing, manipulating, and replaying simulation data for various research and development purposes.

The data collection and MJCF utility systems provide critical functionality for:
- Recording robot trajectories and simulation states for analysis
- Managing and manipulating MuJoCo XML models programmatically
- Sampling from collected demonstrations for training initialization
- Processing and converting simulation data between formats
- Debugging and validating robot behaviors and models

## System Architecture

### Data Collection and MJCF System Overview

The data collection system consists of wrapper classes that augment environments with recording capabilities, and MJCF utilities that provide programmatic manipulation of MuJoCo XML models and simulation data.

**Data Collection and MJCF Integration Flow**

```mermaid
flowchart TD
    A["Environment"] -->|"Wrapped with"| B["DataCollectionWrapper"]
    B -->|"Records states/actions"| C["NPZ Files"]
    D["gather_demonstrations_as_hdf5()"] -->|"Processes"| C
    D -->|"Creates"| E["HDF5 File"]
    E -->|"Used by"| F["DemoSamplerWrapper"]
    E -->|"Used by"| G["playback_demonstrations_from_hdf5.py"]
    
    H["MuJoCo XML Models"] -->|"save_sim_model()"| I["mjcf_utils"]
    I -->|"Manipulates"| H
    I -->|"Creates elements with"| J["new_element(), new_joint(), new_geom()"]
    I -->|"Finds elements with"| K["find_elements(), sort_elements()"]
    I -->|"Manages materials with"| L["CustomMaterial, add_material()"]
    
    B -->|"Saves model XML"| H
    F -->|"Loads model XML"| H
```

Sources: [robosuite/wrappers/data_collection_wrapper.py:16-206](), [robosuite/utils/mjcf_utils.py:1-913]()

### Core Components

The data collection and MJCF system has four primary components:

1. **DataCollectionWrapper**: Records states and actions during environment interactions
2. **DemoSamplerWrapper**: Samples from collected demonstrations for environment initialization
3. **MJCF Utilities**: Programmatic manipulation of MuJoCo XML models and simulation data
4. **Playback and Processing Scripts**: Tools for replaying and converting collected data

**Component Relationships**

```mermaid
classDiagram
    class DataCollectionWrapper {
        +directory: str
        +states: list
        +action_infos: list
        +successful: bool
        +collect_freq: int
        +flush_freq: int
        +reset()
        +step(action)
        +_flush()
        +_start_new_episode()
    }
    
    class DemoSamplerWrapper {
        +demo_path: str
        +sampling_schemes: list
        +scheme_ratios: list
        +sample()
        +reset()
        +_uniform_sample()
        +_forward_sample_open_loop()
    }
    
    class mjcf_utils {
        +save_sim_model()
        +new_element()
        +new_joint()
        +new_geom()
        +find_elements()
        +sort_elements()
        +CustomMaterial
        +add_material()
        +xml_path_completion()
    }
    
    class playback_demonstrations_from_hdf5 {
        +main()
    }
    
    DataCollectionWrapper --|> Wrapper
    DemoSamplerWrapper --|> Wrapper
    DataCollectionWrapper ..> mjcf_utils : uses save_sim_model
    playback_demonstrations_from_hdf5 ..> "HDF5 Files" : reads
    DemoSamplerWrapper ..> "HDF5 Files" : samples from
    mjcf_utils ..> "XML Models" : manipulates
```

Sources: [robosuite/wrappers/data_collection_wrapper.py:16-206](), [robosuite/wrappers/demo_sampler_wrapper.py:18-316](), [robosuite/utils/mjcf_utils.py:1-913]()

## Data Collection Wrappers

### DataCollectionWrapper

The `DataCollectionWrapper` class is the core component for recording simulation data. It wraps a robosuite environment and records states, actions, and metadata during interactions.

**Key Features**

- Records simulation states at configurable intervals (`collect_freq`)
- Collects action information including applied and absolute actions
- Tracks success status of episodes
- Periodically flushes data to disk (`flush_freq`)
- Creates timestamped directories for each episode
- Saves environment model XML for exact reproduction

**Implementation Details**

The wrapper maintains in-memory buffers for states and action information, which are flushed to disk at regular intervals:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `states` | `list` | Buffer for flattened simulation states |
| `action_infos` | `list` | Buffer for action dictionaries |
| `successful` | `bool` | Success status flag |
| `collect_freq` | `int` | Data collection frequency (env steps) |
| `flush_freq` | `int` | Disk flush frequency (env steps) |

**Data Collection Process**

```mermaid
sequenceDiagram
    participant User
    participant DCW as DataCollectionWrapper
    participant Env as Environment
    participant Disk
    
    User->>DCW: reset()
    DCW->>DCW: _start_new_episode()
    DCW->>Env: reset()
    
    loop Every step
        User->>DCW: step(action)
        DCW->>Env: step(action)
        
        alt collect_freq reached
            DCW->>Env: sim.get_state()
            DCW->>DCW: states.append(state)
            DCW->>DCW: action_infos.append(info)
        end
        
        alt flush_freq reached
            DCW->>Disk: _flush() to NPZ file
        end
    end
    
    User->>DCW: close()
    DCW->>Disk: _flush() remaining data
```

**Data Storage Format**

The wrapper saves recorded data to NPZ files with the following structure:

```
episode_directory/
├── model.xml                    # Environment model XML
├── ep_meta.json                # Episode metadata
└── state_<timestamp>.npz       # Recorded data
    ├── states: flattened MuJoCo states
    ├── action_infos: action dictionaries  
    ├── successful: boolean success status
    └── env: environment class name
```

Sources: [robosuite/wrappers/data_collection_wrapper.py:16-206]()

### DemoSamplerWrapper

The `DemoSamplerWrapper` provides functionality for sampling states from collected demonstrations to initialize environment episodes. This is useful for curriculum learning and altering start state distributions.

**Sampling Schemes**

| Scheme | Description | Use Case |
|--------|-------------|----------|
| `random` | Standard environment reset | Baseline comparison |
| `uniform` | Sample uniformly from all demo states | General imitation learning |
| `forward` | Sample from expanding window starting at demo beginning | Progressive curriculum |
| `reverse` | Sample from expanding window starting at demo end | Goal-conditioned learning |

**Implementation**

The wrapper selects sampling schemes probabilistically based on configured ratios:

```mermaid
flowchart TD
    A["reset()"] --> B["sample()"]
    B --> C{"Select scheme by\nscheme_ratios"}
    C -->|"random"| D["_random_sample()"]
    C -->|"uniform"| E["_uniform_sample()"]
    C -->|"forward"| F["_forward_sample_open_loop()"]
    C -->|"reverse"| G["_reverse_sample_open_loop()"]
    
    D --> H["env.reset()"]
    E --> I["Sample from demo HDF5"]
    F --> I
    G --> I
    
    I --> J["set_state_from_flattened()"]
    H --> K["Return observation"]
    J --> K
```

Sources: [robosuite/wrappers/demo_sampler_wrapper.py:18-316]()

## MJCF Utilities

The `mjcf_utils` module provides comprehensive utilities for programmatic manipulation of MuJoCo XML (MJCF) models and simulation data management.

### XML Path and Model Management

**Path Completion**

The `xml_path_completion()` function resolves relative XML paths to absolute paths, enabling flexible asset loading:

```python
def xml_path_completion(xml_path, root=None):
    """Converts local xml path to full path"""
    if xml_path.startswith("/"):
        return xml_path  # Already absolute
    else:
        root = root or robosuite.models.assets_root
        return os.path.join(root, xml_path)
```

**Model Saving**

The `save_sim_model()` function saves current simulation models to XML files:

```python
def save_sim_model(sim, fname):
    """Saves current model xml from sim to file"""
    with open(fname, "w") as f:
        sim.save(file=f, format="xml")
```

Sources: [robosuite/utils/mjcf_utils.py:236-255](), [robosuite/utils/mjcf_utils.py:861-871]()

### Element Creation and Manipulation

**Element Creation Functions**

The module provides factory functions for creating common MJCF elements:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `new_element()` | Generic element creation | `tag`, `name`, `**kwargs` |
| `new_joint()` | Joint element creation | `name`, joint type attributes |
| `new_actuator()` | Actuator element creation | `name`, `joint`, `act_type` |
| `new_geom()` | Geometry element creation | `name`, `type`, `size`, `pos` |
| `new_body()` | Body element creation | `name`, `pos` |
| `new_site()` | Site element creation | `name`, `rgba`, `pos`, `size` |

**Element Creation Process**

```mermaid
flowchart TD
    A["new_element(tag, name, **kwargs)"] --> B["Convert kwargs to strings"]
    B --> C["Remove None values"]
    C --> D["ET.Element(tag, attrib=kwargs)"]
    
    E["new_joint(name, **kwargs)"] --> A
    F["new_geom(name, type, size, **kwargs)"] --> A
    G["new_body(name, pos, **kwargs)"] --> A
    H["new_site(name, rgba, pos, **kwargs)"] --> A
```

Sources: [robosuite/utils/mjcf_utils.py:326-467]()

### Material and Texture Management

**CustomMaterial Class**

The `CustomMaterial` class provides programmatic creation of materials and textures:

```python
class CustomMaterial:
    def __init__(self, texture, tex_name, mat_name, 
                 tex_attrib=None, mat_attrib=None, shared=False):
        # Manages texture file linking and material attributes
        self.tex_attrib = {"name": tex_name, ...}
        self.mat_attrib = {"name": mat_name, "texture": tex_name, ...}
```

**Material Application**

The `add_material()` function applies materials to visual geometry elements:

```mermaid
graph TD
    A["add_material(root, naming_prefix, custom_material)"] --> B["Traverse XML tree"]
    B --> C{"Is visual geom\n(group=1)?"}
    C -->|Yes| D["Set material attribute"]
    C -->|No| E["Continue traversal"]
    D --> F["Return tex_element, mat_element"]
    E --> B
```

**Built-in Textures**

The module includes predefined textures for common materials:

| Category | Textures |
|----------|----------|
| Wood | `WoodRed`, `WoodGreen`, `WoodBlue`, `WoodLight`, `WoodDark` |
| Plaster | `PlasterCream`, `PlasterPink`, `PlasterYellow`, `PlasterGray` |
| Metal | `Metal`, `SteelBrushed`, `SteelScratched`, `Brass` |
| Objects | `Bread`, `Can`, `Ceramic`, `Cereal`, `Clay`, `Lemon` |

Sources: [robosuite/utils/mjcf_utils.py:135-234](), [robosuite/utils/mjcf_utils.py:572-625]()

### Element Finding and Sorting

**Element Search Functions**

| Function | Purpose | Parameters |
|----------|---------|------------|
| `find_elements()` | Find elements by tag and attributes | `root`, `tags`, `attribs`, `return_first` |
| `find_elements_by_substring()` | Find elements containing substrings | `root`, `tags`, `substrings`, `attribs` |
| `sort_elements()` | Categorize elements by type | `root`, `parent`, `element_filter` |

**Element Sorting Categories**

The default element filter categorizes elements into:

```mermaid
graph TD
    A["sort_elements()"] --> B["_element_filter()"]
    B --> C["root_body: Top-level body"]
    B --> D["bodies: Body elements"]
    B --> E["joints: Joint elements"]
    B --> F["actuators: Actuator elements"] 
    B --> G["sites: Site elements"]
    B --> H["sensors: Sensor elements"]
    B --> I["contact_geoms: Collision geoms (group 0)"]
    B --> J["visual_geoms: Visual geoms (group 1)"]
```

**Advanced Manipulation**

The module provides utilities for element modification:

- `add_prefix()`: Adds naming prefixes to elements and their references
- `recolor_collision_geoms()`: Changes collision geometry colors
- `set_alpha()`: Modifies transparency of visual elements
- `get_ids()`: Converts element names to MuJoCo IDs

Sources: [robosuite/utils/mjcf_utils.py:696-913]()

### Data Type Conversion

**String and Array Conversion**

The module provides utilities for converting between MuJoCo string formats and Python data types:

```python
def array_to_string(array):
    """[0, 1, 2] => "0 1 2" """
    return " ".join([str(x) for x in array])

def string_to_array(string):
    """'0 1 2' => [0, 1, 2]"""
    return np.array([float(x) if x != "None" else None 
                    for x in string.strip().split(" ")])

def convert_to_string(inp):
    """Converts any type to mujoco-xml compatible string"""
    if type(inp) in {list, tuple, np.ndarray}:
        return array_to_string(inp)
    elif type(inp) in {int, float, bool}:
        return str(inp).lower()
    # ... other type handling
```

Sources: [robosuite/utils/mjcf_utils.py:258-308]()

## Integration with Simulation Data

### Demonstration Playback

The `playback_demonstrations_from_hdf5.py` script provides two modes for replaying collected data:

**State Playback (Default)**
- Forces simulator state at each timestep
- Provides exact reproduction of recorded episodes
- Useful for visualization and validation

**Action Playback**
- Applies recorded actions to the simulator
- Tests action determinism and model consistency
- Validates that actions reproduce the same states

```mermaid
graph TD
    A["HDF5 Demo File"] --> B["playback_demonstrations_from_hdf5.py"]
    B --> C{"Playback Mode"}
    C -->|"--use-actions flag"| D["Action Playback"]
    C -->|"Default"| E["State Playback"]
    
    D --> F["env.sim.set_state_from_flattened(states[0])"]
    D --> G["for action in actions: env.step(action)"]
    
    E --> H["for state in states:"]
    E --> I["env.sim.set_state_from_flattened(state)"]
    
    G --> J["env.render()"]
    I --> J
```

Sources: [robosuite/scripts/playback_demonstrations_from_hdf5.py:79-108]()

### Model and State Management

**XML Model Integration**

The data collection system tightly integrates with MJCF utilities for model management:

1. `DataCollectionWrapper` saves model XML using `self.env.sim.model.get_xml()`
2. `DemoSamplerWrapper` loads model XML and uses `env.reset_from_xml_string()`
3. `mjcf_utils.save_sim_model()` provides standardized model saving

**State Consistency**

The system ensures state consistency through:

```mermaid
sequenceDiagram
    participant DCW as DataCollectionWrapper
    participant Sim as MuJoCo_Simulation
    participant Storage as Data_Storage
    
    Note over DCW: Episode Start
    DCW->>Sim: get_xml()
    DCW->>Sim: get_state().flatten()
    DCW->>DCW: Store initial state and XML
    
    Note over DCW: During Episode
    loop Every collect_freq steps
        DCW->>Sim: get_state().flatten()
        DCW->>Storage: Append state to buffer
    end
    
    Note over DCW: Episode End
    DCW->>Storage: Flush states and actions to NPZ
    DCW->>Storage: Save model XML to file
```

**Deterministic Reproduction**

The system supports deterministic playback through:
- Storing complete MuJoCo state (including randomization seeds)
- Saving exact model XML for each episode
- Using `env.set_ep_meta()` and `env.get_ep_meta()` for episode metadata

Sources: [robosuite/wrappers/data_collection_wrapper.py:70-85](), [robosuite/scripts/playback_demonstrations_from_hdf5.py:94-98]()

## Usage Examples

### Data Collection

**Basic Data Collection**

```python
import robosuite
from robosuite.wrappers import DataCollectionWrapper

# Create environment
env = robosuite.make("Lift", robots="Panda")

# Wrap with data collection
env = DataCollectionWrapper(
    env, 
    directory="./collected_data",
    collect_freq=1,      # Collect every step
    flush_freq=100       # Flush every 100 steps
)

# Collect data
for episode in range(10):
    obs = env.reset()
    done = False
    while not done:
        action = policy(obs)  # Your policy here
        obs, reward, done, info = env.step(action)
env.close()  # Flushes remaining data
```

**Demonstration Sampling**

```python
from robosuite.wrappers import DemoSamplerWrapper

# Create environment with demo sampling
env = DemoSamplerWrapper(
    env,
    demo_path="path/to/demonstrations", 
    sampling_schemes=["uniform", "random", "forward"],
    scheme_ratios=[0.5, 0.3, 0.2],
    need_xml=True  # If demos have different models
)

# Training with curriculum learning
for episode in range(num_episodes):
    obs = env.reset()  # May start from demo state
    # ... training loop
```

### MJCF Utilities

**Creating XML Elements**

```python
from robosuite.utils.mjcf_utils import (
    new_body, new_geom, new_joint, new_site, new_element
)

# Create a new body with geometry
body = new_body("my_body", pos=[0, 0, 1])
geom = new_geom("my_geom", type="box", size=[0.1, 0.1, 0.1])
joint = new_joint("my_joint", type="revolute", axis=[0, 0, 1])

# Attach geometry to body
body.append(geom)
body.append(joint)
```

**Material and Texture Management**

```python
from robosuite.utils.mjcf_utils import CustomMaterial, add_material

# Create custom material
material = CustomMaterial(
    texture="WoodRed",          # Use built-in texture
    tex_name="wood_texture",
    mat_name="wood_material",
    mat_attrib={"specular": "0.5", "shininess": "0.1"}
)

# Apply to XML tree
tex_elem, mat_elem, material, used = add_material(
    root=xml_root,
    naming_prefix="robot_",
    custom_material=material
)
```

**Element Finding and Manipulation**

```python
from robosuite.utils.mjcf_utils import (
    find_elements, sort_elements, add_prefix
)

# Find specific elements
joints = find_elements(xml_root, tags="joint", return_first=False)
arm_joints = find_elements(
    xml_root, 
    tags="joint",
    attribs={"name": "arm_joint_1"}
)

# Sort elements by type
sorted_elements = sort_elements(xml_root)
bodies = sorted_elements.get("bodies", [])
visual_geoms = sorted_elements.get("visual_geoms", [])

# Add naming prefix
add_prefix(xml_root, prefix="robot0_", tags="joint")
```

**Model Saving and Loading**

```python
from robosuite.utils.mjcf_utils import save_sim_model, xml_path_completion

# Save current simulation model
save_sim_model(env.sim, "saved_model.xml")

# Resolve asset paths
texture_path = xml_path_completion("textures/wood.png")
model_path = xml_path_completion("robots/panda/robot.xml")
```

### Playback and Analysis

**Playing Back Demonstrations**

```bash
# Basic state playback
python robosuite/scripts/playback_demonstrations_from_hdf5.py \
    --folder path/to/demo_folder

# Action playback with determinism check
python robosuite/scripts/playback_demonstrations_from_hdf5.py \
    --folder path/to/demo_folder \
    --use-actions
```

**Joint Tuning for Model Development**

```bash
# Interactive joint tuning
python robosuite/scripts/tune_joints.py \
    --env Lift \
    --robots Panda \
    --init_qpos 0 0.5 0 -1.5 0 1.8 0.78
```

Sources: [robosuite/wrappers/data_collection_wrapper.py:16-206](), [robosuite/utils/mjcf_utils.py:1-913](), [robosuite/scripts/playback_demonstrations_from_hdf5.py:26-111](), [robosuite/scripts/tune_joints.py:256-316]()

## Best Practices

1. **Collecting Demonstrations**:
   - Use the most appropriate input device for your task (SpaceMouse for precise control)
   - Set an appropriate control frequency (20 Hz is typical)
   - Only successful demonstrations are saved by default

2. **Storing Demonstrations**:
   - Demonstrations are saved hierarchically in HDF5 format
   - Each demo contains states, actions, and the model XML
   - The environment configuration is stored as metadata

3. **Using Demonstrations for RL**:
   - Start with primarily demo-based resets and gradually shift to random resets
   - Use the "forward" sampling scheme for curriculum learning

4. **Custom Data Recording**:
   - Extend `DataCollectionWrapper` if you need to record additional information
   - Adjust `collect_freq` and `flush_freq` based on your memory constraints

Sources: [robosuite/scripts/collect_human_demonstrations.py:1-371](), [robosuite/wrappers/data_collection_wrapper.py:1-207](), [robosuite/wrappers/demo_sampler_wrapper.py:1-316]()

---

# Page: Domain Randomization

# Domain Randomization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robosuite/demos/demo_collect_and_playback_data.py](robosuite/demos/demo_collect_and_playback_data.py)
- [robosuite/demos/demo_composite_robot.py](robosuite/demos/demo_composite_robot.py)
- [robosuite/demos/demo_domain_randomization.py](robosuite/demos/demo_domain_randomization.py)
- [robosuite/demos/demo_gripper_selection.py](robosuite/demos/demo_gripper_selection.py)
- [robosuite/demos/demo_random_action.py](robosuite/demos/demo_random_action.py)
- [robosuite/demos/demo_renderers.py](robosuite/demos/demo_renderers.py)
- [robosuite/demos/demo_segmentation.py](robosuite/demos/demo_segmentation.py)
- [robosuite/utils/log_utils.py](robosuite/utils/log_utils.py)
- [robosuite/utils/mjmod.py](robosuite/utils/mjmod.py)
- [robosuite/wrappers/domain_randomization_wrapper.py](robosuite/wrappers/domain_randomization_wrapper.py)

</details>



Domain randomization is a powerful technique used in robotic simulation to improve sim-to-real transfer of learned policies. This page documents the domain randomization functionality in robosuite, which allows users to introduce controlled variability into simulation environments, helping models trained in simulation become more robust when deployed on real hardware.

For information on data collection and demonstrations, see [Human Demonstration Collection](#5.3). For information on sensor corruption and observation noise, see [Sensor Realism](#6.3).

## Overview of Domain Randomization

Domain randomization works by varying simulation parameters during training, exposing policies to a diverse range of conditions that might be encountered in the real world. By training with randomized environments, agents learn to focus on the invariant aspects of the task rather than specific details that might differ between simulation and reality.

```mermaid
flowchart LR
    A["Policy Training"] --> B["Domain Randomized Simulation"]
    B --> C["Policy Learns to be Robust"]
    C --> D["Real-World Deployment"]
    
    subgraph "What is Randomized"
        E["Visual Properties"]
        F["Camera Parameters"]
        G["Lighting Conditions"] 
        H["Physics Properties"]
    end
    
    B --> E
    B --> F
    B --> G
    B --> H
```

Sources: [robosuite/wrappers/domain_randomization_wrapper.py:84-196](), [docs/demos.md:49-53]()

## Domain Randomization Architecture

Robosuite implements domain randomization through a wrapper class that modifies simulation parameters at specified intervals. The system is built around modular "modders" that handle different aspects of randomization.

```mermaid
classDiagram
    class DomainRandomizationWrapper {
        +__init__(env, seed, ...)
        +reset()
        +step(action)
        +randomize_domain()
        +save_default_domain()
        +restore_default_domain()
        -step_counter
        -modders
    }
    
    class BaseModder {
        +__init__(sim, random_state)
        +update_sim(sim)
        +save_defaults()
        +restore_defaults()
        +randomize()
    }
    
    class TextureModder {
        +randomize()
        +whiten_materials()
        +rand_rgb(name)
        +rand_checker(name)
        +rand_noise(name)
        +rand_gradient(name)
    }
    
    class LightingModder {
        +randomize()
        +set_pos(name, value)
        +set_dir(name, value)
        +set_specular(name, value)
        +set_ambient(name, value)
        +set_diffuse(name, value)
        +set_active(name, value)
    }
    
    class CameraModder {
        +randomize()
        +set_pos(name, value)
        +set_quat(name, value)
        +set_fovy(name, value)
    }
    
    class DynamicsModder {
        +randomize()
        +randomize_opt()
        +randomize_bodies()
        +randomize_geoms()
        +randomize_joints()
    }
    
    DomainRandomizationWrapper --> BaseModder: uses
    BaseModder <|-- TextureModder
    BaseModder <|-- LightingModder
    BaseModder <|-- CameraModder
    BaseModder <|-- DynamicsModder
```

Sources: [robosuite/wrappers/domain_randomization_wrapper.py:84-276](), [robosuite/utils/mjmod.py:20-780]()

## The DomainRandomizationWrapper

The `DomainRandomizationWrapper` is the main entry point for domain randomization in robosuite. It wraps an environment and provides methods to randomize various aspects of the simulation.

### Key Features

- Wraps any robosuite environment to add domain randomization capabilities
- Supports randomization of colors, textures, cameras, lighting, and physics properties
- Can randomize on environment reset and/or at specified step intervals
- Provides methods to save and restore default domain parameters
- Uses a separate random state to ensure reproducibility

### Initialization Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `env` | MujocoEnv | The environment to wrap |
| `seed` | int or None | Integer used to seed the randomization |
| `randomize_color` | bool | Whether to randomize geom colors and textures |
| `randomize_camera` | bool | Whether to randomize camera locations and parameters |
| `randomize_lighting` | bool | Whether to randomize light locations and properties |
| `randomize_dynamics` | bool | Whether to randomize dynamics parameters |
| `color_randomization_args` | dict | Color-specific randomization arguments |
| `camera_randomization_args` | dict | Camera-specific randomization arguments |
| `lighting_randomization_args` | dict | Lighting-specific randomization arguments |
| `dynamics_randomization_args` | dict | Dynamics-specific randomization arguments |
| `randomize_on_reset` | bool | Whether to randomize on every environment reset |
| `randomize_every_n_steps` | int | How often (in steps) to randomize the environment |

Sources: [robosuite/wrappers/domain_randomization_wrapper.py:84-196]()

## Types of Randomization

Robosuite supports four main types of domain randomization: visual (colors/textures), camera, lighting, and dynamics. Each is implemented through a dedicated "modder" class.

### Visual Randomization

The `TextureModder` handles randomization of colors and textures, supporting several variation types:

- **RGB Randomization**: Changes the base colors of geoms and textures
- **Checker Patterns**: Applies a randomized checker pattern
- **Noise Patterns**: Adds randomized noise to textures
- **Gradient Patterns**: Applies a randomized gradient to textures

Default parameters for visual randomization:

```python
DEFAULT_COLOR_ARGS = {
    "geom_names": None,  # all geoms are randomized
    "randomize_local": True,  # sample nearby colors
    "randomize_material": True,  # randomize material reflectance/shininess/specular
    "local_rgb_interpolation": 0.2,
    "local_material_interpolation": 0.3,
    "texture_variations": ["rgb", "checker", "noise", "gradient"],
    "randomize_skybox": True,  # randomize skybox too
}
```

Sources: [robosuite/wrappers/domain_randomization_wrapper.py:12-20](), [robosuite/utils/mjmod.py:782-898]()

### Camera Randomization

The `CameraModder` randomizes camera positions, orientations, and field of view parameters:

- Position perturbations
- Rotation perturbations
- Field of view (fovy) perturbations

Default parameters for camera randomization:

```python
DEFAULT_CAMERA_ARGS = {
    "camera_names": None,  # all cameras are randomized
    "randomize_position": True,
    "randomize_rotation": True,
    "randomize_fovy": True,
    "position_perturbation_size": 0.01,
    "rotation_perturbation_size": 0.087,  # about 5 degrees
    "fovy_perturbation_size": 5.0,
}
```

Sources: [robosuite/wrappers/domain_randomization_wrapper.py:22-30](), [robosuite/utils/mjmod.py:518-680]()

### Lighting Randomization

The `LightingModder` randomizes light properties including:

- Light positions
- Light directions
- Light color properties (specular, ambient, diffuse)
- Light active state

Default parameters for lighting randomization:

```python
DEFAULT_LIGHTING_ARGS = {
    "light_names": None,  # all lights are randomized
    "randomize_position": True,
    "randomize_direction": True,
    "randomize_specular": True,
    "randomize_ambient": True,
    "randomize_diffuse": True,
    "randomize_active": True,
    "position_perturbation_size": 0.1,
    "direction_perturbation_size": 0.35,
    "specular_perturbation_size": 0.1,
    "ambient_perturbation_size": 0.1,
    "diffuse_perturbation_size": 0.1,
}
```

Sources: [robosuite/wrappers/domain_randomization_wrapper.py:32-45](), [robosuite/utils/mjmod.py:62-516]()

### Dynamics Randomization

The `DynamicsModder` randomizes physics parameters including:

- Global parameters (density, viscosity)
- Body parameters (position, orientation, inertia, mass)
- Geom parameters (friction, solref, solimp)
- Joint parameters (stiffness, friction loss, damping, armature)

Default parameters for dynamics randomization:

```python
DEFAULT_DYNAMICS_ARGS = {
    # Opt parameters
    "randomize_density": True,
    "randomize_viscosity": True,
    "density_perturbation_ratio": 0.1,
    "viscosity_perturbation_ratio": 0.1,
    # Body parameters
    "body_names": None,  # all bodies randomized
    "randomize_position": True,
    "randomize_quaternion": True,
    "randomize_inertia": True,
    "randomize_mass": True,
    "position_perturbation_size": 0.0015,
    "quaternion_perturbation_size": 0.003,
    "inertia_perturbation_ratio": 0.02,
    "mass_perturbation_ratio": 0.02,
    # Geom parameters
    "geom_names": None,  # all geoms randomized
    "randomize_friction": True,
    "randomize_solref": True,
    "randomize_solimp": True,
    "friction_perturbation_ratio": 0.1,
    "solref_perturbation_ratio": 0.1,
    "solimp_perturbation_ratio": 0.1,
    # Joint parameters
    "joint_names": None,  # all joints randomized
    "randomize_stiffness": True,
    "randomize_frictionloss": True,
    "randomize_damping": True,
    "randomize_armature": True,
    "stiffness_perturbation_ratio": 0.1,
    "frictionloss_perturbation_size": 0.05,
    "damping_perturbation_size": 0.01,
    "armature_perturbation_size": 0.01,
}
```

Sources: [robosuite/wrappers/domain_randomization_wrapper.py:47-81]()

## Using Domain Randomization

### Basic Usage

To apply domain randomization to a robosuite environment, wrap it with the `DomainRandomizationWrapper`:

```python
import robosuite as suite
from robosuite.wrappers import DomainRandomizationWrapper

# Create the environment
env = suite.make(
    "Lift",
    robots="Panda",
    has_renderer=True,
    has_offscreen_renderer=False,
    use_camera_obs=False,
)

# Wrap the environment with domain randomization
env = DomainRandomizationWrapper(
    env,
    seed=42,  # Set a seed for reproducibility
    randomize_on_reset=True,  # Randomize when environment is reset
    randomize_every_n_steps=50,  # Randomize every 50 steps
)

# Use the environment as normal
obs = env.reset()
for i in range(1000):
    action = env.action_space.sample()
    obs, reward, done, info = env.step(action)
    env.render()
```

Sources: [robosuite/demos/demo_domain_randomization.py:1-78]()

### Workflow and Application

The following diagram illustrates the workflow of domain randomization during training and the application to sim-to-real transfer:

```mermaid
flowchart TD
    A["Create Base Environment"] --> B["Apply DomainRandomizationWrapper"]
    B --> C["Configure Randomization Parameters"]
    C --> D["Train Policy"]
    
    D --> E["Policy Exposed to Diverse Conditions"]
    E --> F["Policy Learns Invariant Features"]
    F --> G["Improved Robustness to Real-World Variations"]
    
    subgraph "Domain Randomization Lifecycle"
        H["env.reset()"] --> I["Restore Default Parameters"]
        I --> J["Normal Environment Reset"]
        J --> K["Save Default Parameters"]
        K --> L["Randomize Domain (If randomize_on_reset=True)"]
        
        M["env.step()"] --> N["Check Step Counter"]
        N --> O{"Randomize Every N Steps?"}
        O -- "Yes" --> P["randomize_domain()"]
        O -- "No" --> Q["Continue"]
        P --> Q
        Q --> R["Normal Environment Step"]
    end
```

Sources: [robosuite/wrappers/domain_randomization_wrapper.py:197-242]()

### Customizing Randomization

Each type of randomization can be customized by providing specific arguments to the wrapper. For example, to focus only on visual randomization with customized parameters:

```python
env = DomainRandomizationWrapper(
    env,
    # Only enable color randomization
    randomize_color=True,
    randomize_camera=False,
    randomize_lighting=False,
    randomize_dynamics=False,
    
    # Customize color randomization
    color_randomization_args={
        "geom_names": ["robot0_link0", "robot0_link1"],  # Only randomize specific geoms
        "randomize_local": True,  # Sample nearby colors
        "texture_variations": ["rgb", "checker"],  # Only use these variations
        "randomize_skybox": False,  # Don't randomize the skybox
    },
)
```

Sources: [robosuite/wrappers/domain_randomization_wrapper.py:84-196]()

### Manual Randomization

While automatic randomization on reset or every N steps is convenient, you can also manually control when randomization occurs:

```python
# Create a wrapper that doesn't automatically randomize
env = DomainRandomizationWrapper(
    env,
    randomize_on_reset=False,
    randomize_every_n_steps=0,  # 0 disables automatic randomization
)

# Manually trigger randomization when desired
obs = env.reset()
for i in range(1000):
    if i % 100 == 0:  # Randomize every 100 steps
        env.randomize_domain()
    
    action = env.action_space.sample()
    obs, reward, done, info = env.step(action)
```

Sources: [robosuite/wrappers/domain_randomization_wrapper.py:254-260]()

## Example: Domain Randomization in Action

The following image shows an example of domain randomization in robosuite, demonstrating visual appearance variations:

![collection of grippers](images/domain_randomization.png)

The effect of domain randomization can be visualized by running the demonstration script:

```bash
python robosuite/demos/demo_domain_randomization.py
```

This script creates an environment with domain randomization and controls it with random actions, showcasing the visual variations.

Sources: [docs/demos.md:49-53](), [robosuite/demos/demo_domain_randomization.py:1-78]()

## Implementation Details

### Saving and Restoring Default Parameters

A key aspect of domain randomization is the ability to track the original simulation parameters and restore them when needed:

1. When the wrapper is created, it saves the default parameters for all aspects that will be randomized
2. On environment reset, the default parameters are restored before the normal reset occurs
3. After reset, the new environment state becomes the new default
4. Randomization is then applied on top of this new default state

This approach ensures that randomization is applied consistently and doesn't compound over time.

```mermaid
sequenceDiagram
    participant User
    participant Wrapper as DomainRandomizationWrapper
    participant Modders as Modder Classes
    participant Env as Environment
    
    User->>Wrapper: create wrapper(env)
    Wrapper->>Modders: create modders
    Modders->>Modders: save_defaults()
    
    User->>Wrapper: reset()
    Wrapper->>Modders: restore_defaults()
    Wrapper->>Env: reset()
    Wrapper->>Modders: save_defaults()
    
    alt randomize_on_reset is True
        Wrapper->>Modders: randomize()
    end
    
    User->>Wrapper: step(action)
    
    alt step_counter % randomize_every_n_steps == 0
        Wrapper->>Modders: randomize()
    end
    
    Wrapper->>Env: step(action)
    Wrapper->>User: return observation, reward, done, info
```

Sources: [robosuite/wrappers/domain_randomization_wrapper.py:197-242](), [robosuite/wrappers/domain_randomization_wrapper.py:261-276]()

## Best Practices for Domain Randomization

1. **Start with small perturbations**: Begin with conservative randomization parameters and gradually increase them as your policy becomes more robust.

2. **Focus on relevant parameters**: Not all parameters need to be randomized. Focus on those that are most likely to vary between simulation and reality.

3. **Use a fixed seed for reproducibility**: When debugging, use a fixed seed to ensure consistent randomization.

4. **Balance randomization frequency**: Randomizing too frequently can make learning difficult, while randomizing too infrequently might not expose the policy to enough variation.

5. **Combine with other techniques**: Domain randomization works well in combination with other sim-to-real techniques like system identification and domain adaptation.

Sources: [robosuite/wrappers/domain_randomization_wrapper.py:84-196]()

## Conclusion

Domain randomization is a powerful technique for improving the robustness of policies trained in simulation. Robosuite provides a flexible and comprehensive implementation through the `DomainRandomizationWrapper`, allowing researchers to easily apply domain randomization to their experiments.

By exposing policies to a wide range of simulation conditions during training, domain randomization helps bridge the reality gap and increases the chance of successful transfer to real-world robots.

---

# Page: Demos and Examples

# Demos and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/algorithms/demonstrations.md](docs/algorithms/demonstrations.md)
- [docs/conf.py](docs/conf.py)
- [docs/demos.md](docs/demos.md)
- [docs/installation.md](docs/installation.md)
- [docs/modules/devices.md](docs/modules/devices.md)
- [docs/overview.md](docs/overview.md)
- [docs/simulation/device.rst](docs/simulation/device.rst)
- [docs/source/robosuite.devices.rst](docs/source/robosuite.devices.rst)

</details>



This document provides a comprehensive guide to the demonstration scripts and usage examples available in robosuite. These demo scripts showcase the framework's capabilities and serve as practical starting points for users to understand and interact with various system components.

The demos are organized into basic examples for fundamental usage patterns and advanced examples that demonstrate complex features and integrations. For information about collecting and using human demonstrations for learning, see [Human Demonstration Collection](#5.3) and [Demonstration Playback](#5.4).

## Demo Script Organization

The robosuite framework includes a comprehensive collection of demo scripts located in the [robosuite/demos/]() directory. These scripts are designed to showcase different aspects of the simulation framework and provide hands-on examples for users.

### Demo Categories and Purposes

```mermaid
graph TB
    subgraph "Basic Demos"
        RANDOM["demo_random_action.py<br/>Environment creation and basic control"]
        CONTROL["demo_control.py<br/>Controller testing and validation"]
        GRIPPER_SEL["demo_gripper_selection.py<br/>Gripper configuration options"]
    end
    
    subgraph "Advanced Feature Demos"
        DOMAIN["demo_domain_randomization.py<br/>Visual domain randomization"]
        SENSOR["demo_sensor_corruption.py<br/>Sensor noise and delays"]
        GRIPPER_INT["demo_gripper_interaction.py<br/>Procedural scene generation"]
    end
    
    subgraph "Data and Integration Demos"
        PLAYBACK["demo_collect_and_playback_data.py<br/>Trajectory recording and replay"]
        GYM["demo_gym_functionality.py<br/>OpenAI Gym compatibility"]
        VIDEO["demo_video_recording.py<br/>Video capture and export"]
    end
    
    subgraph "Teleoperation and Device Demos"
        DEVICE["demo_device_control.py<br/>Human teleoperation interface"]
        USD["demo_usd_export.py<br/>USD format export for rendering"]
        RENDER["demo_renderers.py<br/>Rendering system options"]
    end
    
    RANDOM --> CONTROL
    CONTROL --> GRIPPER_SEL
    GRIPPER_SEL --> DOMAIN
    
    DOMAIN --> SENSOR
    SENSOR --> GRIPPER_INT
    
    GRIPPER_INT --> PLAYBACK
    PLAYBACK --> GYM
    GYM --> VIDEO
    
    VIDEO --> DEVICE
    DEVICE --> USD
    USD --> RENDER
```

Sources: [docs/demos.md:3-231]()

## Basic Demos

### Environment Configuration Demo

The `demo_random_action.py` script serves as the primary introduction to robosuite's modular design. It demonstrates environment instantiation with configurable components and random action sampling.

**Key Features:**
- Environment creation using `robosuite.make()`
- Robot selection from `suite.ALL_ROBOTS`
- Controller selection from `suite.ALL_PART_CONTROLLERS`
- Gripper configuration from `suite.ALL_GRIPPERS`
- Random action generation and execution

**Usage Pattern:**
```bash
python demo_random_action.py --environment Lift --robots Panda --controller OSC_POSE
```

Sources: [docs/demos.md:11-12](), [docs/installation.md:17-18](), [docs/installation.md:47-48]()

### Controller Testing Demo

The `demo_control.py` script provides systematic testing of controller functionalities by executing sequential perturbations across each control dimension.

**Testing Sequence for OSC_POSE Controller:**
| Action Phase | Control Vector | Description |
|--------------|----------------|-------------|
| Translation X | `(dx, 0, 0, 0, 0, 0, grip)` | Linear movement in x-direction |
| Rest Phase | `(0, 0, 0, 0, 0, 0, grip)` | Stationary pause |
| Translation Y | `(0, dy, 0, 0, 0, 0, grip)` | Linear movement in y-direction |
| Rotation Roll | `(0, 0, 0, dr, 0, 0, grip)` | Rotation about x-axis |

**Controller Behavior Validation:**
- `OSC_POSE`: Sequential linear and rotational movements in global frame
- `OSC_POSITION`: Linear movements only in global frame
- `IK_POSE`: Linear and rotational movements in local end-effector frame
- `JOINT_POSITION`, `JOINT_VELOCITY`: Sequential joint-space control
- `JOINT_TORQUE`: Direct torque control with expected lethargic behavior

Sources: [docs/demos.md:15-47]()

### Gripper Selection Demo

The `demo_gripper_selection.py` script demonstrates gripper configuration through the `gripper_type` parameter, showcasing the diversity of available end-effectors.

```mermaid
graph LR
    DEMO[demo_gripper_selection.py] --> GRIPPER_TYPE[gripper_type parameter]
    GRIPPER_TYPE --> ALL_GRIPPERS[suite.ALL_GRIPPERS]
    ALL_GRIPPERS --> PANDA[PandaGripper]
    ALL_GRIPPERS --> ROBOTIQ[Robotiq85Gripper]
    ALL_GRIPPERS --> INSPIRE[InspireHand]
    ALL_GRIPPERS --> FOURIER[FourierGR1Gripper]
```

Sources: [docs/demos.md:60-63]()

## Advanced Demos

### Domain Randomization Demo

The `demo_domain_randomization.py` script showcases environmental variation capabilities through the `DomainRandomizationWrapper` class.

**Randomization Features:**
- Visual color variations
- Texture randomization
- Camera viewpoint modifications
- Material property changes

**Implementation:**
```python
# Wrapper usage pattern shown in demo
env = DomainRandomizationWrapper(env, randomization_config)
```

Sources: [docs/demos.md:49-53]()

### Sensor Corruption Demo

The `demo_sensor_corruption.py` script demonstrates realistic sensor modeling through the `Observable` system, including noise injection and delay simulation.

**Sensor Realism Features:**
- Variable sensor noise modeling
- Configurable sensor delays
- Realistic sampling frequencies
- Sim-to-real transfer enhancement

Sources: [docs/demos.md:56-57]()

### Gripper Interaction and Procedural Generation Demo

The `demo_gripper_interaction.py` script illustrates advanced scene construction using MJCF utility functions and gripper-object interactions.

**Capabilities:**
- Procedural scene generation
- Gripper import and integration
- Object interaction setup
- MJCF manipulation utilities

Sources: [docs/demos.md:65-67]()

## Data Collection and Integration Demos

### Trajectory Recording and Playback Demo

The `demo_collect_and_playback_data.py` script demonstrates the `DataCollectionWrapper` for recording and replaying robot trajectories.

```mermaid
graph TD
    DEMO[demo_collect_and_playback_data.py] --> WRAPPER[DataCollectionWrapper]
    WRAPPER --> RECORD[Record States]
    WRAPPER --> SAVE[Save to .npz files]
    RECORD --> STATES[Environment States]
    RECORD --> ACTIONS[Robot Actions]
    SAVE --> TEMP[/tmp directory]
    TEMP --> LOAD[Load for Playback]
    LOAD --> RESET[Reset to Saved States]
```

**Data Storage:**
- Environment states stored in `.npz` format
- Default storage path: `/tmp`
- State-based reset for accurate replay

Sources: [docs/demos.md:70-74]()

### OpenAI Gym Compatibility Demo

The `demo_gym_functionality.py` script shows integration with OpenAI Gym-style APIs through the `GymWrapper` class.

**Integration Pattern:**
```python
# Standard Gym interface adaptation
env = GymWrapper(robosuite_env)
observation = env.reset()
action = env.action_space.sample()
observation, reward, done, info = env.step(action)
```

Sources: [docs/demos.md:76-94]()

### Video Recording Demo

The `demo_video_recording.py` script demonstrates video capture capabilities using the `imageio` library with offscreen rendering.

**Features:**
- MP4 format output
- Offscreen rendering support
- Policy behavior visualization
- Configurable environment and robot selection

Sources: [docs/demos.md:172-176]()

## Teleoperation and Device Integration Demos

### Device Control Demo

The `demo_device_control.py` script provides comprehensive teleoperation capabilities across multiple input devices.

```mermaid
graph TB
    subgraph "Input Devices"
        KB[Keyboard Device]
        SM[SpaceMouse Device]
        DS[DualSense Device]
        MJGUI[MjGUI Device]
    end
    
    subgraph "Control Interface"
        DEVICE_DEMO[demo_device_control.py]
        POS_SENS[--pos_sensitivity]
        ROT_SENS[--rot_sensitivity]
    end
    
    subgraph "Environment Configuration"
        ENV_PARAM[--environment]
        ROBOT_PARAM[--robots]
        CONFIG_PARAM[--config]
    end
    
    KB --> DEVICE_DEMO
    SM --> DEVICE_DEMO
    DS --> DEVICE_DEMO
    MJGUI --> DEVICE_DEMO
    
    DEVICE_DEMO --> POS_SENS
    DEVICE_DEMO --> ROT_SENS
    DEVICE_DEMO --> ENV_PARAM
    DEVICE_DEMO --> ROBOT_PARAM
    DEVICE_DEMO --> CONFIG_PARAM
```

**Device-Specific Features:**

| Device | Platform Support | Key Features |
|--------|------------------|-------------|
| Keyboard | All platforms | 6-DoF end-effector control via key mapping |
| SpaceMouse | macOS primary | 6-DoF continuous control with dedicated driver |
| DualSense | Linux/Windows | Joystick-based control with trigger sensitivity |
| MjGUI | All platforms | Interactive GUI with drag-and-drop manipulation |

Sources: [docs/demos.md:97-171]()

### Rendering Options Demo

The `demo_renderers.py` script showcases different rendering backends available in robosuite.

**Supported Renderers:**
- `default`: Standard MuJoCo renderer
- `mujoco`: Alternative MuJoCo rendering pipeline

Sources: [docs/demos.md:178-183]()

### USD Export Demo

The `demo_usd_export.py` script demonstrates export capabilities for external rendering systems like NVIDIA Omniverse and Blender.

**USD Export Workflow:**
1. Install dependencies: `usd-core`, `pillow`, `tqdm`
2. Create `USDExporter` instance with MjModel and MjData
3. Update scene with `update_scene(data)`
4. Save trajectory with `save_scene(filetype="usd")`

**Export Configuration:**
- Multiple USD format support (`.usd`, `.usda`, `.usdc`)
- Configurable light intensity and framerate
- Camera selection and asset management
- Shareable vs. absolute path options

Sources: [docs/demos.md:185-230]()

## Demo System Integration

The demo scripts integrate with robosuite's core systems to provide comprehensive examples of framework capabilities.

```mermaid
graph TB
    subgraph "Demo Scripts Layer"
        BASIC_DEMOS[Basic Demos<br/>random_action, control, gripper]
        ADVANCED_DEMOS[Advanced Demos<br/>domain_rand, sensor, interaction]
        INTEGRATION_DEMOS[Integration Demos<br/>gym, video, usd_export]
        TELEOP_DEMOS[Teleoperation Demos<br/>device_control, renderers]
    end
    
    subgraph "Core Systems Interface"
        ENV_FACTORY[robosuite.make]
        CONTROLLER_SYS[Controller System]
        DEVICE_SYS[Device System]
        WRAPPER_SYS[Wrapper System]
    end
    
    subgraph "Framework Components"
        ENVIRONMENTS[Environments]
        ROBOTS[Robot Models]
        CONTROLLERS[Controllers]
        DEVICES[Input Devices]
        WRAPPERS[Environment Wrappers]
    end
    
    BASIC_DEMOS --> ENV_FACTORY
    BASIC_DEMOS --> CONTROLLER_SYS
    
    ADVANCED_DEMOS --> ENV_FACTORY
    ADVANCED_DEMOS --> WRAPPER_SYS
    
    INTEGRATION_DEMOS --> WRAPPER_SYS
    INTEGRATION_DEMOS --> ENV_FACTORY
    
    TELEOP_DEMOS --> DEVICE_SYS
    TELEOP_DEMOS --> ENV_FACTORY
    
    ENV_FACTORY --> ENVIRONMENTS
    ENV_FACTORY --> ROBOTS
    CONTROLLER_SYS --> CONTROLLERS
    DEVICE_SYS --> DEVICES
    WRAPPER_SYS --> WRAPPERS
```

Sources: [docs/demos.md:3-231](), [docs/overview.md:16-24]()

## Usage Patterns and Command Line Interface

### Standard Execution Pattern

Most demo scripts follow a consistent command-line argument structure:

```bash
# Basic environment configuration
python demo_script.py --environment <ENV_NAME> --robots <ROBOT_NAME>

# Controller specification
python demo_script.py --controller <CONTROLLER_TYPE>

# Device-specific options
python demo_script.py --device <DEVICE_TYPE> --pos_sensitivity <FLOAT> --rot_sensitivity <FLOAT>
```

### Platform-Specific Considerations

**macOS Users:**
- Use `mjpython` instead of `python` for MuJoCo viewer compatibility
- SpaceMouse requires official 3Dconnexion driver installation
- MjGUI device requires `fn + Ctrl + right click` for interaction

**Linux Users:**
- DualSense controller may require udev rules configuration
- Standard `python` command works for all renderers

**Windows Users:**
- Requires `C:\tmp\` directory creation for logging
- May need `mujoco.dll` file placement in utils directory
- EGL to WGL conversion in `binding_utils.py` for rendering

Sources: [docs/demos.md:5-9](), [docs/installation.md:20-24](), [docs/installation.md:50-54](), [docs/installation.md:56-92]()

---

# Page: Basic Demos

# Basic Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/algorithms/demonstrations.md](docs/algorithms/demonstrations.md)
- [docs/conf.py](docs/conf.py)
- [docs/demos.md](docs/demos.md)
- [docs/installation.md](docs/installation.md)
- [docs/modules/devices.md](docs/modules/devices.md)
- [docs/overview.md](docs/overview.md)
- [docs/simulation/device.rst](docs/simulation/device.rst)
- [docs/source/robosuite.devices.rst](docs/source/robosuite.devices.rst)
- [robosuite/demos/demo_collect_and_playback_data.py](robosuite/demos/demo_collect_and_playback_data.py)
- [robosuite/demos/demo_composite_robot.py](robosuite/demos/demo_composite_robot.py)
- [robosuite/demos/demo_domain_randomization.py](robosuite/demos/demo_domain_randomization.py)
- [robosuite/demos/demo_gripper_selection.py](robosuite/demos/demo_gripper_selection.py)
- [robosuite/demos/demo_random_action.py](robosuite/demos/demo_random_action.py)
- [robosuite/demos/demo_renderers.py](robosuite/demos/demo_renderers.py)
- [robosuite/demos/demo_segmentation.py](robosuite/demos/demo_segmentation.py)
- [robosuite/utils/log_utils.py](robosuite/utils/log_utils.py)
- [robosuite/utils/mjmod.py](robosuite/utils/mjmod.py)
- [robosuite/wrappers/domain_randomization_wrapper.py](robosuite/wrappers/domain_randomization_wrapper.py)

</details>



This document covers the fundamental demo scripts provided in robosuite for basic environment interaction, visualization, and getting started with the framework. These demos serve as entry points for new users to understand core robosuite functionality. For more complex examples including teleoperation, data collection, and advanced rendering, see [Advanced Demos](#8.2).

## Demo Script Overview

Robosuite provides a collection of demonstration scripts in the [`robosuite/demos/`]() directory that showcase different aspects of the simulation framework. The basic demos focus on fundamental operations like environment creation, robot control, and visualization options.

```mermaid
graph TB
    subgraph "Basic Demo Scripts"
        DRA["demo_random_action.py<br/>Interactive environment selection<br/>Random policy execution"]
        DGS["demo_gripper_selection.py<br/>Gripper comparison<br/>Sequential testing"]
        DR["demo_renderers.py<br/>Renderer options<br/>Visualization modes"]
        DS["demo_segmentation.py<br/>Segmentation rendering<br/>Computer vision"]
    end
    
    subgraph "Core Components"
        SUITE["suite.make()<br/>Environment factory"]
        ENV["MujocoEnv<br/>Base environment"]
        UTILS["input_utils<br/>Interactive selection"]
        RENDER["Rendering system"]
    end
    
    subgraph "User Interaction"
        CLI["Command line arguments"]
        INTERACTIVE["Interactive prompts"]
        VISUAL["Visual output"]
    end
    
    DRA --> SUITE
    DRA --> UTILS
    DGS --> SUITE
    DR --> SUITE
    DS --> SUITE
    
    SUITE --> ENV
    UTILS --> INTERACTIVE
    ENV --> RENDER
    RENDER --> VISUAL
    
    CLI --> DRA
    CLI --> DGS
    CLI --> DR
    CLI --> DS
```

Sources: [docs/demos.md:3-13](), [robosuite/demos/demo_random_action.py:1-68](), [robosuite/demos/demo_gripper_selection.py:1-57](), [robosuite/demos/demo_renderers.py:1-124]()

## Core Demo Workflow

All basic demos follow a similar execution pattern that demonstrates the standard robosuite environment lifecycle.

```mermaid
graph TD
    START["Script execution"] --> SETUP["Setup and imports"]
    SETUP --> CONFIG["Configuration<br/>- Environment selection<br/>- Robot selection<br/>- Controller setup"]
    CONFIG --> CREATE["suite.make()<br/>Environment creation"]
    CREATE --> RESET["env.reset()<br/>Initialize simulation"]
    RESET --> LOOP["Main simulation loop"]
    
    subgraph "Simulation Loop"
        ACTION["Generate action<br/>np.random.randn()"]
        STEP["env.step(action)<br/>Execute action"]
        RENDER["env.render()<br/>Display frame"]
        TIMING["Frame rate control<br/>time.sleep()"]
        
        ACTION --> STEP
        STEP --> RENDER
        RENDER --> TIMING
        TIMING --> ACTION
    end
    
    LOOP --> ACTION
    ACTION --> CHECK{"Continue?"}
    CHECK -->|Yes| ACTION
    CHECK -->|No| CLEANUP["env.close()<br/>Cleanup"]
```

Sources: [robosuite/demos/demo_random_action.py:42-68](), [robosuite/demos/demo_gripper_selection.py:22-56](), [robosuite/demos/demo_renderers.py:94-123]()

## Essential Demo Scripts

### demo_random_action.py

The primary starter demo script that highlights robosuite's modular design. This script demonstrates interactive environment and robot selection, followed by random action execution.

**Key Features:**
- Interactive environment selection via `choose_environment()`
- Multi-arm environment configuration handling
- Robot selection with support for humanoids and multi-robot setups
- Random action generation from controller action space
- Basic frame rate control

**Usage:**
```bash
python robosuite/demos/demo_random_action.py
```

The script creates an options dictionary and uses interactive utility functions from [robosuite/utils/input_utils.py]() to populate environment configuration:

[robosuite/demos/demo_random_action.py:17-39]()

Sources: [docs/demos.md:11-12](), [robosuite/demos/demo_random_action.py:8-68]()

### demo_gripper_selection.py

Demonstrates gripper selection and comparison by sequentially testing all available grippers in the framework.

**Key Features:**
- Iterates through `suite.ALL_GRIPPERS` 
- Shows gripper-specific behavior differences
- Uses consistent environment (`Lift`) for comparison
- Demonstrates `gripper_types` parameter usage

The script loops through all registered grippers and creates separate environment instances:

[robosuite/demos/demo_gripper_selection.py:16-31]()

Sources: [docs/demos.md:60-63](), [robosuite/demos/demo_gripper_selection.py:1-57]()

### demo_renderers.py

Showcases different rendering options available in robosuite, demonstrating how to configure visualization modes.

**Key Features:**
- Command-line renderer selection via `--renderer` argument
- Interactive environment and robot configuration
- Composite controller configuration loading
- Support for multiple renderer backends

The script demonstrates renderer configuration through the `suite.make()` call:

[robosuite/demos/demo_renderers.py:94-102]()

Sources: [docs/demos.md:178-183](), [robosuite/demos/demo_renderers.py:43-124]()

### demo_segmentation.py

Demonstrates segmentation rendering capabilities for computer vision applications.

**Key Features:**
- Segmentation-level configuration (`instance`, `class`, `element`)
- Color randomization for visualization
- Video recording with segmentation output
- Offscreen rendering for data generation

The script configures camera segmentation through environment parameters:

[robosuite/demos/demo_segmentation.py:75-87]()

Sources: [robosuite/demos/demo_segmentation.py:1-112]()

## Running Your First Demo

For new users, the recommended sequence is:

1. **Start with `demo_random_action.py`** - This provides the basic interaction pattern:
   ```bash
   python robosuite/demos/demo_random_action.py
   ```

2. **Test different grippers** with `demo_gripper_selection.py`:
   ```bash
   python robosuite/demos/demo_gripper_selection.py
   ```

3. **Explore rendering options** with `demo_renderers.py`:
   ```bash
   python robosuite/demos/demo_renderers.py --renderer mujoco
   ```

**Note for Mac users:** Use `mjpython` instead of `python` for scripts requiring the mjviewer renderer:
```bash
mjpython robosuite/demos/demo_random_action.py
```

Sources: [docs/demos.md:5-9](), [docs/installation.md:21-24]()

## Common Patterns

### Environment Creation Pattern

All basic demos follow this pattern for environment instantiation:

```python
env = suite.make(
    env_name="EnvironmentName",
    robots="RobotName", 
    has_renderer=True,
    has_offscreen_renderer=False,
    ignore_done=True,
    use_camera_obs=False,
    control_freq=20,
)
```

### Action Space Interaction

Demos typically generate random actions within the controller's action space:

```python
low, high = env.action_spec
action = np.random.uniform(low, high)
obs, reward, done, _ = env.step(action)
```

### Frame Rate Control

Most demos implement frame rate limiting for smooth visualization:

```python
start = time.time()
# ... simulation step ...
elapsed = time.time() - start
diff = 1 / MAX_FR - elapsed
if diff > 0:
    time.sleep(diff)
```

Sources: [robosuite/demos/demo_random_action.py:42-68](), [robosuite/demos/demo_gripper_selection.py:22-53](), [robosuite/demos/demo_renderers.py:106-121]()

---

# Page: Advanced Demos

# Advanced Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/algorithms/demonstrations.md](docs/algorithms/demonstrations.md)
- [docs/conf.py](docs/conf.py)
- [docs/demos.md](docs/demos.md)
- [docs/installation.md](docs/installation.md)
- [docs/modules/devices.md](docs/modules/devices.md)
- [docs/overview.md](docs/overview.md)
- [docs/simulation/device.rst](docs/simulation/device.rst)
- [docs/source/robosuite.devices.rst](docs/source/robosuite.devices.rst)
- [robosuite/demos/demo_device_control.py](robosuite/demos/demo_device_control.py)
- [robosuite/demos/demo_sensor_corruption.py](robosuite/demos/demo_sensor_corruption.py)
- [robosuite/demos/demo_usd_export.py](robosuite/demos/demo_usd_export.py)
- [robosuite/devices/__init__.py](robosuite/devices/__init__.py)
- [robosuite/devices/dualsense.py](robosuite/devices/dualsense.py)
- [robosuite/macros.py](robosuite/macros.py)

</details>



This page covers complex demonstration scripts that showcase advanced robosuite functionality including multi-device teleoperation, sensor simulation, data collection workflows, and advanced rendering pipelines. For basic environment interaction and controller testing, see [Basic Demos](#8.1).

## Teleoperation with Multiple Devices

The primary advanced demo is [`demo_device_control.py`](robosuite/demos/demo_device_control.py:1-308), which provides comprehensive teleoperation capabilities supporting multiple input devices and complex robot configurations.

### Supported Input Devices

```mermaid
graph TB
    subgraph "Device Interface Layer"
        Device["Device Base Class<br/>robosuite.devices.Device"]
    end
    
    subgraph "Input Device Implementations"
        KB["Keyboard<br/>robosuite.devices.Keyboard"]
        SM["SpaceMouse<br/>robosuite.devices.SpaceMouse"] 
        DS["DualSense<br/>robosuite.devices.DualSense"]
        MJGUI["MJGUI<br/>robosuite.devices.mjgui.MJGUI"]
    end
    
    subgraph "Device Control Flow"
        INPUT2ACTION["device.input2action()"]
        ACTION_DICT["Action Dictionary"]
        ROBOT_ACTION["robot.create_action_vector()"]
        ENV_STEP["env.step()"]
    end
    
    Device --> KB
    Device --> SM
    Device --> DS
    Device --> MJGUI
    
    KB --> INPUT2ACTION
    SM --> INPUT2ACTION
    DS --> INPUT2ACTION
    MJGUI --> INPUT2ACTION
    
    INPUT2ACTION --> ACTION_DICT
    ACTION_DICT --> ROBOT_ACTION
    ROBOT_ACTION --> ENV_STEP
```

The demo dynamically initializes devices based on the `--device` argument:

- **Keyboard**: 6-DOF control through key mappings [robosuite/demos/demo_device_control.py:206-213]()
- **SpaceMouse**: 3D mouse with 6-DOF input [robosuite/demos/demo_device_control.py:214-221]()
- **DualSense**: PlayStation controller with analog sticks and triggers [robosuite/demos/demo_device_control.py:222-230]()
- **MJGUI**: MuJoCo viewer drag-and-drop interface [robosuite/demos/demo_device_control.py:231-235]()

Sources: [robosuite/demos/demo_device_control.py:204-236](), [robosuite/devices/__init__.py:1-14]()

### Multi-Robot and Multi-Arm Control

The demo supports complex robot configurations including bimanual robots and multi-robot environments:

```mermaid
graph TD
    subgraph "Robot Configuration Detection"
        ENV_CHECK["TwoArm Environment Check"]
        CONFIG_SETUP["env_configuration Setup"]
    end
    
    subgraph "Active Robot Management"
        ACTIVE_ROBOT["device.active_robot"]
        ROBOT_SWITCH["D-Pad Up/Down<br/>Robot Switching"]
    end
    
    subgraph "Active Arm Management"  
        ACTIVE_ARM["device.active_arm_index"]
        ARM_SWITCH["D-Pad Left/Right<br/>Arm Switching"]
    end
    
    subgraph "Action Vector Creation"
        PREV_GRIPPER["all_prev_gripper_actions"]
        ACTION_VECTOR["robot.create_action_vector()"]
        ENV_ACTION["np.concatenate(env_action)"]
    end
    
    ENV_CHECK --> CONFIG_SETUP
    CONFIG_SETUP --> ACTIVE_ROBOT
    ACTIVE_ROBOT --> ROBOT_SWITCH
    ACTIVE_ROBOT --> ACTIVE_ARM
    ACTIVE_ARM --> ARM_SWITCH
    
    ACTIVE_ROBOT --> ACTION_VECTOR
    PREV_GRIPPER --> ACTION_VECTOR
    ACTION_VECTOR --> ENV_ACTION
```

The system maintains separate gripper states for each robot while only updating the active robot [robosuite/demos/demo_device_control.py:292-298]().

Sources: [robosuite/demos/demo_device_control.py:179-184](), [robosuite/demos/demo_device_control.py:265-298]()

### Controller Integration

Advanced controller support includes composite controllers and dynamic controller type detection:

```mermaid
graph LR
    subgraph "Controller Configuration"
        LOAD_CONFIG["load_composite_controller_config()"]
        CONTROLLER_ARG["--controller argument"]
    end
    
    subgraph "Controller Type Detection"
        WHOLEBODY_CHECK["isinstance(WholeBody)"]
        INPUT_TYPE["controller_input_type"]
    end
    
    subgraph "Action Mapping"
        DELTA_ACTION["input_ac_dict[arm+'_delta']"]
        ABS_ACTION["input_ac_dict[arm+'_abs']"]
    end
    
    CONTROLLER_ARG --> LOAD_CONFIG
    LOAD_CONFIG --> WHOLEBODY_CHECK
    WHOLEBODY_CHECK --> INPUT_TYPE
    INPUT_TYPE --> DELTA_ACTION
    INPUT_TYPE --> ABS_ACTION
```

The demo handles both delta and absolute control modes based on the controller's `input_type` [robosuite/demos/demo_device_control.py:280-290]().

Sources: [robosuite/demos/demo_device_control.py:166-177](), [robosuite/demos/demo_device_control.py:280-290]()

## Sensor Corruption and Realism

The [`demo_sensor_corruption.py`](robosuite/demos/demo_sensor_corruption.py:1-305) demonstrates advanced sensor simulation capabilities including corruption, delay, and realistic noise modeling.

### Observable Corruption Pipeline

```mermaid
graph TB
    subgraph "Sensor Observable Setup"
        IMG_OBS["agentview_image Observable"]
        PROPRIO_OBS["joint_pos Observable"]
        GT_OBS["joint_pos_ground_truth Observable"]
    end
    
    subgraph "Corruption Components"
        GAUSS_CORRUPT["create_gaussian_noise_corrupter()"]
        UNIFORM_DELAY["create_uniform_sampled_delayer()"]
        SAMPLING_RATE["sampling_rate"]
    end
    
    subgraph "Dynamic Corruption Control"
        CORRUPTION_MODE["corruption_mode toggle"]
        GRASP_TOGGLE["--toggle-corruption-on-grasp"]
        MODIFY_OBS["env.modify_observable()"]
    end
    
    IMG_OBS --> GAUSS_CORRUPT
    PROPRIO_OBS --> GAUSS_CORRUPT
    GAUSS_CORRUPT --> UNIFORM_DELAY
    UNIFORM_DELAY --> SAMPLING_RATE
    
    GRASP_TOGGLE --> CORRUPTION_MODE
    CORRUPTION_MODE --> MODIFY_OBS
    MODIFY_OBS --> IMG_OBS
    MODIFY_OBS --> PROPRIO_OBS
```

The demo creates corrupters and delayers for different sensor modalities [robosuite/demos/demo_sensor_corruption.py:132-146](), with dynamic toggling based on user input.

Sources: [robosuite/demos/demo_sensor_corruption.py:119-201]()

### Real-time Corruption Metrics

The system tracks corruption and delay in real-time by comparing corrupted observations with ground truth:

| Metric | Calculation | Purpose |
|--------|-------------|---------|
| Observed Value | `obs[proprio_obs_name]` | Current corrupted sensor reading |
| Ground Truth | `obs[proprio_ground_truth_obs_name]` | Delayed but uncorrupted reference |
| Corruption | `observed - ground_truth` | Magnitude of added noise |
| Delay | `calculate_proprio_delay()` | Current delay in seconds |

The corruption metrics are printed each timestep [robosuite/demos/demo_sensor_corruption.py:292-298]().

Sources: [robosuite/demos/demo_sensor_corruption.py:160-201](), [robosuite/demos/demo_sensor_corruption.py:292-298]()

## USD Export for Photorealistic Rendering

The [`demo_usd_export.py`](robosuite/demos/demo_usd_export.py:1-231) demonstrates the USD (Universal Scene Description) export pipeline for external rendering in tools like NVIDIA Omniverse and Blender.

### USD Export Pipeline

```mermaid
graph TD
    subgraph "MuJoCo Data Extraction"
        MODEL["env.sim.model._model"]
        DATA["env.sim.data._data"]
        SCENE_OPT["mujoco.MjvOption()"]
    end
    
    subgraph "USD Exporter Setup"
        USD_EXP["exporter.USDExporter()"]
        CAMERA_CONFIG["camera_names=['frontview']"]
        OUTPUT_DIR["output_directory_name"]
    end
    
    subgraph "Trajectory Recording"
        TELEOP_LOOP["Teleoperation Loop"]
        UPDATE_SCENE["exp.update_scene(data)"]
        FRAME_ACCUMULATION["Frame Accumulation"]
    end
    
    subgraph "Scene Finalization"
        ADD_LIGHT["exp.add_light()"]
        SAVE_SCENE["exp.save_scene(filetype='usd')"]
        USD_OUTPUT["Exported USD File"]
    end
    
    MODEL --> USD_EXP
    DATA --> USD_EXP
    CAMERA_CONFIG --> USD_EXP
    OUTPUT_DIR --> USD_EXP
    
    USD_EXP --> TELEOP_LOOP
    TELEOP_LOOP --> UPDATE_SCENE
    UPDATE_SCENE --> FRAME_ACCUMULATION
    
    FRAME_ACCUMULATION --> ADD_LIGHT
    ADD_LIGHT --> SAVE_SCENE
    SAVE_SCENE --> USD_OUTPUT
```

The exporter captures each simulation frame during teleoperation [robosuite/demos/demo_usd_export.py:220-223]() and builds a complete trajectory for external rendering.

Sources: [robosuite/demos/demo_usd_export.py:126-132](), [robosuite/demos/demo_usd_export.py:220-227]()

### USD Integration with Teleoperation

The demo combines USD export with real-time teleoperation, allowing users to create high-quality rendering datasets:

```mermaid
graph LR
    subgraph "Input Processing"
        DEVICE_INPUT["Device Input"]
        ACTION_DICT["Action Dictionary"]
    end
    
    subgraph "Simulation Step"
        ENV_STEP["env.step()"]
        RENDER["env.render()"]
    end
    
    subgraph "USD Recording"
        SCENE_UPDATE["exp.update_scene()"]
        FRAME_CAPTURE["Frame Capture"]
    end
    
    DEVICE_INPUT --> ACTION_DICT
    ACTION_DICT --> ENV_STEP
    ENV_STEP --> RENDER
    RENDER --> SCENE_UPDATE
    SCENE_UPDATE --> FRAME_CAPTURE
```

This enables creation of demonstration datasets with both simulation data and high-quality rendering assets.

Sources: [robosuite/demos/demo_usd_export.py:188-223]()

## Advanced Environment Configuration

The teleoperation demo supports sophisticated environment configurations for research scenarios:

### Multi-Robot Environment Setup

The demo handles various robot configurations through command-line arguments:

| Configuration | Description | Example |
|--------------|-------------|---------|
| Single Robot | Standard single-arm manipulation | `--robots Panda` |
| Bimanual Robot | Single robot with two arms | `--robots Tiago --config bimanual` |
| Multi-Robot Parallel | Two robots facing same direction | `--robots Sawyer Sawyer --config parallel` |
| Multi-Robot Opposed | Two robots facing each other | `--robots Panda Sawyer --config opposed` |

Environment validation ensures configuration compatibility [robosuite/demos/demo_device_control.py:179-184]().

Sources: [robosuite/demos/demo_device_control.py:102-184]()

### Real-time Control Parameters

Advanced control parameters enable fine-tuning of teleoperation behavior:

- **Sensitivity Scaling**: `--pos-sensitivity` and `--rot-sensitivity` for input scaling [robosuite/demos/demo_device_control.py:141-151]()
- **Frame Rate Control**: `--max_fr` for real-time simulation pacing [robosuite/demos/demo_device_control.py:153-157]()
- **Device-Specific Options**: `--reverse_xy` for DualSense coordinate mapping [robosuite/demos/demo_device_control.py:159-163]()

The frame rate limiter ensures real-time operation [robosuite/demos/demo_device_control.py:303-307]().

Sources: [robosuite/demos/demo_device_control.py:141-163](), [robosuite/demos/demo_device_control.py:303-307]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yaml](.github/workflows/pre-commit.yaml)
- [.github/workflows/run-tests.yaml](.github/workflows/run-tests.yaml)
- [requirements-extra.txt](requirements-extra.txt)
- [robosuite/demos/demo_gym_functionality.py](robosuite/demos/demo_gym_functionality.py)
- [robosuite/scripts/print_robosuite_info.py](robosuite/scripts/print_robosuite_info.py)
- [robosuite/wrappers/gym_wrapper.py](robosuite/wrappers/gym_wrapper.py)

</details>



This document covers the development workflow, testing infrastructure, and deployment processes for the robosuite framework. It provides guidance for contributors and maintainers working on the codebase, including continuous integration, package management, and integration with external frameworks.

For information about testing infrastructure and CI/CD pipelines, see [Testing and CI](#9.1). For details about package structure and distribution, see [Package Deployment](#9.2).

## Development Workflow Overview

The robosuite development process follows standard open-source practices with automated testing, code quality checks, and integration validation. The framework is designed to be extensible and integrates with multiple external libraries and frameworks.

### CI/CD Pipeline Architecture

```mermaid
graph TD
    subgraph "Trigger Events"
        PUSH["Push to main/master"]
        PR["Pull Request"]
    end
    
    subgraph "GitHub Actions Workflows"
        PRECOMMIT[".github/workflows/pre-commit.yaml"]
        TESTS[".github/workflows/run-tests.yaml"]
    end
    
    subgraph "Test Environment Setup"
        UBUNTU["Ubuntu Latest"]
        PYTHON["Python 3.10"]
        MESA["Mesa OpenGL Dependencies"]
        OSMESA["OSMesa Headless Rendering"]
    end
    
    subgraph "Quality Checks"
        FLAKE8["flake8 Linting"]
        PRECOMMIT_HOOKS["pre-commit Hooks"]
    end
    
    subgraph "Testing Phase"
        PYTEST["pytest Test Suite"]
        MUJOCO_GL["MUJOCO_GL=osmesa"]
        PYOPENGL["PYOPENGL_PLATFORM=osmesa"]
    end
    
    subgraph "Package Installation"
        PIP_INSTALL["pip install -e ."]
        REQ_BASE["requirements.txt"]
        REQ_EXTRA["requirements-extra.txt"]
        MINK_INSTALL["pip install mink"]
    end
    
    PUSH --> PRECOMMIT
    PUSH --> TESTS
    PR --> PRECOMMIT
    PR --> TESTS
    
    TESTS --> UBUNTU
    UBUNTU --> PYTHON
    PYTHON --> MESA
    MESA --> OSMESA
    
    OSMESA --> PIP_INSTALL
    PIP_INSTALL --> REQ_BASE
    REQ_BASE --> REQ_EXTRA
    REQ_EXTRA --> MINK_INSTALL
    
    MINK_INSTALL --> FLAKE8
    PRECOMMIT --> PRECOMMIT_HOOKS
    
    FLAKE8 --> PYTEST
    PYTEST --> MUJOCO_GL
    MUJOCO_GL --> PYOPENGL
```

Sources: [.github/workflows/run-tests.yaml:1-62](), [.github/workflows/pre-commit.yaml:1-14]()

### Package Dependencies and Integration

The robosuite framework maintains a modular dependency structure with core requirements and optional integrations:

```mermaid
graph TB
    subgraph "Core Dependencies"
        NUMPY["numpy"]
        MUJOCO["mujoco"]
        LXML["lxml"]
    end
    
    subgraph "Optional Dependencies (requirements-extra.txt)"
        GYM["gymnasium<br/>OpenAI Gym Integration"]
        HIDAPI["hidapi<br/>macOS Device Support"]
        H5PY["h5py<br/>Demonstration Storage"]
        MINK["mink<br/>IK Solving"]
        MODELS["robosuite-models==1.0.0<br/>Additional Robot Models"]
        USD["usd-core<br/>USD Export/Rendering"]
    end
    
    subgraph "Integration Wrappers"
        GYM_WRAPPER["GymWrapper<br/>robosuite/wrappers/gym_wrapper.py"]
        DATA_WRAPPER["DataCollectionWrapper"]
        VIZ_WRAPPER["VisualizationWrapper"]
    end
    
    subgraph "External Framework Support"
        GYMNASIUM["Gymnasium/OpenAI Gym"]
        ISAAC["NVIDIA Isaac Sim"]
        ROBOMIMIC["robomimic"]
        BASELINES["OpenAI Baselines"]
    end
    
    GYM --> GYM_WRAPPER
    H5PY --> DATA_WRAPPER
    USD --> VIZ_WRAPPER
    MINK --> GYM_WRAPPER
    
    GYM_WRAPPER --> GYMNASIUM
    GYM_WRAPPER --> BASELINES
    USD --> ISAAC
    H5PY --> ROBOMIMIC
```

Sources: [requirements-extra.txt:1-18](), [robosuite/wrappers/gym_wrapper.py:9-22]()

## Integration Framework Architecture

The robosuite framework provides multiple integration points for external libraries and frameworks:

### Gymnasium/OpenAI Gym Integration

The `GymWrapper` class provides seamless integration with OpenAI Gym and Gymnasium APIs:

| Component | Description | Location |
|-----------|-------------|----------|
| `GymWrapper` | Main wrapper class implementing gym.Env interface | [robosuite/wrappers/gym_wrapper.py:26-185]() |
| `spaces.Box` | Action and observation space definitions | [robosuite/wrappers/gym_wrapper.py:82-100]() |
| `_flatten_obs()` | Observation flattening for gym compatibility | [robosuite/wrappers/gym_wrapper.py:102-119]() |
| `reset()` | Gym-compatible reset with seed support | [robosuite/wrappers/gym_wrapper.py:127-143]() |
| `step()` | Gym-compatible step returning 5-tuple | [robosuite/wrappers/gym_wrapper.py:145-163]() |

```mermaid
graph LR
    subgraph "Robosuite Environment"
        ENV["MujocoEnv/ManipulationEnv"]
        OBS_DICT["OrderedDict Observations"]
        ACTION_SPEC["action_spec (low, high)"]
    end
    
    subgraph "GymWrapper Translation Layer"
        WRAPPER["GymWrapper"]
        FLATTEN["_flatten_obs()"]
        FILTER["_filter_obs()"]
        SPACES["gym.spaces.Box"]
    end
    
    subgraph "Gym/Gymnasium Interface"
        GYM_ENV["gym.Env"]
        RESET["reset(seed, options)"]
        STEP["step(action)"]
        OBS_SPACE["observation_space"]
        ACTION_SPACE["action_space"]
    end
    
    ENV --> WRAPPER
    OBS_DICT --> FLATTEN
    OBS_DICT --> FILTER
    ACTION_SPEC --> SPACES
    
    WRAPPER --> GYM_ENV
    FLATTEN --> RESET
    FILTER --> RESET
    SPACES --> ACTION_SPACE
    RESET --> STEP
```

Sources: [robosuite/wrappers/gym_wrapper.py:26-185](), [robosuite/demos/demo_gym_functionality.py:31-62]()

## Developer Tools and Utilities

The framework includes several developer utilities for inspection and debugging:

### System Information Script

The `print_robosuite_info.py` script provides comprehensive system information:

```mermaid
graph TD
    subgraph "Registry Sources"
        REGISTERED_ENVS["REGISTERED_ENVS<br/>environments/base.py"]
        REGISTERED_ROBOTS["REGISTERED_ROBOTS<br/>models/robots/robot_model.py"]
        ROBOT_CLASS_MAPPING["ROBOT_CLASS_MAPPING<br/>robots/__init__.py"]
        BASE_MAPPING["BASE_MAPPING<br/>models/bases/__init__.py"]
    end
    
    subgraph "Information Extraction"
        GET_ROBOT_INFO["get_robot_info_dict()"]
        ROBOT_INSTANTIATION["Robot Model Instantiation"]
        BASE_TYPE["get_base_type()"]
    end
    
    subgraph "Output Formatting"
        ENV_LIST["Environment List Display"]
        ROBOT_INFO["Robot Information Display"]
        BOLD_GREEN["bold_green_text() Formatting"]
    end
    
    REGISTERED_ENVS --> ENV_LIST
    REGISTERED_ROBOTS --> GET_ROBOT_INFO
    ROBOT_CLASS_MAPPING --> BASE_TYPE
    BASE_MAPPING --> ROBOT_INSTANTIATION
    
    GET_ROBOT_INFO --> ROBOT_INFO
    BASE_TYPE --> ROBOT_INFO
    BOLD_GREEN --> ENV_LIST
    BOLD_GREEN --> ROBOT_INFO
```

Sources: [robosuite/scripts/print_robosuite_info.py:1-53]()

### Test Environment Configuration

The testing infrastructure uses specific environment variables for headless operation:

| Variable | Value | Purpose |
|----------|-------|---------|
| `PYOPENGL_PLATFORM` | `"osmesa"` | Use OSMesa for OpenGL rendering |
| `MUJOCO_GL` | `"osmesa"` | Configure MuJoCo for headless rendering |
| `NUMBA_DISABLE_JIT` | `1` | Disable Numba JIT compilation for testing |

Sources: [.github/workflows/run-tests.yaml:58-60]()

### Development Dependencies

The CI pipeline installs specific system and Python dependencies:

```mermaid
graph TD
    subgraph "System Dependencies"
        MESA_SEARCH["apt-cache search mesa"]
        APT_UPDATE["apt update"]
        MESA_PACKAGES["libglx-mesa0<br/>libgl1-mesa-dev<br/>libosmesa6-dev<br/>python3-opengl<br/>mesa-utils"]
    end
    
    subgraph "Python Dependencies"
        PIP_UPGRADE["pip install --upgrade pip"]
        FLAKE8["pip install flake8"]
        PYTEST["pip install pytest"]
        ROBOSUITE["pip install -e ."]
    end
    
    subgraph "Optional Dependencies"
        REQ_TXT["requirements.txt"]
        REQ_EXTRA["requirements-extra.txt"]
        MINK_FORCE["pip install mink"]
        MODELS_UNINSTALL["pip uninstall robosuite-models"]
    end
    
    MESA_SEARCH --> APT_UPDATE
    APT_UPDATE --> MESA_PACKAGES
    MESA_PACKAGES --> PIP_UPGRADE
    
    PIP_UPGRADE --> FLAKE8
    FLAKE8 --> PYTEST
    PYTEST --> ROBOSUITE
    
    ROBOSUITE --> REQ_TXT
    REQ_TXT --> MINK_FORCE
    REQ_EXTRA --> MODELS_UNINSTALL
```

Sources: [.github/workflows/run-tests.yaml:23-44]()

The development and deployment infrastructure ensures code quality, compatibility across environments, and seamless integration with external frameworks. The modular dependency structure allows users to install only required components while supporting advanced features through optional dependencies.

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yaml](.github/workflows/pre-commit.yaml)
- [.github/workflows/run-tests.yaml](.github/workflows/run-tests.yaml)
- [requirements-extra.txt](requirements-extra.txt)
- [robosuite/demos/demo_gym_functionality.py](robosuite/demos/demo_gym_functionality.py)
- [robosuite/scripts/print_robosuite_info.py](robosuite/scripts/print_robosuite_info.py)
- [robosuite/wrappers/gym_wrapper.py](robosuite/wrappers/gym_wrapper.py)

</details>



This document provides a comprehensive overview of the testing framework and continuous integration (CI) pipeline used in robosuite. It covers how tests are configured, executed, and automated through GitHub Actions, as well as how to troubleshoot common testing issues.

## 1. CI Pipeline Architecture

Robosuite uses GitHub Actions for continuous integration, which automatically runs tests for every push to the main branch and for all pull requests. This ensures code quality and prevents regressions.

```mermaid
flowchart TD
    A["GitHub Push/PR"]
    B["GitHub Actions Workflow"]
    C["Setup Environment"]
    D["Install Dependencies"]
    E["Install Robosuite"]
    F["Lint Code"]
    G["Run Tests"]
    H["Success/Failure Feedback"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

The CI workflow runs on Ubuntu and follows these steps:
1. Checkout the repository code
2. Set up Python 3.10
3. Install system dependencies (Mesa, OpenGL)
4. Install Python dependencies (flake8, pytest)
5. Install robosuite and its requirements
6. Run linting checks using flake8
7. Execute tests using pytest with headless rendering

Sources: [.github/workflows/run-tests.yaml]()

## 2. Test Environment Configuration

Tests in robosuite are configured to run in a headless environment, which is critical for CI systems without a display. This is achieved through environment variables that configure MuJoCo to use software rendering.

```mermaid
flowchart TD
    A["Test Environment"]
    B["Software Rendering\n(OSMesa)"]
    C["MuJoCo Configuration"]
    D["Pytest"]
    E["Headless Test Execution"]

    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> E
```

Key environment variables set for testing:
- `PYOPENGL_PLATFORM="osmesa"` - Uses OSMesa for software rendering
- `MUJOCO_GL="osmesa"` - Configures MuJoCo to use OSMesa
- `NUMBA_DISABLE_JIT=1` - Disables Numba JIT compilation for more stable testing

Sources: [.github/workflows/run-tests.yaml:56-61]()

## 3. Testing Framework

Robosuite uses pytest as its primary testing framework. Tests are located in the `tests/` directory and follow standard pytest conventions.

### 3.1 Test Categories

Tests in robosuite can be categorized into:

| Test Category | Description | Example Test Files |
|---------------|-------------|-------------------|
| Unit Tests | Tests for individual components | Tests for controllers, models |
| Integration Tests | Tests for component interactions | Tests for robot-environment interaction |
| Functional Tests | Tests for complete features | Tests for demos, wrappers |
| Compatibility Tests | Tests for external integrations | Tests for gym compatibility |

### 3.2 Key Testing Components

The `GymWrapper` class is a critical component that requires thorough testing as it facilitates compatibility with OpenAI Gym/Gymnasium APIs, which are widely used by researchers.

```mermaid
classDiagram
    class "Wrapper" {
        +__init__(env)
        +reset()
        +step(action)
    }
    
    class "GymWrapper" {
        +__init__(env, keys, flatten_obs)
        +reset(seed, options)
        +step(action)
        +close()
        -_flatten_obs(obs_dict)
        -_filter_obs(obs_dict)
    }
    
    class "gym.Env" {
        +reset()
        +step()
        +render()
        +close()
    }
    
    "Wrapper" <|-- "GymWrapper"
    "gym.Env" <|-- "GymWrapper"
```

The `GymWrapper` provides:
- Flattened observation spaces compatible with RL libraries
- Properly structured reset and step methods following Gym/Gymnasium conventions
- Seed setting for reproducibility

Sources: [robosuite/wrappers/gym_wrapper.py](), [robosuite/demos/demo_gym_functionality.py]()

## 4. Pre-commit Hooks

Robosuite uses pre-commit hooks for local code quality checks before submission. These same checks are run in CI to ensure consistent code style and quality.

```mermaid
flowchart LR
    A["Developer Commits Code"]
    B["Pre-commit Hooks\nRun Locally"]
    C["Code Pushed to GitHub"]
    D["GitHub Actions\nRuns Pre-commit"]
    
    A --> B
    B --> C
    C --> D
```

Pre-commit hooks are also enforced through a dedicated GitHub Action that runs on pull requests and pushes to the master branch.

Sources: [.github/workflows/pre-commit.yaml]()

## 5. Adding New Tests

When adding new functionality to robosuite, corresponding tests should be added. Here are guidelines for adding new tests:

1. **Test Location**: Add tests to the appropriate subdirectory in `tests/`
2. **Test Naming**: Name test files with `test_` prefix
3. **Test Dependencies**: Install required test dependencies in CI by adding them to `requirements.txt` or `requirements-extra.txt`
4. **Testing Framework**: Write tests using pytest conventions

When adding new robots, environments, or controllers, use the `print_robosuite_info.py` script to verify they are correctly registered and available:

```bash
python -m robosuite.scripts.print_robosuite_info
```

Sources: [robosuite/scripts/print_robosuite_info.py]()

## 6. Testing Dependencies

Robosuite has several dependencies required for testing that are specified in requirements files:

```mermaid
flowchart TD
    A["requirements.txt"]
    B["requirements-extra.txt"]
    C["gymnasium"]
    D["h5py"]
    E["mink"]
    F["robosuite-models"]
    G["usd-core"]
    
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
```

Key testing dependencies include:
- `gymnasium/gym`: Required for testing the `GymWrapper`
- `h5py`: Required for demonstration utilities
- `mink`: Required for inverse kinematics
- `robosuite-models`: Additional robot models
- `usd-core`: Required for USD export and rendering tests

Sources: [requirements-extra.txt]()

## 7. Troubleshooting Common Issues

### 7.1 Display-related Issues

Tests requiring rendering may fail in headless environments. Solutions include:

- Ensure the proper environment variables are set:
  ```bash
  export PYOPENGL_PLATFORM="osmesa"
  export MUJOCO_GL="osmesa"
  ```
- Install required system packages:
  ```bash
  sudo apt install -y libglx-mesa0 libgl1-mesa-dev libosmesa6-dev python3-opengl mesa-utils
  ```

### 7.2 CI Failures

If tests pass locally but fail in CI:

1. Check if tests depend on specific hardware resources not available in CI
2. Verify that all dependencies are correctly specified in requirements files
3. Ensure tests are deterministic and don't rely on specific random seeds
4. Add appropriate CI-specific configurations using environment variables

Sources: [.github/workflows/run-tests.yaml:24-29]()

## 8. Future Improvements

Potential improvements to the testing and CI system include:

1. Expanding test coverage to include more components
2. Adding performance benchmarks
3. Implementing parallel test execution to reduce CI time
4. Adding cross-platform testing (Windows, macOS)
5. Integrating code coverage reporting

---

# Page: Package Deployment

# Package Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update-pypi.yaml](.github/workflows/update-pypi.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [docs/changelog.md](docs/changelog.md)
- [requirements.txt](requirements.txt)
- [robosuite/__init__.py](robosuite/__init__.py)
- [robosuite/renderers/context/egl_context.py](robosuite/renderers/context/egl_context.py)
- [setup.py](setup.py)

</details>



This document outlines the process for deploying the robosuite package to Python Package Index (PyPI) to make it available for installation via pip. It covers how the package is structured, versioned, and the automated deployment workflow. For information about installation procedures for users, see [Installation](#1.1).

## Package Structure

robosuite is packaged as a Python library and distributed through PyPI. Understanding the package structure is critical for maintaining and deploying new versions.

### Core Package Files

| File | Purpose |
|------|---------|
| `setup.py` | Defines package metadata, dependencies, and installation requirements |
| `requirements.txt` | Lists core dependencies (redirects to setup.py) |
| `requirements-extra.txt` | Lists optional dependencies for extended functionality |
| `MANIFEST.in` | Specifies additional files to include in the distribution |
| `robosuite/__init__.py` | Contains version number and imports for package namespace |

The package configuration in `setup.py` defines the base dependencies needed for robosuite to function:

```python
install_requires=[
    "numpy>=1.13.3",
    "numba>=0.49.1",
    "scipy>=1.2.3",
    "mujoco>=3.2.3",
    "mink>=0.0.5",
    "Pillow",
    "opencv-python",
    "pynput",
    "termcolor",
    "pytest",
    "tqdm",
]
```

Optional dependencies are specified in `requirements-extra.txt` for users who need additional functionality:

```
# required for GymWrapper
gymnasium

# macOS only
hidapi

# required for demonstration utils
h5py

# for mujoco ik
mink

# for extra robosuite_models
robosuite-models==1.0.0

# for USD export and rendering
usd-core
```

Sources: [setup.py:14-40](), [requirements.txt:1-2](), [requirements-extra.txt:1-18](), [MANIFEST.in:1-5]()

### Package Contents

The `MANIFEST.in` file ensures that non-Python files essential for the package functionality are included in the distribution:

```
recursive-include robosuite/controllers/config/ *
recursive-include robosuite/demos *
recursive-include robosuite/models/assets/ *
recursive-include robosuite/scripts *
```

This ensures that configuration files, demonstration scripts, 3D model assets, and utility scripts are packaged alongside the Python code.

Sources: [MANIFEST.in:1-5]()

## Version Management

### Version Tracking

robosuite uses semantic versioning (MAJOR.MINOR.PATCH) to track versions. The current version is defined in `robosuite/__init__.py`:

```python
__version__ = "1.5.1"
```

This version string is used by setup.py during package building:

```python
version="1.5.1",
```

When preparing a new release, developers must update this version number in both files to ensure consistency.

Sources: [robosuite/__init__.py:44](), [setup.py:37]()

### Changelog Management

Changes between versions are documented in `docs/changelog.md`. This file contains release notes organized by version, with sections for new features, bug fixes, and other changes.

For example, for version 1.5.1:

```markdown
## Version 1.5.1

- **Bug Fixes**:  
  - Fixed segmentation demo, part controller demo, demo renderer, joint and actuator issues...

- **Documentation Updates**:
  - Updated `basicusage.md`, overview page, demo docs, teleop usage info...

- **Features/Enhancements**:
  - Added GymWrapper support for both `gym` and `gymnasium` with `dict_obs`...
```

Sources: [docs/changelog.md:1-22]()

## Deployment Workflow

robosuite uses GitHub Actions to automate the package deployment process to PyPI.

### Deployment Flow Diagram

```mermaid
flowchart TD
    A["Code Changes in Repository"] --> B["Version Update in __init__.py"]
    B --> C["Update Changelog"]
    C --> D["Create GitHub Release"]
    D --> E["Trigger GitHub Action"]
    E --> F["Build Distribution Package"]
    F --> G["Publish to PyPI"]
    G --> H["Available for pip install"]
    
    style A stroke-width:2px
    style H stroke-width:2px
```

Sources: [.github/workflows/update-pypi.yaml:1-64](), [robosuite/__init__.py:44](), [docs/changelog.md:1-22]()

### GitHub Actions Workflow

The deployment process is automated using a GitHub Actions workflow defined in `.github/workflows/update-pypi.yaml`. This workflow is triggered either manually or when a new release is published on GitHub.

```mermaid
flowchart TD
    A["Trigger: - Manual workflow_dispatch\n- New GitHub release\n- Push to 'pypi-action' branch"] --> B["Job: build"]
    B --> B1["Checkout code"]
    B1 --> B2["Set up Python"]
    B2 --> B3["Install build dependencies"]
    B3 --> B4["Build distribution package"]
    B4 --> B5["Store artifacts"]
    
    B5 --> C["Job: publish-to-pypi"]
    C --> C1["Download distribution artifacts"]
    C1 --> C2["Authenticate with PyPI"]
    C2 --> C3["Upload package to PyPI"]
    
    style A stroke-width:2px
    style C3 stroke-width:2px
```

The workflow consists of two main jobs:
1. **build**: Prepares the distribution packages (both wheel and source distribution)
2. **publish-to-pypi**: Uploads the built packages to PyPI

PyPI authentication is handled using GitHub's trusted publishing mechanism, which allows secure deployment without storing PyPI credentials in the repository.

Sources: [.github/workflows/update-pypi.yaml:1-64]()

## Testing Before Deployment

Before a new version is deployed, it's critical to ensure the package functions correctly.

### Continuous Integration

robosuite uses GitHub Actions for continuous integration testing, defined in `.github/workflows/run-tests.yaml`. This workflow runs on every push to the main branch and on pull requests.

The testing workflow:
1. Sets up a Python environment
2. Installs necessary system dependencies (including Mesa for rendering)
3. Installs robosuite and its dependencies
4. Runs linting with flake8
5. Executes the test suite with pytest

```mermaid
flowchart TD
    A["Push to main/master branch or PR"] --> B["Setup Python Environment"]
    B --> C["Install System Dependencies"]
    C --> D["Install robosuite"]
    D --> E["Lint with flake8"]
    E --> F["Run pytest"]
    F --> G{Tests Pass?}
    G -->|Yes| H["Ready for Deployment"]
    G -->|No| I["Fix Issues"]
    I --> A
    
    style A stroke-width:2px
    style H stroke-width:2px
```

For headless environments (like CI runners), tests use OSMesa for rendering:
```bash
export PYOPENGL_PLATFORM="osmesa"
export MUJOCO_GL="osmesa"
```

Sources: [.github/workflows/run-tests.yaml:1-62]()

## Package Installation Options

Once deployed to PyPI, robosuite can be installed in several ways.

### Standard Installation

Users can install the latest stable version directly from PyPI:

```bash
pip install robosuite
```

This installs the core package and its required dependencies defined in `setup.py`.

### Development Installation

For developers or users who want to modify the code, robosuite can be installed in development mode:

```bash
git clone https://github.com/ARISE-Initiative/robosuite.git
cd robosuite
pip install -e .
```

The `-e` flag ensures that changes to the source code are immediately reflected without reinstallation.

### Extended Functionality

For users who need additional features like human demonstration collection or USD rendering, the extra dependencies can be installed:

```bash
pip install -e ".[extras]"
# or
pip install -r requirements-extra.txt
```

The GymWrapper functionality specifically provides integration with OpenAI Gym/Gymnasium interfaces:

```python
from robosuite.wrappers import GymWrapper
env = GymWrapper(suite.make("Lift", robots="Sawyer"))
```

Sources: [setup.py:14-40](), [requirements-extra.txt:1-18](), [robosuite/wrappers/gym_wrapper.py:1-185](), [robosuite/demos/demo_gym_functionality.py:1-62]()

## Contribution to Package Deployment

Contributors who want to help with package maintenance and deployment should follow these guidelines:

1. **Version Updates**: When making significant changes, update the version in `robosuite/__init__.py` following semantic versioning principles
2. **Changelog Updates**: Document changes in `docs/changelog.md`
3. **Testing**: Ensure all tests pass before creating a pull request
4. **Pre-commit Hooks**: Use the provided pre-commit hooks for code formatting

For more detailed contribution guidelines, refer to the project's [CONTRIBUTING.md](https://github.com/ARISE-Initiative/robosuite/blob/master/CONTRIBUTING.md) file.

Sources: [CONTRIBUTING.md:1-48](), [.github/workflows/pre-commit.yaml:1-14]()

## Package Deployment Architecture

The following diagram illustrates how the various files in the robosuite repository work together to define and deploy the package:

```mermaid
graph TD
    A["setup.py"] -->|"Defines package\nmetadata"| B["Package Distribution"]
    C["requirements.txt"] -->|"Core\ndependencies"| A
    D["requirements-extra.txt"] -->|"Optional\ndependencies"| E["Extended Installation"]
    F["MANIFEST.in"] -->|"Includes\nnon-Python files"| B
    G["robosuite/__init__.py"] -->|"Defines\nversion"| A
    H["docs/changelog.md"] -->|"Documents\nchanges"| I["GitHub Release"]
    I -->|"Triggers"| J["GitHub Actions Workflow"]
    J -->|"Builds and\ndeploys"| K["PyPI Repository"]
    K -->|"Available via"| L["pip install robosuite"]
    
    M["Tests"] -->|"Verify\nfunctionality"| J
    
    style A stroke-width:2px
    style G stroke-width:2px
    style K stroke-width:2px
    style L stroke-width:2px
```

Sources: [setup.py:14-40](), [robosuite/__init__.py:44](), [.github/workflows/update-pypi.yaml:1-64](), [MANIFEST.in:1-5](), [docs/changelog.md:1-22](), [requirements.txt:1-2](), [requirements-extra.txt:1-18]()