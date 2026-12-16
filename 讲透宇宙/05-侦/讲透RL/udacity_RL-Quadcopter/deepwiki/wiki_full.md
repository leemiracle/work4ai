# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides an overview of the RL-Quadcopter repository, a Deep Reinforcement Learning system for autonomous quadcopter control. The system teaches AI agents to perform quadcopter flight tasks including takeoff, hover, and landing using reinforcement learning algorithms integrated with ROS (Robot Operating System) and a Unity-based simulator.

For detailed setup instructions, see [Getting Started](#2). For specific implementation details of the RL framework, see [RL Framework Architecture](#3). For ROS integration specifics, see [ROS Integration](#4).

## System Purpose and Architecture

The RL-Quadcopter system implements a complete reinforcement learning pipeline for quadcopter control tasks. The architecture consists of three main layers: the development environment, the RL framework, and the simulation environment, all orchestrated through ROS communication.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Development Environment"
        VM["RoboVM_V2.1.0<br/>Ubuntu 16.04 + ROS Kinetic"]
        Jupyter["RL-Quadcopter.ipynb<br/>Main Development Interface"]
        Requirements["requirements.txt<br/>Python Dependencies"]
    end
    
    subgraph "RL Framework Core"
        BaseTask["BaseTask<br/>Environment Interface"]
        BaseAgent["BaseAgent<br/>Learning Algorithm Interface"]
        Takeoff["tasks/takeoff.py<br/>Takeoff Task Implementation"]
        PolicySearch["agents/policy_search.py<br/>RandomPolicySearch Agent"]
    end
    
    subgraph "ROS Integration Layer"
        RLController["rl_controller_node<br/>Episode Management"]
        Launch["rl_controller.launch<br/>System Orchestration"]
        CMakeLists["CMakeLists.txt<br/>Package Build Configuration"]
    end
    
    subgraph "Simulation Environment"
        DroneSim["DroneSim<br/>Unity Simulator"]
        ROSSettings["ros_settings.txt<br/>Network Configuration"]
    end
    
    subgraph "Project Structure"
        CatkinWS["catkin_ws/<br/>ROS Workspace"]
        QuadControllerRL["quad_controller_rl/<br/>Main Package"]
    end
    
    %% Development connections
    VM --> Jupyter
    VM --> Requirements
    
    %% RL Framework connections
    BaseTask --> Takeoff
    BaseAgent --> PolicySearch
    Jupyter --> BaseTask
    Jupyter --> BaseAgent
    
    %% ROS Integration connections
    RLController --> BaseTask
    RLController --> BaseAgent
    Launch --> RLController
    CMakeLists --> Launch
    
    %% Simulation connections
    DroneSim --> ROSSettings
    ROSSettings --> RLController
    
    %% Project structure
    CatkinWS --> QuadControllerRL
    QuadControllerRL --> RLController
    QuadControllerRL --> Launch
```

**Sources:** [README.md:1-201](), [requirements.txt:1-7]()

## Core Components

The system implements a modular architecture with distinct components handling different aspects of the reinforcement learning pipeline. Each component is designed to be extensible and configurable for different flight tasks and learning algorithms.

### Component Interaction Flow

```mermaid
graph LR
    subgraph "Task Layer"
        TaskInterface["BaseTask<br/>Abstract Interface"]
        TakeoffTask["Takeoff<br/>tasks/takeoff.py"]
        HoverTask["Hover<br/>tasks/hover.py"]
        LandingTask["Landing<br/>tasks/landing.py"]
    end
    
    subgraph "Agent Layer"
        AgentInterface["BaseAgent<br/>Abstract Interface"]
        RandomPS["RandomPolicySearch<br/>agents/policy_search.py"]
        DDPG["DDPG<br/>agents/ddpg.py"]
        CustomAgent["Custom Agents<br/>User Implementations"]
    end
    
    subgraph "ROS Communication"
        ROSNode["rl_controller_node<br/>Episode Orchestration"]
        PoseMsg["geometry_msgs/Pose<br/>Position Data"]
        WrenchMsg["geometry_msgs/Wrench<br/>Control Commands"]
        IMUMsg["sensor_msgs/Imu<br/>Sensor Data"]
    end
    
    subgraph "Simulator Interface"
        UnityApp["DroneSim.exe<br/>Unity Application"]
        NetworkBridge["Network Bridge<br/>Host-VM Communication"]
    end
    
    %% Task inheritance
    TaskInterface -.-> TakeoffTask
    TaskInterface -.-> HoverTask
    TaskInterface -.-> LandingTask
    
    %% Agent inheritance
    AgentInterface -.-> RandomPS
    AgentInterface -.-> DDPG
    AgentInterface -.-> CustomAgent
    
    %% Main interaction loop
    ROSNode --> TaskInterface
    TaskInterface --> AgentInterface
    AgentInterface --> ROSNode
    
    %% ROS message flow
    ROSNode --> PoseMsg
    ROSNode --> WrenchMsg
    ROSNode --> IMUMsg
    
    %% Simulator integration
    UnityApp --> NetworkBridge
    NetworkBridge --> ROSNode
    
    %% Data flow
    PoseMsg --> TaskInterface
    IMUMsg --> TaskInterface
    TaskInterface --> WrenchMsg
```

**Sources:** [README.md:136-201](), [README.md:49-135]()

## Development Environment

The system operates within a carefully configured development environment designed to support ROS-based robotics development and reinforcement learning experimentation.

### Environment Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Operating System** | Ubuntu 16.04 LTS | ROS Kinetic compatibility |
| **ROS Distribution** | ROS Kinetic | Robot communication framework |
| **Python Version** | Python 3.x | Modern Python features |
| **Virtualization** | VirtualBox/VMware | Isolated development environment |
| **Build System** | catkin | ROS package compilation |
| **Development Interface** | Jupyter Notebook | Interactive development |

The recommended setup uses the `RoboVM_V2.1.0` virtual machine image, which provides a pre-configured environment with all necessary dependencies. The VM includes ROS Kinetic, Python 3, and development tools ready for immediate use.

**Sources:** [README.md:21-47](), [README.md:83-96]()

## Key Technologies and Dependencies

The system integrates multiple technologies to provide a complete reinforcement learning platform for quadcopter control:

### Python Dependencies

The core Python packages required for the system are defined in `requirements.txt`:

- `pyyaml`: Configuration file parsing
- `numpy`: Numerical computations
- `jupyter`: Interactive development environment
- `gym`: OpenAI Gym interface compatibility
- `catkin_pkg`: ROS package tools
- `rospkg`: ROS package management

### ROS Integration

The system leverages ROS for communication between components:
- **Message Types**: `geometry_msgs`, `sensor_msgs` for data exchange
- **Services**: Custom services for simulator control
- **Nodes**: Modular components for different system functions
- **Launch Files**: System configuration and startup automation

### Simulator Integration

The DroneSim Unity application provides realistic quadcopter physics simulation with network-based communication to the ROS environment. The simulator connects to the VM through configurable network settings defined in `ros_settings.txt`.

**Sources:** [requirements.txt:1-7](), [README.md:98-135]()

## File Structure Overview

The repository follows standard ROS package conventions within a catkin workspace:

```
catkin_ws/
├── src/
│   └── RL-Quadcopter/
│       └── quad_controller_rl/
│           ├── src/quad_controller_rl/
│           │   ├── agents/
│           │   ├── tasks/
│           │   └── util/
│           ├── scripts/
│           ├── launch/
│           ├── notebooks/
│           └── CMakeLists.txt
```

This structure separates concerns between Python modules (`src/`), executable scripts (`scripts/`), system configuration (`launch/`), and development notebooks (`notebooks/`).

**Sources:** [README.md:69-79](), [.gitignore:1-107]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [quad_controller_rl/sim/README](quad_controller_rl/sim/README)
- [requirements.txt](requirements.txt)

</details>



This document provides a complete setup guide for the RL-Quadcopter system, including virtual machine installation, ROS environment configuration, DroneSim simulator setup, and first run instructions. The guide covers everything needed to get the reinforcement learning quadcopter controller operational.

For detailed information about the RL framework components after setup, see [RL Framework Architecture](#3). For development workflows and iteration processes, see [Development Workflow](#5).

## System Overview

The RL-Quadcopter system consists of multiple interconnected components that must be properly configured to work together:

### Complete System Architecture

```mermaid
graph TB
    subgraph "Host System"
        HostOS["Host Operating System"]
        DroneSim["DroneSim Executable"]
        VMPlayer["VM Player<br/>(VMware/VirtualBox)"]
        HostNet["Host Network<br/>(192.168.56.1)"]
    end
    
    subgraph "Virtual Machine"
        VM["Ubuntu 16.04 VM<br/>(RoboVM_V2.1.0)"]
        ROSKinetic["ROS Kinetic"]
        CatkinWS["catkin_ws workspace"]
        VMNet["VM Network<br/>(192.168.56.101)"]
    end
    
    subgraph "Project Structure"
        RLQuadcopter["RL-Quadcopter repository"]
        QuadControllerRL["quad_controller_rl package"]
        RequirementsTxt["requirements.txt"]
        LaunchFile["rl_controller.launch"]
    end
    
    subgraph "Configuration Files"
        RosSettings["ros_settings.txt"]
        NetworkConfig["Network Configuration"]
    end
    
    subgraph "Communication Layer"
        ROSMaster["ROS Master"]
        ROSTopics["ROS Topics"]
        NetworkBridge["Network Bridge"]
    end
    
    %% Host connections
    HostOS --> VMPlayer
    HostOS --> DroneSim
    HostOS --> HostNet
    
    %% VM connections
    VMPlayer --> VM
    VM --> ROSKinetic
    VM --> CatkinWS
    VM --> VMNet
    
    %% Project structure
    CatkinWS --> RLQuadcopter
    RLQuadcopter --> QuadControllerRL
    QuadControllerRL --> RequirementsTxt
    QuadControllerRL --> LaunchFile
    
    %% Configuration
    DroneSim --> RosSettings
    RosSettings --> NetworkConfig
    
    %% Communication
    ROSKinetic --> ROSMaster
    ROSMaster --> ROSTopics
    HostNet --> NetworkBridge
    VMNet --> NetworkBridge
    NetworkBridge --> ROSTopics
    DroneSim --> NetworkBridge
```

Sources: [README.md:1-201]()

## Prerequisites

Before beginning setup, ensure you have:

### System Requirements

| Component | Minimum Specification |
|-----------|----------------------|
| RAM | 4GB available for VM |
| CPU | 2 cores allocated to VM |
| Storage | 10GB free space |
| Network | Host-only adapter capable |

### Required Downloads

1. **VM Player Software**
   - VMware Workstation Player (Windows/Linux) or Fusion (Mac)
   - VirtualBox (all platforms)

2. **Virtual Machine Image**
   - `RoboVM_V2.1.0.zip` from Udacity S3 bucket
   - MD5 checksum: `95bfba89fbdac5f2c0a2be2ae186ddbb`

3. **DroneSim Simulator**
   - Platform-specific executable from Udacity GitHub releases

Sources: [README.md:23-31](), [README.md:100-101]()

## Installation Process

### VM Installation and Configuration

```mermaid
flowchart TD
    A["Download RoboVM_V2.1.0.zip"]
    B["Extract .ova file"]
    C["Import into VM Player"]
    D["Configure VM Settings<br/>2+ CPUs, 4+ GB RAM"]
    E["Launch VM"]
    F["Login: robond/robo-nd"]
    G["Open Terminal (Ctrl+Alt+T)"]
    H["Source ROS (answer 'y')"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    
    style A fill:#e8f5e8
    style H fill:#e1f5fe
```

Sources: [README.md:23-40]()

### Project Code Setup

Execute the following commands in the VM terminal to create the workspace structure:

```bash
cd ~
mkdir catkin_ws
cd catkin_ws
mkdir src
cd src
git clone https://github.com/udacity/RL-Quadcopter.git
```

### Expected Directory Structure

```mermaid
graph TD
    Home["~/"]
    CatkinWS["catkin_ws/"]
    Src["src/"]
    RLQuad["RL-Quadcopter/"]
    QuadController["quad_controller_rl/"]
    
    Home --> CatkinWS
    CatkinWS --> Src
    Src --> RLQuad
    RLQuad --> QuadController
    
    subgraph "Key Files"
        RequirementsTxt["requirements.txt"]
        LaunchDir["launch/"]
        RLLaunch["rl_controller.launch"]
        NotebooksDir["notebooks/"]
        AgentsDir["agents/"]
        TasksDir["tasks/"]
    end
    
    RLQuad --> RequirementsTxt
    QuadController --> LaunchDir
    LaunchDir --> RLLaunch
    QuadController --> NotebooksDir
    QuadController --> AgentsDir
    QuadController --> TasksDir
```

Sources: [README.md:58-79]()

### Python Dependencies Installation

Install required Python packages using the provided requirements file:

```bash
sudo apt-get update
sudo apt-get -y install python3-pip
pip3 install -r requirements.txt
```

The `requirements.txt` file contains essential packages:

| Package | Purpose |
|---------|---------|
| `pyyaml` | YAML configuration parsing |
| `numpy` | Numerical computations |
| `jupyter` | Notebook interface |
| `gym` | RL environment interface |
| `catkin_pkg` | ROS package tools |
| `rospkg` | ROS package discovery |

Sources: [README.md:83-96](), [requirements.txt:1-6]()

## Network Configuration

### VM Network Setup

The system requires proper network configuration for host-VM communication:

```mermaid
graph LR
    subgraph "Host System"
        HostIP["Host IP<br/>192.168.56.1"]
        DroneSim["DroneSim"]
        RosSettingsTxt["ros_settings.txt"]
    end
    
    subgraph "Network Bridge"
        HostOnlyAdapter["Host-only Adapter<br/>vboxnet0"]
        NetworkInterface["Network Interface"]
    end
    
    subgraph "Virtual Machine"
        VMIP["VM IP<br/>192.168.56.101"]
        ROSMaster["ROS Master"]
        RLController["rl_controller_node"]
    end
    
    HostIP --> HostOnlyAdapter
    HostOnlyAdapter --> NetworkInterface
    NetworkInterface --> VMIP
    
    DroneSim --> RosSettingsTxt
    RosSettingsTxt --> HostIP
    RosSettingsTxt --> VMIP
    
    VMIP --> ROSMaster
    ROSMaster --> RLController
    
    style RosSettingsTxt fill:#f3e5f5
    style ROSMaster fill:#e8f5e8
```

Sources: [README.md:106-134]()

### VirtualBox Network Configuration

For VirtualBox users, configure the host-only adapter:

1. **Global Tools → Host Network Manager**
   - Create new host-only network (`vboxnet0`)
   - Default IPv4 Address: `192.168.56.1/24`
   - Enable DHCP Server

2. **VM Settings → Network**
   - Change "Attached to" → "Host-only Adapter"
   - Select `vboxnet0` from Name dropdown

3. **IP Address Discovery**
   - Host: Run `ifconfig` to find `vboxnet` interface IP
   - VM: Run `ifconfig` to find corresponding VM IP

Sources: [README.md:113-124]()

### Simulator Configuration

Configure the DroneSim simulator by editing `ros_settings.txt` in the simulator's data directory:

```
vm-ip=192.168.56.101
vm-override=true
host-ip=192.168.56.1
host-override=true
```

Sources: [README.md:126-133]()

## Build and Launch Process

### Build System Execution

```mermaid
flowchart TD
    A["Navigate to catkin_ws"]
    B["Execute catkin_make"]
    C["Source devel/setup.bash"]
    D["Build Complete"]
    
    A --> B
    B --> C
    C --> D
    
    subgraph "Build Commands"
        Cmd1["cd ~/catkin_ws/"]
        Cmd2["catkin_make"]
        Cmd3["source devel/setup.bash"]
    end
    
    A --- Cmd1
    B --- Cmd2
    C --- Cmd3
    
    style D fill:#e8f5e8
```

The build process compiles ROS nodes and prepares the system for execution. This step is typically required only once unless C++ components are modified.

Sources: [README.md:140-160]()

### Launch Sequence

Execute the system using the provided launch configuration:

```bash
cd ~/catkin_ws/src/RL-Quadcopter/quad_controller_rl/launch
roslaunch quad_controller_rl rl_controller.launch
```

The `rl_controller.launch` file orchestrates the startup of all necessary ROS nodes and services.

Sources: [README.md:164-169]()

### System Startup Flow

```mermaid
sequenceDiagram
    participant User
    participant ROS
    participant Simulator
    participant RLController
    participant Agent
    
    User->>ROS: roslaunch rl_controller.launch
    ROS->>RLController: Start rl_controller_node
    RLController->>ROS: Register topics/services
    User->>Simulator: Start DroneSim executable
    Simulator->>ROS: Connect to ROS Master
    RLController->>Agent: Initialize episode
    Agent->>RLController: Request environment state
    RLController->>Simulator: Send control commands
    Simulator->>RLController: Return sensor data
    RLController->>Agent: Provide state/reward
    
    Note over Agent,Simulator: Episode loop continues
```

Sources: [README.md:164-174]()

## Verification and Testing

### Expected System Behavior

Upon successful launch, observe:

1. **ROS Terminal Output**
   - Node startup messages
   - Topic registration confirmations
   - Episode initialization logs

2. **DroneSim Simulator**
   - Quadcopter model with spinning blades
   - Automatic episode resets
   - Responsive control input handling

3. **Episode Cycling**
   - New episodes starting every few seconds
   - Quadcopter position resets
   - Control signal transmission

Sources: [README.md:171-174]()

### Development Interface Access

Access the Jupyter notebook for development:

```bash
jupyter notebook src/RL-Quadcopter/quad_controller_rl/notebooks/RL-Quadcopter.ipynb
```

Sources: [README.md:184-186]()

## Troubleshooting Common Issues

### Network Connectivity Problems

| Issue | Solution |
|-------|----------|
| IP addresses changed | Verify actual IPs match `ros_settings.txt` |
| VM cannot reach host | Check host-only adapter configuration |
| Simulator connection fails | Ensure ROS Master started before simulator |

### Build System Issues

| Issue | Solution |
|-------|----------|
| `catkin_make` fails | Verify ROS installation and workspace structure |
| Python import errors | Check `requirements.txt` installation |
| Node launch failures | Source `devel/setup.bash` after build |

Sources: [README.md:133-134](), [README.md:174-175]()

## Automated Startup Enhancement

For streamlined development, the system supports automatic simulator launch through the `drone_sim` script. Configure the simulator path in [quad_controller_rl/scripts/drone_sim]() to enable automatic startup with `roslaunch`.

Sources: [README.md:174-175](), [quad_controller_rl/sim/README:1-4]()

---

# Page: RL Framework Architecture

# RL Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quad_controller_rl/notebooks/RL-Quadcopter.ipynb](quad_controller_rl/notebooks/RL-Quadcopter.ipynb)
- [quad_controller_rl/notebooks/images/quadcopter_tumble.mp4](quad_controller_rl/notebooks/images/quadcopter_tumble.mp4)
- [quad_controller_rl/src/quad_controller_rl/tasks/base_task.py](quad_controller_rl/src/quad_controller_rl/tasks/base_task.py)

</details>



This document explains the core reinforcement learning framework architecture that enables quadcopter control through deep reinforcement learning. The framework provides abstract base classes and interfaces that allow for flexible implementation of different RL algorithms and control tasks.

For information about specific task implementations, see [Task System](#3.1). For details about agent implementations, see [Agent System](#3.2). For ROS integration details, see [ROS Integration](#4).

## Core Framework Components

The RL framework is built around two primary abstractions that work together to implement the reinforcement learning loop:

- **BaseTask**: Defines the environment interface, including state representation, reward calculation, and episode management
- **BaseAgent**: Defines the learning algorithm interface that processes states and produces actions

```mermaid
graph TD
    subgraph "Abstract Framework Layer"
        BaseTask["BaseTask<br/>Environment Interface"]
        BaseAgent["BaseAgent<br/>Learning Algorithm Interface"]
    end
    
    subgraph "Concrete Task Implementations"
        Takeoff["Takeoff<br/>Target Height Achievement"]
        Hover["Hover<br/>Position Maintenance"]
        Landing["Landing<br/>Safe Ground Contact"]
        CustomTask["Custom Tasks<br/>User-defined Behaviors"]
    end
    
    subgraph "Concrete Agent Implementations"
        RandomPS["RandomPolicySearch<br/>Policy Gradient Method"]
        DDPG["DDPG<br/>Actor-Critic Method"]
        CustomAgent["Custom Agents<br/>User-defined Algorithms"]
    end
    
    subgraph "ROS Integration Layer"
        ROSMessages["ROS Messages<br/>Pose, Twist, Wrench"]
        SpaceConversion["Space Conversion<br/>ROS ↔ NumPy"]
    end
    
    BaseTask -.-> Takeoff
    BaseTask -.-> Hover
    BaseTask -.-> Landing
    BaseTask -.-> CustomTask
    
    BaseAgent -.-> RandomPS
    BaseAgent -.-> DDPG
    BaseAgent -.-> CustomAgent
    
    BaseTask --> SpaceConversion
    SpaceConversion --> ROSMessages
    
    BaseTask --> BaseAgent
    BaseAgent --> BaseTask
```

*Sources: [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:17-31](), [quad_controller_rl/src/quad_controller_rl/tasks/base_task.py:5-13]()*

## Task System Architecture

The `BaseTask` class provides the fundamental interface for defining reinforcement learning environments. Each task must implement specific methods to define the environment dynamics and integrate with the ROS ecosystem.

### BaseTask Interface

| Method | Purpose | Returns |
|--------|---------|---------|
| `__init__()` | Define state/action spaces, initialize parameters | None |
| `set_agent()` | Associate an agent with the task | None |
| `reset()` | Reset episode and return initial condition | `(Pose, Twist)` |
| `update()` | Process sensor data, call agent, return action | `(Wrench, bool)` |

The `update()` method is the core of the task interface, called approximately 30 times per second with current sensor data:

```mermaid
graph LR
    subgraph "ROS Sensor Data"
        Timestamp["timestamp<br/>float"]
        Pose["pose<br/>Pose"]
        AngularVel["angular_velocity<br/>Vector3"]
        LinearAcc["linear_acceleration<br/>Vector3"]
    end
    
    subgraph "Task Processing"
        StatePrep["State Preparation<br/>Extract relevant data"]
        RewardCalc["Reward Calculation<br/>Task-specific scoring"]
        DoneCheck["Episode Termination<br/>Success/timeout check"]
    end
    
    subgraph "Agent Interaction"
        AgentStep["agent.step()<br/>state, reward, done"]
        ActionReturn["Action Vector<br/>Box(6,) - force + torque"]
    end
    
    subgraph "ROS Output"
        WrenchMsg["Wrench Message<br/>Force and torque commands"]
        DoneFlag["Done Flag<br/>Episode completion"]
    end
    
    Timestamp --> StatePrep
    Pose --> StatePrep
    AngularVel --> StatePrep
    LinearAcc --> StatePrep
    
    StatePrep --> RewardCalc
    StatePrep --> DoneCheck
    
    StatePrep --> AgentStep
    RewardCalc --> AgentStep
    DoneCheck --> AgentStep
    
    AgentStep --> ActionReturn
    ActionReturn --> WrenchMsg
    DoneCheck --> DoneFlag
```

*Sources: [quad_controller_rl/src/quad_controller_rl/tasks/base_task.py:38-58](), [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:74-80]()*

## Agent System Architecture

The `BaseAgent` class provides the interface for implementing reinforcement learning algorithms. Agents must implement the `step()` method to process environment feedback and produce actions.

### BaseAgent Interface

The agent interface is designed around the `step()` method that implements the core RL interaction:

```mermaid
graph TD
    subgraph "Agent Input"
        State["state<br/>NumPy vector"]
        Reward["reward<br/>Scalar value"]
        Done["done<br/>Boolean flag"]
    end
    
    subgraph "Agent Processing"
        StateStore["State Storage<br/>Cache previous state St-1"]
        ActionStore["Action Storage<br/>Cache previous action At-1"]
        ExperienceBuffer["Experience Buffer<br/>⟨St-1, At-1, Rt, St, done⟩"]
        Learning["Learning Algorithm<br/>Update policy/value functions"]
        PolicyUpdate["Policy Update<br/>Compute next action"]
    end
    
    subgraph "Agent Output"
        Action["action<br/>NumPy vector matching action space"]
    end
    
    State --> StateStore
    Reward --> ExperienceBuffer
    Done --> ExperienceBuffer
    
    StateStore --> ExperienceBuffer
    ActionStore --> ExperienceBuffer
    
    ExperienceBuffer --> Learning
    Learning --> PolicyUpdate
    
    State --> PolicyUpdate
    PolicyUpdate --> Action
    
    Action --> ActionStore
```

*Sources: [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:139-141](), [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:84-86]()*

## Data Flow and Integration

The framework implements a continuous reinforcement learning loop that integrates with ROS for real-time control. The data flow follows the standard RL paradigm with adaptations for ROS message handling.

### RL Loop Implementation

```mermaid
sequenceDiagram
    participant ROS as "ROS System"
    participant Task as "BaseTask"
    participant Agent as "BaseAgent"
    participant Sim as "DroneSim"
    
    Note over ROS,Sim: Episode Start
    ROS->>Task: Call reset()
    Task->>ROS: Return (initial_pose, initial_velocity)
    ROS->>Sim: Set initial conditions
    
    Note over ROS,Sim: Episode Loop (~30 Hz)
    loop Update Cycle
        Sim->>ROS: Send sensor data
        ROS->>Task: Call update(timestamp, pose, angular_velocity, linear_acceleration)
        Task->>Task: Prepare state vector
        Task->>Task: Calculate reward
        Task->>Task: Check episode termination
        Task->>Agent: Call step(state, reward, done)
        Agent->>Agent: Process experience
        Agent->>Agent: Update policy
        Agent->>Task: Return action vector
        Task->>Task: Convert to Wrench message
        Task->>ROS: Return (wrench, done)
        ROS->>Sim: Send control commands
        
        alt Episode Complete
            Note over ROS,Sim: Start new episode
        end
    end
```

*Sources: [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:74-80](), [quad_controller_rl/src/quad_controller_rl/tasks/base_task.py:38-58]()*

## ROS Message Integration

The framework handles conversion between ROS message types and NumPy vectors used by the RL algorithms. This integration layer ensures compatibility between the ROS ecosystem and standard RL libraries.

### Message Type Mapping

| ROS Message Type | Usage | NumPy Representation |
|------------------|-------|---------------------|
| `geometry_msgs/Pose` | Position and orientation | 7-element vector (position + quaternion) |
| `geometry_msgs/Twist` | Linear and angular velocity | 6-element vector (linear + angular) |
| `geometry_msgs/Wrench` | Force and torque commands | 6-element vector (force + torque) |
| `sensor_msgs/Imu` | Inertial measurement data | Variable-length vector |
| `geometry_msgs/Vector3` | 3D vectors (velocity, acceleration) | 3-element vector |

### State Space Definition

Tasks define state and action spaces using OpenAI Gym `Box` spaces, providing a standardized interface for RL algorithms:

```mermaid
graph TD
    subgraph "OpenAI Gym Spaces"
        StateSpace["State Space<br/>Box(n,) - continuous"]
        ActionSpace["Action Space<br/>Box(6,) - force + torque"]
    end
    
    subgraph "ROS Message Inputs"
        PoseMsg["Pose Message<br/>position + orientation"]
        VelMsg["Velocity Message<br/>linear + angular"]
        AccMsg["Acceleration Message<br/>linear + angular"]
    end
    
    subgraph "State Vector Construction"
        FeatureExtraction["Feature Extraction<br/>Task-specific selection"]
        Normalization["Normalization<br/>Scale to appropriate ranges"]
        StateVector["State Vector<br/>NumPy array"]
    end
    
    subgraph "Action Vector Processing"
        ActionVector["Action Vector<br/>NumPy array"]
        Clamping["Action Clamping<br/>Enforce space limits"]
        WrenchConversion["Wrench Conversion<br/>Force + torque mapping"]
    end
    
    PoseMsg --> FeatureExtraction
    VelMsg --> FeatureExtraction
    AccMsg --> FeatureExtraction
    
    FeatureExtraction --> Normalization
    Normalization --> StateVector
    StateVector --> StateSpace
    
    ActionSpace --> ActionVector
    ActionVector --> Clamping
    Clamping --> WrenchConversion
```

*Sources: [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:68-70](), [quad_controller_rl/src/quad_controller_rl/tasks/base_task.py:1-4]()*

## Framework Extension Points

The framework is designed for extensibility, allowing users to implement custom tasks and agents by inheriting from the base classes and implementing the required methods.

### Task Implementation Requirements

- Define state and action spaces in `__init__()`
- Implement `reset()` to return initial conditions
- Implement `update()` to process sensor data and manage episodes
- Convert between ROS messages and NumPy vectors
- Define task-specific reward functions

### Agent Implementation Requirements

- Implement `step()` method to process state, reward, and done signals
- Handle experience storage and learning updates
- Return actions matching the task's action space
- Manage episode boundaries and cleanup

*Sources: [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:57-59](), [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:130-137]()*

---

# Page: Task System

# Task System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quad_controller_rl/src/quad_controller_rl/agents/policy_search.py](quad_controller_rl/src/quad_controller_rl/agents/policy_search.py)
- [quad_controller_rl/src/quad_controller_rl/tasks/__init__.py](quad_controller_rl/src/quad_controller_rl/tasks/__init__.py)
- [quad_controller_rl/src/quad_controller_rl/tasks/base_task.py](quad_controller_rl/src/quad_controller_rl/tasks/base_task.py)
- [quad_controller_rl/src/quad_controller_rl/tasks/takeoff.py](quad_controller_rl/src/quad_controller_rl/tasks/takeoff.py)

</details>



## Purpose and Scope

The Task System defines the environment interface for reinforcement learning in the RL-Quadcopter framework. It provides an abstract `BaseTask` class that concrete task implementations inherit from, establishing the contract between the environment and RL agents. This system handles state representation, reward computation, episode management, and integration with ROS messaging.

For information about how agents interact with tasks, see [Agent System](#3.2). For details on ROS integration patterns, see [ROS Integration](#4).

## BaseTask Interface

The `BaseTask` class serves as the abstract base class for all reinforcement learning tasks in the system. It defines the core interface that concrete task implementations must implement.

```mermaid
classDiagram
    class BaseTask {
        +observation_space: gym.spaces.Box
        +action_space: gym.spaces.Box
        +agent: BaseAgent
        +__init__()
        +set_agent(agent)
        +reset() Pose, Twist
        +update(timestamp, pose, angular_velocity, linear_acceleration) Wrench, bool
    }
    
    class Takeoff {
        +observation_space: gym.spaces.Box
        +action_space: gym.spaces.Box
        +max_duration: float
        +target_z: float
        +__init__()
        +reset() Pose, Twist
        +update(timestamp, pose, angular_velocity, linear_acceleration) Wrench, bool
    }
    
    BaseTask <|-- Takeoff
```

The `BaseTask` interface defines two critical abstract methods:

| Method | Parameters | Returns | Purpose |
|--------|------------|---------|---------|
| `reset()` | None | `Pose`, `Twist` | Initialize episode and return starting conditions |
| `update()` | `timestamp`, `pose`, `angular_velocity`, `linear_acceleration` | `Wrench`, `bool` | Process current state and return action and done flag |

**Sources:** [quad_controller_rl/src/quad_controller_rl/tasks/base_task.py:5-59]()

## Task Lifecycle

The task system follows a standard reinforcement learning episode lifecycle with integration points for ROS messaging.

```mermaid
sequenceDiagram
    participant ROS as "rl_controller_node"
    participant Task as "BaseTask"
    participant Agent as "BaseAgent"
    participant Sim as "DroneSim"
    
    Note over ROS,Sim: Episode Start
    ROS->>Task: reset()
    Task->>ROS: initial_pose, initial_velocity
    ROS->>Sim: SetPose service call
    
    loop Episode Loop
        Sim->>ROS: pose, imu data
        ROS->>Task: update(timestamp, pose, angular_velocity, linear_acceleration)
        Task->>Task: compute state vector
        Task->>Task: compute reward
        Task->>Agent: step(state, reward, done)
        Agent->>Task: action
        Task->>Task: convert to Wrench
        Task->>ROS: action_wrench, done
        ROS->>Sim: cmd_force topic
        
        alt Episode Complete
            Task->>ROS: done=True
            break
        end
    end
```

The lifecycle consists of three main phases:

1. **Episode Initialization**: `reset()` method called to establish initial conditions
2. **Episode Loop**: `update()` method called repeatedly with sensor data until episode completion
3. **Episode Termination**: Signaled by `done` flag returned from `update()`

**Sources:** [quad_controller_rl/src/quad_controller_rl/tasks/base_task.py:23-58]()

## State and Action Spaces

Tasks define their state and action spaces using OpenAI Gym's `spaces.Box` format, which enables standardized interaction with RL agents.

### State Space Definition

The state space represents the observation space available to the RL agent. In the `Takeoff` task, this includes:

```mermaid
graph TD
    StateVector["State Vector (7D)"] --> PosX["position_x"]
    StateVector --> PosY["position_y"] 
    StateVector --> PosZ["position_z"]
    StateVector --> OrientX["orientation_x"]
    StateVector --> OrientY["orientation_y"]
    StateVector --> OrientZ["orientation_z"]
    StateVector --> OrientW["orientation_w"]
    
    PosX --> ObsSpace["observation_space: Box"]
    PosY --> ObsSpace
    PosZ --> ObsSpace
    OrientX --> ObsSpace
    OrientY --> ObsSpace
    OrientZ --> ObsSpace
    OrientW --> ObsSpace
```

### Action Space Definition

The action space defines the control commands the agent can output, structured as force and torque vectors:

```mermaid
graph TD
    ActionVector["Action Vector (6D)"] --> ForceX["force_x"]
    ActionVector --> ForceY["force_y"]
    ActionVector --> ForceZ["force_z"]
    ActionVector --> TorqueX["torque_x"]
    ActionVector --> TorqueY["torque_y"]
    ActionVector --> TorqueZ["torque_z"]
    
    ForceX --> ActionSpace["action_space: Box"]
    ForceY --> ActionSpace
    ForceZ --> ActionSpace
    TorqueX --> ActionSpace
    TorqueY --> ActionSpace
    TorqueZ --> ActionSpace
    
    ActionSpace --> Wrench["geometry_msgs/Wrench"]
```

**Sources:** [quad_controller_rl/src/quad_controller_rl/tasks/takeoff.py:12-25]()

## Concrete Task Implementation: Takeoff

The `Takeoff` class demonstrates a complete task implementation with specific objectives and reward structure.

### Task Configuration

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `cube_size` | 300.0 | Defines simulation environment boundaries |
| `max_force` | 25.0 | Maximum force command magnitude |
| `max_torque` | 25.0 | Maximum torque command magnitude |
| `max_duration` | 5.0 | Episode timeout in seconds |
| `target_z` | 10.0 | Target height for successful takeoff |

### Reward Function

The reward function implements a distance-based reward with bonuses and penalties:

```mermaid
graph TD
    PoseZ["pose.position.z"] --> DistanceCalc["Distance to target_z"]
    DistanceCalc --> BaseReward["Base reward: -min(abs(target_z - pose.position.z), 20.0)"]
    
    PoseZ --> TargetCheck{{"pose.position.z >= target_z?"}}
    TargetCheck -->|Yes| BonusReward["Bonus: +10.0"]
    TargetCheck -->|No| TimeCheck{{"timestamp > max_duration?"}}
    TimeCheck -->|Yes| Penalty["Penalty: -10.0"]
    TimeCheck -->|No| NoModifier["No modifier"]
    
    BaseReward --> FinalReward["Final reward"]
    BonusReward --> FinalReward
    Penalty --> FinalReward
    NoModifier --> FinalReward
```

### Episode Reset Logic

The `reset()` method provides initial conditions with controlled randomization:

```python
# From takeoff.py lines 33-39
return Pose(
    position=Point(0.0, 0.0, np.random.normal(0.5, 0.1)),  # slight random height
    orientation=Quaternion(0.0, 0.0, 0.0, 0.0),
), Twist(
    linear=Vector3(0.0, 0.0, 0.0),
    angular=Vector3(0.0, 0.0, 0.0)
)
```

**Sources:** [quad_controller_rl/src/quad_controller_rl/tasks/takeoff.py:8-70]()

## Integration with Agents

The task system integrates with the agent system through a standardized interface that maintains the agent reference and manages the RL step process.

```mermaid
graph LR
    Task["BaseTask"] --> SetAgent["set_agent(agent)"]
    SetAgent --> AgentRef["self.agent"]
    
    UpdateMethod["update()"] --> StatePrep["Prepare state vector"]
    StatePrep --> RewardCalc["Compute reward"]
    RewardCalc --> AgentStep["agent.step(state, reward, done)"]
    AgentStep --> ActionReturn["Return action"]
    ActionReturn --> ActionClip["Clip to action_space"]
    ActionClip --> WrenchConvert["Convert to Wrench"]
```

The integration follows this pattern in the `update()` method:

1. Extract state from ROS sensor data
2. Compute reward based on task-specific criteria
3. Call `agent.step()` with current state, reward, and done flag
4. Receive action from agent
5. Convert action to ROS `Wrench` message
6. Return action and done flag

**Sources:** [quad_controller_rl/src/quad_controller_rl/tasks/takeoff.py:57-69](), [quad_controller_rl/src/quad_controller_rl/tasks/base_task.py:19-21]()

## ROS Message Integration

The task system bridges between standard NumPy arrays used by RL agents and ROS messages used by the simulation environment.

### Input Message Types

```mermaid
graph TD
    ROSInputs["ROS Inputs"] --> PoseMsg["geometry_msgs/Pose"]
    ROSInputs --> IMUMsg["sensor_msgs/Imu"]
    ROSInputs --> Timestamp["float timestamp"]
    
    PoseMsg --> Position["Point position"]
    PoseMsg --> Orientation["Quaternion orientation"]
    IMUMsg --> AngularVel["Vector3 angular_velocity"]
    IMUMsg --> LinearAccel["Vector3 linear_acceleration"]
    
    Position --> StateVector["NumPy state vector"]
    Orientation --> StateVector
```

### Output Message Types

```mermaid
graph TD
    ActionVector["NumPy action vector"] --> ForceComponents["force_x, force_y, force_z"]
    ActionVector --> TorqueComponents["torque_x, torque_y, torque_z"]
    
    ForceComponents --> ForceVector3["Vector3 force"]
    TorqueComponents --> TorqueVector3["Vector3 torque"]
    
    ForceVector3 --> WrenchMsg["geometry_msgs/Wrench"]
    TorqueVector3 --> WrenchMsg
```

The conversion from action vector to `Wrench` message is handled in the task's `update()` method:

```python
# From takeoff.py lines 62-69
action = np.clip(action.flatten(), self.action_space.low, self.action_space.high)
return Wrench(
    force=Vector3(action[0], action[1], action[2]),
    torque=Vector3(action[3], action[4], action[5])
), done
```

**Sources:** [quad_controller_rl/src/quad_controller_rl/tasks/takeoff.py:41-69](), [quad_controller_rl/src/quad_controller_rl/tasks/base_task.py:38-57]()

## Package Structure

The task system is organized as a Python package with clear module boundaries:

```mermaid
graph TD
    TasksPackage["quad_controller_rl.tasks"] --> InitFile["__init__.py"]
    TasksPackage --> BaseTaskFile["base_task.py"]
    TasksPackage --> TakeoffFile["takeoff.py"]
    
    InitFile --> BaseTaskImport["from .base_task import BaseTask"]
    InitFile --> TakeoffImport["from .takeoff import Takeoff"]
    
    BaseTaskFile --> BaseTaskClass["BaseTask class"]
    TakeoffFile --> TakeoffClass["Takeoff class"]
    
    TakeoffClass --> InheritsFrom["inherits from BaseTask"]
    BaseTaskClass --> InheritsFrom
```

**Sources:** [quad_controller_rl/src/quad_controller_rl/tasks/__init__.py:1-3]()

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quad_controller_rl/src/quad_controller_rl/agents/__init__.py](quad_controller_rl/src/quad_controller_rl/agents/__init__.py)
- [quad_controller_rl/src/quad_controller_rl/agents/base_agent.py](quad_controller_rl/src/quad_controller_rl/agents/base_agent.py)
- [quad_controller_rl/src/quad_controller_rl/agents/policy_search.py](quad_controller_rl/src/quad_controller_rl/agents/policy_search.py)
- [quad_controller_rl/src/quad_controller_rl/tasks/takeoff.py](quad_controller_rl/src/quad_controller_rl/tasks/takeoff.py)

</details>



## Purpose and Scope

The Agent System implements the reinforcement learning algorithms that control quadcopter behavior in the RL-Quadcopter framework. This system provides an abstract `BaseAgent` interface and concrete implementations of learning algorithms that interact with tasks to learn optimal control policies.

For information about the environment and reward systems that agents operate within, see [Task System](#3.1). For details about how agents are integrated with the ROS system during execution, see [ROS Integration](#4).

## Agent Architecture Overview

The agent system follows a hierarchical design with an abstract base class defining the interface and concrete implementations providing specific learning algorithms.

```mermaid
graph TD
    BaseAgent["BaseAgent<br/>Abstract Interface"]
    RandomPolicySearch["RandomPolicySearch<br/>Linear Policy + Random Search"]
    DDPG["DDPG<br/>Actor-Critic Method"]
    CustomAgent["Custom Agent<br/>User Implementation"]
    
    BaseAgent -.->|"inherits"| RandomPolicySearch
    BaseAgent -.->|"inherits"| DDPG
    BaseAgent -.->|"inherits"| CustomAgent
    
    subgraph "Agent Interface"
        step["step(state, reward, done)"]
        init["__init__(task)"]
    end
    
    subgraph "RandomPolicySearch Components"
        weights["w: Linear Policy Weights"]
        noise["noise_scale: Exploration Parameter"]
        best_w["best_w: Best Policy Found"]
        best_score["best_score: Best Performance"]
    end
    
    BaseAgent --> init
    BaseAgent --> step
    RandomPolicySearch --> weights
    RandomPolicySearch --> noise
    RandomPolicySearch --> best_w
    RandomPolicySearch --> best_score
```

Sources: [quad_controller_rl/src/quad_controller_rl/agents/base_agent.py:3-28](), [quad_controller_rl/src/quad_controller_rl/agents/policy_search.py:6-26](), [quad_controller_rl/src/quad_controller_rl/agents/__init__.py:1-3]()

## BaseAgent Interface

The `BaseAgent` class defines the contract that all reinforcement learning agents must implement. It provides the foundation for agent-task interaction through a standardized interface.

| Method | Purpose | Parameters | Returns |
|--------|---------|------------|---------|
| `__init__(task)` | Initialize agent with task environment | `task`: BaseTask instance | None |
| `step(state, reward, done)` | Process environment feedback and return action | `state`: NumPy array, `reward`: float, `done`: bool | `action`: NumPy array |

The `step()` method is the core of the agent interface, implementing the standard reinforcement learning loop where agents:
1. Receive current state from the environment
2. Process the reward from the previous action
3. Check if the episode is complete
4. Return the next action to take

Sources: [quad_controller_rl/src/quad_controller_rl/agents/base_agent.py:6-28]()

## RandomPolicySearch Implementation

The `RandomPolicySearch` class implements a simple yet effective learning algorithm that searches for optimal policies through random exploration around promising parameter regions.

### Algorithm Components

```mermaid
graph TD
    subgraph "Policy Representation"
        w["w: Linear Policy Matrix<br/>shape: (state_size, action_size)"]
        action_calc["action = state · w"]
    end
    
    subgraph "Learning Parameters"
        best_w["best_w: Best Policy Found"]
        best_score["best_score: Best Performance"]
        noise_scale["noise_scale: Exploration Magnitude"]
    end
    
    subgraph "Episode Tracking"
        total_reward["total_reward: Cumulative Reward"]
        count["count: Step Counter"]
        last_state["last_state: Previous State"]
        last_action["last_action: Previous Action"]
    end
    
    subgraph "Learning Process"
        score_calc["score = total_reward / count"]
        update_best["Update best_w if score > best_score"]
        noise_adjust["Adjust noise_scale based on performance"]
        add_noise["w = w + noise_scale * random_normal()"]
    end
    
    w --> action_calc
    score_calc --> update_best
    update_best --> noise_adjust
    noise_adjust --> add_noise
    add_noise --> w
```

Sources: [quad_controller_rl/src/quad_controller_rl/agents/policy_search.py:17-25](), [quad_controller_rl/src/quad_controller_rl/agents/policy_search.py:64-78]()

### Key Implementation Details

The `RandomPolicySearch` agent implements several important features:

**State Preprocessing**: States are normalized to [0.0, 1.0] range using the task's observation space bounds [quad_controller_rl/src/quad_controller_rl/agents/policy_search.py:38-39]().

**Linear Policy**: Actions are computed using a simple linear transformation: `action = state · w` where `w` is a learned weight matrix [quad_controller_rl/src/quad_controller_rl/agents/policy_search.py:60]().

**Adaptive Exploration**: The `noise_scale` parameter is dynamically adjusted based on performance - decreased when finding better policies, increased when performance stagnates [quad_controller_rl/src/quad_controller_rl/agents/policy_search.py:70-73]().

**Episode-based Learning**: Learning occurs at the end of each episode using the average reward as the performance metric [quad_controller_rl/src/quad_controller_rl/agents/policy_search.py:50-51]().

Sources: [quad_controller_rl/src/quad_controller_rl/agents/policy_search.py:36-78]()

## Agent-Task Interaction Protocol

The interaction between agents and tasks follows a standardized protocol that enables the reinforcement learning loop.

```mermaid
sequenceDiagram
    participant Task as "BaseTask"
    participant Agent as "BaseAgent"
    participant Environment as "ROS Environment"
    
    Note over Task,Agent: Episode Start
    Task->>Agent: __init__(task)
    Agent->>Agent: initialize policy parameters
    
    loop Episode Steps
        Environment->>Task: update(timestamp, pose, angular_velocity, linear_acceleration)
        Task->>Task: compute state vector
        Task->>Task: compute reward and done flag
        Task->>Agent: step(state, reward, done)
        Agent->>Agent: process reward and state
        Agent->>Agent: compute action
        Agent->>Task: return action
        Task->>Task: convert action to Wrench
        Task->>Environment: return Wrench command
    end
    
    Note over Task,Agent: Episode End (done=True)
    Task->>Agent: step(state, reward, done=True)
    Agent->>Agent: learn() from episode experience
    Agent->>Agent: reset_episode_vars()
```

Sources: [quad_controller_rl/src/quad_controller_rl/tasks/takeoff.py:57-59](), [quad_controller_rl/src/quad_controller_rl/agents/policy_search.py:36-56]()

## Agent Lifecycle Management

Agents maintain state across multiple episodes and implement a learning lifecycle that includes experience collection, performance evaluation, and policy updates.

### Episode Variables

Each episode, agents track:
- `last_state`: Previous state vector for experience replay
- `last_action`: Previous action taken
- `total_reward`: Cumulative reward for the episode
- `count`: Number of steps taken in the episode

These variables are reset at the beginning of each episode via `reset_episode_vars()` [quad_controller_rl/src/quad_controller_rl/agents/policy_search.py:30-34]().

### Learning Process

The learning process occurs at episode termination and includes:

1. **Performance Evaluation**: Computing average reward as performance score
2. **Policy Update**: Comparing current performance with best known performance
3. **Exploration Adjustment**: Modifying noise scale based on performance trends
4. **Parameter Perturbation**: Adding random noise to explore new policies

```mermaid
graph TD
    episode_end["Episode Ends<br/>(done=True)"]
    calc_score["score = total_reward / count"]
    check_best{"score > best_score?"}
    update_best["best_score = score<br/>best_w = w<br/>noise_scale *= 0.5"]
    restore_best["w = best_w<br/>noise_scale *= 2.0"]
    add_noise["w += noise_scale * random_normal()"]
    reset_vars["reset_episode_vars()"]
    
    episode_end --> calc_score
    calc_score --> check_best
    check_best -->|Yes| update_best
    check_best -->|No| restore_best
    update_best --> add_noise
    restore_best --> add_noise
    add_noise --> reset_vars
```

Sources: [quad_controller_rl/src/quad_controller_rl/agents/policy_search.py:64-78]()

## Adding New Agents

To implement a new agent, create a class that inherits from `BaseAgent` and implements the required methods:

1. **Override `__init__(task)`**: Initialize agent-specific parameters using task's observation and action spaces
2. **Override `step(state, reward, done)`**: Implement the core learning and action selection logic
3. **Add to `__init__.py`**: Import the new agent class for system-wide availability

The agent must handle:
- State space compatibility with `task.observation_space`
- Action space compatibility with `task.action_space`
- Episode termination logic when `done=True`
- Learning/policy updates based on received rewards

Sources: [quad_controller_rl/src/quad_controller_rl/agents/base_agent.py:6-28](), [quad_controller_rl/src/quad_controller_rl/agents/__init__.py:1-3]()

---

# Page: ROS Integration

# ROS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quad_controller_rl/launch/rl_controller.launch](quad_controller_rl/launch/rl_controller.launch)
- [quad_controller_rl/scripts/rl_controller_node](quad_controller_rl/scripts/rl_controller_node)

</details>



The ROS Integration system provides the communication layer between the reinforcement learning framework and the quadcopter simulation environment. This system implements ROS nodes, topics, services, and launch configurations that enable real-time control and data exchange during RL training episodes.

For details about the RL framework components that integrate with ROS, see [RL Framework Architecture](#3). For initial setup and configuration of the ROS environment, see [Getting Started](#2).

## System Architecture

The ROS integration consists of two primary nodes orchestrated through a launch configuration: `rl_controller_node` manages the RL training loop and `drone_sim_node` provides the interface to the DroneSim Unity simulator.

### ROS Node Architecture

```mermaid
graph TB
    subgraph "ROS Master"
        ROSMaster["roscore"]
    end
    
    subgraph "RL Controller Node"
        RLNode["rl_controller_node"]
        RLMain["RLControllerNode.__init__()"]
        RLLoop["RLControllerNode.loop()"]
        RLReset["RLControllerNode.reset()"]
        RLCallback["RLControllerNode.sub_callback()"]
    end
    
    subgraph "Drone Sim Node"
        DroneNode["drone_sim_node"]
        DroneScript["drone_sim script"]
    end
    
    subgraph "Launch System"
        LaunchFile["rl_controller.launch"]
        TaskParam["task parameter"]
        AgentParam["agent parameter"]
        SimParam["sim parameter"]
    end
    
    subgraph "External Process"
        DroneSim["DroneSim Unity"]
    end
    
    LaunchFile --> RLNode
    LaunchFile --> DroneNode
    LaunchFile --> TaskParam
    LaunchFile --> AgentParam
    LaunchFile --> SimParam
    
    ROSMaster --> RLNode
    ROSMaster --> DroneNode
    
    RLNode --> RLMain
    RLMain --> RLLoop
    RLLoop --> RLReset
    RLLoop --> RLCallback
    
    DroneNode --> DroneScript
    DroneScript --> DroneSim
```

Sources: [quad_controller_rl/launch/rl_controller.launch:1-16](), [quad_controller_rl/scripts/rl_controller_node:23-143]()

### Communication Topics and Services

The system uses standard ROS message types for sensor data and control commands, with custom services for simulation control.

```mermaid
graph LR
    subgraph "Sensor Topics"
        PoseTopic["/quad_rotor/pose<br/>PoseStamped"]
        IMUTopic["/quad_rotor/imu<br/>Imu"]
    end
    
    subgraph "Control Topics"
        CmdVel["/quad_rotor/cmd_vel<br/>Twist"]
        CmdForce["/quad_rotor/cmd_force<br/>Wrench"]
    end
    
    subgraph "ROS Services"
        ResetOrient["/quad_rotor/reset_orientation<br/>SetBool"]
        SetPoseServ["/quad_rotor/set_pose<br/>SetPose"]
    end
    
    subgraph "RLControllerNode"
        PoseSub["pose_sub"]
        IMUSub["imu_sub"]
        CmdVelPub["cmd_vel_pub"]
        CmdForcePub["cmd_force_pub"]
        ResetProxy["reset_orientation proxy"]
        SetPoseProxy["set_pose proxy"]
    end
    
    PoseTopic --> PoseSub
    IMUTopic --> IMUSub
    CmdVelPub --> CmdVel
    CmdForcePub --> CmdForce
    ResetProxy --> ResetOrient
    SetPoseProxy --> SetPoseServ
```

Sources: [quad_controller_rl/scripts/rl_controller_node:54-57](), [quad_controller_rl/scripts/rl_controller_node:88-92]()

## Episode Management and State Machine

The `RLControllerNode` implements a state machine with three states: `INIT`, `RESET`, and `EPISODE`. This manages the lifecycle of RL training episodes and ensures proper synchronization between the RL framework and simulation environment.

### Episode State Flow

| State | Purpose | Duration | Next State |
|-------|---------|----------|------------|
| `INIT` | Node initialization and parameter loading | Until `start()` called | `RESET` |
| `RESET` | Episode reset and initial conditions setup | `transient_period` seconds | `EPISODE` |
| `EPISODE` | Active RL training and control loop | Until task completion | `RESET` |

The state transitions are managed through these key methods:

- `RLControllerNode.__init__()` - Initializes node in `INIT` state
- `RLControllerNode.reset()` - Transitions to `RESET` state and handles episode initialization
- `RLControllerNode.loop()` - Maintains `EPISODE` state during training

Sources: [quad_controller_rl/scripts/rl_controller_node:24-32](), [quad_controller_rl/scripts/rl_controller_node:82-114]()

## Integration with RL Framework

The ROS integration layer dynamically instantiates task and agent classes based on launch parameters, creating a bridge between the ROS communication system and the RL framework abstractions.

### Dynamic Class Loading

```mermaid
graph TD
    subgraph "Launch Parameters"
        TaskParam["task parameter<br/>default: 'Takeoff'"]
        AgentParam["agent parameter<br/>default: 'RandomPolicySearch'"]
    end
    
    subgraph "Dynamic Loading"
        GetSubclass["get_subclass() function"]
        BaseTaskRef["BaseTask.__subclasses__()"]
        BaseAgentRef["BaseAgent.__subclasses__()"]
    end
    
    subgraph "Instantiated Objects"
        TaskInstance["self.task"]
        AgentInstance["self.agent"]
    end
    
    subgraph "RL Framework Integration"
        TaskUpdate["task.update()"]
        TaskReset["task.reset()"]
        AgentRef["agent reference"]
    end
    
    TaskParam --> GetSubclass
    AgentParam --> GetSubclass
    GetSubclass --> BaseTaskRef
    GetSubclass --> BaseAgentRef
    BaseTaskRef --> TaskInstance
    BaseAgentRef --> AgentInstance
    
    TaskInstance --> TaskUpdate
    TaskInstance --> TaskReset
    AgentInstance --> AgentRef
    TaskInstance --> AgentRef
```

Sources: [quad_controller_rl/scripts/rl_controller_node:17-21](), [quad_controller_rl/scripts/rl_controller_node:34-43]()

## Real-time Control Loop

The control loop operates at a configurable `update_rate` (default 30 Hz) and processes sensor data through a thread-safe callback mechanism. The main loop coordinates between ROS message handling and RL framework updates.

### Message Processing Flow

The system processes two types of sensor messages:

1. **PoseStamped messages** from `/quad_rotor/pose` - Provides position and orientation data
2. **Imu messages** from `/quad_rotor/imu` - Provides angular velocity and linear acceleration data

Each message type is handled in the `sub_callback()` method with thread-safe processing:

```python
# Message type detection and processing
if msg._type == 'geometry_msgs/PoseStamped':
    self.pose = msg.pose
elif msg._type == 'sensor_msgs/Imu':
    self.angular_velocity = msg.angular_velocity
    self.linear_acceleration = msg.linear_acceleration
```

The control loop then passes this sensor data to the RL framework via `task.update()` and publishes the resulting control commands as `Wrench` messages to `/quad_rotor/cmd_force`.

Sources: [quad_controller_rl/scripts/rl_controller_node:115-134](), [quad_controller_rl/scripts/rl_controller_node:65-81]()

## Launch Configuration System

The launch system provides a declarative interface for configuring RL experiments through ROS parameters and node specifications. The `rl_controller.launch` file serves as the primary entry point for the system.

### Launch Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `task` | string | `"Takeoff"` | Task class name (BaseTask subclass) |
| `agent` | string | `"RandomPolicySearch"` | Agent class name (BaseAgent subclass) |
| `sim` | path | `"$(find quad_controller_rl)/sim/DroneSim"` | Simulator executable path |
| `out` | path | `"$(find quad_controller_rl)/out"` | Output directory for results |

These parameters are accessible within the ROS nodes via `rospy.get_param()` calls, enabling runtime configuration without code changes.

Sources: [quad_controller_rl/launch/rl_controller.launch:2-11]()

## Network Communication Architecture

The system implements a network bridge between the ROS environment running in a virtual machine and the DroneSim Unity application running on the host machine. This communication relies on specific IP configuration and ROS networking setup.

### Service Dependencies

Before beginning episode execution, the `RLControllerNode` waits for critical services to become available:

- `/quad_rotor/reset_orientation` - Resets quadcopter orientation and dynamics
- `/quad_rotor/set_pose` - Sets initial position for episode start

This ensures the simulator is fully initialized before RL training begins.

Sources: [quad_controller_rl/scripts/rl_controller_node:49-51]()

The detailed implementation of individual ROS nodes is covered in [ROS Nodes](#4.1), while launch system configuration is detailed in [Launch Configuration](#4.2). Custom service definitions and message types are documented in [Services and Messages](#4.3).

---

# Page: ROS Nodes

# ROS Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quad_controller_rl/scripts/drone_sim](quad_controller_rl/scripts/drone_sim)
- [quad_controller_rl/scripts/rl_controller_node](quad_controller_rl/scripts/rl_controller_node)

</details>



This page provides detailed documentation of the ROS nodes that comprise the core runtime components of the RL-Quadcopter system. It covers the primary `rl_controller_node` which manages reinforcement learning episodes, and the `drone_sim` script which launches the Unity simulator.

For information about ROS launch configuration and parameter management, see [Launch Configuration](#4.2). For details about ROS services and message types, see [Services and Messages](#4.3).

## Node Architecture Overview

The RL-Quadcopter system operates with two primary executable components that work together to create the reinforcement learning environment:

```mermaid
graph TB
    subgraph "Host_Machine"
        DroneSim["DroneSim"]
        DroneSimScript["drone_sim"]
    end
    
    subgraph "ROS_Environment"
        RLController["rl_controller_node"]
        ROSMaster["ROS Master"]
    end
    
    subgraph "ROS_Topics"
        PoseTopic["/quad_rotor/pose"]
        IMUTopic["/quad_rotor/imu"]
        CmdVelTopic["/quad_rotor/cmd_vel"]
        CmdForceTopic["/quad_rotor/cmd_force"]
    end
    
    subgraph "ROS_Services"
        ResetService["/quad_rotor/reset_orientation"]
        SetPoseService["/quad_rotor/set_pose"]
    end
    
    DroneSimScript --> DroneSim
    DroneSim <--> ROSMaster
    RLController --> ROSMaster
    ROSMaster --> PoseTopic
    ROSMaster --> IMUTopic
    ROSMaster --> CmdVelTopic
    ROSMaster --> CmdForceTopic
    ROSMaster --> ResetService
    ROSMaster --> SetPoseService
    
    RLController --> PoseTopic
    RLController --> IMUTopic
    RLController --> CmdVelTopic
    RLController --> CmdForceTopic
    RLController --> ResetService
    RLController --> SetPoseService
```

Sources: [quad_controller_rl/scripts/rl_controller_node:48-57](), [quad_controller_rl/scripts/drone_sim:1-14]()

## RLControllerNode Implementation

The `RLControllerNode` class serves as the primary ROS node that orchestrates reinforcement learning episodes. It manages the communication between the RL framework and the ROS ecosystem.

### Class Structure and Initialization

The `RLControllerNode` class is initialized with several key parameters that control its behavior:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `name` | string | 'rl_controller' | ROS node identifier |
| `num_episodes` | int | 10000 | Maximum episodes to run |
| `update_rate` | int | 30 | Control loop frequency (Hz) |
| `transient_period` | float | 0.1 | Reset settling time (seconds) |

The node dynamically loads task and agent classes using the `get_subclass` utility function, which performs runtime class lookup based on string names provided via ROS parameters.

Sources: [quad_controller_rl/scripts/rl_controller_node:17-43]()

### State Management

The node operates with a finite state machine that tracks the current phase of operation:

```mermaid
stateDiagram-v2
    [*] --> INIT
    INIT --> RESET : start()
    RESET --> EPISODE : reset() complete
    EPISODE --> RESET : task.update() returns done=True
    EPISODE --> [*] : max episodes reached
    RESET --> [*] : shutdown requested
```

Each state has specific responsibilities:
- **INIT**: Node initialization and parameter loading
- **RESET**: Episode reset and initial condition setup
- **EPISODE**: Active learning loop with sensor data processing

Sources: [quad_controller_rl/scripts/rl_controller_node:26,83,113]()

### Topic Subscriptions and Publications

The node establishes communication channels with the simulation environment through ROS topics:

#### Subscriptions
- `/quad_rotor/pose` (`PoseStamped`): Quadcopter position and orientation
- `/quad_rotor/imu` (`Imu`): Angular velocity and linear acceleration data

#### Publications  
- `/quad_rotor/cmd_vel` (`Twist`): Velocity commands for initial conditions
- `/quad_rotor/cmd_force` (`Wrench`): Force and torque control commands

The subscription callback uses a mutex lock to ensure thread-safe message processing and prevents callback overlap.

Sources: [quad_controller_rl/scripts/rl_controller_node:54-57,115-134]()

### Service Integration

The node utilizes ROS services for episode management:

```mermaid
sequenceDiagram
    participant RLC as "RLControllerNode"
    participant RS as "reset_orientation"
    participant SP as "set_pose"
    participant Task as "BaseTask"
    
    RLC->>Task: reset()
    Task-->>RLC: initial_pose, initial_velocity
    RLC->>RS: SetBool(True)
    RS-->>RLC: response
    RLC->>SP: SetPose(initial_pose)
    SP-->>RLC: response
    Note over RLC: Wait transient_period
    RLC->>RLC: Start episode
```

Sources: [quad_controller_rl/scripts/rl_controller_node:88-96]()

### Episode Loop Implementation

The main control loop operates at the specified update rate and processes sensor data to generate control commands:

```mermaid
flowchart TD
    LoopStart["rate.sleep()"] --> CheckData{"sensor data\navailable?"}
    CheckData -->|Yes| TaskUpdate["task.update()"]
    CheckData -->|No| LoopStart
    TaskUpdate --> CheckDone{"done flag?"}
    CheckDone -->|Yes| Reset["reset()"]
    CheckDone -->|No| CheckCmd{"cmd available?"}
    CheckCmd -->|Yes| PublishCmd["cmd_force_pub.publish()"]
    CheckCmd -->|No| LoopStart
    PublishCmd --> LoopStart
    Reset --> LoopStart
```

The loop continues until either the maximum number of episodes is reached or a ROS shutdown is requested.

Sources: [quad_controller_rl/scripts/rl_controller_node:65-81]()

## DroneSim Script

The `drone_sim` script is a bash utility that launches the Unity-based DroneSim executable. It provides a simple interface for starting the simulation environment.

### Script Functionality

The script accepts an optional parameter specifying the path to the DroneSim executable:

```bash
./drone_sim [path_to_executable]
```

If no path is provided, it defaults to looking for an executable named `DroneSim` in the current directory. The script includes basic error handling to verify the executable exists and has proper permissions.

### Usage Pattern

```mermaid
flowchart LR
    Start["drone_sim called"] --> CheckArgs{"argument\nprovided?"}
    CheckArgs -->|Yes| UseArg["sim = argument"]
    CheckArgs -->|No| UseDefault["sim = 'DroneSim'"]
    UseArg --> CheckExecutable{"executable\nexists?"}
    UseDefault --> CheckExecutable
    CheckExecutable -->|Yes| Launch["Launch simulator"]
    CheckExecutable -->|No| Error["Print error message"]
```

Sources: [quad_controller_rl/scripts/drone_sim:1-14]()

## Node Communication Patterns

The ROS nodes communicate through a well-defined set of topics and services that create the feedback loop necessary for reinforcement learning:

### Data Flow Architecture

```mermaid
graph LR
    subgraph "Simulation_Environment"
        Unity["DroneSim Unity App"]
    end
    
    subgraph "ROS_Node_Network"
        RLNode["rl_controller_node"]
        Master["ROS Master"]
    end
    
    subgraph "RL_Framework"
        Task["BaseTask instance"]
        Agent["BaseAgent instance"]
    end
    
    Unity -->|"pose, imu"| Master
    Master -->|"pose, imu"| RLNode
    RLNode -->|"state vector"| Task
    Task -->|"reward, done"| Agent
    Agent -->|"action vector"| Task
    Task -->|"cmd_force"| RLNode
    RLNode -->|"cmd_force"| Master
    Master -->|"cmd_force"| Unity
```

### Message Processing Pipeline

The node processes incoming sensor data through a structured pipeline:

1. **Message Reception**: Pose and IMU messages received via subscription callbacks
2. **Data Extraction**: Relevant components extracted and timestamp normalized
3. **State Composition**: Sensor data combined into state vector for RL framework
4. **Action Generation**: Agent produces action based on current state
5. **Command Publication**: Action converted to ROS Wrench message and published

Sources: [quad_controller_rl/scripts/rl_controller_node:115-134,72-80]()

## Node Lifecycle Management

The `RLControllerNode` implements a complete lifecycle management system that handles initialization, episode execution, and graceful shutdown:

### Startup Sequence

1. **Parameter Loading**: Task and agent names read from ROS parameter server
2. **Class Instantiation**: Dynamic loading of task and agent classes
3. **Service Waiting**: Block until required services are available
4. **Topic Setup**: Establish publishers and subscribers
5. **Episode Initialization**: Begin first episode with reset

### Shutdown Conditions

The node terminates under two conditions:
- **Episode Limit**: Maximum number of episodes reached
- **ROS Shutdown**: External shutdown signal received

When the episode limit is reached, the node logs completion information and calls `rospy.signal_shutdown()` to initiate graceful termination.

Sources: [quad_controller_rl/scripts/rl_controller_node:106-110,137-142]()

---

# Page: Launch Configuration

# Launch Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quad_controller_rl/launch/rl_controller.launch](quad_controller_rl/launch/rl_controller.launch)

</details>



This document explains the ROS launch configuration system for the RL-Quadcopter project, focusing on how to configure and customize task and agent selection through the launch file parameters. This covers the launch file structure, command-line arguments, parameter passing, and node orchestration.

For information about the specific ROS nodes that are launched, see [ROS Nodes](#4.1). For details about implementing custom tasks and agents, see [Task System](#3.1) and [Agent System](#3.2).

## Launch System Overview

The RL-Quadcopter system uses a single ROS launch file to coordinate the entire reinforcement learning workflow. The launch configuration provides a flexible interface for selecting different task-agent combinations without modifying source code.

### Launch File Structure

```mermaid
graph TD
    LaunchFile["rl_controller.launch"]
    
    subgraph "Command-Line Arguments"
        TaskArg["task argument<br/>default: Takeoff"]
        AgentArg["agent argument<br/>default: RandomPolicySearch"]
        SimArg["sim argument<br/>default: DroneSim path"]
        OutArg["out argument<br/>default: output directory"]
    end
    
    subgraph "ROS Parameters"
        TaskParam["task parameter<br/>rospy.get_param('task')"]
        AgentParam["agent parameter<br/>rospy.get_param('agent')"]
        OutParam["out parameter<br/>rospy.get_param('out')"]
    end
    
    subgraph "ROS Nodes"
        RLController["rl_controller_node<br/>Main control logic"]
        DroneSim["drone_sim<br/>Simulator interface"]
    end
    
    LaunchFile --> TaskArg
    LaunchFile --> AgentArg
    LaunchFile --> SimArg
    LaunchFile --> OutArg
    
    TaskArg --> TaskParam
    AgentArg --> AgentParam
    OutArg --> OutParam
    
    LaunchFile --> RLController
    LaunchFile --> DroneSim
    
    TaskParam -.-> RLController
    AgentParam -.-> RLController
    OutParam -.-> RLController
    SimArg -.-> DroneSim
```

Sources: [quad_controller_rl/launch/rl_controller.launch:1-16]()

## Command-Line Arguments

The launch file accepts four command-line arguments that control system behavior:

| Argument | Default Value | Purpose | Example |
|----------|---------------|---------|---------|
| `task` | `Takeoff` | Specifies the task class to execute | `Hover`, `Landing` |
| `agent` | `RandomPolicySearch` | Specifies the agent class to use | `DDPG`, `TRPO` |
| `sim` | `$(find quad_controller_rl)/sim/DroneSim` | Path to simulator executable | Custom simulator path |
| `out` | `$(find quad_controller_rl)/out` | Output directory for results | Custom output location |

### Argument Definition Structure

Each argument follows the ROS launch file pattern with default values and documentation:

```mermaid
graph LR
    subgraph "Argument Definition Pattern"
        ArgName["arg name"]
        DefaultValue["default value"]
        DocString["documentation string"]
    end
    
    subgraph "task Argument Example"
        TaskName["name: task"]
        TaskDefault["default: Takeoff"]
        TaskDoc["doc: Task to run, a subclass of BaseTask"]
    end
    
    ArgName --> TaskName
    DefaultValue --> TaskDefault
    DocString --> TaskDoc
```

Sources: [quad_controller_rl/launch/rl_controller.launch:2-6]()

## Parameter Configuration

The launch file converts command-line arguments to ROS parameters, making them accessible to running nodes through the ROS parameter server.

### Parameter Mapping

```mermaid
graph LR
    subgraph "Command-Line Space"
        TaskCLI["$(arg task)"]
        AgentCLI["$(arg agent)"]
        OutCLI["$(arg out)"]
    end
    
    subgraph "ROS Parameter Space"
        TaskROS["task parameter"]
        AgentROS["agent parameter"]
        OutROS["out parameter"]
    end
    
    subgraph "Code Access"
        TaskCode["rospy.get_param('task')"]
        AgentCode["rospy.get_param('agent')"]
        OutCode["rospy.get_param('out')"]
    end
    
    TaskCLI --> TaskROS
    AgentCLI --> AgentROS
    OutCLI --> OutROS
    
    TaskROS --> TaskCode
    AgentROS --> AgentCode
    OutROS --> OutCode
```

Sources: [quad_controller_rl/launch/rl_controller.launch:8-11]()

## Node Launch Configuration

The launch file orchestrates two primary ROS nodes that work together to execute the reinforcement learning workflow:

### Node Definitions

| Node Name | Package | Type | Purpose |
|-----------|---------|------|---------|
| `rl_controller` | `quad_controller_rl` | `rl_controller_node` | Main RL control logic |
| `drone_sim` | `quad_controller_rl` | `drone_sim` | Simulator interface |

### Node Launch Process

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Launch as "rl_controller.launch"
    participant ROSMaster as "ROS Master"
    participant RLNode as "rl_controller_node"
    participant SimNode as "drone_sim"
    
    CLI->>Launch: "roslaunch with arguments"
    Launch->>ROSMaster: "Set parameters"
    Launch->>RLNode: "Launch rl_controller"
    Launch->>SimNode: "Launch drone_sim"
    
    RLNode->>ROSMaster: "rospy.get_param('task')"
    RLNode->>ROSMaster: "rospy.get_param('agent')"
    RLNode->>ROSMaster: "rospy.get_param('out')"
    
    ROSMaster-->>RLNode: "Parameter values"
    
    Note over RLNode,SimNode: "Nodes execute RL workflow"
```

Sources: [quad_controller_rl/launch/rl_controller.launch:13-15]()

## Usage Examples

### Basic Launch

Launch with default configuration (Takeoff task, RandomPolicySearch agent):

```bash
roslaunch quad_controller_rl rl_controller.launch
```

### Custom Task Selection

Launch with Hover task:

```bash
roslaunch quad_controller_rl rl_controller.launch task:=Hover
```

### Custom Agent Selection

Launch with DDPG agent:

```bash
roslaunch quad_controller_rl rl_controller.launch agent:=DDPG
```

### Combined Configuration

Launch with custom task and agent:

```bash
roslaunch quad_controller_rl rl_controller.launch task:=Landing agent:=TRPO
```

### Custom Output Directory

Launch with custom output location:

```bash
roslaunch quad_controller_rl rl_controller.launch out:=/custom/output/path
```

## Configuration Validation

The launch system relies on the following validation mechanisms:

### Task Class Resolution

The `task` parameter must correspond to a valid task class that inherits from `BaseTask`. The system performs runtime validation when the `rl_controller_node` attempts to instantiate the specified task class.

### Agent Class Resolution

The `agent` parameter must correspond to a valid agent class that inherits from `BaseAgent`. Similar to tasks, validation occurs during runtime instantiation.

### Path Validation

The `sim` and `out` parameters undergo path validation to ensure:
- Simulator executable exists and is executable
- Output directory is writable or can be created

Sources: [quad_controller_rl/launch/rl_controller.launch:1-16]()

---

# Page: Services and Messages

# Services and Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quad_controller_rl/CMakeLists.txt](quad_controller_rl/CMakeLists.txt)
- [quad_controller_rl/srv/SetPose.srv](quad_controller_rl/srv/SetPose.srv)

</details>



This document covers the ROS services and message types used in the RL-Quadcopter system for communication between the reinforcement learning controller and the simulation environment. It focuses on the custom service definitions and standard ROS message types that enable the RL agent to interact with the quadcopter simulator.

For information about the broader ROS integration architecture, see [ROS Integration](#4). For details about the ROS nodes that use these services and messages, see [ROS Nodes](#4.1).

## ROS Services Overview

The system defines custom ROS services to enable discrete control operations that require confirmation or response data. These services provide a request-response communication pattern, unlike the continuous streaming nature of ROS topics.

### Service Generation Configuration

The build system generates ROS services through the catkin build process defined in the CMakeLists.txt configuration.

```mermaid
graph TD
    subgraph "Build Configuration"
        CMakeLists["CMakeLists.txt"]
        ServiceFiles["srv/SetPose.srv"]
        Dependencies["Dependencies"]
    end
    
    subgraph "Generated Services"
        SetPoseService["/quad_rotor/set_pose"]
        ServiceInterfaces["Python/C++ Interfaces"]
    end
    
    subgraph "Dependencies"
        GeometryMsgs["geometry_msgs"]
        StdSrvs["std_srvs"]
        MessageGeneration["message_generation"]
    end
    
    CMakeLists --> ServiceFiles
    ServiceFiles --> SetPoseService
    Dependencies --> ServiceInterfaces
    GeometryMsgs --> SetPoseService
    StdSrvs --> SetPoseService
    MessageGeneration --> ServiceInterfaces
```

**Service Definition Structure**
```mermaid
graph LR
    subgraph "SetPose.srv Structure"
        Request["Request"]
        Response["Response"]
        Separator["---"]
    end
    
    subgraph "Request Fields"
        PoseField["geometry_msgs/Pose pose"]
    end
    
    subgraph "Response Fields"
        SuccessField["bool success"]
        MessageField["string message"]
    end
    
    Request --> PoseField
    Response --> SuccessField
    Response --> MessageField
    Request --> Separator
    Separator --> Response
```

Sources: [quad_controller_rl/CMakeLists.txt:43-46](), [quad_controller_rl/CMakeLists.txt:55-59]()

## SetPose Service

The `SetPose` service provides a mechanism for the RL controller to explicitly set the quadcopter's position and orientation in the simulation environment.

### Service Definition

The service definition follows the standard ROS service pattern with a request containing the desired pose and a response indicating success or failure.

| Field | Type | Description |
|-------|------|-------------|
| **Request** | | |
| `pose` | `geometry_msgs/Pose` | Target position and orientation for the quadcopter |
| **Response** | | |
| `success` | `bool` | Indicates whether the pose was successfully set |
| `message` | `string` | Additional information about the operation result |

### Service Interface Structure

```mermaid
graph TD
    subgraph "SetPose Service Interface"
        ServiceName["/quad_rotor/set_pose"]
        RequestStruct["SetPoseRequest"]
        ResponseStruct["SetPoseResponse"]
    end
    
    subgraph "Request Components"
        GeometryPose["geometry_msgs/Pose"]
        Position["Point position"]
        Orientation["Quaternion orientation"]
    end
    
    subgraph "Response Components"
        BoolSuccess["bool success"]
        StringMessage["string message"]
    end
    
    ServiceName --> RequestStruct
    ServiceName --> ResponseStruct
    RequestStruct --> GeometryPose
    GeometryPose --> Position
    GeometryPose --> Orientation
    ResponseStruct --> BoolSuccess
    ResponseStruct --> StringMessage
```

Sources: [quad_controller_rl/srv/SetPose.srv:1-4]()

## Standard ROS Messages

The system utilizes standard ROS message types for communication, avoiding the need for custom message definitions. These messages are part of the `geometry_msgs` package and provide well-established interfaces for spatial data.

### Message Types in Use

| Message Type | Usage | Components |
|--------------|-------|------------|
| `geometry_msgs/Pose` | Position and orientation | `Point position`, `Quaternion orientation` |
| `geometry_msgs/PoseStamped` | Timestamped pose data | `Header header`, `Pose pose` |
| `geometry_msgs/Wrench` | Force and torque commands | `Vector3 force`, `Vector3 torque` |
| `geometry_msgs/Twist` | Linear and angular velocity | `Vector3 linear`, `Vector3 angular` |
| `sensor_msgs/Imu` | Inertial measurement data | `Quaternion orientation`, `Vector3 angular_velocity`, `Vector3 linear_acceleration` |

### Message Dependency Chain

```mermaid
graph TD
    subgraph "Message Hierarchy"
        GeometryMsgs["geometry_msgs"]
        SensorMsgs["sensor_msgs"]
        StdMsgs["std_msgs"]
    end
    
    subgraph "Core Message Types"
        Pose["Pose"]
        PoseStamped["PoseStamped"]
        Wrench["Wrench"]
        Twist["Twist"]
        Imu["Imu"]
    end
    
    subgraph "Primitive Components"
        Point["Point"]
        Quaternion["Quaternion"]
        Vector3["Vector3"]
        Header["Header"]
    end
    
    GeometryMsgs --> Pose
    GeometryMsgs --> PoseStamped
    GeometryMsgs --> Wrench
    GeometryMsgs --> Twist
    SensorMsgs --> Imu
    
    Pose --> Point
    Pose --> Quaternion
    PoseStamped --> Header
    PoseStamped --> Pose
    Wrench --> Vector3
    Twist --> Vector3
    Imu --> Quaternion
    Imu --> Vector3
```

Sources: [quad_controller_rl/CMakeLists.txt:17-21](), [quad_controller_rl/CMakeLists.txt:57-58]()

## Service-Message Communication Flow

The services and messages work together to enable bidirectional communication between the RL controller and the simulation environment. Services handle discrete operations while messages provide continuous data streams.

### Communication Pattern

```mermaid
sequenceDiagram
    participant RLController as "RL Controller"
    participant ROSMaster as "ROS Master"
    participant SimulatorNode as "Simulator Node"
    
    Note over RLController,SimulatorNode: Service Call Pattern
    RLController->>+ROSMaster: Call /quad_rotor/set_pose
    ROSMaster->>+SimulatorNode: Forward SetPose request
    SimulatorNode->>SimulatorNode: Apply pose change
    SimulatorNode->>-ROSMaster: Return success/failure
    ROSMaster->>-RLController: Return SetPose response
    
    Note over RLController,SimulatorNode: Continuous Message Stream
    SimulatorNode->>ROSMaster: Publish pose updates
    ROSMaster->>RLController: Forward pose messages
    RLController->>ROSMaster: Publish control commands
    ROSMaster->>SimulatorNode: Forward control messages
```

### Integration with System Architecture

```mermaid
graph TB
    subgraph "ROS Communication Layer"
        Services["ROS Services"]
        Topics["ROS Topics"]
        Messages["ROS Messages"]
    end
    
    subgraph "Service Operations"
        SetPoseService["/quad_rotor/set_pose"]
        ResetService["/quad_rotor/reset_orientation"]
    end
    
    subgraph "Topic Communications"
        PoseTopic["/quad_rotor/pose"]
        IMUTopic["/quad_rotor/imu"]
        CmdTopic["/quad_rotor/cmd_force"]
    end
    
    subgraph "Message Types"
        GeometryMsgs["geometry_msgs/*"]
        SensorMsgs["sensor_msgs/*"]
        StdMsgs["std_msgs/*"]
    end
    
    subgraph "System Components"
        RLController["RL Controller Node"]
        Simulator["Simulator Interface"]
    end
    
    Services --> SetPoseService
    Services --> ResetService
    Topics --> PoseTopic
    Topics --> IMUTopic
    Topics --> CmdTopic
    Messages --> GeometryMsgs
    Messages --> SensorMsgs
    Messages --> StdMsgs
    
    SetPoseService --> RLController
    SetPoseService --> Simulator
    PoseTopic --> RLController
    CmdTopic --> Simulator
    GeometryMsgs --> SetPoseService
    GeometryMsgs --> PoseTopic
    SensorMsgs --> IMUTopic
```

Sources: [quad_controller_rl/CMakeLists.txt:16-21](), [quad_controller_rl/srv/SetPose.srv:1-4]()

## Build System Integration

The catkin build system handles the generation of service and message interfaces, creating the necessary Python and C++ bindings for use by ROS nodes.

### Build Dependencies

The build configuration specifies the required dependencies for service and message generation:

- `message_generation`: Provides the build-time tools for generating service interfaces
- `geometry_msgs`: Standard geometric message types used in service definitions
- `std_srvs`: Standard service response types
- `std_msgs`: Basic message primitives

### Runtime Dependencies

The generated services depend on runtime message libraries specified in the catkin package configuration:

- `message_runtime`: Runtime support for generated services
- `geometry_msgs`: Runtime message type support
- `std_srvs`: Runtime service type support

Sources: [quad_controller_rl/CMakeLists.txt:78-83](), [quad_controller_rl/CMakeLists.txt:55-59]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quad_controller_rl/notebooks/RL-Quadcopter.ipynb](quad_controller_rl/notebooks/RL-Quadcopter.ipynb)
- [quad_controller_rl/notebooks/images/quadcopter_tumble.mp4](quad_controller_rl/notebooks/images/quadcopter_tumble.mp4)
- [quad_controller_rl/src/quad_controller_rl/util.py](quad_controller_rl/src/quad_controller_rl/util.py)

</details>



## Purpose and Scope

This document describes the development workflow for creating and iterating on reinforcement learning agents and tasks within the RL-Quadcopter system. It covers the complete cycle from initial development through experimentation and analysis.

For information about specific utility functions and development tools, see [Utilities and Tools](#5.1). For details on the ROS integration and launch configuration, see [ROS Integration](#4).

## Development Cycle Overview

The development workflow follows a structured cycle that integrates code development, experimentation, and analysis:

```mermaid
flowchart TD
    subgraph "Setup Phase"
        SetupVM["Setup VM Environment<br/>RoboVM_V2.1.0"]
        InstallDeps["Install Dependencies<br/>requirements.txt"]
        ConfigNetwork["Configure Network<br/>ros_settings.txt"]
        TestConnection["Test ROS Connection<br/>roscore + DroneSim"]
    end
    
    subgraph "Development Phase"
        CreateAgent["Create Agent Class<br/>agents/my_agent.py"]
        CreateTask["Create Task Class<br/>tasks/my_task.py"]
        UpdateInits["Update __init__.py<br/>Import Registration"]
        JupyterDev["Jupyter Development<br/>RL-Quadcopter.ipynb"]
        BuildSystem["Build ROS Package<br/>catkin_make"]
    end
    
    subgraph "Execution Phase"
        LaunchROS["Launch ROS System<br/>roslaunch command"]
        StartSim["Start DroneSim<br/>Unity Simulator"]
        RunEpisodes["Execute Episodes<br/>Agent-Environment Loop"]
        CollectData["Collect Results<br/>CSV logs"]
    end
    
    subgraph "Analysis Phase"
        PlotResults["Plot Statistics<br/>plot_stats utility"]
        AnalyzePerformance["Analyze Performance<br/>Reward trends"]
        TuneParameters["Tune Hyperparameters<br/>Agent/Task config"]
        DocumentResults["Document Results<br/>Jupyter notebook"]
    end
    
    %% Setup flow
    SetupVM --> InstallDeps
    InstallDeps --> ConfigNetwork
    ConfigNetwork --> TestConnection
    
    %% Development flow
    TestConnection --> CreateAgent
    CreateAgent --> CreateTask
    CreateTask --> UpdateInits
    UpdateInits --> JupyterDev
    JupyterDev --> BuildSystem
    
    %% Execution flow
    BuildSystem --> LaunchROS
    LaunchROS --> StartSim
    StartSim --> RunEpisodes
    RunEpisodes --> CollectData
    
    %% Analysis flow
    CollectData --> PlotResults
    PlotResults --> AnalyzePerformance
    AnalyzePerformance --> TuneParameters
    TuneParameters --> DocumentResults
    
    %% Iteration connections
    DocumentResults --> CreateAgent
    TuneParameters --> CreateAgent
    AnalyzePerformance --> CreateTask
```

Sources: [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:13-166](), [quad_controller_rl/src/quad_controller_rl/util.py:8-24]()

## Agent Development Workflow

### Creating New Agents

The agent development process follows a standardized pattern using the `BaseAgent` framework:

```mermaid
flowchart TD
    subgraph "Agent Creation Process"
        BaseAgent["BaseAgent Class<br/>agents/base_agent.py"]
        NewAgentFile["Create New Agent File<br/>agents/my_agent.py"]
        InheritBase["Inherit from BaseAgent<br/>class MyAgent(BaseAgent)"]
        ImplementStep["Implement step() Method<br/>state, reward, done → action"]
        AddHelperMethods["Add Helper Methods<br/>act(), learn(), reset_episode_vars()"]
    end
    
    subgraph "Registration Process"
        UpdateInit["Update agents/__init__.py<br/>from .my_agent import MyAgent"]
        TestImport["Test Import<br/>Python import validation"]
    end
    
    subgraph "Development Patterns"
        StateCaching["State Caching<br/>Store previous state/action"]
        ExperienceStorage["Experience Storage<br/>⟨St-1, At-1, Rt, St, done⟩"]
        BatchLearning["Batch Learning<br/>Episode-end processing"]
        ParameterLogging["Parameter Logging<br/>Track learning progress"]
    end
    
    %% Creation flow
    BaseAgent --> NewAgentFile
    NewAgentFile --> InheritBase
    InheritBase --> ImplementStep
    ImplementStep --> AddHelperMethods
    
    %% Registration flow
    AddHelperMethods --> UpdateInit
    UpdateInit --> TestImport
    
    %% Development patterns
    ImplementStep --> StateCaching
    StateCaching --> ExperienceStorage
    ExperienceStorage --> BatchLearning
    BatchLearning --> ParameterLogging
```

### Key Agent Implementation Points

| Development Aspect | Implementation Details |
|-------------------|----------------------|
| **Method Signature** | `step(state, reward, done)` → `action` |
| **State Management** | Cache previous state/action for experience tuples |
| **Episode Handling** | Process `done=True` for cleanup/batch learning |
| **Action Constraints** | Ensure actions match task's action space |
| **Learning Timing** | Typically on episode end or after experience buffer fills |

Sources: [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:82-148]()

## Task Development Workflow

### Creating New Tasks

Task development follows the `BaseTask` framework with specific override requirements:

```mermaid
flowchart TD
    subgraph "Task Creation Process"
        BaseTask["BaseTask Class<br/>tasks/base_task.py"]
        NewTaskFile["Create New Task File<br/>tasks/my_task.py"]
        InheritBase["Inherit from BaseTask<br/>class MyTask(BaseTask)"]
        DefineSpaces["Define State/Action Spaces<br/>gym.spaces.Box"]
        InitializeVars["Initialize Task Variables<br/>max_duration, target_params"]
    end
    
    subgraph "Required Method Implementation"
        ImplementReset["Implement reset() Method<br/>Return initial Pose, Twist"]
        ImplementUpdate["Implement update() Method<br/>Process sensor data"]
        StateComputation["Compute State Vector<br/>From pose, velocity, etc."]
        RewardComputation["Compute Reward Signal<br/>Task-specific scoring"]
        DoneComputation["Compute Done Flag<br/>Success/timeout conditions"]
        ActionProcessing["Process Agent Action<br/>Convert to Wrench message"]
    end
    
    subgraph "Registration Process"
        UpdateInit["Update tasks/__init__.py<br/>from .my_task import MyTask"]
        TestTask["Test Task Creation<br/>Validate spaces/methods"]
    end
    
    %% Creation flow
    BaseTask --> NewTaskFile
    NewTaskFile --> InheritBase
    InheritBase --> DefineSpaces
    DefineSpaces --> InitializeVars
    
    %% Implementation flow
    InitializeVars --> ImplementReset
    ImplementReset --> ImplementUpdate
    ImplementUpdate --> StateComputation
    StateComputation --> RewardComputation
    RewardComputation --> DoneComputation
    DoneComputation --> ActionProcessing
    
    %% Registration flow
    ActionProcessing --> UpdateInit
    UpdateInit --> TestTask
```

### Task Implementation Requirements

| Method | Purpose | Input | Output |
|--------|---------|-------|---------|
| `__init__()` | Define spaces and parameters | None | None |
| `reset()` | Initialize episode | None | `(Pose, Twist)` |
| `update()` | Process timestep | `timestamp, pose, angular_velocity, linear_acceleration` | `(Wrench, done)` |
| `set_agent()` | Register agent | `agent` | None |

Sources: [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:34-81]()

## Experiment Execution Workflow

### Running Experiments

The execution workflow integrates ROS launch configuration with parameter specification:

```mermaid
flowchart LR
    subgraph "Launch Configuration"
        LaunchCommand["roslaunch quad_controller_rl<br/>rl_controller.launch"]
        TaskParam["task:=TaskName<br/>Specify task class"]
        AgentParam["agent:=AgentName<br/>Specify agent class"]
        SimParam["sim:=<path><br/>Optional simulator path"]
    end
    
    subgraph "System Components"
        ROSMaster["ROS Master<br/>Communication hub"]
        RLController["rl_controller_node<br/>Episode management"]
        DroneSim["DroneSim<br/>Unity simulator"]
        NetworkBridge["Network Bridge<br/>VM ↔ Host communication"]
    end
    
    subgraph "Execution Flow"
        SystemInit["System Initialization<br/>Node startup"]
        EpisodeLoop["Episode Loop<br/>reset() → update() cycles"]
        DataCollection["Data Collection<br/>CSV logging"]
        TerminationCheck["Termination Check<br/>Max episodes/time"]
    end
    
    %% Launch flow
    LaunchCommand --> TaskParam
    TaskParam --> AgentParam
    AgentParam --> SimParam
    
    %% System startup
    SimParam --> ROSMaster
    ROSMaster --> RLController
    RLController --> DroneSim
    DroneSim --> NetworkBridge
    
    %% Execution flow
    NetworkBridge --> SystemInit
    SystemInit --> EpisodeLoop
    EpisodeLoop --> DataCollection
    DataCollection --> TerminationCheck
    TerminationCheck --> EpisodeLoop
```

### Common Launch Commands

| Command | Purpose |
|---------|---------|
| `roslaunch quad_controller_rl rl_controller.launch` | Default (Takeoff + RandomPolicySearch) |
| `roslaunch quad_controller_rl rl_controller.launch agent:=DDPG` | Custom agent |
| `roslaunch quad_controller_rl rl_controller.launch task:=Hover agent:=DDPG` | Custom task + agent |
| `roslaunch quad_controller_rl rl_controller.launch task:=Hover agent:=DDPG sim:=<path>` | Full custom configuration |

Sources: [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:149-165]()

## Result Analysis Workflow

### Analysis Tools and Utilities

The system provides utilities for analyzing experiment results and tracking performance:

```mermaid
flowchart TD
    subgraph "Data Collection"
        EpisodeData["Episode Data<br/>Rewards, states, actions"]
        CSVLogging["CSV Logging<br/>Structured data output"]
        TimestampUtils["Timestamp Utilities<br/>get_timestamp()"]
    end
    
    subgraph "Analysis Utilities"
        PlotStats["plot_stats() Function<br/>CSV visualization"]
        PandasIntegration["Pandas Integration<br/>DataFrame operations"]
        ColumnSelection["Column Selection<br/>Flexible data views"]
        PlotCustomization["Plot Customization<br/>Matplotlib kwargs"]
    end
    
    subgraph "Jupyter Integration"
        NotebookCells["Jupyter Notebook Cells<br/>Analysis and visualization"]
        InteractiveAnalysis["Interactive Analysis<br/>Parameter exploration"]
        ResultDocumentation["Result Documentation<br/>Markdown + code"]
    end
    
    subgraph "Parameter Management"
        GetParam["get_param() Function<br/>ROS parameter access"]
        LaunchParams["Launch Parameters<br/>Command-line arguments"]
        ConfigAccess["Configuration Access<br/>Runtime parameter retrieval"]
    end
    
    %% Data flow
    EpisodeData --> CSVLogging
    CSVLogging --> TimestampUtils
    
    %% Analysis flow
    CSVLogging --> PlotStats
    PlotStats --> PandasIntegration
    PandasIntegration --> ColumnSelection
    ColumnSelection --> PlotCustomization
    
    %% Integration flow
    PlotCustomization --> NotebookCells
    NotebookCells --> InteractiveAnalysis
    InteractiveAnalysis --> ResultDocumentation
    
    %% Parameter flow
    GetParam --> LaunchParams
    LaunchParams --> ConfigAccess
```

### Utility Functions

| Function | Purpose | Parameters | Example Usage |
|----------|---------|------------|---------------|
| `get_param(name)` | Retrieve ROS parameter | `name: str` | `get_param('agent')` |
| `get_timestamp(t, format)` | Generate timestamp | `t: datetime, format: str` | `get_timestamp(format='%Y-%m-%d')` |
| `plot_stats(csv_filename, columns, **kwargs)` | Plot CSV data | `csv_filename: str, columns: list` | `plot_stats('results.csv', ['total_reward'])` |

Sources: [quad_controller_rl/src/quad_controller_rl/util.py:8-24]()

## Iterative Development Process

### Development Patterns

The system supports iterative development through several key patterns:

```mermaid
flowchart TD
    subgraph "Development Iteration Cycle"
        InitialImpl["Initial Implementation<br/>Basic agent/task structure"]
        FirstRun["First Experimental Run<br/>Baseline performance"]
        PerformanceAnalysis["Performance Analysis<br/>Reward plots + behavior"]
        IdentifyIssues["Identify Issues<br/>Poor convergence, instability"]
        ParameterTuning["Parameter Tuning<br/>Hyperparameter adjustment"]
        AlgorithmRefinement["Algorithm Refinement<br/>Method improvements"]
        RewardEngineering["Reward Engineering<br/>Task optimization"]
        ValidationRun["Validation Run<br/>Confirm improvements"]
    end
    
    subgraph "Common Development Challenges"
        StateSpaceDesign["State Space Design<br/>Information vs dimensionality"]
        RewardSparsity["Reward Sparsity<br/>Dense vs sparse rewards"]
        ActionSpace["Action Space<br/>Continuous control challenges"]
        EpisodeLength["Episode Length<br/>Timeout vs success"]
        Exploration["Exploration Strategy<br/>Random vs guided"]
    end
    
    subgraph "Debugging Strategies"
        DebugPrinting["Debug Printing<br/>State/action/reward traces"]
        VisualizationTools["Visualization Tools<br/>Real-time monitoring"]
        ParameterLogging["Parameter Logging<br/>Learning progress tracking"]
        ComponentTesting["Component Testing<br/>Isolated functionality"]
    end
    
    %% Iteration flow
    InitialImpl --> FirstRun
    FirstRun --> PerformanceAnalysis
    PerformanceAnalysis --> IdentifyIssues
    IdentifyIssues --> ParameterTuning
    ParameterTuning --> AlgorithmRefinement
    AlgorithmRefinement --> RewardEngineering
    RewardEngineering --> ValidationRun
    ValidationRun --> PerformanceAnalysis
    
    %% Challenge connections
    IdentifyIssues --> StateSpaceDesign
    IdentifyIssues --> RewardSparsity
    IdentifyIssues --> ActionSpace
    IdentifyIssues --> EpisodeLength
    IdentifyIssues --> Exploration
    
    %% Debugging connections
    ParameterTuning --> DebugPrinting
    AlgorithmRefinement --> VisualizationTools
    RewardEngineering --> ParameterLogging
    ValidationRun --> ComponentTesting
```

### Best Practices

| Development Phase | Best Practices |
|------------------|----------------|
| **Initial Implementation** | Start with simple algorithms, minimal state spaces |
| **Experimentation** | Run multiple seeds, track all hyperparameters |
| **Analysis** | Use plotting utilities, document all changes |
| **Iteration** | Make incremental changes, maintain version control |
| **Validation** | Test edge cases, verify reproducibility |

Sources: [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:172-351]()

## Integration with Development Tools

The development workflow integrates with various tools and utilities provided by the system. For detailed information about parameter management utilities, timestamping functions, and plotting tools, see [Utilities and Tools](#5.1). For information about the ROS launch system and configuration options, see [Launch Configuration](#4.2).

Sources: [quad_controller_rl/src/quad_controller_rl/util.py:1-24](), [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:1-376]()

---

# Page: Utilities and Tools

# Utilities and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quad_controller_rl/notebooks/images/quadcopter_tumble.png](quad_controller_rl/notebooks/images/quadcopter_tumble.png)
- [quad_controller_rl/src/quad_controller_rl/util.py](quad_controller_rl/src/quad_controller_rl/util.py)

</details>



This document covers the development utilities and helper functions that support the RL-Quadcopter development workflow. These tools facilitate parameter management, result tracking, and data visualization during agent training and evaluation.

For information about the overall development workflow and iteration cycles, see [Development Workflow](#5). For details about the ROS integration that these utilities support, see [ROS Integration](#4).

## Purpose and Scope

The utilities in this system provide essential support functions for:
- **Parameter Management**: Retrieving ROS launch parameters and runtime configuration
- **Timestamping**: Creating consistent timestamps for logging and file naming
- **Data Visualization**: Plotting training statistics and performance metrics

These tools are designed to work seamlessly with the ROS environment and the reinforcement learning training loop.

## Utility Functions Overview

The core utility functions are centralized in a single module that provides clean interfaces for common development tasks.

```mermaid
graph TB
    subgraph "util.py Module"
        getParam["get_param()"]
        getTimestamp["get_timestamp()"]
        plotStats["plot_stats()"]
    end
    
    subgraph "ROS Integration"
        rosParam["rospy.get_param()"]
        launchFile["rl_controller.launch"]
        cmdLine["Command Line Args"]
    end
    
    subgraph "Data Management"
        csvFiles["CSV Log Files"]
        pandasDf["pandas.DataFrame"]
        plotOutput["Matplotlib Plots"]
    end
    
    subgraph "Timestamp Usage"
        fileNaming["File Naming"]
        logEntries["Log Entries"]
        sessionTracking["Session Tracking"]
    end
    
    getParam --> rosParam
    rosParam --> launchFile
    rosParam --> cmdLine
    
    plotStats --> csvFiles
    csvFiles --> pandasDf
    pandasDf --> plotOutput
    
    getTimestamp --> fileNaming
    getTimestamp --> logEntries
    getTimestamp --> sessionTracking
```

**Sources: [quad_controller_rl/src/quad_controller_rl/util.py:1-24]()**

## Parameter Management

The `get_param()` function provides a clean interface for retrieving ROS parameters set via launch files or command line arguments.

### Function Signature and Usage

| Function | Purpose | Parameters | Return Type |
|----------|---------|------------|-------------|
| `get_param(name)` | Retrieve ROS parameter value | `name`: Parameter name string | Any (parameter value) |

### Common Parameter Retrieval Patterns

The parameter system supports the ROS launch configuration system where parameters can be specified in multiple ways:

```mermaid
flowchart LR
    subgraph "Parameter Sources"
        launchFile["Launch File<br/>rl_controller.launch"]
        cmdLine["Command Line<br/>roslaunch args"]
        defaultVals["Default Values<br/>in launch file"]
    end
    
    subgraph "Parameter Retrieval"
        getParamFunc["get_param(name)"]
        rospyGet["rospy.get_param()"]
    end
    
    subgraph "Common Parameters"
        agentParam["agent:=DDPG"]
        taskParam["task:=Hover"]
        epLenParam["episode_length:=10"]
    end
    
    launchFile --> getParamFunc
    cmdLine --> getParamFunc
    defaultVals --> getParamFunc
    
    getParamFunc --> rospyGet
    
    rospyGet --> agentParam
    rospyGet --> taskParam
    rospyGet --> epLenParam
```

**Sources: [quad_controller_rl/src/quad_controller_rl/util.py:8-10]()**

## Timestamping System

The `get_timestamp()` function provides consistent timestamp formatting for logging and file naming throughout the system.

### Timestamp Configuration

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `t` | `None` (current time) | Custom datetime object |
| `format` | `'%Y-%m-%d_%H-%M-%S'` | strftime format string |

### Timestamp Usage Patterns

```mermaid
graph TB
    subgraph "Timestamp Generation"
        getCurrentTime["datetime.now()"]
        customTime["Custom datetime.datetime"]
        formatString["Format String<br/>'%Y-%m-%d_%H-%M-%S'"]
    end
    
    subgraph "get_timestamp Function"
        timestampFunc["get_timestamp(t=None, format=...)"]
        strftimeCall["t.strftime(format)"]
    end
    
    subgraph "Output Applications"
        fileNames["File Names<br/>results_2024-01-15_14-30-25.csv"]
        logEntries["Log Entries<br/>Session timestamps"]
        sessionIds["Session IDs<br/>Unique run identification"]
    end
    
    getCurrentTime --> timestampFunc
    customTime --> timestampFunc
    formatString --> timestampFunc
    
    timestampFunc --> strftimeCall
    strftimeCall --> fileNames
    strftimeCall --> logEntries
    strftimeCall --> sessionIds
```

**Sources: [quad_controller_rl/src/quad_controller_rl/util.py:13-17]()**

## Data Visualization Tools

The `plot_stats()` function provides a streamlined interface for visualizing training statistics from CSV log files.

### Plot Function Configuration

| Parameter | Default Value | Type | Purpose |
|-----------|---------------|------|---------|
| `csv_filename` | Required | `str` | Path to CSV file |
| `columns` | `['total_reward']` | `list` | Columns to plot |
| `**kwargs` | `{}` | `dict` | Additional plot arguments |

### Data Flow and Processing

```mermaid
graph TB
    subgraph "Input Data"
        csvFile["CSV Log File<br/>Training Statistics"]
        columnSpec["Column Specification<br/>['total_reward', 'episode_length']"]
        plotKwargs["Plot Arguments<br/>title, xlabel, ylabel, etc."]
    end
    
    subgraph "plot_stats Function"
        plotStatsFunc["plot_stats(csv_filename, columns, **kwargs)"]
        pandasRead["pd.read_csv(csv_filename)"]
        dataFrameSelect["df_stats[columns]"]
        plotCall["df.plot(**kwargs)"]
    end
    
    subgraph "Output Visualization"
        matplotlibPlot["Matplotlib Plot"]
        statisticsDisplay["Training Statistics Display"]
        performanceAnalysis["Performance Analysis"]
    end
    
    csvFile --> plotStatsFunc
    columnSpec --> plotStatsFunc
    plotKwargs --> plotStatsFunc
    
    plotStatsFunc --> pandasRead
    pandasRead --> dataFrameSelect
    dataFrameSelect --> plotCall
    
    plotCall --> matplotlibPlot
    matplotlibPlot --> statisticsDisplay
    statisticsDisplay --> performanceAnalysis
```

**Sources: [quad_controller_rl/src/quad_controller_rl/util.py:20-24]()**

## Integration with Development Workflow

These utilities integrate with the broader development workflow to support iterative agent development and analysis.

### Workflow Integration Points

```mermaid
flowchart TB
    subgraph "Training Phase"
        agentTraining["Agent Training Loop"]
        paramConfig["Parameter Configuration<br/>get_param()"]
        sessionStart["Session Initialization<br/>get_timestamp()"]
    end
    
    subgraph "Data Collection"
        csvLogging["CSV Data Logging"]
        timestampedFiles["Timestamped Output Files"]
        statisticsCapture["Statistics Capture"]
    end
    
    subgraph "Analysis Phase"
        dataVisualization["Data Visualization<br/>plot_stats()"]
        performanceReview["Performance Review"]
        parameterTuning["Parameter Tuning"]
    end
    
    subgraph "Iteration Cycle"
        resultAnalysis["Result Analysis"]
        configAdjustment["Configuration Adjustment"]
        nextTrainingRun["Next Training Run"]
    end
    
    agentTraining --> paramConfig
    paramConfig --> sessionStart
    sessionStart --> csvLogging
    csvLogging --> timestampedFiles
    timestampedFiles --> statisticsCapture
    
    statisticsCapture --> dataVisualization
    dataVisualization --> performanceReview
    performanceReview --> parameterTuning
    
    parameterTuning --> resultAnalysis
    resultAnalysis --> configAdjustment
    configAdjustment --> nextTrainingRun
    nextTrainingRun --> agentTraining
```

**Sources: [quad_controller_rl/src/quad_controller_rl/util.py:1-24]()**

## Dependencies and Requirements

The utility module has minimal external dependencies, leveraging standard Python libraries and ROS infrastructure.

### Required Imports

| Import | Purpose | Usage |
|--------|---------|-------|
| `pandas` | Data manipulation | CSV reading and DataFrame operations |
| `rospy` | ROS Python API | Parameter retrieval |
| `datetime` | Time handling | Timestamp generation |

### System Integration Dependencies

The utilities assume the following system components are available:
- **ROS Parameter Server**: For parameter retrieval functionality
- **CSV Log Files**: Generated by the training system for visualization
- **Matplotlib Backend**: For plot rendering (via pandas plotting)

**Sources: [quad_controller_rl/src/quad_controller_rl/util.py:3-6]()**

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quad_controller_rl/CMakeLists.txt](quad_controller_rl/CMakeLists.txt)
- [quad_controller_rl/package.xml](quad_controller_rl/package.xml)
- [quad_controller_rl/setup.py](quad_controller_rl/setup.py)
- [quad_controller_rl/src/quad_controller_rl/__init__.py](quad_controller_rl/src/quad_controller_rl/__init__.py)

</details>



## Purpose and Scope

This document describes the build system architecture for the RL-Quadcopter repository, focusing on how the ROS catkin build system integrates with Python packages and service generation. The build system is responsible for compiling, installing, and managing dependencies for the `quad_controller_rl` ROS package.

For information about ROS integration and node architecture, see [ROS Integration](#4). For initial setup and build instructions, see [Getting Started](#2).

## Build System Architecture

The RL-Quadcopter build system follows the standard ROS catkin architecture, combining CMake for system-level configuration with Python setuptools for package management.

### Package Structure Overview

```mermaid
graph TB
    subgraph "ROS Package Structure"
        PackageRoot["quad_controller_rl/"]
        CMakeFile["CMakeLists.txt<br/>Build Configuration"]
        PackageXML["package.xml<br/>Package Manifest"]
        SetupPy["setup.py<br/>Python Package Setup"]
        
        subgraph "Source Structure"
            SrcDir["src/"]
            PythonPkg["quad_controller_rl/__init__.py<br/>Python Package"]
        end
        
        subgraph "Service Definitions"
            SrvDir["srv/"]
            SetPoseSrv["SetPose.srv<br/>Custom Service"]
        end
        
        subgraph "Generated Files"
            BuildDir["build/<br/>Compilation Artifacts"]
            DevelDir["devel/<br/>Development Environment"]
            InstallDir["install/<br/>Installation Target"]
        end
    end
    
    PackageRoot --> CMakeFile
    PackageRoot --> PackageXML
    PackageRoot --> SetupPy
    PackageRoot --> SrcDir
    PackageRoot --> SrvDir
    
    SrcDir --> PythonPkg
    SrvDir --> SetPoseSrv
    
    CMakeFile --> BuildDir
    CMakeFile --> DevelDir
    CMakeFile --> InstallDir
```

Sources: [quad_controller_rl/CMakeLists.txt:1-106](), [quad_controller_rl/package.xml:1-26](), [quad_controller_rl/setup.py:1-12](), [quad_controller_rl/src/quad_controller_rl/__init__.py:1]()

## CMake Configuration

The primary build configuration is defined in `CMakeLists.txt`, which orchestrates the entire build process.

### Core Build Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| `cmake_minimum_required` | `VERSION 2.8.3` | Minimum CMake version compatibility |
| `project` | `quad_controller_rl` | ROS package name |
| Python Support | `catkin_python_setup()` | Enable Python package integration |

### Dependency Management

The build system manages both build-time and runtime dependencies through catkin:

```mermaid
graph LR
    subgraph "Build Dependencies"
        MessageGen["message_generation<br/>Service Generation"]
        StdMsgs["std_msgs<br/>Standard Messages"]
        GeomMsgs["geometry_msgs<br/>Pose & Wrench"]
        StdSrvs["std_srvs<br/>Standard Services"]
    end
    
    subgraph "Runtime Dependencies"
        Rospy["rospy<br/>Python ROS Client"]
        MessageRuntime["message_runtime<br/>Service Runtime"]
        StdMsgsRun["std_msgs<br/>Message Types"]
        GeomMsgsRun["geometry_msgs<br/>Geometry Types"]
        StdSrvsRun["std_srvs<br/>Service Types"]
    end
    
    subgraph "Catkin Package"
        QuadCtrl["quad_controller_rl"]
    end
    
    MessageGen --> QuadCtrl
    StdMsgs --> QuadCtrl
    GeomMsgs --> QuadCtrl
    StdSrvs --> QuadCtrl
    
    QuadCtrl --> Rospy
    QuadCtrl --> MessageRuntime
    QuadCtrl --> StdMsgsRun
    QuadCtrl --> GeomMsgsRun
    QuadCtrl --> StdSrvsRun
```

Sources: [quad_controller_rl/CMakeLists.txt:16-21](), [quad_controller_rl/package.xml:15-25]()

## Python Package Integration

The build system integrates Python packages through the catkin Python setup mechanism.

### Python Setup Configuration

The `setup.py` file configures Python package installation:

```mermaid
graph TB
    subgraph "Python Package Setup"
        SetupPy["setup.py<br/>Package Configuration"]
        CatkinPkg["catkin_pkg.python_setup<br/>Catkin Integration"]
        DistUtils["distutils.core.setup<br/>Standard Python Setup"]
    end
    
    subgraph "Package Structure"
        PkgDir["package_dir: {'': 'src'}"]
        Packages["packages: ['quad_controller_rl']"]
        InitPy["__init__.py<br/>Package Marker"]
    end
    
    subgraph "Build Process"
        CatkinSetup["catkin_python_setup()<br/>CMake Integration"]
        Generate["generate_distutils_setup()<br/>Auto-configuration"]
    end
    
    SetupPy --> CatkinPkg
    SetupPy --> DistUtils
    CatkinPkg --> Generate
    
    Generate --> PkgDir
    Generate --> Packages
    
    PkgDir --> InitPy
    Packages --> InitPy
    
    CatkinSetup --> Generate
```

Sources: [quad_controller_rl/setup.py:1-12](), [quad_controller_rl/CMakeLists.txt:30](), [quad_controller_rl/src/quad_controller_rl/__init__.py:1]()

## Service Generation

The build system generates ROS services from `.srv` definition files.

### Service Build Process

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `add_service_files` | `SetPose.srv` | Define custom services |
| `generate_messages` | `geometry_msgs`, `std_srvs` | Generate service code |
| `catkin_package` | `message_runtime` | Runtime service support |

```mermaid
graph TD
    subgraph "Service Definition"
        SrvFile["srv/SetPose.srv<br/>Service Interface"]
    end
    
    subgraph "CMake Service Generation"
        AddSrv["add_service_files(FILES SetPose.srv)"]
        GenMsg["generate_messages(DEPENDENCIES geometry_msgs std_srvs)"]
        CatkinPkg["catkin_package(DEPENDS message_runtime)"]
    end
    
    subgraph "Generated Code"
        SrvPython["SetPose.py<br/>Python Service Classes"]
        SrvCpp["SetPose.h<br/>C++ Service Headers"]
        SrvMsg["SetPoseRequest/Response<br/>Message Types"]
    end
    
    SrvFile --> AddSrv
    AddSrv --> GenMsg
    GenMsg --> CatkinPkg
    
    GenMsg --> SrvPython
    GenMsg --> SrvCpp
    GenMsg --> SrvMsg
```

Sources: [quad_controller_rl/CMakeLists.txt:43-59]()

## Build Commands and Process

The build system follows standard catkin build procedures.

### Build Command Sequence

| Command | Purpose | Target Directory |
|---------|---------|------------------|
| `catkin_make` | Build package | `build/` |
| `catkin_make install` | Install package | `install/` |
| `source devel/setup.bash` | Setup environment | `devel/` |

### Build Process Flow

```mermaid
flowchart TD
    subgraph "Source Files"
        CMake["CMakeLists.txt"]
        PackageXML["package.xml"]
        SetupPy["setup.py"]
        SrvFiles["srv/SetPose.srv"]
        PyFiles["src/quad_controller_rl/"]
    end
    
    subgraph "Build Process"
        ParseCMake["Parse CMakeLists.txt"]
        ResolveDeps["Resolve Dependencies"]
        GenServices["Generate Services"]
        SetupPython["Setup Python Package"]
        Compile["Compile & Link"]
    end
    
    subgraph "Output Artifacts"
        BuildArtifacts["build/<br/>Compilation Objects"]
        DevelSpace["devel/<br/>Development Environment"]
        InstallSpace["install/<br/>Installation Files"]
        ServiceCode["Generated Service Code"]
    end
    
    CMake --> ParseCMake
    PackageXML --> ResolveDeps
    SrvFiles --> GenServices
    SetupPy --> SetupPython
    PyFiles --> SetupPython
    
    ParseCMake --> ResolveDeps
    ResolveDeps --> GenServices
    GenServices --> SetupPython
    SetupPython --> Compile
    
    Compile --> BuildArtifacts
    Compile --> DevelSpace
    Compile --> InstallSpace
    GenServices --> ServiceCode
```

Sources: [quad_controller_rl/CMakeLists.txt:1-106](), [quad_controller_rl/package.xml:1-26]()

## Package Dependencies

The build system manages a specific set of ROS dependencies required for quadcopter control.

### Dependency Graph

```mermaid
graph TB
    subgraph "Core ROS Dependencies"
        Catkin["catkin<br/>Build System"]
        Rospy["rospy<br/>Python ROS Client"]
    end
    
    subgraph "Message Dependencies"
        StdMsgs["std_msgs<br/>Standard Message Types"]
        GeomMsgs["geometry_msgs<br/>Pose, Wrench, Twist"]
        StdSrvs["std_srvs<br/>Standard Services"]
    end
    
    subgraph "Generation Dependencies"
        MsgGen["message_generation<br/>Build Time"]
        MsgRuntime["message_runtime<br/>Runtime"]
    end
    
    subgraph "quad_controller_rl Package"
        QuadPkg["quad_controller_rl<br/>Main Package"]
        SetPoseSrv["SetPose Service<br/>Custom Service"]
        PythonPkg["Python Package<br/>Agent & Task Code"]
    end
    
    Catkin --> QuadPkg
    Rospy --> QuadPkg
    StdMsgs --> QuadPkg
    GeomMsgs --> QuadPkg
    StdSrvs --> QuadPkg
    MsgGen --> SetPoseSrv
    MsgRuntime --> SetPoseSrv
    
    QuadPkg --> SetPoseSrv
    QuadPkg --> PythonPkg
```

Sources: [quad_controller_rl/package.xml:13-25](), [quad_controller_rl/CMakeLists.txt:16-21]()

## Installation and Deployment

The build system provides flexible installation options through catkin's standard mechanisms.

### Installation Targets

| Target | Description | Files |
|--------|-------------|-------|
| Development | In-place development | `devel/` workspace |
| System Install | System-wide installation | `install/` directory |
| Custom Install | User-specified location | `CMAKE_INSTALL_PREFIX` |

The build system is designed to work within the broader ROS ecosystem, with installation targets that integrate seamlessly with standard ROS workspace management.

Sources: [quad_controller_rl/CMakeLists.txt:94-99]()

---

# Page: Project Management

# Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/manual.yml](.github/workflows/manual.yml)
- [CODEOWNERS](CODEOWNERS)

</details>



## Purpose and Scope

This document covers the project management infrastructure for the RL-Quadcopter repository, including automated workflows, code ownership policies, and maintenance procedures. The system implements automated JIRA ticket creation for pull requests and enforces code review requirements through GitHub's CODEOWNERS mechanism.

For information about the build system and package management, see [Build System](#6). For development workflows and iteration cycles, see [Development Workflow](#5).

## Code Ownership Structure

The repository implements a centralized code ownership model where all files are owned by the Udacity content team. This ensures consistent review processes and maintains quality standards across the entire codebase.

### Ownership Configuration

The ownership structure is defined in a single configuration file that applies universal ownership rules:

```mermaid
graph TB
    subgraph "Repository Structure"
        Root["* (All Files)"]
        Agents["agents/"]
        Tasks["tasks/"]
        Config["CMakeLists.txt"]
        Launch["launch/"]
        Workflows[".github/workflows/"]
    end
    
    subgraph "Code Ownership"
        Team["@udacity/active-public-content"]
        ReviewProcess["Automated Review Assignment"]
        Approvals["Required Approvals"]
    end
    
    subgraph "Review Enforcement"
        PR["Pull Request"]
        Assignment["Team Assignment"]
        Review["Code Review"]
        Merge["Merge Protection"]
    end
    
    Root --> Team
    Agents --> Team
    Tasks --> Team
    Config --> Team
    Launch --> Team
    Workflows --> Team
    
    Team --> ReviewProcess
    ReviewProcess --> Assignment
    Assignment --> Review
    Review --> Approvals
    Approvals --> Merge
    
    PR --> Assignment
```

The ownership configuration ensures that any changes to the repository require review from the designated team members before being merged.

**Sources:** [CODEOWNERS:1]()

## GitHub Actions Workflow

The repository implements an automated project management workflow that integrates GitHub pull requests with JIRA issue tracking. This workflow ensures that all pull requests are tracked in the project management system.

### Workflow Architecture

```mermaid
graph TD
    subgraph "GitHub Events"
        PR_Events["Pull Request Events"]
        PR_Assigned["assigned"]
        PR_Opened["opened"]
        PR_Reopened["reopened"]
        Manual_Trigger["workflow_dispatch"]
    end
    
    subgraph "Workflow Execution"
        Ubuntu["ubuntu-latest runner"]
        Checkout["actions/checkout@master"]
        Login["atlassian/gajira-login@master"]
        Create["atlassian/gajira-create@master"]
    end
    
    subgraph "JIRA Integration"
        Auth["JIRA Authentication"]
        Project["CONUPDATE Project"]
        TaskType["Task Issue Type"]
        Components["nd101 - Deep Learning ND"]
    end
    
    subgraph "Ticket Creation"
        Summary["PR Summary Generation"]
        Description["PR Description Mapping"]
        Fields["Custom Field Population"]
        Labels["GitHub Labels"]
    end
    
    PR_Events --> PR_Assigned
    PR_Events --> PR_Opened
    PR_Events --> PR_Reopened
    Manual_Trigger --> Ubuntu
    
    PR_Assigned --> Ubuntu
    PR_Opened --> Ubuntu
    PR_Reopened --> Ubuntu
    
    Ubuntu --> Checkout
    Checkout --> Login
    Login --> Auth
    Auth --> Create
    
    Create --> Project
    Create --> TaskType
    Create --> Components
    Create --> Summary
    Create --> Description
    Create --> Fields
    Create --> Labels
```

### Workflow Configuration

The workflow is configured to trigger on specific pull request events and can also be manually executed. The key configuration parameters include:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `project` | `CONUPDATE` | Target JIRA project for ticket creation |
| `issuetype` | `Task` | Type of JIRA issue to create |
| `priority` | `4` | Priority level for created tickets |
| `components` | `nd101 - Deep Learning ND` | Component classification |
| `labels` | `github` | Identification labels for tickets |

### Authentication and Security

The workflow uses GitHub secrets for secure authentication with JIRA:

- `JIRA_BASE_URL`: Base URL for the JIRA instance
- `JIRA_USER_EMAIL`: Email address for JIRA authentication
- `JIRA_API_TOKEN`: API token for secure access

### Ticket Content Generation

The workflow automatically generates structured ticket content based on pull request information:

```mermaid
graph LR
    subgraph "GitHub PR Data"
        PR_Number["github.event.number"]
        PR_Title["github.event.pull_request.title"]
        PR_Description["github.event.pull_request.description"]
        Repo_Name["github.repository"]
    end
    
    subgraph "JIRA Ticket Fields"
        Summary["Ticket Summary"]
        Description["Ticket Description"]
        Custom_Fields["Custom Fields"]
    end
    
    subgraph "Generated Content"
        Structured_Summary["GitHub PR - nd101 v5 Deep Learning | Repo: {repo} | PR# {number}"]
        Structured_Description["Repo link + PR details + Resolution instructions"]
        Classroom_Link["customfield_16449: Udacity Classroom Link"]
        Resolution_Field["customfield_16450: Resolve the PR"]
    end
    
    PR_Number --> Summary
    PR_Title --> Summary
    Repo_Name --> Summary
    Summary --> Structured_Summary
    
    PR_Number --> Description
    PR_Title --> Description
    PR_Description --> Description
    Repo_Name --> Description
    Description --> Structured_Description
    
    Custom_Fields --> Classroom_Link
    Custom_Fields --> Resolution_Field
```

**Sources:** [.github/workflows/manual.yml:1-47]()

## Project Maintenance Procedures

The project management system is designed to automate routine maintenance tasks while ensuring proper oversight and tracking.

### Pull Request Lifecycle

The automated workflow integrates with the standard GitHub pull request lifecycle:

1. **Creation**: When a pull request is opened, assigned, or reopened
2. **Ticket Generation**: Automatic JIRA ticket creation with structured content
3. **Review Assignment**: Code owners are automatically assigned for review
4. **Tracking**: JIRA ticket provides external tracking and management
5. **Resolution**: Ticket resolution linked to pull request completion

### Maintenance Responsibilities

| Role | Responsibility | Implementation |
|------|---------------|----------------|
| Code Owners | Review all changes | CODEOWNERS file enforcement |
| Workflow System | Create tracking tickets | GitHub Actions automation |
| Project Managers | Monitor JIRA tickets | CONUPDATE project dashboard |
| Contributors | Follow PR process | Standard GitHub workflow |

### Quality Assurance

The system implements several quality assurance measures:

- **Universal Code Review**: All files require review from `@udacity/active-public-content`
- **Automated Tracking**: Every pull request generates a corresponding JIRA ticket
- **Structured Documentation**: Tickets include comprehensive PR information
- **Priority Management**: Tickets are assigned appropriate priority levels
- **Component Classification**: Issues are categorized within the Deep Learning nanodegree component

**Sources:** [CODEOWNERS:1](), [.github/workflows/manual.yml:34-43]()

---

# Page: Code Ownership

# Code Ownership

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODEOWNERS](CODEOWNERS)

</details>



## Purpose and Scope

This document explains the code ownership structure and review processes for the RL-Quadcopter repository. It covers the `CODEOWNERS` file configuration, automated review assignment, and team responsibilities for maintaining code quality and consistency.

For information about automated workflows and JIRA integration, see [GitHub Actions](#7.2). For general project management procedures, see [Project Management](#7).

## Code Ownership Overview

The RL-Quadcopter repository uses GitHub's `CODEOWNERS` feature to automatically assign reviewers and ensure proper oversight of code changes. The system is designed to streamline the review process while maintaining quality standards for this educational reinforcement learning project.

The ownership structure is intentionally simple, reflecting the repository's role as a public educational resource managed by Udacity's content team.

## CODEOWNERS File Structure

The repository contains a single `CODEOWNERS` file at the root level that defines ownership patterns for all files in the repository.

### Global Ownership Pattern

```mermaid
graph TB
    subgraph "Repository Structure"
        Root["/"]
        AllFiles["* (All Files)"]
        Agents["agents/"]
        Tasks["tasks/"]
        ROS["rl_controller/"]
        Notebooks["*.ipynb"]
    end
    
    subgraph "GitHub Teams"
        Team["@udacity/active-public-content"]
        Members["Team Members"]
    end
    
    subgraph "GitHub Features"
        PR["Pull Request"]
        AutoReview["Automatic Review Assignment"]
        Protection["Branch Protection"]
    end
    
    Root --> AllFiles
    AllFiles --> Agents
    AllFiles --> Tasks
    AllFiles --> ROS
    AllFiles --> Notebooks
    
    AllFiles --> Team
    Team --> Members
    
    PR --> AutoReview
    AutoReview --> Team
    Team --> Protection
```

Sources: [CODEOWNERS:1-1]()

The ownership configuration uses a wildcard pattern that assigns all repository files to a single team:

| Pattern | Team | Scope |
|---------|------|-------|
| `*` | `@udacity/active-public-content` | All files and directories |

This universal ownership pattern ensures that any changes to the repository, regardless of the specific component being modified, will be reviewed by the designated Udacity team responsible for active public educational content.

## Review Process Workflow

The code ownership system integrates with GitHub's pull request workflow to automate reviewer assignment and enforce review requirements.

### Pull Request Review Flow

```mermaid
flowchart TD
    subgraph "Developer Actions"
        Fork["Fork Repository"]
        Branch["Create Feature Branch"]
        Commit["Make Changes"]
        Push["Push to Fork"]
        CreatePR["Create Pull Request"]
    end
    
    subgraph "CODEOWNERS Processing"
        ParseFile["Parse CODEOWNERS"]
        MatchPattern["Match File Patterns"]
        AssignReviewer["Assign @udacity/active-public-content"]
    end
    
    subgraph "Review Process"
        Notification["Notify Team Members"]
        Review["Team Member Reviews"]
        Approval["Approval Required"]
        Merge["Merge to Main"]
    end
    
    subgraph "Protection Rules"
        BranchProtection["Branch Protection Rules"]
        RequireReview["Require Review from CODEOWNERS"]
        BlockMerge["Block Merge Without Approval"]
    end
    
    Fork --> Branch
    Branch --> Commit
    Commit --> Push
    Push --> CreatePR
    
    CreatePR --> ParseFile
    ParseFile --> MatchPattern
    MatchPattern --> AssignReviewer
    
    AssignReviewer --> Notification
    Notification --> Review
    Review --> Approval
    Approval --> Merge
    
    BranchProtection --> RequireReview
    RequireReview --> BlockMerge
    BlockMerge --> Approval
```

Sources: [CODEOWNERS:1-1]()

### Review Assignment Logic

When a pull request is created, GitHub automatically:

1. **Parses the CODEOWNERS file** to identify ownership patterns
2. **Matches changed files** against the wildcard pattern `*`
3. **Assigns reviewers** from the `@udacity/active-public-content` team
4. **Sends notifications** to team members eligible for review
5. **Enforces review requirements** based on branch protection rules

## Team Responsibilities

The `@udacity/active-public-content` team has comprehensive ownership responsibilities across all repository components.

### Ownership Scope

```mermaid
graph TB
    subgraph "Code Components"
        RLFramework["RL Framework<br/>BaseTask, BaseAgent"]
        TaskImpl["Task Implementations<br/>Takeoff, Hover, Landing"]
        AgentImpl["Agent Implementations<br/>RandomPolicySearch, DDPG"]
        ROSIntegration["ROS Integration<br/>rl_controller_node"]
    end
    
    subgraph "Documentation"
        Jupyter["Jupyter Notebooks<br/>RL-Quadcopter.ipynb"]
        README["README.md"]
        Setup["Setup Instructions"]
        Comments["Code Comments"]
    end
    
    subgraph "Configuration"
        Build["Build System<br/>CMakeLists.txt"]
        Launch["Launch Files<br/>rl_controller.launch"]
        Requirements["requirements.txt"]
        Settings["ros_settings.txt"]
    end
    
    subgraph "Project Management"
        CODEOWNERS["CODEOWNERS"]
        Actions["GitHub Actions<br/>.github/workflows/"]
        Gitignore[".gitignore"]
    end
    
    subgraph "Team Ownership"
        Team["@udacity/active-public-content"]
        ReviewAll["Review All Changes"]
        QualityControl["Quality Control"]
        Educational["Educational Standards"]
    end
    
    RLFramework --> Team
    TaskImpl --> Team
    AgentImpl --> Team
    ROSIntegration --> Team
    
    Jupyter --> Team
    README --> Team
    Setup --> Team
    Comments --> Team
    
    Build --> Team
    Launch --> Team
    Requirements --> Team
    Settings --> Team
    
    CODEOWNERS --> Team
    Actions --> Team
    Gitignore --> Team
    
    Team --> ReviewAll
    Team --> QualityControl
    Team --> Educational
```

Sources: [CODEOWNERS:1-1]()

### Review Responsibilities

The team is responsible for reviewing changes across all repository areas:

| Component | Review Focus |
|-----------|-------------|
| **RL Framework** | Algorithm correctness, interface consistency, educational value |
| **ROS Integration** | System compatibility, message protocols, launch configuration |
| **Documentation** | Clarity, accuracy, pedagogical effectiveness |
| **Build System** | Compilation integrity, dependency management |
| **Project Files** | Repository maintenance, workflow configuration |

## Integration with GitHub Workflows

The code ownership system integrates with other repository automation features to create a comprehensive project management workflow.

### Workflow Integration Points

The `CODEOWNERS` file works in conjunction with:

- **Branch Protection Rules**: Enforce review requirements before merging
- **GitHub Actions**: Automated workflows for project management tasks
- **Pull Request Templates**: Standardized change descriptions
- **Issue Templates**: Consistent problem reporting

This integration ensures that all code changes undergo proper review while maintaining the educational quality standards expected for this public learning resource.

Sources: [CODEOWNERS:1-1]()

---

# Page: GitHub Actions

# GitHub Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/manual.yml](.github/workflows/manual.yml)

</details>



This document covers the automated GitHub Actions workflow system used in the RL-Quadcopter repository for integrating with JIRA project management. The workflow automatically creates JIRA tickets when pull requests are submitted, streamlining the code review and project tracking process.

For information about code ownership and review processes, see [Code Ownership](#7.1).

## Workflow Overview

The RL-Quadcopter repository uses a single GitHub Actions workflow called "Manual Workflow" that bridges GitHub pull request activity with JIRA ticket creation. This automation ensures that all code changes are properly tracked in the project management system.

**GitHub Actions Workflow Structure**

```mermaid
flowchart TD
    subgraph "GitHub Events"
        PR_Events["pull_request_target"]
        Manual_Trigger["workflow_dispatch"]
        
        subgraph "PR Event Types"
            Assigned["assigned"]
            Opened["opened"]
            Reopened["reopened"]
        end
    end
    
    subgraph "Workflow Job"
        Job["test-transition-issue"]
        
        subgraph "Job Steps"
            Checkout["actions/checkout@master"]
            Login["atlassian/gajira-login@master"] 
            Create["atlassian/gajira-create@master"]
            Log["echo created issue"]
        end
    end
    
    subgraph "JIRA Integration"
        Project["CONUPDATE"]
        IssueType["Task"]
        Component["nd101 - Deep Learning ND"]
        Priority["4"]
    end
    
    PR_Events --> Job
    Manual_Trigger --> Job
    Assigned --> Job
    Opened --> Job
    Reopened --> Job
    
    Job --> Checkout
    Checkout --> Login
    Login --> Create
    Create --> Log
    
    Create --> Project
    Create --> IssueType
    Create --> Component
    Create --> Priority
```

Sources: [.github/workflows/manual.yml:1-47]()

## Workflow Triggers

The workflow is configured to run under two distinct trigger conditions:

| Trigger Type | Event | Description |
|--------------|--------|-------------|
| `pull_request_target` | `assigned`, `opened`, `reopened` | Automatically triggered when PRs are created, reopened, or assigned |
| `workflow_dispatch` | Manual execution | Allows manual triggering from the GitHub Actions tab |

The workflow specifically targets the master branch and uses `pull_request_target` instead of `pull_request` to ensure proper permissions for accessing repository secrets.

Sources: [.github/workflows/manual.yml:6-12]()

## JIRA Integration Configuration

The workflow integrates with JIRA using the Atlassian GitHub Actions suite. The integration requires three repository secrets for authentication:

| Secret | Purpose |
|--------|---------|
| `JIRA_BASE_URL` | Base URL of the JIRA instance |
| `JIRA_USER_EMAIL` | Email address for JIRA authentication |
| `JIRA_API_TOKEN` | API token for JIRA access |

**JIRA Ticket Creation Flow**

```mermaid
sequenceDiagram
    participant GitHub as "GitHub PR Event"
    participant Workflow as "manual.yml"
    participant JIRA as "JIRA CONUPDATE Project"
    
    GitHub->>Workflow: "pull_request_target event"
    Workflow->>Workflow: "actions/checkout@master"
    Workflow->>JIRA: "atlassian/gajira-login@master"
    Note over JIRA: "Authenticate with secrets"
    JIRA-->>Workflow: "Authentication successful"
    Workflow->>JIRA: "atlassian/gajira-create@master"
    Note over JIRA: "Create Task in CONUPDATE"
    JIRA-->>Workflow: "Issue created with ID"
    Workflow->>GitHub: "Log issue ID to console"
```

Sources: [.github/workflows/manual.yml:23-46]()

## JIRA Ticket Structure

Each automatically created JIRA ticket follows a standardized format with specific fields populated from the GitHub pull request data:

### Basic Ticket Fields

| Field | Value | Source |
|-------|-------|--------|
| `project` | `CONUPDATE` | Static configuration |
| `issuetype` | `Task` | Static configuration |
| `summary` | `Github PR - nd101 v5 Deep Learning \| Repo: {repo} \| PR# {number}` | Dynamic from PR event |
| `description` | Multi-line with repo link, PR number, title, and description | Dynamic from PR event |

### Custom Fields

The workflow populates several custom JIRA fields using the `fields` parameter:

```json
{
  "components": [{"name":"nd101 - Deep Learning ND"}],
  "customfield_16449":"https://classroom.udacity.com/nanodegrees/nd101/dashboard/overview",
  "customfield_16450":"Resolve the PR",
  "labels": ["github"],
  "priority":{"id": "4"}
}
```

| Custom Field | Value | Purpose |
|--------------|-------|---------|
| `components` | `nd101 - Deep Learning ND` | Associates with Deep Learning Nanodegree |
| `customfield_16449` | Classroom URL | Links to Udacity classroom |
| `customfield_16450` | `Resolve the PR` | Standardized task description |
| `labels` | `github` | Identifies automation source |
| `priority` | `4` | Sets ticket priority level |

Sources: [.github/workflows/manual.yml:32-43]()

## Workflow Execution Steps

The workflow executes through a series of steps within the `test-transition-issue` job:

### Step 1: Code Checkout
Uses `actions/checkout@master` to access the repository content for the workflow execution context.

### Step 2: JIRA Authentication  
The `atlassian/gajira-login@master` action authenticates with JIRA using the configured secrets, establishing a session for subsequent API calls.

### Step 3: Ticket Creation
The `atlassian/gajira-create@master` action creates the JIRA ticket with the specified project, issue type, summary, description, and custom fields.

### Step 4: Confirmation Logging
The workflow logs the created issue ID to the GitHub Actions console for verification and debugging purposes.

**Workflow Step Dependencies**

```mermaid
flowchart LR
    subgraph "ubuntu-latest Runner"
        Step1["Checkout<br/>actions/checkout@master"]
        Step2["Login<br/>atlassian/gajira-login@master"]
        Step3["Create<br/>atlassian/gajira-create@master"]
        Step4["Log<br/>echo created issue"]
    end
    
    subgraph "Environment Variables"
        JIRA_BASE_URL["JIRA_BASE_URL"]
        JIRA_USER_EMAIL["JIRA_USER_EMAIL"] 
        JIRA_API_TOKEN["JIRA_API_TOKEN"]
    end
    
    subgraph "Output Variables"
        IssueID["steps.create.outputs.issue"]
    end
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    
    JIRA_BASE_URL --> Step2
    JIRA_USER_EMAIL --> Step2
    JIRA_API_TOKEN --> Step2
    
    Step3 --> IssueID
    IssueID --> Step4
```

Sources: [.github/workflows/manual.yml:18-46]()

## Usage and Maintenance

The GitHub Actions workflow operates automatically without manual intervention for standard pull request workflows. However, repository maintainers can manually trigger the workflow through the GitHub Actions interface when needed.

The workflow is designed specifically for the Udacity Deep Learning Nanodegree program context, as evidenced by the hardcoded project references and custom field values. Any modifications to the JIRA project structure or Udacity classroom URLs would require updates to the workflow configuration.

Sources: [.github/workflows/manual.yml:1-47]()

---

# Page: File Management

# File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quad_controller_rl/out/.gitignore](quad_controller_rl/out/.gitignore)
- [quad_controller_rl/sim/.gitignore](quad_controller_rl/sim/.gitignore)

</details>



## Purpose and Scope

This document covers the file management system within the RL-Quadcopter repository, including output directories, temporary files, version control exclusions, and build artifacts. The system manages files across multiple environments including the host machine, virtual machine, and simulation environment.

For information about build system configuration, see [Build System](#6). For development workflow and iteration cycles, see [Development Workflow](#5).

## Output Directory Structure

The system maintains organized output directories for different types of generated content during training and simulation runs.

### Main Output Directory

The primary output directory `quad_controller_rl/out/` serves as the central location for all generated files during RL training episodes. This directory is configured to exclude all content from version control while preserving the directory structure.

```mermaid
graph TD
    subgraph "quad_controller_rl"
        OutDir["out/"]
        SimDir["sim/"]
        SrcDir["src/"]
        
        subgraph "Output Management"
            GitIgnoreOut[".gitignore"]
            EpisodeLogs["Episode Logs"]
            ResultsCSV["Results CSV Files"]
            PlotFiles["Plot Output Files"]
        end
        
        subgraph "Simulation Assets"
            GitIgnoreSim[".gitignore"]
            SimReadme["README"]
            SimAssets["Downloaded Assets"]
        end
    end
    
    OutDir --> GitIgnoreOut
    OutDir --> EpisodeLogs
    OutDir --> ResultsCSV
    OutDir --> PlotFiles
    
    SimDir --> GitIgnoreSim
    SimDir --> SimReadme
    SimDir --> SimAssets
```

**Sources:** [quad_controller_rl/out/.gitignore:1-4](), [quad_controller_rl/sim/.gitignore:1-4]()

### Simulation Directory Management

The `quad_controller_rl/sim/` directory handles simulation-related files and assets. This directory maintains a similar exclusion pattern, preserving only essential documentation while excluding downloaded or generated simulation assets.

## Version Control Exclusions

The system implements a comprehensive `.gitignore` strategy to prevent temporary files and generated content from being committed to version control.

### Output Directory Exclusions

The output directory uses a blanket exclusion pattern that prevents all generated files from being tracked:

| Pattern | Purpose | Files Affected |
|---------|---------|----------------|
| `*` | Exclude all files | All generated content |
| `!.gitignore` | Preserve gitignore file | Version control configuration |

### Simulation Directory Exclusions  

The simulation directory uses selective exclusion to maintain essential documentation:

| Pattern | Purpose | Files Affected |
|---------|---------|----------------|
| `*` | Exclude all files | Downloaded simulation assets |
| `!.gitignore` | Preserve gitignore file | Version control configuration |
| `!README` | Preserve documentation | Setup instructions |

**Sources:** [quad_controller_rl/out/.gitignore:1-4](), [quad_controller_rl/sim/.gitignore:1-4]()

## File Management Workflow

The file management system follows a structured approach for handling different types of files throughout the development and execution lifecycle.

```mermaid
flowchart TD
    subgraph "File Generation"
        TrainingRun["Training Episode"]
        OutputFiles["Generated Files"]
        LogFiles["Log Files"]
        ResultFiles["Result Files"]
    end
    
    subgraph "File Storage"
        OutDirectory["quad_controller_rl/out/"]
        SimDirectory["quad_controller_rl/sim/"]
        TempFiles["Temporary Files"]
    end
    
    subgraph "Version Control"
        GitIgnoreOut["out/.gitignore"]
        GitIgnoreSim["sim/.gitignore"]
        ExcludedFiles["Excluded from Git"]
        TrackedFiles["Tracked Files"]
    end
    
    subgraph "Cleanup Operations"
        ManualCleanup["Manual Cleanup"]
        AutoCleanup["Automatic Cleanup"]
        SystemRestart["System Restart"]
    end
    
    TrainingRun --> OutputFiles
    TrainingRun --> LogFiles
    TrainingRun --> ResultFiles
    
    OutputFiles --> OutDirectory
    LogFiles --> OutDirectory
    ResultFiles --> OutDirectory
    
    OutDirectory --> GitIgnoreOut
    SimDirectory --> GitIgnoreSim
    
    GitIgnoreOut --> ExcludedFiles
    GitIgnoreSim --> ExcludedFiles
    
    ExcludedFiles --> ManualCleanup
    TempFiles --> AutoCleanup
    SystemRestart --> AutoCleanup
```

**Sources:** [quad_controller_rl/out/.gitignore:1-4](), [quad_controller_rl/sim/.gitignore:1-4]()

## Generated File Types

The system produces various types of files during operation that require different management approaches:

### Training Output Files
- Episode logs and metrics
- CSV files containing training statistics
- Checkpoint files for model states
- Plot files for visualization

### Simulation Assets
- Downloaded DroneSim components
- Configuration files for simulation parameters
- Temporary communication files
- Cache files for performance optimization

### Build Artifacts
- Compiled ROS packages
- Generated message files
- CMake build directories
- Python bytecode files

**Sources:** [quad_controller_rl/out/.gitignore:1-4](), [quad_controller_rl/sim/.gitignore:1-4]()

## Directory Management Best Practices

### Output Directory Maintenance
1. **Regular Cleanup**: Periodically remove old training runs to prevent disk space accumulation
2. **Organized Structure**: Maintain consistent naming conventions for episode outputs
3. **Backup Strategy**: Archive important results before cleanup operations

### Simulation Directory Maintenance
1. **Asset Management**: Keep simulation assets separate from source code
2. **Documentation Preservation**: Maintain README files for setup instructions
3. **Version Isolation**: Separate different simulation versions in subdirectories

### Version Control Strategy
1. **Selective Tracking**: Only track essential configuration files
2. **Exclusion Patterns**: Use comprehensive `.gitignore` patterns for generated content
3. **Documentation**: Maintain clear documentation of excluded file types

**Sources:** [quad_controller_rl/out/.gitignore:1-4](), [quad_controller_rl/sim/.gitignore:1-4]()