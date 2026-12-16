<!-- source: DeepWiki mcp.deepwiki.com · repo jimmyyhwu/tidybot2 · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides an introduction to TidyBot2, an open-source holonomic mobile manipulator designed for robot learning. It outlines the system's purpose, key capabilities, and high-level architecture, serving as an entry point for understanding the entire system.

## Purpose and Key Capabilities

TidyBot2 is a robotic platform specifically designed to support imitation learning for mobile manipulation tasks in household environments. The system features:

- A holonomic mobile base with four independently steerable casters
- Support for arbitrary robotic arms (tested with Kinova Gen3)
- Real-time control systems for both the base and arm
- Intuitive phone-based teleoperation interface for data collection
- Policy learning pipeline from demonstration to deployment
- Modular architecture that separates real-time control from higher-level processes

The platform enables researchers and developers to collect human demonstrations, train policies, and deploy learned behaviors on a physical robot that can navigate and manipulate objects in real-world environments.

Sources: [README.md:3-13]()

## System Architecture Overview

TidyBot2 employs a distributed system architecture that separates real-time control processes from higher-level functions.

### High-Level System Architecture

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
            BaseServer["Base RPC Server"]
            ArmServer["Arm RPC Server"]
        end
        
        subgraph "Teleoperation Layer"
            GamepadTeleop["Gamepad Teleop"]
            PhoneTeleop["Phone Teleop Interface"]
        end
        
        subgraph "Data Layer"
            EpisodeStorage["Episode Storage"]
            DataConversion["Data Conversion<br>(robomimic HDF5)"]
        end
        
        subgraph "Policy Layer"
            PolicyTraining["Policy Training<br>(Diffusion Policy)"]
            PolicyInference["Policy Inference<br>(Policy Server)"]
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

The layered architecture separates components by function, with the RPC Service Layer acting as an intermediary between real-time control processes and higher-level components like teleoperation and policy inference.

Sources: [README.md:19-28](), [README.md:72-86]()

### Physical Component Distribution

```mermaid
flowchart TD
    subgraph "Development Environment"
        DevMachine["Development Machine"]
        GPULaptop["GPU Laptop"]
        Phone["Mobile Phone"]
    end
    
    subgraph "Robot System"
        MiniPC["Mini PC (Real-time Control)"]
        BaseController["Base Controller"]
        ArmController["Arm Controller"]
        BaseCamera["Base Camera"]
        WristCamera["Wrist Camera"]
    end
    
    Router["Wireless Router"]
    
    DevMachine <--> Router
    GPULaptop <--> Router
    Phone <--> Router
    MiniPC <--> Router
    
    MiniPC --> BaseController
    MiniPC --> ArmController
    MiniPC --> BaseCamera
    MiniPC --> WristCamera
    
    Phone -- "Teleoperation Commands" --> MiniPC
    
    GPULaptop -- "Policy Inference" --> MiniPC
    MiniPC -- "Observations" --> GPULaptop
    
    DevMachine -- "Simulation/Development" --> GPULaptop
```

The system distributes components across multiple machines, with the Mini PC handling real-time control of robot hardware, the GPU laptop managing policy training and inference, and the mobile phone providing teleoperation capabilities. All components communicate through a wireless router.

Sources: [README.md:59-71]()

## Main Components

### Hardware Components

#### Mobile Base
The holonomic mobile base uses four independently steerable and drivable casters, allowing it to control all planar degrees of freedom (x, y, θ) independently and simultaneously. This design eliminates the kinematic constraints found in traditional differential drive robots, making teleoperation and mobile manipulation tasks more intuitive.

#### Robotic Arm
The system supports arbitrary robotic arms, with testing primarily done using the Kinova Gen3 7DOF arm. The arm controller provides joint-level compliance for safer human-robot interaction and smooth motion execution.

#### Cameras
The system uses two cameras for visual feedback:
- Base camera (Logitech webcam) mounted on the mobile base
- Wrist camera (Kinova built-in) mounted on the robot arm's wrist

Sources: [README.md:3-17]()

### Software Components

```mermaid
graph TD
    subgraph "External Interface"
        TeleopClient["Teleoperation Client"]
        PolicyClient["Policy Client"]
    end
    
    subgraph "RPC Layer"
        BaseManager["BaseManager (RPC)"]
        ArmManager["ArmManager (RPC)"]
    end
    
    subgraph "Controller Layer"
        Base["Base Class"]
        Arm["Arm Class"]
        
        Vehicle["Vehicle Controller"]
        JointController["Joint Compliant Controller"]
        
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

#### Base Controller
The base controller (`Vehicle`) manages the holonomic base with independently steerable casters. It supports both velocity and position control modes and uses the Phoenix 6 library for motor control with online trajectory generation via Ruckig.

#### Arm Controller
The arm controller (`JointCompliantController`) provides joint-level compliance for the robotic arm. It supports position control with inverse kinematics and uses torque control with gravity compensation for smooth motion.

#### RPC Servers
The RPC servers (`BaseServer` and `ArmServer`) run the controllers in isolated real-time processes, allowing higher-level components to interface with the hardware without disrupting the real-time control requirements.

#### Teleoperation Interface
The system includes both phone-based and gamepad-based teleoperation interfaces. The phone interface provides an intuitive way to control the robot and collect demonstration data for imitation learning.

Sources: [README.md:292-408](), [README.md:571-741](), [README.md:736-848]()

## Learning Pipeline

```mermaid
flowchart LR
    subgraph "Data Collection"
        Phone["Phone Teleoperation"]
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
        PolicyServer["Policy Server"]
        RemotePolicy["Remote Policy Client"]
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

### Data Collection
The phone teleoperation interface allows users to control the robot and record demonstration episodes. These episodes capture all observations (camera images, proprioceptive state) and actions needed for imitation learning.

### Data Processing
Recorded episodes are converted to the robomimic HDF5 format using the `convert_to_robomimic_hdf5.py` script, which transforms the data into a format suitable for policy training.

### Policy Training
The system uses diffusion policies for imitation learning, trained on the processed HDF5 datasets. Training happens on the GPU laptop using the diffusion_policy codebase.

### Policy Deployment
Trained policies are deployed through a policy server that runs on the GPU laptop. The server handles policy inference and communicates with the robot through a remote policy client, which sends actions to the RPC servers.

Sources: [README.md:137-192](), [README.md:194-222](), [README.md:224-291](), [README.md:467-569]()

## Observation System

```mermaid
graph TD
    subgraph "Physical Sensors"
        BaseCamera["Base Camera<br>(Logitech)"]
        WristCamera["Wrist Camera<br>(Kinova)"]
        Encoders["Base Encoders"]
        JointSensors["Arm Joint Sensors"]
    end
    
    subgraph "Observation Processing"
        CameraClass["Camera Classes<br>(LogitechCamera, KinovaCamera)"]
        StateTracking["State Tracking<br>(Vehicle, TorqueControlledArm)"]
    end
    
    subgraph "Observation Types"
        Images["Camera Images"]
        BasePose["Base Pose"]
        ArmPos["Arm Position"]
        ArmQuat["Arm Orientation"]
        GripperPos["Gripper Position"]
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
    
    Images --> Policy["Policy Input"]
    BasePose --> Policy
    ArmPos --> Policy
    ArmQuat --> Policy
    GripperPos --> Policy
```

The observation system collects data from multiple sensors, including cameras and joint encoders. This data is processed into a structured observation format used for both teleoperation feedback and policy input. The standard observation format includes:

- `base_pose`: Position and orientation of the mobile base (3D vector)
- `arm_pos`: End-effector position (3D vector)
- `arm_quat`: End-effector orientation as quaternion (4D vector)
- `gripper_pos`: Gripper position (1D scalar)
- `base_image`: Image from the base camera (640×360×3)
- `wrist_image`: Image from the wrist camera (640×480×3)

Sources: [README.md:850-887]()

## License

TidyBot2 is released under the MIT License, making it fully open-source and freely available for research and development.

Sources: [LICENSE:1-22]()

---

