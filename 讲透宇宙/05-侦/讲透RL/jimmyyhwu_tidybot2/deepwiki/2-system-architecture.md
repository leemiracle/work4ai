<!-- source: DeepWiki mcp.deepwiki.com · repo jimmyyhwu/tidybot2 · page 2 System Architecture · fetched 2026-11-13 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [constants.py](constants.py)

</details>



This document describes the overall architecture of the TidyBot2 system, explaining how different components are organized and interact with each other. It focuses on the high-level structure and relationships between the hardware, software, and communication subsystems that enable the robot's functionality. For more details about specific components, see the dedicated pages on [Hardware Components](#3) and [Software Components](#4).

## System Architecture Overview

The TidyBot2 system employs a layered architecture that separates real-time control processes from higher-level control functions. This design ensures stable robot control while allowing flexibility in how the robot is operated, whether through direct teleoperation or learned policies.

```mermaid
graph TD
    subgraph "System Architecture"
        subgraph "Hardware Layer"
            BaseControl["Base Controller<br>(Vehicle)"]
            ArmControl["Arm Controller<br>(Joint Compliant)"]
            Cameras["Cameras<br>(Logitech & Kinova)"]
            Hardware["Physical Hardware<br>(Mobile Base & Arm)"]
        end
        
        subgraph "RPC Service Layer"
            BaseServer["BaseServer"]
            ArmServer["ArmServer"]
        end
        
        subgraph "Teleoperation Layer"
            GamepadTeleop["GamepadTeleop"]
            PhoneTeleop["PhoneTeleop"]
        end
        
        subgraph "Data Layer"
            EpisodeStorage["Episode Storage"]
            DataConversion["Data Conversion<br>(robomimic HDF5)"]
        end
        
        subgraph "Policy Layer"
            PolicyTraining["Policy Training<br>(Diffusion Policy)"]
            PolicyInference["Policy Inference<br>(PolicyServer)"]
        end
        
        BaseControl <--> Hardware
        ArmControl <--> Hardware
        Cameras <--> Hardware
        
        BaseServer <--> BaseControl
        ArmServer <--> ArmControl
        
        GamepadTeleop --> BaseServer
        PhoneTeleop --> BaseServer
        PhoneTeleop --> ArmServer
        
        PhoneTeleop --> EpisodeStorage
        EpisodeStorage --> DataConversion
        DataConversion --> PolicyTraining
        PolicyTraining --> PolicyInference
        
        PolicyInference --> BaseServer
        PolicyInference --> ArmServer
        
        Cameras --> PhoneTeleop
        Cameras --> PolicyInference
    end
```

Sources: [README.md:20-29](), [README.md:59-71]()

## Physical System Layout

The TidyBot2 physical system consists of multiple computing devices communicating over a wireless network. This distributed architecture allows for separation of concerns, with the mini PC handling real-time control, the GPU laptop managing computationally intensive tasks like policy inference, and a mobile phone providing the teleoperation interface.

```mermaid
flowchart TD
    subgraph "Development Environment"
        DevMachine["Development Machine"]
        GPULaptop["GPU Laptop<br>(Policy Training & Inference)"]
        Phone["Mobile Phone<br>(Teleoperation Interface)"]
    end
    
    subgraph "Robot Hardware"
        MiniPC["Mini PC<br>(Real-time Control)"]
        BaseHardware["Mobile Base<br>(Holonomic Base)"]
        ArmHardware["Robotic Arm<br>(Kinova Gen3)"]
        BaseCamera["Base Camera<br>(Logitech)"]
        WristCamera["Wrist Camera<br>(Kinova)"]
    end
    
    Router["Wireless Router"]
    
    DevMachine <--> Router
    GPULaptop <--> Router
    Phone <--> Router
    MiniPC <--> Router
    
    MiniPC --> BaseHardware
    MiniPC --> ArmHardware
    MiniPC --> BaseCamera
    MiniPC --> WristCamera
    
    Phone -- "Teleoperation Commands" --> MiniPC
    
    GPULaptop -- "Policy Actions" --> MiniPC
    MiniPC -- "Observations" --> GPULaptop
    
    DevMachine -- "Development/Simulation" --> GPULaptop
```

Sources: [README.md:59-71]()

## Control System Architecture

The control system is divided into two main components: the base controller and arm controller. Both are encapsulated by RPC servers that isolate the real-time control processes from higher-level code. This architecture ensures that time-sensitive control loops are not affected by computationally intensive operations like image processing or deep learning inference.

```mermaid
graph TD
    subgraph "External Interface"
        TeleopClient["TeleopPolicy"]
        PolicyClient["RemotePolicy"]
    end
    
    subgraph "RPC Layer"
        BaseManager["BaseManager<br>(RPC)"]
        ArmManager["ArmManager<br>(RPC)"]
    end
    
    subgraph "Controller Layer"
        Base["Base Class"]
        Arm["Arm Class"]
        
        Vehicle["Vehicle Controller"]
        JointController["JointCompliantController"]
        
        IKSolver["Inverse Kinematics Solver"]
    end
    
    subgraph "Hardware Interface"
        Motors["TalonFX Motors"]
        KinovaArm["Kinova Arm API"]
    end
    
    TeleopClient --> BaseManager
    TeleopClient --> ArmManager
    PolicyClient --> BaseManager
    PolicyClient --> ArmManager
    
    BaseManager --> Base
    ArmManager --> Arm
    
    Base --> Vehicle
    Arm --> JointController
    Arm --> IKSolver
    
    Vehicle --> Motors
    JointController --> KinovaArm
```

Sources: [README.md:72-86](), [README.md:576-656](), [README.md:737-781]()

## RPC Service Layer

The RPC (Remote Procedure Call) Service Layer is a critical architectural component that enables isolation between real-time control processes and non-real-time client processes. This separation is essential for maintaining consistent control performance.

### Base RPC Server

The Base RPC Server encapsulates the `Vehicle` controller, which manages the holonomic base with independently steerable casters. The server runs in an isolated real-time process and exposes methods like `reset()`, `execute_action()`, and `get_state()` to clients.

```python
# Base RPC server usage example
manager = BaseManager(address=(BASE_RPC_HOST, BASE_RPC_PORT), authkey=RPC_AUTHKEY)
manager.connect()
base = manager.Base()
base.reset()
base.execute_action({'base_pose': np.array([0.0, 0.0, 1.57])})
state = base.get_state()
```

### Arm RPC Server

The Arm RPC Server encapsulates the `JointCompliantController`, which handles the robotic arm with joint-level compliance. Similar to the Base RPC Server, it runs in an isolated real-time process and exposes methods to clients.

```python
# Arm RPC server usage example
manager = ArmManager(address=(ARM_RPC_HOST, ARM_RPC_PORT), authkey=RPC_AUTHKEY)
manager.connect()
arm = manager.Arm()
arm.reset()
arm.execute_action({
    'arm_pos': np.array([0.5, 0.0, 0.4]),
    'arm_quat': np.array([0.0, 0.0, 0.0, 1.0]),
    'gripper_pos': np.array([0.0])
})
state = arm.get_state()
```

Sources: [README.md:576-610](), [README.md:737-781](), [README.md:72-86]()

## Learning Pipeline

TidyBot2 implements a complete imitation learning pipeline, from data collection through teleoperation to policy deployment. This end-to-end workflow enables the robot to learn from human demonstrations.

```mermaid
flowchart LR
    subgraph "Data Collection"
        Phone["PhoneTeleop"]
        Record["Episode Recording"]
    end
    
    subgraph "Data Processing"
        EpisodeReader["Episode Reader"]
        Convert["convert_to_robomimic_hdf5.py"]
        HDF5["HDF5 Dataset"]
    end
    
    subgraph "Training"
        DiffusionPolicy["Diffusion Policy Training"]
        ModelCheckpoint["Model Checkpoint"]
    end
    
    subgraph "Deployment"
        PolicyServer["PolicyServer"]
        RemotePolicy["RemotePolicy"]
        Robot["Robot Control"]
    end
    
    Phone --> Record
    Record --> EpisodeReader
    EpisodeReader --> Convert
    Convert --> HDF5
    HDF5 --> DiffusionPolicy
    DiffusionPolicy --> ModelCheckpoint
    ModelCheckpoint --> PolicyServer
    PolicyServer <--> RemotePolicy
    RemotePolicy --> Robot
```

Sources: [README.md:143-202](), [README.md:204-232](), [README.md:258-292]()

## Observation and Action System

The robot collects data from multiple sensors, processes them into a structured observation format, and produces actions that control the robot's movements. This system is used for both teleoperation feedback and policy input/output.

```mermaid
graph TD
    subgraph "Physical Sensors"
        BaseCamera["BaseCamera<br>(Logitech)"]
        WristCamera["WristCamera<br>(Kinova)"]
        Encoders["Base Encoders"]
        JointSensors["Arm Joint Sensors"]
    end
    
    subgraph "Observation Processing"
        CameraClass["Camera Classes"]
        StateTracking["State Tracking"]
    end
    
    subgraph "Observation Types"
        Images["Camera Images"]
        BasePose["base_pose"]
        ArmPos["arm_pos"]
        ArmQuat["arm_quat"]
        GripperPos["gripper_pos"]
    end
    
    subgraph "Action Types"
        ActionBasePose["base_pose"]
        ActionArmPos["arm_pos"]
        ActionArmQuat["arm_quat"]
        ActionGripperPos["gripper_pos"]
    end
    
    BaseCamera --> CameraClass
    WristCamera --> CameraClass
    Encoders --> StateTracking
    JointSensors --> StateTracking
    
    CameraClass --> Images
    StateTracking --> BasePose
    StateTracking --> ArmPos
    StateTracking --> ArmQuat
    StateTracking --> GripperPos
    
    Images --> Policy["Policy"]
    BasePose --> Policy
    ArmPos --> Policy
    ArmQuat --> Policy
    GripperPos --> Policy
    
    Policy --> ActionBasePose
    Policy --> ActionArmPos
    Policy --> ActionArmQuat
    Policy --> ActionGripperPos
```

Sources: [README.md:850-881](), [README.md:303-324](), [README.md:357-372]()

## Policy Inference and Deployment

The policy inference system runs on a separate GPU laptop to avoid interfering with real-time control on the mini PC. A policy server hosts the trained model and communicates with the robot via a ZMQ interface.

```mermaid
sequenceDiagram
    participant GPU as GPU Laptop<br>(PolicyServer)
    participant Client as Client Machine<br>(RemotePolicy)
    participant Robot as Robot Controllers
    
    Note over GPU: Load trained policy
    Client->>GPU: reset()
    GPU->>Client: Acknowledge reset
    
    loop Every control period
        Client->>GPU: step(observations)
        Note over GPU: Run policy inference
        GPU->>Client: action dictionary
        Client->>Robot: Execute action
        Robot->>Client: Update observations
    end
```

The `PolicyWrapper` class handles latency hiding by initiating inference steps in advance, ensuring smooth action execution despite the inference delay.

```python
# Policy inference usage example
policy = RemotePolicy()  # Connects to the policy server
policy.reset()
while True:
    action = policy.step(observations)
    robot.execute_action(action)
    observations = robot.get_observations()
    time.sleep(POLICY_CONTROL_PERIOD)
```

Sources: [README.md:468-496](), [README.md:500-567]()

## Real-time Considerations

When working with the TidyBot2 system, it's important to understand the real-time requirements, especially when modifying the codebase. The system follows these principles:

1. **Process Isolation**: Real-time controllers run in isolated processes to prevent interference from non-real-time operations
2. **Computation Distribution**: Heavy computation (computer vision, deep learning) runs on separate machines
3. **RPC Interface**: All interaction with controllers should use the provided RPC servers
4. **Process Management**: Standard Python `Process` class should not be used for real-time processes

Symptoms of real-time issues may include:
- Loud buzzing noises from motors
- Shaky arm movements and "following errors"
- Inaccurate mobile base odometry

These issues typically indicate latency or jitter in the control loops, which can be addressed by following the design principles above.

Sources: [README.md:72-86]()

## Development and Simulation Environment

TidyBot2 includes a simulation environment that supports the entire policy learning pipeline without requiring physical hardware. This allows for easier development and testing.

```mermaid
graph LR
    subgraph "Simulation Setup"
        DevMachine["Dev Machine<br>(MujocoEnv)"]
    end
    Router["Wireless Router"]
    Phone --> Router
    GPULaptop["GPU Laptop<br>(PolicyServer)"] --> Router
    Router --> DevMachine
```

The simulation environment (`MujocoEnv`) implements the same interface as the real environment (`RealEnv`), making it straightforward to transition between simulation and real-world operation. This shared interface includes methods like `reset()`, `step()`, `get_obs()`, and `close()`.

Sources: [README.md:32-48](), [README.md:302-324]()

---

