<!-- source: DeepWiki mcp.deepwiki.com · repo udacity/RL-Quadcopter · page 2 Getting Started · fetched 2026-12-07 -->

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

