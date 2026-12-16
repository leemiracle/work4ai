<!-- source: DeepWiki mcp.deepwiki.com · repo jimmyyhwu/tidybot2 · page 4 Software Components · fetched 2026-11-13 -->

# Software Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [constants.py](constants.py)

</details>



This document provides a technical overview of the TidyBot2 software architecture and its primary components. The focus is on the software modules that control the robot, handle communication between components, and enable both teleoperation and policy-based control. For hardware-specific details, see [Hardware Components](#3), and for information about the learning pipeline, see [Policy Learning](#6).

## Software Architecture Overview

TidyBot2's software is designed with a clear separation between real-time control processes and higher-level functions. This architecture enables reliable robot control while allowing flexibility for teleoperation, data collection, and learned policy execution.

### System Architecture Diagram

```mermaid
graph TD
    subgraph "Software Architecture"
        subgraph "Controller Layer"
            BaseController["Vehicle Controller"]
            ArmController["Joint Compliant Controller"]
        end
        
        subgraph "RPC Layer"
            BaseServer["BaseServer"]
            ArmServer["ArmServer"]
        end
        
        subgraph "Interface Layer"
            TeleopPolicy["TeleopPolicy"]
            RemotePolicy["RemotePolicy"]
        end
        
        subgraph "Observation Layer"
            Cameras["LogitechCamera + KinovaCamera"]
            StateTracking["State Tracking"]
        end
        
        BaseServer --> BaseController
        ArmServer --> ArmController
        
        TeleopPolicy --> BaseServer
        TeleopPolicy --> ArmServer
        RemotePolicy --> BaseServer
        RemotePolicy --> ArmServer
        
        Cameras --> TeleopPolicy
        Cameras --> RemotePolicy
        StateTracking --> TeleopPolicy
        StateTracking --> RemotePolicy
    end
```

Sources: [README.md:4-87]()

### Component Communication Flow

```mermaid
flowchart LR
    subgraph "GPU Laptop"
        PolicyServer["Policy Server"]
    end
    
    subgraph "Control Machine"
        TeleopPolicy["TeleopPolicy"]
        RemotePolicy["RemotePolicy"]
        
        subgraph "RPC Layer"
            BaseManager["BaseManager"]
            ArmManager["ArmManager"]
        end
        
        subgraph "Real-time Processes"
            Base["Base Class"]
            Arm["Arm Class"]
            Vehicle["Vehicle Controller"]
            JointController["Joint Compliant Controller"]
        end
    end
    
    TeleopPolicy --> BaseManager
    TeleopPolicy --> ArmManager
    RemotePolicy --> BaseManager
    RemotePolicy --> ArmManager
    
    PolicyServer <--ZMQ--> RemotePolicy
    
    BaseManager --> Base
    ArmManager --> Arm
    
    Base --> Vehicle
    Arm --> JointController
```

Sources: [README.md:60-71](), [README.md:415-532]()

## Core Software Components

### Base Controller

The base controller manages the holonomic mobile base with four independently steerable and drivable casters. It provides both position and velocity control, with trajectory generation for smooth motion.

#### Base Controller Components

```mermaid
graph TD
    BaseServer["BaseServer"]
    BaseManager["BaseManager (RPC)"]
    Base["Base Class"]
    Vehicle["Vehicle Controller"]
    Motors["TalonFX Motors"]
    
    BaseServer --> BaseManager
    BaseManager --> Base
    Base --> Vehicle
    Vehicle --> Motors
    
    subgraph "Vehicle Internals"
        ComputeControl["compute_control()"]
        UpdateState["update_state()"]
        TrajectoryGeneration["set_target_position()/set_target_velocity()"]
    end
    
    Vehicle --> ComputeControl
    Vehicle --> UpdateState
    Vehicle --> TrajectoryGeneration
```

Sources: [README.md:577-626]()

The base controller provides:

- Position control in global frame: sending target positions $(x, y, \theta)$
- Velocity control in both local and global frames: sending target velocities $(\dot{x}, \dot{y}, \dot{\theta})$
- Real-time control loop with state tracking and odometry
- RPC interface for high-level control

### Arm Controller

The arm controller manages the robotic arm with joint-level compliance and online trajectory generation. It supports both position and torque control modes.

#### Arm Controller Components

```mermaid
graph TD
    ArmServer["ArmServer"]
    ArmManager["ArmManager (RPC)"]
    Arm["Arm Class"]
    JointController["JointCompliantController"]
    IKSolver["Inverse Kinematics Solver"]
    KinovaArm["TorqueControlledArm"]
    
    ArmServer --> ArmManager
    ArmManager --> Arm
    Arm --> JointController
    Arm --> IKSolver
    JointController --> KinovaArm
    
    subgraph "Controller Internals"
        ControlCallback["control_callback()"]
        CommandQueue["command_queue"]
        TrajectoryGeneration["Online Trajectory Gen"]
    end
    
    JointController --> ControlCallback
    JointController --> CommandQueue
    JointController --> TrajectoryGeneration
```

Sources: [README.md:736-847]()

The arm controller provides:

- Position control through inverse kinematics
- Joint-level compliance for safety and interactive use
- Trajectory generation for smooth motion
- Gripper control
- RPC interface for high-level control

### RPC Servers

TidyBot2 uses RPC servers to isolate real-time control processes from higher-level code. This separation ensures that control loops maintain timing requirements regardless of what is happening in the higher-level code.

#### BaseServer

The `BaseServer` runs the base controller in an isolated real-time process and provides remote access through an RPC interface.

Key components:
- `BaseManager`: RPC manager that handles client connections
- `Base`: RPC-exposed class that provides the interface to the `Vehicle` controller
- Remote proxy object for clients to interact with the controller

#### ArmServer

The `ArmServer` runs the arm controller in an isolated real-time process and provides remote access through an RPC interface.

Key components:
- `ArmManager`: RPC manager that handles client connections
- `Arm`: RPC-exposed class that provides the interface to the `JointCompliantController`
- Remote proxy object for clients to interact with the controller

Sources: [README.md:577-611](), [README.md:742-780]()

### Teleoperation Interfaces

TidyBot2 supports two teleoperation interfaces:

1. **Phone Teleoperation**:
   - Web-based interface accessed from a mobile phone
   - Provides intuitive control through phone motion
   - Implemented in the `TeleopPolicy` class
   - Used for both robot control and data collection for imitation learning

2. **Gamepad Teleoperation**:
   - Provides direct control via a standard game controller
   - Focused on precise movements for the mobile base
   - Suitable for advanced users and debugging

#### Teleoperation Data Flow

```mermaid
graph TD
    Phone["Mobile Phone Web App"]
    TeleopPolicy["TeleopPolicy"]
    RPC["BaseServer/ArmServer"]
    EpisodeRecorder["EpisodeRecorder"]
    
    Phone --> TeleopPolicy
    TeleopPolicy --> RPC
    TeleopPolicy --> EpisodeRecorder
    
    subgraph "Data Collection"
        EpisodeRecorder --> DataStorage["Episode Storage"]
        DataStorage --> Conversion["convert_to_robomimic_hdf5.py"]
        Conversion --> HDF5["HDF5 Dataset"]
    end
```

Sources: [README.md:141-189](), [README.md:383-404]()

### Camera Systems

TidyBot2 uses two cameras for visual perception:

1. **Base Camera** (`LogitechCamera`):
   - Mounted on the base for a third-person view
   - Captures RGB images of the environment and robot

2. **Wrist Camera** (`KinovaCamera`):
   - Mounted on the arm's wrist for a first-person view
   - Provides close-up visuals for manipulation tasks

Both cameras feed into the observation system, which processes the raw images for teleoperation feedback and policy input.

Sources: [README.md:850-886]()

### Policy Learning Components

The policy learning subsystem consists of:

1. **Policy Server**:
   - Runs on a GPU laptop
   - Hosts the trained policy model
   - Provides inference through a ZMQ interface

2. **Remote Policy**:
   - Connects to the policy server
   - Wraps the network communication
   - Handles observation formatting and action parsing

3. **Policy Wrapper**:
   - Manages action sequences
   - Implements latency hiding to ensure smooth execution
   - Schedules the next inference step in advance

#### Policy System Data Flow

```mermaid
flowchart LR
    subgraph "GPU Laptop"
        PolicyServer["PolicyServer"]
        DiffusionPolicy["DiffusionPolicy"]
        PolicyWrapper["PolicyWrapper"]
    end
    
    subgraph "Control Machine"
        RemotePolicy["RemotePolicy"]
        Observations["Observations"]
        RPC["BaseServer/ArmServer"]
    end
    
    Observations --> RemotePolicy
    RemotePolicy <--ZMQ--> PolicyServer
    PolicyServer --> PolicyWrapper
    PolicyWrapper --> DiffusionPolicy
    RemotePolicy --> RPC
```

Sources: [README.md:466-568]()

## Data Types and Interfaces

### Key Data Structures

The following table shows the primary data structures used for communication between components:

| Data Structure    | Type                | Description                                   | Used By                   |
|-------------------|---------------------|-----------------------------------------------|---------------------------|
| `base_pose`       | `np.ndarray(3)`     | Base position in global frame (x, y, θ)       | Base controller, policies |
| `arm_pos`         | `np.ndarray(3)`     | End-effector position (x, y, z)               | Arm controller, policies  |
| `arm_quat`        | `np.ndarray(4)`     | End-effector orientation quaternion (x,y,z,w) | Arm controller, policies  |
| `gripper_pos`     | `np.ndarray(1)`     | Gripper position (0=closed, 1=open)           | Arm controller, policies  |
| `base_image`      | `np.ndarray(H,W,3)` | RGB image from base camera                    | Policies                  |
| `wrist_image`     | `np.ndarray(H,W,3)` | RGB image from wrist camera                   | Policies                  |

### Control System Interface

Both the base and arm controllers expose a consistent interface through their RPC servers:

```
reset() → Reset the controller to its initial state
execute_action(action) → Execute a single action step
get_state() → Get the current state of the controller
close() → Close the connection and clean up resources
```

Sources: [README.md:303-372](), [README.md:577-780]()

## System Configuration

TidyBot2's software configuration is primarily managed through constants defined in the `constants.py` file. This includes:

- Hardware parameters for the mobile base
- RPC server connection details
- Camera configuration
- Policy parameters

Key configuration parameters include:

| Parameter                | Value     | Description                              |
|--------------------------|-----------|------------------------------------------|
| `BASE_RPC_PORT`          | 50000     | Port for the base RPC server             |
| `ARM_RPC_PORT`           | 50001     | Port for the arm RPC server              |
| `POLICY_SERVER_PORT`     | 5555      | Port for the ZMQ policy server           |
| `POLICY_CONTROL_FREQ`    | 10        | Control frequency in Hz                  |
| `POLICY_CONTROL_PERIOD`  | 0.1       | Control period in seconds                |

Sources: [constants.py:1-34]()

---

