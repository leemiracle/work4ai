# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [gymfc/__init__.py](gymfc/__init__.py)
- [gymfc/envs/__init__.py](gymfc/envs/__init__.py)

</details>



This document provides an overview of GymFC, a reinforcement learning framework for flight control tuning with a focus on attitude control. It covers the core concepts, system architecture, and key components that enable researchers and developers to synthesize and tune flight controllers for unmanned aerial vehicles (UAVs).

For detailed installation instructions, see [Installation](#2.1). For specific environment implementations, see [Environments](#5). For training neural flight controllers, see [Training and Examples](#6).

## What is GymFC

GymFC is a modular framework for tuning flight control systems using reinforcement learning techniques. Originally developed to synthesize neuro-flight attitude controllers that exceed traditional PID controller performance, it has evolved to support both neural network-based and traditional controller tuning approaches.

The framework serves as the primary development method for controllers used in Neuroflight, the world's first neural network-supported flight control firmware. GymFC enables researchers to train controllers in simulation and deploy them to real quadcopters.

**Sources:** [README.md:5-16]()

## Core Concepts

### Digital Twin Architecture

GymFC employs a digital twin approach where aircraft models are developed independently from the training framework. This separation allows for:

- Independent versioning of aircraft models and training code
- Reusable aircraft configurations across different research projects  
- Aircraft-agnostic framework supporting any number of actuators and sensors

Digital twins are defined using Gazebo's SDF (Simulation Description Format) files and must follow a specific directory structure with configuration plugins.

### Modular Component Design

The framework consists of four primary user-provided modules:

| Module | Purpose | Examples |
|--------|---------|----------|
| Flight Controller | Control logic implementation | Neural networks, PID controllers |
| Flight Control Tuner | Training/optimization algorithm | OpenAI Baselines, GAs, PSO |
| Environment Interface | RL environment definition | Custom reward functions, observation spaces |
| Digital Twin | Aircraft model and physics | NF1 quadcopter, Solo quadcopter |

**Sources:** [README.md:243-250](), [README.md:64-66]()

## System Architecture

The following diagram shows the high-level architecture and data flow between GymFC's core components:

### GymFC System Architecture

```mermaid
graph TB
    subgraph "Training Layer"
        Agent["RL Agent<br/>(PPO, Baselines)"]
        Tuner["Controller Tuner"]
    end
    
    subgraph "Environment Layer"
        FlightControlEnv["FlightControlEnv<br/>(fc_env.py)"]
        CustomEnv["Custom Environments<br/>(inherit FlightControlEnv)"]
        GymEnv["gym.Env<br/>(OpenAI Gym Interface)"]
    end
    
    subgraph "Communication Layer"
        UDP["UDP Sockets"]
        MotorCommand["MotorCommand.proto"]
        StateData["Imu.proto<br/>EscSensor.proto"]
    end
    
    subgraph "Simulation Layer"
        GazeboWorld["Gazebo World<br/>(attitude.world)"]
        FlightPlugin["FlightControllerPlugin"]
        ConfigPlugin["AircraftConfigPlugin"]
        DigitalTwin["Aircraft Model<br/>(model.sdf)"]
    end
    
    Agent --> FlightControlEnv
    Tuner --> CustomEnv
    FlightControlEnv --> GymEnv
    CustomEnv --> UDP
    
    UDP --> MotorCommand
    UDP --> StateData
    MotorCommand --> FlightPlugin
    StateData --> FlightPlugin
    
    FlightPlugin --> GazeboWorld
    ConfigPlugin --> GazeboWorld
    DigitalTwin --> GazeboWorld
```

This architecture enables the separation of concerns between RL algorithms, environment definitions, communication protocols, and physics simulation.

**Sources:** [README.md:40](), [README.md:198-213](), [README.md:321-333]()

### Communication and Data Flow

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "FlightControlEnv"
    participant UDP as "UDP Communication"
    participant Plugin as "FlightControllerPlugin" 
    participant Gazebo as "Gazebo Simulator"
    participant Twin as "Digital Twin Model"
    
    Agent->>Env: "action (motor commands)"
    Env->>UDP: "MotorCommand.proto message"
    UDP->>Plugin: "motor control signals"
    
    Plugin->>Gazebo: "publish motor commands"
    Gazebo->>Twin: "apply forces/torques"
    Twin->>Gazebo: "update sensor states"
    
    Gazebo->>Plugin: "sensor callbacks (IMU, ESC)"
    Plugin->>UDP: "State messages"
    UDP->>Env: "Imu.proto, EscSensor.proto"
    Env->>Agent: "observation, reward, done, info"
```

This sequence shows the complete training loop where motor commands flow from the RL agent to the simulation, while sensor data and rewards flow back to enable learning.

**Sources:** [README.md:316-333]()

## Key Components

### FlightControlEnv Base Class

The `FlightControlEnv` class provides the core interface between RL algorithms and the Gazebo simulation. It handles:

- UDP communication with Gazebo plugins
- Simulation stepping and reset functionality  
- Abstract methods for reward computation and observation processing

```python
class MyEnv(FlightControlEnv):
    def __init__(self, aircraft_config, config=None, verbose=False):
        super().__init__(aircraft_config, config_filepath=config, verbose=verbose)
```

**Sources:** [README.md:198-202]()

### Digital Twin Models

Digital twins must follow the Gazebo directory structure and include the `libAircraftConfigPlugin.so` plugin:

```
model_name/
  model.config
  model.sdf
  plugins/
    build/
```

The SDF file declares aircraft configuration including motor count, center of thrust, and sensor specifications.

**Sources:** [README.md:217-232](), [README.md:277-313]()

### Protobuf Communication API

GymFC uses Google Protobuf for structured communication between components:

- **Motor Commands**: `/aircraft/command/motor` topic using `MotorCommand.proto`
- **IMU Data**: `/aircraft/sensor/imu` topic using `Imu.proto`  
- **ESC Data**: `/aircraft/sensor/esc` topic using `EscSensor.proto`

**Sources:** [README.md:316-333]()

### Supported Features

| Feature | Description |
|---------|-------------|
| Sensor Support | IMU, ESC, and battery sensors |
| Aircraft Types | Any aircraft with configurable actuators/sensors |
| Gazebo Versions | Dynamic plugin building for Gazebo 8, 9, and 11 |
| Physics Engine | DART v6.7.0 for accurate flight dynamics |
| Deployment | Integration with Neuroflight firmware for real flights |

**Sources:** [README.md:61-71]()

## Framework Usage

GymFC supports multiple use cases:

1. **Neural Controller Synthesis**: Train neural networks to replace traditional PID controllers
2. **Traditional Controller Tuning**: Optimize PID gains using genetic algorithms or particle swarm optimization
3. **Research Platform**: Develop and test new flight control algorithms in simulation
4. **Real-World Deployment**: Deploy trained controllers to actual quadcopters via Neuroflight

For implementation details of these use cases, see [Training and Examples](#6) and [Deployment](#6.3).

**Sources:** [README.md:5-16](), [README.md:243-269]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docker/demo/Dockerfile](docker/demo/Dockerfile)
- [examples/setup.py](examples/setup.py)
- [gymfc/gymfc.ini](gymfc/gymfc.ini)
- [install_dependencies.sh](install_dependencies.sh)

</details>



This page provides a step-by-step guide to installing GymFC and running your first flight control environment. It covers the essential prerequisites, installation process, and initial verification steps needed to begin using the framework.

For detailed information about the core architecture and components, see [Core Architecture](#3). For comprehensive installation instructions including troubleshooting, see [Installation](#2.1). For advanced training examples, see [Training and Examples](#6).

## Prerequisites and System Requirements

GymFC requires Ubuntu 18.04 and has specific dependencies that must be built from source. The framework integrates deeply with the Gazebo simulator and DART physics engine, requiring careful dependency management.

### System Requirements

| Component | Version | Build Method |
|-----------|---------|--------------|
| Ubuntu | 18.04 | - |
| Gazebo | 10.1.0 | From source |
| DART | 6.7.0 | From source |
| Python | 3.6+ | Package manager |

### Why Source Installation is Required

GymFC requires Gazebo to be built with DART physics engine support, which is not available in the standard Ubuntu packages. The framework uses DART's advanced joint constraint system for the training rig ball joint connections.

**Installation Flow Overview**

```mermaid
graph TD
    Start["Start Installation"] --> CheckOS["Check Ubuntu 18.04"]
    CheckOS --> InstallDeps["Install System Dependencies"]
    InstallDeps --> BuildDART["Build DART v6.7.0"]
    BuildDART --> BuildGazebo["Build Gazebo 10.1.0 with DART"]
    BuildGazebo --> ConfigLD["Configure Library Paths"]
    ConfigLD --> InstallGymFC["Install GymFC Python Package"]
    InstallGymFC --> BuildPlugins["Build Gazebo Plugins"]
    BuildPlugins --> VerifyTest["Run Verification Tests"]
    VerifyTest --> Ready["Ready to Use"]
    
    BuildDART --> |"Memory intensive"| Memory["Monitor Memory Usage"]
    BuildGazebo --> |"Very memory intensive"| Memory
```

Sources: [README.md:87-103](), [install_dependencies.sh:1-83]()

## Installation Process

### Automated Installation

The quickest way to install GymFC is using the provided dependency installation script:

```bash
sudo MAKE_FLAGS=-j4 ./install_dependencies.sh
pip3 install .
```

The `MAKE_FLAGS` environment variable controls parallel compilation jobs. Start with `-j1` if you have limited memory (< 8GB), or increase to `-j4` or higher with sufficient RAM.

**Dependency Installation Components**

```mermaid
graph LR
    InstallScript["install_dependencies.sh"] --> RemoveOld["Remove Existing Gazebo/DART"]
    RemoveOld --> DARTDeps["Install DART Dependencies"]
    DARTDeps --> BuildDARTStep["Build DART from Source"]
    BuildDARTStep --> GazeboDeps["Install Gazebo Dependencies"]
    GazeboDeps --> BuildGazeboStep["Build Gazebo from Source"]
    BuildGazeboStep --> ConfigPaths["Configure Library Paths"]
    ConfigPaths --> InstallPython["Install Python Dependencies"]
```

Sources: [install_dependencies.sh:17-83](), [README.md:96-103]()

### Development Installation

For developers planning to modify GymFC code:

```bash
pip3 install -e .
gymfc/envs/assets/gazebo/plugins/build_plugin.sh
```

The `-e` flag installs in development mode, allowing code changes without reinstallation. The plugin build script must be run manually for development installations.

## Core Concepts

### Digital Twin Architecture

GymFC uses a digital twin approach where aircraft models are developed independently from the training framework. Each aircraft model is defined by an SDF (Simulation Description Format) file and associated plugins.

**Digital Twin Directory Structure**

```mermaid
graph TD
    ModelRoot["model_name/"] --> ModelConfig["model.config"]
    ModelRoot --> ModelSDF["model.sdf"]
    ModelRoot --> PluginsDir["plugins/"]
    PluginsDir --> BuildDir["build/"]
    BuildDir --> SOFiles["*.so files"]
    
    ModelSDF --> |"Defines"| Geometry["Aircraft Geometry"]
    ModelSDF --> |"Declares"| Plugins["Plugin Configuration"]
    ModelSDF --> |"Specifies"| Sensors["Sensor Setup"]
```

Sources: [README.md:217-232](), [README.md:275-313]()

### Environment and Communication Flow

The framework uses a layered architecture where Python environments communicate with Gazebo simulation through UDP sockets and Protocol Buffer messages.

**Runtime Communication Architecture**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant FlightControlEnv as "FlightControlEnv"
    participant UDP as "UDP Socket"
    participant Plugin as "FlightControllerPlugin"
    participant Gazebo as "Gazebo Simulation"
    
    User->>FlightControlEnv: "env.step(action)"
    FlightControlEnv->>UDP: "Send ActionPacket"
    UDP->>Plugin: "Motor Commands"
    Plugin->>Gazebo: "Apply Forces"
    Gazebo->>Plugin: "Sensor Callbacks"
    Plugin->>UDP: "Send StatePacket"
    UDP->>FlightControlEnv: "Sensor Data"
    FlightControlEnv->>User: "obs, reward, done, info"
```

Sources: [README.md:195-216](), [README.md:316-329]()

## First Steps

### Creating Your First Environment

The simplest GymFC environment inherits from `FlightControlEnv`:

```python
from gymfc.envs.fc_env import FlightControlEnv

class MyEnv(FlightControlEnv):
    def __init__(self, aircraft_config, config=None, verbose=False):
        super().__init__(aircraft_config, config_filepath=config, verbose=verbose)
```

The `aircraft_config` parameter points to your aircraft model's SDF file. For OpenAI Gym compatibility, also inherit from `gym.Env`.

### Configuration Files

GymFC uses configuration files to specify simulation parameters:

- **gymfc.ini**: Main configuration file specifying Gazebo setup paths and network ports
- **model.sdf**: Aircraft digital twin definition including geometry, sensors, and plugins
- **model.config**: Gazebo model metadata

**Configuration System Overview**

```mermaid
graph TD
    GymFCIni["gymfc.ini"] --> SetupFile["Gazebo Setup Path"]
    GymFCIni --> Ports["Network Port Ranges"]
    GymFCIni --> World["World File Location"]
    
    ModelSDF["model.sdf"] --> AircraftConfig["AircraftConfigPlugin"]
    ModelSDF --> MotorCount["Motor Configuration"]
    ModelSDF --> SensorDef["Sensor Definitions"]
    
    EnvVars["Environment Variables"] --> DigitalTwinPath["GYMFC_DIGITAL_TWIN_SDF"]
    EnvVars --> SITLPort["GYMFC_SITL_PORT"]
```

Sources: [gymfc/gymfc.ini:1-19](), [README.md:277-313]()

## Installation Verification

### Basic Simulation Test

Verify your installation using the provided test script with the NF1 example model:

```bash
python3 tests/test_start_sim.py --verbose examples/gymfc_nf/twins/nf1/model.sdf
```

This test starts a Gazebo simulation with the NF1 quadcopter model. You should see the aircraft model loaded in the Gazebo GUI.

### Expected Output and Warnings

During verification, you may see these expected warnings:

- Plugin loading errors for `libgazebo_motor_model.so` and `libgazebo_imu_plugin.so` (normal until aircraft plugins are built)
- `DARTJoint: SetAnchor is not implemented` (normal DART message)

### Alternative: Docker Installation

For testing or if the source installation fails, use the Docker demo:

```bash
docker build . -t gymfc:demo
xhost +
docker run -ti -e DISPLAY=<hostip>:0 \
  -v <path-to-model>/model.sdf:/gymfc/demo/models/solo/model.sdf \
  gymfc:demo \
  "python3 /gymfc/tests/test_step_sim.py --gymfc-config /gymfc/gymfc.ini --verbose /gymfc/demo/models/solo/model.sdf 1 1 1 1"
```

Sources: [README.md:132-154](), [README.md:156-191](), [docker/demo/Dockerfile:1-105]()

## Next Steps

After successful installation and verification:

1. **Explore Examples**: Review the `examples/` directory for complete environment implementations
2. **Study Digital Twins**: Examine the NF1 model structure in `examples/gymfc_nf/twins/nf1/`
3. **Learn Training**: See [PPO Training](#6.1) for neural network controller synthesis
4. **Custom Aircraft**: Create your own digital twin following the SDF specification guidelines

The framework is now ready for flight control research and development. For detailed usage patterns and advanced features, continue to the architecture documentation and training examples.

Sources: [README.md:335-338](), [examples/setup.py:1-10]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docker/demo/Dockerfile](docker/demo/Dockerfile)
- [examples/setup.py](examples/setup.py)
- [gymfc/gymfc.ini](gymfc/gymfc.ini)
- [install_dependencies.sh](install_dependencies.sh)

</details>



This page provides detailed instructions for installing GymFC and its dependencies. GymFC requires several components including the Gazebo simulator, DART physics engine, and custom Gazebo plugins that enable communication between the reinforcement learning environment and the simulation.

For information about using GymFC after installation, see [Quick Start](#2.2). For details about the plugin build system used during installation, see [Build System](#8.1).

## Installation Overview

GymFC installation involves multiple components that must be built and configured correctly to work together. The framework requires both system-level dependencies and Python packages.

```mermaid
graph TD
    Start["Installation Start"] --> SysReq["System Requirements<br/>Ubuntu 18.04<br/>Python 3<br/>CMake"]
    SysReq --> Deps["Install Dependencies<br/>install_dependencies.sh"]
    Deps --> DART["Build DART v6.7.0<br/>Physics Engine"]
    Deps --> Gazebo["Build Gazebo 10.1.0<br/>Simulator"]
    DART --> Plugins["Build GymFC Plugins<br/>FlightControllerPlugin<br/>AircraftConfigPlugin"]
    Gazebo --> Plugins
    Plugins --> PyPkg["Install Python Package<br/>pip install gymfc"]
    PyPkg --> Config["Configure Environment<br/>gymfc.ini<br/>Environment Variables"]
    Config --> Verify["Verify Installation<br/>Run Tests"]
    Verify --> Complete["Installation Complete"]
```

Sources: [install_dependencies.sh:1-83](), [docker/demo/Dockerfile:1-105]()

## System Requirements

GymFC is developed and tested on Ubuntu 18.04. The installation requires:

| Component | Version | Purpose |
|-----------|---------|---------|
| Ubuntu | 18.04 | Base operating system |
| Python | 3.6+ | Runtime environment |
| CMake | 3.5+ | Build system |
| GCC | 7+ | C++ compiler |
| Git | Any | Source code management |

Sources: [install_dependencies.sh:6-7](), [docker/demo/Dockerfile:1-2]()

## Dependencies Installation

### Automated Installation Script

The fastest way to install all dependencies is using the provided installation script:

```bash
sudo ./install_dependencies.sh
```

This script installs and builds all required components from source. The installation process includes:

```mermaid
graph LR
    Script["install_dependencies.sh"] --> Remove["Remove Existing<br/>libdart* packages"]
    Remove --> DartDeps["Install DART Dependencies<br/>build-essential<br/>cmake<br/>libeigen3-dev<br/>libboost-*"]
    DartDeps --> BuildDart["Build DART v6.7.0<br/>from source"]
    BuildDart --> GazeboDeps["Install Gazebo Dependencies<br/>libboost-all-dev<br/>ignition libraries"]
    GazeboDeps --> BuildGazebo["Build Gazebo 10.1.0<br/>from source"]
    BuildGazebo --> PyDeps["Install Python Dependencies<br/>python3-pip<br/>python3"]
```

Sources: [install_dependencies.sh:17-83]()

### Manual Installation Steps

If you prefer manual installation or need to troubleshoot, follow these steps:

#### 1. DART Physics Engine

The DART physics engine provides realistic flight dynamics simulation:

```bash
# Remove any existing DART packages
sudo apt-get remove -y libdart*

# Install DART dependencies
sudo apt-get update && sudo apt-get install -y \
    build-essential cmake pkg-config git \
    libeigen3-dev libassimp-dev libccd-dev \
    libfcl-dev libboost-regex-dev libboost-system-dev \
    liboctomap-dev

# Build DART from source
git clone https://github.com/dartsim/dart.git /tmp/dart
cd /tmp/dart && git checkout v6.7.0
mkdir build && cd build
cmake ..
make -j4
sudo make install
```

Sources: [install_dependencies.sh:17-43](), [docker/demo/Dockerfile:43-52]()

#### 2. Gazebo Simulator

Gazebo provides the 3D simulation environment:

```bash
# Remove existing Gazebo installations
sudo apt-get remove -y '.*gazebo.*' '.*sdformat.*' '.*ignition-math.*'

# Add Gazebo repository
sudo sh -c 'echo "deb http://packages.osrfoundation.org/gazebo/ubuntu-stable `lsb_release -cs` main" > /etc/apt/sources.list.d/gazebo-stable.list'
wget http://packages.osrfoundation.org/gazebo.key -O - | sudo apt-key add -
sudo apt-get update

# Install Gazebo dependencies
wget https://raw.githubusercontent.com/ignition-tooling/release-tools/master/jenkins-scripts/lib/dependencies_archive.sh -O /tmp/dependencies.sh
source /tmp/dependencies.sh
echo ${GAZEBO_BASE_DEPENDENCIES} | tr -d '\\' | xargs sudo apt-get install -y

# Build Gazebo from source
git clone https://github.com/osrf/gazebo.git /tmp/gazebo
cd /tmp/gazebo && git checkout gazebo10_10.1.0
mkdir build && cd build
cmake ../
make -j4
sudo make install
```

Sources: [install_dependencies.sh:45-77](), [docker/demo/Dockerfile:54-64]()

#### 3. Library Path Configuration

After building from source, update the library path:

```bash
echo '/usr/local/lib' | sudo tee /etc/ld.so.conf.d/gazebo.conf
sudo ldconfig
```

Sources: [install_dependencies.sh:75-77]()

## Plugin Build System

GymFC requires custom Gazebo plugins that handle communication between the RL environment and simulation. These plugins must be built separately after installing Gazebo.

```mermaid
graph TD
    Gazebo["Gazebo Installation"] --> PluginRepo["Clone Plugin Repository<br/>gymfc-aircraft-plugins"]
    PluginRepo --> CMake["CMake Configuration<br/>Find Gazebo libraries<br/>Set up protobuf"]
    CMake --> Build["Build Plugins<br/>FlightControllerPlugin.so<br/>AircraftConfigPlugin.so"]
    Build --> Install["Install to Plugin Directory<br/>/usr/local/lib/gymfc"]
    Install --> EnvVar["Set Environment Variables<br/>LD_LIBRARY_PATH"]
```

The plugin build process involves:

1. **FlightControllerPlugin**: Handles motor commands and sensor data collection
2. **AircraftConfigPlugin**: Manages aircraft-specific configuration
3. **Protocol Buffers**: Message serialization between environment and simulation

Sources: [docker/demo/Dockerfile:91-98]()

## Python Package Installation

Install the GymFC Python package and its dependencies:

```bash
# Install GymFC from source
git clone https://github.com/wil3/gymfc.git
cd gymfc
pip3 install -e .

# Or install from PyPI (if available)
pip3 install gymfc
```

### Required Python Dependencies

The core Python dependencies are automatically installed:

| Package | Purpose |
|---------|---------|
| `gym` | OpenAI Gym interface |
| `numpy` | Numerical computations |
| `protobuf` | Message serialization |
| `psutil` | Process management |

For examples and additional functionality:

```bash
cd examples
pip3 install -e .
```

Sources: [examples/setup.py:9]()

## Configuration

GymFC uses a configuration file to specify simulation parameters and paths:

### gymfc.ini Configuration

The main configuration file is located at [gymfc/gymfc.ini:1-19]():

```ini
[DEFAULT]
SetupFile = /usr/local/share/gazebo/setup.sh
World = attitude.world
Hostname = localhost

# Network port ranges for parallel execution
GazeboNetworkPortRangeBegin = 11345
GazeboNetworkPortRangeEnd = 12345
FCPluginPortRangeBegin = 9005
FCPluginPortRangeEnd = 10005
```

### Environment Variables

Set required environment variables for plugin discovery:

```bash
export GAZEBO_PLUGIN_PATH=/usr/local/lib/gymfc:$GAZEBO_PLUGIN_PATH
export LD_LIBRARY_PATH=/usr/local/lib:$LD_LIBRARY_PATH
```

Sources: [gymfc/gymfc.ini:1-19](), [docker/demo/Dockerfile:80]()

## Docker Installation

For a streamlined installation, use the provided Docker setup:

```bash
git clone https://github.com/wil3/gymfc.git
cd gymfc/docker/demo
docker build -t gymfc-demo .
docker run -it gymfc-demo
```

The Docker installation includes:
- Pre-built Gazebo and DART
- Compiled GymFC plugins  
- Configured environment variables
- Mesa drivers for graphics rendering

```mermaid
graph LR
    DockerFile["Dockerfile"] --> Base["Ubuntu 18.04<br/>Base Image"]
    Base --> Mesa["Install Mesa Drivers<br/>Graphics Support"]
    Mesa --> BuildDeps["Build Dependencies<br/>DART + Gazebo"]
    BuildDeps --> GymFC["Install GymFC<br/>Package + Plugins"]
    GymFC --> EnvSetup["Environment Setup<br/>Library Paths<br/>Display Config"]
```

Sources: [docker/demo/Dockerfile:1-105]()

## Installation Verification

After installation, verify that GymFC is working correctly:

### Test Gazebo Plugin Loading

```bash
# Test if Gazebo can load GymFC plugins
gazebo --verbose /usr/local/share/gazebo/worlds/attitude.world
```

### Run GymFC Tests

```bash
cd gymfc/tests
python3 test_step_sim.py
```

### Check Library Dependencies

Verify that all shared libraries are found:

```bash
ldd /usr/local/lib/gymfc/libFlightControllerPlugin.so
```

## Build Flags and Memory Considerations

The installation process can be memory-intensive. Use the `MAKE_FLAGS` environment variable to control parallel compilation:

```bash
# For systems with limited memory (default)
export MAKE_FLAGS=-j1

# For systems with more memory
export MAKE_FLAGS=-j4
```

Sources: [install_dependencies.sh:12-15]()

## Troubleshooting

Common installation issues:

| Issue | Solution |
|-------|----------|
| Out of memory during build | Reduce `MAKE_FLAGS` to `-j1` |
| Plugin not found | Check `GAZEBO_PLUGIN_PATH` environment variable |
| Gazebo crashes on startup | Verify DART and Gazebo versions match requirements |
| Permission denied | Ensure `/usr/local/lib` is writable or use `sudo` |

Sources: [install_dependencies.sh:12-15](), [docker/demo/Dockerfile:78-80]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [tests/README.md](tests/README.md)
- [tests/test_start_sim.py](tests/test_start_sim.py)
- [tests/test_step_sim.py](tests/test_step_sim.py)

</details>



This page provides basic usage examples and verification steps to confirm your GymFC installation is working correctly. It covers creating your first environment, running verification tests, and ensuring communication with the Gazebo simulation backend. For detailed installation instructions, see [Installation](#2.1). For advanced environment configuration and training, see [Environments](#5) and [Training and Examples](#6).

## Basic Environment Creation

The simplest way to get started with GymFC is to create a basic environment using the `FlightControlEnv` base class. This provides the core simulation interface and communication with Gazebo.

### Minimal Environment Setup

```python
from gymfc.envs.fc_env import FlightControlEnv

class MyEnv(FlightControlEnv):
    def __init__(self, aircraft_config, config=None, verbose=False):
        super().__init__(aircraft_config, config_filepath=config, verbose=verbose)
```

For OpenAI Gym compatibility, inherit from both classes:

```python
from gymfc.envs.fc_env import FlightControlEnv
import gym

class MyOpenAIEnv(FlightControlEnv, gym.Env):
    def __init__(self, aircraft_config, config=None, verbose=False):
        super().__init__(aircraft_config, config_filepath=config, verbose=verbose)
```

The `aircraft_config` parameter should point to your aircraft model's SDF file, which defines the aircraft's physical properties, sensors, and plugins.

**Basic Environment Creation Workflow**

```mermaid
graph TB
    User["User Code"] --> FlightControlEnv["FlightControlEnv.__init__()"]
    FlightControlEnv --> aircraft_config["aircraft_config parameter<br/>(path to model.sdf)"]
    aircraft_config --> SDF["SDF File Loading"]
    SDF --> GazeboLaunch["Gazebo Process Launch"]
    GazeboLaunch --> PluginLoad["Plugin Loading<br/>(libFlightControllerPlugin.so)"]
    PluginLoad --> UDPComm["UDP Communication Setup<br/>(GYMFC_SITL_PORT)"]
    UDPComm --> Ready["Environment Ready"]
    
    Ready --> step_sim["env.step_sim()"]
    Ready --> reset["env.reset()"]
    Ready --> render["env.render()"]
```

Sources: [README.md:195-216](), [gymfc/envs/fc_env.py]()

## Aircraft Model Requirements

GymFC requires a specific directory structure for aircraft models following Gazebo conventions:

### Required Directory Structure

```
model_name/
  model.config
  model.sdf  
  plugins/
    build/
```

The `model.sdf` file must include the `libAircraftConfigPlugin.so` plugin configuration:

```xml
<plugin name="config" filename="libAircraftConfigPlugin.so">
    <motorCount>4</motorCount>
    <centerOfThrust>
        <link>battery</link>
        <offset>0 0 0.058</offset>
    </centerOfThrust>
    <sensors>
        <sensor type="imu">
            <enable_angular_velocity>true</enable_angular_velocity>
            <enable_linear_acceleration>true</enable_linear_acceleration>
            <enable_orientation>true</enable_orientation>
        </sensor>
    </sensors>
</plugin>
```

Sources: [README.md:217-232](), [README.md:277-313]()

## Verification Tests

GymFC includes several test scripts to verify your installation and aircraft model configuration. These should be run in order to systematically validate functionality.

### Test Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant TestScript["Test Script"]
    participant FlightControlEnv
    participant Gazebo["Gazebo Simulator"]
    participant Aircraft["Aircraft Model"]
    
    Note over User,Aircraft: 1. Basic Loading Test
    User->>TestScript: python3 test_start_sim.py model.sdf
    TestScript->>FlightControlEnv: FlightControlEnv(aircraft_config)
    FlightControlEnv->>Gazebo: Launch with model.sdf
    Gazebo->>Aircraft: Load aircraft plugins
    Aircraft-->>TestScript: Visual confirmation in GUI
    
    Note over User,Aircraft: 2. Motor Control Test  
    User->>TestScript: python3 test_step_sim.py model.sdf 0 1 1 0
    TestScript->>FlightControlEnv: step_sim(motor_values)
    FlightControlEnv->>Gazebo: Send MotorCommand via UDP
    Gazebo->>Aircraft: Apply motor forces
    Aircraft-->>TestScript: Observe motor rotation
    
    Note over User,Aircraft: 3. Sensor Data Test
    TestScript->>FlightControlEnv: Wait for sensor data
    Aircraft->>Gazebo: IMU sensor callbacks
    Gazebo->>FlightControlEnv: State packet via UDP
    FlightControlEnv-->>TestScript: Print sensor readings
```

Sources: [tests/test_start_sim.py](), [tests/test_step_sim.py](), [tests/README.md]()

### 1. Basic Model Loading Test

The `test_start_sim.py` script verifies that your aircraft model and plugins load correctly:

```bash
python3 tests/test_start_sim.py examples/gymfc_nf/twins/nf1/model.sdf --verbose
```

This test creates a minimal environment using the `Sim` class that inherits from `FlightControlEnv` and launches Gazebo with your aircraft model. Success is indicated by the aircraft appearing in the Gazebo GUI without plugin loading errors.

**Expected Plugin Loading Messages:**
- `[Err] [Plugin.hh:187] Failed to load plugin libgazebo_motor_model.so` - Normal if aircraft-specific plugins not built
- `[Err] [DARTJoint.cc:195] DARTJoint: SetAnchor is not implemented` - Normal DART physics engine message

Sources: [tests/test_start_sim.py:1-33](), [README.md:138-155]()

### 2. Motor Control Verification

The `test_step_sim.py` script tests motor control and simulation stepping:

```bash
python3 tests/test_step_sim.py examples/gymfc_nf/twins/nf1/model.sdf 0 1 1 0 --delay 0.1
```

This applies the specified motor values `[0, 1, 1, 0]` to the aircraft and allows interactive stepping through the simulation. The `Sim` class implements required abstract methods from `FlightControlEnv`:

- `state()` - Current aircraft state
- `desired_state()` - Target state for control
- `is_done()` - Episode termination condition  
- `on_observation()` - Observation processing
- `on_reset()` - Reset behavior

Sources: [tests/test_step_sim.py:7-17](), [tests/test_step_sim.py:39-55]()

### 3. IMU Sensor Testing

The `test_axis.py` script verifies IMU sensor orientation and data flow:

```bash
python3 tests/test_axis.py examples/gymfc_nf/twins/nf1/model.sdf
```

This test checks that IMU sensor data is correctly transmitted from the Gazebo simulation to the GymFC environment via the UDP communication layer.

Sources: [tests/README.md:46-54]()

## Communication Verification

The test scripts validate the complete communication pipeline between GymFC and Gazebo:

**GymFC-Gazebo Communication Flow**

```mermaid
graph LR
    subgraph "Python Environment"
        step_sim["FlightControlEnv.step_sim()"]
        MotorCommands["Motor Commands Array"]
        StateData["Sensor State Data"]
    end
    
    subgraph "UDP Communication"
        ActionPacket["ActionPacket.proto"]
        StatePacket["StatePacket.proto"]  
        Port["GYMFC_SITL_PORT<br/>(default: 9005)"]
    end
    
    subgraph "Gazebo Simulation"
        FlightControllerPlugin["FlightControllerPlugin.cc"]
        AircraftConfigPlugin["AircraftConfigPlugin.cc"]
        MotorForces["Motor Force Application"]
        IMUCallbacks["IMU Sensor Callbacks"]
    end
    
    step_sim --> MotorCommands
    MotorCommands --> ActionPacket
    ActionPacket --> Port
    Port --> FlightControllerPlugin
    FlightControllerPlugin --> MotorForces
    
    IMUCallbacks --> AircraftConfigPlugin
    AircraftConfigPlugin --> StatePacket
    StatePacket --> Port
    Port --> StateData
    StateData --> step_sim
```

Sources: [gymfc/envs/fc_env.py](), [gymfc/envs/assets/gazebo/plugins/]()

## Available Test Aircraft

GymFC includes the NF1 racing quadcopter model for testing and development:

| Model | Location | Description |
|-------|----------|-------------|
| NF1 | `examples/gymfc_nf/twins/nf1/` | Racing quadcopter used in thesis research |

To use the NF1 model for extended testing:

```bash
python3 tests/test_step_sim.py examples/gymfc_nf/twins/nf1/model.sdf 1 1 1 1 --max-sim-time 5
```

Sources: [README.md:134-137](), [README.md:262]()

## Next Steps

After successful verification:

1. **Custom Environments**: Create domain-specific environments by inheriting from `FlightControlEnv` - see [Environments](#5)
2. **Training Controllers**: Use PPO or other RL algorithms to train flight controllers - see [PPO Training](#6.1)  
3. **Custom Aircraft**: Develop your own digital twin models - see [Aircraft Models](#4.3)
4. **Deployment**: Deploy trained controllers to real hardware via Neuroflight - see [Deployment](#6.3)

The verification tests ensure that the core GymFC→Gazebo communication pipeline is functional before moving to more complex training scenarios.

Sources: [README.md:193-270]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [gymfc/__init__.py](gymfc/__init__.py)
- [gymfc/envs/__init__.py](gymfc/envs/__init__.py)
- [gymfc/envs/assets/gazebo/plugins/build_plugin.sh](gymfc/envs/assets/gazebo/plugins/build_plugin.sh)
- [gymfc/envs/fc_env.py](gymfc/envs/fc_env.py)
- [setup.py](setup.py)

</details>



This document covers the fundamental architectural components of GymFC and how they interact to provide a reinforcement learning framework for flight control. It focuses on the core classes, communication protocols, and system integration patterns that form the foundation of the framework.

For information about specific environment implementations and reward functions, see [Environments](#5). For details about Gazebo plugin development and aircraft modeling, see [Gazebo Integration](#4).

## System Overview

GymFC implements a distributed architecture where Python-based reinforcement learning environments communicate with Gazebo-based physics simulations through UDP protocols. The system separates concerns between the RL framework layer (Python), the simulation engine (Gazebo/C++), and aircraft models (SDF files).

The core architecture consists of four primary layers:

**Environment Layer**: Python classes that implement OpenAI Gym interfaces and manage the training loop
**Communication Layer**: UDP-based protocols using Google Protocol Buffers for message serialization  
**Simulation Layer**: Gazebo plugins that control aircraft physics and sensor data collection
**Configuration Layer**: INI files and environment variables that configure system behavior

Sources: [README.md:40-70](), [gymfc/envs/fc_env.py:107-140]()

## Core Class Architecture

```mermaid
classDiagram
    class FlightControlEnv {
        +str aircraft_sdf_filepath
        +list enabled_sensor_measurements
        +int motor_count
        +ActionProtocol ac_protocol
        +loop asyncio.EventLoop
        +__init__(aircraft_config, config_filepath)
        +step_sim(ac) np.array
        +reset() np.array
        +_step_sim(ac, world_control) np.array
        +_flatten_ob() np.array
        +load_config(aircraft_config, config_filepath)
        +_parse_model_sdf()
        +_start_sim()
    }

    class ActionProtocol {
        +StatePacket state_message
        +bool packet_received
        +float timeout
        +write(motor_values, world_control) tuple
        +datagram_received(data, addr)
        +connection_made(transport)
    }

    class ActionPacket {
        +np.array motor
        +Action_pb2.Action ac
        +__init__(motor, world_control)
        +encode() bytes
    }

    class StatePacket {
        +decode(data) State_pb2.State
    }

    FlightControlEnv --> ActionProtocol : "communicates via"
    ActionProtocol --> ActionPacket : "sends"
    ActionProtocol --> StatePacket : "receives"
    ActionPacket --> "Action_pb2.Action" : "serializes to"
    StatePacket --> "State_pb2.State" : "deserializes from"
```

The `FlightControlEnv` class serves as the primary interface between RL algorithms and the Gazebo simulation. It manages the asyncio event loop for UDP communication and handles configuration parsing from SDF files.

Sources: [gymfc/envs/fc_env.py:107-174](), [gymfc/envs/fc_env.py:23-51](), [gymfc/envs/fc_env.py:53-106]()

## Communication Protocol Flow

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "FlightControlEnv"
    participant Protocol as "ActionProtocol" 
    participant Plugin as "FlightControllerPlugin"
    participant Gazebo as "Gazebo World"

    Agent->>Env: "step_sim(action)"
    Env->>Env: "loop.run_until_complete(_step_sim())"
    Env->>Protocol: "write(motor_values, STEP)"
    Protocol->>Protocol: "ActionPacket(motor_values).encode()"
    Protocol->>Plugin: "UDP: Action_pb2.Action"
    
    Plugin->>Gazebo: "world->Step(1)"
    Gazebo->>Plugin: "sensor callbacks"
    Plugin->>Protocol: "UDP: State_pb2.State"
    Protocol->>Protocol: "StatePacket().decode(data)"
    Protocol->>Env: "state_message, exception"
    Env->>Env: "_flatten_ob()"
    Env->>Agent: "observation array"
```

The communication uses a request-response pattern over UDP where each `step_sim()` call sends motor commands and waits for sensor data. The `ActionProtocol.write()` method implements timeout and retry logic to handle dropped UDP packets.

Sources: [gymfc/envs/fc_env.py:66-85](), [gymfc/envs/fc_env.py:275-321](), [gymfc/envs/fc_env.py:237-248]()

## Configuration and Initialization System

```mermaid
flowchart TD
    Start["FlightControlEnv.__init__()"] --> LoadConfig["load_config()"]
    LoadConfig --> ConfigPriority{"Config Source Priority"}
    
    ConfigPriority -->|1| Constructor["constructor config_filepath"]
    ConfigPriority -->|2| EnvVar["GYMFC_CONFIG environment variable"]  
    ConfigPriority -->|3| Default["../gymfc.ini"]
    
    Constructor --> ParseINI["configparser.ConfigParser.read()"]
    EnvVar --> ParseINI
    Default --> ParseINI
    
    ParseINI --> SetupFile["setup_file = SetupFile"]
    ParseINI --> World["world = World"] 
    ParseINI --> Ports["gz_port, aircraft_port"]
    
    Ports --> ParseSDF["_parse_model_sdf()"]
    ParseSDF --> MotorCount["motor_count from <motorCount>"]
    ParseSDF --> Sensors["enabled_sensor_measurements from <sensors>"]
    
    Sensors --> StartSim["_start_sim()"]
    StartSim --> EnvVars["GYMFC_SITL_PORT, GYMFC_DIGITAL_TWIN_SDF"]
    StartSim --> GazeboEnv["update_env_variables(setup_file)"]
    StartSim --> Paths["GAZEBO_MODEL_PATH, GAZEBO_PLUGIN_PATH"]
    StartSim --> Launch["subprocess.Popen(['gzserver', world])"]
```

The initialization process follows a hierarchical configuration system where constructor parameters override environment variables, which override default INI settings. The SDF parsing extracts aircraft-specific parameters like motor count and enabled sensors.

Sources: [gymfc/envs/fc_env.py:176-235](), [gymfc/envs/fc_env.py:370-419](), [gymfc/envs/fc_env.py:425-497]()

## Data Flow and Observation Processing

```mermaid
flowchart LR
    SensorData["State_pb2.State"] --> FlattenOb["_flatten_ob()"]
    
    FlattenOb --> EnabledMeasurements["enabled_sensor_measurements"]
    EnabledMeasurements --> IMU["imu_angular_velocity_rpy"]
    EnabledMeasurements --> ESC["esc_motor_angular_velocity"] 
    EnabledMeasurements --> Battery["vbat_voltage"]
    
    IMU --> DescriptorCheck["field.label == LABEL_REPEATED"]
    ESC --> DescriptorCheck
    Battery --> DescriptorCheck
    
    DescriptorCheck -->|Yes| ListExtend["ob += list(value)"]
    DescriptorCheck -->|No| SingleAppend["ob += [value]"]
    
    ListExtend --> FlatArray["np.array(ob).flatten()"]
    SingleAppend --> FlatArray
    
    FlatArray --> SetAttribute["setattr(self, key, value)"]
    SetAttribute --> Return["return observation"]
```

The `_flatten_ob()` method converts protobuf messages into numpy arrays while preserving the order defined in the aircraft SDF configuration. It handles both scalar and vector sensor measurements through protobuf descriptor inspection.

Sources: [gymfc/envs/fc_env.py:250-273](), [gymfc/envs/fc_env.py:388-419]()

## Plugin Integration Points

| Component | File Path | Interface | Purpose |
|-----------|-----------|-----------|---------|
| `FlightControllerPlugin` | `envs/assets/gazebo/plugins/` | UDP Socket | Motor command processing, sensor data collection |
| `AircraftConfigPlugin` | `envs/assets/gazebo/plugins/` | SDF Configuration | Aircraft parameter parsing, sensor setup |
| Action Messages | `gymfc/msgs/Action_pb2` | Protobuf | Motor commands + world control signals |
| State Messages | `gymfc/msgs/State_pb2` | Protobuf | IMU, ESC, battery sensor data |

The plugin system bridges the Python environment with Gazebo's C++ simulation engine. Plugins are built dynamically during installation and loaded through environment variable configuration.

Sources: [setup.py:9-32](), [gymfc/envs/fc_env.py:421-423](), [gymfc/envs/fc_env.py:450-482]()

## Environment Variable Configuration

The system uses specific environment variables to coordinate between components:

- `GYMFC_SITL_PORT`: UDP port for FlightControllerPlugin communication
- `GYMFC_DIGITAL_TWIN_SDF`: Path to aircraft model SDF file
- `GAZEBO_MASTER_URI`: Gazebo server network endpoint
- `GAZEBO_MODEL_PATH`: Aircraft model discovery paths
- `GAZEBO_PLUGIN_PATH`: Plugin library discovery paths

These variables are set dynamically during `_start_sim()` to enable multiple concurrent simulation instances with different configurations.

Sources: [gymfc/envs/fc_env.py:440-482](), [gymfc/envs/fc_env.py:327-368]()

---

# Page: FlightControlEnv

# FlightControlEnv

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gymfc/envs/assets/gazebo/plugins/build_plugin.sh](gymfc/envs/assets/gazebo/plugins/build_plugin.sh)
- [gymfc/envs/fc_env.py](gymfc/envs/fc_env.py)
- [gymfc/msgs/State_pb2.py](gymfc/msgs/State_pb2.py)
- [gymfc/msgs/__init__.py](gymfc/msgs/__init__.py)
- [setup.py](setup.py)

</details>



FlightControlEnv provides the core abstract base class for all GymFC reinforcement learning environments. It implements the OpenAI Gym interface and manages UDP communication with Gazebo simulation, aircraft configuration parsing, and simulation lifecycle. This class serves as the bridge between RL agents and the physics simulation, handling sensor data collection, motor command transmission, and environment state management.

For information about specific environment implementations that inherit from FlightControlEnv, see [Specific Environments](#5.2). For details about the underlying communication protocols, see [Communication Layer](#3.3).

## Architecture Overview

FlightControlEnv operates as the central coordinator between reinforcement learning agents and the Gazebo simulation environment. It establishes UDP connections to communicate with Gazebo plugins and manages the complete simulation lifecycle.

### Core Class Relationships

```mermaid
classDiagram
    class FlightControlEnv {
        <<abstract>>
        +aircraft_sdf_filepath: str
        +aircraft_port: int
        +motor_count: int
        +sim_time: float
        +state_message: State
        +__init__(aircraft_config, config_filepath, loop, verbose)
        +step_sim(ac) np.array
        +reset() np.array
        +close() void
        +shutdown() void
        +load_config(aircraft_config, config_filepath) void
        +_start_sim() void
        +_step_sim(ac, world_control) np.array*
        +_flatten_ob() np.array
        +_parse_model_sdf() void
    }
    
    class ActionPacket {
        +motor: np.array
        +ac: Action_pb2.Action
        +__init__(motor, world_control)
        +encode() bytes
    }
    
    class StatePacket {
        +decode(data) State_pb2.State
    }
    
    class ActionProtocol {
        +state_message: State
        +packet_received: bool
        +timeout: int
        +write(motor_values, world_control) tuple*
        +datagram_received(data, addr) void
        +connection_made(transport) void
        +error_received(exc) void
    }
    
    FlightControlEnv --> ActionProtocol : "uses for UDP communication"
    FlightControlEnv --> ActionPacket : "creates for motor commands"
    FlightControlEnv --> StatePacket : "uses for sensor data"
    ActionPacket --> Action_pb2 : "serializes to protobuf"
    StatePacket --> State_pb2 : "deserializes from protobuf"
```

Sources: [gymfc/envs/fc_env.py:107-569](), [gymfc/envs/fc_env.py:23-43](), [gymfc/envs/fc_env.py:45-51](), [gymfc/envs/fc_env.py:53-105]()

## Communication Protocol

The communication between FlightControlEnv and Gazebo occurs via UDP sockets using protobuf message serialization. This design ensures low-latency communication suitable for real-time control applications.

### UDP Communication Flow

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "FlightControlEnv"
    participant Protocol as "ActionProtocol"
    participant Packet as "ActionPacket"
    participant Gazebo as "Gazebo Plugin"
    
    Agent->>Env: step_sim(motor_values)
    Env->>Env: loop.run_until_complete(_step_sim())
    Env->>Protocol: write(motor_values, world_control)
    Protocol->>Packet: ActionPacket(motor_values, world_control)
    Packet->>Packet: encode() -> bytes
    Protocol->>Gazebo: transport.sendto(encoded_data)
    
    Note over Protocol: await packet response with timeout
    
    Gazebo->>Protocol: datagram_received(sensor_data, addr)
    Protocol->>Protocol: StatePacket().decode(sensor_data)
    Protocol->>Env: return (state_message, exception)
    Env->>Env: _flatten_ob() -> np.array
    Env->>Agent: return observation
```

Sources: [gymfc/envs/fc_env.py:66-85](), [gymfc/envs/fc_env.py:275-321](), [gymfc/envs/fc_env.py:90-100]()

### Message Types and Data Flow

The communication protocol uses two primary message types defined in the protobuf specifications:

| Message Type | Direction | Content | Usage |
|--------------|-----------|---------|--------|
| `Action_pb2.Action` | Env → Gazebo | Motor commands, world control signals | Sent via `ActionPacket.encode()` |
| `State_pb2.State` | Gazebo → Env | Sensor data (IMU, ESC, battery), simulation time | Received via `StatePacket.decode()` |

Sources: [gymfc/envs/fc_env.py:31-34](), [gymfc/envs/fc_env.py:47-50](), [gymfc/msgs/State_pb2.py:1-206]()

## Configuration System

FlightControlEnv uses a hierarchical configuration loading system that prioritizes constructor parameters, environment variables, and default configuration files.

### Configuration Loading Priority

```mermaid
flowchart TD
    Start["FlightControlEnv.__init__()"] --> CheckConstructor{"config_filepath provided?"}
    CheckConstructor -->|Yes| ValidateConstructor{"File exists?"}
    CheckConstructor -->|No| CheckEnvVar{"GYMFC_CONFIG env var set?"}
    
    ValidateConstructor -->|Yes| UseConstructor["Use constructor config"]
    ValidateConstructor -->|No| ThrowError1["Raise ConfigLoadException"]
    
    CheckEnvVar -->|Yes| ValidateEnvVar{"Env var file exists?"}
    CheckEnvVar -->|No| CheckDefault{"Default gymfc.ini exists?"}
    
    ValidateEnvVar -->|Yes| UseEnvVar["Use environment variable config"]
    ValidateEnvVar -->|No| ThrowError2["Raise ConfigLoadException"]
    
    CheckDefault -->|Yes| UseDefault["Use default config"]
    CheckDefault -->|No| ThrowError3["Raise ConfigLoadException"]
    
    UseConstructor --> ParseConfig["configparser.ConfigParser().read()"]
    UseEnvVar --> ParseConfig
    UseDefault --> ParseConfig
    
    ParseConfig --> SetupGazebo["Set Gazebo paths and ports"]
    SetupGazebo --> ParseSDF["_parse_model_sdf()"]
```

Sources: [gymfc/envs/fc_env.py:176-235](), [gymfc/envs/fc_env.py:125]()

### Key Configuration Parameters

The configuration system manages critical parameters for Gazebo integration and aircraft setup:

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `SetupFile` | INI file | Path to Gazebo setup.sh for environment variables |
| `World` | INI file | Gazebo world file to load |
| `Hostname` | INI file | Network hostname for communication |
| `GazeboNetworkPortRangeBegin/End` | INI file | Port range for Gazebo master URI |
| `FCPluginPortRangeBegin/End` | INI file | Port range for flight controller plugin |

Sources: [gymfc/envs/fc_env.py:208-231]()

## Aircraft Configuration and SDF Parsing

FlightControlEnv parses aircraft SDF files to extract motor configuration and sensor capabilities, enabling dynamic environment setup based on the aircraft model.

### SDF Parsing for Aircraft Configuration

```mermaid
flowchart TD
    Start["_parse_model_sdf()"] --> LoadSDF["ET.parse(aircraft_sdf_filepath)"]
    LoadSDF --> FindPlugin["Find libAircraftConfigPlugin.so"]
    FindPlugin --> ValidatePlugin{"Plugin found?"}
    
    ValidatePlugin -->|No| ThrowError["SystemExit: Plugin not found"]
    ValidatePlugin -->|Yes| ParseMotors["Extract motorCount"]
    
    ParseMotors --> ParseSensors["_get_supported_sensors()"]
    ParseSensors --> MapSensors["Map SDF sensor config to protobuf fields"]
    
    MapSensors --> IMUSensors["IMU: angular_velocity, linear_acceleration, orientation"]
    MapSensors --> ESCSensors["ESC: motor_angular_velocity, temperature, current, voltage"]
    MapSensors --> BatterySensors["Battery: voltage, current"]
    
    IMUSensors --> BuildMeasurements["Build enabled_sensor_measurements list"]
    ESCSensors --> BuildMeasurements
    BatterySensors --> BuildMeasurements
    
    BuildMeasurements --> Complete["Configuration complete"]
```

Sources: [gymfc/envs/fc_env.py:370-419](), [gymfc/envs/fc_env.py:388-419]()

## Simulation Lifecycle Management

FlightControlEnv manages the complete lifecycle of Gazebo simulation processes, including environment setup, process spawning, and cleanup.

### Simulation Startup Process

The `_start_sim()` method orchestrates the complex process of launching Gazebo with proper environment variables and plugin paths:

```mermaid
flowchart TD
    Start["_start_sim()"] --> SetupEnv["Setup container_env"]
    SetupEnv --> SetPorts["Set GYMFC_SITL_PORT, GYMFC_DIGITAL_TWIN_SDF"]
    SetPorts --> SourceGazebo["update_env_variables(setup_file)"]
    SourceGazebo --> SetMasterURI["Set GAZEBO_MASTER_URI with gz_port"]
    
    SetMasterURI --> SetupPaths["Configure Gazebo asset paths"]
    SetupPaths --> ModelPath["GAZEBO_MODEL_PATH += model_path + aircraft_model_dir"]
    SetupPaths --> ResourcePath["GAZEBO_RESOURCE_PATH += world_path"]
    SetupPaths --> PluginPath["GAZEBO_PLUGIN_PATH += plugin_path + aircraft_plugin_dir"]
    
    ModelPath --> ValidatePlugins{"_plugins_exist()?"}
    ResourcePath --> ValidatePlugins
    PluginPath --> ValidatePlugins
    
    ValidatePlugins -->|No| ThrowError["SystemExit: Plugins not built"]
    ValidatePlugins -->|Yes| LaunchGazebo["subprocess.Popen(['gzserver', world])"]
    
    LaunchGazebo --> TrackPID["Store process ID for cleanup"]
```

Sources: [gymfc/envs/fc_env.py:425-496](), [gymfc/envs/fc_env.py:327-368]()

### Environment Variables and Path Management

FlightControlEnv sets up critical environment variables that Gazebo requires to locate plugins, models, and worlds:

| Variable | Purpose | Value Source |
|----------|---------|--------------|
| `GYMFC_SITL_PORT` | Communication port for flight controller plugin | `self.aircraft_port` |
| `GYMFC_DIGITAL_TWIN_SDF` | Path to aircraft SDF file | `self.aircraft_sdf_filepath` |
| `GAZEBO_MASTER_URI` | Gazebo network endpoint | `http://{host}:{gz_port}` |
| `GAZEBO_MODEL_PATH` | Model search paths | Includes GymFC and aircraft model directories |
| `GAZEBO_PLUGIN_PATH` | Plugin search paths | Includes built plugin directories |

Sources: [gymfc/envs/fc_env.py:440-482]()

## Sensor Data Processing

FlightControlEnv processes incoming sensor data from the Gazebo simulation by flattening protobuf messages into numpy arrays suitable for reinforcement learning agents.

### Data Flattening Process

The `_flatten_ob()` method converts structured protobuf sensor data into a flat observation vector:

```mermaid
flowchart TD
    Start["_flatten_ob()"] --> InitArray["ob = []"]
    InitArray --> IterateSensors["for key in enabled_sensor_measurements"]
    
    IterateSensors --> GetField["field = state_message.DESCRIPTOR.fields_by_name[key]"]
    GetField --> GetValue["value = getattr(state_message, key)"]
    GetValue --> CheckRepeated{"field.label == LABEL_REPEATED?"}
    
    CheckRepeated -->|Yes| AddList["ob += list(value)"]
    CheckRepeated -->|No| AddScalar["ob += [value]"]
    
    AddList --> SetAttribute["setattr(self, key, np.array(list(value)))"]
    AddScalar --> SetScalar["setattr(self, key, value)"]
    
    SetAttribute --> NextSensor{"More sensors?"}
    SetScalar --> NextSensor
    NextSensor -->|Yes| IterateSensors
    NextSensor -->|No| ReturnArray["return np.array(ob).flatten()"]
```

Sources: [gymfc/envs/fc_env.py:250-273]()

## OpenAI Gym Interface

FlightControlEnv implements the standard OpenAI Gym interface methods while maintaining compatibility with the underlying Gazebo simulation.

### Core Gym Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `step_sim(ac)` | Execute environment step | Calls `loop.run_until_complete(_step_sim(ac))` |
| `reset()` | Reset environment state | Sends `Action.RESET` world control signal |
| `close()` | Clean up resources | Calls `shutdown()` to kill Gazebo processes |
| `render(mode='human')` | Launch visualization | Spawns `gzclient` subprocess |

The asynchronous nature of the UDP communication is hidden from the Gym interface through the use of `asyncio.run_until_complete()`.

Sources: [gymfc/envs/fc_env.py:237-248](), [gymfc/envs/fc_env.py:548-560](), [gymfc/envs/fc_env.py:562-563](), [gymfc/envs/fc_env.py:565-569]()

## Error Handling and Statistics

FlightControlEnv includes robust error handling for network communication and simulation stability, along with performance statistics tracking.

### Communication Error Handling

The system handles various failure modes in UDP communication:

- **Timeout handling**: `ReadTimeoutException` when no response received within timeout period
- **Packet loss detection**: Tracks dropped packets by comparing simulation time continuity  
- **Connection retry**: Up to `MAX_CONNECT_TRIES` (60) retry attempts with 1-second delays
- **Exception propagation**: Network exceptions bubble up through the async protocol

### Simulation Statistics

FlightControlEnv tracks key metrics during operation:

```python
sim_stats = {
    "steps": 0,                    # Total simulation steps executed
    "packets_dropped": 0,          # Suspected UDP packet losses  
    "time_start_seconds": time.time(),  # Simulation start timestamp
    "time_lapse_hours": 0.0        # Total simulation duration
}
```

Sources: [gymfc/envs/fc_env.py:160-165](), [gymfc/envs/fc_env.py:294-302](), [gymfc/envs/fc_env.py:314-319](), [gymfc/envs/fc_env.py:535-541]()

---

# Page: Digital Twin System

# Digital Twin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.config](gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.config)
- [gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.sdf](gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.sdf)

</details>



## Purpose and Scope

The Digital Twin System is GymFC's approach to aircraft modeling that enables physics-based simulation of flight vehicles for reinforcement learning and flight control development. This system provides a standardized interface for defining aircraft configurations, sensor suites, and physical properties while maintaining independence from the core GymFC framework.

This document covers the digital twin architecture, file structure requirements, configuration protocols, and communication APIs. For information about the core simulation environment that uses these digital twins, see [FlightControlEnv](#3.1). For details about the Gazebo plugin implementation, see [Gazebo Plugins](#4.1).

## Architecture Overview

The digital twin system operates as an external, versioned component that interfaces with GymFC through standardized protocols. Each digital twin consists of SDF model files, configuration plugins, and communication interfaces.

### Digital Twin Architecture

```mermaid
graph TB
    subgraph "Digital Twin Package"
        ModelSDF["model.sdf<br/>Aircraft Definition"]
        ModelConfig["model.config<br/>Metadata"]
        PluginDir["plugins/<br/>Custom Plugins"]
        BuildDir["plugins/build/<br/>Compiled Binaries"]
    end
    
    subgraph "Configuration System"
        AircraftConfigPlugin["libAircraftConfigPlugin.so<br/>Configuration Interface"]
        MotorCount["motorCount<br/>Actuator Definition"]
        CenterOfThrust["centerOfThrust<br/>Attachment Point"]
        SensorConfig["sensors<br/>IMU, ESC, Battery"]
    end
    
    subgraph "Communication Layer"
        MotorCommandTopic["/aircraft/command/motor<br/>MotorCommand.proto"]
        IMUTopic["/aircraft/sensor/imu<br/>Imu.proto"]
        ESCTopic["/aircraft/sensor/esc<br/>EscSensor.proto"]
    end
    
    subgraph "GymFC Integration"
        FlightControlEnv["FlightControlEnv<br/>Environment Interface"]
        GazeboWorld["Gazebo World<br/>Physics Simulation"]
    end
    
    ModelSDF --> AircraftConfigPlugin
    ModelConfig --> ModelSDF
    PluginDir --> BuildDir
    
    AircraftConfigPlugin --> MotorCount
    AircraftConfigPlugin --> CenterOfThrust
    AircraftConfigPlugin --> SensorConfig
    
    MotorCount --> MotorCommandTopic
    SensorConfig --> IMUTopic
    SensorConfig --> ESCTopic
    
    ModelSDF --> GazeboWorld
    BuildDir --> GazeboWorld
    MotorCommandTopic --> FlightControlEnv
    IMUTopic --> FlightControlEnv
    ESCTopic --> FlightControlEnv
```

Sources: [README.md:64-67](), [README.md:215-232](), [README.md:275-334]()

## Directory Structure and Components

Digital twins follow a standardized Gazebo-style directory layout that GymFC expects for proper integration.

### Required Directory Structure

```mermaid
graph TD
    ModelRoot["model_name/"]
    ModelRoot --> Config["model.config<br/>Gazebo Model Metadata"]
    ModelRoot --> SDF["model.sdf<br/>Aircraft Definition"]
    ModelRoot --> PluginsDir["plugins/"]
    
    PluginsDir --> SourceFiles["*.cpp<br/>Plugin Source Code"]
    PluginsDir --> CMakeFiles["CMakeLists.txt<br/>Build Configuration"]
    PluginsDir --> BuildDir["build/"]
    
    BuildDir --> CompiledPlugins["*.so<br/>Compiled Plugin Binaries"]
    BuildDir --> SymLinks["Symbolic Links<br/>External Plugins"]
```

| Component | Purpose | Required |
|-----------|---------|----------|
| `model.config` | Gazebo model metadata and dependencies | Yes |
| `model.sdf` | Aircraft geometry, physics, and plugin configuration | Yes |
| `plugins/` | Directory for custom plugin source code | Optional |
| `plugins/build/` | Compiled plugin binaries and symbolic links | Yes (if plugins used) |

Sources: [README.md:218-232]()

## Configuration System

The digital twin configuration is managed through the `libAircraftConfigPlugin.so` plugin, which must be declared in every model.sdf file.

### Aircraft Configuration Plugin

```mermaid
graph LR
    ModelSDF["model.sdf"] --> ConfigPlugin["libAircraftConfigPlugin.so"]
    
    ConfigPlugin --> MotorConfig["Motor Configuration<br/>motorCount"]
    ConfigPlugin --> AttachmentConfig["Attachment Configuration<br/>centerOfThrust"]
    ConfigPlugin --> SensorConfig["Sensor Configuration<br/>IMU, ESC, Battery"]
    
    MotorConfig --> MotorTopics["Motor Command Topics<br/>/aircraft/command/motor"]
    AttachmentConfig --> PhysicsAttachment["Physics Attachment<br/>Training Rig Connection"]
    SensorConfig --> SensorTopics["Sensor Data Topics<br/>/aircraft/sensor/*"]
```

### Configuration Parameters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `motorCount` | Integer | Total number of controlled motors | `4` |
| `centerOfThrust.link` | String | Link name for attachment point | `"battery"` |
| `centerOfThrust.offset` | Vector3 | Offset from link origin | `"0 0 0.058"` |
| `sensors.sensor` | List | Enabled sensor configurations | IMU, ESC, Battery |

Sources: [README.md:277-313]()

## Communication Protocols

The digital twin communicates with GymFC through Google Protobuf messages over predefined topics.

### Message Flow Architecture

```mermaid
sequenceDiagram
    participant GymFC as "FlightControlEnv"
    participant MotorTopic as "/aircraft/command/motor"
    participant DigitalTwin as "Digital Twin Model"
    participant IMUTopic as "/aircraft/sensor/imu"
    participant ESCTopic as "/aircraft/sensor/esc"
    
    Note over GymFC,ESCTopic: Control Loop Cycle
    
    GymFC->>MotorTopic: "MotorCommand.proto<br/>Motor values + world control"
    MotorTopic->>DigitalTwin: "Apply motor commands"
    
    DigitalTwin->>DigitalTwin: "Physics simulation step"
    
    DigitalTwin->>IMUTopic: "Imu.proto<br/>Angular velocity, acceleration, orientation"
    DigitalTwin->>ESCTopic: "EscSensor.proto<br/>Motor speed, temperature, current"
    
    IMUTopic->>GymFC: "IMU sensor data"
    ESCTopic->>GymFC: "ESC sensor data"
```

### Communication Topics and Messages

| Direction | Topic | Message Type | Content |
|-----------|-------|--------------|---------|
| GymFC → Aircraft | `/aircraft/command/motor` | `MotorCommand.proto` | Motor control signals |
| Aircraft → GymFC | `/aircraft/sensor/imu` | `Imu.proto` | Inertial measurement data |
| Aircraft → GymFC | `/aircraft/sensor/esc` | `EscSensor.proto` | Electronic speed controller data |

Sources: [README.md:315-334]()

## Training Rig Integration

Digital twins integrate with GymFC's training rig system for attitude control training scenarios.

### Training Rig Model Structure

```mermaid
graph TB
    subgraph "Training Rig Model"
        World["world<br/>Gazebo World Frame"]
        Pivot["pivot<br/>Ball Joint Attachment"]
        BaseJoint["base_joint<br/>Fixed Joint"]
        Aircraft["Aircraft Model<br/>Digital Twin"]
    end
    
    subgraph "Physics Constraints"
        BallJoint["Ball Joint<br/>3-DOF Rotation"]
        WindSystem["enable_wind<br/>Disturbance Forces"]
        PhysicsEngine["DART Physics<br/>Constraint Solver"]
    end
    
    World --> BaseJoint
    BaseJoint --> Pivot
    Pivot --> BallJoint
    BallJoint --> Aircraft
    
    WindSystem --> Aircraft
    PhysicsEngine --> BallJoint
    PhysicsEngine --> WindSystem
```

The training rig provides a constrained environment where aircraft can rotate freely around a central pivot point while remaining spatially fixed, enabling focused attitude control training.

Sources: [gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.sdf:1-39]()

## Model Examples

GymFC includes reference implementations demonstrating proper digital twin structure.

### Attitude Control Training Rig

The training rig model demonstrates the minimal structure required for attitude control scenarios:

- **Fixed Base**: Joint connecting pivot to world frame
- **Pivot Link**: Central attachment point for aircraft
- **Ball Joint Interface**: 3-DOF rotational freedom
- **Wind Enablement**: Environmental disturbance simulation

Key configuration elements from [gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.sdf:32-36]():
- `base_joint` with type `"fixed"` connecting to `world`
- `pivot` link serving as attachment point
- `enable_wind` flag for disturbance simulation

### Model Metadata Structure

The `model.config` file provides Gazebo with essential metadata:
- Model name and version information
- SDF file reference and version
- Author and maintainer details
- Dependencies on other models

Sources: [gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.config:1-26]()

## Integration with FlightControlEnv

Digital twins integrate with the core GymFC environment through standardized interfaces:

1. **Model Loading**: Environment variable `GYMFC_DIGITAL_TWIN_SDF` specifies model path
2. **Plugin Discovery**: Runtime addition of `plugins/build/` directory to Gazebo plugin path
3. **Communication Setup**: Automatic topic subscription/publishing based on sensor configuration
4. **Physics Integration**: Attachment to training rig through `centerOfThrust` configuration

The digital twin system's independence allows for separate development, versioning, and testing of aircraft models while maintaining compatibility with the GymFC training framework.

Sources: [README.md:64-67](), [README.md:127-130](), [README.md:226-231]()

---

# Page: Communication Layer

# Communication Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gymfc/envs/assets/gazebo/plugins/msgs/Action.proto](gymfc/envs/assets/gazebo/plugins/msgs/Action.proto)
- [gymfc/envs/assets/gazebo/plugins/msgs/EscSensor.proto](gymfc/envs/assets/gazebo/plugins/msgs/EscSensor.proto)
- [gymfc/envs/assets/gazebo/plugins/msgs/MotorCommand.proto](gymfc/envs/assets/gazebo/plugins/msgs/MotorCommand.proto)
- [gymfc/envs/assets/gazebo/plugins/msgs/State.proto](gymfc/envs/assets/gazebo/plugins/msgs/State.proto)
- [gymfc/msgs/State_pb2.py](gymfc/msgs/State_pb2.py)
- [gymfc/msgs/__init__.py](gymfc/msgs/__init__.py)

</details>



## Purpose and Scope

The Communication Layer implements the data exchange protocol between GymFC's Python reinforcement learning environment and the Gazebo simulation engine. This layer uses UDP sockets with Protocol Buffers (protobuf) for serialized message passing, enabling real-time bidirectional communication between the training framework and the physics simulation.

For information about the higher-level environment interface, see [FlightControlEnv](#3.1). For details about the Gazebo plugin implementations that handle these messages, see [Gazebo Plugins](#4.1).

## Communication Architecture

The communication layer follows a client-server model where the GymFC environment acts as a client sending action commands and receiving state updates from the Gazebo simulation server.

### Overall Communication Flow
```mermaid
graph LR
    subgraph "Python Environment"
        GymFC["FlightControlEnv"]
        ActionMsg["Action Message"]
        StateMsg["State Message"]
    end
    
    subgraph "Communication Layer"
        UDP["UDP Socket"]
        Protobuf["Protobuf Serialization"]
    end
    
    subgraph "Gazebo Simulation"
        Plugin["FlightControllerPlugin"]
        Motors["Motor Commands"]
        Sensors["Sensor Data"]
    end
    
    GymFC --> ActionMsg
    ActionMsg --> Protobuf
    Protobuf --> UDP
    UDP --> Plugin
    Plugin --> Motors
    
    Sensors --> Plugin
    Plugin --> UDP
    UDP --> Protobuf
    Protobuf --> StateMsg
    StateMsg --> GymFC
```

Sources: [gymfc/envs/assets/gazebo/plugins/msgs/Action.proto:1-21](), [gymfc/envs/assets/gazebo/plugins/msgs/State.proto:1-39]()

## Message Protocol Overview

The communication protocol uses four primary message types organized in a request-response pattern:

| Direction | Message Type | Purpose | File |
|-----------|--------------|---------|------|
| Environment → Simulation | `Action` | Motor commands and world control | `Action.proto` |
| Simulation → Environment | `State` | Sensor data and simulation status | `State.proto` |
| Internal Gazebo | `MotorCommand` | Motor control signals | `MotorCommand.proto` |
| Internal Gazebo | `EscSensor` | Individual ESC sensor readings | `EscSensor.proto` |

### Message Flow Sequence
```mermaid
sequenceDiagram
    participant Env as "FlightControlEnv"
    participant UDP as "UDP Socket"
    participant Plugin as "FlightControllerPlugin"
    participant Gazebo as "Gazebo World"
    
    Note over Env,Gazebo: Single Step Cycle
    
    Env->>UDP: "Action protobuf"<br/>(motor commands + world_control)
    UDP->>Plugin: "Deserialize Action"
    Plugin->>Gazebo: "Apply motor commands"
    Plugin->>Gazebo: "world->Step(1) or Reset()"
    
    Gazebo->>Plugin: "Sensor callbacks"<br/>(IMU, ESC, Battery data)
    Plugin->>Plugin: "WaitForSensorsThenSend()"
    Plugin->>UDP: "State protobuf"<br/>(sensor data + sim_time + status)
    UDP->>Env: "Deserialize State"
    
    Note over Env,Gazebo: Cycle repeats for next step
```

Sources: [gymfc/envs/assets/gazebo/plugins/msgs/Action.proto:1-21](), [gymfc/envs/assets/gazebo/plugins/msgs/State.proto:1-39]()

## Action Message Definition

The `Action` message is sent from the GymFC environment to control the simulation and aircraft actuators.

### Action Message Structure
```mermaid
graph TD
    Action["Action Message"]
    Motor["motor: repeated float"]
    WorldControl["world_control: WorldControl enum"]
    
    StepEnum["STEP = 0"]
    ResetEnum["RESET = 1"]
    
    Action --> Motor
    Action --> WorldControl
    WorldControl --> StepEnum
    WorldControl --> ResetEnum
    
    Motor --> MotorDesc["Motor control signals<br/>[packed=true]"]
    StepEnum --> StepDesc["Advance simulation one step"]
    ResetEnum --> ResetDesc["Reset world state"]
```

### Action Fields

| Field | Type | Description |
|-------|------|-------------|
| `motor` | `repeated float` | Array of motor control signals (packed) |
| `world_control` | `WorldControl` | Simulation control command (default: STEP) |

The `WorldControl` enum allows the environment to either step the simulation forward (`STEP`) or reset the world state (`RESET`) at the beginning of a new episode.

Sources: [gymfc/envs/assets/gazebo/plugins/msgs/Action.proto:8-20]()

## State Message Definition

The `State` message contains comprehensive sensor data and simulation status sent from Gazebo to the GymFC environment.

### State Message Components
```mermaid
graph TD
    State["State Message"]
    
    Timing["sim_time: float"]
    IMU["IMU Data"]
    ESC["ESC Data"]  
    Battery["Battery Data"]
    Status["status_code: StatusCode"]
    Force["force: repeated float"]
    
    State --> Timing
    State --> IMU
    State --> ESC
    State --> Battery
    State --> Status
    State --> Force
    
    IMU --> IMUAngVel["imu_angular_velocity_rpy"]
    IMU --> IMULinAcc["imu_linear_acceleration_xyz"]
    IMU --> IMUOrient["imu_orientation_quat"]
    
    ESC --> ESCSpeed["esc_motor_angular_velocity"]
    ESC --> ESCTemp["esc_temperature"]
    ESC --> ESCCurrent["esc_current"]
    ESC --> ESCVoltage["esc_voltage"]
    ESC --> ESCForce["esc_force"]
    ESC --> ESCTorque["esc_torque"]
    
    Battery --> VBatVolt["vbat_voltage"]
    Battery --> VBatCurr["vbat_current"]
    
    Status --> StatusOK["OK = 0"]
    Status --> StatusErr["ERROR = 1"]
```

### State Message Fields

| Category | Field | Type | Description |
|----------|-------|------|-------------|
| **Timing** | `sim_time` | `float` | Simulation timestamp |
| **IMU** | `imu_angular_velocity_rpy` | `repeated float` | Angular velocity (roll, pitch, yaw) |
| **IMU** | `imu_linear_acceleration_xyz` | `repeated float` | Linear acceleration (x, y, z) |
| **IMU** | `imu_orientation_quat` | `repeated float` | Quaternion orientation |
| **ESC** | `esc_motor_angular_velocity` | `repeated float` | Motor angular velocities |
| **ESC** | `esc_temperature` | `repeated float` | ESC temperatures |
| **ESC** | `esc_current` | `repeated float` | ESC current draw |
| **ESC** | `esc_voltage` | `repeated float` | ESC voltages |
| **ESC** | `esc_force` | `repeated float` | Motor thrust forces |
| **ESC** | `esc_torque` | `repeated float` | Motor torques |
| **Battery** | `vbat_voltage` | `float` | Battery voltage |
| **Battery** | `vbat_current` | `float` | Battery current |
| **Control** | `status_code` | `StatusCode` | Simulation status (OK/ERROR) |
| **Physics** | `force` | `repeated float` | Ball joint constraint forces |

All repeated fields use `[packed=true]` for efficient serialization. Units are defined by the aircraft digital twin configuration.

Sources: [gymfc/envs/assets/gazebo/plugins/msgs/State.proto:6-38](), [gymfc/msgs/State_pb2.py:58-156]()

## Internal Gazebo Messages

### ESC Sensor Message

The `EscSensor` message represents individual ESC sensor readings within the Gazebo simulation:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `uint32` | ESC identifier |
| `motor_speed` | `float` | Motor angular velocity |
| `temperature` | `float` | ESC temperature |
| `voltage` | `float` | ESC voltage |
| `current` | `float` | ESC current |
| `force` | `float` | Motor thrust force |
| `torque` | `float` | Motor torque |

### Motor Command Message

The `MotorCommand` message carries motor control signals within Gazebo:

| Field | Type | Description |
|-------|------|-------------|
| `motor` | `repeated float` | Motor control signals (packed) |

Sources: [gymfc/envs/assets/gazebo/plugins/msgs/EscSensor.proto:4-13](), [gymfc/envs/assets/gazebo/plugins/msgs/MotorCommand.proto:4-7]()

## Protocol Implementation Details

### UDP Configuration

The communication uses UDP sockets with configurable port assignment through the `GYMFC_SITL_PORT` environment variable. The default port allocation follows a pattern where each environment instance uses sequential ports to avoid conflicts during parallel training.

### Protobuf Serialization

All messages use Protocol Buffers version 2 (`proto2`) syntax for backward compatibility and deterministic serialization. The Python bindings are auto-generated from the `.proto` definitions using the protobuf compiler.

### Message Packaging

- Repeated float fields use `[packed=true]` for efficient binary encoding
- The `gymfc.msgs` package namespace prevents naming conflicts
- Status codes provide error handling and debugging capabilities

Sources: [gymfc/envs/assets/gazebo/plugins/msgs/State.proto:1-2](), [gymfc/envs/assets/gazebo/plugins/msgs/Action.proto:2-3](), [gymfc/msgs/State_pb2.py:1-25]()

---

# Page: Gazebo Integration

# Gazebo Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp](gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp)
- [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.hh](gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.hh)
- [gymfc/envs/assets/gazebo/worlds/attitude.world](gymfc/envs/assets/gazebo/worlds/attitude.world)

</details>



This document explains how GymFC integrates with the Gazebo simulator to provide realistic flight dynamics and sensor simulation. It covers the core plugin architecture, world configuration, and communication protocols that enable reinforcement learning training in a physics-based environment.

For information about the digital twin aircraft models and SDF structure, see [Aircraft Models](#4.3). For details about the communication layer protocols, see [Communication Layer](#3.3).

## Integration Architecture

GymFC integrates with Gazebo through a world plugin system that manages simulation stepping, sensor data collection, and motor command distribution. The integration enables synchronized communication between the Python training environment and the C++ physics simulation.

```mermaid
graph TB
    subgraph "GymFC Python Environment"
        FlightControlEnv["FlightControlEnv"]
        UDPClient["UDP Client"]
    end
    
    subgraph "Gazebo World"
        WorldPlugin["FlightControllerPlugin<br/>(World Plugin)"]
        UDPServer["UDP Server"]
        SimStepping["Simulation Stepping<br/>world->Step(1)"]
    end
    
    subgraph "Digital Twin Model"
        AircraftPlugin["AircraftConfigPlugin<br/>(Model Plugin)"]
        IMUSensor["IMU Sensor"]
        ESCSensors["ESC Sensors"]
        MotorActuators["Motor Actuators"]
    end
    
    subgraph "Training Rig"
        TrainingRig["attitude_control_training_rig"]
        BallJoint["Ball Joint Constraint"]
    end
    
    FlightControlEnv --> UDPClient
    UDPClient <--> UDPServer
    UDPServer --> WorldPlugin
    WorldPlugin --> SimStepping
    
    WorldPlugin --> AircraftPlugin
    AircraftPlugin --> IMUSensor
    AircraftPlugin --> ESCSensors
    AircraftPlugin --> MotorActuators
    
    WorldPlugin --> TrainingRig
    TrainingRig --> BallJoint
    BallJoint --> AircraftPlugin
```

**Sources:** [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:155-199](), [gymfc/envs/assets/gazebo/worlds/attitude.world:50-54]()

## FlightControllerPlugin

The `FlightControllerPlugin` serves as the primary interface between GymFC and Gazebo, implemented as a world plugin that manages the simulation lifecycle and coordinates all communication.

### Plugin Initialization

The plugin initializes UDP communication, loads the digital twin model, and sets up sensor subscriptions during the `Load` phase:

```mermaid
sequenceDiagram
    participant Gazebo as "Gazebo"
    participant Plugin as "FlightControllerPlugin"
    participant DigitalTwin as "Digital Twin Model"
    participant Sensors as "Sensor Plugins"
    
    Gazebo->>Plugin: Load(world, sdf)
    Plugin->>Plugin: ProcessSDF()
    Plugin->>Plugin: LoadVars()
    Plugin->>Plugin: ParseDigitalTwinSDF()
    Plugin->>DigitalTwin: LoadDigitalTwin()
    Plugin->>Sensors: Subscribe to IMU/ESC topics
    Plugin->>Plugin: InitState()
    Plugin->>Gazebo: world->SetPaused(true)
    Plugin->>Plugin: Start LoopThread()
```

The plugin performs several key initialization steps:

| Phase | Function | Purpose |
|-------|----------|---------|
| SDF Processing | `ProcessSDF()` | Parse plugin configuration parameters |
| Environment Loading | `LoadVars()` | Read environment variables for port and digital twin path |
| Digital Twin Parsing | `ParseDigitalTwinSDF()` | Extract aircraft configuration from SDF |
| Model Loading | `LoadDigitalTwin()` | Insert aircraft model into world and create constraints |
| Sensor Setup | Sensor subscriptions | Subscribe to IMU and ESC sensor topics |
| Communication | UDP socket binding | Bind to specified port for environment communication |

**Sources:** [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:155-199](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.hh:74-89]()

### Simulation Loop Management

The plugin manages the simulation through a dedicated thread that handles action reception, sensor synchronization, and state transmission:

```mermaid
graph TD
    LoopThread["LoopThread()"]
    ReceiveAction["ReceiveAction()"]
    CheckReset["Check world_control<br/>== RESET"]
    FlushSensors["FlushSensors()"]
    PublishMotors["Publish MotorCommand"]
    StepSim["world->Step(1)"]
    WaitSensors["WaitForSensorsThenSend()"]
    SendState["SendState()"]
    
    LoopThread --> ReceiveAction
    ReceiveAction --> CheckReset
    CheckReset -->|RESET| FlushSensors
    CheckReset -->|STEP| PublishMotors
    FlushSensors --> SendState
    PublishMotors --> StepSim
    StepSim --> WaitSensors
    WaitSensors --> SendState
    SendState --> ReceiveAction
```

The plugin implements precise sensor synchronization using a callback counting mechanism that ensures all expected sensor data is received before sending state back to the environment.

**Sources:** [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:593-651](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:677-701]()

### Environment Variables

The plugin relies on environment variables for configuration:

| Variable | Purpose | Default |
|----------|---------|---------|
| `GYMFC_SITL_PORT` | UDP communication port | 9002 |
| `GYMFC_DIGITAL_TWIN_SDF` | Path to aircraft SDF file | Required |

**Sources:** [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.hh:37-40](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:218-240]()

## World Configuration

The Gazebo world is configured through the `attitude.world` file, which defines the physics engine, training rig, and plugin loading:

### Physics Configuration

The world uses the DART physics engine with specific parameters optimized for flight control training:

```xml
<physics type="dart">
  <real_time_update_rate>0</real_time_update_rate>
  <max_step_size>0.001</max_step_size> 
</physics>
```

Key physics settings include:
- **Gravity disabled**: `<gravity>0 0 0</gravity>` to isolate attitude control
- **DART physics engine**: Provides deterministic and stable simulation
- **1ms step size**: High-frequency updates for responsive control
- **No real-time constraint**: Allows faster-than-real-time training

**Sources:** [gymfc/envs/assets/gazebo/worlds/attitude.world:5-17]()

### Training Rig Integration

The world includes the `attitude_control_training_rig` model that provides ball joint constraints for the aircraft:

```xml
<include>
  <uri>model://attitude_control_training_rig</uri>
</include>
```

The training rig constrains aircraft movement to rotation only, focusing training on attitude control while eliminating translational dynamics.

**Sources:** [gymfc/envs/assets/gazebo/worlds/attitude.world:45-47](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.hh:49]()

### Plugin Configuration

The `FlightControllerPlugin` is loaded as a world plugin with configuration parameters:

```xml
<plugin name="gymfc_plugin" filename="libFlightControllerPlugin.so">
  <connectionTimeoutMaxCount>5</connectionTimeoutMaxCount>
  <loopRate>1000.0</loopRate>
  <robotNamespace>gymfc</robotNamespace>
</plugin>
```

**Sources:** [gymfc/envs/assets/gazebo/worlds/attitude.world:50-54]()

## Communication Protocols

The plugin implements UDP-based communication using Protocol Buffers for message serialization:

### Message Flow

```mermaid
sequenceDiagram
    participant Env as "FlightControlEnv"
    participant Plugin as "FlightControllerPlugin"
    participant Gazebo as "Gazebo Sensors"
    
    Note over Env,Gazebo: Action Step
    Env->>Plugin: ActionPacket (UDP)
    Plugin->>Plugin: Parse motor commands
    Plugin->>Gazebo: Publish MotorCommand
    Plugin->>Gazebo: world->Step(1)
    
    Note over Env,Gazebo: Sensor Collection
    Gazebo->>Plugin: IMU data (callback)
    Gazebo->>Plugin: ESC data (callbacks)
    Plugin->>Plugin: WaitForSensorsThenSend()
    Plugin->>Env: StatePacket (UDP)
```

### Protocol Buffer Messages

The plugin handles several protobuf message types:

| Message Type | Direction | Content |
|-------------|-----------|---------|
| `Action` | Environment → Plugin | Motor commands, world control |
| `State` | Plugin → Environment | Sensor data, simulation time, status |
| `MotorCommand` | Plugin → Aircraft | Individual motor PWM values |
| `Imu` | Aircraft → Plugin | Angular velocity, acceleration, orientation |
| `EscSensor` | Aircraft → Plugin | Motor speed, temperature, current, voltage |

**Sources:** [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:61-66](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.hh:31-35]()

## Digital Twin Loading

The plugin dynamically loads aircraft models from SDF files specified via environment variables:

### Loading Process

```mermaid
graph TD
    ParseSDF["ParseDigitalTwinSDF()"]
    ReadFile["sdf::readFile()"]
    FindPlugin["Find AircraftConfigPlugin"]
    ExtractConfig["Extract motor count<br/>CoT reference<br/>sensor config"]
    LoadModel["LoadDigitalTwin()"]
    InsertModel["world->InsertModelSDF()"]
    WaitModel["Wait for model insertion"]
    CreateConstraint["Create ball joint constraint"]
    AttachAircraft["Attach to training rig"]
    
    ParseSDF --> ReadFile
    ReadFile --> FindPlugin
    FindPlugin --> ExtractConfig
    ExtractConfig --> LoadModel
    LoadModel --> InsertModel
    InsertModel --> WaitModel
    WaitModel --> CreateConstraint
    CreateConstraint --> AttachAircraft
```

The plugin extracts critical configuration from the digital twin's `AircraftConfigPlugin`:
- **Motor count**: Number of actuators for ESC sensor subscriptions
- **Center of thrust**: Reference point for ball joint attachment
- **Sensor configuration**: Which sensors (IMU, ESC, battery) are available

**Sources:** [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:366-440](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:441-543]()

### Constraint Creation

For DART physics, the plugin creates specialized ball joint constraints:

```cpp
// Create ball joint constraint with DART-specific implementation
dart::constraint::BallJointConstraintPtr mBallConstraint;
mBallConstraint = std::make_shared<dart::constraint::BallJointConstraint>(
    aircraftSkeleton->getBodyNode(centerOfThrustReferenceLink->GetName()), 
    location);
dartLink->DARTWorld()->getConstraintSolver()->addConstraint(mBallConstraint);
```

This provides precise constraint enforcement required for stable attitude control training.

**Sources:** [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:500-531]()

---

# Page: Gazebo Plugins

# Gazebo Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gymfc/envs/assets/gazebo/plugins/CMakeLists.txt](gymfc/envs/assets/gazebo/plugins/CMakeLists.txt)
- [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp](gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp)
- [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.hh](gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.hh)
- [gymfc/envs/assets/gazebo/plugins/README.md](gymfc/envs/assets/gazebo/plugins/README.md)
- [gymfc/envs/assets/gazebo/plugins/msgs/Float.proto](gymfc/envs/assets/gazebo/plugins/msgs/Float.proto)
- [gymfc/envs/assets/gazebo/plugins/msgs/Imu.proto](gymfc/envs/assets/gazebo/plugins/msgs/Imu.proto)

</details>



This document covers the C++ Gazebo plugins that enable GymFC's integration with the Gazebo simulator. These plugins handle communication between the Python training environment and the simulated aircraft, manage sensor data collection, and control motor commands within the simulation.

For information about world configuration and physics settings, see [World Configuration](#4.2). For details about aircraft model structure and SDF files, see [Aircraft Models](#4.3).

## Plugin Architecture Overview

GymFC uses two primary Gazebo plugins to create a bridge between the reinforcement learning environment and the physics simulation:

```mermaid
graph TB
    subgraph "GymFC Python Environment"
        FlightControlEnv["FlightControlEnv"]
        UDP_Client["UDP Client"]
    end
    
    subgraph "Gazebo World Plugin Layer"
        FlightControllerPlugin["FlightControllerPlugin"]
        WorldControl["World Stepping Control"]
        UDPServer["UDP Server"]
    end
    
    subgraph "Gazebo Model Plugin Layer" 
        AircraftConfigPlugin["AircraftConfigPlugin"]
        SensorSetup["Sensor Configuration"]
        MotorSetup["Motor Configuration"]
    end
    
    subgraph "Gazebo Transport Layer"
        CmdPub["Motor Command Publisher"]
        ImuSub["IMU Subscriber"]
        EscSub["ESC Subscribers"]
    end
    
    subgraph "Digital Twin Models"
        IMUSensor["IMU Sensors"]
        ESCSensors["ESC Sensors"] 
        Motors["Motor Models"]
    end
    
    FlightControlEnv --> UDP_Client
    UDP_Client <--> UDPServer
    UDPServer --> FlightControllerPlugin
    FlightControllerPlugin --> WorldControl
    FlightControllerPlugin --> CmdPub
    FlightControllerPlugin <-- ImuSub
    FlightControllerPlugin <-- EscSub
    
    AircraftConfigPlugin --> SensorSetup
    AircraftConfigPlugin --> MotorSetup
    
    CmdPub --> Motors
    IMUSensor --> ImuSub
    ESCSensors --> EscSub
    
    SensorSetup --> IMUSensor
    SensorSetup --> ESCSensors
    MotorSetup --> Motors
```

Sources: [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.hh:66-67](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:113]()

## FlightControllerPlugin

The `FlightControllerPlugin` is the primary world plugin that orchestrates the entire simulation-training loop. It inherits from Gazebo's `WorldPlugin` class and manages UDP communication, world stepping, and sensor data aggregation.

### Core Functionality

The plugin operates through several key mechanisms:

```mermaid
graph LR
    LoadPhase["Load Phase"]
    LoopThread["Main Loop Thread"]
    ActionReceive["ReceiveAction()"]
    WorldStep["world->Step(1)"]
    SensorWait["WaitForSensorsThenSend()"]
    StateTransmit["SendState()"]
    
    LoadPhase --> LoopThread
    LoopThread --> ActionReceive
    ActionReceive --> WorldStep
    WorldStep --> SensorWait
    SensorWait --> StateTransmit
    StateTransmit --> ActionReceive
```

**Load Phase:** The plugin initializes during `Load()` by:
- Parsing SDF configuration via `ProcessSDF()`
- Loading environment variables via `LoadVars()`
- Parsing the digital twin SDF via `ParseDigitalTwinSDF()`
- Setting up Gazebo transport subscriptions and publishers
- Spawning the main communication thread via `LoopThread()`

**Main Loop:** The `LoopThread()` continuously:
1. Receives action packets via UDP containing motor commands
2. Publishes motor commands to the digital twin
3. Steps the simulation world once
4. Waits for all sensor callbacks to complete
5. Transmits the aggregated state back via UDP

Sources: [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:155-199](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:593-651]()

### Communication Protocol

The plugin uses UDP sockets for low-latency communication with the Python environment:

```mermaid
sequenceDiagram
    participant Env as "FlightControlEnv"
    participant Plugin as "FlightControllerPlugin"
    participant World as "Gazebo World"
    participant Sensors as "Digital Twin Sensors"
    
    Env->>Plugin: "UDP ActionPacket"
    Note over Plugin: "action.ParseFromString()"
    Plugin->>World: "cmdPub->Publish(MotorCommand)"
    Plugin->>World: "world->Step(1)"
    World->>Sensors: "Trigger sensor callbacks"
    Sensors->>Plugin: "ImuCallback(), EscSensorCallback()"
    Note over Plugin: "WaitForSensorsThenSend()"
    Plugin->>Env: "UDP StatePacket"
    Note over Env: "state.ParseFromString()"
```

The UDP binding occurs on a configurable port specified by the `GYMFC_SITL_PORT` environment variable, defaulting to port 9002.

Sources: [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:218-231](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:735-766](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:769-780]()

### Sensor Callback Management

The plugin implements a callback counting mechanism to ensure all sensor data is collected before transmitting state:

```mermaid
graph TD
    ResetCount["ResetCallbackCount()"]
    StepWorld["world->Step(1)"]
    ImuCallback["ImuCallback()"]
    EscCallbacks["EscSensorCallback() x N"]
    CheckCount["sensorCallbackCount >= 0?"]
    SendState["SendState()"]
    
    ResetCount --> StepWorld
    StepWorld --> ImuCallback
    StepWorld --> EscCallbacks
    ImuCallback --> CheckCount
    EscCallbacks --> CheckCount
    CheckCount -->|No| CheckCount
    CheckCount -->|Yes| SendState
```

Each sensor type contributes to the callback count:
- IMU sensors: 1 callback
- ESC sensors: `numActuators` callbacks (one per motor)
- Battery sensors: 1 callback

Sources: [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:652-676](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:677-701]()

### Digital Twin Integration

The plugin dynamically loads aircraft models specified by the `GYMFC_DIGITAL_TWIN_SDF` environment variable. During the loading process, it:

1. Parses the digital twin SDF file to extract configuration
2. Identifies the required `AircraftConfigPlugin` within the model
3. Extracts motor count, sensor types, and center of thrust information
4. Dynamically inserts the model into the running world
5. Creates a ball joint constraint to attach the aircraft to the training rig

Sources: [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:366-440](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:441-543]()

## AircraftConfigPlugin

While not detailed in the provided source files, the `AircraftConfigPlugin` is referenced as a required model plugin that configures individual aircraft components. The `FlightControllerPlugin` searches for this plugin within digital twin models to extract configuration parameters.

The plugin filename is defined as `libAircraftConfigPlugin.so` and must be present in aircraft model SDF files for proper integration.

Sources: [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.hh:51](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:393-404]()

## Build System

The plugins use CMake for compilation and protobuf message generation:

### Dependencies

The build system requires:
- Gazebo >= 6.0
- Protobuf >= 2.5.0
- Standard C++ compilation tools

### Message Generation

The build process generates C++ classes from protobuf definitions:

| Message Type | Purpose |
|--------------|---------|
| `MotorCommand.proto` | Motor control signals from environment |
| `Imu.proto` | IMU sensor data structure |
| `EscSensor.proto` | ESC/motor sensor data structure |
| `State.proto` | Complete simulation state packet |
| `Action.proto` | Action packet from environment |

### Library Targets

The CMake configuration produces:
- `libFlightControllerPlugin.so` - Main world plugin
- `libAircraftConfigPlugin.so` - Aircraft configuration plugin  
- `libcontrol_msgs.so` - Motor command message library
- `libsensor_msgs.so` - Sensor message library

Sources: [gymfc/envs/assets/gazebo/plugins/CMakeLists.txt:1-74]()

## Protocol Buffer Messages

The plugins communicate using structured protobuf messages for type safety and cross-platform compatibility:

### IMU Message Structure

```mermaid
graph TD
    ImuMsg["Imu Message"]
    Orientation["orientation: Quaternion"]
    AngularVel["angular_velocity: Vector3d"]
    LinearAccel["linear_acceleration: Vector3d"]
    Timestamp["time_usec: int64"]
    Sequence["seq: int64"]
    
    ImuMsg --> Orientation
    ImuMsg --> AngularVel
    ImuMsg --> LinearAccel
    ImuMsg --> Timestamp
    ImuMsg --> Sequence
```

### State/Action Message Flow

The communication protocol uses two primary message types:
- **Action messages** contain motor commands and world control signals (reset, step)
- **State messages** contain aggregated sensor data, forces, and simulation time

The state message includes:
- IMU data (angular velocity, orientation, linear acceleration)
- ESC data per motor (speed, temperature, current, voltage, force, torque)
- Ball joint constraint forces
- Simulation timestamp
- Status codes for error handling

Sources: [gymfc/envs/assets/gazebo/plugins/msgs/Imu.proto:1-17](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:244-277](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:679-684]()

---

# Page: World Configuration

# World Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/demo/Dockerfile](docker/demo/Dockerfile)
- [examples/setup.py](examples/setup.py)
- [gymfc/envs/assets/gazebo/worlds/attitude.world](gymfc/envs/assets/gazebo/worlds/attitude.world)
- [gymfc/gymfc.ini](gymfc/gymfc.ini)
- [install_dependencies.sh](install_dependencies.sh)

</details>



This document explains the Gazebo world configuration system used by GymFC, specifically focusing on the `attitude.world` file and its role in setting up the simulation environment. This covers physics settings, plugin configuration, model loading, and environmental parameters that define the training environment.

For information about the Gazebo plugins themselves, see [Gazebo Plugins](#4.1). For details on aircraft models and training rigs, see [Aircraft Models](#4.3).

## Purpose and Overview

The world configuration defines the Gazebo simulation environment where reinforcement learning agents train flight controllers. The primary world file is `attitude.world`, which configures physics engines, loads necessary plugins, includes aircraft models, and sets environmental parameters like gravity and lighting.

The world configuration serves as the foundation for all GymFC simulations, providing a standardized environment that ensures consistent training conditions across different experiments.

## World File Structure

The `attitude.world` file follows the SDF (Simulation Description Format) specification and contains several key configuration sections:

### SDF Document Structure

```mermaid
graph TD
    SDF["sdf version='1.6'"] --> World["world name='default'"]
    World --> Gravity["gravity: 0 0 0"]
    World --> GUI["gui camera configuration"]
    World --> Physics["physics type='dart'"]
    World --> Lighting["Global light source"]
    World --> Models["Model inclusions"]
    World --> Plugins["Plugin configuration"]
    
    Physics --> RealTimeRate["real_time_update_rate: 0"]
    Physics --> StepSize["max_step_size: 0.001"]
    
    Models --> Sun["model://sun"]
    Models --> TrainingRig["model://attitude_control_training_rig"]
    
    Plugins --> FlightController["gymfc_plugin: libFlightControllerPlugin.so"]
```

Sources: [gymfc/envs/assets/gazebo/worlds/attitude.world:1-58]()

## Physics Configuration

The world configuration supports two physics engines with DART being the primary choice:

| Physics Engine | Status | Configuration |
|----------------|--------|---------------|
| DART | Active | Lines 14-17 |
| ODE | Commented | Lines 19-38 |

### DART Physics Settings

The DART physics engine is configured with specific parameters optimized for flight control simulation:

```mermaid
graph LR
    DART["physics type='dart'"] --> UpdateRate["real_time_update_rate: 0"]
    DART --> StepSize["max_step_size: 0.001"]
    
    UpdateRate --> Unlimited["Unlimited simulation speed"]
    StepSize --> Precision["1ms simulation precision"]
```

The `real_time_update_rate` of 0 allows the simulation to run as fast as possible, which is crucial for reinforcement learning training where real-time constraints are not necessary.

Sources: [gymfc/envs/assets/gazebo/worlds/attitude.world:14-17]()

### ODE Physics (Alternative)

The commented ODE physics configuration provides an alternative physics engine with different solver settings:

- Solver type: `quick`
- Iterations: `100`
- Contact parameters for collision handling
- Same timing parameters as DART

Sources: [gymfc/envs/assets/gazebo/worlds/attitude.world:20-37]()

## Environmental Settings

### Gravity Configuration

The world disables gravity to match specific experimental conditions:

```xml
<gravity>0 0 0</gravity>
```

This zero-gravity environment is noted as matching thesis work and is intended for attitude control training scenarios.

### Camera and GUI Settings

The GUI camera is positioned to provide an optimal view of the training environment:

- Position: `(-1, 0, 0.25)`
- Orientation: `(0, 0.2, 0)` radians

Sources: [gymfc/envs/assets/gazebo/worlds/attitude.world:5-12]()

## Model Inclusion

The world includes two essential models:

### Global Lighting

```xml
<include>
  <uri>model://sun</uri>
</include>
```

Provides standard lighting for the simulation environment.

### Training Rig

```xml
<include>
  <uri>model://attitude_control_training_rig</uri>
</include>
```

Loads the aircraft training rig model that contains the quadcopter and constraint system.

Sources: [gymfc/envs/assets/gazebo/worlds/attitude.world:41-47]()

## Plugin Configuration

The world loads the GymFC flight controller plugin with specific parameters:

```mermaid
graph TD
    Plugin["gymfc_plugin"] --> Filename["libFlightControllerPlugin.so"]
    Plugin --> Timeout["connectionTimeoutMaxCount: 5"]
    Plugin --> LoopRate["loopRate: 1000.0"]
    Plugin --> Namespace["robotNamespace: gymfc"]
    
    Timeout --> ConnectionRetry["5 retry attempts for UDP connection"]
    LoopRate --> SimFreq["1000 Hz simulation frequency"]
    Namespace --> TopicPrefix["'gymfc' prefix for Gazebo topics"]
```

### Plugin Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `connectionTimeoutMaxCount` | 5 | Maximum UDP connection retry attempts |
| `loopRate` | 1000.0 | Plugin execution frequency in Hz |
| `robotNamespace` | gymfc | Namespace for Gazebo topic isolation |

Sources: [gymfc/envs/assets/gazebo/worlds/attitude.world:50-54]()

## Integration with GymFC Configuration

The world configuration integrates with the broader GymFC system through the `gymfc.ini` configuration file:

```mermaid
graph LR
    GymfcIni["gymfc.ini"] --> WorldSetting["World = attitude.world"]
    WorldSetting --> WorldFile["attitude.world"]
    
    GymfcIni --> SetupFile["SetupFile = /usr/local/share/gazebo/setup.sh"]
    GymfcIni --> PortRanges["Port range configurations"]
    
    WorldFile --> GazeboLoad["Gazebo loads world"]
    SetupFile --> GazeboEnv["Gazebo environment setup"]
```

The `World = attitude.world` setting in the configuration file tells GymFC which world file to load when starting Gazebo simulations.

Sources: [gymfc/gymfc.ini:7]()

## System Integration Flow

The world configuration fits into the larger GymFC system as follows:

```mermaid
sequenceDiagram
    participant Env as "FlightControlEnv"
    participant Config as "gymfc.ini"
    participant Gazebo as "Gazebo Simulator"
    participant World as "attitude.world"
    participant Plugin as "FlightControllerPlugin"
    
    Env->>Config: "Read world configuration"
    Config->>Env: "World = attitude.world"
    Env->>Gazebo: "Launch with world file"
    Gazebo->>World: "Parse SDF configuration"
    World->>Gazebo: "Configure physics (DART)"
    World->>Gazebo: "Load models (training rig)"
    World->>Plugin: "Initialize gymfc_plugin"
    Plugin->>Env: "Establish UDP connection"
```

This sequence shows how the world configuration is loaded and integrated into the simulation environment during GymFC initialization.

Sources: [gymfc/envs/assets/gazebo/worlds/attitude.world:1-58](), [gymfc/gymfc.ini:7]()

---

# Page: Aircraft Models

# Aircraft Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.config](gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.config)
- [gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.sdf](gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.sdf)

</details>



This document covers the aircraft model system in GymFC's Gazebo integration, including the SDF file structure, training rig architecture, and procedures for creating custom aircraft models. For information about the broader digital twin concept and system integration, see [Digital Twin System](#3.2). For details about how these models are loaded and configured by Gazebo plugins, see [Gazebo Plugins](#4.1).

## Overview

Aircraft models in GymFC are defined using Gazebo's SDF (Simulation Description Format) files that specify the physical properties, joints, and sensor configurations of vehicles used in flight control training. The primary model is the `attitude_control_training_rig`, which provides a constrained environment for training attitude controllers without the complexity of full 6-DOF flight dynamics.

## SDF Model Structure

The aircraft models follow Gazebo's standard SDF format with specific conventions for GymFC integration. The core structure consists of model definitions, links, joints, and plugin configurations.

### Training Rig Model Structure

```mermaid
graph TD
    subgraph "SDF Model Definition"
        ModelSDF["model.sdf<br/>SDF File Definition"]
        ModelConfig["model.config<br/>Metadata & Dependencies"]
    end
    
    subgraph "Model Components"
        ModelElement["&lt;model name='attitude_control_training_rig'&gt;"]
        PivotLink["&lt;link name='pivot'&gt;"]
        BaseJoint["&lt;joint name='base_joint' type='fixed'&gt;"]
        WindEnable["&lt;enable_wind&gt;true&lt;/enable_wind&gt;"]
    end
    
    subgraph "World Integration"
        WorldParent["&lt;parent&gt;world&lt;/parent&gt;"]
        PivotChild["&lt;child&gt;pivot&lt;/child&gt;"]
        FixedPose["&lt;pose&gt;0 0 0 0 0 0&lt;/pose&gt;"]
    end
    
    subgraph "Dependencies"
        XquadDemo["model://xquad_demo<br/>Base Aircraft Model"]
        LiftDragPlugin["LiftDragPlugin<br/>Aerodynamics"]
        QuadcopterWorldPlugin["QuadcopterWorldPlugin<br/>Control Interface"]
    end
    
    ModelSDF --> ModelElement
    ModelConfig --> XquadDemo
    
    ModelElement --> PivotLink
    ModelElement --> BaseJoint
    ModelElement --> WindEnable
    
    BaseJoint --> WorldParent
    BaseJoint --> PivotChild
    BaseJoint --> FixedPose
    
    ModelConfig --> LiftDragPlugin
    ModelConfig --> QuadcopterWorldPlugin
```

**SDF Model Component Mapping**

Sources: [gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.sdf:1-39](), [gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.config:1-26]()

## Training Rig Architecture

The `attitude_control_training_rig` implements a ball-joint constraint system that restricts the aircraft to attitude-only movements while preventing translation. This design allows training of attitude controllers without the complexity of position control.

### Joint Configuration

```mermaid
graph LR
    subgraph "Joint Hierarchy"
        World["world<br/>Gazebo World Frame"]
        Pivot["pivot<br/>Fixed Link"]
        Aircraft["Aircraft<br/>(xquad_demo dependency)"]
    end
    
    subgraph "Joint Types"
        BaseJoint["base_joint<br/>type='fixed'<br/>parent=world<br/>child=pivot"]
        BallJoint["Ball Joint<br/>(Implicit via dependency)<br/>Attitude Control Only"]
    end
    
    subgraph "Constraint Effects"
        AttitudeOnly["Attitude Control<br/>Roll, Pitch, Yaw"]
        NoTranslation["No Translation<br/>X, Y, Z Fixed"]
        CenterConstraint["Center of Rotation<br/>Fixed to World Origin"]
    end
    
    World --> BaseJoint
    BaseJoint --> Pivot
    Pivot --> BallJoint
    BallJoint --> Aircraft
    
    BallJoint --> AttitudeOnly
    BallJoint --> NoTranslation
    BaseJoint --> CenterConstraint
```

**Training Rig Joint Configuration**

The fixed joint at [gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.sdf:32-36]() creates an immovable pivot point. The comment at [gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.sdf:27-31]() explains the design limitation where ball joints cannot be created directly to the world programmatically.

Sources: [gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.sdf:32-36](), [gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.sdf:27-31]()

## Model Configuration System

The `model.config` file provides metadata and dependency management for aircraft models. This configuration system enables modular aircraft design where base models can be extended with specific training configurations.

| Configuration Element | Purpose | Example Value |
|----------------------|---------|---------------|
| `<name>` | Model display name | "Attitude control" |
| `<version>` | Model version | "1.0" |
| `<sdf>` | SDF file reference | "model.sdf" |
| `<author>` | Model creator | "Wil Koch" |
| `<depend><model><uri>` | Base model dependency | "model://xquad_demo" |

### Dependency Resolution

The dependency system at [gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.config:20-25]() references the `xquad_demo` base model, which provides the actual quadcopter geometry, mass properties, and plugin configurations. The training rig model extends this base with constraint joints.

Sources: [gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.config:3-6](), [gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.config:20-25]()

## Plugin Integration

Aircraft models integrate with GymFC through specific Gazebo plugins mentioned in the model description. The `LiftDragPlugin` provides aerodynamic forces while the `QuadcopterWorldPlugin` handles communication with the flight control environment.

### Plugin Configuration Flow

```mermaid
sequenceDiagram
    participant ModelConfig as "model.config"
    participant GazeboLoader as "Gazebo Model Loader"
    participant SDF as "model.sdf"
    participant Plugins as "Gazebo Plugins"
    participant GymFC as "FlightControlEnv"
    
    ModelConfig->>GazeboLoader: "Load model dependencies"
    GazeboLoader->>SDF: "Parse SDF structure"
    SDF->>Plugins: "Initialize LiftDragPlugin"
    SDF->>Plugins: "Initialize QuadcopterWorldPlugin"
    Plugins->>GymFC: "Establish UDP communication"
    
    Note over ModelConfig,GymFC: Model becomes available for training
```

**Plugin Loading and Communication Setup**

The plugins referenced in [gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.config:17-18]() establish the interface between the aircraft model and the GymFC training environment.

Sources: [gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.config:17-18]()

## Creating Custom Aircraft Models

Custom aircraft models follow the same structure as the training rig but can implement different constraint systems or aircraft geometries. The key requirements are:

1. **SDF Structure**: Valid Gazebo SDF with required plugins
2. **Model Configuration**: Proper `model.config` with dependencies
3. **Plugin Compatibility**: Integration with GymFC's communication plugins
4. **Constraint Design**: Appropriate joint configurations for training objectives

### Directory Structure

Custom models should be placed in the `gymfc/envs/assets/gazebo/models/` directory following the pattern:
```
custom_model_name/
├── model.sdf
└── model.config
```

The model can then be referenced in Gazebo worlds and loaded by the GymFC environment system.

Sources: [gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.sdf:1-39](), [gymfc/envs/assets/gazebo/models/attitude_control_training_rig/model.config:1-26]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gymfc_nf/envs/base.py](examples/gymfc_nf/envs/base.py)
- [gymfc/__init__.py](gymfc/__init__.py)
- [gymfc/envs/__init__.py](gymfc/envs/__init__.py)

</details>



This document covers the reinforcement learning environment system in GymFC, which provides the interface between RL agents and flight control simulation. Environments define how agents interact with quadcopter dynamics, including action spaces, observation spaces, reward functions, and episode management.

For information about the underlying simulation interface, see [FlightControlEnv](#3.1). For training examples using these environments, see [Training and Examples](#6).

## Environment Architecture

The GymFC environment system follows a layered architecture that bridges OpenAI Gym interfaces with flight control simulation:

```mermaid
graph TB
    subgraph "RL Agent Layer"
        Agent["RL Agent<br/>(PPO, etc.)"]
    end
    
    subgraph "OpenAI Gym Interface"
        GymEnv["gym.Env<br/>Standard Interface"]
        ActionSpace["action_space<br/>Box(-1,1)^4"]
        ObsSpace["observation_space<br/>Box(-inf,inf)"]
    end
    
    subgraph "GymFC Environment Layer"
        BaseEnv["BaseEnv<br/>examples/gymfc_nf/envs/base.py"]
        CustomEnvs["Custom Environments<br/>(User Implementations)"]
    end
    
    subgraph "Flight Control Interface"
        FlightControlEnv["FlightControlEnv<br/>gymfc.envs.fc_env"]
        StepSim["step_sim()"]
        ActionToControl["action_to_control_signal()"]
    end
    
    subgraph "Simulation Backend"
        GazeboSim["Gazebo Simulation<br/>+ Plugins"]
    end
    
    Agent --> GymEnv
    GymEnv --> ActionSpace
    GymEnv --> ObsSpace
    GymEnv --> BaseEnv
    
    BaseEnv --> CustomEnvs
    BaseEnv --> FlightControlEnv
    
    FlightControlEnv --> StepSim
    FlightControlEnv --> ActionToControl
    FlightControlEnv --> GazeboSim
    
    CustomEnvs -.-> "compute_reward()"
    CustomEnvs -.-> "update_setpoint()"
```

**Environment Hierarchy Overview**

Sources: [examples/gymfc_nf/envs/base.py:9-65](), [gymfc/envs/__init__.py:1-6]()

## Base Environment Classes

The environment system is built on a hierarchy of base classes that provide increasing levels of functionality:

| Class | Location | Purpose |
|-------|----------|---------|
| `gym.Env` | OpenAI Gym | Standard RL environment interface |
| `FlightControlEnv` | `gymfc.envs.fc_env` | Flight control simulation interface |
| `BaseEnv` | `examples/gymfc_nf/envs/base.py` | Complete environment foundation |

### BaseEnv Implementation

The `BaseEnv` class provides a complete environment implementation that custom environments can extend:

```mermaid
classDiagram
    class BaseEnv {
        +max_sim_time: float
        +state_fn: function
        +action_space: Box
        +observation_space: Box
        +np_random: RandomState
        +sample_noise: function
        +step_callback: function
        
        +__init__(max_sim_time, state_fn)
        +set_aircraft_model(model)
        +step(action) state, reward, done, info
        +reset() state
        +seed(seed) [seed]
        +action_to_control_signal(action, action_low, action_high)
        +compute_reward()* float
        +update_setpoint()*
    }
    
    class FlightControlEnv {
        +step_sim(control_signal)
        +reset()
        +aircraft_config: str
    }
    
    class gym_Env {
        +action_space: Space
        +observation_space: Space
        +step(action)
        +reset()
        +seed(seed)
    }
    
    BaseEnv --|> FlightControlEnv
    BaseEnv --|> gym_Env
    
    note for BaseEnv "Abstract methods marked with *\nmust be implemented by subclasses"
```

**Core Environment Class Structure**

Sources: [examples/gymfc_nf/envs/base.py:9-42](), [examples/gymfc_nf/envs/base.py:67-105]()

## Environment Interface

### Action and Observation Spaces

The `BaseEnv` defines standard action and observation spaces for flight control:

**Action Space**
- Type: `Box(-1, 1, shape=(4,), dtype=float32)`
- Represents normalized motor commands for roll, pitch, yaw, and thrust
- Values are converted to motor control signals via `action_to_control_signal()`

**Observation Space**  
- Type: `Box(-inf, inf, shape=(n,), dtype=float32)`
- Dimensionality determined by the `state_fn` function
- Typically includes angular velocity errors, control outputs, and sensor data

Sources: [examples/gymfc_nf/envs/base.py:37-41]()

### Step Cycle Implementation

The environment step cycle follows this sequence:

```mermaid
sequenceDiagram
    participant Agent
    participant BaseEnv
    participant FlightControlEnv
    participant Simulation
    
    Agent->>BaseEnv: "step(action)"
    BaseEnv->>BaseEnv: "action_to_control_signal()"
    BaseEnv->>FlightControlEnv: "step_sim(control_signal)"
    FlightControlEnv->>Simulation: "Send control commands"
    Simulation->>FlightControlEnv: "Return sensor data"
    FlightControlEnv->>BaseEnv: "obs (IMU data)"
    BaseEnv->>BaseEnv: "apply sample_noise()"
    BaseEnv->>BaseEnv: "compute_reward()"
    BaseEnv->>BaseEnv: "update_setpoint()"
    BaseEnv->>BaseEnv: "state_fn(self)"
    BaseEnv->>Agent: "state, reward, done, info"
```

**Environment Step Processing Flow**

Sources: [examples/gymfc_nf/envs/base.py:67-105]()

## Environment Lifecycle

### Initialization and Configuration

Environment initialization requires several steps:

1. **Base Initialization**: Set simulation parameters and state function
2. **Aircraft Model**: Call `set_aircraft_model()` with SDF path
3. **Seeding**: Call `seed()` to initialize random number generator
4. **Reset**: Call `reset()` to start first episode

```mermaid
graph LR
    Create["BaseEnv()"] --> SetModel["set_aircraft_model()"]
    SetModel --> Seed["seed()"]
    Seed --> Reset["reset()"]
    Reset --> Ready["Ready for Training"]
    
    Create --> StateFunc["state_fn parameter"]
    Create --> MaxTime["max_sim_time parameter"]
```

**Environment Setup Sequence**

Sources: [examples/gymfc_nf/envs/base.py:10-34](), [examples/gymfc_nf/envs/base.py:52-65]()

### State Management

The environment maintains several key state variables:

| Variable | Purpose | Source |
|----------|---------|---------|
| `angular_rate_sp` | Target angular velocity setpoint | `update_setpoint()` |
| `angular_rate` | Measured angular velocity (with noise) | IMU + `sample_noise()` |
| `true_error` | Actual error without noise | For reward computation |
| `measured_error` | Error with sensor noise | For agent observation |
| `y` | Current control outputs | `action_to_control_signal()` |

Sources: [examples/gymfc_nf/envs/base.py:118-142](), [examples/gymfc_nf/envs/base.py:84-88]()

## Custom Environment Development

To create custom environments, inherit from `BaseEnv` and implement the abstract methods:

### Required Implementations

**`compute_reward()`**: Calculate reward based on current state
- Access `self.true_error` for unnoised error measurements
- Access `self.measured_error` for noisy measurements  
- Access `self.y` for current control outputs
- Return float reward value

**`update_setpoint()`**: Generate next angular velocity target
- Modify `self.angular_rate_sp` with new setpoint
- Called after each step to advance episode progression
- Use `self.np_random` for consistent random sampling

### Extension Points

The `BaseEnv` provides several extension mechanisms:

- **`state_fn`**: Custom function defining observation vector
- **`sample_noise`**: Function for sensor noise simulation
- **`step_callback`**: Callback for custom step processing
- **`max_sim_time`**: Episode duration configuration

Sources: [examples/gymfc_nf/envs/base.py:154-159](), [examples/gymfc_nf/envs/base.py:46-50]()

### Domain Randomization Support

The environment supports domain randomization through the `sample_noise` function:

```mermaid
graph TB
    IMUData["IMU Angular Velocity<br/>imu_angular_velocity_rpy"] --> NoiseFunc["sample_noise(self)"]
    NoiseFunc --> MeasuredRate["angular_rate<br/>(with noise)"]
    MeasuredRate --> MeasuredError["measured_error<br/>(for agent)"]
    
    IMUData --> TrueError["true_error<br/>(for rewards)"]
    
    subgraph "Noise Function Interface"
        SampleNoise["sample_noise = lambda self: noise_vector"]
    end
```

**Sensor Noise Application Pipeline**

Sources: [examples/gymfc_nf/envs/base.py:84-87](), [examples/gymfc_nf/envs/base.py:46]()

---

# Page: Base Environments

# Base Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gymfc_nf/envs/base.py](examples/gymfc_nf/envs/base.py)
- [examples/gymfc_nf/envs/rewards.py](examples/gymfc_nf/envs/rewards.py)

</details>



This document covers the foundational environment classes that provide the core structure for all GymFC reinforcement learning environments. These base classes establish the interface between RL agents and the flight control simulation, handling communication with Gazebo and providing extensible frameworks for reward computation and setpoint generation.

For information about specific environment implementations that build upon these base classes, see [Specific Environments](#5.2). For details about the underlying flight control simulation interface, see [FlightControlEnv](#3.1).

## Environment Class Hierarchy

The base environment system follows a hierarchical design where each layer adds specific functionality:

```mermaid
classDiagram
    class FlightControlEnv {
        +step_sim(action)
        +reset()
        +aircraft_config
        +sim_time
        +imu_angular_velocity_rpy
    }
    
    class BaseEnv {
        +step(action)
        +reset()
        +seed(seed)
        +action_to_control_signal()
        +compute_reward()* 
        +update_setpoint()*
        +state_fn
        +max_sim_time
        +action_space
        +observation_space
    }
    
    class RewardEnv {
        +compute_reward()
        +doing_nothing_penalty()
        +oversaturation()
        +overshoot()
        +prev_shaping
        +ind_rewards
    }
    
    class SpecificEnvironments {
        +update_setpoint()
        +custom logic
    }
    
    FlightControlEnv <|-- BaseEnv
    BaseEnv <|-- RewardEnv
    RewardEnv <|-- SpecificEnvironments
    
    note for BaseEnv "Abstract base class\nDefines core interface"
    note for RewardEnv "Implements reward function\nfor RL training"
    note for SpecificEnvironments "ContinuousEnv, RampEnv, etc."
```

**Sources:** [examples/gymfc_nf/envs/base.py:9-160](), [examples/gymfc_nf/envs/rewards.py:6-144]()

## BaseEnv Class

The `BaseEnv` class serves as the abstract foundation for all GymFC environments, providing core functionality while requiring derived classes to implement domain-specific logic.

### Core Responsibilities

| Responsibility | Implementation | 
|----------------|----------------|
| Action/Observation Spaces | Defines 4-element continuous action space [-1,1] and configurable observation space |
| Simulation Interface | Coordinates with FlightControlEnv for simulation stepping and state retrieval |
| State Management | Tracks angular rates, errors, control outputs, and simulation time |
| Action Processing | Converts agent actions to motor control signals |
| Episode Management | Handles reset, seeding, and termination conditions |

### Key Methods and Properties

```mermaid
graph TD
    subgraph "BaseEnv Interface"
        step["step(action)"] --> process["action_to_control_signal()"]
        process --> sim["step_sim(y)"]
        sim --> reward["compute_reward()*"]
        reward --> setpoint["update_setpoint()*"]
        setpoint --> state["state_fn(self)"]
        
        reset["reset()"] --> init["_init()"]
        init --> super_reset["super().reset()"]
        
        seed["seed(seed)"] --> np_random["self.np_random"]
    end
    
    subgraph "Required Implementations"
        compute_reward_impl["compute_reward()"]
        update_setpoint_impl["update_setpoint()"]
    end
    
    reward -.-> compute_reward_impl
    setpoint -.-> update_setpoint_impl
    
    note1["* = Abstract method"]
```

**Sources:** [examples/gymfc_nf/envs/base.py:67-105](), [examples/gymfc_nf/envs/base.py:154-159]()

### Action-to-Control Signal Conversion

The `action_to_control_signal()` method performs critical scaling from agent output to motor commands:

```mermaid
flowchart LR
    agent_action["Agent Action<br/>[-1, 1] range"] --> clip["np.clip()"] 
    clip --> scale["Linear scaling"] 
    scale --> motor_cmd["Motor Command<br/>[0, 1] range"]
    
    subgraph "Scaling Formula"
        formula["y = ((y_high - y_low) * (ac - action_low) / (action_high - action_low)) + y_low"]
    end
    
    scale --> formula
```

**Sources:** [examples/gymfc_nf/envs/base.py:107-116](), [examples/gymfc_nf/envs/base.py:79]()

### State Tracking

The BaseEnv maintains comprehensive state information for both agent observation and reward computation:

| State Variable | Purpose | Noise Applied |
|----------------|---------|---------------|
| `angular_rate` | Agent observation | Yes (domain randomization) |
| `imu_angular_velocity_rpy` | Ground truth from simulation | No |
| `measured_error` | Agent input (setpoint - noisy measurement) | Yes |
| `true_error` | Reward computation (setpoint - true measurement) | No |
| `y` | Current motor commands | No |
| `last_y` | Previous motor commands (for oscillation detection) | No |

**Sources:** [examples/gymfc_nf/envs/base.py:84-87](), [examples/gymfc_nf/envs/base.py:118-143]()

## RewardEnv Class

The `RewardEnv` class extends `BaseEnv` with a sophisticated reward function designed specifically for flight controller training.

### Reward Components

```mermaid
graph TD
    subgraph "Reward Calculation"
        reward["Total Reward"] --> sum["np.sum(rewards)"]
        
        sum --> osc["Oscillation Penalty<br/>-1000 * max(|y - last_y|)"]
        sum --> min_y["Minimum Output Reward<br/>max_min_y_reward * efficiency * inband"]
        sum --> track["Tracking Penalty<br/>shaping - prev_shaping"]
        sum --> sat["Saturation Penalty<br/>-1e9 * oversaturation"]
        sum --> idle["Idle Penalty<br/>doing_nothing_penalty()"]
    end
    
    subgraph "Penalty Details"
        osc_detail["Prevents motor<br/>command oscillations"]
        efficiency["Rewards low<br/>power usage"]
        tracking["Shaped reward for<br/>angular rate tracking"]
        saturation["Prevents control<br/>output saturation"]
        nothing["Prevents agent<br/>from ignoring setpoints"]
    end
    
    osc --> osc_detail
    min_y --> efficiency
    track --> tracking
    sat --> saturation
    idle --> nothing
```

**Sources:** [examples/gymfc_nf/envs/rewards.py:33-77]()

### Reward Function Design Philosophy

The reward function addresses key challenges in flight controller synthesis:

1. **Stability**: Oscillation penalties discourage high-frequency control outputs
2. **Efficiency**: Rewards for minimal motor usage while maintaining performance
3. **Tracking**: Shaped rewards for angular velocity setpoint following
4. **Robustness**: Penalties for control saturation and non-responsive behavior

**Sources:** [examples/gymfc_nf/envs/rewards.py:17-19](), [examples/gymfc_nf/envs/rewards.py:44-56]()

### Error Band and Performance Thresholds

```mermaid
flowchart TD
    setpoint["Angular Rate Setpoint"] --> threshold["Error Threshold<br/>max(|sp| * 0.1, 5 deg/s)"]
    
    current["Current Rate"] --> error["True Error<br/>|sp - current|"]
    
    threshold --> compare["error <= threshold"]
    error --> compare
    
    compare -->|true| inband["In Band<br/>Eligible for min_y_reward"]
    compare -->|false| outband["Out of Band<br/>No efficiency reward"]
    
    inband --> efficiency["Efficiency Reward<br/>Based on motor usage"]
```

**Sources:** [examples/gymfc_nf/envs/rewards.py:48-49]()

## Extension Points for Custom Environments

The base environment classes provide clear extension points for implementing domain-specific behavior:

### Required Implementations

| Method | Purpose | Typical Implementation |
|--------|---------|----------------------|
| `compute_reward()` | Calculate step reward | Error-based penalties, performance bonuses |
| `update_setpoint()` | Generate next angular rate target | Step functions, ramps, sinusoids, random walks |

### Optional Customizations

| Component | Customization Point | Example Use Cases |
|-----------|-------------------|-------------------|
| `state_fn` | Define agent observation | Add additional sensors, filter noise |
| `sample_noise` | IMU noise model | Domain randomization, sensor modeling |
| `step_callback` | Post-step processing | Logging, visualization, analysis |

**Sources:** [examples/gymfc_nf/envs/base.py:22-24](), [examples/gymfc_nf/envs/base.py:46](), [examples/gymfc_nf/envs/base.py:49-50]()

## Data Flow Through Base Environments

```mermaid
sequenceDiagram
    participant Agent
    participant BaseEnv
    participant RewardEnv
    participant FlightControlEnv
    participant Gazebo
    
    Agent->>BaseEnv: action
    BaseEnv->>BaseEnv: action_to_control_signal()
    BaseEnv->>FlightControlEnv: step_sim(y)
    FlightControlEnv->>Gazebo: UDP motor commands
    Gazebo-->>FlightControlEnv: sensor data
    FlightControlEnv-->>BaseEnv: observation
    BaseEnv->>BaseEnv: apply noise
    BaseEnv->>RewardEnv: compute_reward()
    RewardEnv-->>BaseEnv: reward value
    BaseEnv->>BaseEnv: update_setpoint()
    BaseEnv->>BaseEnv: state_fn()
    BaseEnv-->>Agent: obs, reward, done, info
```

**Sources:** [examples/gymfc_nf/envs/base.py:67-105]()

---

# Page: Specific Environments

# Specific Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gymfc_nf/envs/continuous.py](examples/gymfc_nf/envs/continuous.py)
- [examples/gymfc_nf/envs/delta.py](examples/gymfc_nf/envs/delta.py)
- [examples/gymfc_nf/envs/ramp.py](examples/gymfc_nf/envs/ramp.py)
- [examples/gymfc_nf/envs/reference.py](examples/gymfc_nf/envs/reference.py)
- [gymfc/__init__.py](gymfc/__init__.py)
- [gymfc/envs/__init__.py](gymfc/envs/__init__.py)

</details>



This document covers the concrete environment implementations available in GymFC for training neural flight controllers. These environments extend the base environment classes to provide specific training scenarios and reward structures. For information about the foundational environment classes, see [Base Environments](#5.1).

## Overview

GymFC provides several specific environment implementations that researchers can use for different training objectives. These environments are located in the `examples/gymfc_nf/envs/` directory and extend the base classes with concrete setpoint generation, reward functions, and state representations.

**Environment Inheritance Hierarchy**

```mermaid
graph TD
    FlightControlEnv["FlightControlEnv<br/>(Base Class)"]
    RewardEnv["RewardEnv<br/>(Base Class)"]
    
    ContinuousEnv["ContinuousEnv<br/>Continuous setpoint generation"]
    RampEnv["RampEnv<br/>Ramp signal tracking"]
    RampErrDeltaErrEnv["RampErrDeltaErrEnv<br/>Error + delta error state"]
    DeltaEnv["DeltaEnv<br/>Delta action space"]
    ReferenceModel["ReferenceModel<br/>Reference model tracking"]
    
    FlightControlEnv --> RewardEnv
    RewardEnv --> ContinuousEnv
    RewardEnv --> RampEnv
    ContinuousEnv --> DeltaEnv
    RampEnv --> RampErrDeltaErrEnv
    FlightControlEnv --> ReferenceModel
    
    style ContinuousEnv fill:#e1f5fe
    style RampEnv fill:#f3e5f5
    style DeltaEnv fill:#fff3e0
    style ReferenceModel fill:#e8f5e8
```

Sources: [examples/gymfc_nf/envs/continuous.py:10](), [examples/gymfc_nf/envs/ramp.py:10](), [examples/gymfc_nf/envs/delta.py:12](), [examples/gymfc_nf/envs/reference.py:9]()

## ContinuousEnv

The `ContinuousEnv` class provides continuous setpoint generation for realistic flight training scenarios.

### Core Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| Continuous setpoints | Generates new angular velocity targets at regular intervals | `setpoint_generator()` method |
| Pulse timing | Configurable pulse width for setpoint changes | `pulse_width` parameter |
| Random targets | Samples targets from configurable range | `sample_target()` method |
| Realistic training | Simulates random orientation maneuvers | Random target generation |

### Key Methods and Parameters

```mermaid
graph LR
    ContinuousEnv["ContinuousEnv"]
    
    subgraph "Configuration"
        max_rate["max_rate: 800<br/>Maximum angular rate"]
        pulse_width["pulse_width: 2<br/>Setpoint change interval"]
        max_sim_time["max_sim_time: 60<br/>Episode duration"]
    end
    
    subgraph "Core Methods"
        setpoint_generator["setpoint_generator()<br/>Generate new targets"]
        sample_target["sample_target()<br/>Random velocity sampling"]
        step["step(action)<br/>Environment stepping"]
        reset["reset()<br/>Episode reset"]
    end
    
    ContinuousEnv --> max_rate
    ContinuousEnv --> pulse_width
    ContinuousEnv --> max_sim_time
    ContinuousEnv --> setpoint_generator
    ContinuousEnv --> sample_target
    ContinuousEnv --> step
    ContinuousEnv --> reset
```

The `setpoint_generator()` method manages timing and target transitions:

```python
# Key logic from setpoint_generator()
if self.sim_time > self.next_pulse_time:
    self.angular_rate_sp = self.sample_target()
    self.next_pulse_time += self.pulse_width
```

Sources: [examples/gymfc_nf/envs/continuous.py:10-79]()

## RampEnv

The `RampEnv` class implements ramp signal tracking for systematic controller evaluation.

### Ramp Signal Generation

The environment generates rising and falling ramp signals to test controller response to continuous rate changes.

**Ramp Signal Flow**

```mermaid
sequenceDiagram
    participant Env as "RampEnv"
    participant Generator as "command_generator()"
    participant Target as "omega_target"
    
    Note over Env,Target: Episode Start
    Env->>Generator: step() called
    Generator->>Generator: Check sim_time vs step_width
    
    alt Rising Phase (sim_time < step_width)
        Generator->>Target: omega_target += ep_command_delta
    else Falling Phase (sim_time > step_width)
        Generator->>Generator: ep_command_delta *= -1
        Generator->>Target: omega_target += ep_command_delta (now negative)
        Generator->>Generator: rising = False
    end
    
    Generator->>Env: Updated omega_target
```

### RampErrDeltaErrEnv Variant

The `RampErrDeltaErrEnv` extends `RampEnv` with enhanced state representation including error deltas:

| State Component | Description | Calculation |
|----------------|-------------|-------------|
| Error (radians) | Current angular velocity error | `map(math.radians, self.measured_error)` |
| Error Delta | Rate of error change | `err_rad - last_err_rad` |

Sources: [examples/gymfc_nf/envs/ramp.py:10-93]()

## DeltaEnv

The `DeltaEnv` addresses high-frequency oscillations by constraining action changes through delta control.

### Delta Action Mapping

Instead of absolute control outputs, agents provide delta changes to previous outputs:

**Delta Action Processing**

```mermaid
graph TD
    action["Agent Action<br/>[-1, 1]"]
    
    subgraph "Action Mapping"
        dead_zone["Dead Zone<br/>-0.5 < a < 0.5<br/>delta = 0"]
        negative["Negative Zone<br/>a <= -0.5<br/>delta = -max_delta"]
        positive["Positive Zone<br/>a >= 0.5<br/>delta = +max_delta"]
    end
    
    subgraph "Output Update"
        clip["np.clip(y + delta, 0, 1)"]
        output["Control Output y"]
    end
    
    action --> dead_zone
    action --> negative 
    action --> positive
    
    dead_zone --> clip
    negative --> clip
    positive --> clip
    clip --> output
```

### Key Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `max_delta` | 0.1 | Maximum change per step |
| `state_memory_size` | 1 | State history length |
| `pulse_width` | 2 | Setpoint duration |

### Oscillation Reduction

The delta constraint reduces control oscillations by limiting how much the output can change between steps, trading off flight envelope for stability.

Sources: [examples/gymfc_nf/envs/delta.py:12-170]()

## ReferenceModel

The `ReferenceModel` environment implements sophisticated reference tracking with frequency domain analysis.

### Reference Generation

Uses exponential functions to generate smooth reference trajectories:

```python
# Reference calculation
ref_r = self.last_omega_target[0]*np.exp(-relative_step/self.tau) + \
        self.omega_target[0] * (1 - np.exp(-relative_step/self.tau))
```

### Advanced Reward Structure

**Reward Components Analysis**

```mermaid
graph TB
    subgraph "Reward Components"
        ref_error["Reference Error<br/>-sum(ref_error^2)"]
        oscillation["Oscillation Penalty<br/>FFT analysis > 1Hz"]
        overshoot["Overshoot Detection<br/>Target validation"]
    end
    
    subgraph "Analysis Methods"
        fft["oscillation_penalty()<br/>FFT on angular rates"]
        motor_fft["oscillation_u_penalty()<br/>FFT on motor commands"]
        target_check["is_target_reached()<br/>Threshold validation"]
    end
    
    ref_error --> fft
    oscillation --> motor_fft
    overshoot --> target_check
```

### Frequency Domain Analysis

The environment includes sophisticated oscillation detection:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `oscillation_penalty()` | Penalize high-frequency content in rates | FFT analysis with 1Hz cutoff |
| `oscillation_u_penalty()` | Penalize high-frequency motor commands | FFT analysis of control outputs |
| `is_target_reached()` | Validate target achievement | Threshold-based validation |

Sources: [examples/gymfc_nf/envs/reference.py:9-391]()

## Environment Selection Guide

**Training Scenario Mapping**

```mermaid
graph LR
    subgraph "Training Objectives"
        basic["Basic Rate Control"]
        realistic["Realistic Scenarios"]
        smooth["Smooth Control"]
        analysis["Controller Analysis"]
    end
    
    subgraph "Environment Choice"
        RampEnv["RampEnv<br/>Systematic testing"]
        ContinuousEnv["ContinuousEnv<br/>Random maneuvers"]
        DeltaEnv["DeltaEnv<br/>Constrained changes"]
        ReferenceModel["ReferenceModel<br/>Advanced analysis"]
    end
    
    basic --> RampEnv
    realistic --> ContinuousEnv
    smooth --> DeltaEnv
    analysis --> ReferenceModel
```

Sources: [examples/gymfc_nf/envs/continuous.py:10-79](), [examples/gymfc_nf/envs/ramp.py:10-93](), [examples/gymfc_nf/envs/delta.py:12-170](), [examples/gymfc_nf/envs/reference.py:9-391]()

---

# Page: Training and Examples

# Training and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/gymfc_nf/policies/baselinespolicy.py](examples/gymfc_nf/policies/baselinespolicy.py)
- [examples/gymfc_nf/utils/log.py](examples/gymfc_nf/utils/log.py)
- [examples/gymfc_nf/utils/monitor.py](examples/gymfc_nf/utils/monitor.py)
- [examples/plot_flight.py](examples/plot_flight.py)
- [examples/plot_flight_metrics.py](examples/plot_flight_metrics.py)
- [examples/ppo_baselines_train.py](examples/ppo_baselines_train.py)

</details>



This page covers the practical aspects of training neural flight controllers and running example implementations in GymFC. It focuses specifically on the `gymfc_nf` package which provides tools for synthesizing neuro-flight controllers compatible with the Neuroflight firmware platform.

For information about the core environment architecture and digital twin system, see [Core Architecture](#3). For details about deployment to real quadcopters, see [Deployment](#6.3).

## Overview

The training system in GymFC follows a reinforcement learning approach where neural networks learn optimal control policies through interaction with the Gazebo simulation environment. The primary algorithm used is Proximal Policy Optimization (PPO), implemented through a modified version of OpenAI Baselines.

### Training Workflow

```mermaid
graph TD
    subgraph "Training Setup"
        TrainScript["ppo_baselines_train.py"]
        Config["Training Configuration<br/>--timesteps, --seed, --ckpt-freq"]
        DigitalTwin["Digital Twin Model<br/>./gymfc_nf/twins/nf1/model.sdf"]
    end
    
    subgraph "RL Training Loop"
        Environment["gymfc_nf-step-v1<br/>Environment"]
        PPOAgent["PPO Agent<br/>MlpPolicy (32x32 hidden layers)"]
        StepCallback["StepCallback<br/>Progress monitoring"]
    end
    
    subgraph "Checkpoint Management"
        Checkpoints["TensorFlow Checkpoints<br/>../../models/<model_name>/checkpoints"]
        Monitor["CheckpointMonitor<br/>tf_checkpoint_evaluate.py"]
        Evaluations["Evaluation Results<br/>../../models/<model_name>/evaluations"]
    end
    
    subgraph "Analysis Tools"
        FlightMetrics["plot_flight_metrics.py<br/>Training progress visualization"]
        FlightPlots["plot_flight.py<br/>Individual trial analysis"]
    end
    
    TrainScript --> Config
    Config --> Environment
    DigitalTwin --> Environment
    Environment --> PPOAgent
    PPOAgent --> StepCallback
    PPOAgent --> Checkpoints
    
    Checkpoints --> Monitor
    Monitor --> Evaluations
    
    Evaluations --> FlightMetrics
    Evaluations --> FlightPlots
```

Sources: [examples/README.md:64-94](), [examples/ppo_baselines_train.py:1-256]()

## Training Neural Flight Controllers

The primary training script `ppo_baselines_train.py` implements a complete PPO-based training pipeline for neural flight controllers. The training process synthesizes controllers that can be deployed directly to Neuroflight-compatible flight control hardware.

### Training Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--timesteps` | 10,000,000 | Total training timesteps |
| `--ckpt-freq` | 100,000 | Checkpoint save frequency |
| `--seed` | Random | Random seed for reproducibility |
| `--twin` | `./gymfc_nf/twins/nf1/model.sdf` | Digital twin model path |
| `--gym-id` | `gymfc_nf-step-v1` | Environment identifier |

### Training Execution

```bash
python3 ppo_baselines_train.py --timesteps 2000000 --ckpt-freq 50000
```

The training script implements several key components:

- **Policy Network**: 2-layer MLP with 32 hidden units per layer [examples/ppo_baselines_train.py:60-62]()
- **Hyperparameters**: Configurable learning rate (1e-4), horizon (512), batch size (64) [examples/ppo_baselines_train.py:227-234]()
- **Noise Injection**: Experimentally-derived sensor noise for domain randomization [examples/ppo_baselines_train.py:238-244]()

### Training Progress Monitoring

The `StepCallback` class provides real-time monitoring of training progress with detailed logging:

```mermaid
graph LR
    subgraph "Training Metrics"
        Episode["Episode Counter"]
        Progress["Training Progress %"]
        Rewards["Individual Reward Components<br/>r, -ydelta, +ymin, +/-e, -ahigh, -nothing"]
        Error["Angular Rate MAE<br/>pMAE, qMAE, rMAE"]
    end
    
    subgraph "Callback Processing"
        StepCallbackClass["StepCallback"]
        LogFormat["Formatted Log Output"]
        RewardValidation["Reward Component Validation"]
    end
    
    Episode --> StepCallbackClass
    Progress --> StepCallbackClass
    Rewards --> StepCallbackClass
    Error --> StepCallbackClass
    
    StepCallbackClass --> LogFormat
    StepCallbackClass --> RewardValidation
```

Sources: [examples/ppo_baselines_train.py:83-204]()

## Example Controllers

The examples directory provides two baseline controller implementations for comparison and validation purposes.

### PID Controller Example

A traditional PID controller tuned using the Ziegler-Nichols method serves as a baseline for performance comparison. This controller demonstrates poor performance with significant overshoot and should primarily be used for environment validation.

```bash
python3 pid_example.py
```

The PID example displays a step response graph showing the controller's performance characteristics.

### PPO Neural Controller

The trained neural controller represents the primary output of the GymFC training system. The controller evaluation process follows this workflow:

```mermaid
graph TD
    subgraph "Evaluation Pipeline"
        TrainedModel["Trained PPO Model<br/>TensorFlow Checkpoint"]
        PolicyInterface["PpoBaselinesPolicy<br/>Tensor name mapping"]
        Evaluator["tf_checkpoint_evaluate.py<br/>--num-trials parameter"]
    end
    
    subgraph "Evaluation Process"
        RandomSetpoints["Random Setpoint Generation"]
        TrialExecution["Trial Execution<br/>Multiple random scenarios"]
        ResultLogging["CSV Result Logging<br/>trial-X.csv format"]
    end
    
    subgraph "Result Storage"
        EvalDirectory["../../models/<model_name>/evaluations"]
        CheckpointDir["<checkpoint_name>/"]
        TrialFiles["trial-0.csv, trial-1.csv, trial-2.csv"]
    end
    
    TrainedModel --> PolicyInterface
    PolicyInterface --> Evaluator
    Evaluator --> RandomSetpoints
    RandomSetpoints --> TrialExecution
    TrialExecution --> ResultLogging
    
    ResultLogging --> EvalDirectory
    EvalDirectory --> CheckpointDir
    CheckpointDir --> TrialFiles
```

Sources: [examples/README.md:72-81](), [examples/gymfc_nf/policies/baselinespolicy.py:1-15]()

## Checkpoint Monitoring and Evaluation

The `CheckpointMonitor` class provides automated evaluation of newly created checkpoints during training. This enables continuous assessment of training progress without manual intervention.

### Monitor Implementation

The monitor operates by watching the checkpoint directory and triggering evaluation callbacks when new checkpoints are detected:

```python
# Key tensor names for policy extraction
input_tensor = 'pi/ob:0'
output_tensor = 'pi/pol/final/BiasAdd:0'
```

### Evaluation Metrics

The evaluation system computes several key metrics for each checkpoint:

| Metric | Description | Source |
|--------|-------------|---------|
| MAE | Mean Absolute Error of angular rates | [examples/plot_flight_metrics.py:19]() |
| Average δ-action | Control signal smoothness | [examples/plot_flight_metrics.py:23]() |
| Average u | Motor output levels | [examples/plot_flight_metrics.py:25-26]() |
| Average reward | Episode reward accumulation | [examples/plot_flight_metrics.py:21]() |

Sources: [examples/gymfc_nf/utils/monitor.py:6-63](), [examples/plot_flight_metrics.py:10-29]()

## Visualization and Analysis

The analysis tools provide comprehensive visualization capabilities for understanding training progress and controller performance.

### Training Progress Visualization

The `plot_flight_metrics.py` script generates multi-panel plots showing training progression across checkpoints:

```mermaid
graph LR
    subgraph "Input Data"
        EvalDir["Evaluation Directory"]
        CheckpointDirs["Checkpoint Subdirectories"]
        TrialCSVs["Trial CSV Files"]
    end
    
    subgraph "Metric Computation"
        ErrorCalc["Angular Rate Error Calculation"]
        ActionDelta["Control Signal Smoothness"]
        MotorOutput["Motor Command Analysis"]
        RewardAgg["Reward Aggregation"]
    end
    
    subgraph "Plot Generation"
        MAEPlot["MAE vs Checkpoint"]
        ActionPlot["Average u vs Checkpoint"]
        DeltaPlot["Average δ-action vs Checkpoint"]
        RewardPlot["Average Reward vs Checkpoint"]
    end
    
    EvalDir --> CheckpointDirs
    CheckpointDirs --> TrialCSVs
    TrialCSVs --> ErrorCalc
    TrialCSVs --> ActionDelta
    TrialCSVs --> MotorOutput
    TrialCSVs --> RewardAgg
    
    ErrorCalc --> MAEPlot
    ActionDelta --> DeltaPlot
    MotorOutput --> ActionPlot
    RewardAgg --> RewardPlot
```

### Individual Flight Analysis

The `plot_flight.py` script provides detailed analysis of individual evaluation trials with time-series plots of:

- Angular rate tracking (roll, pitch, yaw)
- Motor commands and smoothness
- ESC RPM responses

Sources: [examples/plot_flight_metrics.py:31-63](), [examples/plot_flight.py:7-33]()

## Research Considerations and Challenges

The training system addresses several key challenges in neural flight control synthesis:

### Convergence and Reproducibility

Reinforcement learning training can be sensitive to initialization and hyperparameters. The system addresses this through:

- **Multiple Training Runs**: Train with different random seeds and select the best performer
- **Reward Function Tuning**: Improvements to reward design increase stability and reproducibility
- **Checkpoint Selection**: Use comprehensive evaluation metrics rather than just MAE for model selection

### Oscillation Minimization

A critical challenge in neural flight control is minimizing motor oscillations that can occur in real-world deployment:

- **Smoothness Metrics**: δ-action tracking measures control signal smoothness [examples/plot_flight_metrics.py:23]()
- **Reward Design**: Individual reward components penalize oscillatory behavior
- **Evaluation Focus**: Prioritize controllers with minimal output changes over pure error minimization

### Domain Transfer

The gap between simulation and real-world performance is addressed through:

- **Sensor Noise Injection**: Experimentally-derived noise profiles based on real flight controller data
- **Domain Randomization**: Planned expansion of randomization strategies
- **Digital Twin Fidelity**: High-fidelity aircraft models improve transfer performance

Sources: [examples/README.md:96-131]()

## Logging and Data Format

The training and evaluation system uses a standardized CSV logging format for comprehensive data capture:

### Log Format Structure

The `make_header()` function in the logging utilities defines a standard format that captures:

- Simulation time and observations
- Motor commands (4 channels)
- Angular rates and setpoints (roll, pitch, yaw)
- Motor RPMs and reward signals

This standardized format enables consistent analysis across different training runs and controller types.

Sources: [examples/gymfc_nf/utils/log.py:2-26]()

---

# Page: PPO Training

# PPO Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/gymfc_nf/policies/baselinespolicy.py](examples/gymfc_nf/policies/baselinespolicy.py)
- [examples/gymfc_nf/utils/log.py](examples/gymfc_nf/utils/log.py)
- [examples/gymfc_nf/utils/monitor.py](examples/gymfc_nf/utils/monitor.py)
- [examples/plot_flight.py](examples/plot_flight.py)
- [examples/plot_flight_metrics.py](examples/plot_flight_metrics.py)
- [examples/ppo_baselines_train.py](examples/ppo_baselines_train.py)

</details>



## Purpose and Scope

This document covers the training of neural flight controllers using Proximal Policy Optimization (PPO) reinforcement learning within the GymFC framework. It explains the training workflow, monitoring systems, evaluation processes, and output artifacts used to synthesize neuro-flight controllers for deployment to Neuroflight firmware.

For information about the core environments that PPO training operates on, see [Base Environments](#5.1) and [Specific Environments](#5.2). For details about deploying trained controllers, see [Deployment](#6.3).

## Training Workflow Overview

The PPO training process follows a structured workflow involving multiple concurrent processes for training, monitoring, and evaluation:

```mermaid
graph TD
    subgraph "Training Process"
        TrainScript["ppo_baselines_train.py"]
        PPOLearner["pposgd_simple.learn()"]
        Checkpoints["TensorFlow Checkpoints"]
    end
    
    subgraph "Monitoring Process"
        Monitor["CheckpointMonitor"]
        EvalScript["tf_checkpoint_evaluate.py"]
        EvalResults["Evaluation Results"]
    end
    
    subgraph "Analysis Process"
        PlotMetrics["plot_flight_metrics.py"]
        PlotFlight["plot_flight.py"]
        MetricGraphs["Performance Graphs"]
    end
    
    subgraph "Environment"
        GymEnv["gym.make('gymfc_nf-step-v1')"]
        DigitalTwin["NF1 Digital Twin"]
        StepCallback["StepCallback"]
    end
    
    TrainScript --> PPOLearner
    PPOLearner --> Checkpoints
    TrainScript --> GymEnv
    GymEnv --> DigitalTwin
    TrainScript --> StepCallback
    
    Monitor --> Checkpoints
    Monitor --> EvalScript
    EvalScript --> EvalResults
    
    EvalResults --> PlotMetrics
    EvalResults --> PlotFlight
    PlotMetrics --> MetricGraphs
    PlotFlight --> MetricGraphs
    
    Checkpoints -.-> "Neuroflight Deployment"
```

Sources: [examples/README.md:64-94](), [examples/ppo_baselines_train.py:1-257](), [examples/gymfc_nf/utils/monitor.py:1-64]()

## Core Training Components

The PPO training system consists of several key components that work together to train and evaluate neural flight controllers:

```mermaid
graph TB
    subgraph "Training Core"
        PpoBaselinesTrainPy["ppo_baselines_train.py"]
        TrainFunc["train()"]
        MlpPolicy["MlpPolicy"]
        PposgdSimple["pposgd_simple.learn()"]
    end
    
    subgraph "Environment Integration"
        GymfcNfEnv["gymfc_nf.envs"]
        StepCallbackClass["StepCallback"]
        SampleNoise["sample_noise()"]
        SetAircraftModel["set_aircraft_model()"]
    end
    
    subgraph "Monitoring System"
        CheckpointMonitorClass["CheckpointMonitor"]
        CheckNewCheckpoint["_check_new_checkpoint()"]
        TfTrainCheckpoint["tf.train.get_checkpoint_state()"]
    end
    
    subgraph "Policy System"
        PpoBaselinesPolicy["PpoBaselinesPolicy"]
        PolicyAction["action()"]
        TensorflowSession["tensorflow.Session"]
    end
    
    subgraph "Logging System"
        MakeHeader["make_header()"]
        FlightLog["FlightLog"]
        LogFormat["Log Format Strings"]
    end
    
    PpoBaselinesTrainPy --> TrainFunc
    TrainFunc --> MlpPolicy
    TrainFunc --> PposgdSimple
    
    PpoBaselinesTrainPy --> GymfcNfEnv
    PpoBaselinesTrainPy --> StepCallbackClass
    PpoBaselinesTrainPy --> SampleNoise
    PpoBaselinesTrainPy --> SetAircraftModel
    
    CheckpointMonitorClass --> CheckNewCheckpoint
    CheckNewCheckpoint --> TfTrainCheckpoint
    
    PpoBaselinesPolicy --> PolicyAction
    PolicyAction --> TensorflowSession
    
    StepCallbackClass --> MakeHeader
    TrainFunc --> FlightLog
    StepCallbackClass --> LogFormat
```

Sources: [examples/ppo_baselines_train.py:38-81](), [examples/gymfc_nf/utils/monitor.py:6-47](), [examples/gymfc_nf/policies/baselinespolicy.py:1-15](), [examples/gymfc_nf/utils/log.py:1-27]()

## Training Process Details

### Main Training Script

The `ppo_baselines_train.py` script serves as the entry point for training neural flight controllers. It configures the environment, sets hyperparameters, and initiates the PPO learning process:

| Component | Configuration | Source |
|-----------|---------------|---------|
| Environment | `gymfc_nf-step-v1` | [examples/ppo_baselines_train.py:236-237]() |
| Digital Twin | `./gymfc_nf/twins/nf1/model.sdf` | [examples/ppo_baselines_train.py:209-210]() |
| Neural Network | 2 hidden layers, 32 units each | [examples/ppo_baselines_train.py:61-62]() |
| Checkpoint Frequency | Every 100,000 timesteps | [examples/ppo_baselines_train.py:215]() |
| Total Timesteps | 10,000,000 (default) | [examples/ppo_baselines_train.py:214]() |

The training process creates a unique training directory using `get_training_name()` which combines commit hash and timestamp: [examples/ppo_baselines_train.py:32-35]()

### Hyperparameter Configuration

Key PPO hyperparameters are configured in the training script:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `step_size` | 1e-4 | Learning rate for optimizer |
| `horizon` | 512 | Timesteps per actor batch |
| `batchsize` | 64 | Optimization batch size |
| `epochs` | 5 | Optimization epochs per update |
| `gamma` | 0.99 | Discount factor |
| `clip_param` | 0.2 | PPO clipping parameter |

Sources: [examples/ppo_baselines_train.py:230-234](), [examples/ppo_baselines_train.py:67-79]()

### Environment Noise Injection

The training script configures sensor noise to improve reality gap reduction:

```python
def sample_noise(inst):
    r_noise = inst.np_random.normal(-0.25465, 1.3373)
    p_noise = inst.np_random.normal(0.241961, 0.9990) 
    y_noise = inst.np_random.normal(0.07906, 1.45168)
    return np.array([r_noise, p_noise, y_noise])
```

Sources: [examples/ppo_baselines_train.py:238-246]()

## Monitoring and Evaluation System

### Checkpoint Monitoring

The `CheckpointMonitor` class provides real-time monitoring of training progress by watching for new TensorFlow checkpoints:

```mermaid
sequenceDiagram
    participant Monitor as "CheckpointMonitor"
    participant TF as "tf.train.get_checkpoint_state()"
    participant Callback as "Evaluation Callback"
    participant FS as "File System"
    
    Monitor->>Monitor: "start()"
    loop "Every 10 seconds"
        Monitor->>TF: "Check for new checkpoints"
        TF->>FS: "Read checkpoint file"
        FS->>TF: "Return checkpoint paths"
        TF->>Monitor: "all_model_checkpoint_paths"
        alt "New checkpoint found"
            Monitor->>FS: "Check .meta file exists"
            FS->>Monitor: "File exists confirmation"
            Monitor->>Callback: "callback(checkpoint_path)"
        end
    end
```

The monitor tracks processed checkpoints to avoid duplicate evaluations and waits for meta files to ensure checkpoint completion: [examples/gymfc_nf/utils/monitor.py:24-47]()

Sources: [examples/gymfc_nf/utils/monitor.py:6-64]()

### Step Callback Logging

The `StepCallback` class provides detailed logging during training episodes with comprehensive metrics:

| Metric | Description | Log Column |
|--------|-------------|------------|
| MAE | Mean Absolute Error for each axis | `pMAE`, `qMAE`, `rMAE` |
| Individual Rewards | Component rewards breakdown | `-ydelta`, `+ymin`, `+/-e`, `-ahigh`, `-nothing` |
| Episode Score | Normalized error score | `score` |
| Progress | Training completion percentage | `Done` |

The callback validates reward structure to ensure proper reward shaping: [examples/ppo_baselines_train.py:157-161]()

Sources: [examples/ppo_baselines_train.py:83-204]()

### Evaluation Metrics

The evaluation system computes multiple performance metrics for each checkpoint:

```mermaid
graph LR
    subgraph "Trial Data"
        CSVFile["trial-X.csv"]
        FlightData["Flight Data Array"]
    end
    
    subgraph "Metric Computation"
        ErrorCalc["Error Calculation"]
        ActionDelta["Action Delta"]
        RewardMean["Reward Mean"]
        ControlSignal["Control Signal"]
    end
    
    subgraph "Aggregated Metrics"
        MAE["Mean Absolute Error"]
        AvgDeltaAction["Average Delta Action"]
        AvgControlSignal["Average Control Signal"]
        AvgReward["Average Reward"]
    end
    
    CSVFile --> FlightData
    FlightData --> ErrorCalc
    FlightData --> ActionDelta
    FlightData --> RewardMean
    FlightData --> ControlSignal
    
    ErrorCalc --> MAE
    ActionDelta --> AvgDeltaAction
    ControlSignal --> AvgControlSignal
    RewardMean --> AvgReward
```

Sources: [examples/plot_flight_metrics.py:10-29]()

## Data Logging Format

The logging system creates structured CSV files with comprehensive flight data:

| Column Group | Fields | Source Function |
|--------------|--------|-----------------|
| Time | `t` | [examples/gymfc_nf/utils/log.py:9]() |
| Observations | `ob0`, `ob1`, ... | [examples/gymfc_nf/utils/log.py:10-11]() |
| Actions | `ac0`, `ac1`, `ac2`, `ac3` | [examples/gymfc_nf/utils/log.py:12-13]() |
| Angular Rates | `p`, `q`, `r` (actual) | [examples/gymfc_nf/utils/log.py:14-16]() |
| Setpoints | `p-sp`, `q-sp`, `r-sp` | [examples/gymfc_nf/utils/log.py:17-19]() |
| Motor Commands | `y0`, `y1`, `y2`, `y3` | [examples/gymfc_nf/utils/log.py:20-21]() |
| ESC Data | `w0`, `w1`, `w2`, `w3` (RPMs) | [examples/gymfc_nf/utils/log.py:22-23]() |
| Reward | `reward` | [examples/gymfc_nf/utils/log.py:24]() |

Sources: [examples/gymfc_nf/utils/log.py:2-27]()

## Policy Interface

Trained models are accessed through the `PpoBaselinesPolicy` class which provides a standardized interface:

| TensorFlow Tensor | Purpose | Tensor Name |
|-------------------|---------|-------------|
| Input | Observation data | `pi/ob:0` |
| Output | Action commands | `pi/pol/final/BiasAdd:0` |

The policy interface enables evaluation and deployment of trained controllers across different formats (checkpoints, pb files, etc.): [examples/gymfc_nf/policies/baselinespolicy.py:4-14]()

Sources: [examples/gymfc_nf/policies/baselinespolicy.py:1-15](), [examples/ppo_baselines_train.py:8-11]()

## Output Artifacts

The training process generates several important artifacts:

| Artifact Type | Location | Purpose |
|---------------|----------|---------|
| TensorFlow Checkpoints | `models/<training_name>/checkpoints/` | Model parameters for restoration |
| Evaluation Results | `models/<training_name>/evaluations/` | Performance metrics per checkpoint |
| Training Logs | Console output | Real-time training progress |
| Flight Plots | Generated on demand | Visualization of controller performance |

The training name format follows the pattern: `baselines_<commit_hash>_<timestamp>` ensuring unique identification of training runs: [examples/ppo_baselines_train.py:32-35]()

Sources: [examples/README.md:68-94](), [examples/ppo_baselines_train.py:218-222]()

---

# Page: Monitoring and Evaluation

# Monitoring and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gymfc_nf/policies/baselinespolicy.py](examples/gymfc_nf/policies/baselinespolicy.py)
- [examples/gymfc_nf/utils/log.py](examples/gymfc_nf/utils/log.py)
- [examples/gymfc_nf/utils/monitor.py](examples/gymfc_nf/utils/monitor.py)
- [examples/plot_flight.py](examples/plot_flight.py)
- [examples/plot_flight_metrics.py](examples/plot_flight_metrics.py)
- [examples/ppo_baselines_train.py](examples/ppo_baselines_train.py)

</details>



This page covers the monitoring and evaluation system in GymFC, which provides comprehensive tools for tracking training progress, evaluating model performance, and visualizing flight controller behavior. The system enables real-time monitoring during training, automated checkpoint management, and detailed post-training analysis.

For information about the core training process, see [PPO Training](#6.1). For deployment of trained models, see [Deployment](#6.3).

## Overview

The GymFC monitoring and evaluation system consists of several integrated components that work together to provide comprehensive insights into flight controller training and performance:

```mermaid
graph TB
    subgraph "Training Phase"
        Trainer["ppo_baselines_train.py"]
        StepCallback["StepCallback"]
        CheckpointSaver["TensorFlow Checkpoint Saver"]
    end
    
    subgraph "Monitoring Infrastructure"
        CheckpointMonitor["CheckpointMonitor"]
        FlightLogger["Flight Data Logger"]
        RealtimeMetrics["Real-time Metrics Display"]
    end
    
    subgraph "Evaluation Phase"
        MetricsComputer["Evaluation Metrics Computer"]
        FlightPlotter["Flight Data Plotter"]
        PerformanceAnalyzer["Performance Analyzer"]
    end
    
    subgraph "Data Storage"
        Checkpoints["Model Checkpoints"]
        FlightLogs["Flight CSV Logs"]
        EvaluationData["Evaluation Results"]
    end
    
    Trainer --> StepCallback
    StepCallback --> RealtimeMetrics
    Trainer --> CheckpointSaver
    CheckpointSaver --> Checkpoints
    
    CheckpointMonitor --> Checkpoints
    FlightLogger --> FlightLogs
    
    MetricsComputer --> EvaluationData
    FlightPlotter --> FlightLogs
    PerformanceAnalyzer --> EvaluationData
    
    CheckpointMonitor --> MetricsComputer
```

**Monitoring and Evaluation Workflow**

Sources: [examples/ppo_baselines_train.py:83-204](), [examples/gymfc_nf/utils/monitor.py:6-64]()

## Real-time Training Monitoring

During training, the system provides real-time monitoring through the `StepCallback` class, which tracks episode-level metrics and displays progress information.

### Training Progress Display

The `StepCallback` class implements comprehensive logging that displays training progress in a structured format:

```mermaid
graph LR
    subgraph "Episode Execution"
        Episode["Episode Step"]
        StateReward["State & Reward"]
        ErrorTracking["Error Tracking"]
    end
    
    subgraph "Metrics Collection"
        IndividualRewards["Individual Rewards"]
        AngularRates["Angular Rate Errors"]
        SetpointData["Setpoint Data"]
    end
    
    subgraph "Real-time Display"
        LogHeader["Log Header Format"]
        MetricsDisplay["Formatted Metrics"]
        ProgressPercent["Training Progress %"]
    end
    
    Episode --> StateReward
    StateReward --> ErrorTracking
    ErrorTracking --> IndividualRewards
    
    IndividualRewards --> AngularRates
    AngularRates --> SetpointData
    
    SetpointData --> LogHeader
    LogHeader --> MetricsDisplay
    MetricsDisplay --> ProgressPercent
```

**Real-time Monitoring Data Flow**

The monitoring system tracks key performance indicators including:

| Metric | Description | Variable |
|--------|-------------|----------|
| MAE | Mean Absolute Error for angular rates | `mae_pqr` |
| Individual Rewards | Component reward breakdown | `ind_rewards` |
| Progress | Training completion percentage | `steps_taken/timesteps` |
| Error Score | Normalized error metric | `e_score` |

Sources: [examples/ppo_baselines_train.py:83-204]()

### Callback Integration

The training script integrates monitoring through a callback mechanism that processes each environment step:

```mermaid
graph TB
    subgraph "Environment Step"
        EnvStep["env.step()"]
        State["State"]
        Reward["Reward"]
        Done["Done Flag"]
    end
    
    subgraph "Callback Processing"
        CallbackFunc["callback(local, state, reward, done)"]
        ErrorCollection["Error Collection"]
        RewardValidation["Reward Validation"]
    end
    
    subgraph "Data Aggregation"
        EpisodeData["Episode Data Arrays"]
        MetricsComputation["Metrics Computation"]
        DisplayUpdate["Display Update"]
    end
    
    EnvStep --> State
    EnvStep --> Reward
    EnvStep --> Done
    
    State --> CallbackFunc
    Reward --> CallbackFunc
    Done --> CallbackFunc
    
    CallbackFunc --> ErrorCollection
    CallbackFunc --> RewardValidation
    
    ErrorCollection --> EpisodeData
    RewardValidation --> EpisodeData
    EpisodeData --> MetricsComputation
    MetricsComputation --> DisplayUpdate
```

**Callback Processing Flow**

Sources: [examples/ppo_baselines_train.py:152-204]()

## Checkpoint Management

The checkpoint monitoring system automatically tracks and processes new model checkpoints as they are created during training.

### CheckpointMonitor Class

The `CheckpointMonitor` class provides automated monitoring of TensorFlow checkpoint directories:

```mermaid
graph TB
    subgraph "Initialization"
        Constructor["CheckpointMonitor(checkpoint_dir, callback)"]
        DirectoryWatch["Directory Monitoring Setup"]
        ProcessedTracking["Processed Checkpoints Tracking"]
    end
    
    subgraph "Monitoring Loop"
        CheckLoop["_check_new_checkpoint()"]
        TFCheckpointState["tf.train.get_checkpoint_state()"]
        PathValidation["Path and Meta File Validation"]
    end
    
    subgraph "Callback Execution"
        NewCheckpoint["New Checkpoint Detected"]
        CallbackExecution["callback(checkpoint_path)"]
        ProcessedUpdate["Update Processed List"]
    end
    
    Constructor --> DirectoryWatch
    DirectoryWatch --> ProcessedTracking
    ProcessedTracking --> CheckLoop
    
    CheckLoop --> TFCheckpointState
    TFCheckpointState --> PathValidation
    PathValidation --> NewCheckpoint
    
    NewCheckpoint --> CallbackExecution
    CallbackExecution --> ProcessedUpdate
    ProcessedUpdate --> CheckLoop
```

**Checkpoint Monitoring Architecture**

The monitoring system implements several key validation steps:

- **Directory Existence**: Waits for checkpoint directory creation [examples/gymfc_nf/utils/monitor.py:50-58]()
- **Meta File Validation**: Ensures `.meta` files exist before processing [examples/gymfc_nf/utils/monitor.py:40-46]()
- **Duplicate Prevention**: Tracks processed checkpoints to avoid reprocessing [examples/gymfc_nf/utils/monitor.py:19-20]()

Sources: [examples/gymfc_nf/utils/monitor.py:6-64]()

## Evaluation Metrics

The evaluation system computes comprehensive performance metrics from recorded flight data to assess flight controller quality.

### Metrics Computation

The `compute_checkpoint_evaluation_metrics` function processes evaluation data to generate standardized performance metrics:

```mermaid
graph LR
    subgraph "Input Data"
        CSVFiles["Trial CSV Files"]
        FlightData["Flight Data Arrays"]
        RawColumns["Raw Data Columns"]
    end
    
    subgraph "Data Processing"
        PQRExtraction["Angular Rates (pqr)"]
        SetpointExtraction["Setpoints (pqr_sp)"]
        ActionExtraction["Actions (ac)"]
        MotorExtraction["Motor Commands (u)"]
    end
    
    subgraph "Metrics Calculation"
        ErrorComputation["Absolute Error"]
        ActionDeltas["Action Deltas"]
        AverageRewards["Average Rewards"]
        MetricAggregation["Metric Aggregation"]
    end
    
    CSVFiles --> FlightData
    FlightData --> RawColumns
    RawColumns --> PQRExtraction
    RawColumns --> SetpointExtraction
    RawColumns --> ActionExtraction
    RawColumns --> MotorExtraction
    
    PQRExtraction --> ErrorComputation
    SetpointExtraction --> ErrorComputation
    ActionExtraction --> ActionDeltas
    MotorExtraction --> MetricAggregation
    
    ErrorComputation --> MetricAggregation
    ActionDeltas --> MetricAggregation
    AverageRewards --> MetricAggregation
```

**Evaluation Metrics Processing Pipeline**

The system computes four primary evaluation metrics:

| Metric | Description | Calculation |
|--------|-------------|-------------|
| Mean Absolute Error | Average tracking error | `np.mean(np.abs(pqr - pqr_sp))` |
| Action Variation | Control signal smoothness | `np.mean(np.abs(np.diff(ac)))` |
| Motor Command Average | Average motor utilization | `np.mean(u)` |
| Reward Average | Average episode rewards | `np.mean(rewards)` |

Sources: [examples/plot_flight_metrics.py:10-29]()

### Performance Visualization

The plotting system generates comprehensive visualizations showing training progression across multiple checkpoints:

```mermaid
graph TB
    subgraph "Data Collection"
        CheckpointDirs["Checkpoint Directories"]
        MetricsComputation["compute_checkpoint_evaluation_metrics()"]
        MetricsArray["evaluation_metrics array"]
    end
    
    subgraph "Visualization Setup"
        SubplotCreation["4 Subplot Figure"]
        LabelDefinition["Metric Labels"]
        AxisConfiguration["Axis Configuration"]
    end
    
    subgraph "Plot Generation"
        MAEPlot["MAE Plot"]
        MotorUtilPlot["Motor Utilization Plot"]
        ActionVariationPlot["Action Variation Plot"]
        RewardPlot["Reward Plot"]
    end
    
    CheckpointDirs --> MetricsComputation
    MetricsComputation --> MetricsArray
    MetricsArray --> SubplotCreation
    
    SubplotCreation --> LabelDefinition
    LabelDefinition --> AxisConfiguration
    AxisConfiguration --> MAEPlot
    AxisConfiguration --> MotorUtilPlot
    AxisConfiguration --> ActionVariationPlot
    AxisConfiguration --> RewardPlot
```

**Performance Visualization Architecture**

Sources: [examples/plot_flight_metrics.py:31-64]()

## Flight Data Visualization

The system provides detailed visualization tools for analyzing individual flight episodes and understanding controller behavior.

### Flight Response Plotting

The `plot_flight.py` script generates comprehensive flight analysis plots:

```mermaid
graph LR
    subgraph "Data Input"
        LogFile["Flight Log CSV"]
        FlightDataArray["Flight Data Array"]
        ColumnExtraction["Column Extraction"]
    end
    
    subgraph "Plot Components"
        RatePlots["Angular Rate Plots (3)"]
        ControlPlot["Control Signal Plot"]
        MotorPlot["Motor RPM Plot"]
    end
    
    subgraph "Visualization Output"
        TimeAxis["Shared Time Axis"]
        PlotLayout["5-Subplot Layout"]
        ResponseAnalysis["Aircraft Response Analysis"]
    end
    
    LogFile --> FlightDataArray
    FlightDataArray --> ColumnExtraction
    ColumnExtraction --> RatePlots
    ColumnExtraction --> ControlPlot
    ColumnExtraction --> MotorPlot
    
    RatePlots --> TimeAxis
    ControlPlot --> TimeAxis
    MotorPlot --> TimeAxis
    TimeAxis --> PlotLayout
    PlotLayout --> ResponseAnalysis
```

**Flight Data Visualization Pipeline**

The visualization system extracts and displays:

- **Angular Rates**: Roll (p), pitch (q), and yaw (r) rates vs setpoints [examples/plot_flight.py:21-23]()
- **Control Signals**: Normalized control outputs [examples/plot_flight.py:25-26]()
- **Motor RPMs**: Individual motor speeds [examples/plot_flight.py:28-29]()

Sources: [examples/plot_flight.py:1-34]()

### Data Logging Format

The logging system creates structured CSV files with standardized column headers:

```mermaid
graph TB
    subgraph "Header Generation"
        ObservationCols["Observation Columns"]
        ActionCols["Action Columns"]
        StateCols["State Columns"]
        RewardCol["Reward Column"]
    end
    
    subgraph "Data Categories"
        TimeStamp["Timestamp (t)"]
        Observations["ob0, ob1, ..., obN"]
        Actions["ac0, ac1, ac2, ac3"]
        AngularRates["p, q, r"]
        Setpoints["p-sp, q-sp, r-sp"]
        MotorData["y0-y3, w0-w3"]
    end
    
    subgraph "Output Format"
        CSVHeader["CSV Header String"]
        StructuredLog["Structured Log File"]
    end
    
    ObservationCols --> Observations
    ActionCols --> Actions
    StateCols --> AngularRates
    StateCols --> Setpoints
    StateCols --> MotorData
    RewardCol --> CSVHeader
    
    TimeStamp --> StructuredLog
    Observations --> StructuredLog
    Actions --> StructuredLog
    AngularRates --> StructuredLog
    Setpoints --> StructuredLog
    MotorData --> StructuredLog
    CSVHeader --> StructuredLog
```

**Data Logging Structure**

The logging format supports dynamic observation sizes while maintaining consistent action and state logging [examples/gymfc_nf/utils/log.py:2-26]().

Sources: [examples/gymfc_nf/utils/log.py:1-27]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)

</details>



This page covers the deployment of trained flight controllers from GymFC simulation environments to real quadcopters via the Neuroflight firmware platform. The deployment process involves model conversion, validation, and integration with real-world hardware systems.

For information about training neural flight controllers, see [PPO Training](#6.1). For details on monitoring and evaluating models during training, see [Monitoring and Evaluation](#6.2).

## Deployment Pipeline Overview

The deployment process transforms trained neural network checkpoints into executable flight controllers that can run on real quadcopter hardware through the Neuroflight firmware ecosystem.

### Deployment Flow Architecture

```mermaid
graph TD
    subgraph "Training Phase"
        PPOTrain["ppo_baselines_train.py"]
        Checkpoints["TensorFlow Checkpoints<br/>models/<model_name>/checkpoints"]
    end
    
    subgraph "Validation Phase"
        CheckpointEval["tf_checkpoint_evaluate.py"]
        Evaluations["Evaluation Results<br/>models/<model_name>/evaluations"]
        FlightMetrics["plot_flight_metrics.py"]
        FlightPlots["plot_flight.py"]
    end
    
    subgraph "Conversion Phase"
        PolicyInterface["gymfc_nf/policies<br/>Policy Interface"]
        TFCheckpoint["TensorFlow Checkpoint"]
        PBFormat["Protobuf (.pb) Format"]
        CppObject["C++ Object"]
    end
    
    subgraph "Hardware Deployment"
        NeuroflightToolchain["Neuroflight Toolchain<br/>neuroflight.mk"]
        NeuroflightFirmware["Neuroflight Firmware"]
        RealQuadcopter["Real Quadcopter Hardware"]
    end
    
    PPOTrain --> Checkpoints
    Checkpoints --> CheckpointEval
    CheckpointEval --> Evaluations
    Evaluations --> FlightMetrics
    Evaluations --> FlightPlots
    
    Checkpoints --> PolicyInterface
    PolicyInterface --> TFCheckpoint
    TFCheckpoint --> PBFormat
    PBFormat --> CppObject
    
    CppObject --> NeuroflightToolchain
    NeuroflightToolchain --> NeuroflightFirmware
    NeuroflightFirmware --> RealQuadcopter
```

Sources: [examples/README.md:64-95](), [examples/README.md:134-141]()

### Key Deployment Components

| Component | Purpose | Input | Output |
|-----------|---------|--------|--------|
| `tf_checkpoint_evaluate.py` | Validate checkpoint performance | TensorFlow checkpoints | Evaluation metrics |
| `plot_flight_metrics.py` | Analyze controller performance | Evaluation results | Performance plots |
| `gymfc_nf/policies` | Standardize controller interfaces | Various model formats | Common policy interface |
| Neuroflight Toolchain | Convert models to firmware | Protobuf models | Compiled C++ objects |

Sources: [examples/README.md:75-80](), [examples/README.md:131-133]()

## Model Conversion Process

The deployment pipeline requires converting TensorFlow checkpoints through multiple format transformations before deployment to hardware.

### Model Format Transformation Chain

```mermaid
graph LR
    subgraph "Training Output"
        TFCheckpoint["TensorFlow Checkpoint<br/>.ckpt files"]
        MetaData["Model Metadata<br/>Graph structure"]
    end
    
    subgraph "Intermediate Formats"
        PolicyInterface["Policy Interface<br/>gymfc_nf.policies"]
        GraphInstance["TensorFlow Graph Instance"]
        PBFormat["Protocol Buffer Format<br/>.pb files"]
    end
    
    subgraph "Neuroflight Integration"
        NeuroflightMakefile["neuroflight.mk<br/>Build System"]
        CppCompilation["C++ Object Compilation"]
        BinaryFirmware["Neuroflight Binary"]
    end
    
    subgraph "Hardware Target"
        FlightController["Flight Controller Board<br/>STM32/Similar"]
        RealTimeExecution["Real-time Execution"]
    end
    
    TFCheckpoint --> PolicyInterface
    MetaData --> PolicyInterface
    PolicyInterface --> GraphInstance
    GraphInstance --> PBFormat
    
    PBFormat --> NeuroflightMakefile
    NeuroflightMakefile --> CppCompilation
    CppCompilation --> BinaryFirmware
    
    BinaryFirmware --> FlightController
    FlightController --> RealTimeExecution
```

Sources: [examples/README.md:137-140](), [examples/README.md:131-133]()

### Critical Validation Points

The conversion process requires validation at each transformation stage to ensure behavioral consistency:

1. **Checkpoint Validation**: Evaluate TensorFlow checkpoint performance using `tf_checkpoint_evaluate.py`
2. **Policy Interface Testing**: Verify behavior through the `gymfc_nf/policies` abstraction layer
3. **Protobuf Format Verification**: Test the converted `.pb` file maintains expected performance
4. **Firmware Integration Testing**: Validate the compiled C++ object within Neuroflight

Sources: [examples/README.md:134-140]()

## Neuroflight Integration

Neuroflight serves as the target firmware platform for deploying trained neural flight controllers to real hardware.

### Neuroflight Deployment Architecture

```mermaid
graph TB
    subgraph "GymFC Training Environment"
        DigitalTwin["Digital Twin<br/>NF1 Model"]
        TrainedPolicy["Trained Neural Policy<br/>TensorFlow Checkpoint"]
    end
    
    subgraph "Conversion Pipeline"
        PolicyConverter["Policy Converter"]
        PBFile["Protobuf Model File<br/>.pb format"]
        NeuroflightBuild["neuroflight.mk<br/>Build System"]
    end
    
    subgraph "Neuroflight Firmware"
        NeuralController["Neural Controller Module"]
        FlightLoop["Flight Control Loop"]
        SensorInterface["Sensor Interface<br/>IMU, ESC, etc."]
        MotorOutput["Motor Output<br/>PWM Signals"]
    end
    
    subgraph "Real Hardware"
        QuadcopterFrame["Quadcopter Frame<br/>e.g., NF1"]
        FlightControllerBoard["Flight Controller<br/>STM32-based"]
        MotorESCs["Electronic Speed Controllers"]
        PropellerMotors["Motors and Propellers"]
    end
    
    DigitalTwin --> TrainedPolicy
    TrainedPolicy --> PolicyConverter
    PolicyConverter --> PBFile
    PBFile --> NeuroflightBuild
    NeuroflightBuild --> NeuralController
    
    NeuralController --> FlightLoop
    FlightLoop --> SensorInterface
    FlightLoop --> MotorOutput
    
    FlightControllerBoard --> NeuralController
    SensorInterface --> FlightControllerBoard
    MotorOutput --> MotorESCs
    MotorESCs --> PropellerMotors
```

Sources: [examples/README.md:4-5](), [examples/README.md:38-41]()

## Checkpoint Selection and Evaluation

Selecting the optimal checkpoint for deployment requires comprehensive evaluation beyond simple convergence metrics.

### Evaluation Workflow

The evaluation process uses multiple scripts to assess checkpoint quality:

```bash
# Monitor and evaluate checkpoints during training
python3 tf_checkpoint_evaluate.py ../../models/<model_name>/checkpoints --num-trials=3

# Analyze overall performance metrics
python plot_flight_metrics.py ../../models/<model_name>/evaluations

# Examine specific trial behaviors
python3 plot_flight.py ../../models/<model_name>/evaluations/<checkpoint_name>/trial-X.csv
```

Sources: [examples/README.md:75-90]()

### Selection Criteria

| Criterion | Description | Evaluation Method |
|-----------|-------------|-------------------|
| **Convergence** | Model stability after ~2,000,000 timesteps | `plot_flight_metrics.py` analysis |
| **Low Oscillations** | Minimal output oscillations in real-world deployment | Motor response analysis |
| **Setpoint Tracking** | Accurate response to control commands | Multi-trial evaluation |
| **Stability Margins** | Robustness to disturbances and noise | Random setpoint testing |

**Critical Note**: Low Mean Absolute Error (MAE) alone is insufficient for deployment selection. Controllers optimized purely for error minimization may exhibit excessive oscillations similar to over-tuned PID controllers.

Sources: [examples/README.md:92-94](), [examples/README.md:104-108]()

## Performance Validation Pipeline

### Checkpoint Evaluation Process

```mermaid
sequenceDiagram
    participant Training as "ppo_baselines_train.py"
    participant Monitor as "tf_checkpoint_evaluate.py"
    participant Evaluator as "Checkpoint Evaluator"
    participant Storage as "Evaluation Storage"
    participant Analyzer as "Metrics Analyzer"
    
    Training->>Storage: Save checkpoint every 100k timesteps
    Monitor->>Storage: Detect new checkpoint
    Monitor->>Evaluator: Load checkpoint for evaluation
    Evaluator->>Evaluator: Run num-trials random setpoints
    Evaluator->>Storage: Save trial results to evaluations/
    
    Note over Analyzer: Performance Analysis
    Analyzer->>Storage: Load evaluation data
    Analyzer->>Analyzer: plot_flight_metrics.py
    Analyzer->>Analyzer: plot_flight.py for specific trials
    Analyzer->>Analyzer: Assess oscillation characteristics
```

Sources: [examples/README.md:68-80]()

## Real-World Deployment Considerations

### Performance Challenges

The transition from simulation to real hardware introduces several critical challenges:

1. **Motor Oscillations**: The primary challenge in real-world deployment is minimizing motor oscillations that don't appear in simulation
2. **Reality Gap**: Differences between simulated and real-world physics affect controller performance  
3. **Hardware Limitations**: Real flight controllers have computational and timing constraints

Sources: [examples/README.md:115-119]()

### Recommended Deployment Practices

| Practice | Implementation | Validation Method |
|----------|----------------|-------------------|
| **Multi-Agent Training** | Train multiple agents with different random seeds | Select best-performing agent |
| **Oscillation Metrics** | Incorporate damping ratio and motor response metrics | Analyze step response characteristics |
| **Domain Randomization** | Add simulation variations during training | Test robustness across conditions |
| **Progressive Testing** | Validate at each conversion stage | Compare behavior before/after transformation |

Sources: [examples/README.md:98-100](), [examples/README.md:117-119]()

### Hardware Integration Verification

Before deploying to real quadcopters, the following verification steps are recommended:

1. **Protobuf Model Testing**: Verify the converted `.pb` file maintains expected performance characteristics
2. **Neuroflight Build Validation**: Ensure successful compilation through the `neuroflight.mk` build system
3. **Bench Testing**: Test motor responses and control signals before flight
4. **Controlled Flight Testing**: Begin with tethered or restricted flight scenarios

Sources: [examples/README.md:137-140]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/README.md](tests/README.md)
- [tests/check_sim_stability.py](tests/check_sim_stability.py)
- [tests/test_axis.py](tests/test_axis.py)
- [tests/test_start_sim.py](tests/test_start_sim.py)
- [tests/test_step_sim.py](tests/test_step_sim.py)

</details>



This document covers the testing framework for validating GymFC installations and aircraft model configurations. The testing system provides tools to verify that the simulation environment, plugins, aircraft models, and sensor systems are functioning correctly before integration with reinforcement learning environments.

For information about training and monitoring, see [Training and Examples](#6). For details about the core simulation architecture being tested, see [Core Architecture](#3).

## Testing Framework Overview

GymFC includes a comprehensive testing suite designed to validate different aspects of the simulation stack in a specific order. The tests progress from basic connectivity verification to detailed stability analysis and sensor validation.

### Test Execution Sequence

```mermaid
flowchart TD
    Start["Start Testing"] --> TestStart["test_start_sim.py<br/>Basic Plugin Loading"]
    TestStart --> CheckStability["check_sim_stability.py<br/>(Optional) Model Stability"]
    CheckStability --> TestStep["test_step_sim.py<br/>Motor Command Validation"]
    TestStep --> TestAxis["test_axis.py<br/>IMU Orientation Validation"]
    TestAxis --> Complete["Testing Complete"]
    
    TestStart --> |"Failure"| Debug1["Debug Plugin/Model Issues"]
    CheckStability --> |"Instability Detected"| Debug2["Debug Physics Settings"]
    TestStep --> |"Wrong Motor Response"| Debug3["Debug Motor Configuration"]
    TestAxis --> |"Wrong IMU Response"| Debug4["Debug Sensor Configuration"]
```

Sources: [tests/README.md:1-54]()

### Test Architecture Components

The testing framework creates minimal `FlightControlEnv` subclasses that implement the required abstract methods with stub implementations, allowing focus on specific validation aspects.

```mermaid
graph TB
    subgraph "Test Environment Classes"
        TestSim["Sim Classes<br/>(test-specific)"]
        BaseEnv["FlightControlEnv<br/>(Base Class)"]
    end
    
    subgraph "Test Scripts"
        StartSim["test_start_sim.py"]
        StepSim["test_step_sim.py"] 
        AxisTest["test_axis.py"]
        StabilityCheck["check_sim_stability.py"]
    end
    
    subgraph "Validation Targets"
        PluginLoad["Plugin Loading"]
        MotorControl["Motor Commands"]
        SensorData["IMU/ESC Sensors"]
        ModelStability["Physics Stability"]
    end
    
    subgraph "External Dependencies"
        Gazebo["Gazebo Simulator"]
        PyGazebo["py3gazebo<br/>(Optional)"]
        Matplotlib["matplotlib<br/>(Optional)"]
    end
    
    TestSim --> BaseEnv
    StartSim --> TestSim
    StepSim --> TestSim
    AxisTest --> TestSim
    StabilityCheck --> TestSim
    
    StartSim --> PluginLoad
    StepSim --> MotorControl
    AxisTest --> SensorData
    StabilityCheck --> ModelStability
    
    TestSim --> Gazebo
    StabilityCheck --> PyGazebo
    StabilityCheck --> Matplotlib
```

Sources: [tests/test_start_sim.py:6-19](), [tests/test_step_sim.py:18-32](), [tests/test_axis.py:45-51]()

## Core Test Scripts

### Basic Connectivity Test

The `test_start_sim.py` script provides the simplest validation test, confirming that Gazebo plugins and aircraft models load correctly.

| Test Component | Validation |
|----------------|------------|
| Plugin Loading | FlightControllerPlugin and AircraftConfigPlugin initialize |
| Model Loading | Aircraft SDF file parses and loads in Gazebo |
| World Setup | Training rig and physics environment configure properly |

```mermaid
sequenceDiagram
    participant Script as "test_start_sim.py"
    participant Sim as "Sim Environment"
    participant Gazebo as "Gazebo Process"
    participant Plugin as "Flight Plugins"
    
    Script->>Sim: "Initialize with aircraft config"
    Sim->>Gazebo: "Launch with attitude.world"
    Gazebo->>Plugin: "Load FlightControllerPlugin"
    Gazebo->>Plugin: "Load AircraftConfigPlugin"
    Plugin-->>Gazebo: "Initialization complete"
    Gazebo-->>Sim: "World ready"
    Sim->>Gazebo: "render().wait()"
    Note over Script,Plugin: "GUI displays aircraft in training rig"
```

The test creates a minimal `Sim` class with stub implementations of required abstract methods from `FlightControlEnv`:

- `state()` - Returns aircraft state (stubbed)
- `desired_state()` - Returns target state (stubbed) 
- `is_done()` - Episode termination logic (stubbed)
- `on_observation()` - Observation processing (stubbed)
- `on_reset()` - Reset handling (stubbed)

Sources: [tests/test_start_sim.py:6-19](), [tests/README.md:7-21]()

### Motor Command Validation

The `test_step_sim.py` script validates motor command processing and simulation stepping with user-specified motor values.

```mermaid
graph LR
    subgraph "Input Processing"
        CLI["Command Line Arguments"]
        MotorValues["Motor Value Array"]
        Config["Aircraft Config Path"]
    end
    
    subgraph "Simulation Loop"
        Reset["env.reset()"]
        StepSim["env.step_sim(motor_values)"]
        ForceRead["Read env.force"]
        UserInput["User Input<br/>[enter] or 'q'"]
    end
    
    subgraph "Validation Points"
        MotorResponse["Motor Rotation Direction"]
        ForceGeneration["Force Vector Output"]
        StepTiming["Simulation Step Timing"]
    end
    
    CLI --> MotorValues
    CLI --> Config
    Config --> Reset
    Reset --> StepSim
    StepSim --> ForceRead
    ForceRead --> UserInput
    UserInput --> StepSim
    
    StepSim --> MotorResponse
    ForceRead --> ForceGeneration
    StepSim --> StepTiming
```

Key validation features:
- Manual motor value specification via command line arguments
- Interactive stepping with force vector display
- Configurable step delays for visual inspection
- Simulation time limit controls

Sources: [tests/test_step_sim.py:7-16](), [tests/test_step_sim.py:39-55](), [tests/README.md:38-44]()

### IMU and Sensor Validation

The `test_axis.py` script systematically tests IMU orientation and motor axis mapping using predefined motor command sequences.

```mermaid
graph TD
    subgraph "Motor Command Sequences"
        RollLeft["Roll Left<br/>[1,1,0,0]"]
        RollRight["Roll Right<br/>[0,0,1,1]"]
        PitchForward["Pitch Forward<br/>[1,0,1,0]"]
        PitchBack["Pitch Backwards<br/>[0,1,0,1]"]
        YawCCW["Yaw CCW<br/>[1,0,0,1]"]
        YawCW["Yaw CW<br/>[0,1,1,0]"]
    end
    
    subgraph "Sensor Readings"
        AngularVel["IMU Angular Velocity<br/>env.imu_angular_velocity_rpy"]
        LinearAccel["IMU Linear Acceleration<br/>env.imu_linear_acceleration_xyz"]
        Orientation["IMU Orientation<br/>env.imu_orientation_quat"]
        MotorSpeed["ESC Motor Speed<br/>env.esc_motor_angular_velocity"]
    end
    
    subgraph "Validation Checks"
        AxisMapping["Axis Direction Mapping"]
        SensorData["Sensor Data Availability"]
        ResponseMagnitude["Response Magnitude"]
    end
    
    RollLeft --> AngularVel
    RollRight --> AngularVel
    PitchForward --> AngularVel
    PitchBack --> AngularVel
    YawCCW --> AngularVel
    YawCW --> AngularVel
    
    AngularVel --> AxisMapping
    LinearAccel --> SensorData
    Orientation --> SensorData
    MotorSpeed --> ResponseMagnitude
```

The test systematically applies each motor command pattern and displays:
- Roll, Pitch, Yaw angular velocities in rad/s
- X, Y, Z linear accelerations
- Quaternion orientation (X, Y, Z, W)
- Individual motor angular velocities (when available)

Sources: [tests/test_axis.py:8-21](), [tests/test_axis.py:32-36](), [tests/README.md:46-53]()

## Stability Testing Tools

### Model Stability Analysis

The `check_sim_stability.py` script provides advanced stability testing by monitoring aircraft component positions during high-stress motor commands. This test requires optional dependencies `py3gazebo` and `matplotlib`.

```mermaid
graph TB
    subgraph "Data Collection"
        GazeboMsgs["Gazebo Pose Messages<br/>/gazebo/default/pose/info"]
        PoseCallback["pose_callback()<br/>60Hz Update Rate"]
        EdgeComputation["compute_edges()<br/>Distance Matrix"]
    end
    
    subgraph "Stability Analysis"
        DistanceTracking["Component Distance Tracking"]
        ThresholdCheck["Threshold Comparison<br/>(1e-6 meters default)"]
        DriftDetection["Model Drift Detection"]
    end
    
    subgraph "Motor Stress Testing"
        SingleMotor["Individual Motor Tests<br/>[1,0,0,0] variants"]
        AxisCombinations["Axis Combinations<br/>[1,1,0,0] variants"]
        ComplexPatterns["Complex Patterns<br/>[1,1,1,0] variants"]
    end
    
    subgraph "Visualization"
        Plot3D["3D Scatter Plot<br/>Angular Velocity Space"]
        ColorMapping["Color-Coded Stability<br/>Distance Sum"]
        StabilityBounds["Stability Region Boundary"]
    end
    
    GazeboMsgs --> PoseCallback
    PoseCallback --> EdgeComputation
    EdgeComputation --> DistanceTracking
    DistanceTracking --> ThresholdCheck
    ThresholdCheck --> DriftDetection
    
    SingleMotor --> DistanceTracking
    AxisCombinations --> DistanceTracking
    ComplexPatterns --> DistanceTracking
    
    DriftDetection --> Plot3D
    DriftDetection --> ColorMapping
    Plot3D --> StabilityBounds
```

The stability test uses a `GazeboMessageHandler` class that:
- Subscribes to Gazebo pose information at ~60Hz
- Computes distance matrices between aircraft subcomponents
- Tracks changes in component distances over time
- Identifies instability when distance changes exceed threshold

Sources: [tests/check_sim_stability.py:19-44](), [tests/check_sim_stability.py:70-86](), [tests/README.md:22-36]()

### Stability Data Processing

```mermaid
flowchart LR
    subgraph "Data Collection Phase"
        MotorRamp["Motor Command Ramping"]
        PoseTracking["Component Pose Tracking"]
        AngularVelLog["Angular Velocity Logging"]
    end
    
    subgraph "Analysis Phase"
        EdgeCalc["Edge Distance Calculation"]
        DriftSum["Total Drift Summation"]
        ThresholdComp["Threshold Comparison"]
    end
    
    subgraph "Visualization Phase"
        DataNorm["Data Normalization"]
        ColorMap["Color Mapping<br/>(plasma colormap)"]
        Plot3D["3D Visualization"]
    end
    
    MotorRamp --> PoseTracking
    PoseTracking --> AngularVelLog
    AngularVelLog --> EdgeCalc
    EdgeCalc --> DriftSum
    DriftSum --> ThresholdComp
    ThresholdComp --> DataNorm
    DataNorm --> ColorMap
    ColorMap --> Plot3D
```

The `DataLogger` class processes results by:
- Synchronizing pose data with angular velocity measurements
- Computing stability boundaries in angular velocity space
- Generating 3D visualizations with color-coded stability regions
- Identifying minimum rates where instability occurs

Sources: [tests/check_sim_stability.py:233-268](), [tests/check_sim_stability.py:323-377]()

## Test Configuration and Usage

### Command Line Interface

All test scripts follow a consistent command line interface pattern:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `aircraftconfig` | Path to aircraft SDF file | `../modules/digitaltwins/nf1/model.sdf` |
| `--gymfc-config` | Override default configuration | `./custom_gymfc.ini` |
| `--verbose` | Enable verbose logging | `--verbose` |
| `--max-sim-time` | Simulation duration limit | `--max-sim-time=5.0` |

### Test-Specific Parameters

**test_step_sim.py**:
- `value` (required): Motor command values (one per motor)
- `--delay`: Step delay for visual inspection

**test_axis.py**:
- `--scale`: Motor command scaling factor

**check_sim_stability.py**:
- `--gazebo-version`: Gazebo version for message compatibility
- `--gazebo-port`/`--gazebo-host`: Gazebo connection parameters
- `--render`: Launch Gazebo GUI during testing

Sources: [tests/test_step_sim.py:41-47](), [tests/test_axis.py:55-61](), [tests/check_sim_stability.py:398-406]()

### Integration with CI/CD

The testing framework integrates with the broader GymFC development workflow:

```mermaid
graph LR
    subgraph "Development Cycle"
        CodeChange["Code Changes"]
        LocalTest["Local Testing"]
        CITrigger["CI Pipeline"]
    end
    
    subgraph "Test Execution"
        BasicTests["Basic Connectivity"]
        StabilityTests["Stability Validation"]
        SensorTests["Sensor Validation"]
    end
    
    subgraph "Validation Gates"
        PluginCheck["Plugin Loading"]
        PhysicsCheck["Physics Stability"]
        SensorCheck["Sensor Accuracy"]
    end
    
    CodeChange --> LocalTest
    LocalTest --> CITrigger
    CITrigger --> BasicTests
    BasicTests --> StabilityTests
    StabilityTests --> SensorTests
    
    BasicTests --> PluginCheck
    StabilityTests --> PhysicsCheck
    SensorTests --> SensorCheck
```

The test suite provides validation checkpoints for ensuring that modifications to the GymFC codebase, Gazebo plugins, or aircraft models maintain simulation fidelity and stability.

Sources: [tests/README.md:1-6]()

---

# Page: Core Tests

# Core Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/README.md](tests/README.md)
- [tests/test_start_sim.py](tests/test_start_sim.py)
- [tests/test_step_sim.py](tests/test_step_sim.py)

</details>



## Purpose and Scope

The core tests provide essential validation functionality for GymFC installations and aircraft model integration. These tests verify that the simulation environment can correctly initialize, load digital twin models, and execute basic flight control operations before developing custom environments or training controllers.

For information about stability testing and motor model validation, see [Stability Testing](#7.2). For training-specific testing and evaluation, see [Monitoring and Evaluation](#6.2).

## Overview

The core testing framework consists of minimal test environments that extend `FlightControlEnv` to validate fundamental simulation functionality. The tests are designed to be executed in a specific sequence to progressively verify system components from basic initialization to interactive simulation control.

## Test Execution Workflow

The core tests follow a sequential validation approach where each test builds upon the functionality verified by the previous test:

```mermaid
flowchart TD
    Start["Test Execution Start"] --> StartSim["test_start_sim.py<br/>Plugin & Model Loading"]
    StartSim --> StepSim["test_step_sim.py<br/>Motor Control & Stepping"]
    StepSim --> AxisTest["test_axis.py<br/>IMU Orientation Validation"]
    AxisTest --> Complete["Core Validation Complete"]
    
    StartSim --> StartFail["Plugin/Model<br/>Load Failure"]
    StepSim --> StepFail["Motor Control<br/>Failure"]
    AxisTest --> AxisFail["IMU Orientation<br/>Failure"]
    
    StartFail --> Debug1["Check SDF Path<br/>Check Plugin Build"]
    StepFail --> Debug2["Check Motor Numbering<br/>Check Control Signals"]
    AxisFail --> Debug3["Check IMU Configuration<br/>Check Aircraft Orientation"]
```

Sources: [tests/README.md:5-54]()

## Test Architecture

The core tests implement a simplified testing architecture that isolates simulation functionality from environment-specific logic:

```mermaid
classDiagram
    class FlightControlEnv {
        +__init__(aircraft_config, config_filepath, verbose)
        +reset()
        +step_sim(action)
        +render()
        +close()
        +is_done()
        +state()
        +desired_state()
    }
    
    class TestStartSim_Sim {
        +__init__(aircraft_config, config, verbose)
        +state() pass
        +desired_state() pass
        +is_done() pass
        +on_observation() pass
        +on_reset() pass
    }
    
    class TestStepSim_Sim {
        +__init__(aircraft_config, config_filepath, max_sim_time, verbose)
        +max_sim_time: float
        +state() pass
        +desired_state() pass
        +is_done() bool
        +on_observation(ob) pass
        +on_reset() pass
    }
    
    FlightControlEnv <|-- TestStartSim_Sim
    FlightControlEnv <|-- TestStepSim_Sim
    
    TestStartSim_Sim : render().wait()
    TestStepSim_Sim : step_sim(action)
```

Sources: [tests/test_start_sim.py:6-19](), [tests/test_step_sim.py:18-37]()

## Basic Simulation Start Test

The `test_start_sim.py` script provides the fundamental "hello world" test for GymFC. It creates a minimal `Sim` class that extends `FlightControlEnv` with stub implementations of required abstract methods.

### Implementation Details

The test implements a minimal environment class:

- **Class**: `Sim` extends `FlightControlEnv` [tests/test_start_sim.py:6-19]()
- **Constructor**: Accepts `aircraft_config`, `config`, and `verbose` parameters [tests/test_start_sim.py:7-8]()
- **Abstract Methods**: Provides pass-through implementations for `state()`, `desired_state()`, `is_done()`, `on_observation()`, and `on_reset()` [tests/test_start_sim.py:10-19]()

### Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant TestScript as "test_start_sim.py"
    participant Sim as "Sim(FlightControlEnv)"
    participant Gazebo as "Gazebo Simulator"
    participant Plugins as "FlightControllerPlugin"
    
    User->>TestScript: "python3 test_start_sim.py <sdf_path>"
    TestScript->>Sim: "__init__(aircraft_config, config, verbose)"
    Sim->>Gazebo: "Initialize simulation world"
    Sim->>Plugins: "Load FlightControllerPlugin"
    Plugins->>Gazebo: "Register with simulation"
    TestScript->>Sim: "render()"
    Sim->>Gazebo: "Start rendering"
    TestScript->>Sim: "wait()"
    Note over Sim,Gazebo: "Simulation runs until user terminates"
```

Sources: [tests/test_start_sim.py:21-31]()

## Interactive Simulation Stepping Test

The `test_step_sim.py` script provides interactive simulation control for validating motor commands and simulation stepping functionality.

### Core Functions

**`step_sim(env, ac, delay=0)`**: Main testing loop that applies actions and waits for user input [tests/test_step_sim.py:7-16]()
- Resets environment and enters interactive loop
- Applies motor command `ac` using `env.step_sim()`
- Displays force values via `env.force`
- Waits for user input between steps

**`Sim` Class Extensions**: Adds time-based termination logic [tests/test_step_sim.py:18-37]()
- **`max_sim_time`**: Configurable simulation duration limit [tests/test_step_sim.py:22]()
- **`is_done()`**: Returns `True` when `sim_time > max_sim_time` [tests/test_step_sim.py:30-31]()

### Command Line Interface

The script accepts multiple motor control values and configuration options:

| Parameter | Type | Description |
|-----------|------|-------------|
| `aircraftconfig` | string | Path to aircraft SDF file |
| `value` | float[] | Motor control signals (one per motor) |
| `--gymfc-config` | string | Override default GymFC configuration |
| `--delay` | float | Delay between simulation steps |
| `--max-sim-time` | float | Maximum simulation duration |
| `--verbose` | flag | Enable verbose output |

Sources: [tests/test_step_sim.py:41-47]()

### Simulation Control Flow

```mermaid
flowchart TD
    Start["Parse Arguments"] --> Init["env = Sim(aircraft_config, ...)"]
    Init --> Render["env.render()"]
    Render --> Reset["env.reset()"]
    Reset --> StepLoop["env.step_sim(motor_values)"]
    StepLoop --> PrintForce["print('F=', env.force)"]
    PrintForce --> UserInput["input('[enter] = Step, q = Quit')"]
    UserInput --> CheckQuit{"input == 'q' or<br/>env.is_done()"}
    CheckQuit -->|"No"| StepLoop
    CheckQuit -->|"Yes"| Close["env.close()"]
    Close --> End["Exit"]
```

Sources: [tests/test_step_sim.py:7-16](), [tests/test_step_sim.py:52-54]()

## Usage Examples

### Basic Simulation Start

```bash
python3 test_start_sim.py ../modules/digitaltwins/nf1/model.sdf
```

### Interactive Motor Control

```bash
python3 test_step_sim.py ../modules/digitaltwins/nf1/model.sdf 0 1 1 0 --delay 0.1
```

This command applies motor values `[0, 1, 1, 0]` to a 4-motor aircraft with a 0.1-second delay between steps.

Sources: [tests/README.md:11-17](), [tests/README.md:41-44]()

## Error Handling and Validation

The core tests implement basic error handling patterns:

- **Simulation Timeout**: `test_step_sim.py` includes `max_sim_time` to prevent infinite execution [tests/test_step_sim.py:22]()
- **User Termination**: Interactive loop supports 'q' command for graceful exit [tests/test_step_sim.py:14-15]()
- **Environment Cleanup**: Calls `env.close()` to properly terminate simulation [tests/test_step_sim.py:16]()

Expected outcomes for successful tests:
- **test_start_sim.py**: Aircraft model appears in center of Gazebo world
- **test_step_sim.py**: Motors respond to control signals, force values display correctly

Sources: [tests/README.md:20-21](), [tests/test_step_sim.py:14-16]()

---

# Page: Stability Testing

# Stability Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/check_sim_stability.py](tests/check_sim_stability.py)
- [tests/dyno.py](tests/dyno.py)
- [tests/test_axis.py](tests/test_axis.py)

</details>



The stability testing suite provides tools for validating simulation accuracy, motor model behavior, and physical consistency in GymFC environments. These tools help ensure that the Gazebo-based digital twin maintains realistic physics and stable behavior during training and evaluation.

For information about core simulation testing, see [Core Tests](#7.1). For general testing frameworks and CI/CD validation, see [CI/CD](#8.2).

## Overview

GymFC includes three primary stability testing tools that address different aspects of simulation validation:

| Tool | Purpose | Primary Focus |
|------|---------|---------------|
| `dyno.py` | Motor model validation | Motor response characteristics |
| `test_axis.py` | Axis response testing | Aircraft attitude control validation |
| `check_sim_stability.py` | Model drift detection | Physics engine stability monitoring |

These tools work by creating specialized `FlightControlEnv` instances and monitoring various aspects of the simulation behavior over time.

## Testing Architecture

The stability testing framework follows a modular design where each tool extends the base `FlightControlEnv` to create specialized testing environments:

```mermaid
graph TB
    subgraph "Stability Testing Tools"
        DynoTool["dyno.py<br/>Motor Validation"]
        AxisTool["test_axis.py<br/>Axis Response Testing"]
        StabilityTool["check_sim_stability.py<br/>Model Drift Detection"]
    end
    
    subgraph "Base Framework"
        FlightControlEnv["FlightControlEnv<br/>Base Environment"]
        GazeboSim["Gazebo Simulation"]
        FlightPlugin["FlightControllerPlugin"]
    end
    
    subgraph "Data Collection"
        CSVOutput["CSV Data Files"]
        RealTimePlots["Real-time Visualization"]
        StabilityMetrics["Stability Metrics"]
    end
    
    subgraph "External Monitoring"
        PyGazebo["pygazebo<br/>Pose Monitoring"]
        PoseData["Pose Messages"]
    end
    
    DynoTool --> FlightControlEnv
    AxisTool --> FlightControlEnv
    StabilityTool --> FlightControlEnv
    
    FlightControlEnv --> GazeboSim
    GazeboSim --> FlightPlugin
    
    DynoTool --> CSVOutput
    AxisTool --> RealTimePlots
    StabilityTool --> StabilityMetrics
    
    StabilityTool --> PyGazebo
    PyGazebo --> PoseData
    PoseData --> StabilityMetrics
```

Sources: [tests/dyno.py:41-45](), [tests/test_axis.py:45-49](), [tests/check_sim_stability.py:222-228]()

## Motor Model Validation

The `dyno.py` tool emulates a dynamometer test bench for validating motor models by applying controlled inputs and measuring motor response characteristics.

### Dyno Testing Workflow

```mermaid
flowchart TD
    Start["Start Dyno Test"]
    InitEnv["Initialize Sim Environment<br/>dyno.Sim()"]
    SetInput["Configure Input Type<br/>step or ramp"]
    
    subgraph "Test Execution"
        ApplyCommand["Apply Motor Command<br/>step_input()"]
        MeasureResponse["Measure Response<br/>- Angular Velocity<br/>- Force<br/>- Torque"]
        LogData["Log Timestamped Data<br/>env.sim_time, command, velocity, force, torque"]
        CheckTime["Check Max Sim Time"]
    end
    
    SaveCSV["Save Results to CSV<br/>np.savetxt()"]
    PlotResults["Generate Analysis Plots"]
    
    Start --> InitEnv
    InitEnv --> SetInput
    SetInput --> ApplyCommand
    ApplyCommand --> MeasureResponse
    MeasureResponse --> LogData
    LogData --> CheckTime
    CheckTime -->|Continue| ApplyCommand
    CheckTime -->|Done| SaveCSV
    SaveCSV --> PlotResults
```

The dyno tool supports two input types:

- **Step Input**: Applies maximum command for half the simulation time, then drops to zero
- **Ramp Input**: Gradually increases command to maximum, then decreases back to zero

Key measurements captured include:
- `env.esc_motor_angular_velocity` - Motor rotational speed
- `env.esc_force` - Generated thrust force  
- `env.esc_torque` - Motor torque output

Sources: [tests/dyno.py:8-40](), [tests/dyno.py:46-66]()

## Axis Response Testing

The `test_axis.py` tool provides interactive testing of aircraft response to different motor command combinations, validating that the simulation produces expected attitude changes.

### Motor Command Patterns

The tool tests predefined motor command patterns that should produce specific aircraft movements:

| Command Pattern | Expected Response | Motor Values |
|----------------|-------------------|--------------|
| `[1, 1, 0, 0]` | Roll Left | Front motors active |
| `[0, 0, 1, 1]` | Roll Right | Rear motors active |
| `[1, 0, 1, 0]` | Pitch Forward | Diagonal motors |
| `[0, 1, 0, 1]` | Pitch Backward | Opposite diagonal |
| `[1, 0, 0, 1]` | Yaw CCW | Cross pattern |
| `[0, 1, 1, 0]` | Yaw CW | Opposite cross |

### Interactive Testing Loop

```mermaid
sequenceDiagram
    participant User
    participant TestTool as "test_axis.py"
    participant SimEnv as "Sim Environment"
    participant Gazebo as "Gazebo Simulation"
    
    User->>TestTool: Start axis test
    TestTool->>SimEnv: Initialize with aircraft config
    TestTool->>SimEnv: env.render() for visualization
    
    loop "For each motor command pattern"
        TestTool->>SimEnv: env.reset()
        TestTool->>SimEnv: env.step_sim(motor_command)
        SimEnv->>Gazebo: Send motor commands
        Gazebo->>SimEnv: Return sensor data
        TestTool->>TestTool: Display IMU data<br/>Roll, Pitch, Yaw rates<br/>Linear acceleration<br/>Quaternion orientation
        TestTool->>User: Show current readings
        User->>TestTool: Input command (enter/n/q)
        alt "Continue current test"
            TestTool->>SimEnv: env.step_sim(same_command)
        else "Next command pattern"
            TestTool->>TestTool: Load next motor pattern
        else "Quit testing"
            TestTool->>SimEnv: env.close()
        end
    end
```

The tool displays real-time sensor data including:
- `env.imu_angular_velocity_rpy` - Roll, pitch, yaw rates
- `env.imu_linear_acceleration_xyz` - Linear acceleration components
- `env.imu_orientation_quat` - Quaternion orientation
- `env.esc_motor_angular_velocity` - Individual motor speeds (if available)

Sources: [tests/test_axis.py:7-43](), [tests/test_axis.py:53-69]()

## Model Stability Monitoring

The `check_sim_stability.py` tool provides comprehensive monitoring of simulation stability by detecting model drift and physics engine inconsistencies.

### Stability Detection Method

The stability monitor uses a novel approach based on measuring distances between aircraft subcomponents:

```mermaid
graph TB
    subgraph "Aircraft Model Components"
        Motor1["Motor 1"]
        Motor2["Motor 2"] 
        Motor3["Motor 3"]
        Motor4["Motor 4"]
        Body["Aircraft Body"]
        IMU["IMU Sensor"]
    end
    
    subgraph "Distance Matrix Computation"
        DistMatrix["Distance Matrix<br/>compute_edges()"]
        EdgeCalc["Edge Calculations<br/>np.linalg.norm(points[i] - points[j])"]
    end
    
    subgraph "Stability Analysis"
        RefMatrix["Reference Distance Matrix<br/>Initial State"]
        DiffCalc["Difference Calculation<br/>abs(current - reference)"]
        Threshold["Threshold Check<br/>diff > threshold"]
        InstabilityDetect["Instability Detection"]
    end
    
    Motor1 --> DistMatrix
    Motor2 --> DistMatrix
    Motor3 --> DistMatrix
    Motor4 --> DistMatrix
    Body --> DistMatrix
    IMU --> DistMatrix
    
    DistMatrix --> EdgeCalc
    EdgeCalc --> RefMatrix
    EdgeCalc --> DiffCalc
    RefMatrix --> DiffCalc
    DiffCalc --> Threshold
    Threshold --> InstabilityDetect
```

### Concurrent Monitoring Architecture

The stability checker uses a multi-threaded architecture to simultaneously run the simulation and monitor pose data:

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant SimThread as "Simulation Thread"
    participant MonitorThread as "Monitoring Thread"
    participant PyGazebo as "pygazebo"
    participant GazeboSim as "Gazebo"
    
    Main->>SimThread: Start simulation thread<br/>step_loop()
    Main->>MonitorThread: Start monitoring thread<br/>GazeboMessageHandler.start_loop()
    
    par "Simulation Execution"
        SimThread->>GazeboSim: Execute motor commands
        SimThread->>SimThread: Log aircraft I/O data
        Note over SimThread: Tests various motor combinations<br/>with ramp inputs
    and "Pose Monitoring"
        MonitorThread->>PyGazebo: Connect to Gazebo
        PyGazebo->>GazeboSim: Subscribe to /gazebo/default/pose/info
        loop "Continuous monitoring"
            GazeboSim->>PyGazebo: Publish pose data (60Hz)
            PyGazebo->>MonitorThread: pose_callback()
            MonitorThread->>MonitorThread: Compute distance matrix
            MonitorThread->>MonitorThread: Detect instabilities
            MonitorThread->>Main: Log stability data
        end
    end
    
    SimThread->>Main: Simulation complete
    MonitorThread->>Main: Monitoring complete
    Main->>Main: Generate stability plots
```

### Key Components

**GazeboMessageHandler Class**
- Subscribes to Gazebo pose messages at ~60Hz
- Computes distance matrices between aircraft subcomponents  
- Detects when distances change beyond threshold (default 1e-6 meters)
- Logs instability events with timestamps

**DataLogger Class**
- Stores aircraft I/O data and pose stability data
- Synchronizes data from both monitoring threads
- Processes results to identify stable vs unstable regions
- Generates 3D visualization plots

**Stability Testing Motor Patterns**
The tool tests 14 different motor command combinations including individual motors, axis pairs, and complex multi-motor patterns to stress-test the physics simulation.

Sources: [tests/check_sim_stability.py:19-143](), [tests/check_sim_stability.py:233-268](), [tests/check_sim_stability.py:145-200]()

## Usage Examples

### Running Motor Dyno Tests

```bash
# Step input test
python tests/dyno.py output.csv aircraft.sdf 0.8 --input-type step --max-sim-time 2.0

# Ramp input test  
python tests/dyno.py output.csv aircraft.sdf 0.8 --input-type ramp --max-sim-time 4.0 --render
```

### Interactive Axis Testing

```bash
# Test aircraft axis responses with visualization
python tests/test_axis.py aircraft.sdf --scale 0.5 --max-sim-time 5.0
```

### Stability Monitoring

```bash
# Check model stability with visualization
python tests/check_sim_stability.py aircraft.sdf --max-sim-time 10.0 --render --gazebo-version 11
```

These tools provide essential validation capabilities for ensuring that GymFC environments maintain physical consistency and realistic behavior during reinforcement learning training.

Sources: [tests/dyno.py:46-66](), [tests/test_axis.py:53-69](), [tests/check_sim_stability.py:396-441]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.travis.yml](.travis.yml)

</details>



This page provides comprehensive information for developers who want to contribute to the GymFC project. It covers the development environment setup, continuous integration pipeline, build processes, and contribution guidelines. For information about using GymFC environments and training, see [Training and Examples](#6). For installation instructions, see [Installation](#2.1).

## Development Environment Overview

GymFC uses a sophisticated development pipeline that integrates Docker containerization, Travis CI for automated testing, and standardized issue templates for community contributions. The development workflow is designed to ensure code quality and consistency across different environments.

### Development Pipeline Architecture

```mermaid
graph TD
    Developer["Developer"] --> LocalDev["Local Development"]
    Developer --> IssueTemplate["GitHub Issue Templates"]
    
    LocalDev --> BuildSystem["Build System"]
    LocalDev --> Testing["Local Testing"]
    
    IssueTemplate --> BugReport["bug_report.md"]
    IssueTemplate --> FeatureRequest["feature_request.md"]
    
    BuildSystem --> GitPush["git push"]
    GitPush --> TravisCI[".travis.yml"]
    
    TravisCI --> DockerPull["docker pull wil3/gymfc:testing"]
    DockerPull --> DockerRun["docker run"]
    DockerRun --> PipInstall["pip3 install ."]
    
    Testing --> UnitTests["Unit Tests"]
    Testing --> IntegrationTests["Integration Tests"]
    
    BugReport --> IssueTracking["GitHub Issues"]
    FeatureRequest --> IssueTracking
    IssueTracking --> ReviewProcess["Code Review"]
    ReviewProcess --> Merge["Merge to Main"]
```

Sources: [.travis.yml:1-17](), [.github/ISSUE_TEMPLATE/bug_report.md:1-36](), [.github/ISSUE_TEMPLATE/feature_request.md:1-21]()

## Continuous Integration Pipeline

The GymFC project uses Travis CI for automated building and testing. The CI pipeline is configured to handle the complex requirements of building both Python packages and Gazebo C++ plugins within a containerized environment.

### Travis CI Configuration

The Travis CI setup uses Docker to provide a consistent build environment that can handle the extended build times required for compiling Gazebo plugins and dependencies.

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `sudo` | `required` | Docker container access |
| `language` | `generic` | Multi-language support |
| `dist` | `bionic` | Ubuntu 18.04 LTS |
| `services` | `docker` | Container-based builds |

The build process follows these key steps:

1. **Docker Image Pull**: Uses pre-built `wil3/gymfc:testing` image containing all dependencies
2. **Volume Mount**: Mounts the Travis build directory to `/tmp/gymfc` in container
3. **Package Installation**: Executes `pip3 install .` within the container environment

### CI Build Flow

```mermaid
sequenceDiagram
    participant Travis as "Travis CI"
    participant Docker as "Docker Hub"
    participant Container as "Build Container"
    participant GymFC as "GymFC Package"
    
    Travis->>Docker: "docker pull wil3/gymfc:testing"
    Docker-->>Travis: "Pull complete"
    
    Travis->>Container: "docker run -v $TRAVIS_BUILD_DIR:/tmp/gymfc"
    Container->>Container: "cd /tmp/gymfc"
    Container->>GymFC: "pip3 install ."
    
    GymFC->>Container: "Build plugins"
    GymFC->>Container: "Install Python package"
    Container-->>Travis: "Build result"
```

Sources: [.travis.yml:4-15]()

The Travis configuration specifically addresses the challenge of extended build times by using Docker containers, as noted in the comment: "We need the docker container because we want to use the same running environment for the build and this can take over an hour exceeding the travis build timeout."

## Issue Templates and Contributing Process

GymFC provides structured issue templates to ensure consistent and actionable bug reports and feature requests. These templates guide contributors through providing the necessary information for effective issue resolution.

### Bug Report Template Structure

The bug report template enforces a systematic approach to issue reporting:

| Section | Required Information |
|---------|---------------------|
| **Prerequisites** | Ubuntu 18.04 verification, installation verification |
| **Description** | Clear bug description |
| **Steps to Reproduce** | Command-by-command reproduction with output |
| **Expected Behavior** | Expected vs actual behavior |
| **Additional Context** | Supplementary information |

Key requirements include:
- **Platform Verification**: Must be running Ubuntu 18.04
- **Installation Verification**: Must follow official installation instructions
- **Output Format**: Command output must be in fenced code blocks, not images
- **Searchability**: Text-based output enables issue search and resolution

### Contributing Guidelines

```mermaid
flowchart TD
    Start["New Contributor"] --> CheckIssue["Check Existing Issues"]
    CheckIssue --> IssueExists{"Issue Exists?"}
    
    IssueExists -->|Yes| CommentIssue["Comment on Issue"]
    IssueExists -->|No| CreateIssue["Create New Issue"]
    
    CreateIssue --> BugOrFeature{"Bug or Feature?"}
    BugOrFeature -->|Bug| BugTemplate["Use bug_report.md"]
    BugOrFeature -->|Feature| FeatureTemplate["Use feature_request.md"]
    
    BugTemplate --> FillTemplate["Fill Prerequisites & Steps"]
    FeatureTemplate --> DescribeSolution["Describe Solution"]
    
    FillTemplate --> SubmitIssue["Submit Issue"]
    DescribeSolution --> SubmitIssue
    CommentIssue --> SubmitIssue
    
    SubmitIssue --> Discussion["Community Discussion"]
    Discussion --> ApprovedWork{"Approved for Work?"}
    
    ApprovedWork -->|Yes| CreatePR["Create Pull Request"]
    ApprovedWork -->|No| Revise["Revise Proposal"]
    Revise --> Discussion
    
    CreatePR --> CodeReview["Code Review"]
    CodeReview --> Merge["Merge to Main"]
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:10-35](), [.github/ISSUE_TEMPLATE/feature_request.md:10-20]()

### Feature Request Process

Feature requests follow a structured evaluation process:

1. **Problem Definition**: Clear articulation of the problem being solved
2. **Solution Description**: Detailed explanation of the proposed solution
3. **Alternative Analysis**: Consideration of alternative approaches
4. **Context Provision**: Additional supporting information

The template specifically asks contributors to:
- Describe the problem with concrete examples
- Propose specific solutions rather than vague requests
- Consider and document alternative approaches
- Provide sufficient context for evaluation

## Development Best Practices

### Code Quality Standards

Based on the issue templates and CI configuration, GymFC maintains these development standards:

- **Environment Consistency**: All development must be verified on Ubuntu 18.04
- **Documentation**: All code changes must include appropriate documentation
- **Testing**: Changes must pass existing tests and include new tests where applicable
- **Reproducibility**: Issues must be reproducible with clear step-by-step instructions

### Development Workflow

The recommended development workflow integrates with the existing CI/CD pipeline:

1. **Local Setup**: Ensure Ubuntu 18.04 environment with proper dependencies
2. **Issue Creation**: Use appropriate issue template for bugs or features
3. **Development**: Make changes following existing code patterns
4. **Testing**: Verify changes work with local testing
5. **Submission**: Submit pull request referencing relevant issues
6. **CI Validation**: Allow Travis CI to validate the build
7. **Review**: Participate in code review process

Sources: [.travis.yml:1-17](), [.github/ISSUE_TEMPLATE/bug_report.md:14](), [.github/ISSUE_TEMPLATE/feature_request.md:1-21]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [gymfc/envs/assets/gazebo/plugins/CMakeLists.txt](gymfc/envs/assets/gazebo/plugins/CMakeLists.txt)

</details>



## Purpose and Scope

The GymFC build system uses CMake to compile C++ Gazebo plugins and generate protobuf message libraries required for simulation. This document covers the CMake configuration, dependency management, protobuf code generation, and plugin compilation process.

For information about automated builds and continuous integration, see [CI/CD](#8.2). For installation instructions including dependency setup, see [Installation](#2.1).

## CMake Configuration

The build system is centered around a single CMakeLists.txt file that configures the entire plugin compilation process. The configuration requires CMake 2.6 or higher and establishes the `gymfc_flightcontroller_plugin` project.

### Project Structure

```mermaid
graph TD
    CMakeLists["CMakeLists.txt<br/>Main build configuration"]
    Gazebo["find_package(gazebo)"]
    Protobuf["find_package(Protobuf)"]
    Includes["include_directories()"]
    Libraries["link_directories()"]
    
    CMakeLists --> Gazebo
    CMakeLists --> Protobuf
    CMakeLists --> Includes
    CMakeLists --> Libraries
    
    Gazebo --> |"GAZEBO_INCLUDE_DIRS"| Includes
    Gazebo --> |"GAZEBO_LIBRARY_DIRS"| Libraries
    Gazebo --> |"GAZEBO_CXX_FLAGS"| CMAKE_CXX_FLAGS
```

**CMake Project Configuration**

Sources: [gymfc/envs/assets/gazebo/plugins/CMakeLists.txt:1-3]()

## Dependency Management

The build system manages two critical dependencies: Gazebo simulator and Protocol Buffers. Version compatibility is strictly enforced to ensure proper plugin functionality.

### Gazebo Dependency

The system requires Gazebo 6.0 or higher and automatically discovers Gazebo installation paths. The configuration extracts protobuf import directories from Gazebo's include paths to ensure message compatibility.

```mermaid
graph LR
    find_package_gazebo["find_package(gazebo REQUIRED)"]
    version_check["Gazebo >= 6.0 check"]
    protobuf_dirs["Extract protobuf import dirs"]
    include_setup["Setup include directories"]
    
    find_package_gazebo --> version_check
    version_check --> protobuf_dirs
    protobuf_dirs --> include_setup
    
    protobuf_dirs --> |"gazebo-[0-9.]+/gazebo/msgs/proto"| PROTOBUF_IMPORT_DIRS
```

**Gazebo Version Enforcement**

| Minimum Version | Error Message |
|----------------|---------------|
| Gazebo 6.0 | "You need at least Gazebo 6.0. Your version: ${GAZEBO_VERSION}" |
| Protobuf 2.5.0 | "protobuf version: ${PROTOBUF_VERSION} not compatible, must be >= 2.5.0" |

Sources: [gymfc/envs/assets/gazebo/plugins/CMakeLists.txt:4-28]()

### Protobuf Dependency

Protocol Buffers enables structured communication between the Python environment and Gazebo plugins. The build system locates protobuf installations and validates version compatibility.

Sources: [gymfc/envs/assets/gazebo/plugins/CMakeLists.txt:8-22]()

## Protobuf Message Generation

The build system automatically generates C++ classes from `.proto` message definitions. Messages are categorized into control and sensor message groups for modular compilation.

### Message Categories

```mermaid
graph TB
    subgraph "Control Messages"
        MotorCommand["msgs/MotorCommand.proto"]
    end
    
    subgraph "Sensor Messages"
        Float["msgs/Float.proto"]
        Imu["msgs/Imu.proto"]
        EscSensor["msgs/EscSensor.proto"]
        State["msgs/State.proto"]
        Action["msgs/Action.proto"]
        Vector3d["vector3d.proto<br/>(from Gazebo)"]
        Quaternion["quaternion.proto<br/>(from Gazebo)"]
    end
    
    subgraph "Generated Libraries"
        control_msgs["libcontrol_msgs.so"]
        sensor_msgs["libsensor_msgs.so"]
    end
    
    MotorCommand --> PROTOBUF_GENERATE_CPP_CTRL
    Float --> PROTOBUF_GENERATE_CPP_SEN
    Imu --> PROTOBUF_GENERATE_CPP_SEN
    EscSensor --> PROTOBUF_GENERATE_CPP_SEN
    State --> PROTOBUF_GENERATE_CPP_SEN
    Action --> PROTOBUF_GENERATE_CPP_SEN
    Vector3d --> PROTOBUF_GENERATE_CPP_SEN
    Quaternion --> PROTOBUF_GENERATE_CPP_SEN
    
    PROTOBUF_GENERATE_CPP_CTRL --> control_msgs
    PROTOBUF_GENERATE_CPP_SEN --> sensor_msgs
```

**Message Generation Process**

The `PROTOBUF_GENERATE_CPP` macro creates corresponding `.pb.cc` and `.pb.h` files from each `.proto` definition. These generated files are compiled into shared libraries that both plugins link against.

Sources: [gymfc/envs/assets/gazebo/plugins/CMakeLists.txt:45-66]()

## Plugin Compilation

The build system compiles two main Gazebo plugins as shared libraries. Each plugin links against the Gazebo libraries and the generated protobuf message libraries.

### Plugin Build Targets

```mermaid
graph TD
    FlightControllerCpp["FlightControllerPlugin.cpp"]
    AircraftConfigCpp["AircraftConfigPlugin.cpp"]
    
    subgraph "Dependencies"
        control_msgs_lib["libcontrol_msgs.so"]
        sensor_msgs_lib["libsensor_msgs.so"]
        GAZEBO_LIBRARIES["${GAZEBO_LIBRARIES}"]
    end
    
    subgraph "Build Outputs"
        FlightControllerPlugin["libFlightControllerPlugin.so"]
        AircraftConfigPlugin["libAircraftConfigPlugin.so"]
    end
    
    FlightControllerCpp --> FlightControllerPlugin
    AircraftConfigCpp --> AircraftConfigPlugin
    
    control_msgs_lib --> FlightControllerPlugin
    sensor_msgs_lib --> FlightControllerPlugin
    GAZEBO_LIBRARIES --> FlightControllerPlugin
    
    control_msgs_lib --> AircraftConfigPlugin
    sensor_msgs_lib --> AircraftConfigPlugin
    GAZEBO_LIBRARIES --> AircraftConfigPlugin
```

**Plugin Linking Configuration**

| Plugin | Source File | Dependencies |
|--------|-------------|--------------|
| `FlightControllerPlugin` | `FlightControllerPlugin.cpp` | `control_msgs`, `sensor_msgs`, `${GAZEBO_LIBRARIES}` |
| `AircraftConfigPlugin` | `AircraftConfigPlugin.cpp` | `control_msgs`, `sensor_msgs`, `${GAZEBO_LIBRARIES}` |

Sources: [gymfc/envs/assets/gazebo/plugins/CMakeLists.txt:68-74]()

## Build Artifacts and Outputs

The build process generates several types of artifacts that are excluded from version control but essential for runtime operation.

### Generated Files and Directories

```mermaid
graph TD
    subgraph "Build Directory Structure"
        build_dir["build/"]
        cmake_files["CMakeFiles/"]
        cmake_cache["CMakeCache.txt"]
        makefile["Makefile"]
        cmake_scripts["*.cmake"]
    end
    
    subgraph "Generated Code"
        proto_headers["*.pb.h"]
        proto_sources["*.pb.cc"]
    end
    
    subgraph "Compiled Libraries"
        control_msgs_so["libcontrol_msgs.so"]
        sensor_msgs_so["libsensor_msgs.so"]
        flight_controller_so["libFlightControllerPlugin.so"]
        aircraft_config_so["libAircraftConfigPlugin.so"]
    end
    
    build_dir --> cmake_files
    build_dir --> cmake_cache
    build_dir --> makefile
    build_dir --> cmake_scripts
    build_dir --> proto_headers
    build_dir --> proto_sources
    build_dir --> control_msgs_so
    build_dir --> sensor_msgs_so
    build_dir --> flight_controller_so
    build_dir --> aircraft_config_so
```

**Gitignore Configuration**

The `.gitignore` file excludes all build artifacts to prevent committing generated files:

| Pattern | Purpose |
|---------|---------|
| `**/build` | Build directories |
| `**/CMakeFiles/*` | CMake internal files |
| `CMakeCache.txt` | CMake configuration cache |
| `Makefile` | Generated makefiles |
| `*.cmake` | CMake scripts |

Sources: [.gitignore:6-10]()

## Development Workflow

The build system supports incremental development through CMake's dependency tracking. Changes to source files trigger recompilation of affected targets while preserving unchanged artifacts.

### Build Dependencies Graph

```mermaid
graph TD
    proto_files["Proto Files<br/>*.proto"]
    cpp_sources["C++ Sources<br/>*.cpp"]
    cmake_config["CMakeLists.txt"]
    
    proto_generated["Generated Proto Code<br/>*.pb.cc, *.pb.h"]
    message_libs["Message Libraries<br/>libcontrol_msgs.so<br/>libsensor_msgs.so"]
    plugin_libs["Plugin Libraries<br/>libFlightControllerPlugin.so<br/>libAircraftConfigPlugin.so"]
    
    proto_files --> proto_generated
    cmake_config --> proto_generated
    proto_generated --> message_libs
    cpp_sources --> plugin_libs
    message_libs --> plugin_libs
    cmake_config --> plugin_libs
```

**Incremental Build Behavior**

- Modifying `.proto` files triggers protobuf regeneration and library recompilation
- Changing plugin `.cpp` sources only rebuilds affected plugin libraries
- CMakeLists.txt changes trigger full reconfiguration
- Generated files are automatically managed by CMake dependencies

Sources: [gymfc/envs/assets/gazebo/plugins/CMakeLists.txt:1-74]()

---

# Page: CI/CD

# CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)

</details>



## Purpose and Scope

This document covers the Continuous Integration and Continuous Deployment (CI/CD) pipeline for GymFC. The CI/CD system automates building, testing, and deploying the framework using Travis CI and Docker containers to handle the complex dependencies and long build times required for Gazebo integration.

For information about the build system and plugin compilation, see [Build System](#8.1). For contribution guidelines and development processes, see [Contributing](#8.3).

## Travis CI Pipeline

GymFC uses Travis CI for automated builds and testing. The pipeline is configured to handle the framework's complex dependencies and extended build times that can exceed standard CI limits.

### Pipeline Configuration

The Travis CI configuration uses a Docker-based approach to manage build complexity:

```mermaid
graph TB
    subgraph "Travis CI Environment"
        TriggerBuild["Build Trigger<br/>(Push/PR)"]
        TravisRunner["Travis Runner<br/>Ubuntu Bionic"]
        DockerPull["docker pull<br/>wil3/gymfc:testing"]
    end
    
    subgraph "Docker Build Environment"
        TestingImage["wil3/gymfc:testing<br/>Pre-built Dependencies"]
        MountCode["Mount Source Code<br/>/tmp/gymfc"]
        PipInstall["pip3 install .<br/>Build & Install"]
    end
    
    subgraph "Build Artifacts"
        InstalledPackage["Installed gymfc<br/>Python Package"]
        GazeboPlugins["Built Gazebo Plugins<br/>C++ Libraries"]
    end
    
    TriggerBuild --> TravisRunner
    TravisRunner --> DockerPull
    DockerPull --> TestingImage
    TestingImage --> MountCode
    MountCode --> PipInstall
    PipInstall --> InstalledPackage
    PipInstall --> GazeboPlugins
```

**Travis CI Pipeline Flow**

The pipeline executes these key stages as defined in [.travis.yml:4-16]():

| Stage | Action | Purpose |
|-------|--------|---------|
| `before-install` | `docker pull wil3/gymfc:testing` | Download pre-built environment |
| `install` | `docker run -v $TRAVIS_BUILD_DIR:/tmp/gymfc wil3/gymfc:testing "cd /tmp/gymfc && pip3 install ."` | Build and install in container |

Sources: [.travis.yml:1-17]()

## Docker Build Environment

The CI system uses Docker to provide a consistent build environment with all necessary dependencies pre-installed. This approach solves the timeout issues that would occur with installing Gazebo and DART dependencies during each build.

### Container Architecture

```mermaid
graph LR
    subgraph "Host Environment"
        TravisHost["Travis CI Host<br/>Ubuntu Bionic"]
        SourceCode["Source Code<br/>$TRAVIS_BUILD_DIR"]
    end
    
    subgraph "Docker Container: wil3/gymfc:testing"
        PreBuiltDeps["Pre-installed Dependencies<br/>- Gazebo<br/>- DART Physics<br/>- Python 3<br/>- CMake/Build Tools"]
        MountedSource["Mounted Source<br/>/tmp/gymfc"]
        BuildProcess["Build Process<br/>pip3 install"]
    end
    
    TravisHost --> PreBuiltDeps
    SourceCode --> MountedSource
    MountedSource --> BuildProcess
    PreBuiltDeps --> BuildProcess
```

**Docker Container Build Architecture**

The Docker approach provides several benefits:

- **Timeout Avoidance**: Pre-built dependencies prevent exceeding Travis CI's build time limits
- **Consistency**: Same environment for all builds regardless of runner variations  
- **Isolation**: Clean build environment for each pipeline execution
- **Dependency Management**: Complex Gazebo/DART installation handled in container image

Sources: [.travis.yml:1-3](), [.travis.yml:13-15]()

## Build Process Details

### Build Execution Flow

The CI build process follows this sequence:

```mermaid
sequenceDiagram
    participant Travis as "Travis CI"
    participant Docker as "Docker Engine"
    participant Container as "gymfc:testing Container"
    participant Source as "Mounted Source Code"
    
    Travis->>Docker: docker pull wil3/gymfc:testing
    Docker->>Container: Download pre-built image
    
    Travis->>Docker: docker run -v $TRAVIS_BUILD_DIR:/tmp/gymfc
    Docker->>Container: Mount source code volume
    
    Container->>Source: cd /tmp/gymfc
    Container->>Source: pip3 install .
    
    Note over Container,Source: Triggers setup.py build process
    
    Source->>Container: CMake configure Gazebo plugins
    Source->>Container: make build C++ plugins  
    Source->>Container: Install Python package
    
    Container->>Travis: Build success/failure status
```

**CI Build Execution Sequence**

### Build Configuration

The build matrix supports different Ubuntu distributions:

| Distribution | Purpose | Status |
|-------------|---------|--------|
| Ubuntu Bionic (18.04) | Primary build target | Active |

The configuration uses [.travis.yml:6-9]() to define the build matrix with support for Ubuntu Bionic Beaver.

Sources: [.travis.yml:6-16]()

## Timeout and Performance Considerations

The CI system is specifically designed to handle GymFC's extended build requirements:

### Build Time Challenges

- **Gazebo Installation**: Complex dependencies can take 30+ minutes
- **DART Physics Engine**: Additional compilation time for physics backend
- **Plugin Compilation**: C++ plugin builds add significant time
- **Travis Limits**: Standard builds timeout before completion

### Solution Strategy

The Docker-based approach addresses these challenges as noted in [.travis.yml:1-3]():

> "We need the docker container because we want to use the same running environment for the build and this can take over an hour exceeding the travis build timeout."

This strategy:
- Moves dependency installation to container image build (done offline)
- Reduces CI build time to just source compilation and installation
- Maintains consistent build environment across all pipeline runs

Sources: [.travis.yml:1-3]()

## Integration with Development Workflow

The CI/CD pipeline integrates with the broader GymFC development process:

```mermaid
graph TB
    subgraph "Development Process"
        CodeChanges["Code Changes<br/>Push/Pull Request"]
        LocalTesting["Local Development<br/>Manual Testing"]
    end
    
    subgraph "CI/CD Pipeline"
        TravisCI["Travis CI Build<br/>.travis.yml"]
        DockerBuild["Docker Build<br/>wil3/gymfc:testing"]
        Validation["Build Validation<br/>pip install success"]
    end
    
    subgraph "Quality Gates"
        BuildStatus["Build Status<br/>Pass/Fail"]
        MergeGate["Merge Gate<br/>PR Requirements"]
    end
    
    subgraph "Deployment Targets"
        DockerHub["Docker Hub<br/>Updated Images"]
        PackageRepo["Python Package<br/>Distribution"]
    end
    
    CodeChanges --> TravisCI
    LocalTesting --> CodeChanges
    
    TravisCI --> DockerBuild
    DockerBuild --> Validation
    Validation --> BuildStatus
    
    BuildStatus --> MergeGate
    MergeGate --> DockerHub
    MergeGate --> PackageRepo
```

**CI/CD Integration with Development Workflow**

The pipeline serves as a quality gate ensuring that:
- All dependencies build correctly
- Python package installation succeeds
- Gazebo plugins compile without errors
- Changes don't break the installation process

Sources: [.travis.yml:1-17]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE/bug_fix.md](.github/PULL_REQUEST_TEMPLATE/bug_fix.md)
- [.github/PULL_REQUEST_TEMPLATE/feature_change.md](.github/PULL_REQUEST_TEMPLATE/feature_change.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)

</details>



This document outlines the contribution process for the GymFC framework, including issue submission guidelines, pull request procedures, and development standards. It covers the workflow from initial issue creation through code review and integration into the main codebase.

For information about the build system and development environment setup, see [Build System](#8.1). For details about the CI/CD pipeline and automated testing, see [CI/CD](#8.2).

## Contribution Workflow

GymFC follows a structured contribution process that ensures quality and consistency across the multi-language codebase. The framework consists of Python environments interfacing with C++ Gazebo plugins, requiring careful coordination between components.

### Contribution Process Flow

```mermaid
flowchart TD
    Start["Developer identifies issue/feature"]
    CreateIssue["Create GitHub issue"]
    Discussion["Community discussion"]
    Approval["Maintainer approval"]
    Fork["Fork repository"]
    Branch["Create feature branch"]
    Develop["Implement changes"]
    Test["Run test suite"]
    PR["Create pull request"]
    Review["Code review process"]
    CI["CI/CD validation"]
    Merge["Merge to main"]
    
    Start --> CreateIssue
    CreateIssue --> Discussion
    Discussion --> Approval
    Approval --> Fork
    Fork --> Branch
    Branch --> Develop
    Develop --> Test
    Test --> PR
    PR --> Review
    Review --> CI
    CI --> Merge
    
    Review --> Develop
    CI --> Develop
```

Sources: [.github/pull_request_template.md:1-28](), [.github/PULL_REQUEST_TEMPLATE/feature_change.md:1-30]()

### Contributor Types and Roles

The project recognizes several types of contributions based on the `all-contributors` specification:

| Contribution Type | Description | Examples |
|------------------|-------------|----------|
| `code` | Source code contributions | Python environments, C++ plugins |
| `doc` | Documentation improvements | Wiki pages, README updates |
| `example` | Example implementations | Training scripts, environment demos |
| `infra` | Infrastructure work | CI/CD, build systems |
| `bug` | Bug reports and fixes | Issue identification, patches |
| `ideas` | Feature suggestions | Architecture improvements |
| `test` | Testing contributions | Test cases, validation scripts |

Sources: [.all-contributorsrc:7-18]()

## Issue Submission

All contributions must begin with an issue to ensure proper discussion and coordination. The project provides structured templates for different issue types.

### Bug Reports

Bug reports must follow the established template and include specific prerequisites:

```mermaid
flowchart LR
    Prerequisites["Prerequisites checklist"]
    Description["Clear bug description"]
    Reproduction["Step-by-step reproduction"]
    Expected["Expected behavior"]
    Context["Additional context"]
    
    Prerequisites --> Description
    Description --> Reproduction
    Reproduction --> Expected
    Expected --> Context
```

**Required Prerequisites:**
- Issue uniqueness verification
- Ubuntu 18.04 operating system
- Proper installation following [Quick Start](#2.2) instructions

**Required Information:**
- Clear description of the bug
- Step-by-step reproduction commands with output in code blocks
- Expected vs actual behavior
- Additional context

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:10-36]()

### Feature Requests

Feature requests should include:
- Problem description and motivation
- Proposed solution details
- Alternative approaches considered
- Implementation context

Sources: [.github/ISSUE_TEMPLATE/feature_request.md:10-21]()

## Pull Request Process

The pull request process varies based on the type of contribution, with specific templates for different scenarios.

### Pull Request Templates

```mermaid
graph TD
    PR["Pull Request"]
    BugFix["Bug Fix Template"]
    FeatureChange["Feature Change Template"]
    General["General Template"]
    
    Requirements["Requirements Check"]
    Description["Change Description"]
    Verification["Verification Process"]
    
    PR --> BugFix
    PR --> FeatureChange  
    PR --> General
    
    BugFix --> Requirements
    FeatureChange --> Requirements
    General --> Requirements
    
    Requirements --> Description
    Description --> Verification
```

### Universal Requirements

All pull requests must satisfy these requirements:

1. **Issue Reference**: Must reference an existing issue number using `Closes: #XXX`
2. **Prior Discussion**: Changes must be discussed before implementation
3. **Complete Information**: Sufficient detail for timely review
4. **CONTRIBUTING.md**: Must read and follow contribution guidelines

Sources: [.github/pull_request_template.md:1-5](), [.github/PULL_REQUEST_TEMPLATE/feature_change.md:1-6]()

### Change Description Requirements

The change description must enable maintainers to understand:
- Design rationale and approach
- Code behavior and functionality
- Integration with existing systems
- Impact on other components

This is critical given the complexity of the GymFC architecture spanning Python environments, C++ plugins, and Gazebo simulation.

Sources: [.github/pull_request_template.md:10-14](), [.github/PULL_REQUEST_TEMPLATE/feature_change.md:11-15]()

## Code Standards and Testing

### Verification Process

All contributions require comprehensive verification covering:

**Functionality Verification:**
- New functionality works as expected
- Changed functionality maintains compatibility
- No regressions introduced
- Integration testing across language boundaries

**Testing Requirements:**
- Command execution with documented results
- Observable behavior verification
- Cross-component testing (Python-C++ interface)

Sources: [.github/pull_request_template.md:16-28](), [.github/PULL_REQUEST_TEMPLATE/feature_change.md:17-29]()

### Multi-Language Considerations

Given GymFC's architecture with Python environments communicating with C++ Gazebo plugins via UDP and protobuf, contributors must verify:

- Python environment functionality
- C++ plugin compilation and behavior
- Protobuf message compatibility
- UDP communication integrity
- Gazebo simulation integration

For detailed testing procedures, see [Testing](#7).

## Development Workflow Integration

### CI/CD Pipeline Integration

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GH as "GitHub"
    participant CI as "CI/CD Pipeline"
    participant Rev as "Reviewers"
    
    Dev->>GH: "Create pull request"
    GH->>CI: "Trigger automated builds"
    CI->>CI: "Build Gazebo plugins"
    CI->>CI: "Run test suite"
    CI->>CI: "Docker validation"
    CI->>GH: "Report build status"
    GH->>Rev: "Notify reviewers"
    Rev->>GH: "Code review"
    GH->>CI: "Re-trigger on changes"
    CI->>GH: "Final validation"
    Rev->>GH: "Approve and merge"
```

The automated pipeline validates contributions across the complete technology stack, ensuring compatibility with the Gazebo simulation environment and proper plugin compilation.

Sources: [.github/pull_request_template.md:1-28]()

### Current Contributors

The project maintains an active contributor community with diverse expertise:

- **Core Maintainers**: Architecture and infrastructure
- **Feature Contributors**: Environment implementations and examples  
- **Testing Contributors**: Validation and bug identification
- **Documentation Contributors**: Wiki and example maintenance

Sources: [.all-contributorsrc:7-76]()