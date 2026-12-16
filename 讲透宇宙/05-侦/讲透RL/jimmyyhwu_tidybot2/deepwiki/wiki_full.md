# Page: Overview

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

# Page: System Architecture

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

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document details the development environment setup required for the TidyBot2 system, including hardware configuration, software dependencies, network setup, and deployment options. It focuses on the infrastructure needed to develop, test, and deploy both the simulation environment and the physical robot system.

For information about the hardware components themselves, see [Hardware Components](#3). For detailed software architecture, see [Software Components](#4).

## System Architecture Overview

The TidyBot2 development environment consists of multiple computing devices that communicate over a shared network:

```mermaid
flowchart TD
    subgraph "Development Environment"
        DevMachine["Development Machine"]
        GPULaptop["GPU Laptop"]
        Phone["Mobile Phone"]
    end
    
    subgraph "Robot Hardware"
        MiniPC["Mini PC"]
        Robot["Physical Robot Components"]
    end
    
    Router["Wireless Router"]
    
    DevMachine <--> Router
    GPULaptop <--> Router
    Phone <--> Router
    Router <--> MiniPC
    MiniPC <--> Robot
```

Sources: [README.md:38-48](), [README.md:59-71]()

## Operating Modes

TidyBot2 supports two operating modes: simulation and real robot. The development environment can be configured for either mode.

### Simulation Mode

In simulation mode, the system runs without physical robot hardware, using MuJoCo to simulate the robot:

```mermaid
flowchart LR
    subgraph "Simulation Environment"
        DevMachine["Development Machine\n(MujocoEnv)"]
    end
    
    Router["Wireless Router"]
    
    Phone["Mobile Phone\n(Web Teleoperation)"] ---> Router
    GPULaptop["GPU Laptop\n(PolicyServer)"] ---> Router
    Router ---> DevMachine
```

This setup enables:
- Development and testing without physical hardware
- Complete policy learning pipeline from teleoperation to deployment
- Phone teleoperation interface identical to the real robot

Sources: [README.md:32-48]()

### Real Robot Mode

For the physical robot, the environment includes all components:

```mermaid
flowchart LR
    subgraph "Real Robot Environment"
        MiniPC["Mini PC\n(RealEnv, BaseServer, ArmServer)"]
    end
    
    subgraph "Hardware Components"
        BaseController["Base Controller"]
        ArmController["Arm Controller"]
        Cameras["Cameras"]
    end
    
    Router["Wireless Router"]
    
    Phone["Mobile Phone\n(Web Teleoperation)"] ---> Router
    GPULaptop["GPU Laptop\n(PolicyServer)"] ---> Router
    DevMachine["Development Machine"] ---> Router
    Router ---> MiniPC
    
    MiniPC ---> BaseController
    MiniPC ---> ArmController
    MiniPC ---> Cameras
```

This setup maintains a clear separation between real-time control (Mini PC) and computation-intensive tasks (GPU Laptop).

Sources: [README.md:50-71]()

## Hardware Setup

### Required Hardware Components

| Component | Purpose | Specifications |
|-----------|---------|----------------|
| Development Machine | Code development, simulation | Standard laptop/desktop with Python support |
| GPU Laptop | Policy training & inference | CUDA-capable GPU (tested with RTX 4080 Laptop) |
| Mini PC | Real-time robot control | Small form-factor PC (for physical robot only) |
| Mobile Phone | Teleoperation interface | Any modern smartphone with web browser |
| Wireless Router | Communication network | Standard Wi-Fi router |

Sources: [README.md:38-48](), [README.md:59-71]()

## Software Setup

### Development Machine

1. Install Mamba (Miniforge distribution):
   ```bash
   # Follow the official Mamba installation instructions
   # https://mamba.readthedocs.io/en/latest/installation/mamba-installation.html
   ```

2. Set up the TidyBot2 environment:
   ```bash
   mamba create -n tidybot2 python=3.10.14
   mamba activate tidybot2
   pip install -r requirements.txt
   ```

Sources: [README.md:92-100]()

### GPU Laptop

1. Set up the diffusion_policy repository:
   ```bash
   # Clone the diffusion_policy repo and set up the robodiff environment
   git clone https://github.com/real-stanford/diffusion_policy.git
   # Follow diffusion_policy setup instructions
   ```

2. Clone the TidyBot2 repository:
   ```bash
   git clone https://github.com/jimmyyhwu/tidybot2.git
   ```

3. Apply the TidyBot2 patch to diffusion_policy:
   ```bash
   cp ~/tidybot2/diffusion-policy.patch ~/diffusion_policy/
   cd ~/diffusion_policy
   git checkout 548a52b  # Last tested commit
   git apply diffusion-policy.patch
   ```

Sources: [README.md:102-135]()

### Mini PC (Real Robot Only)

The Mini PC runs the real-time controllers and interfaces with the robot hardware. Setup requires:

1. Follow the [Software setup instructions](https://tidybot2.github.io/docs/software) for the onboard Mini PC
2. Configure for real-time performance (details in Performance Considerations section)

Sources: [README.md:74-87]()

## Network Configuration

All components must be connected to the same local network:

```mermaid
flowchart TD
    Router["Wireless Router"]
    
    subgraph "Network Communication"
        DevMachine["Development Machine"]
        GPULaptop["GPU Laptop\n(Policy Server on port 5555)"]
        MiniPC["Mini PC\n(BaseServer, ArmServer)"]
        Phone["Mobile Phone\n(Web Browser)"]
    end
    
    DevMachine <-- "SSH Tunnel\nPort 5555" --> GPULaptop
    DevMachine <-- "SSH\nPort 22" --> MiniPC
    Phone <-- "HTTP\nWeb App" --> Router
    
    Router <--> DevMachine
    Router <--> GPULaptop
    Router <--> MiniPC
    Router <--> Phone
    
    MiniPC <-- "ZMQ\nPolicy Client" --> GPULaptop
```

### SSH Tunneling for Policy Inference

To connect the Development Machine or Mini PC to the Policy Server on the GPU Laptop:

1. Create an SSH tunnel:
   ```bash
   ssh -L 5555:localhost:5555 <gpu-laptop-hostname>
   ```

2. The client can then connect to `tcp://localhost:5555` to access the Policy Server

Sources: [README.md:517-521]()

## Performance Considerations

For optimal performance with the physical robot:

1. **Real-time Control Prioritization**:
   - Run robot controllers with real-time process priority on the Mini PC
   - Keep real-time processes lean (avoid unnecessary imports)
   - Avoid importing non-essential components (e.g., `import cv2`) into real-time processes

2. **Computation Distribution**:
   - Run heavy computation (deep learning, point cloud processing) on the GPU Laptop
   - Use the provided RPC servers to interface with real-time controllers
   - Do not import controllers directly into external Python code

3. **Process Isolation**:
   - Use the RPC architecture to properly isolate real-time processes
   - Do not use Python's `Process` class to create real-time processes

Symptoms of latency issues in the real-time control loop include:
- Loud buzzing noises from motors
- Shaky arm movements and "following errors"
- Highly inaccurate mobile base odometry

Sources: [README.md:74-87]()

## Software Components

The core software components in the development environment include:

```mermaid
flowchart TD
    subgraph "Development Environment Components"
        subgraph "Real-time Controllers"
            BaseController["Vehicle\n(base_controller.py)"]
            ArmController["JointCompliantController\n(arm_controller.py)"]
        end
        
        subgraph "RPC Servers"
            BaseServer["BaseManager\n(base_server.py)"]
            ArmServer["ArmManager\n(arm_server.py)"]
        end
        
        subgraph "Environment Interfaces"
            MujocoEnv["MujocoEnv\n(mujoco_env.py)"]
            RealEnv["RealEnv\n(real_env.py)"]
        end
        
        subgraph "Teleoperation"
            TeleopPolicy["TeleopPolicy\n(policies.py)"]
            WebApp["Web Interface\n(static/index.html)"]
        end
        
        subgraph "Policy Components"
            DataConversion["convert_to_robomimic_hdf5.py"]
            RemotePolicy["RemotePolicy\n(policies.py)"]
            PolicyServer["PolicyWrapper\n(policy_server.py)"]
        end
    end
    
    MujocoEnv <-- "Simulation Mode" --> TeleopPolicy
    RealEnv --> BaseServer
    RealEnv --> ArmServer
    BaseServer --> BaseController
    ArmServer --> ArmController
    TeleopPolicy <--> WebApp
    RemotePolicy --> PolicyServer
    DataConversion --> PolicyServer
```

### Key Software Components

| Component | File | Description |
|-----------|------|-------------|
| MujocoEnv | mujoco_env.py | Simulation environment using MuJoCo |
| RealEnv | real_env.py | Interface to the physical robot |
| Vehicle | base_controller.py | Controls the holonomic mobile base |
| JointCompliantController | arm_controller.py | Controls the robot arm with compliance |
| BaseManager | base_server.py | RPC server for base control |
| ArmManager | arm_server.py | RPC server for arm control |
| TeleopPolicy | policies.py | Handles phone teleoperation |
| RemotePolicy | policies.py | Client for policy inference |
| PolicyWrapper | policy_server.py | Server for diffusion policy inference |

Sources: [README.md:294-296](), [README.md:297-324](), [README.md:330-372](), [README.md:378-412](), [README.md:467-497]()

## Recommended Development Workflow

1. **Initial Development**: Use simulation mode to develop and test new features
2. **Testing**: Verify functionality in simulation before deploying to the physical robot
3. **Deployment**: After testing in simulation, deploy and test on the physical robot
4. **Teleoperation Data Collection**: Collect demonstrations using phone teleoperation
5. **Policy Training**: Convert collected data and train policies on the GPU laptop
6. **Policy Deployment**: Deploy trained policies back to the robot for execution

Sources: [README.md:137-141](), [README.md:142-202](), [README.md:203-287]()

---

# Page: Hardware Components

# Hardware Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This page provides an overview of the physical hardware components that make up the TidyBot2 system. It describes the main hardware elements, their specifications, and how they interconnect. Detailed explanations for specific components can be found in their respective child pages: [Mobile Base](#3.1), [Robotic Arm](#3.2), and [Cameras](#3.3).

For information about the software architecture that runs on this hardware, see [Software Components](#4).

## System Overview

TidyBot2 is a holonomic mobile manipulator designed for robot learning applications, particularly imitation learning. The system consists of the following core hardware components:

1. **Holonomic Mobile Base** - Features four independently steerable and drivable powered casters, enabling full omnidirectional movement
2. **Robotic Arm** - A 7-DoF manipulator (Kinova Gen3 in the reference implementation) mounted on the mobile base
3. **Cameras** - Two cameras for visual perception: a base-mounted camera for environment sensing and a wrist-mounted camera for manipulation tasks
4. **Onboard Mini PC** - Handles real-time control of the robot hardware
5. **External Devices** - GPU laptop for policy training/inference and mobile phone for teleoperation

### Hardware Architecture Diagram

```mermaid
graph TD
    subgraph "TidyBot2 Hardware"
        subgraph "Mobile Platform"
            MobileBase["Holonomic Base"]
            MiniPC["Onboard Mini PC"]
            BaseCamera["Base Camera<br>(Logitech)"]
            style MobileBase stroke-width:2px
        end
        
        subgraph "Manipulation System"
            Arm["Robotic Arm<br>(Kinova Gen3)"]
            WristCamera["Wrist Camera<br>(Kinova)"]
            Gripper["Gripper"]
            style Arm stroke-width:2px
        end
        
        subgraph "External Devices"
            GPULaptop["GPU Laptop"]
            Phone["Mobile Phone"]
            Router["Wireless Router"]
            style GPULaptop stroke-width:2px
            style Phone stroke-width:2px
        end
        
        MobileBase --> Arm
        MobileBase --> MiniPC
        MobileBase --> BaseCamera
        
        Arm --> WristCamera
        Arm --> Gripper
        
        MiniPC <--> Router
        Router <--> GPULaptop
        Router <--> Phone
    end
```

Sources: [README.md:59-71]()

## Computing Hardware

### Onboard Mini PC

The onboard Mini PC is responsible for real-time control of both the mobile base and the robotic arm. It runs the base and arm controllers in isolated real-time processes to ensure low-latency, deterministic performance.

**Key specifications:**
- Runs real-time controller processes for the robot
- Connected directly to the motor controllers and arm hardware
- Handles camera image acquisition
- Communicates with external devices via wireless network

### External Computing Devices

**GPU Laptop:**
- Handles computationally intensive tasks like policy training and inference
- Runs the diffusion policy model for robot control
- Communicates with the onboard Mini PC via wireless network

**Mobile Phone:**
- Used as the teleoperation interface
- Provides an intuitive way to control the robot for data collection
- Communicates with the Mini PC via wireless network through a web application

### Hardware Communication Architecture

```mermaid
flowchart TD
    subgraph "Physical Hardware"
        MiniPC["Mini PC"]
        BaseControllers["Base Motor Controllers<br>(TalonFX)"]
        ArmController["Arm Controller<br>(Kinova API)"]
        BaseCamera["Base Camera"]
        WristCamera["Wrist Camera"]
    end
    
    subgraph "External Devices"
        Router["Wireless Router"]
        GPULaptop["GPU Laptop"]
        Phone["Mobile Phone"]
        DevMachine["Development Machine"]
    end
    
    MiniPC <-->|"USB/Serial"| BaseControllers
    MiniPC <-->|"Ethernet/USB"| ArmController
    MiniPC <-->|"USB"| BaseCamera
    MiniPC <-->|"USB/GStreamer"| WristCamera
    
    MiniPC <-->|"WiFi"| Router
    Router <-->|"WiFi"| GPULaptop
    Router <-->|"WiFi"| Phone
    Router <-->|"WiFi"| DevMachine
```

Sources: [README.md:52-71]()

## Mobile Base

The mobile base is a holonomic platform featuring four independently steerable and drivable powered casters, providing full omnidirectional movement capabilities.

**Key features:**
- Four independently steerable and drivable casters
- Each caster has two motors: one for steering and one for driving
- Uses TalonFX motors with the Phoenix 6 library for motor control
- Capable of controlling all planar degrees of freedom (x, y, θ) independently and simultaneously
- Maximum velocity parameters can be configured: `(max_vel_x, max_vel_y, max_angular_vel)`

For more detailed information about the mobile base, see [Mobile Base](#3.1).

Sources: [README.md:624-655]()

## Robotic Arm

TidyBot2 is designed to support arbitrary robotic arms, with the reference implementation using a Kinova Gen3 7-DoF manipulator.

**Key features:**
- 7 degrees of freedom (DoF)
- Equipped with a gripper for manipulation tasks
- Uses joint compliant control for smooth motion
- Supports position-based control via inverse kinematics
- Includes torque control with gravity compensation
- Wrist-mounted camera for manipulation tasks

For more detailed information about the robotic arm, see [Robotic Arm](#3.2).

Sources: [README.md:740-799]()

## Cameras

TidyBot2 uses two cameras for visual perception:

**Base Camera (Logitech):**
- Mounted on the mobile base
- Provides a wide-angle view of the environment
- Connected to the Mini PC via USB
- Used for navigation and environment sensing

**Wrist Camera (Kinova):**
- Integrated into the robot arm's wrist
- Provides a close-up view of manipulation tasks
- Connected to the Mini PC and accessed via GStreamer
- Used for precise manipulation and object recognition

For more detailed information about the cameras, see [Cameras](#3.3).

Sources: [README.md:850-886]()

## Hardware Components Summary

The following table summarizes the key hardware components of the TidyBot2 system:

| Component | Description | Specifications |
|-----------|-------------|----------------|
| **Mobile Base** | Holonomic platform with four powered casters | - Four independently steerable and drivable casters<br>- TalonFX motors<br>- Full omnidirectional movement |
| **Robotic Arm** | 7-DoF manipulator (Kinova Gen3) | - 7 degrees of freedom<br>- Joint compliant control<br>- Equipped with a gripper |
| **Base Camera** | Logitech camera mounted on the base | - Connected via USB<br>- Provides wide-angle view of environment |
| **Wrist Camera** | Kinova camera mounted on the arm wrist | - Connected via GStreamer<br>- Provides close-up view for manipulation |
| **Mini PC** | Onboard computer for real-time control | - Runs real-time controllers<br>- Directly interfaces with hardware |
| **GPU Laptop** | External computer for policy training/inference | - Runs diffusion policy model<br>- Handles computationally intensive tasks |
| **Mobile Phone** | Teleoperation interface | - Web-based interface<br>- Used for intuitive robot control |

Sources: [README.md:19-28]()

## Hardware Control Architecture

The following diagram illustrates how the hardware components interact with the control systems:

```mermaid
graph TD
    subgraph "Hardware Devices"
        Motors["TalonFX Motors"]
        KinovaHardware["Kinova Arm Hardware"]
        BaseCamera["Base Camera"]
        WristCamera["Wrist Camera"]
    end
    
    subgraph "Hardware Interface"
        Phoenix6["Phoenix 6 Library"]
        KinovaAPI["Kinova API"]
        CameraDrivers["Camera Drivers"]
    end
    
    subgraph "Controller Layer"
        Vehicle["Vehicle Controller"]
        JointController["Joint Compliant Controller"]
        CameraClasses["Camera Classes"]
    end
    
    subgraph "RPC Layer"
        BaseServer["Base RPC Server"]
        ArmServer["Arm RPC Server"]
    end
    
    subgraph "Client Applications"
        PhoneTeleop["Phone Teleoperation"]
        PolicyInference["Policy Inference"]
    end
    
    Motors <--> Phoenix6
    KinovaHardware <--> KinovaAPI
    BaseCamera <--> CameraDrivers
    WristCamera <--> CameraDrivers
    
    Phoenix6 <--> Vehicle
    KinovaAPI <--> JointController
    CameraDrivers <--> CameraClasses
    
    Vehicle <--> BaseServer
    JointController <--> ArmServer
    CameraClasses --> PhoneTeleop
    CameraClasses --> PolicyInference
    
    BaseServer <--> PhoneTeleop
    BaseServer <--> PolicyInference
    ArmServer <--> PhoneTeleop
    ArmServer <--> PolicyInference
```

Sources: [README.md:295-374]()

---

# Page: Mobile Base

# Mobile Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [base_controller.py](base_controller.py)

</details>



This document provides technical details on the TidyBot2's mobile base hardware and control system. The base is a holonomic platform with four independently steerable and drivable casters that enable omnidirectional movement, allowing it to control all planar degrees of freedom (x, y, and rotation) independently and simultaneously.

For information about the arm control system, see [Arm Control System](#4.2).

## 1. Overview

The TidyBot2 mobile base is a key component that enables the robot's holonomic movement capabilities. Unlike traditional differential drive bases that have nonholonomic constraints, this base can translate in any direction while simultaneously rotating, providing enhanced maneuverability in confined spaces.

Key features:
- Four independently steerable and drivable casters
- Holonomic motion (x, y, θ control)
- 250 Hz real-time control loop
- Online trajectory generation for smooth motion
- RPC interface for safe client interaction

Sources: [README.md:22-24](), [base_controller.py:1-9]()

## 2. Hardware Architecture

The mobile base consists of four powered caster assemblies arranged symmetrically. Each caster includes:
- A steering motor (TalonFX) that controls the caster's orientation
- A drive motor (TalonFX) that powers the wheel
- A CANCoder absolute encoder that tracks the caster's orientation

The caster placement is defined by position vectors relative to the base center. These offset vectors (h_x and h_y) determine the kinematic properties of the mobile base.

```mermaid
graph TD
    subgraph "Mobile Base"
        BaseCenter[("Base Center<br>(0, 0)")]
        
        subgraph "Caster 1"
            C1[("Caster 1")]
            S1["Steer Motor<br>(TalonFX)"]
            D1["Drive Motor<br>(TalonFX)"]
            E1["CANCoder"]
        end
        
        subgraph "Caster 2"
            C2[("Caster 2")]
            S2["Steer Motor<br>(TalonFX)"]
            D2["Drive Motor<br>(TalonFX)"]
            E2["CANCoder"]
        end
        
        subgraph "Caster 3"
            C3[("Caster 3")]
            S3["Steer Motor<br>(TalonFX)"]
            D3["Drive Motor<br>(TalonFX)"]
            E3["CANCoder"]
        end
        
        subgraph "Caster 4"
            C4[("Caster 4")]
            S4["Steer Motor<br>(TalonFX)"]
            D4["Drive Motor<br>(TalonFX)"]
            E4["CANCoder"]
        end
        
        BaseCenter --- C1
        BaseCenter --- C2
        BaseCenter --- C3
        BaseCenter --- C4
        
        C1 --- S1
        C1 --- D1
        C1 --- E1
        
        C2 --- S2
        C2 --- D2
        C2 --- E2
        
        C3 --- S3
        C3 --- D3
        C3 --- E3
        
        C4 --- S4
        C4 --- D4
        C4 --- E4
    end

    style BaseCenter fill:#f9f,stroke:#333,stroke-width:2px
```

Diagram: Mobile Base Hardware Components

Sources: [base_controller.py:39-40](), [base_controller.py:43-52](), [base_controller.py:55-108](), [base_controller.py:109-156]()

### 2.1 Caster Geometry Parameters

The kinematics of the mobile base are defined by several key geometric parameters:

| Parameter | Description | Value |
|-----------|-------------|-------|
| `h_x`, `h_y` | Caster position vectors relative to base center | Defined in constants.py |
| `b_x` | Caster offset (distance from steering axis to wheel contact point) | -0.014008 m |
| `b_y` | Lateral caster offset | -0.003753 m |
| `r` | Wheel radius | 0.0508 m |
| `N_s` | Steer gear ratio | 32.0/15.0 * 60.0/10.0 |
| `N_r1` | Drive gear ratio (1st stage) | 50.0/14.0 |
| `N_r2` | Drive gear ratio (2nd stage) | 19.0/25.0 |
| `N_w` | Wheel gear ratio | 45.0/15.0 |

These parameters are used in kinematic calculations to convert between operational space velocities and joint velocities.

Sources: [base_controller.py:43-52]()

## 3. Controller Design

The mobile base controller (`Vehicle` class) operates at 250 Hz (4 ms period) to ensure responsive and accurate control. It handles the complex kinematics of converting operational space commands (x, y, θ) to individual motor velocities.

```mermaid
flowchart TD
    subgraph "Vehicle Controller"
        CommandInput["Command Input<br>(Position/Velocity)"]
        OTG["Online Trajectory Generator<br>(Ruckig)"]
        KinematicModel["Kinematic Model<br>(C Matrix)"]
        MotorControl["Motor Control<br>(TalonFX VelocityTorqueCurrentFOC)"]
        StateEstimation["State Estimation<br>(Odometry)"]
    end
    
    subgraph "Hardware"
        SteerMotors["Steer Motors<br>(TalonFX)"]
        DriveMotors["Drive Motors<br>(TalonFX)"]
        Encoders["Encoders<br>(CANCoder)"]
    end
    
    CommandInput --> OTG
    OTG --> KinematicModel
    KinematicModel --> MotorControl
    MotorControl --> SteerMotors
    MotorControl --> DriveMotors
    
    SteerMotors --> Encoders
    DriveMotors --> Encoders
    Encoders --> StateEstimation
    StateEstimation --> OTG
```

Diagram: Mobile Base Control Architecture

Sources: [base_controller.py:157-166](), [base_controller.py:167-228](), [base_controller.py:229-274](), [base_controller.py:275-392]()

### 3.1 Control Loop

The control loop performs the following operations in sequence:
1. Updates the robot state based on encoder readings
2. Processes new commands from the command queue
3. Updates the online trajectory generator (OTG)
4. Computes desired joint velocities
5. Sends velocity commands to the motors

The loop runs in a dedicated real-time thread to minimize latency and jitter, which are crucial for smooth motion.

Sources: [base_controller.py:275-392]()

### 3.2 Kinematics

The controller uses a kinematics model to convert between operational space velocities (global x, y, θ) and joint velocities (steer and drive). This involves:

1. Updating the C matrix that relates operational space velocities to joint velocities
2. Converting global frame commands to the robot's local frame
3. Computing odometry based on joint velocities and the current state

```mermaid
graph LR
    subgraph "Operational Space"
        XYTheta["(x, y, θ)<br>Cartesian Pose"]
        dXYTheta["(dx, dy, dθ)<br>Cartesian Velocity"]
    end
    
    subgraph "Joint Space"
        q["q<br>Joint Positions<br>(Steer Angles, Drive Positions)"]
        dq["dq<br>Joint Velocities<br>(Steer, Drive)"]
    end
    
    subgraph "Matrices"
        C["C Matrix<br>Operational to Joint Mapping"]
        C_pinv["C_pinv Matrix<br>Joint to Operational Mapping"]
    end
    
    dXYTheta -- "Forward Kinematics<br>dq = C * dx" --> C --> dq
    dq -- "Inverse Kinematics<br>dx = C_pinv * dq" --> C_pinv --> dXYTheta
    
    dq -- "Integration" --> q
    dXYTheta -- "Integration" --> XYTheta
```

Diagram: Mobile Base Kinematics

Sources: [base_controller.py:229-274](), [base_controller.py:275-392]()

### 3.3 Online Trajectory Generation

The controller uses the Ruckig library for online trajectory generation (OTG) to ensure smooth motion. The OTG:
- Takes into account velocity and acceleration limits
- Ensures continuous acceleration profiles
- Handles both position and velocity control modes
- Performs computations in the global reference frame

Sources: [base_controller.py:210-217](), [base_controller.py:329-360]()

## 4. Command Interface

The mobile base provides two primary control modes: position control and velocity control.

### 4.1 Position Control

Position control commands the base to move to a specific global pose (x, y, θ). The controller generates a smooth trajectory to reach the target position while respecting velocity and acceleration limits.

```python
# Example of position control
vehicle.set_target_position(np.array([0.5, 0.0, 0.0]))  # Move to x=0.5, y=0, θ=0
```

Sources: [base_controller.py:332-335](), [base_controller.py:406-407]()

### 4.2 Velocity Control

Velocity control sets the desired velocity of the base (dx, dy, dθ). Velocity commands can be specified in either:

- Global frame: Velocities relative to the world coordinate system
- Local frame: Velocities relative to the robot's current orientation

```python
# Example of global frame velocity control
vehicle.set_target_velocity(np.array([0.25, 0.0, 0.0]), frame='global')  # Move 0.25 m/s eastward

# Example of local frame velocity control
vehicle.set_target_velocity(np.array([0.25, 0.0, 0.0]), frame='local')  # Move 0.25 m/s forward
```

Sources: [base_controller.py:325-330](), [base_controller.py:403-404]()

## 5. Safety Features

The mobile base includes several safety features to prevent damage to the robot and its surroundings:

1. **Torque Current Limits**: The controller limits the maximum torque current that can be sent to the motors:
   - 40A for steer motors
   - 10A for drive motors

2. **Command Timeout**: If no commands are received for 250ms, the base automatically holds its current position.

3. **Caster Flip Protection**: During high-speed caster reorientations, the controller temporarily reduces speed to prevent mechanical stress.

4. **Real-time Process Priority**: The control loop runs with real-time scheduling priority to minimize jitter.

Sources: [base_controller.py:84-88](), [base_controller.py:341-346](), [base_controller.py:349-354](), [base_controller.py:289-292]()

## 6. RPC Interface (BaseServer)

For safety and performance reasons, the base controller runs in an isolated real-time process. External clients interact with it through an RPC interface provided by `BaseServer`. This ensures that non-real-time client code doesn't interfere with the critical timing of the control loop.

```mermaid
graph TD
    subgraph "Client Applications"
        Teleop["Phone/Gamepad Teleop"]
        Policy["Policy Inference"]
        Custom["Custom Applications"]
    end
    
    subgraph "RPC Layer"
        BaseManager["BaseManager<br>(RPC Manager)"]
        BaseProxy["Base Proxy<br>(Client Side)"]
    end
    
    subgraph "Real-time Process"
        BaseServer["BaseServer<br>(Server Process)"]
        Vehicle["Vehicle Controller<br>(Real-time Loop)"]
    end
    
    subgraph "Hardware"
        Motors["TalonFX Motors"]
        Encoders["CANCoder Encoders"]
    end
    
    Teleop --> BaseManager
    Policy --> BaseManager
    Custom --> BaseManager
    
    BaseManager --> BaseProxy
    BaseProxy --> BaseServer
    BaseServer --> Vehicle
    Vehicle --> Motors
    Vehicle --> Encoders
    Encoders --> Vehicle
```

Diagram: Base RPC Interface Architecture

Sources: [README.md:575-610]()

### 6.1 Using the RPC Interface

To control the mobile base from external code:

1. Connect to the `BaseManager` RPC interface
2. Obtain a proxy to the `Base` object
3. Send commands via the proxy methods

```python
# Example of using the RPC interface
from base_server import BaseManager
from constants import BASE_RPC_HOST, BASE_RPC_PORT, RPC_AUTHKEY

# Connect to the RPC server
manager = BaseManager(address=(BASE_RPC_HOST, BASE_RPC_PORT), authkey=RPC_AUTHKEY)
manager.connect()
base = manager.Base()

# Reset the base
base.reset()

# Send a command
base.execute_action({'base_pose': np.array([0.0, 0.0, 3.14])})

# Get the current state
state = base.get_state()
print(state)

# Close the connection when done
base.close()
```

Sources: [README.md:590-610]()

## 7. Troubleshooting

Common issues with the mobile base and their solutions:

1. **Loud buzzing noises**: Usually indicates jitter in the control loop. Ensure the controller is running with real-time priority and no CPU-intensive processes are competing for resources.

2. **Inaccurate odometry**: Make sure encoder offsets are properly calibrated. The `get_encoder_offsets()` method can help with this.

3. **Jerky motion**: Check if the maximum velocity and acceleration values are set appropriately for the robot's hardware capabilities.

Sources: [README.md:73-86](), [base_controller.py:414-416]()

---

# Page: Robotic Arm

# Robotic Arm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [arm_controller.py](arm_controller.py)

</details>



This document describes the robotic arm component of the TidyBot2 system, focusing on its hardware specifications, control system, and integration with the overall robot architecture. The robotic arm provides manipulation capabilities, allowing the robot to interact with objects in its environment.

For information about the mobile base that carries the arm, see [Mobile Base](#3.1).

## 1. Hardware Specifications

The TidyBot2 system is designed to be arm-agnostic, though the primary implementation uses a Kinova Gen3 7DOF robotic arm. This arm was selected for its capabilities and compatibility with the system architecture.

Key specifications of the Kinova Gen3 arm:
- 7 degrees of freedom (7DOF)
- Payload capacity: 2 kg
- Reach: 902 mm
- Built-in wrist camera
- Integrated gripper
- Joint torque sensing capabilities

The arm attaches to the mobile base to create a complete mobile manipulation platform.

Sources: [README.md:3-13]()

## 2. Control System Architecture

The arm control system in TidyBot2 follows a layered architecture that separates real-time control processes from higher-level interfaces.

```mermaid
graph TD
    subgraph "Higher-Level Interfaces"
        PolicyClient["Policy Client"]
        TeleopClient["Teleop Client"]
    end
    
    subgraph "RPC Layer"
        ArmServer["ArmServer"]
    end
    
    subgraph "Control Layer"
        JointController["JointCompliantController"]
        IKSolver["IKSolver"]
    end
    
    subgraph "Hardware Interface"
        TorqueControl["TorqueControlledArm"]
        KinovaAPI["Kinova API"]
    end
    
    PolicyClient --> ArmServer
    TeleopClient --> ArmServer
    ArmServer --> JointController
    ArmServer --> IKSolver
    JointController --> TorqueControl
    IKSolver --> JointController
    TorqueControl --> KinovaAPI
```

**Diagram: Arm Control System Architecture**

The system uses:
- **RPC Server**: Isolates real-time control from higher-level processes
- **Joint Compliant Controller**: Provides smooth motion with online trajectory generation
- **Inverse Kinematics Solver**: Translates positional commands to joint angles
- **Torque Controlled Arm**: Interfaces with the Kinova hardware API

Sources: [README.md:736-745](), [arm_controller.py:1-7]()

## 3. Joint Compliant Controller

The arm uses a joint space compliant controller adapted from Cornell EmPRISE Lab's open-source controller.

### 3.1 Control Algorithm

The controller implements a sophisticated control scheme with these key features:

```mermaid
flowchart LR
    subgraph "Input"
        TargetPos["Target Position"]
        TargetVel["Target Velocity"]
    end

    subgraph "Trajectory Generation"
        OTG["Online Trajectory\nGeneration (Ruckig)"]
    end

    subgraph "Control Computation"
        NomPlant["Nominal Motor Plant"]
        TaskTorque["Task Torque"]
        FrictionComp["Friction Compensation"]
        FinalTorque["Final Torque Command"]
    end

    subgraph "Feedback"
        JointSensors["Joint Sensors"]
        TorqueFilter["Torque Low-Pass Filter"]
    end

    TargetPos --> OTG
    TargetVel --> OTG
    OTG --> TaskTorque
    JointSensors --> TorqueFilter
    TorqueFilter --> NomPlant
    TaskTorque --> NomPlant
    NomPlant --> FrictionComp
    FrictionComp --> FinalTorque
    FinalTorque --> JointSensors
```

**Diagram: Joint Compliant Control Flow**

Key components of the controller:
1. **Online Trajectory Generation**: Uses the Ruckig library to generate smooth trajectories in real-time
2. **Torque Control**: Computes joint torques to achieve desired positions while maintaining compliance
3. **Gravity Compensation**: Automatically compensates for gravitational forces on the arm
4. **Friction Compensation**: Reduces the effects of friction for smooth motion

Sources: [arm_controller.py:14-131]()

### 3.2 Controller Parameters

The controller uses several gain matrices for different aspects of the control algorithm:

| Parameter | Description | Purpose |
|-----------|-------------|---------|
| `K_r` | Robot stiffness matrix | Models the arm's physical stiffness |
| `K_l` | Leaking gains | Controls compliance behavior |
| `K_lp` | Leaking position gains | Fine-tunes position compliance |
| `K_p` | Position gains | Controls position tracking accuracy |
| `K_d` | Velocity damping | Prevents oscillations |

Sources: [arm_controller.py:15-23]()

## 4. Control Interfaces

The robotic arm can be controlled through different interfaces, depending on the requirements.

### 4.1 RPC Server Interface

The preferred method for controlling the arm is through the RPC server interface, which runs the controller in an isolated real-time process.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant ArmManager as "ArmManager"
    participant ArmServer as "Arm RPC Server"
    participant Arm as "TorqueControlledArm"
    
    Client->>ArmManager: Connect to server
    ArmManager->>ArmServer: Establish connection
    Client->>ArmManager: arm.reset()
    ArmManager->>ArmServer: Reset arm
    ArmServer->>Arm: Execute reset
    
    loop Control Loop
        Client->>ArmManager: arm.execute_action(action)
        ArmManager->>ArmServer: Forward action
        ArmServer->>Arm: Execute real-time control
        Arm-->>ArmServer: Return state
        ArmServer-->>ArmManager: Return state
        ArmManager-->>Client: Return state
    end
    
    Client->>ArmManager: arm.close()
    ArmManager->>ArmServer: Close connection
    ArmServer->>Arm: Disconnect
```

**Diagram: Arm RPC Server Communication Flow**

Sources: [README.md:742-780]()

### 4.2 Direct Control Interface

For advanced applications, the arm can also be controlled directly through the `TorqueControlledArm` class and `JointCompliantController`, though this is not recommended for most use cases.

Key interfaces include:
- **Gravity Compensation**: Simple mode allowing the arm to be manually positioned
- **Joint Compliance**: Position control with compliant behavior
- **High-Level Commands**: Direct commands like `home()` and `close_gripper()`

Sources: [README.md:784-848]()

## 5. Trajectory Generation

The arm controller uses the Ruckig library for online trajectory generation, which ensures smooth motion between target positions.

```mermaid
flowchart TD
    subgraph "Input Parameters"
        CurrentPos["Current Position"]
        CurrentVel["Current Velocity"]
        TargetPos["Target Position"]
        TargetVel["Target Velocity"]
        Constraints["Velocity/Acceleration\nConstraints"]
    end

    subgraph "Ruckig OTG"
        Update["OTG Update Loop"]
    end

    subgraph "Output"
        NewPos["New Position"]
        NewVel["New Velocity"]
    end

    CurrentPos --> Update
    CurrentVel --> Update
    TargetPos --> Update
    TargetVel --> Update
    Constraints --> Update
    Update --> NewPos
    Update --> NewVel
```

**Diagram: Online Trajectory Generation Process**

The trajectory generator:
- Respects joint velocity and acceleration limits
- Provides smooth motion profiles
- Updates in real-time (1000Hz update rate)
- Handles trajectory interruptions gracefully

Sources: [arm_controller.py:66-102]()

## 6. Integration with TidyBot2 System

The robotic arm is tightly integrated with other components of the TidyBot2 system.

```mermaid
graph TD
    subgraph "Policy System"
        DiffPolicy["Diffusion Policy"]
        RemotePolicy["Remote Policy Client"]
    end
    
    subgraph "Observation System"
        WristCamera["Wrist Camera"]
        JointStates["Joint States"]
    end
    
    subgraph "Control System"
        ArmRPC["Arm RPC Server"]
        ArmController["Arm Controller"]
    end
    
    subgraph "User Interface"
        PhoneTeleop["Phone Teleoperation"]
        GamepadTeleop["Gamepad Teleoperation"]
    end
    
    DiffPolicy --> RemotePolicy
    RemotePolicy --> ArmRPC
    WristCamera --> DiffPolicy
    JointStates --> DiffPolicy
    ArmRPC --> ArmController
    PhoneTeleop --> ArmRPC
    GamepadTeleop --> ArmRPC
    WristCamera --> PhoneTeleop
```

**Diagram: Arm Integration with TidyBot2 System**

Key integration points:
1. **Wrist Camera**: Provides visual feedback for manipulation tasks
2. **Teleop Interface**: Allows direct control through phone or gamepad
3. **Policy System**: Enables learned control through diffusion policy
4. **Mobile Base**: Coordinates movements between base and arm for mobile manipulation

Sources: [README.md:19-91]()

## 7. Usage Examples

### 7.1 Basic Arm Control via RPC

To control the arm via the RPC server, you first need to start the server and then connect to it:

```python
# On the mini PC
python arm_server.py

# In your client code
from arm_server import ArmManager
from constants import ARM_RPC_HOST, ARM_RPC_PORT, RPC_AUTHKEY

manager = ArmManager(address=(ARM_RPC_HOST, ARM_RPC_PORT), authkey=RPC_AUTHKEY)
manager.connect()
arm = manager.Arm()

# Reset the arm
arm.reset()

# Execute an action
arm.execute_action({
    'arm_pos': np.array([0.135, 0.002, 0.211]),  # Position in meters
    'arm_quat': np.array([0.706, 0.707, 0.029, 0.029]),  # Orientation as quaternion
    'gripper_pos': np.zeros(1),  # Gripper position (0: closed, 1: open)
})

# Close the connection when done
arm.close()
```

Sources: [README.md:754-780]()

### 7.2 Pre-Defined Movement Patterns

The arm controller includes pre-defined movement patterns that can be useful for testing or simple manipulation tasks:

1. **Retract Position**: Moves the arm to a tucked position
2. **Circle Pattern**: Moves the end-effector in a circular trajectory

These patterns can be executed by providing the appropriate command function to the controller thread.

Sources: [arm_controller.py:133-160]()

## 8. Safety Considerations

The joint compliant controller provides several safety features:

1. **Command Timeout**: If no commands are received for 250ms, the arm maintains its current position
2. **Automatic Trajectory Generation**: Ensures smooth transitions between positions
3. **Joint Limits**: Respects joint velocity and acceleration limits
4. **Compliant Behavior**: Yields to external forces to prevent damage

Sources: [arm_controller.py:92-96]()

---

# Page: Cameras

# Cameras

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [cameras.py](cameras.py)

</details>



## Overview

The TidyBot2 platform uses a dual-camera system for visual perception, providing essential visual feedback for both teleoperation and policy learning. This page documents the camera hardware, software architecture, and usage patterns within the TidyBot2 system.

The camera system consists of two cameras:
1. A Logitech C930e camera mounted on the mobile base
2. A Kinova camera with fisheye lens mounted on the robot arm's wrist

These cameras enable the robot to observe its environment from different perspectives, which is critical for both human teleoperation and learned policies.

## Camera System Architecture

### Physical Configuration

```mermaid
graph TD
    subgraph "Robot Hardware"
        Base["Mobile Base"]
        Arm["Kinova Arm"]
        
        BaseCamera["LogitechCamera<br>(C930e)<br>640x360 resolution"]
        WristCamera["KinovaCamera<br>with fisheye lens<br>640x480 resolution"]
        
        Base --- BaseCamera
        Arm --- WristCamera
    end
    
    subgraph "Processing"
        MiniPC["Mini PC"]
        BaseCamera --> MiniPC
        WristCamera --> MiniPC
    end
    
    subgraph "Consumers"
        Teleop["Phone Teleoperation"]
        Policy["Policy Inference"]
        DataCollection["Episode Recording"]
        
        MiniPC --> Teleop
        MiniPC --> Policy
        MiniPC --> DataCollection
    end
```

Sources: [cameras.py:38-68](), [cameras.py:88-151](), [README.md:828-886]()

### Software Architecture

```mermaid
classDiagram
    class Camera {
        -image
        -last_read_time
        -cap
        +camera_worker()
        +get_image()
        +close()
    }
    
    class LogitechCamera {
        -frame_width
        -frame_height
        -focus
        +__init__(serial, frame_width, frame_height, focus)
        +get_cap(serial)
    }
    
    class KinovaCamera {
        +__init__()
        +apply_camera_settings()
    }
    
    Camera <|-- LogitechCamera
    Camera <|-- KinovaCamera
    
    note for Camera "Base class handling\nthreaded frame capture"
    note for LogitechCamera "USB webcam\nwith manual focus"
    note for KinovaCamera "RTSP stream with\nKortex API integration"
```

Sources: [cameras.py:14-36](), [cameras.py:38-68](), [cameras.py:88-151]()

## Camera Base Class

The `Camera` class provides the common functionality for both camera types:

- Implements a background thread that captures frames at 30 fps
- Stores the most recent frame in memory
- Converts images from BGR (OpenCV default) to RGB format
- Provides methods to retrieve images and close the camera

The key feature of this design is the threaded capture loop that continuously reads frames from the camera without blocking the main application. This ensures that the latest frame is always available when requested by the teleoperation interface or policy system.

```python
def get_image(self):
    return self.image
```

Sources: [cameras.py:14-36]()

## Base Camera (Logitech)

The Logitech C930e webcam serves as the base camera, providing a wide-angle view of the environment in front of the robot. This camera is particularly useful for navigating the robot and observing the broader scene.

### Configuration Details

- Resolution: 640x360 pixels
- Frame format: MJPG (for better performance)
- Buffer size: 1 (to minimize latency)
- Focus: Fixed (autofocus disabled for consistency)

The camera is accessed using its serial number to ensure the correct device is used even if multiple USB cameras are connected.

### Initialization Process

1. Open the camera device using its serial number
2. Configure resolution, format, and buffer settings
3. Disable autofocus and set fixed focus
4. Validate all settings to ensure they were properly applied
5. Start the background thread for continuous frame capture

Sources: [cameras.py:38-68]()

## Wrist Camera (Kinova)

The Kinova camera is integrated into the wrist of the robotic arm and provides a close-up view of the gripper and objects being manipulated. It uses a fisheye lens to maximize the field of view.

### Configuration Details

- Resolution: 640x480 pixels
- Frame rate: 30 fps
- Bit rate: 10 Mbps
- Focus: Manual (set to infinity)

### Connection and Setup

The wrist camera stream is accessed via RTSP using GStreamer with specific parameters to minimize latency:

```
rtspsrc location=rtsp://192.168.1.10/color latency=0 ! decodebin ! videoconvert ! appsink sync=false max-buffers=1 drop=true
```

This configuration is crucial for reducing latency in the video stream. The `max-buffers=1` and `drop=true` parameters ensure that old frames are discarded when new ones arrive, preventing buffer buildup and resulting latency.

### Fisheye Lens Validation

The system includes functionality to verify that the fisheye lens is properly centered on the camera:

1. The `find_fisheye_center` function uses OpenCV to detect the circular edge of the fisheye lens
2. The `check_fisheye_centered` function verifies that the detected circle is properly centered
3. If the lens is off-center (e.g., after being bumped), an exception is raised

Sources: [cameras.py:70-87](), [cameras.py:88-151]()

## Camera Integration with System

The cameras are integrated with several components of the TidyBot2 system:

```mermaid
flowchart TD
    subgraph "Camera System"
        BC["LogitechCamera<br>(Base)"]
        WC["KinovaCamera<br>(Wrist)"]
    end
    
    subgraph "Environment Classes"
        RE["RealEnv"]
        ME["MujocoEnv"]
    end
    
    subgraph "User Interfaces"
        PT["PhoneTeleop"]
    end
    
    subgraph "Policy Components"
        PS["PolicyServer"]
        RP["RemotePolicy"]
    end
    
    subgraph "Data Storage"
        ER["EpisodeRecorder"]
    end
    
    BC --> RE
    WC --> RE
    RE --> PT
    RE --> RP
    
    ME --> PT
    ME --> RP
    
    PT --> ER
    ER --> "HDF5 Dataset"
```

Sources: [README.md:58-70](), [README.md:137-197]()

## Usage Examples

### Basic Camera Access

To capture images from both cameras:

```python
from cameras import LogitechCamera, KinovaCamera
from constants import BASE_CAMERA_SERIAL

# Initialize cameras
base_camera = LogitechCamera(BASE_CAMERA_SERIAL)
wrist_camera = KinovaCamera()

# Get images
base_image = base_camera.get_image()
wrist_image = wrist_camera.get_image()

# Clean up
base_camera.close()
wrist_camera.close()
```

### Continuous Image Display

For debugging or visualization purposes:

```python
import cv2 as cv
from cameras import LogitechCamera, KinovaCamera
from constants import BASE_CAMERA_SERIAL

base_camera = LogitechCamera(BASE_CAMERA_SERIAL)
wrist_camera = KinovaCamera()

try:
    while True:
        base_image = base_camera.get_image()
        wrist_image = wrist_camera.get_image()
        
        if base_image is not None and wrist_image is not None:
            cv.imshow('Base Camera', cv.cvtColor(base_image, cv.COLOR_RGB2BGR))
            cv.imshow('Wrist Camera', cv.cvtColor(wrist_image, cv.COLOR_RGB2BGR))
            
        if cv.waitKey(1) == 27:  # ESC key
            break
finally:
    base_camera.close()
    wrist_camera.close()
    cv.destroyAllWindows()
```

Sources: [cameras.py:152-172](), [README.md:850-886]()

## Technical Considerations

### Latency Management

Both cameras implement specific techniques to minimize latency:

1. **Base Camera**:
   - Using MJPG format rather than raw formats
   - Setting buffer size to 1
   - Reading frames at a controlled rate (30 fps)

2. **Wrist Camera**:
   - Using GStreamer with specific latency-minimizing parameters
   - Applying camera settings in a separate thread to avoid blocking
   - Disabling autofocus to prevent focus hunting

### OpenCV Integration

The camera system requires OpenCV with GStreamer support for the wrist camera:

```python
# GStreamer video capture
self.cap = cv.VideoCapture('rtspsrc location=rtsp://192.168.1.10/color latency=0 ! decodebin ! videoconvert ! appsink sync=false max-buffers=1 drop=true', cv.CAP_GSTREAMER)
```

If OpenCV was not built with GStreamer support, an alternative (higher-latency) approach using FFMPEG is provided:

```python
# Alternative approach with higher latency
# self.cap = cv.VideoCapture('rtsp://192.168.1.10/color', cv.CAP_FFMPEG)
```

Sources: [cameras.py:91-94]()

## Troubleshooting

### Common Issues

1. **Missing Base Camera**:
   - Verify the camera is properly connected via USB
   - Check that the serial number in `BASE_CAMERA_SERIAL` matches your device
   - Ensure proper permissions for accessing USB devices

2. **Wrist Camera Connection Failures**:
   - Verify the robot arm is powered on and network connection is established
   - Ensure OpenCV is built with GStreamer support
   - Check that the camera IP address (192.168.1.10) is correct for your setup

3. **Fisheye Lens Misalignment**:
   - If the system reports the fisheye lens is off-center, carefully check the physical lens attachment
   - Avoid bumping or touching the fisheye lens during operation

4. **High Latency Issues**:
   - Verify that GStreamer parameters are correctly set for the wrist camera
   - Ensure buffer size is set to 1 for the base camera
   - Check system load to ensure sufficient processing power for image handling

Sources: [cameras.py:91-94](), [cameras.py:104-107]()

## Integration with Policy Learning

The camera images from both cameras are critical components of the observation space used for policy learning. During policy training and inference, these images are processed as follows:

1. Images are captured at 30 fps by the background threads
2. When `get_obs()` is called, the latest images are included in the observation dictionary
3. During teleoperation, these observations are recorded for imitation learning
4. During policy inference, the images are passed to the diffusion policy model to generate actions

The observation dictionary format includes:

```python
obs = {
    'base_image': base_camera.get_image(),     # RGB image (640, 360, 3)
    'wrist_image': wrist_camera.get_image(),   # RGB image (640, 480, 3)
    'base_pose': [...],                        # Robot base position (x, y, θ)
    'arm_pos': [...],                          # End-effector position
    'arm_quat': [...],                         # End-effector orientation
    'gripper_pos': [...]                       # Gripper position
}
```

Sources: [README.md:302-324](), [README.md:542-557]()

---

# Page: Software Components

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

# Page: Base Control System

# Base Control System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base_controller.py](base_controller.py)
- [base_server.py](base_server.py)

</details>



## Purpose and Scope

The Base Control System provides real-time control for TidyBot2's holonomic mobile base with four independently steerable and drivable casters. This system handles low-level motor control, kinematics calculations, odometry, and trajectory generation to ensure smooth and precise movement of the robot base. For information about the arm control system, see [Arm Control System](#4.2).

Sources: [base_controller.py:1-19](), [base_server.py:1-10]()

## System Architecture

### Class Structure and Component Relationships

```mermaid
classDiagram
    class "Vehicle" {
        -casters: List[Caster]
        -x: np.array (x,y,θ)
        -dx: np.array
        -otg: Ruckig
        -C: np.array (C matrix)
        +start_control()
        +stop_control()
        +set_target_velocity()
        +set_target_position()
    }
    
    class "Caster" {
        -steer_motor: Motor
        -drive_motor: Motor
        -cancoder: CANcoder
        +get_positions()
        +get_velocities()
        +set_velocities()
    }
    
    class "Motor" {
        -fx: TalonFX
        -is_steer: bool
        +get_position()
        +get_velocity()
        +set_velocity()
        +set_neutral()
    }
    
    class "Base" {
        -vehicle: Vehicle
        +reset()
        +execute_action()
        +get_state()
        +close()
    }
    
    class "BaseManager" {
        +register('Base', Base)
    }
    
    Vehicle "1" *-- "4" Caster : contains
    Caster "1" *-- "2" Motor : contains
    Base "1" *-- "1" Vehicle : contains
    BaseManager "1" --* "1" Base : registers
```

The Base Control System is organized into two main modules:
1. **Base Controller**: Implements real-time control for the mobile base
2. **Base Server**: Provides RPC interface for external communication

Sources: [base_controller.py:157-166](), [base_controller.py:39-53](), [base_controller.py:55-108](), [base_controller.py:109-156](), [base_server.py:16-42](), [base_server.py:48-51]()

### Control Flow

```mermaid
flowchart TD
    subgraph "RPC Layer (Non-Real-Time)"
        ExtProcess["External Process"]
        BaseServer["Base Server"]
        BaseClass["Base Class"]
    end
    
    subgraph "Control Layer (Real-Time)"
        Vehicle["Vehicle Class"]
        CommandQueue["Command Queue"]
        ControlLoop["Control Loop Thread"]
        TrajectoryGen["Online Trajectory Generation"]
        Kinematics["Kinematics Calculations"]
    end
    
    subgraph "Hardware Layer"
        Casters["Casters (×4)"]
        SteerMotors["Steer Motors (×4)"]
        DriveMotors["Drive Motors (×4)"]
        CANcoders["CANcoders (×4)"]
    end
    
    ExtProcess -->|"RPC Calls"| BaseServer
    BaseServer -->|"Method Calls"| BaseClass
    BaseClass -->|"Actions"| Vehicle
    
    Vehicle -->|"Enqueues Commands"| CommandQueue
    CommandQueue -->|"Commands"| ControlLoop
    ControlLoop -->|"Target States"| TrajectoryGen
    TrajectoryGen -->|"Desired Velocities"| Kinematics
    Kinematics -->|"Joint Velocities"| Casters
    
    Casters -->|"Motor Commands"| SteerMotors
    Casters -->|"Motor Commands"| DriveMotors
    Casters -->|"Position Feedback"| CANcoders
    
    SteerMotors -->|"Feedback"| ControlLoop
    DriveMotors -->|"Feedback"| ControlLoop
    CANcoders -->|"Feedback"| ControlLoop
    
    ControlLoop -->|"State Updates"| Vehicle
    Vehicle -->|"State Information"| BaseClass
    BaseClass -->|"State Data"| BaseServer
    BaseServer -->|"RPC Responses"| ExtProcess
```

The control system uses a tiered architecture to separate real-time control processes from higher-level commands. Commands flow from external processes through the RPC interface to the Vehicle controller, which processes them in a real-time control loop.

Sources: [base_controller.py:287-392](), [base_server.py:36-41]()

## Hardware Control

### Motors and Encoders

The Base Control System manages 8 motors (4 steer motors and 4 drive motors) using the Phoenix 6 library with TalonFX motor controllers:

| Motor Type | Quantity | Purpose | Configuration |
|------------|----------|---------|---------------|
| Steer      | 4        | Controls the angular position of each caster | Velocity control mode with FOC, k_p=5.0, k_d=0.1 |
| Drive      | 4        | Controls the rotation of each wheel | Velocity control mode with FOC, k_p=5.0, k_d=0.0 |

Position feedback is provided by:
- TalonFX built-in encoders for drive and steer motor positions
- CANcoder absolute encoders for precise caster steering angle

Sources: [base_controller.py:55-108](), [base_controller.py:109-156](), [base_controller.py:81-88]()

### Safety Features

The system implements several safety measures to prevent hardware damage:

1. **Torque Current Limits**
   - Steer motors: 40 A peak torque current
   - Drive motors: 10 A peak torque current

2. **Command Timeout**
   - Motors are set to neutral if no commands are received for 2.5 × POLICY_CONTROL_PERIOD

3. **Speed Reduction During Caster Flip**
   - Automatically slows down when steer joint speed exceeds 720°/s

Sources: [base_controller.py:85-88](), [base_controller.py:341-346](), [base_controller.py:349-354]()

## Kinematics and Odometry

### Holonomic Drive System

```mermaid
graph TD
    subgraph "Caster Configuration"
        BaseFrame["Base Frame"]
        Caster1["Caster 1\nb_x=-0.014m\nb_y=-0.004m"]
        Caster2["Caster 2\nb_x=-0.014m\nb_y=-0.004m"]
        Caster3["Caster 3\nb_x=-0.014m\nb_y=-0.004m"]
        Caster4["Caster 4\nb_x=-0.014m\nb_y=-0.004m"]
        
        BaseFrame --- Caster1
        BaseFrame --- Caster2
        BaseFrame --- Caster3
        BaseFrame --- Caster4
    end
    
    subgraph "Coordinate Systems"
        GlobalFrame["Global Frame\n(x,y,θ)"]
        LocalFrame["Local Frame\n(x',y',θ')"]
        JointSpace["Joint Space\n(q₁...q₈, dq₁...dq₈)"]
    end
    
    subgraph "Kinematics Matrices"
        C_Matrix["C Matrix\nMaps Operational Velocities\nto Joint Velocities"]
        C_Pinv["C⁺ Matrix\nMaps Joint Velocities\nto Operational Velocities"]
    end
    
    GlobalFrame <-->|"R (Rotation Matrix)"| LocalFrame
    LocalFrame <-->|"C Matrix"| JointSpace
    JointSpace <-->|"C⁺ Matrix"| LocalFrame
    
    C_Matrix --- C_Pinv
```

The vehicle uses a holonomic drive system with four independently steerable and drivable casters, allowing it to move in any direction and rotate in place. The kinematics model relates operational space velocities (x, y, θ) to joint space velocities (steer and drive angles).

Sources: [base_controller.py:242-262](), [base_controller.py:44-53]()

### Odometry Calculation

The system estimates the vehicle's position through these steps:

1. Read joint positions and velocities from encoders
2. Calculate the C matrix and its pseudoinverse based on current caster angles
3. Compute operational space velocities in the local frame
4. Transform local velocities to global frame using the rotation matrix
5. Integrate velocities to update the position estimate

Sources: [base_controller.py:264-273](), [base_controller.py:229-262]()

## Trajectory Generation

### Online Trajectory Generation with Ruckig

The Base Control System uses the Ruckig library for online trajectory generation, which ensures smooth acceleration-limited motion:

| Parameter | Description | Default Values |
|-----------|-------------|----------------|
| max_vel   | Maximum velocity in (x, y, θ) | (0.5, 0.5, 1.57) m/s, rad/s |
| max_accel | Maximum acceleration in (x, y, θ) | (0.25, 0.25, 0.79) m/s², rad/s² |

The system supports two control modes:
1. **Position Control**: Move to a target position with smooth acceleration
2. **Velocity Control**: Maintain a target velocity with smooth acceleration

Sources: [base_controller.py:211-218](), [base_controller.py:329-335](), [base_controller.py:167-168]()

### Control Loop Implementation

```mermaid
sequenceDiagram
    participant Ext as External Process
    participant BS as Base Server
    participant B as Base Class
    participant V as Vehicle
    participant CL as Control Loop
    participant OTG as Online Trajectory Generator
    participant M as Motors
    
    Ext->>BS: execute_action(position)
    BS->>B: execute_action(position)
    B->>V: set_target_position(position)
    V->>V: _enqueue_command(POSITION)
    
    loop Every 4ms (250Hz)
        CL->>CL: update_state()
        CL->>V: Check command_queue
        opt New command available
            V->>CL: Command from queue
            CL->>OTG: Set target position/velocity
        end
        CL->>OTG: Update trajectory
        CL->>CL: Calculate desired joint velocities
        CL->>M: Set motor velocities
    end
    
    Ext->>BS: get_state()
    BS->>B: get_state()
    B->>V: x (position)
    V->>B: Current state
    B->>BS: State information
    BS->>Ext: State response
```

The control loop runs at 250 Hz (4 ms period) and performs these steps:
1. Update the current state from sensor readings
2. Check for new commands from the queue
3. Update the trajectory generator
4. Calculate desired joint velocities
5. Send velocity commands to motors

Sources: [base_controller.py:287-392](), [base_controller.py:39-40]()

## RPC Interface

The Base Server provides a Remote Procedure Call (RPC) interface that allows external processes to interact with the Base Control System without interfering with the real-time control loop.

### Interface Methods

| Method | Parameters | Return | Description |
|--------|------------|--------|-------------|
| reset() | None | None | Initializes a new Vehicle instance and starts the control loop |
| execute_action(action) | action: dict with 'base_pose' key | None | Sets the target position for the base |
| get_state() | None | dict with 'base_pose' key | Returns the current base position |
| close() | None | None | Stops the control loop |

Sources: [base_server.py:16-47](), [base_server.py:36-41]()

### RPC Server Setup

```mermaid
flowchart TD
    Client["Client Process"]
    Manager["BaseManager\n(MPBaseManager)"]
    Server["Base Server Process"]
    Base["Base Class"]
    Vehicle["Vehicle Controller"]
    
    Client -->|"Connect to\nBASE_RPC_HOST:BASE_RPC_PORT"| Manager
    Manager -->|"register('Base', Base)"| Server
    Client -->|"manager.Base()"| Base
    Base -->|"Creates"| Vehicle
    Client -->|"base.execute_action()"| Base
    Base -->|"vehicle.set_target_position()"| Vehicle
    Vehicle -->|"Updates state"| Base
    Base -->|"Returns state"| Client
```

The Base Server uses Python's multiprocessing.managers module to provide RPC access to the Base class, which acts as a proxy for the Vehicle controller.

Sources: [base_server.py:48-57](), [base_server.py:16-47]()

## Performance Considerations

### Real-Time Control

The Base Control System uses several techniques to maintain real-time performance:

1. **Dedicated control thread** running at 250 Hz (4 ms period)
2. **Real-time scheduling policy** (SCHED_FIFO) with maximum priority
3. **Command queue** for thread-safe communication between RPC interface and control loop
4. **Signal latency handling** (approximately 4 ms for sensor feedback)

Sources: [base_controller.py:287-306](), [base_controller.py:38-40](), [base_controller.py:229-231]()

### Configuration Considerations

When tuning the Base Control System, these parameters can be adjusted:

1. **Velocity and acceleration limits** - affects how quickly the base can move
2. **Control loop frequency** - higher frequencies provide better responsiveness but require more processing power
3. **PID gains** - affects how the motors respond to commands
4. **Torque current limits** - affects maximum force output and safety

Sources: [base_controller.py:167-168](), [base_controller.py:39-40](), [base_controller.py:81-82](), [base_controller.py:85-88]()

## Integration with Other Systems

The Base Control System integrates with other TidyBot2 components:

1. **Teleoperation** - Sends movement commands through the RPC interface
2. **Policy Server** - Executes learned policies through the RPC interface
3. **Arm Control System** - Coordinates with base movement for combined tasks

The separation between real-time control and higher-level logic ensures that the base can maintain smooth, responsive movement regardless of what the higher-level systems are doing.

Sources: [base_server.py:1-10](), [base_controller.py:4-16]()

---

# Page: Arm Control System

# Arm Control System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arm_controller.py](arm_controller.py)
- [arm_server.py](arm_server.py)

</details>



The Arm Control System is responsible for providing precise, compliant control of the Kinova robotic arm in the TidyBot2 platform. This system implements joint-space compliant control with online trajectory generation, enabling smooth and responsive arm movements. For information about the overall robot coordination, see [RPC Servers](#4.3), and for details on base movement, see [Base Control System](#4.1).

## Overview

The Arm Control System consists of two primary components:
1. A Joint Compliant Controller that handles real-time torque control
2. An RPC interface that allows external processes to communicate with the controller

The system is designed to maintain real-time control requirements while providing a clean, high-level interface for teleoperation and policy-based control.

```mermaid
flowchart TD
    subgraph "External Interface"
        Teleop["Teleoperation Client"]
        Policy["Policy Client"]
    end
    
    subgraph "RPC Layer"
        ArmServer["ArmManager\narm_server.py"]
        ArmClass["Arm Class\narm_server.py"]
    end
    
    subgraph "Control Layer"
        JCC["JointCompliantController\narm_controller.py"]
        IK["IKSolver\nik_solver.py"]
    end
    
    subgraph "Hardware Interface"
        KinovaArm["TorqueControlledArm\nkinova.py"]
    end
    
    Teleop --> ArmServer
    Policy --> ArmServer
    ArmServer --> ArmClass
    ArmClass --> JCC
    ArmClass --> IK
    JCC --> KinovaArm
    IK --> JCC
```

Sources: [arm_server.py:1-97](), [arm_controller.py:1-186]()

## Joint Compliant Controller

The `JointCompliantController` implements a joint-space compliant control approach based on academic research. This controller maintains smooth, stable motion while allowing for real-time trajectory adjustment.

### Controller Design

The controller uses a compliance model with feedforward dynamics compensation:

```mermaid
flowchart LR
    subgraph "Input"
        DesPos["Desired Position\nq_d"]
        DesVel["Desired Velocity\ndq_d"]
    end
    
    subgraph "Sensors"
        ActPos["Joint Positions\nq_s"]
        ActVel["Joint Velocities\ndq_s"]
        ActTorq["Joint Torques\ntau_s"]
    end
    
    subgraph "Controller Components"
        TrajGen["Online Trajectory\nGeneration (Ruckig)"]
        NomPlant["Nominal Motor Plant"]
        TorqTask["Task Torque\nComputation"]
        FrictionModel["Friction\nCompensation"]
        LPF["Low Pass Filter\nfor Torques"]
    end
    
    subgraph "Output"
        TorqCmd["Command Torques\ntau_c"]
    end
    
    Command --> TrajGen
    TrajGen --> DesPos
    TrajGen --> DesVel
    DesPos --> TorqTask
    DesVel --> TorqTask
    ActPos --> TorqTask
    ActVel --> TorqTask
    ActTorq --> LPF
    LPF --> NomPlant
    TorqTask --> NomPlant
    NomPlant --> FrictionModel
    ActPos --> FrictionModel
    ActVel --> FrictionModel
    TorqTask --> TorqCmd
    FrictionModel --> TorqCmd
```

Sources: [arm_controller.py:25-131]()

### Control Parameters

The controller is tuned with several gain matrices that determine its behavior:

| Parameter | Description | Values |
|-----------|-------------|--------|
| `K_r` | Motor parameter gains | Diagonal matrix with elements [0.3, 0.3, 0.3, 0.3, 0.18, 0.18, 0.18] |
| `K_l` | Friction parameter gains | Diagonal matrix with elements [75.0, 75.0, 75.0, 75.0, 40.0, 40.0, 40.0] |
| `K_lp` | Position friction gains | Diagonal matrix with elements [5.0, 5.0, 5.0, 5.0, 4.0, 4.0, 4.0] |
| `K_p` | Proportional gains | Diagonal matrix with elements [100.0, 100.0, 100.0, 100.0, 50.0, 50.0, 50.0] |
| `K_d` | Derivative gains | Diagonal matrix with elements [3.0, 3.0, 3.0, 3.0, 2.0, 2.0, 2.0] |
| `ALPHA` | Low-pass filter coefficient | 0.01 |
| `DT` | Control loop time step | 0.001 seconds (1kHz) |

Sources: [arm_controller.py:15-23]()

### Control Loop Implementation

The core control loop is implemented in the `control_callback` method, which executes the following steps at each iteration:

1. Initialize controller state on first call
2. Acquire sensor readings (joint positions, velocities, and torques)
3. Check for and process new commands from the command queue
4. Update the online trajectory generator (OTG) to produce smooth motion profiles
5. Compute task-specific joint torques with gravity compensation
6. Update the nominal motor plant state
7. Calculate friction compensation torques
8. Generate final torque commands and gripper position

The controller includes safety features to maintain the current pose if the command stream is disrupted for more than 2.5 times the policy control period.

Sources: [arm_controller.py:54-131]()

## Online Trajectory Generation

The arm control system uses the Ruckig library to perform online trajectory generation, which enables smooth, jerk-limited transitions between commanded positions.

```mermaid
flowchart TB
    subgraph "OTG Initialization"
        OTGInit["Initialize Ruckig\nwith Actuator Count"]
        ParamInit["Set Velocity and\nAcceleration Limits"]
    end
    
    subgraph "Trajectory Update Process"
        NewCommand["New Command\nReceived"]
        UpdateOTG["Update OTG\nInput Parameters"]
        RuckigUpdate["Ruckig.update()"]
        NewPosition["New Position\nand Velocity"]
    end
    
    subgraph "Parameters"
        MaxVel["Max Velocity:\n80° for joints 1-4\n140° for joints 5-7"]
        MaxAcc["Max Acceleration:\n240° for joints 1-4\n450° for joints 5-7"]
    end
    
    OTGInit --> ParamInit
    ParamInit --> MaxVel
    ParamInit --> MaxAcc
    NewCommand --> UpdateOTG
    UpdateOTG --> RuckigUpdate
    RuckigUpdate --> NewPosition
    NewPosition --"Feedback Loop"--> UpdateOTG
```

Sources: [arm_controller.py:65-77](), [arm_controller.py:85-102]()

## Arm RPC Interface

The arm control system provides an RPC interface through the `arm_server.py` module, which allows external processes to communicate with the low-level controller without interfering with real-time performance.

### Arm Class

The `Arm` class provides the following key methods:

| Method | Description |
|--------|-------------|
| `reset()` | Stops control, clears faults, resets the arm configuration, and restarts the controller |
| `execute_action(action)` | Takes an action dictionary with arm_pos, arm_quat, and gripper_pos; converts to joint positions and sends to the command queue |
| `get_state()` | Returns the current arm state (position, orientation, and gripper position) |
| `close()` | Gracefully stops the controller and disconnects |

Sources: [arm_server.py:20-68]()

### Inverse Kinematics Integration

The system integrates an inverse kinematics solver to convert Cartesian space commands (position and orientation) to joint space commands. This allows higher-level systems to work in task space rather than directly with joint angles.

```mermaid
flowchart LR
    subgraph "Action Input"
        CartAction["Cartesian Action\n{arm_pos, arm_quat, gripper_pos}"]
    end
    
    subgraph "Processing"
        IK["IKSolver.solve()\nConverts to Joint Space"]
        CommandQueue["Command Queue"]
    end
    
    subgraph "Controller"
        JCC["JointCompliantController\nProcesses Commands"]
    end
    
    CartAction --> IK
    IK --> CommandQueue
    CommandQueue --> JCC
```

Sources: [arm_server.py:49-51](), [arm_server.py:26]()

## RPC Server Implementation

The arm control system uses Python's multiprocessing managers to implement the RPC server functionality, allowing remote processes to interact with the arm controller.

```mermaid
flowchart TD
    subgraph "Client Process"
        RPCClient["RPC Client"]
    end
    
    subgraph "Server Process"
        MPManager["ArmManager\nMultiprocessing Manager"]
        ArmObj["Arm Object"]
    end
    
    subgraph "Controller Process"
        TCAProcess["TorqueControlledArm\nReal-time Control"]
        JCCProcess["JointCompliantController"]
    end
    
    RPCClient <--"RPC Calls"--> MPManager
    MPManager --> ArmObj
    ArmObj --"Command Queue"--> JCCProcess
    JCCProcess --"Control Callback"--> TCAProcess
```

Sources: [arm_server.py:70-79]()

## Integration with Other Systems

The Arm Control System integrates with other TidyBot2 components through the RPC interface, which standardizes communication and separates real-time control processes from higher-level control logic.

### Key Interfaces

1. **Teleoperation Interface**: Remote teleop clients send arm position, orientation, and gripper commands through the RPC interface.
2. **Policy Interface**: Trained policies can send action commands following the same action dictionary format.
3. **State Reporting**: The arm controller provides state information (position, orientation, gripper state) to external systems for feedback and policy input.

Sources: [arm_server.py:49-62]()

## Real-time Performance Considerations

The arm control system is designed with real-time control requirements in mind:

1. The low-level control loop runs at 1kHz (1ms cycle time) in its own dedicated process.
2. The RPC interface isolates non-time-sensitive operations from the real-time control loop.
3. A command queue with limited size (1) is used to prevent queueing of stale commands.
4. Safety features ensure the arm maintains its position if commands are disrupted.

Sources: [arm_controller.py:23](), [arm_server.py:1-9](), [arm_server.py:24]()

---

# Page: RPC Servers

# RPC Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [arm_server.py](arm_server.py)
- [base_server.py](base_server.py)

</details>



## Purpose and Role in TidyBot2 Architecture

The RPC (Remote Procedure Call) servers in TidyBot2 serve as critical middleware components that separate real-time control processes from higher-level components. This architectural decision is fundamental to the system's stability and performance, particularly for the real robot hardware where consistent timing is essential.

The primary purpose of the RPC servers is to:

1. Run low-level controllers (base and arm) in isolated, dedicated real-time processes
2. Provide a clean interface for non-real-time components to communicate with these controllers
3. Prevent latency spikes in the real-time control loops due to external code operations

Sources: [README.md:83-86]()

## System Context: Where RPC Servers Fit

```mermaid
graph TD
    subgraph "Policy/Teleop Layer"
        Teleop["Teleoperation Interface"]
        Policy["Policy Inference"]
    end
    
    subgraph "RPC Interface Layer"
        BServer["BaseManager<br>RPC Server"]
        AServer["ArmManager<br>RPC Server"]
    end
    
    subgraph "Controller Layer (Real-time)"
        BCtrl["Vehicle Controller"]
        ACtrl["JointCompliantController"]
    end
    
    subgraph "Hardware Layer"
        Base["Mobile Base Hardware"]
        Arm["Kinova Arm Hardware"]
    end
    
    Teleop -->|"execute_action()"| BServer
    Teleop -->|"execute_action()"| AServer
    Policy -->|"execute_action()"| BServer
    Policy -->|"execute_action()"| AServer
    
    BServer -->|"Runs in isolated<br>real-time process"| BCtrl
    AServer -->|"Runs in isolated<br>real-time process"| ACtrl
    
    BCtrl --> Base
    ACtrl --> Arm
    
    Base -->|"State feedback"| BCtrl
    Arm -->|"State feedback"| ACtrl
    
    BCtrl -->|"get_state()"| BServer
    ACtrl -->|"get_state()"| AServer
```

Sources: [base_server.py:1-10](), [arm_server.py:1-10](), [README.md:83-86]()

## RPC Server Implementation Details

Both RPC servers follow a similar pattern:

1. Define a class that wraps the controller functionality
2. Register this class with a manager derived from `multiprocessing.managers.BaseManager`
3. Start the server and listen for client connections

```mermaid
classDiagram
    class MPBaseManager {
        +connect()
        +get_server()
        +register(typeid, callable)
    }
    
    class BaseManager {
        +Base()
    }
    
    class ArmManager {
        +Arm()
    }
    
    class Base {
        -vehicle: Vehicle
        +reset()
        +execute_action(action)
        +get_state()
        +close()
    }
    
    class Arm {
        -arm: TorqueControlledArm
        -controller: JointCompliantController
        -command_queue: Queue
        -ik_solver: IKSolver
        +reset()
        +execute_action(action)
        +get_state()
        +close()
    }
    
    MPBaseManager <|-- BaseManager
    MPBaseManager <|-- ArmManager
    BaseManager --> Base : registers
    ArmManager --> Arm : registers
```

Sources: [base_server.py:16-51](), [arm_server.py:20-73]()

### Common Interface Pattern

Both servers implement a consistent interface with the following methods:

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `reset()` | Initialize controller and start real-time process | None | None |
| `execute_action(action)` | Send a command to the controller | Dictionary with action parameters | None |
| `get_state()` | Retrieve current state | None | Dictionary with state variables |
| `close()` | Stop controller and clean up resources | None | None |

Sources: [base_server.py:16-47](), [arm_server.py:20-68]()

## Base RPC Server

The Base RPC Server manages the mobile base controller, providing a clean interface to send position commands and retrieve state information.

### Implementation

The server defines two main classes:

1. `Base`: Encapsulates the `Vehicle` controller with methods for initialization, command execution, state retrieval, and cleanup
2. `BaseManager`: A custom manager class that registers the `Base` class for remote access

When started, the server listens on the specified host and port, allowing clients to connect and interact with the mobile base controller.

```python
# Server initialization
manager = BaseManager(address=(BASE_RPC_HOST, BASE_RPC_PORT), authkey=RPC_AUTHKEY)
server = manager.get_server()
server.serve_forever()
```

Sources: [base_server.py:16-47](), [base_server.py:53-57]()

### Client Usage

Clients connect to the server and obtain a proxy object that behaves like a local `Base` instance:

```python
# Connect to the Base RPC Server
manager = BaseManager(address=(BASE_RPC_HOST, BASE_RPC_PORT), authkey=RPC_AUTHKEY)
manager.connect()
base = manager.Base()

# Initialize the controller
base.reset()

# Send a command to move the base
base.execute_action({'base_pose': np.array([0.5, 0.0, 0.0])})

# Get the current state
state = base.get_state()
print(state)  # {'base_pose': array([x, y, theta])}

# Clean up when done
base.close()
```

Sources: [base_server.py:58-70](), [README.md:597-610]()

## Arm RPC Server

The Arm RPC Server manages the robotic arm controller, providing methods to send end-effector pose commands and retrieve arm state.

### Implementation

Similar to the Base RPC Server, the Arm RPC Server defines two main classes:

1. `Arm`: Encapsulates the `TorqueControlledArm` and `JointCompliantController` with methods for initialization, command execution, state retrieval, and cleanup
2. `ArmManager`: A custom manager class that registers the `Arm` class for remote access

The `Arm` class includes an inverse kinematics solver (`IKSolver`) to convert end-effector poses to joint positions:

```python
def execute_action(self, action):
    qpos = self.ik_solver.solve(action['arm_pos'], action['arm_quat'], self.arm.q)
    self.command_queue.put((qpos, action['gripper_pos'].item()))
```

The server listens on the specified host and port for client connections.

Sources: [arm_server.py:20-68](), [arm_server.py:76-79]()

### Client Usage

Clients connect to the server and obtain a proxy object that behaves like a local `Arm` instance:

```python
# Connect to the Arm RPC Server
manager = ArmManager(address=(ARM_RPC_HOST, ARM_RPC_PORT), authkey=RPC_AUTHKEY)
manager.connect()
arm = manager.Arm()

# Initialize the controller
arm.reset()

# Send a command to move the arm
arm.execute_action({
    'arm_pos': np.array([0.5, 0.0, 0.3]),
    'arm_quat': np.array([0.0, 0.0, 0.0, 1.0]),
    'gripper_pos': np.array([0.0])
})

# Get the current state
state = arm.get_state()
print(state)  # Contains 'arm_pos', 'arm_quat', 'gripper_pos'

# Clean up when done
arm.close()
```

Sources: [arm_server.py:80-96](), [README.md:764-781]()

## Communication Flow

The following sequence diagram illustrates the communication flow between clients and RPC servers:

```mermaid
sequenceDiagram
    participant Client
    participant RPCServer as "RPC Server"
    participant Controller as "Controller (Real-time)"
    
    Client->>RPCServer: Connect()
    RPCServer-->>Client: Proxy object
    
    Client->>RPCServer: reset()
    RPCServer->>Controller: Create new controller
    RPCServer->>Controller: Start control loop
    RPCServer-->>Client: Return when initialized
    
    Client->>RPCServer: execute_action(action)
    RPCServer->>Controller: Set target/command
    RPCServer-->>Client: Return
    
    Client->>RPCServer: get_state()
    RPCServer->>Controller: Get current state
    Controller-->>RPCServer: State data
    RPCServer-->>Client: Return state
    
    Client->>RPCServer: close()
    RPCServer->>Controller: Stop control loop
    RPCServer->>Controller: Clean up resources
    RPCServer-->>Client: Return
```

Sources: [base_server.py:16-47](), [arm_server.py:20-68]()

## Best Practices

When working with the RPC servers, follow these best practices:

1. **Always use RPC servers for controller access**: Do not import the controllers directly into external Python code. As noted in the README:

   > We do not recommend importing the controllers directly into external Python code.

2. **Proper initialization and cleanup**: Always call `reset()` before sending commands and `close()` when you're done to ensure proper resource management.

3. **Control frequency**: Match your command frequency to the policy control period (defined as `POLICY_CONTROL_PERIOD` in `constants.py`).

4. **Exception handling**: Wrap your code in try-finally blocks to ensure `close()` is called even if an exception occurs.

Sources: [README.md:83-86]()

## Troubleshooting

Common issues when working with the RPC servers include:

1. **Connection errors**:
   - Ensure the server is running
   - Verify the host, port, and authentication key are correct
   - Check network connectivity between client and server

2. **Real-time performance issues**:
   - If there is jitter in the control loop, leading to symptoms like motor buzzing or arm following errors, ensure that heavy computation (deep learning, vision processing) is not being performed on the same machine as the controllers.
   - Use the RPC servers to isolate real-time processes from non-real-time code.

3. **Reset before use**:
   - Always call `reset()` before sending commands to ensure the controller is properly initialized.

Sources: [README.md:73-86]()

---

# Page: Teleoperation

# Teleoperation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [gamepad_teleop.py](gamepad_teleop.py)

</details>



This document details the teleoperation interfaces for the TidyBot2 system. Teleoperation allows operators to directly control the robot's movements using external input devices, primarily a mobile phone or gamepad controller. The TidyBot2 system supports two teleoperation methods: a phone-based interface for controlling both the mobile base and robotic arm, and a gamepad interface primarily used for controlling the mobile base.

For information about how to collect data during teleoperation for imitation learning, see [Data Collection and Storage](#5).

## Teleoperation System Architecture

The teleoperation layer interacts with the robot's control systems through RPC servers, providing a clean separation between user input handling and real-time control processes.

```mermaid
graph TD
    subgraph "Teleoperation Interfaces"
        Phone["Phone Teleop Interface"]
        Gamepad["GamepadTeleop"]
    end
    
    subgraph "RPC Service Layer"
        BaseServer["BaseServer"]
        ArmServer["ArmServer"]
    end
    
    subgraph "Hardware Layer"
        BaseControl["Base Controller<br>(Vehicle)"]
        ArmControl["Arm Controller<br>(Joint Compliant)"]
        Cameras["Cameras<br>(Base & Wrist)"]
    end
    
    subgraph "Data Layer"
        EpisodeStorage["Episode Storage"]
    end
    
    Phone --> BaseServer
    Phone --> ArmServer
    Phone --> EpisodeStorage
    Gamepad --> BaseServer
    
    BaseServer --> BaseControl
    ArmServer --> ArmControl
    
    Cameras --> Phone
```

Sources: [README.md:39-48]()

## Phone Teleoperation Interface

The phone teleoperation interface is the primary method for controlling the TidyBot2 system. It provides an intuitive interface for controlling both the mobile base and robotic arm simultaneously, and is also used for demonstration data collection.

### Architecture and Data Flow

```mermaid
flowchart LR
    subgraph "Phone Interface"
        WebApp["Web Application"]
        TouchControls["Touch Controls"]
        VisualFeedback["Camera Feeds"]
    end
    
    subgraph "Communication"
        Network["Wireless Network"]
    end
    
    subgraph "Robot Components"
        TeleopPolicy["TeleopPolicy Class"]
        RPCManagers["RPC Managers"]
        Controllers["Base & Arm Controllers"]
        Cameras["Base & Wrist Cameras"]
    end
    
    subgraph "Data Collection"
        EpisodeRecording["Episode Recording"]
    end
    
    TouchControls --> WebApp
    WebApp --> Network
    Network --> TeleopPolicy
    TeleopPolicy --> RPCManagers
    RPCManagers --> Controllers
    
    Cameras --> VisualFeedback
    
    TeleopPolicy --> EpisodeRecording
```

Sources: [README.md:382-402]()

### Control Interface

The phone teleoperation interface runs as a web application accessed through a mobile phone's browser. The interface provides:

1. Live camera feeds from both the base and wrist cameras
2. Touch controls for manipulating the robot
3. Episode control buttons for starting/stopping data recording
4. Visual feedback showing robot state

When using the phone teleoperation system, the following data flow occurs:

1. The operator accesses the web interface via the phone browser
2. Touch inputs are translated into control commands
3. Commands are sent to the `TeleopPolicy` class
4. `TeleopPolicy` forwards appropriate commands to either the base or arm RPC servers
5. When recording, all observations and actions are stored as episode data

Sources: [README.md:382-402]()

## Gamepad Teleoperation Interface

The gamepad teleoperation interface provides an alternative control method primarily focused on controlling the mobile base. This interface is useful for debugging and quick movement without the need for arm control.

### Implementation

The gamepad teleop implementation uses a Logitech F710 controller and is implemented in the `GamepadTeleop` class. The system maps joystick inputs to velocity commands and applies appropriate scaling and deadzone filtering.

```mermaid
classDiagram
    class GamepadTeleop {
        +joy: Joystick
        +vehicle: Vehicle
        +run()
    }
    
    class Vehicle {
        +max_vel: tuple
        +max_accel: tuple
        +set_target_velocity(velocity, frame)
        +set_target_position(position)
        +start_control()
        +stop_control()
    }
    
    GamepadTeleop --> Vehicle: controls
```

Sources: [gamepad_teleop.py:23-77]()

### Control Mapping

The gamepad controls are mapped as follows:

| Control | Button/Joystick | Function |
|---------|-----------------|----------|
| Start control | Start button (7) | Initializes the Vehicle controller |
| Stop control | Back button (6) | Stops the Vehicle controller |
| Enable local frame | Left bumper (4) | Hold to enable movement in local frame |
| Enable global frame | Right bumper (5) | Hold to enable movement in global frame |
| Forward/backward | Left analog stick Y | Controls forward/backward velocity |
| Left/right | Left analog stick X | Controls lateral velocity |
| Rotation | Right analog stick X | Controls rotational velocity |

The joystick values are processed with a deadzone filter to prevent drift and then scaled according to the maximum velocity settings of the Vehicle controller. The control loop runs at 100Hz (10ms period).

Sources: [gamepad_teleop.py:32-77]()

## Using Teleoperation

### Phone Teleoperation

To use the phone teleoperation interface:

1. Ensure the robot's base and arm RPC servers are running
2. Connect your phone to the same wireless network as the robot
3. Navigate to the teleoperation web application URL in your phone's browser
4. Press "Start episode" to begin teleoperation
5. Use touch controls to operate the robot
6. Press "End episode" to stop teleoperation

The phone teleoperation interface allows for simultaneous control of the mobile base position and orientation, the arm position and orientation, and the gripper state.

Sources: [README.md:141-144]()

### Gamepad Teleoperation

To use the gamepad teleoperation interface:

1. Connect the Logitech F710 gamepad to the system
2. Run the gamepad teleop script: `python gamepad_teleop.py`
3. Press the "Start" button on the gamepad to initialize control
4. Hold either the left bumper (local frame) or right bumper (global frame) while using the joysticks to move the robot
5. Press the "Back" button on the gamepad to stop control

The gamepad interface is primarily designed for controlling the mobile base and does not provide direct control over the arm or gripper.

```python
# Example of using gamepad teleop
python gamepad_teleop.py
# Press "Start" button on the gamepad
# Hold left bumper and move the left joystick to drive in local frame
# Release bumper to stop movement
# Press "Back" button to exit
```

Sources: [gamepad_teleop.py:84-90]()

## Implementation Details

### TeleopPolicy Class

The `TeleopPolicy` class is the core component that processes inputs from the phone interface and converts them into robot actions. This class:

1. Receives control inputs from the phone web interface
2. Formats these inputs into appropriate action dictionaries
3. Handles episode start/end events
4. Returns the formatted actions to be sent to the robot controllers

The policy provides actions in the following format:

```
{
    'base_pose': array([x, y, theta]),
    'arm_pos': array([x, y, z]),
    'arm_quat': array([qx, qy, qz, qw]),
    'gripper_pos': array([position])
}
```

Sources: [README.md:382-402]()

### GamepadTeleop Class

The `GamepadTeleop` class implements the gamepad teleoperation interface:

1. Initializes the pygame joystick interface
2. Creates and manages a `Vehicle` controller instance
3. Maps joystick inputs to velocity commands
4. Handles mode switching between local and global frames
5. Applies deadzone filtering to prevent joystick drift

The class directly controls the `Vehicle` class, which is the low-level controller for the mobile base.

Sources: [gamepad_teleop.py:23-77]()

---

# Page: Data Collection and Storage

# Data Collection and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [episode_storage.py](episode_storage.py)

</details>



## Purpose and Overview

This document describes how TidyBot2 collects, stores, and manages demonstration data for imitation learning. The data collection system is responsible for recording human-guided demonstrations through the phone teleoperation interface, organizing them into episodes, and preparing them for subsequent training of policies. For information about the conversion of collected data to robomimic's HDF5 format, see [Data Conversion](#5.1).

The data collection system is a critical component in the imitation learning pipeline, serving as the bridge between human demonstrations and policy training.

```mermaid
flowchart LR
    subgraph "Human Teleoperation"
        PhoneTeleop["Phone Teleoperation"]
        GamepadTeleop["Gamepad Teleop"]
    end
    
    subgraph "Data Collection System" 
        EpisodeWriter["EpisodeWriter"]
        DiskStorage["Episode Directory"]
    end
    
    subgraph "Data Utilization"
        EpisodeReader["EpisodeReader"]
        Replay["Episode Replay"]
        Conversion["Data Conversion"]
        Training["Policy Training"]
    end
    
    PhoneTeleop --> |"observations, actions"| EpisodeWriter
    GamepadTeleop --> |"observations, actions"| EpisodeWriter
    EpisodeWriter --> |"flush_async()"| DiskStorage
    DiskStorage --> EpisodeReader
    EpisodeReader --> Replay
    EpisodeReader --> Conversion
    Conversion --> Training
```

Sources: [episode_storage.py](), [README.md:150-170]()

## Episode Collection

During teleoperation sessions, the system collects sequential data points that include:

1. **Timestamps**: When each observation and action occurred
2. **Observations**: Robot state and sensor data (proprioception, images)
3. **Actions**: Commands sent to the robot (base movement, arm position, gripper state)

The `EpisodeWriter` class is responsible for collecting this data during operation and then storing it to disk in a structured format when an episode is completed.

### Data Collection Process

```mermaid
sequenceDiagram
    participant Teleop as "Teleop Interface"
    participant Writer as "EpisodeWriter"
    participant Thread as "Flush Thread"
    participant Disk as "Disk Storage"
    
    Note over Teleop,Writer: During episode
    loop For each step in episode
        Teleop->>Writer: step(observation, action)
        Writer->>Writer: Store in memory
    end
    
    Note over Teleop,Disk: Episode completion
    Teleop->>Writer: flush_async()
    Writer->>Thread: Create background thread
    Thread->>Thread: Extract image data
    Thread->>Disk: Write MP4 videos
    Thread->>Disk: Write data.pkl
    Teleop->>Writer: wait_for_flush()
    Writer->>Thread: Join thread
```

Sources: [episode_storage.py:33-94]()

## Episode Storage Structure

Each episode is stored in a timestamped directory containing:

1. **data.pkl**: A pickle file containing three main components:
   - `timestamps`: List of timestamped data points
   - `observations`: List of non-image observation dictionaries
   - `actions`: List of action dictionaries

2. **Image MP4 files**: One video file per camera (e.g., base_image.mp4, wrist_image.mp4)

This structure provides an efficient way to store high-volume image data separately from the lower-volume proprioceptive data.

```mermaid
graph TD
    subgraph "Episode Directory (YYYYMMDDTHHMMSSffffff)"
        DataPkl["data.pkl<br>(timestamps, observations, actions)"]
        BaseVideo["base_image.mp4"]
        WristVideo["wrist_image.mp4"]
    end
    
    subgraph "Data Structure"
        Observations["Observations Dictionary<br>- base_pose: np.array(3)<br>- arm_pos: np.array(3)<br>- arm_quat: np.array(4)<br>- gripper_pos: np.array(1)<br>- base_image: None (in MP4)<br>- wrist_image: None (in MP4)"]
        
        Actions["Actions Dictionary<br>- base_pose: np.array(3)<br>- arm_pos: np.array(3)<br>- arm_quat: np.array(4)<br>- gripper_pos: np.array(1)"]
    end
    
    DataPkl --> Observations
    DataPkl --> Actions
    BaseVideo --> |"Referenced by"| Observations
    WristVideo --> |"Referenced by"| Observations
```

Sources: [episode_storage.py:64-82]()

### Implementation Details

The episode storage system implements several performance optimizations:

1. **Asynchronous Disk Writing**: Data is written to disk in a background thread to avoid blocking the main control loop:

```python
def flush_async(self):
    print('Saving successful episode to disk...')
    # Note: Disk writes may cause latency spikes in low-level controllers
    self.flush_thread = threading.Thread(target=self._flush, daemon=True)
    self.flush_thread.start()
```

2. **Video Compression**: Images are stored as MP4 video files rather than individual files:

```python
def write_frames_to_mp4(frames, mp4_path):
    height, width, _ = frames[0].shape
    fourcc = cv.VideoWriter_fourcc(*'avc1')
    out = cv.VideoWriter(str(mp4_path), fourcc, POLICY_CONTROL_FREQ, (width, height))
    for frame in frames:
        bgr_frame = cv.cvtColor(frame, cv.COLOR_RGB2BGR)
        out.write(bgr_frame)
    out.release()
```

Sources: [episode_storage.py:13-21](), [episode_storage.py:84-93]()

## Episode Reading and Validation

The `EpisodeReader` class is used to load stored episodes from disk, reconstruct the full observation and action sequences, and provide them for replay or conversion.

```mermaid
classDiagram
    class EpisodeWriter {
        +__init__(output_dir)
        +step(obs, action)
        +__len__()
        -_flush()
        +flush_async()
        +wait_for_flush()
        -timestamps
        -observations
        -actions
        -episode_dir
        -flush_thread
    }
    
    class EpisodeReader {
        +__init__(episode_dir)
        +__len__()
        -timestamps
        -observations
        -actions
        -episode_dir
    }
    
    class Helper_Functions {
        +write_frames_to_mp4(frames, mp4_path)
        +read_frames_from_mp4(mp4_path)
    }
    
    EpisodeWriter ..> Helper_Functions : uses
    EpisodeReader ..> Helper_Functions : uses
```

Sources: [episode_storage.py:13-32](), [episode_storage.py:95-122]()

### Reading Process

When an episode is read from disk, the `EpisodeReader` reconstructs the full observation sequences by:

1. Loading the basic data (timestamps, non-image observations, actions) from data.pkl
2. Loading video frames from the MP4 files
3. Reintegrating the frames back into the observation dictionaries

```python
# Restore image observations from MP4 videos
frames_dict = {}
for step_idx, obs in enumerate(self.observations):
    for k, v in obs.items():
        if v is None:  # Images are stored as MP4 videos
            # Load images from MP4 file
            if k not in frames_dict:
                mp4_path = episode_dir / f'{k}.mp4'
                frames_dict[k] = read_frames_from_mp4(mp4_path)

            # Restore image for current step
            obs[k] = frames_dict[k][step_idx]  # np.uint8
```

Sources: [episode_storage.py:108-120]()

## Validating Episodes with Replay

To ensure collected data is valid, TidyBot2 provides functionality to replay episodes for visual inspection. This helps verify that the recorded data is complete and accurately represents the intended task demonstration.

The replay functionality supports several modes:

1. **Basic replay**: Shows the robot's movement during the episode
2. **Image visualization**: Adds display of the camera images
3. **Observation execution**: Uses the recorded proprioception data as actions

```mermaid
flowchart TB
    subgraph "Replay System"
        ReplayScript["replay_episodes.py"]
        EpisodeReader["EpisodeReader"]
        Environment["Environment (Sim/Real)"]
    end
    
    ReplayScript --> |"Loads episodes from"| EpisodeDir["Episode Directory"]
    EpisodeDir --> EpisodeReader
    EpisodeReader --> |"Observations, Actions"| ReplayScript
    ReplayScript --> |"Executes actions"| Environment
    Environment --> |"New observations"| ReplayScript
```

Sources: [README.md:171-201]()

### Replay Commands

To replay episodes, the system provides command-line tools with various options:

```
python replay_episodes.py --sim --input-dir data/sim-v1
python replay_episodes.py --sim --input-dir data/sim-v1 --show-images
python replay_episodes.py --sim --input-dir data/sim-v1 --execute-obs
```

The replay system is versatile, allowing simulation data to be replayed on the real robot and vice versa, facilitating development and debugging.

Sources: [README.md:172-201]()

## Data Collection in the Learning Pipeline

The data collection and storage system is a crucial part of the broader imitation learning pipeline. It fits within the workflow as shown below:

```mermaid
flowchart LR
    subgraph "Data Collection"
        PhoneTeleop["Phone Teleoperation"]
        EpisodeWriter["EpisodeWriter"]
        EpisodeStorage["Episode Storage"]
    end
    
    subgraph "Data Processing"
        EpisodeReader["EpisodeReader"]
        Converter["convert_to_robomimic_hdf5.py"]
        HDF5["HDF5 Dataset"]
    end
    
    subgraph "Policy Training"
        DiffusionPolicy["Diffusion Policy Training"]
        ModelCheckpoint["Model Checkpoint"]
    end
    
    subgraph "Deployment"
        PolicyServer["Policy Server"]
        PolicyClient["Policy Client"]
        RobotControl["Robot Control"]
    end
    
    PhoneTeleop --> |"observations,<br>actions"| EpisodeWriter
    EpisodeWriter --> |"flush_async()"| EpisodeStorage
    EpisodeStorage --> EpisodeReader
    EpisodeReader --> Converter
    Converter --> HDF5
    HDF5 --> DiffusionPolicy
    DiffusionPolicy --> ModelCheckpoint
    ModelCheckpoint --> PolicyServer
    PolicyServer <--> PolicyClient
    PolicyClient --> RobotControl
```

Sources: [README.md:140-287]()

## Summary

The data collection and storage system in TidyBot2 provides:

1. **Efficient data capture** during teleoperation through the `EpisodeWriter` class
2. **Structured storage** of episode data with separate handling for high-volume image data
3. **Easy validation** through episode replay functionality
4. **Integration with the learning pipeline** through the `EpisodeReader` class and conversion tools

This system enables the collection of high-quality demonstration data, which is essential for training effective imitation learning policies for the TidyBot2 robot.

Sources: [episode_storage.py](), [README.md:140-201]()

---

# Page: Data Conversion

# Data Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [convert_to_robomimic_hdf5.py](convert_to_robomimic_hdf5.py)

</details>



This page documents the data conversion system used in TidyBot2 to transform collected demonstration data into a format suitable for policy training. It covers the conversion process from raw episode data to the robomimic HDF5 format required by the Diffusion Policy training pipeline.

## Overview

Data conversion is a critical step in the imitation learning pipeline. After demonstration episodes are collected via teleoperation, they must be processed into a standardized format compatible with training algorithms. In TidyBot2, this involves converting the raw episode data into the robomimic HDF5 format used by the Diffusion Policy training system.

```mermaid
flowchart LR
    subgraph "TidyBot2 Learning Pipeline"
        Teleop["Phone Teleoperation"] --> |"Raw Episodes"| EpisodeStorage["Episode Storage"]
        EpisodeStorage --> |"Episode Directories"| DataConversion["Data Conversion"]
        DataConversion --> |"HDF5 Format"| PolicyTraining["Diffusion Policy Training"]
        PolicyTraining --> |"Trained Model"| PolicyInference["Policy Inference"]
    end
    
    style DataConversion fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:138-152](), [convert_to_robomimic_hdf5.py:1-66]()

## Input Format: Episode Data

Episodes collected during teleoperation are stored in a directory structure where each episode is contained within its own directory. Each episode directory contains:

1. **Observations**: Robot state information and camera images captured during the episode
2. **Actions**: Command sequences issued to the robot during teleoperation

```mermaid
flowchart LR
    subgraph "Episode Storage Structure"
        dir["data/demos/"] --> episode1["episode_0001/"]
        dir --> episode2["episode_0002/"]
        dir --> episodeN["..."]
        
        episode1 --> obs1["observations/"]
        episode1 --> act1["actions.pkl"]
        
        obs1 --> img1["base_images/"]
        obs1 --> img2["wrist_images/"]
        obs1 --> data1["proprioception.pkl"]
    end
```

Sources: [convert_to_robomimic_hdf5.py:17-29]()

## Output Format: Robomimic HDF5

The converted data is stored in a single HDF5 file that follows the robomimic format, which organizes data into a hierarchical structure:

```mermaid
flowchart TD
    subgraph "HDF5 Structure"
        root["HDF5 Root"] --> data["data/"]
        data --> demo0["demo_0/"]
        data --> demo1["demo_1/"]
        data --> demoN["..."]
        
        demo0 --> observations["obs/"]
        demo0 --> actions["actions"]
        
        observations --> baseImage["base_image"]
        observations --> wristImage["wrist_image"]
        observations --> basePose["base_pose"]
        observations --> armPos["arm_pos"]
        observations --> armQuat["arm_quat"]
        observations --> gripperPos["gripper_pos"]
    end
```

Sources: [convert_to_robomimic_hdf5.py:22-58]()

## Data Transformation Process

The conversion script performs several key transformations on the data:

1. **Image Resizing**: Camera images are resized to the dimensions required by the policy model
2. **Quaternion Conversion**: Arm orientations in quaternion format are converted to axis-angle representation
3. **Action Concatenation**: Base pose, arm position, arm orientation, and gripper position are concatenated into a single action vector

```mermaid
flowchart LR
    subgraph "Data Conversion Process"
        EpisodeDir["Episode Directory"] --> Reader["EpisodeReader"]
        Reader --> |"Load"| RawData["Raw Episode Data"]
        
        RawData --> |"Process"| Observations["Observations"]
        RawData --> |"Extract"| Actions["Actions"]
        
        Observations --> |"Resize Images"| ProcessedObs["Processed Observations"]
        Actions --> |"Convert Quaternions\nto Axis-Angle"| ProcessedActions["Processed Actions"]
        
        ProcessedObs --> HDF5["HDF5 File"]
        ProcessedActions --> HDF5
    end
```

Sources: [convert_to_robomimic_hdf5.py:30-58]()

## Code Structure and Key Components

The data conversion system primarily consists of the `convert_to_robomimic_hdf5.py` script, which leverages the following key components:

| Component | Role |
|-----------|------|
| `EpisodeReader` | Reads raw episode data from the file system |
| `h5py` | Python library for working with HDF5 files |
| `cv2` | Used for image resizing operations |
| `scipy.spatial.transform.Rotation` | Used for quaternion to axis-angle conversion |

### Observation Processing

The script processes different types of observations:

1. **Images**: Resized to policy dimensions (defined in constants)
2. **Proprioceptive data**: Copied directly to the output format

### Action Processing

Actions are processed by:

1. Extracting individual components (base_pose, arm_pos, arm_quat, gripper_pos)
2. Converting quaternion representation to axis-angle representation
3. Concatenating all components into a single action vector

Sources: [convert_to_robomimic_hdf5.py:32-51]()

## Usage Instructions

To convert collected episodes to the robomimic HDF5 format:

1. Ensure your demonstration data is in the expected directory structure
2. Run the conversion script with appropriate parameters:

```
python convert_to_robomimic_hdf5.py --input-dir data/demos --output-path data/demos.hdf5
```

Parameters:
- `--input-dir`: Directory containing episode subdirectories (default: data/demos)
- `--output-path`: Path where the HDF5 file will be saved (default: data/demos.hdf5)

After conversion, the HDF5 file can be used directly with the Diffusion Policy training pipeline as described in the Policy Learning section ([6](#6)).

Sources: [convert_to_robomimic_hdf5.py:60-65](), [README.md:203-215]()

## Integration with Policy Training

Once the data is converted to the robomimic HDF5 format, it can be placed in the `diffusion_policy/data` directory for training. The training pipeline from the Diffusion Policy codebase expects data in this format and can read it directly for policy learning.

```mermaid
flowchart LR
    subgraph "File System Integration"
        episodeDir["~/tidybot2/data/demos/"] --> |"convert_to_robomimic_hdf5.py"| hdf5File["~/tidybot2/data/demos.hdf5"]
        hdf5File --> |"Copy to"| diffPolicyData["~/diffusion_policy/data/demos.hdf5"]
        diffPolicyData --> |"train.py"| trainedModel["Model Checkpoint"]
    end
```

Sources: [README.md:218-232]()

---

# Page: Policy Learning

# Policy Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This page provides an overview of the policy learning pipeline in TidyBot2, from data collection to deployment. The policy learning system enables the robot to learn from human demonstrations and execute tasks autonomously. This page covers the end-to-end workflow for training and deploying policies in the TidyBot2 system. For specific details on data collection and storage, see [Data Collection and Storage](#5), and for details on deploying trained policies, see [Policy Inference and Deployment](#6.2).

## Policy Learning Architecture

The TidyBot2 system uses imitation learning where the robot learns from human demonstrations. The policy learning pipeline consists of several interconnected components working together across multiple machines.

### Policy Learning Pipeline

```mermaid
flowchart LR
    subgraph "Data Collection"
        PhoneTeleop["Phone Teleoperation"]
        Recording["Episode Recording"]
    end
    
    subgraph "Data Processing"
        EpisodeReader["Episode Reader"]
        Conversion["convert_to_robomimic_hdf5.py"]
        HDF5["HDF5 Dataset"]
    end
    
    subgraph "Policy Training"
        DiffusionPolicy["Diffusion Policy Training"]
        ModelCheckpoint["Model Checkpoint"]
    end
    
    subgraph "Deployment"
        PolicyServer["Policy Server"]
        RemotePolicy["Remote Policy Client"]
        RobotControl["Robot Control"]
    end
    
    PhoneTeleop --> Recording
    Recording --> EpisodeReader
    EpisodeReader --> Conversion
    Conversion --> HDF5
    HDF5 --> DiffusionPolicy
    DiffusionPolicy --> ModelCheckpoint
    ModelCheckpoint --> PolicyServer
    PolicyServer <--> RemotePolicy
    RemotePolicy --> RobotControl
```

Sources: [README.md:138-144]()

### System Distribution

The policy learning components are distributed across different machines in the TidyBot2 setup:

```mermaid
flowchart TD
    subgraph "Development Environment"
        DevMachine["Development Machine<br>Simulation/Development"]
        GPULaptop["GPU Laptop<br>Policy Training & Inference"]
        Phone["Mobile Phone<br>Teleoperation Interface"]
    end
    
    subgraph "Robot System"
        MiniPC["Mini PC<br>Real-time Control"]
        Hardware["Robot Hardware<br>(Base, Arm, Cameras)"]
    end
    
    Router["Wireless Router"]
    
    DevMachine <--> Router
    GPULaptop <--> Router
    Phone <--> Router
    MiniPC <--> Router
    
    MiniPC --> Hardware
    
    Phone -- "Teleoperation Commands" --> MiniPC
    GPULaptop -- "Policy Actions" --> MiniPC
    MiniPC -- "Observations" --> GPULaptop
```

Sources: [README.md:38-48](), [README.md:59-71]()

## Data Collection and Processing

### Data Collection through Teleoperation

The first step in the policy learning pipeline is collecting demonstrations through teleoperation. The TidyBot2 system uses a custom phone teleoperation interface that allows an operator to control the robot while recording observations and actions.

Key features of the data collection process:
- The phone interface enables intuitive control of the mobile base and arm
- Each demonstration is recorded as an episode
- Episodes contain synchronized observations (camera images, robot state) and actions

Sources: [README.md:142-150]()

### Data Processing and Conversion

After data collection, episodes need to be converted to a format compatible with the training framework. TidyBot2 uses the `convert_to_robomimic_hdf5.py` script to transform raw episode data into the HDF5 format used by the robomimic framework.

```mermaid
flowchart LR
    subgraph "Episode Data"
        direction TB
        Images["Camera Images"]
        BasePose["Base Pose"]
        ArmPos["Arm Position"]
        ArmQuat["Arm Orientation"]
        GripperPos["Gripper Position"]
    end
    
    subgraph "Conversion Process"
        EpisodeReader["EpisodeReader"]
        Converter["convert_to_robomimic_hdf5.py"]
    end
    
    HDF5["robomimic HDF5 Dataset"]
    
    Images --> EpisodeReader
    BasePose --> EpisodeReader
    ArmPos --> EpisodeReader
    ArmQuat --> EpisodeReader
    GripperPos --> EpisodeReader
    
    EpisodeReader --> Converter
    Converter --> HDF5
```

Sources: [README.md:155-170]()

Converting data requires running the conversion script and specifying input and output locations:

```
python convert_to_robomimic_hdf5.py --input-dir data/demos --output-path data/demos.hdf5
```

This converts all episodes in the input directory into a single HDF5 file ready for policy training.

Sources: [README.md:206-210]()

## Policy Training

TidyBot2 utilizes the Diffusion Policy framework for training policies from demonstrations. This section describes how to set up and run policy training using the converted data.

### Diffusion Policy Training Setup

The training process happens on a separate GPU laptop running the `diffusion_policy` codebase. To prepare for training:

1. The converted HDF5 dataset must be moved to the `data` directory in the diffusion_policy repository
2. A patch file (`diffusion-policy.patch`) must be applied to make the diffusion_policy codebase compatible with TidyBot2
3. The task configuration must be updated to specify the dataset name

Sources: [README.md:217-232]()

### Training Configuration

TidyBot2 uses the `train_diffusion_unet_real_hybrid_workspace` configuration for policy training. This configures a diffusion model with a UNet architecture for learning from demonstration data.

Key training parameters:
- Model: Diffusion UNet
- Input: Camera images and proprioception
- Output: Action predictions (base pose, arm position, arm orientation, gripper)
- Training steps: Typically 500 epochs

Sources: [README.md:254-256]()

### Model Checkpoints

During training, the diffusion policy framework saves model checkpoints at regular intervals. These checkpoints contain the trained policy weights and can be used for policy inference. The checkpoints are stored in the following structure:

```
data/outputs/<date>/<time>_train_diffusion_unet_hybrid_<task>/checkpoints/epoch=XXXX-train_loss=X.XXX.ckpt
```

Sources: [README.md:271-272]()

## Policy Inference and Deployment

### Policy Server Architecture

For inference, TidyBot2 uses a client-server architecture where a policy server runs on the GPU laptop and clients connect to it remotely. This allows the compute-intensive policy inference to run on capable hardware while sending actions to the robot.

```mermaid
flowchart TD
    subgraph "GPU Laptop"
        PolicyServer["policy_server.py"]
        DiffusionModel["Diffusion Policy Model"]
        PolicyWrapper["PolicyWrapper<br>(Latency Hiding)"]
    end
    
    subgraph "Robot Control Machine"
        RemotePolicy["RemotePolicy Class"]
        RobotEnv["Robot Environment"]
        Observations["Observations<br>(Images & State)"]
        Actions["Actions<br>(Base, Arm, Gripper)"]
    end
    
    ZMQ["ZMQ Communication"]
    
    DiffusionModel --> PolicyWrapper
    PolicyWrapper --> PolicyServer
    PolicyServer <--> ZMQ
    ZMQ <--> RemotePolicy
    RobotEnv --> Observations
    Observations --> RemotePolicy
    RemotePolicy --> Actions
    Actions --> RobotEnv
```

Sources: [README.md:468-514]()

### Latency Hiding Mechanism

A key feature of the policy inference system is the latency hiding mechanism implemented in the `PolicyWrapper` class. This component:

1. Initiates the next inference step 200ms in advance
2. Ensures new actions are ready immediately after current ones are executed
3. Hides the policy inference latency (approximately 115ms on an RTX 4080 Laptop GPU)
4. Results in smoother action execution

Sources: [README.md:469-497]()

### Remote Policy Client

The `RemotePolicy` class connects to the policy server and handles communication between the client and server. It sends observations to the server, receives action predictions, and delivers them to the robot controllers.

Communication workflow:
1. Client establishes ZMQ connection to policy server
2. Client sends observation data to server
3. Server runs policy inference and returns action predictions
4. Client applies actions to robot through RPC servers

Sources: [README.md:521-557]()

## Integration with Robot Control

### Policy Actions to Robot Control

After the policy generates actions, these need to be executed on the physical robot. The actions are passed to the RPC servers (`BaseServer` and `ArmServer`), which control the robot hardware.

```mermaid
flowchart TD
    subgraph "Policy Layer"
        RemotePolicy["RemotePolicy"]
    end
    
    subgraph "RPC Layer"
        BaseManager["BaseManager (RPC)"]
        ArmManager["ArmManager (RPC)"]
    end
    
    subgraph "Controller Layer"
        BaseController["Vehicle Controller"]
        ArmController["Joint Compliant Controller"]
    end
    
    subgraph "Hardware Layer"
        Motors["TalonFX Motors"]
        KinovaArm["Kinova Arm API"]
    end
    
    RemotePolicy --> BaseManager
    RemotePolicy --> ArmManager
    
    BaseManager --> BaseController
    ArmController -->|"Position, Orientation"| KinovaArm
    ArmManager --> ArmController
    BaseController -->|"Position, Velocity"| Motors
```

Sources: [README.md:548-557]()

### Policy Control Loop

The policy control operates at a fixed frequency (10Hz by default), allowing for stable execution. Each control cycle involves:

1. Getting observations from the environment
2. Sending observations to the policy
3. Receiving action predictions
4. Executing actions on the robot
5. Waiting for the next control period

The observation-action loop continues until the task is complete or terminated.

Sources: [README.md:537-557]()

## Summary

The policy learning pipeline in TidyBot2 provides a complete framework for training and deploying robotic policies using imitation learning. By collecting demonstrations through intuitive teleoperation, converting data to a standard format, training with diffusion policies, and deploying through a client-server architecture, TidyBot2 enables robots to learn and execute a variety of tasks.

The modular design allows for independent development of each component, making the system flexible and extensible for different research applications.

Sources: [README.md:138-290]()

---

# Page: Diffusion Policy Training

# Diffusion Policy Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [diffusion-policy.patch](diffusion-policy.patch)

</details>



## Purpose and Scope

This page documents the Diffusion Policy training process for the TidyBot2 system. It covers how to convert robot demonstration data into a suitable format, configure the training settings, and execute policy training using the Diffusion Policy framework. This is a key component in the imitation learning pipeline between data collection (see [Data Collection and Storage](#5)) and policy deployment (see [Policy Inference and Deployment](#6.2)).

## Training Pipeline Overview

The Diffusion Policy training process sits at the center of TidyBot2's learning pipeline, converting human demonstrations into a policy model capable of generating robot actions. The process involves:

1. Converting collected episode data to the robomimic HDF5 format
2. Configuring the Diffusion Policy training parameters
3. Executing training on a GPU machine
4. Selecting the best checkpoint for deployment

```mermaid
flowchart LR
    subgraph "Data Preparation"
        EpisodeData["Episode Data\n(.npz files)"]
        ConversionScript["convert_to_robomimic_hdf5.py"]
        RobomimicHDF5["Robomimic HDF5 Dataset"]
    end

    subgraph "Training Configuration"
        ConfigFiles["square_image_abs.yaml\ntrain_diffusion_unet_real_hybrid_workspace.yaml"]
        DiffusionPatch["diffusion-policy.patch"]
    end

    subgraph "Training Process"
        TrainScript["train.py"]
        UNetModel["Diffusion UNet Model"]
        Checkpoints["Model Checkpoints"]
    end

    subgraph "Deployment"
        PolicyServer["policy_server.py"]
    end

    EpisodeData --> ConversionScript
    ConversionScript --> RobomimicHDF5
    RobomimicHDF5 --> TrainScript
    ConfigFiles --> TrainScript
    DiffusionPatch -.-> ConfigFiles
    TrainScript --> UNetModel
    UNetModel --> Checkpoints
    Checkpoints --> PolicyServer
```

Sources: [README.md:132-198](), [diffusion-policy.patch:20-156]()

## Data Preparation

Before training can begin, episode data collected from robot teleoperation must be converted to the robomimic HDF5 format expected by the Diffusion Policy codebase.

### Data Conversion Process

The `convert_to_robomimic_hdf5.py` script handles the conversion from TidyBot2's episode format to robomimic HDF5:

```mermaid
flowchart TD
    subgraph "Episode Data Structure"
        EpisodeFiles["Collected Episodes\n(.npz format)"]
        ObsKeys["Observation Keys\nbase_image, wrist_image, base_pose, arm_pos, arm_quat, gripper_pos"]
        ActionKeys["Action Keys\nbase_pose, arm_pos, arm_quat, gripper_pos"]
    end

    subgraph "Conversion Process"
        ConversionScript["convert_to_robomimic_hdf5.py"]
        Normalization["Data Normalization\n- Image Scaling\n- Position/Rotation Normalization"]
    end

    subgraph "Output Format"
        HDF5File["Task-specific HDF5 File\n(e.g., sim-v1.hdf5)"]
        DatasetStructure["Dataset Structure\n- Demonstrations\n- Observations\n- Actions\n- Metadata"]
    end

    EpisodeFiles --> ConversionScript
    ObsKeys --> ConversionScript
    ActionKeys --> ConversionScript
    ConversionScript --> Normalization
    Normalization --> HDF5File
    HDF5File --> DatasetStructure
```

To convert your episode data to the required format:

```bash
python convert_to_robomimic_hdf5.py --input-dir data/demos --output-path data/task-name.hdf5
```

This will process all episodes in the input directory and create a single HDF5 file containing the demonstrations.

Sources: [README.md:148-190]()

## Training Configuration

Diffusion Policy training requires specific configuration files that define the observation space, action space, model architecture, and training parameters.

### Observation and Action Space

TidyBot2's Diffusion Policy training uses the following observation and action spaces:

| Type | Key | Shape | Description |
|------|-----|-------|-------------|
| Observation | `base_image` | [3, 84, 84] | RGB image from base camera |
| Observation | `wrist_image` | [3, 84, 84] | RGB image from wrist camera |
| Observation | `base_pose` | [3] | Base position and orientation [x, y, θ] |
| Observation | `arm_pos` | [3] | End-effector position [x, y, z] |
| Observation | `arm_quat` | [4] | End-effector orientation as quaternion |
| Observation | `gripper_pos` | [1] | Gripper position (open/close) |
| Action | (combined) | [13] | Combined action vector encoding all control dimensions |

Sources: [diffusion-policy.patch:19-44]()

### Required Configuration Changes

The standard Diffusion Policy codebase requires modifications to work with TidyBot2's observation and action space. These changes are provided in the `diffusion-policy.patch` file, which:

1. Adjusts the action normalization logic to handle TidyBot2's action format
2. Updates the task configuration in `square_image_abs.yaml` to match TidyBot2's observation and action spaces
3. Modifies the training configuration in `train_diffusion_unet_real_hybrid_workspace.yaml`

To apply these changes:

```bash
cp ~/tidybot2/diffusion-policy.patch ~/diffusion_policy/
cd ~/diffusion_policy
git checkout 548a52b  # Last tested commit
git apply diffusion-policy.patch
```

Sources: [README.md:236-243](), [diffusion-policy.patch:1-217]()

### Key Training Parameters

Here are the important training parameters used for the Diffusion Policy model:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Model Type | UNet | Diffusion model architecture |
| Horizon | 16 | Action sequence length |
| Observation Steps | 2 | Number of past observations |
| Action Steps | 8 | Number of future actions to predict |
| Inference Steps | 16 | Number of diffusion steps at inference |
| Crop Shape | [76, 76] | Image cropping dimensions |
| Down Dimensions | [256, 512, 1024] | UNet encoder dimensions |
| Learning Rate | 1e-4 | Initial learning rate |
| Epochs | 601 | Total training epochs |
| Batch Size | 64 | Training batch size |
| Checkpoint Frequency | 100 | Save checkpoint every N epochs |

Sources: [diffusion-policy.patch:88-153]()

## Training Execution

### Environment Setup

Before training, ensure your GPU machine has the required environment:

1. Clone the `diffusion_policy` repository
2. Set up the `robodiff` Conda environment
3. Apply the patch as described earlier
4. Prepare your dataset in the correct format
5. Modify the task name in the configuration file

```mermaid
flowchart TD
    subgraph "Environment Setup"
        Clone["Clone diffusion_policy Repo"]
        SetupEnv["Create robodiff Conda Environment"]
        ApplyPatch["Apply diffusion-policy.patch"]
        PrepareData["Copy HDF5 Dataset to data/"]
        UpdateConfig["Update Task Name in Configuration"]
    end

    subgraph "Training Workflow"
        TrainScript["train.py"]
        TrainingLoop["Training Loop\n- Forward Pass\n- Loss Calculation\n- Backpropagation"]
        Validation["Periodic Validation"]
        Checkpointing["Model Checkpointing"]
        TensorBoard["TensorBoard Logging"]
    end

    Clone --> SetupEnv
    SetupEnv --> ApplyPatch
    ApplyPatch --> PrepareData
    PrepareData --> UpdateConfig
    UpdateConfig --> TrainScript
    TrainScript --> TrainingLoop
    TrainingLoop --> Validation
    Validation --> Checkpointing
    TrainingLoop --> TensorBoard
```

Sources: [README.md:104-135](), [README.md:250-258]()

### Running Training

To start the training process:

```bash
cd ~/diffusion_policy
mamba activate robodiff
python train.py --config-name=train_diffusion_unet_real_hybrid_workspace
```

The training will proceed using the configurations in `train_diffusion_unet_real_hybrid_workspace.yaml` and the task-specific configuration (e.g., `square_image_abs.yaml`).

Sources: [README.md:256-257]()

### Training Progress and Monitoring

During training, the system will:
- Log training metrics including loss values
- Periodically save model checkpoints
- Validate the model on a validation set if configured
- Save checkpoints based on training loss performance

Key metrics to monitor include:
- Training loss (most important for checkpoint selection)
- Validation loss (if validation data is available)
- Learning rate schedule progression

## Model Selection and Deployment

### Checkpoint Selection

After training, multiple checkpoints will be available in the output directory. The best models are saved based on the lowest training loss:

```
data/outputs/YYYY.MM.DD/HH.MM.SS_train_diffusion_unet_hybrid_TASKNAME/checkpoints/epoch=XXXX-train_loss=Y.YYY.ckpt
```

Select a checkpoint with low training loss value for deployment, typically after a sufficient number of training epochs (e.g., 500+).

Sources: [README.md:270-277]()

### Deployment to Policy Server

Once training is complete and you've selected a checkpoint, you can deploy it using the policy server:

```bash
cd ~/diffusion_policy
mamba activate robodiff
python policy_server.py --ckpt-path data/outputs/YYYY.MM.DD/HH.MM.SS_train_diffusion_unet_hybrid_TASKNAME/checkpoints/epoch=XXXX-train_loss=Y.YYY.ckpt
```

This starts a ZMQ server that listens for observation inputs and returns policy actions, allowing the trained policy to control the robot.

Sources: [README.md:283-287]()

## Model Architecture

The Diffusion Policy used in TidyBot2 is based on a UNet architecture that processes both image and low-dimensional observations to predict actions.

```mermaid
flowchart TD
    subgraph "Observation Inputs"
        Images["Camera Images\nbase_image, wrist_image"]
        LowDimObs["Low-dimensional Observations\nbase_pose, arm_pos, arm_quat, gripper_pos"]
    end

    subgraph "Diffusion UNet Model"
        ImageEncoder["Image Encoder\n(Convolutional Layers)"]
        LowDimEncoder["Low-dim Encoder\n(MLPs)"]
        GlobalCond["Global Conditioning"]
        DiffusionProcess["Diffusion Process"]
        DenoisingNetwork["Denoising U-Net"]
    end

    subgraph "Action Prediction"
        ActionSequence["Predicted Action Sequence"]
        ExecuteAction["Action Execution"]
    end

    Images --> ImageEncoder
    LowDimObs --> LowDimEncoder
    ImageEncoder --> GlobalCond
    LowDimEncoder --> GlobalCond
    GlobalCond --> DiffusionProcess
    DiffusionProcess --> DenoisingNetwork
    DenoisingNetwork --> ActionSequence
    ActionSequence --> ExecuteAction
```

Sources: [README.md:470-493](), [diffusion-policy.patch:100-112]()

## Troubleshooting

### Common Issues

- **Out of Memory Errors**: Reduce batch size in configuration files if GPU memory is insufficient
- **Slow Training**: Check GPU utilization and consider adjusting worker count in dataloader configuration
- **Poor Validation Performance**: Ensure dataset is correctly normalized and consider collecting more diverse demonstrations
- **Deployment Issues**: Verify that the checkpoint path is correct and that the policy server can communicate with the robot control systems

### Debugging Tips

- Examine the dataset HDF5 file using tools like h5py to ensure data is properly formatted
- Monitor the training loss curve for signs of underfitting or overfitting
- Test the policy with small action sequences before deploying on the real robot
- Verify that the observation space matches between training and deployment

---

# Page: Policy Inference and Deployment

# Policy Inference and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document explains how trained policies are deployed and used to control the TidyBot2 robot system. It covers the policy inference architecture, latency hiding mechanisms, and step-by-step procedures for deploying trained models. For information about training diffusion policies, see [Diffusion Policy Training](#6.1).

## Policy Inference Architecture

In the TidyBot2 system, policy inference runs on a separate GPU laptop rather than the robot's onboard mini PC. This separation prevents computation-intensive neural network inference from interfering with real-time control processes, which is critical for stable robot operation.

### System Components and Data Flow

```mermaid
graph TD
    subgraph "GPU Laptop"
        PolicyServer["PolicyServer<br>(policy_server.py)"]
        DiffusionPolicy["Diffusion Policy<br>(trained model)"]
        PolicyWrapper["PolicyWrapper<br>(latency hiding)"]
    end
    
    subgraph "Client Machine"
        RemotePolicy["RemotePolicy<br>(policies.py)"]
        Environment["Environment<br>(real_env.py/mujoco_env.py)"]
    end
    
    PolicyServer --> PolicyWrapper
    PolicyWrapper --> DiffusionPolicy
    
    RemotePolicy -- "1. Observations" --> PolicyServer
    PolicyServer -- "2. Actions" --> RemotePolicy
    Environment -- "3. New state" --> RemotePolicy
    RemotePolicy -- "4. Execute actions" --> Environment
```

Sources: README.md:467-498

### Component Interactions

The policy inference system uses ZeroMQ (ZMQ) for communication between the policy server and client. This architecture allows for:

1. **Distributed Computing**: Heavy computation occurs on the GPU laptop while real-time control runs on the mini PC
2. **Latency Management**: The system includes mechanisms to hide inference latency
3. **Seamless Integration**: The same architecture works with both simulated and real robots

## Latency Hiding Mechanism

The diffusion policy inference process takes approximately 115ms on an RTX 4080 Laptop GPU, which could cause issues with the 10Hz control frequency (100ms period). To address this, the `PolicyWrapper` class implements a latency hiding mechanism.

```mermaid
sequenceDiagram
    participant Client as "RemotePolicy"
    participant Wrapper as "PolicyWrapper"
    participant Policy as "DiffusionPolicy"
    
    Note over Client,Policy: t = 0ms
    Client->>Wrapper: step(obs_1)
    activate Wrapper
    Wrapper->>Policy: compute_action(obs_1)
    Note right of Policy: ~115ms computation
    Policy-->>Wrapper: action_1
    Wrapper-->>Client: action_1
    deactivate Wrapper
    
    Note over Client,Policy: t = 100ms
    Client->>Wrapper: step(obs_2)
    activate Wrapper
    Note over Wrapper: Start computing for obs_3
    Wrapper-->>Client: action_2 (pre-computed)
    deactivate Wrapper
    
    Note over Wrapper,Policy: Background thread
    Wrapper->>Policy: compute_action(obs_2)
    Policy-->>Wrapper: action_3 (ready for next step)
```

Key aspects of the latency hiding implementation:

- The `PolicyWrapper` initiates inference for the next step 200ms in advance
- It runs inference in a background thread to avoid blocking the main control loop
- When the next observation arrives, it immediately returns the pre-computed action while starting computation for future observations

This approach ensures that actions are available when needed, maintaining the 10Hz control frequency despite the 115ms inference latency.

Sources: README.md:467-498

## Setting Up Policy Inference

To deploy a trained policy, you need to set up both the policy server (on the GPU laptop) and the client (on either the mini PC for real robot or dev machine for simulation).

### Policy Server Setup

1. Copy the policy server script to the diffusion_policy directory:

```bash
cp ~/tidybot2/policy_server.py ~/diffusion_policy/
```

2. Start the policy server with the path to your trained model checkpoint:

```bash
cd ~/diffusion_policy
mamba activate robodiff
python policy_server.py --ckpt-path <path-to-checkpoint>
```

Sources: README.md:270-287

### Client Setup

1. Create an SSH tunnel to the GPU laptop to enable communication:

```bash
ssh -L 5555:localhost:5555 <gpu-laptop-hostname>
```

2. For real robot deployment, ensure the RPC servers are running on the mini PC:

```bash
# In one terminal/tmux window
python base_server.py

# In another terminal/tmux window
python arm_server.py
```

Sources: README.md:504-519

## Running Policy Rollouts

To execute a trained policy:

### Using the RemotePolicy Class

The `RemotePolicy` class handles communication with the policy server and passes actions to the robot:

```python
import time
from constants import POLICY_CONTROL_PERIOD
from policies import RemotePolicy

# Initialize environment (simulation or real)
if using_simulation:
    from mujoco_env import MujocoEnv
    env = MujocoEnv()
else:
    from real_env import RealEnv
    env = RealEnv()

# Initialize policy
policy = RemotePolicy()
policy.reset()  # Wait for user to press "Start episode" on phone

# Main control loop
try:
    while True:
        # Get observation from environment
        obs = env.get_obs()
        
        # Get action from policy
        action = policy.step(obs)
        
        # Execute action in environment
        env.step(action)
        
        # Sleep to maintain control frequency
        time.sleep(POLICY_CONTROL_PERIOD)
finally:
    env.close()
```

Sources: README.md:537-557

### Phone as Control Interface

During policy inference, the phone teleoperation interface serves as an enabling device:

1. Connect your phone to the teleoperation web app
2. Press "Start episode" to begin policy execution
3. Monitor the robot's performance
4. Press "Stop episode" to end policy execution if needed

This allows human oversight and intervention during policy deployment.

Sources: README.md:559-567

## Observation and Action Spaces

The policy inference system works with structured observation and action spaces:

### Observation Space

| Field | Type | Shape | Description |
|-------|------|-------|-------------|
| `base_pose` | numpy array | (3,) | Robot base position and orientation (x, y, θ) |
| `arm_pos` | numpy array | (3,) | End-effector position (x, y, z) |
| `arm_quat` | numpy array | (4,) | End-effector orientation as quaternion (x, y, z, w) |
| `gripper_pos` | numpy array | (1,) | Gripper position (0 = closed, 1 = open) |
| `base_image` | numpy array | (640, 360, 3) | RGB image from base camera |
| `wrist_image` | numpy array | (640, 480, 3) | RGB image from wrist camera |

### Action Space

| Field | Type | Shape | Description |
|-------|------|-------|-------------|
| `base_pose` | numpy array | (3,) | Target base position and orientation (x, y, θ) |
| `arm_pos` | numpy array | (3,) | Target end-effector position (x, y, z) |
| `arm_quat` | numpy array | (4,) | Target end-effector orientation as quaternion (x, y, z, w) |
| `gripper_pos` | numpy array | (1,) | Target gripper position (0 = closed, 1 = open) |

The diffusion policy maps observations to actions, which are then executed by the robot controllers.

## Complete Deployment Workflow

A complete workflow for deploying a trained policy:

```mermaid
flowchart TD
    A["1. Start policy server on GPU laptop"] --> B["2. Create SSH tunnel from client to GPU laptop"]
    B --> C["3. Start RPC servers on mini PC (real robot only)"]
    C --> D["4. Run client code with RemotePolicy"]
    D --> E["5. Press 'Start episode' on phone"]
    E --> F["6. Monitor robot performance"]
    F --> G{"7. Success?"}
    G -- No --> H["8. Press 'Stop episode' and troubleshoot"]
    G -- Yes --> I["9. Press 'Stop episode' when task complete"]
```

Sources: README.md:272-293

## Troubleshooting

### Connection Issues
- Verify that the SSH tunnel is active and correctly configured
- Ensure the policy server is running and listening on port 5555
- Check that the client can connect to `localhost:5555`

### Latency Issues
- If action execution seems delayed, adjust the `LATENCY_BUDGET` parameter
- Default setting of 200ms is calibrated for ~115ms inference latency and 10Hz control
- Test with the `StubDiffusionPolicy` class to diagnose timing issues

### Robot Control Issues
- Confirm RPC servers are running with appropriate real-time priority
- Verify that observation data is correctly formatted
- Check network connectivity between all system components

Sources: README.md:489-497

## Summary

The policy inference and deployment system in TidyBot2 provides a flexible, distributed architecture for executing learned behaviors. By separating inference from real-time control and implementing effective latency hiding, the system achieves reliable robot control despite the computational demands of diffusion policy models.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This guide provides practical instructions for using the TidyBot2 system, focusing on day-to-day operations rather than hardware setup or internal architecture details. For system architecture information, refer to [System Architecture](#2), and for hardware component details, refer to [Hardware Components](#3).

## System Setup Overview

Before using TidyBot2, ensure you have the proper environment configured according to the requirements. TidyBot2 operates in two modes:

1. **Simulation Mode**: Allows development and testing without physical hardware
2. **Real Robot Mode**: Controls the physical TidyBot2 hardware

### System Architecture Diagrams

**Simulation Environment Setup**

```mermaid
graph LR
    subgraph "Simulation Environment"
        DevMachine["Development Machine<br>(All processes run here)"]
    end
    Router["Wireless Router"]
    Phone["Mobile Phone<br>(Teleoperation Interface)"]
    GPULaptop["GPU Laptop<br>(Policy Inference)"]
    
    Phone --> Router
    GPULaptop --> Router
    Router --> DevMachine
```

**Real Robot Environment Setup**

```mermaid
graph LR
    subgraph "Real Robot Environment"
        MiniPC["Mini PC<br>(Real-time Controllers)"]
        BaseHW["Base Hardware<br>(Motors, encoders)"]
        ArmHW["Arm Hardware<br>(Kinova Gen3)"] 
        Cameras["Cameras<br>(Base & Wrist)"]
    end
    Router["Wireless Router"]
    Phone["Mobile Phone<br>(Teleoperation Interface)"]
    GPULaptop["GPU Laptop<br>(Policy Inference)"]
    DevMachine["Development Machine<br>(Monitoring & Development)"]
    
    Phone --> Router
    GPULaptop --> Router
    DevMachine --> Router
    Router --> MiniPC
    MiniPC --> BaseHW
    MiniPC --> ArmHW
    MiniPC --> Cameras
```

Sources: [README.md:39-48](), [README.md:60-71]()

## Working with the Simulation Environment

The simulation environment allows you to experiment with TidyBot2 without physical hardware. It provides the same interfaces as the real robot, making it ideal for development and testing.

### Starting the Simulation

The simulation uses MuJoCo to simulate the robot and environment. Here's how to run the simulation:

```python
from mujoco_env import MujocoEnv

# Initialize the simulation environment
env = MujocoEnv(show_images=True)  # Set show_images=True to view camera feeds
env.reset()

# Run simulation
try:
    # Your control code here
    pass
finally:
    env.close()  # Always close the environment properly
```

### Basic Control Example

```python
import time
import numpy as np
from constants import POLICY_CONTROL_PERIOD
from mujoco_env import MujocoEnv

env = MujocoEnv(show_images=True)
env.reset()
try:
    for _ in range(100):
        # Example action
        action = {
            'base_pose': 0.1 * np.random.rand(3) - 0.05,        # [x, y, θ]
            'arm_pos': 0.1 * np.random.rand(3) + np.array([0.55, 0.0, 0.4]),  # [x, y, z]
            'arm_quat': np.random.rand(4),                      # [x, y, z, w]
            'gripper_pos': np.random.rand(1),                   # [0-1]
        }
        env.step(action)
        obs = env.get_obs()
        time.sleep(POLICY_CONTROL_PERIOD)
finally:
    env.close()
```

Sources: [README.md:302-324]()

## Phone Teleoperation

The phone teleoperation interface is a critical component for controlling the robot and collecting demonstration data. It provides an intuitive way to control both the mobile base and robotic arm.

### Teleoperation Architecture

```mermaid
flowchart TD
    subgraph "Phone Teleoperation System"
        PhoneWebApp["Phone Web App<br>(Browser Interface)"]
        TeleopPolicy["TeleopPolicy Class<br>(policies.py)"]
        WebServer["Web Server<br>(Flask)"]
    end
    
    subgraph "Robot Control"
        EnvInterface["Environment Interface<br>(RealEnv/MujocoEnv)"]
        BaseManager["Base RPC Manager"]
        ArmManager["Arm RPC Manager"]
    end
    
    subgraph "Data Storage"
        EpisodeWriter["Episode Writer<br>(Data Recording)"]
    end
    
    PhoneWebApp -- "WebSocket<br>Pose Data" --> WebServer
    WebServer -- "Pose Commands" --> TeleopPolicy
    TeleopPolicy -- "Actions" --> EnvInterface
    
    EnvInterface -- "Base Commands" --> BaseManager
    EnvInterface -- "Arm Commands" --> ArmManager
    
    TeleopPolicy -- "Store Data" --> EpisodeWriter
    EnvInterface -- "Observations" --> TeleopPolicy
```

### Running Teleoperation

To use phone teleoperation:

1. Start the teleoperation server:
   ```bash
   # For simulation
   python teleop.py --sim
   
   # For real robot
   python teleop.py
   ```

2. Access the teleoperation interface:
   - Connect your phone to the same network as the development machine/robot
   - Navigate to `http://<server-ip>:5000` in your phone's browser
   - Use the interface controls to move the robot

3. Controlling the robot:
   - Base control: tap and drag in the base view
   - Arm control: tap and drag in the arm view
   - Gripper control: use the gripper slider

Sources: [README.md:378-402]()

## Data Collection and Management

TidyBot2 uses imitation learning, which requires collecting demonstration data. This section explains how to collect, manage, and validate demonstration data.

### Data Collection Workflow

```mermaid
flowchart LR
    subgraph "Data Collection"
        Teleop["Teleop Interface"]
        Record["Episode Recording<br>(teleop.py)"]
    end
    
    subgraph "Data Validation"
        Replay["Episode Replay<br>(replay_episodes.py)"]
        EpisodeReader["Episode Reader"]
    end
    
    subgraph "Data Processing"
        Convert["Conversion Script<br>(convert_to_robomimic_hdf5.py)"]
        HDF5["HDF5 Dataset"]
    end
    
    Teleop --> Record
    Record -- "Stores to --output-dir" --> EpisodeDir["Episode Directory<br>(data/demos by default)"]
    EpisodeDir --> Replay
    EpisodeDir --> EpisodeReader
    EpisodeReader --> Convert
    Convert --> HDF5
```

### Recording Demonstrations

To collect demonstration data, use the `--record` flag when running teleoperation:

```bash
# Record demonstrations in simulation
python teleop.py --sim --record

# Record demonstrations on real robot
python teleop.py --record
```

By default, episodes are stored in the `data/demos` directory. You can specify a different output directory with `--output-dir`.

### Replaying and Validating Demonstrations

To replay and validate collected demonstrations:

```bash
# Replay episodes in simulation
python replay_episodes.py --sim --input-dir data/demos

# Show images during replay
python replay_episodes.py --sim --input-dir data/demos --show-images

# Execute proprioception observations as actions
python replay_episodes.py --sim --input-dir data/demos --execute-obs
```

For the sample data:

```bash
python replay_episodes.py --sim --input-dir data/sim-v1
```

### Converting Data for Policy Training

Before training a policy, convert the demonstration data to the robomimic HDF5 format:

```bash
python convert_to_robomimic_hdf5.py --input-dir data/demos --output-path data/demos.hdf5
```

Sources: [README.md:161-202]()

## Policy Training

TidyBot2 uses the diffusion_policy framework for training imitation learning policies. This section explains how to prepare data and train a policy.

### Policy Training Workflow

```mermaid
flowchart TB
    subgraph "Data Preparation"
        HDF5["Dataset in HDF5 Format<br>(data/demos.hdf5)"]
    end
    
    subgraph "Training Configuration"
        TrainConfig["Training Config<br>(train_diffusion_unet_real_hybrid_workspace)"]
        TaskConfig["Task Config<br>(task/square_image_abs.yaml)"]
    end
    
    subgraph "Training Process"
        Train["Training Script<br>(train.py in diffusion_policy)"]
        Checkpoints["Model Checkpoints"]
    end
    
    HDF5 --> Train
    TrainConfig --> Train
    TaskConfig --> Train
    Train --> Checkpoints
```

### Training Steps

1. Ensure the HDF5 dataset is in the correct location in the diffusion_policy repo:
   ```bash
   # Copy the HDF5 file to the diffusion_policy data directory
   cp data/demos.hdf5 ~/diffusion_policy/data/
   ```

2. Patch the diffusion_policy codebase:
   ```bash
   # Apply the patch from tidybot2
   cd ~/diffusion_policy
   git checkout 548a52b  # Last tested commit
   git apply ~/tidybot2/diffusion-policy.patch
   ```

3. Configure the task:
   - Edit the task configuration file `~/diffusion_policy/diffusion_policy/config/task/square_image_abs.yaml`
   - Change the `name` field to your task name (e.g., `sim-v1`)

4. Start the training process:
   ```bash
   cd ~/diffusion_policy
   python train.py --config-name=train_diffusion_unet_real_hybrid_workspace
   ```

Training progress will be logged, and checkpoints will be saved to the output directory.

Sources: [README.md:203-257]()

## Policy Inference and Deployment

Once a policy is trained, it can be deployed for controlling the robot. TidyBot2 uses a client-server architecture for policy inference.

### Policy Inference Architecture

```mermaid
flowchart LR
    subgraph "GPU Laptop"
        DiffusionModel["Diffusion Policy Model"]
        PolicyWrapper["PolicyWrapper Class<br>(policy_server.py)"]
        ZMQServer["ZMQ Server<br>(policy_server.py)"]
    end
    
    subgraph "Client Machine"
        ZMQClient["ZMQ Client"]
        RemotePolicy["RemotePolicy Class<br>(policies.py)"]
        EnvInterface["Environment Interface<br>(RealEnv/MujocoEnv)"]
    end
    
    DiffusionModel --> PolicyWrapper
    PolicyWrapper --> ZMQServer
    ZMQServer <--> ZMQClient
    ZMQClient --> RemotePolicy
    RemotePolicy --> EnvInterface
    EnvInterface -- "Observations" --> RemotePolicy
    RemotePolicy -- "Observations" --> ZMQClient
    ZMQClient -- "Observations" --> ZMQServer
    ZMQServer -- "Observations" --> PolicyWrapper
    PolicyWrapper -- "Observations" --> DiffusionModel
```

### Starting the Policy Server

On the GPU laptop:

```bash
cd ~/diffusion_policy
python policy_server.py --ckpt-path data/outputs/[timestamp]_train_diffusion_unet_hybrid_[task]/checkpoints/[checkpoint-file].ckpt
```

For the sample checkpoint:

```bash
python policy_server.py --ckpt-path data/outputs/2024.10.08/23.42.04_train_diffusion_unet_hybrid_sim-v1/checkpoints/epoch=0500-train_loss=0.001.ckpt
```

### Creating an SSH Tunnel for ZMQ

From your client machine, create an SSH tunnel to the GPU laptop:

```bash
ssh -L 5555:localhost:5555 <gpu-laptop-hostname>
```

### Running Policy Rollouts

In simulation:

```bash
# Running policy inference in simulation
python policy_rollout.py --sim

# Continue running for a specified number of episodes
python policy_rollout.py --sim --num-episodes 10
```

On the real robot:

```bash
# Running policy inference on the real robot
python policy_rollout.py

# Continue running for a specified number of episodes
python policy_rollout.py --num-episodes 10
```

Sources: [README.md:258-293](), [README.md:474-557]()

## Advanced Usage

### Base Controller

The base controller can be used directly for low-level control of the mobile base. There are two interfaces available:

1. RPC Server (recommended for most users)
2. Direct Vehicle class usage (for advanced users)

#### Using the Base RPC Server

```python
import time
import numpy as np
from base_server import BaseManager
from constants import BASE_RPC_HOST, BASE_RPC_PORT, RPC_AUTHKEY
from constants import POLICY_CONTROL_PERIOD

manager = BaseManager(address=(BASE_RPC_HOST, BASE_RPC_PORT), authkey=RPC_AUTHKEY)
manager.connect()
base = manager.Base()
try:
    base.reset()
    # Example: Rotate in place
    for i in range(75):
        base.execute_action({'base_pose': np.array([0.0, 0.0, min(1.0, i / 50) * 3.14])})
        print(base.get_state())
        time.sleep(POLICY_CONTROL_PERIOD)
finally:
    base.close()
```

#### Low-Level Velocity Control

```python
import time
import numpy as np
from base_controller import Vehicle
from constants import POLICY_CONTROL_PERIOD

vehicle = Vehicle(max_vel=(0.25, 0.25, 0.79))
vehicle.start_control()
try:
    # Example: Rotate in place
    for _ in range(50):
        vehicle.set_target_velocity(np.array([0.0, 0.0, 0.39]))
        print(f'Vehicle - x: {vehicle.x} dx: {vehicle.dx}')
        time.sleep(POLICY_CONTROL_PERIOD)
finally:
    vehicle.stop_control()
```

Sources: [README.md:582-631]()

### Arm Controller

Similar to the base controller, the arm has both an RPC interface and a low-level interface.

#### Using the Arm RPC Server

```python
import time
import numpy as np
from arm_server import ArmManager
from constants import ARM_RPC_HOST, ARM_RPC_PORT, RPC_AUTHKEY
from constants import POLICY_CONTROL_PERIOD

manager = ArmManager(address=(ARM_RPC_HOST, ARM_RPC_PORT), authkey=RPC_AUTHKEY)
manager.connect()
arm = manager.Arm()
try:
    arm.reset()
    # Example: Move to a position
    for i in range(50):
        arm.execute_action({
            'arm_pos': np.array([0.135, 0.002, 0.211]),
            'arm_quat': np.array([0.706, 0.707, 0.029, 0.029]),
            'gripper_pos': np.zeros(1),
        })
        print(arm.get_state())
        time.sleep(POLICY_CONTROL_PERIOD)
finally:
    arm.close()
```

#### Using Gravity Compensation

```python
import time
from kinova import TorqueControlledArm, grav_comp_control_callback

arm = TorqueControlledArm()
try:
    arm.init_cyclic(grav_comp_control_callback)
    while arm.cyclic_running:
        time.sleep(0.01)
except KeyboardInterrupt:
    arm.stop_cyclic()
    arm.disconnect()
```

Sources: [README.md:742-780]()

## Troubleshooting

### Common Issues and Solutions

#### Policy Server Connection Issues

If you're having trouble connecting to the policy server:

1. Ensure the server is running on the GPU laptop
2. Verify the SSH tunnel is correctly set up
3. Check firewall settings on both machines
4. Try restarting the policy server and recreating the SSH tunnel

#### Camera Connection Issues

If cameras aren't working properly:

1. For the Logitech camera, check the USB connection and ensure the serial number in `BASE_CAMERA_SERIAL` matches your camera
2. For the Kinova camera, ensure you have OpenCV with GStreamer support
3. Try running the camera test scripts from the README

#### Latency Issues on Real Robot

If the real robot exhibits jerky movements or loud buzzing noises:

1. Ensure real-time controllers are running with appropriate process priority
2. Avoid running computationally intensive processes on the mini PC
3. Keep real-time processes lean and avoid importing heavy libraries

Sources: [README.md:72-87]()

---

# Page: Setup Instructions

# Setup Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides detailed instructions for setting up the TidyBot2 system. It covers both the simulation environment setup and the physical robot setup, including development environment preparation, GPU laptop configuration, network setup, and verification steps. For information on hardware assembly, please refer to the [Hardware Components](#3).

## 1. System Architecture Overview

Before setting up the system, it's important to understand how the different components interact.

### Simulation Setup Architecture

```mermaid
graph LR
    subgraph "Simulation Setup"
        DevMachine["Dev Machine"]
        Router["Wireless Router"]
        Phone["Mobile Phone"]
        GPULaptop["GPU Laptop"]
        
        Phone -->|"Teleoperation<br>Commands"| Router
        GPULaptop -->|"Policy<br>Inference"| Router
        Router --> DevMachine
        DevMachine -->|"Observations"| Router
        Router --> GPULaptop
    end
```

### Real Robot Setup Architecture

```mermaid
graph LR
    subgraph "Real Robot Setup"
        MiniPC["Mini PC<br>(Real-time Control)"]
        BaseController["Base Controller"]
        ArmController["Arm Controller"]
        BaseCamera["Base Camera"]
        WristCamera["Wrist Camera"]
        
        Router["Wireless Router"]
        Phone["Mobile Phone"]
        GPULaptop["GPU Laptop"]
        DevMachine["Dev Machine"]
        
        MiniPC --> BaseController
        MiniPC --> ArmController
        MiniPC --> BaseCamera
        MiniPC --> WristCamera
        
        Phone -->|"Teleoperation<br>Commands"| Router
        GPULaptop -->|"Policy<br>Inference"| Router
        DevMachine -->|"Development<br>Commands"| Router
        
        Router --> MiniPC
        MiniPC -->|"Observations"| Router
        Router --> GPULaptop
    end
```

Sources: [README.md:38-48](), [README.md:59-71]()

## 2. Prerequisites

### Required Hardware

For simulation:
- Development machine (PC or laptop)
- GPU laptop (for policy training and inference)
- Mobile phone (for teleoperation)
- Wireless router (for communication)

Additional for real robot:
- Mini PC (for real-time control)
- Physical robot hardware (base, arm, cameras)

### Required Software

| Component | Required Software |
|-----------|-------------------|
| Dev Machine | Mamba (Miniforge), Python 3.10.14 |
| GPU Laptop | Mamba, `diffusion_policy` repository |
| Mobile Phone | Modern web browser |
| Mini PC | Real-time Linux configuration |

Sources: [README.md:90-92]()

## 3. Development Environment Setup

The development machine is where you'll run the TidyBot2 codebase, including the simulation environment if you're not using a physical robot.

### Installing Mamba

1. Install Mamba following the [official instructions](https://mamba.readthedocs.io/en/latest/installation/mamba-installation.html) (Miniforge distribution).

2. Create and configure the Mamba environment:

```bash
mamba create -n tidybot2 python=3.10.14
mamba activate tidybot2
pip install -r requirements.txt
```

Sources: [README.md:90-100]()

## 4. GPU Laptop Setup

The GPU laptop handles policy training and inference, which requires significant computational resources.

### Setting up diffusion_policy

1. Set up the `diffusion_policy` repository on the GPU laptop:

```bash
git clone https://github.com/real-stanford/diffusion_policy.git
cd diffusion_policy
```

2. Follow the installation instructions in the `diffusion_policy` repository to set up the `robodiff` Mamba environment.

### Setting up the TidyBot2 Repository

1. Clone the TidyBot2 repository on the GPU laptop:

```bash
git clone https://github.com/jimmyyhwu/tidybot2.git
```

### Validating the Setup (Optional)

To validate your GPU laptop setup, you can run a test training job:

1. Download the `robomimic_image` dataset:

```bash
cd ~/diffusion_policy
mkdir data && cd data
wget https://diffusion-policy.cs.columbia.edu/data/training/robomimic_image.zip
unzip robomimic_image.zip && cd ..
```

2. Start a training run:

```bash
mamba activate robodiff
python train.py --config-name=train_diffusion_unet_real_hybrid_workspace task=square_image_abs
```

Sources: [README.md:102-135]()

## 5. Network Configuration

All components in the TidyBot2 system communicate via a wireless router. This section explains how to set up the network configuration.

```mermaid
flowchart TD
    subgraph "Network Configuration"
        Router["Router<br>192.168.1.1"]
        
        subgraph "Development Environment"
            DevMachine["Dev Machine<br>192.168.1.10"]
            GPULaptop["GPU Laptop<br>192.168.1.20"]
            Phone["Mobile Phone<br>192.168.1.30"]
        end
        
        subgraph "Robot System"
            MiniPC["Mini PC<br>192.168.1.100"]
        end
        
        DevMachine <--> Router
        GPULaptop <--> Router
        Phone <--> Router
        MiniPC <--> Router
    end
```

### Basic Network Setup

1. Connect all devices (dev machine, GPU laptop, phone, mini PC) to the same wireless network.

2. For optimal performance, consider assigning static IP addresses to each device in your router's configuration.

3. Ensure all devices can ping each other on the network:

```bash
ping <device-ip-address>
```

### Policy Server Connection

To connect between the GPU laptop (policy server) and the client machine (dev machine or mini PC):

1. On the GPU laptop, start the policy server:

```bash
cd ~/diffusion_policy
mamba activate robodiff
python policy_server.py --ckpt-path <path-to-checkpoint>
```

2. On the client machine, create an SSH tunnel to the GPU laptop:

```bash
ssh -L 5555:localhost:5555 <gpu-laptop-username>@<gpu-laptop-ip>
```

Sources: [README.md:47-48](), [README.md:59-71](), [README.md:504-519]()

## 6. Mini PC Setup (For Real Robot)

If you're using a physical robot, the mini PC runs the real-time controllers for the base and arm. This section provides instructions for setting up the mini PC.

### Real-Time Configuration

For optimal controller performance, the mini PC should be configured to minimize latencies:

1. Follow the detailed software setup instructions in the [Software](https://tidybot2.github.io/docs/software) documentation page to configure the mini PC.

2. Important considerations for real-time performance:
   - Run robot controllers with real-time process priority
   - Keep real-time processes lean (avoid importing heavy libraries)
   - Run all heavy computation (deep learning, point cloud processing) on separate machines

### Starting the Controllers

To start the controllers on the mini PC:

1. Start a `tmux` session with two windows:

```bash
tmux new -s tidybot
```

2. In the first window, start the base controller:

```bash
python base_server.py
```

3. Press `Ctrl+B` then `c` to create a new window, and start the arm controller:

```bash
python arm_server.py
```

Sources: [README.md:72-86](), [README.md:333-346](), [README.md:742-780]()

## 7. Verification

After completing the setup, it's important to verify that all components are working correctly.

### Verifying the Simulation Environment

```mermaid
sequenceDiagram
    participant DevMachine as "Dev Machine"
    participant Environment as "MujocoEnv"
    participant Policy as "Policy"
    
    DevMachine->>Environment: Create MujocoEnv
    Environment->>DevMachine: Return env instance
    DevMachine->>Environment: env.reset()
    DevMachine->>Policy: Create Policy
    DevMachine->>Policy: policy.reset()
    loop For each step
        DevMachine->>Environment: env.get_obs()
        Environment->>DevMachine: Return observations
        DevMachine->>Policy: policy.step(obs)
        Policy->>DevMachine: Return action
        DevMachine->>Environment: env.step(action)
    end
    DevMachine->>Environment: env.close()
```

Run the following test code to verify your simulation setup:

```python
import time
import numpy as np
from constants import POLICY_CONTROL_PERIOD
from mujoco_env import MujocoEnv

env = MujocoEnv(show_images=True)
env.reset()
try:
    for _ in range(100):
        action = {
            'base_pose': 0.1 * np.random.rand(3) - 0.05,
            'arm_pos': 0.1 * np.random.rand(3) + np.array([0.55, 0.0, 0.4]),
            'arm_quat': np.random.rand(4),
            'gripper_pos': np.random.rand(1),
        }
        env.step(action)
        obs = env.get_obs()
        print([(k, v.shape) if v.ndim == 3 else (k, v) for (k, v) in obs.items()])
        time.sleep(POLICY_CONTROL_PERIOD)
finally:
    env.close()
```

### Verifying the Phone Teleoperation

To verify that phone teleoperation is working:

1. Start the phone teleoperation interface by following the instructions in the [Running Teleoperation](#7.2) page.

2. Run this test code to print actions received from the phone:

```python
import time
import numpy as np
from constants import POLICY_CONTROL_PERIOD
from policies import TeleopPolicy

obs = {
    'base_pose': np.zeros(3),
    'arm_pos': np.zeros(3),
    'arm_quat': np.array([0.0, 0.0, 0.0, 1.0]),
    'gripper_pos': np.zeros(1),
    'base_image': np.zeros((640, 360, 3)),
    'wrist_image': np.zeros((640, 480, 3)),
}
policy = TeleopPolicy()
policy.reset()  # Wait for user to press "Start episode"
while True:
    action = policy.step(obs)
    print(action)
    time.sleep(POLICY_CONTROL_PERIOD)
```

### Verifying the Real Robot Setup (If Applicable)

1. Start the base and arm servers as described in the Mini PC Setup section.

2. Run this test code on the mini PC to verify that the robot responds to commands:

```python
import time
import numpy as np
from constants import POLICY_CONTROL_PERIOD
from real_env import RealEnv

env = RealEnv()
env.reset()
try:
    # Move the base slightly forward
    for _ in range(20):
        action = {
            'base_pose': np.array([0.1, 0.0, 0.0]),
            'arm_pos': env.get_obs()['arm_pos'],
            'arm_quat': env.get_obs()['arm_quat'],
            'gripper_pos': np.zeros(1),
        }
        env.step(action)
        time.sleep(POLICY_CONTROL_PERIOD)
    
    # Return to starting position
    for _ in range(20):
        action = {
            'base_pose': np.zeros(3),
            'arm_pos': env.get_obs()['arm_pos'],
            'arm_quat': env.get_obs()['arm_quat'],
            'gripper_pos': np.zeros(1),
        }
        env.step(action)
        time.sleep(POLICY_CONTROL_PERIOD)
finally:
    env.close()
```

Sources: [README.md:302-324](), [README.md:349-372](), [README.md:382-406]()

## 8. Troubleshooting

### Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Loud buzzing noise from motors | Latency in real-time control loop | Ensure mini PC is properly configured for real-time control |
| Shaky arm movements | "Following errors" due to latency | Check for heavy processes running on the mini PC |
| Inaccurate base odometry | Latency issues | Ensure controllers are running with real-time priority |
| Policy server connection failure | Network issues | Check SSH tunnel and firewall settings |
| Camera not working | Driver issues | Verify OpenCV with GStreamer support is installed |
| Phone teleoperation not working | Network connectivity | Ensure phone and robot are on the same network |

### Performance Recommendations

For optimal performance with the real robot:
- Run real-time controllers with isolated processes
- Avoid importing non-time-sensitive components in real-time processes
- Run all heavy computation on separate machines
- Use the provided RPC servers to interface with controllers
- Do not use Python's `Process` class for real-time processes

Sources: [README.md:72-86]()

## 9. Next Steps

After completing the setup, you can proceed to:

1. Learn how to use the teleoperation interfaces in [Running Teleoperation](#7.2)
2. Collect data and train new policies using [Training New Policies](#7.3)

Sources: [README.md:137-269]()

---

# Page: Running Teleoperation

# Running Teleoperation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [gamepad_teleop.py](gamepad_teleop.py)

</details>



This document provides comprehensive instructions for setting up and using the teleoperation interfaces available in the TidyBot2 system. Teleoperation is crucial for both directly controlling the robot and for collecting demonstration data used in imitation learning. For information about training policies from the collected teleoperation data, see [Training New Policies](#7.3).

## Teleoperation Options Overview

TidyBot2 offers two primary teleoperation interfaces:

1. **Phone Teleoperation** - The primary interface that provides control of both the mobile base and arm through an intuitive web application
2. **Gamepad Teleoperation** - A secondary interface primarily used for debugging the base controller

```mermaid
graph TD
    subgraph "Teleoperation Options"
        Phone["Phone Teleop Interface"]
        Gamepad["Gamepad Teleop"]
    end
    
    subgraph "RPC Service Layer"
        BaseServer["BaseServer"]
        ArmServer["ArmServer"]
    end
    
    subgraph "Hardware Layer"
        Base["Mobile Base"]
        Arm["Robotic Arm"]
    end
    
    Phone --> BaseServer
    Phone --> ArmServer
    Gamepad --> BaseServer
    
    BaseServer --> Base
    ArmServer --> Arm
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Phone,Gamepad,BaseServer,ArmServer,Base,Arm component;
```

Sources: [README.md:144-151]()

## System Architecture for Teleoperation

Teleoperation relies on a distributed system architecture where different components communicate over a wireless network:

```mermaid
flowchart LR
    subgraph "Teleoperation Components"
        Phone["Mobile Phone<br>Web Browser"]
        Gamepad["Gamepad Controller<br>F710"]
    end
    
    subgraph "Network Layer"
        Router["Wireless Router"]
    end
    
    subgraph "Computing Devices"
        MiniPC["Mini PC<br>(Real-time Controllers)"]
        DevMachine["Dev Machine<br>(Simulation)"]
    end
    
    subgraph "Control Layer"
        BaseRPC["BaseServer<br>(RPC Service)"]
        ArmRPC["ArmServer<br>(RPC Service)"]
        TeleopPolicy["TeleopPolicy<br>Class"]
    end
    
    Phone -- "HTTP/WebSocket" --> Router
    Gamepad --> DevMachine
    Gamepad --> MiniPC
    
    Router --> MiniPC
    Router --> DevMachine
    
    MiniPC --> BaseRPC
    MiniPC --> ArmRPC
    
    DevMachine --> TeleopPolicy
    
    TeleopPolicy -- "Commands" --> BaseRPC
    TeleopPolicy -- "Commands" --> ArmRPC
```

Sources: [README.md:38-48](), [README.md:59-71]()

## Phone Teleoperation

The phone teleop interface is the primary method for controlling the robot, especially when collecting demonstration data for imitation learning. It uses a web browser-based interface that communicates with the TidyBot2 system through a wireless network.

### Setup Requirements

To use phone teleoperation, you'll need:

1. A wireless router connecting all devices
2. A smartphone with a modern web browser
3. RPC servers running on the robot's mini PC (or simulation environment)

### Starting Phone Teleoperation

1. **Start the RPC servers**: 
   - For real robot: Start both `base_server.py` and `arm_server.py` on the mini PC
   - For simulation: Start the simulation environment

2. **Connect to the web interface**: 
   - Ensure your phone is connected to the same wireless network
   - Open a web browser on your phone
   - Navigate to the teleoperation web app URL (typically served by the dev machine or mini PC)

3. **Initialize the connection**: 
   - Press "Start Episode" on the phone interface to establish control
   - The robot will now respond to your phone's movements

### Using the Phone Teleoperation Interface

The phone interface provides an intuitive control method where the phone's position and orientation in space control the robot:

```mermaid
graph TD
    subgraph "Phone Interface Controls"
        PhonePos["Phone Position<br>Controls Arm Position"]
        PhoneRot["Phone Orientation<br>Controls Arm Orientation"]
        TouchScreen["Touch Screen Controls<br>- Base Movement<br>- Gripper<br>- Reset<br>- Start/Stop Episode"]
    end
    
    subgraph "TeleopPolicy Class"
        PolicyObj["TeleopPolicy Object"]
        ResetMethod["reset() Method<br>Waits for Start Episode"]
        StepMethod["step(obs) Method<br>Returns Action Dict"]
    end
    
    subgraph "Action Dictionary"
        BaseAction["base_pose: np.array[3]"]
        ArmPosAction["arm_pos: np.array[3]"]
        ArmQuatAction["arm_quat: np.array[4]"]
        GripperAction["gripper_pos: np.array[1]"]
    end
    
    PhonePos --> PolicyObj
    PhoneRot --> PolicyObj
    TouchScreen --> PolicyObj
    
    PolicyObj --> ResetMethod
    PolicyObj --> StepMethod
    
    StepMethod --> BaseAction
    StepMethod --> ArmPosAction
    StepMethod --> ArmQuatAction
    StepMethod --> GripperAction
```

Sources: [README.md:376-402]()

### Code Example for Using Phone Teleoperation

Here's a basic example of using the `TeleopPolicy` class to interact with the phone teleoperation interface:

```python
import time
import numpy as np
from constants import POLICY_CONTROL_PERIOD
from policies import TeleopPolicy

# Initialize observations (will be updated in a real implementation)
obs = {
    'base_pose': np.zeros(3),
    'arm_pos': np.zeros(3),
    'arm_quat': np.array([0.0, 0.0, 0.0, 1.0]),
    'gripper_pos': np.zeros(1),
    'base_image': np.zeros((640, 360, 3)),
    'wrist_image': np.zeros((480, 640, 3)),
}

# Create policy and wait for user to press "Start episode"
policy = TeleopPolicy()
policy.reset()  

# Main control loop
while True:
    action = policy.step(obs)
    print(action)
    time.sleep(POLICY_CONTROL_PERIOD)
```

Sources: [README.md:382-402]()

### Visualizing Poses in Mujoco

You can also visualize the poses sent from the phone teleoperation interface using the Mujoco visualization tool:

```mermaid
graph LR
    subgraph "Phone Teleoperation"
        Phone["Phone Web App"]
    end
    
    subgraph "Visualization Components"
        TeleopPolicy["TeleopPolicy Class"]
        MujocoViewer["Mujoco Viewer"]
        MocapBody["Mocap Body<br>(target)"]
    end
    
    Phone -- "WebSocket" --> TeleopPolicy
    TeleopPolicy -- "arm_pos, arm_quat" --> MujocoViewer
    MujocoViewer -- "Updates" --> MocapBody
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Phone,TeleopPolicy,MujocoViewer,MocapBody component;
```

Sources: [README.md:413-463]()

## Gamepad Teleoperation

The gamepad teleoperation interface is primarily intended for debugging the base controller. It provides direct velocity control of the mobile base using a Logitech F710 gamepad.

### Setup and Usage

1. Connect a Logitech F710 gamepad to the dev machine or mini PC
2. Run the `gamepad_teleop.py` script
3. Press the "Start" button on the gamepad to initialize control
4. Hold down either the left bumper (local frame) or right bumper (global frame) while using the joysticks

```mermaid
graph TD
    subgraph "Gamepad Controls"
        StartButton["Start Button<br>(Begin Control)"]
        BackButton["Back Button<br>(Stop Control)"]
        LeftBumper["Left Bumper<br>(Local Frame Control)"]
        RightBumper["Right Bumper<br>(Global Frame Control)"]
        LeftStick["Left Analog Stick<br>(X/Y Movement)"]
        RightStick["Right Analog Stick<br>(Rotation)"]
    end
    
    subgraph "GamepadTeleop Class"
        InitMethod["__init__()<br>Initialize Joystick"]
        RunMethod["run()<br>Main Control Loop"]
    end
    
    subgraph "Vehicle Controller"
        VehicleObj["Vehicle Object"]
        SetVelocityMethod["set_target_velocity()"]
        SetPositionMethod["set_target_position()"]
    end
    
    StartButton --> RunMethod
    BackButton --> RunMethod
    LeftBumper --> RunMethod
    RightBumper --> RunMethod
    LeftStick --> RunMethod
    RightStick --> RunMethod
    
    RunMethod --> VehicleObj
    VehicleObj --> SetVelocityMethod
    VehicleObj --> SetPositionMethod
```

Sources: [gamepad_teleop.py:23-77]()

### Frame of Reference

The gamepad teleoperation supports two control frames:

1. **Local Frame** (using left bumper): Movements are relative to the robot's current orientation
2. **Global Frame** (using right bumper): Movements are relative to the world coordinate system

This table summarizes the control mapping:

| Gamepad Control | Robot Action |
|-----------------|--------------|
| Left stick up/down | Forward/backward movement |
| Left stick left/right | Left/right movement |
| Right stick left/right | Rotation |
| Start button | Initialize controller |
| Back button | Stop controller |
| Left bumper (hold) | Enable control in local frame |
| Right bumper (hold) | Enable control in global frame |

Sources: [gamepad_teleop.py:34-74]()

## Data Collection with Teleoperation

One of the primary purposes of the teleoperation interface is to collect demonstration data for imitation learning. When the phone teleoperation interface is used, data can be recorded as episodes.

### Recording an Episode

1. Start the teleoperation interface as described above
2. Begin the recording process (typically by setting a record flag or using a dedicated script)
3. Perform the demonstration task using the teleoperation interface
4. End the recording when the demonstration is complete

### Verifying Recorded Data

After collecting data, you can verify it by replaying episodes:

```python
python replay_episodes.py --sim --input-dir data/demos
```

For more detailed visualization:

```python
# Show images during replay
python replay_episodes.py --sim --input-dir data/demos --show-images

# Execute observations as actions
python replay_episodes.py --sim --input-dir data/demos --execute-obs
```

Sources: [README.md:146-182]()

## Integrating with Policy Training

The data collected during teleoperation is used to train imitation learning policies. This involves:

1. Converting the collected episodes to the robomimic HDF5 format
2. Training a diffusion policy on the converted data
3. Deploying the trained policy for autonomous control

The details of this pipeline are covered in [Training New Policies](#7.3).

```mermaid
flowchart LR
    subgraph "Teleoperation Data Collection"
        Teleop["Phone Teleoperation"]
        EpisodeData["Recorded Episodes"]
    end
    
    subgraph "Data Processing"
        ConvertScript["convert_to_robomimic_hdf5.py"]
        HDF5File["Robomimic HDF5 File"]
    end
    
    subgraph "Policy Learning"
        Training["Diffusion Policy Training"]
        Deployment["Policy Deployment"]
    end
    
    Teleop -- "Record Data" --> EpisodeData
    EpisodeData --> ConvertScript
    ConvertScript --> HDF5File
    HDF5File --> Training
    Training --> Deployment
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Teleop,EpisodeData,ConvertScript,HDF5File,Training,Deployment component;
```

Sources: [README.md:203-231]()

## Troubleshooting

Common issues and their solutions when using teleoperation:

| Issue | Possible Solution |
|-------|-------------------|
| Phone not connecting to teleoperation interface | Ensure phone is on the same wireless network |
| Gamepad not recognized | Check gamepad connection and battery status |
| Robot not responding to commands | Verify RPC servers are running with real-time priority |
| Jerky or unstable movement | Check for network latency or controller process interference |
| Base making buzzing noises | Indicates latency issues in the real-time control loop |

Sources: [README.md:72-86]()

---

# Page: Training New Policies

# Training New Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [convert_to_robomimic_hdf5.py](convert_to_robomimic_hdf5.py)
- [diffusion-policy.patch](diffusion-policy.patch)

</details>



This guide explains the complete process for training new policies with TidyBot2, from data collection to deployment. It covers teleoperation data collection, data conversion, policy training with diffusion policy, and deploying trained models.

For running pre-trained policies, see [Policy Inference and Deployment](#6.2).

## Learning Pipeline Overview

The TidyBot2 policy learning pipeline follows these steps:

```mermaid
flowchart LR
    subgraph "Data Collection"
        PhoneTeleop["Phone Teleoperation"]
        EpisodeStorage["Episode Storage"]
    end
    
    subgraph "Data Processing"
        ConvertHDF5["convert_to_robomimic_hdf5.py"]
        Dataset["HDF5 Dataset"]
    end
    
    subgraph "Policy Training"
        DiffusionPolicy["Diffusion Policy Training"]
        ModelCheckpoint["Model Checkpoint"]
    end
    
    subgraph "Deployment"
        PolicyServer["Policy Server"]
        RemotePolicy["Remote Policy Client"]
    end
    
    PhoneTeleop -->|"Collected episodes"| EpisodeStorage
    EpisodeStorage -->|"Raw episodes"| ConvertHDF5
    ConvertHDF5 -->|"Standardized format"| Dataset
    Dataset -->|"Training data"| DiffusionPolicy
    DiffusionPolicy -->|"Saved model"| ModelCheckpoint
    ModelCheckpoint -->|"Load model"| PolicyServer
    PolicyServer <-->|"ZMQ communication"| RemotePolicy
```

Sources: [README.md:138-196]()

## 1. Collecting Data Through Teleoperation

The first step to train a new policy is collecting high-quality demonstration data using the phone teleoperation interface.

### Setup for Data Collection

1. Connect your phone to the teleoperation web app
2. Follow these steps to start recording episodes:

```mermaid
sequenceDiagram
    participant Operator
    participant Phone as Phone Interface
    participant Robot as TidyBot2
    participant Storage as Episode Storage
    
    Operator->>Phone: Connect to teleoperation web app
    Phone->>Robot: Establish connection
    Operator->>Phone: Press "Start Recording"
    Phone->>Storage: Initialize new episode
    loop Recording
        Operator->>Phone: Control robot
        Phone->>Robot: Send control commands
        Robot->>Storage: Store observations
        Robot->>Storage: Store actions
    end
    Operator->>Phone: Press "Stop Recording"
    Storage->>Storage: Finalize episode
```

Recorded episodes are saved in the `data/demos` directory by default, with each episode stored in its own subdirectory containing observations, actions, and metadata.

Sources: [README.md:146-151]()

### Data Structure and Format

Each episode is stored with the following structure:

| Component | Description | Format |
|-----------|-------------|--------|
| Observations | Robot state and camera images | Dictionary with keys: `base_pose`, `arm_pos`, `arm_quat`, `gripper_pos`, `base_image`, `wrist_image` |
| Actions | Control commands | Dictionary with keys: `base_pose`, `arm_pos`, `arm_quat`, `gripper_pos` |
| Metadata | Recording information | JSON with episode details |

### Validating Collected Data

After data collection, validate your data by replaying episodes:

```bash
python replay_episodes.py --sim --input-dir data/demos --show-images
```

You can execute any of these options:
- `--show-images`: Display camera images during replay
- `--execute-obs`: Execute proprioception observations as actions

Sources: [README.md:171-202]()

## 2. Converting Data for Training

Before training, data must be converted to the robomimic HDF5 format used by the diffusion policy codebase.

### Data Conversion Process

```mermaid
flowchart LR
    subgraph "Raw Data"
        Episodes["Episode Directories"]
        each["Each Directory Contains:
        - observations.npy
        - actions.npy
        - metadata.json"]
    end
    
    subgraph "Conversion Script"
        Reader["EpisodeReader"]
        Convert["convert_to_robomimic_hdf5.py"]
        Resize["Resize Images"]
        Transform["Transform Actions"]
    end
    
    subgraph "Output"
        HDF5["HDF5 File with:
        - Observations
        - Actions"]
    end
    
    Episodes --> Reader
    Reader --> Convert
    Convert --> Resize
    Resize --> Transform
    Transform --> HDF5
```

The conversion process:
1. Loads episode data
2. Resizes images to the required dimensions (84x84)
3. Converts arm quaternions to axis-angle representations
4. Concatenates all action components into a single vector
5. Stores the data in HDF5 format

Run the conversion script with:

```bash
python convert_to_robomimic_hdf5.py --input-dir data/demos --output-path data/demos.hdf5
```

Sources: [convert_to_robomimic_hdf5.py:17-59](), [README.md:208-211]()

## 3. Setting Up for Policy Training

The policy training happens on a separate GPU laptop running the diffusion_policy codebase.

### Environment Setup

1. Make sure you have the `diffusion_policy` repo set up with the `robodiff` Mamba environment
2. Copy the generated HDF5 file to the GPU laptop:
   ```bash
   scp data/demos.hdf5 user@gpu-laptop:~/diffusion_policy/data/
   ```
3. Apply the TidyBot2 patch to the diffusion policy codebase:
   ```bash
   cp ~/tidybot2/diffusion-policy.patch ~/diffusion_policy/
   cd ~/diffusion_policy
   git checkout 548a52b  # Last tested commit
   git apply diffusion-policy.patch
   ```

Sources: [README.md:214-243](), [diffusion-policy.patch:1-217]()

### Configuration Setup

The patch modifies several configuration files to work with the TidyBot2 data format:

1. Updates `square_image_abs.yaml` to match TidyBot2's observation and action structure
2. Modifies the normalizer to handle TidyBot2's action structure (base pose, arm pose, arm rotation, gripper)
3. Configures training hyperparameters in `train_diffusion_unet_real_hybrid_workspace.yaml`

Before training, update the task name in `diffusion_policy/config/task/square_image_abs.yaml`:

```yaml
name: your_task_name  # Change this to your task name (e.g., "cube_pickup")
```

Sources: [diffusion-policy.patch:16-87](), [README.md:244-248]()

## 4. Training the Policy

After setup, you can start training the diffusion policy on your collected data.

### Training Process

```mermaid
flowchart TD
    subgraph "Input"
        Dataset["HDF5 Dataset"]
    end
    
    subgraph "Diffusion Policy Training"
        Dataloader["RobomimicReplayImageDataset"]
        Model["UnetDiffusionPolicy"]
        Training["Training Loop"]
        Checkpoint["Checkpointing"]
        Validation["Validation"]
    end
    
    subgraph "Output"
        ModelCheckpoints["Saved Checkpoints"]
    end
    
    Dataset --> Dataloader
    Dataloader --> Training
    Model --> Training
    Training --> Validation
    Training --> Checkpoint
    Checkpoint --> ModelCheckpoints
```

Launch training with:

```bash
cd ~/diffusion_policy
mamba activate robodiff
python train.py --config-name=train_diffusion_unet_real_hybrid_workspace
```

The training process:
1. Loads data from the HDF5 file
2. Normalizes observations and actions
3. Trains a diffusion policy model
4. Saves checkpoints periodically

Sources: [README.md:250-256]()

### Training Parameters

Key parameters in the patched configuration:

| Parameter | Value | Description |
|-----------|-------|-------------|
| num_epochs | 601 | Total number of training epochs |
| checkpoint_every | 100 | Save checkpoint every N epochs |
| batch_size | 32 | Batch size for training |
| lr | 1e-4 | Learning rate |
| num_inference_steps | 16 | Diffusion steps for inference |
| val_ratio | 0.0 | Portion of data used for validation |

You can monitor the training progress in the terminal output and through TensorBoard.

Sources: [diffusion-policy.patch:133-156]()

## 5. Deploying Trained Policies

After training completes, you'll deploy the trained policy for inference on the robot.

### Setting Up the Policy Server

The policy server runs on the GPU laptop and provides an interface for the robot to query the policy:

```mermaid
sequenceDiagram
    participant Robot as Robot/Simulation
    participant Server as Policy Server
    participant Model as Diffusion Policy Model
    
    Robot->>Server: Connect via ZMQ
    Robot->>Server: Send reset request
    Server->>Model: Initialize model
    Server->>Robot: Confirm reset
    loop During operation
        Robot->>Server: Send observation
        Server->>Model: Run policy inference
        Model->>Server: Return action sequence
        Server->>Robot: Return next action
    end
```

1. Copy the policy server script:
   ```bash
   cp ~/tidybot2/policy_server.py ~/diffusion_policy/
   ```

2. Start the policy server with your trained model:
   ```bash
   cd ~/diffusion_policy
   mamba activate robodiff
   python policy_server.py --ckpt-path data/outputs/YYYY.MM.DD/HH.MM.SS_train_diffusion_unet_hybrid_your_task_name/checkpoints/epoch=XXXX-train_loss=X.XXX.ckpt
   ```

Sources: [README.md:258-287](), [README.md:471-496]()

### Running Policy on the Robot

To use the trained policy, you'll need to:

1. Create an SSH tunnel to the policy server:
   ```bash
   ssh -L 5555:localhost:5555 user@gpu-laptop
   ```

2. Run the policy on the robot (or in simulation):
   ```bash
   python run_policy.py --sim  # Use --sim for simulation, omit for real robot
   ```

The `RemotePolicy` class handles communication with the policy server and executes the predicted actions on the robot.

Sources: [README.md:497-557]()

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Solution |
|-------|-------------------|
| Data conversion errors | Ensure episodes are complete and contain all required observations |
| Training stalls | Check GPU memory usage and possibly reduce batch size |
| Poor policy performance | Collect more diverse demonstration data |
| Policy server connection issues | Verify SSH tunnel and network connectivity |
| High inference latency | Adjust `LATENCY_BUDGET` in policy server if needed |

### Latency Handling

The system uses a latency hiding mechanism to ensure smooth policy execution:

- The `PolicyWrapper` initiates the next inference step 200ms in advance
- This hides the policy inference latency (typically ~115ms)
- Adjust `LATENCY_BUDGET` if your GPU has different inference times

Sources: [README.md:471-496]()

## Best Practices

1. **Data Quality**: Focus on collecting diverse, high-quality demonstrations
2. **Validation**: Always validate collected data by replaying episodes before training
3. **Task Complexity**: Start with simpler tasks and gradually increase complexity
4. **Model Selection**: If a policy performs poorly, try training longer or collecting more data
5. **Development Cycle**: Use simulation for rapid development before deploying on the real robot

Sources: [README.md:208-289]()