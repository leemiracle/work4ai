<!-- source: DeepWiki mcp.deepwiki.com · repo wil3/gymfc · page 2 Getting Started · fetched 2026-12-07 -->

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

