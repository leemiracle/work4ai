<!-- source: DeepWiki mcp.deepwiki.com · repo ARISE-Initiative/robosuite · page 5 Teleoperation and Devices · fetched 2026-11-13 -->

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

