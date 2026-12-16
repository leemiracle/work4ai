<!-- source: DeepWiki mcp.deepwiki.com · repo ARISE-Initiative/robosuite · page 8 Demos and Examples · fetched 2026-11-13 -->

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

