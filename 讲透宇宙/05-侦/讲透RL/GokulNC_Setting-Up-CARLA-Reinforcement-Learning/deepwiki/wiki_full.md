# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the CARLA Reinforcement Learning environment wrapper system, a Python codebase that creates an OpenAI Gym-compatible interface for training reinforcement learning algorithms in the CARLA autonomous driving simulator. The system enables researchers to develop and test RL agents for autonomous driving tasks using CARLA's realistic simulation environment with minimal setup overhead.

For detailed installation instructions, see [Installation and Setup](#2.1). For comprehensive documentation of the core environment classes, see [Core Environment System](#3). For information about human testing and visualization capabilities, see [Human Testing and Interaction](#4).

## System Architecture

The codebase implements a layered architecture that bridges reinforcement learning frameworks with the CARLA simulator through a standardized interface:

### Core Component Structure

```mermaid
graph TB
    subgraph "RL Interface Layer"
        CarlaEnvironmentWrapper["CarlaEnvironmentWrapper<br/>(Primary RL Environment)"]
        EnvironmentWrapper["EnvironmentWrapper<br/>(Abstract Base Class)"]
        CarlaEnvironmentWrapper -.->|"inherits from"| EnvironmentWrapper
    end
    
    subgraph "CARLA Integration Layer"
        CarlaClient["CARLA Python Client<br/>(carla.Client connection)"]
        CarlaServer["CARLA Server Process<br/>(CarlaUE4.sh subprocess)"]
        SensorSystem["Multi-Modal Sensors<br/>(RGB, Depth, Segmentation)"]
    end
    
    subgraph "Human Interface Layer" 
        HumanPlay["human_play.py<br/>(Manual Control Script)"]
        Renderer["Renderer<br/>(Pygame Display System)"]
        KeyboardThread["Keyboard Input Thread<br/>(Action capture)"]
    end
    
    subgraph "Configuration Layer"
        CarlaConfig["carla_config.py<br/>(Resolutions & Classes)"]
        Utils["utils.py<br/>(Image Processing & Utilities)"]
    end
    
    subgraph "External Systems"
        RLAlgorithm["RL Algorithms<br/>(A3C, DQN, etc.)"]
        HumanOperator["Human Operator<br/>(Keyboard Input)"]
    end
    
    %% Primary interfaces
    RLAlgorithm -->|"reset(), step(action)"| CarlaEnvironmentWrapper
    HumanOperator -->|"Arrow Keys"| HumanPlay
    
    %% Core connections
    CarlaEnvironmentWrapper -->|"spawns & manages"| CarlaServer
    CarlaEnvironmentWrapper -->|"connects via TCP"| CarlaClient
    CarlaClient -->|"sensor data"| SensorSystem
    HumanPlay -->|"uses environment"| CarlaEnvironmentWrapper
    
    %% Support connections
    CarlaEnvironmentWrapper -->|"imports config"| CarlaConfig
    CarlaEnvironmentWrapper -->|"uses utilities"| Utils
    HumanPlay -->|"displays via"| Renderer
    CarlaEnvironmentWrapper -->|"optional rendering"| Renderer
    HumanPlay -->|"keyboard capture"| KeyboardThread
    
    %% Configuration dependencies
    CarlaConfig -->|"camera resolutions"| SensorSystem
    Utils -->|"image processing"| SensorSystem
```

**Sources:** [README.md:1-164](), system diagrams provided

### Data Flow Architecture

The system implements a standard reinforcement learning loop with CARLA-specific sensor processing and action mapping:

```mermaid
flowchart TD
    subgraph "Input Processing"
        ActionIndex["Action Index (0-8)<br/>Discrete Actions"]
        KeyboardInput["Keyboard Input<br/>(Arrow Keys)"]
    end
    
    subgraph "CarlaEnvironmentWrapper Processing"
        ActionMapping["actions dictionary<br/>(9 discrete actions)"]
        VehicleControl["Vehicle Control<br/>(throttle, brake, steer)"]
        StateUpdate["State Update Loop<br/>(measurements & sensors)"]
    end
    
    subgraph "CARLA Simulation"
        VehicleSimulation["Vehicle Physics<br/>(Town02 environment)"]
        MultiModalSensors["Camera Sensors<br/>(SceneFinal, Depth, SemanticSegmentation)"]
        CollisionDetection["Collision Detection<br/>(episode termination)"]
    end
    
    subgraph "Observation Generation"
        RGBProcessing["RGB Image Processing<br/>(rgb_image key)"]
        DepthProcessing["Depth Map Processing<br/>(depth_map key)"] 
        SegmentationProcessing["Segmentation Processing<br/>(segmented_image key)"]
        MeasurementData["Vehicle Measurements<br/>(speed, position, etc.)"]
    end
    
    subgraph "RL Output Generation"
        ObservationDict["Observation Dictionary<br/>(multi-modal sensor data)"]
        RewardCalculation["Reward Calculation<br/>(speed, collision, lane)"]
        EpisodeTermination["Episode Done Flag<br/>(collision or time limit)"]
        InfoDict["Info Dictionary<br/>(action taken, metadata)"]
    end
    
    %% Flow connections
    ActionIndex --> ActionMapping
    KeyboardInput --> ActionMapping
    ActionMapping --> VehicleControl
    VehicleControl --> VehicleSimulation
    
    VehicleSimulation --> MultiModalSensors
    VehicleSimulation --> CollisionDetection
    MultiModalSensors --> RGBProcessing
    MultiModalSensors --> DepthProcessing
    MultiModalSensors --> SegmentationProcessing
    VehicleSimulation --> MeasurementData
    
    RGBProcessing --> ObservationDict
    DepthProcessing --> ObservationDict
    SegmentationProcessing --> ObservationDict
    MeasurementData --> StateUpdate
    CollisionDetection --> StateUpdate
    
    StateUpdate --> ObservationDict
    StateUpdate --> RewardCalculation
    StateUpdate --> EpisodeTermination
    StateUpdate --> InfoDict
```

**Sources:** [README.md:72-118](), system diagrams provided

## Key System Features

### OpenAI Gym Compatibility

The `CarlaEnvironmentWrapper` class provides a standard RL interface with the following methods:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `reset()` | observation dict | Initializes new episode, returns initial observation |
| `step(action)` | tuple | Returns (observation, reward, done, info) after action |
| `render()` | None | Optional visualization of camera feeds |

**Sources:** [README.md:66-128]()

### Discrete Action Space

The system implements 9 discrete actions mapped from continuous control values:

| Action Index | Control Values | Description |
|--------------|----------------|-------------|
| 0 | `[0., 0.]` | NO-OP |
| 1 | `[0., -steering_strength]` | TURN_LEFT |
| 2 | `[0., steering_strength]` | TURN_RIGHT |
| 3 | `[gas_strength, 0.]` | GAS |
| 4 | `[-brake_strength, 0]` | BRAKE |
| 5 | `[gas_strength, -steering_strength]` | GAS_AND_TURN_LEFT |
| 6 | `[gas_strength, steering_strength]` | GAS_AND_TURN_RIGHT |
| 7 | `[-brake_strength, -steering_strength]` | BRAKE_AND_TURN_LEFT |
| 8 | `[-brake_strength, steering_strength]` | BRAKE_AND_TURN_RIGHT |

**Sources:** [README.md:78-96]()

### Multi-Modal Sensor Support

The environment supports configurable camera sensors through the `cameras` parameter:

- **RGB Camera** (`SceneFinal`): Standard color imagery for visual input
- **Depth Camera** (`Depth`): Distance information for spatial awareness  
- **Semantic Segmentation** (`SemanticSegmentation`): Object classification data

**Sources:** [README.md:150-155]()

### Human Testing Interface

The `human_play.py` script enables manual vehicle control for environment validation and debugging, using keyboard input mapped to the same discrete action space used by RL algorithms.

**Sources:** [README.md:138-146]()

## Integration Points

The system serves as a bridge between multiple domains:

- **RL Frameworks**: Provides standard Gym interface for algorithm integration
- **CARLA Simulator**: Manages server lifecycle and client connections
- **Research Applications**: Supports distributed training and multi-modal learning
- **Human Validation**: Enables manual testing and visualization

For detailed information about CARLA server management, see [Server Management](#6.1). For configuration options and customization, see [Configuration System](#5.1). For advanced distributed training setups, see [Distributed Training Setup](#7.1).

**Sources:** [README.md:1-164](), system diagrams provided

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides an overview of how to get started with the CARLA Reinforcement Learning environment wrapper. It covers the basic workflow for installation, configuration, and initial usage of the system that provides a standardized RL interface to the CARLA autonomous driving simulator.

This page introduces the key concepts and workflow. For detailed installation instructions, see [Installation and Setup](#2.1). For code examples and practical usage, see [Basic Usage Examples](#2.2). For comprehensive documentation of the core environment system, see [Core Environment System](#3).

## Quick Start Workflow

The basic workflow for getting started with this CARLA RL environment involves four main phases: environment setup, CARLA integration, training/testing, and optional human validation.

**Getting Started Workflow**
```mermaid
flowchart TD
    START["Start Here"]
    
    subgraph "Phase 1: Environment Setup"
        INSTALL_DEPS["Install Python Dependencies<br/>pip install -r requirements.txt"]
        DOWNLOAD_CARLA["Download CARLA 0.8.0<br/>carla-simulator/carla"]
        SET_PATH["Set CARLA_ROOT Environment Variable<br/>export CARLA_ROOT=/path/to/CARLA"]
    end
    
    subgraph "Phase 2: CARLA Integration"  
        CLONE_REPO["Clone Repository<br/>git clone GokulNC/Setting-Up-CARLA-RL"]
        CREATE_ENV["Import CarlaEnvironmentWrapper<br/>from Environment.carla_environment_wrapper"]
        CONFIG_CHECK["Verify Configuration<br/>Environment/carla_config.py"]
    end
    
    subgraph "Phase 3: Training/Testing"
        INIT_ENV["Initialize Environment<br/>env = CarlaEnvironmentWrapper()"]
        RL_LOOP["Standard RL Loop<br/>reset() -> step() -> render()"]
        MULTI_MODAL["Configure Sensors<br/>RGB, Depth, Segmentation"]
    end
    
    subgraph "Phase 4: Human Validation"
        HUMAN_TEST["Manual Testing<br/>python human_play.py"]
        KEYBOARD_CTRL["Keyboard Controls<br/>Arrow Keys"]
        VISUAL_DEBUG["Visual Debugging<br/>Renderer Display"]
    end
    
    START --> INSTALL_DEPS
    INSTALL_DEPS --> DOWNLOAD_CARLA
    DOWNLOAD_CARLA --> SET_PATH
    SET_PATH --> CLONE_REPO
    CLONE_REPO --> CREATE_ENV
    CREATE_ENV --> CONFIG_CHECK
    CONFIG_CHECK --> INIT_ENV
    INIT_ENV --> RL_LOOP
    RL_LOOP --> MULTI_MODAL
    MULTI_MODAL --> HUMAN_TEST
    HUMAN_TEST --> KEYBOARD_CTRL
    KEYBOARD_CTRL --> VISUAL_DEBUG
```

Sources: [README.md:1-164]()

## Key System Components

The CARLA RL environment is built around several core components that work together to provide a standardized interface between RL algorithms and the CARLA simulator.

**Core Component Architecture**
```mermaid
graph TB
    subgraph "Python RL Interface"
        CEW["CarlaEnvironmentWrapper<br/>(carla_environment_wrapper.py)"]
        EW["EnvironmentWrapper<br/>(Base Abstract Class)"]
        CONFIG["carla_config.py<br/>(Resolutions & Settings)"]
    end
    
    subgraph "CARLA Simulator Process"
        CARLA_SERVER["CarlaUE4.sh<br/>(CARLA Server Binary)"]
        CARLA_CLIENT["carla.Client<br/>(Python API Connection)"]
        WORLD["carla.World<br/>(Simulation Environment)"]
    end
    
    subgraph "Multi-Modal Sensors"
        RGB_CAM["RGB Camera<br/>(SceneFinal)"]
        DEPTH_CAM["Depth Camera<br/>(depth_map)"]
        SEG_CAM["Segmentation Camera<br/>(segmented_image)"]
    end
    
    subgraph "Human Interface"
        HUMAN_PLAY["human_play.py<br/>(Manual Control Script)"]
        RENDERER["Renderer Class<br/>(pygame Display)"]
        KEYBOARD["pynput KeyListener<br/>(Input Processing)"]
    end
    
    subgraph "Action System"
        ACTION_SPACE["9 Discrete Actions<br/>(actions dictionary)"]
        VEHICLE_CTRL["VehicleControl<br/>(throttle, brake, steer)"]
    end
    
    CEW -->|"inherits from"| EW
    CEW -->|"uses config"| CONFIG
    CEW -->|"spawns process"| CARLA_SERVER
    CEW -->|"connects via"| CARLA_CLIENT
    CARLA_CLIENT -->|"controls"| WORLD
    
    WORLD -->|"sensor data"| RGB_CAM
    WORLD -->|"sensor data"| DEPTH_CAM  
    WORLD -->|"sensor data"| SEG_CAM
    
    CEW -->|"maps actions"| ACTION_SPACE
    ACTION_SPACE -->|"generates"| VEHICLE_CTRL
    VEHICLE_CTRL -->|"controls vehicle in"| WORLD
    
    HUMAN_PLAY -->|"uses"| CEW
    HUMAN_PLAY -->|"displays via"| RENDERER
    HUMAN_PLAY -->|"receives input from"| KEYBOARD
    
    CONFIG -->|"configures"| RGB_CAM
    CONFIG -->|"configures"| DEPTH_CAM
    CONFIG -->|"configures"| SEG_CAM
```

Sources: [README.md:59-96](), [README.md:140-147]()

## Environment Interface Overview

The system provides a standardized OpenAI Gym-style interface through the `CarlaEnvironmentWrapper` class. This interface abstracts the complexity of CARLA server management and sensor configuration.

| Method | Purpose | Returns |
|--------|---------|---------|
| `CarlaEnvironmentWrapper()` | Initialize environment with CARLA server | Environment instance |
| `env.reset()` | Reset episode and return initial observation | Initial observation dict |
| `env.step(action_idx)` | Execute action and advance simulation | `(observation, reward, done, info)` |
| `env.render()` | Display camera feeds (if enabled) | None |
| `env.save_screenshots()` | Save sensor images to disk | None |

**Action Space**: 9 discrete actions covering vehicle control combinations:
- **Basic**: NO-OP, TURN_LEFT, TURN_RIGHT, GAS, BRAKE  
- **Combined**: GAS_AND_TURN_LEFT, GAS_AND_TURN_RIGHT, BRAKE_AND_TURN_LEFT, BRAKE_AND_TURN_RIGHT

**Observation Space**: Dictionary containing multi-modal sensor data:
- `rgb_image`: RGB camera feed from vehicle
- `depth_map`: Depth camera output (if enabled)  
- `segmented_image`: Semantic segmentation (if enabled)

Sources: [README.md:59-77](), [README.md:82-96](), [README.md:100-118]()

## Configuration and Customization

The environment supports extensive configuration through multiple mechanisms:

**Environment Constructor Options**:
```python
# Basic usage
env = CarlaEnvironmentWrapper()

# With rendering enabled  
env = CarlaEnvironmentWrapper(is_render_enabled=True)

# With multi-modal sensors
env = CarlaEnvironmentWrapper(cameras=['SceneFinal', 'Depth', 'SemanticSegmentation'])

# With screenshot saving
env = CarlaEnvironmentWrapper(save_screens=True)
```

**Configuration Files**:
- `Environment/carla_config.py`: Display resolutions, segmentation classes, color mappings
- `requirements.txt`: Python package dependencies (numpy, pygame, pynput, etc.)

**CARLA Integration Settings**:
- `CARLA_ROOT` environment variable: Path to CARLA installation directory
- Automatic server process spawning and port management
- Support for CARLA version 0.8.0 (tested configuration)

Sources: [README.md:35-43](), [README.md:124-128](), [README.md:131-136](), [README.md:150-155](), [requirements.txt:1-8]()

## Next Steps

To begin using the CARLA RL environment:

1. **Installation**: Follow the detailed setup instructions in [Installation and Setup](#2.1) to install dependencies and configure CARLA paths.

2. **Basic Usage**: See [Basic Usage Examples](#2.2) for hands-on code examples and the human testing interface.

3. **Environment Deep Dive**: Explore [Core Environment System](#3) for comprehensive documentation of the `CarlaEnvironmentWrapper` class and its configuration options.

4. **Human Testing**: Use the manual control interface documented in [Manual Control System](#4.1) to validate environment behavior before RL training.

5. **Advanced Configuration**: Review [Configuration System](#5.1) and [Utility Functions](#5.2) for customization options and helper functions.

The system is designed to be modular and extensible, supporting both simple RL experiments and complex distributed training setups as covered in [Advanced Topics](#7).

Sources: [README.md:138-147](), [README.md:158-163]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive instructions for installing and configuring the CARLA Reinforcement Learning environment system. It covers CARLA simulator installation, Python dependencies, environment variables, and verification steps required to run the `CarlaEnvironmentWrapper` and associated components.

For usage examples after installation, see [Basic Usage Examples](#2.2). For configuration options, see [Configuration System](#5.1).

## Prerequisites

The system requires specific software versions and operating system compatibility to function correctly with the CARLA simulator integration.

### System Requirements

| Requirement | Specification | Notes |
|-------------|---------------|--------|
| Operating System | Debian-based Linux (Ubuntu 16.04+) | Primary testing platform |
| CARLA Version | 0.8.0 | Tested version, see compatibility notes |
| Python | 3.x | Required for all Python components |
| Graphics | GPU recommended | For CARLA rendering performance |

### CARLA Version Compatibility

The codebase is specifically designed for CARLA v0.8.0. While CARLA v0.8.2 may work with modifications, v0.9+ introduces breaking API changes that are not supported.

**Installation Component Dependencies**

```mermaid
flowchart TD
    CARLA_DL["CARLA v0.8.0 Download"] --> CARLA_ROOT["CARLA_ROOT Directory"]
    PYTHON_DEPS["requirements.txt"] --> PIP_INSTALL["pip install"]
    REPO_CLONE["git clone Repository"] --> ENV_DIR["Environment/ Directory"]
    
    CARLA_ROOT --> BASHRC["~/.bashrc export"]
    BASHRC --> ENV_VAR["CARLA_ROOT Environment Variable"]
    
    ENV_VAR --> CEW_INIT["CarlaEnvironmentWrapper.__init__()"]
    PIP_INSTALL --> IMPORTS["Python Imports Available"]
    ENV_DIR --> CEW_IMPORT["from Environment.carla_environment_wrapper import"]
    
    IMPORTS --> CEW_INIT
    CEW_IMPORT --> CEW_INIT
```

Sources: [README.md:26-44]()

## CARLA Simulator Installation

### Download and Extract CARLA

1. Download CARLA v0.8.0 from the official releases
2. Extract to a dedicated directory (recommended: `/home/username/CARLA`)
3. Verify the main executable `CarlaUE4.sh` is present

### CARLA Directory Structure

After extraction, the CARLA directory contains the components required by the environment system:

```
/home/username/CARLA/
├── CarlaUE4.sh              # Referenced by spawn_carla_server()
├── CarlaUE4/                # Engine assets loaded by server
└── PythonAPI/               # Used by carla.Client() connections
```

**CARLA Integration with Code Components**

```mermaid
graph TB
    subgraph "File System"
        CARLA_ROOT_DIR["CARLA_ROOT/"]
        CARLA_SERVER_EXE["CarlaUE4.sh"]
        PYTHON_API["PythonAPI/"]
    end
    
    subgraph "Environment Code"
        CEW_CLASS["CarlaEnvironmentWrapper"]
        SPAWN_FUNC["spawn_carla_server()"]
        CLIENT_CONN["carla.Client()"]
        UTILS_MODULE["utils.py"]
    end
    
    subgraph "Configuration"
        ENV_VAR["os.environ['CARLA_ROOT']"]
        CONFIG_PY["carla_config.py"]
    end
    
    CARLA_ROOT_DIR --> CARLA_SERVER_EXE
    CARLA_ROOT_DIR --> PYTHON_API
    
    ENV_VAR --> SPAWN_FUNC
    SPAWN_FUNC --> CARLA_SERVER_EXE
    CLIENT_CONN --> PYTHON_API
    
    CEW_CLASS --> SPAWN_FUNC
    CEW_CLASS --> CLIENT_CONN
    CONFIG_PY --> CEW_CLASS
    UTILS_MODULE --> CEW_CLASS
```

Sources: [README.md:27-29](), [README.md:37-43]()

## Python Environment Setup

### Install Required Dependencies

Install the Python packages specified in `requirements.txt`:

```bash
pip install -r requirements.txt
```

### Dependency Mapping to Code Components

| Package | Primary Usage in Codebase | Key Import Locations |
|---------|---------------------------|---------------------|
| `numpy` | Array operations for sensor data | `CarlaEnvironmentWrapper`, `utils.py` |
| `protobuf` | CARLA client communication protocol | CARLA Python API integration |
| `scipy` | Statistical computations | `utils.py` analysis functions |
| `pynput` | Keyboard input capture | `human_play.py` manual control |
| `pygame` | Display rendering system | `Renderer` class in rendering |
| `pypng` | PNG image format handling | Screenshot saving in environment |
| `Pillow` | Image processing and conversion | Sensor data transformation |

**Python Dependencies to Code Entity Mapping**

```mermaid
graph TB
    subgraph "requirements.txt Dependencies"
        NUMPY["numpy"]
        PROTOBUF["protobuf"] 
        SCIPY["scipy"]
        PYNPUT["pynput"]
        PYGAME["pygame"]
        PYPNG["pypng"]
        PILLOW["Pillow"]
    end
    
    subgraph "Core Classes"
        CEW["CarlaEnvironmentWrapper"]
        UTILS_PY["utils.py functions"]
        HUMAN_PLAY["human_play.py"]
        RENDERER["Renderer class"]
    end
    
    subgraph "Specific Functions"
        IMAGE_PROC["image processing functions"]
        SAVE_SCREENS["save_screenshots()"]
        KEYBOARD_THREAD["keyboard_listener_thread()"]
        DISPLAY_FUNC["render() methods"]
    end
    
    NUMPY --> CEW
    NUMPY --> UTILS_PY
    NUMPY --> IMAGE_PROC
    
    PROTOBUF --> CEW
    SCIPY --> UTILS_PY
    
    PYNPUT --> HUMAN_PLAY
    PYNPUT --> KEYBOARD_THREAD
    
    PYGAME --> RENDERER
    PYGAME --> DISPLAY_FUNC
    
    PYPNG --> SAVE_SCREENS
    PILLOW --> IMAGE_PROC
    PILLOW --> CEW
```

Sources: [requirements.txt:1-8](), [README.md:32-33]()

## Repository Setup and Structure

### Clone the Repository

```bash
git clone https://github.com/GokulNC/Setting-Up-CARLA-RL
```

### Key Code Organization

The repository structure maps to the main system components:

```
Setting-Up-CARLA-RL/
├── Environment/                     # Core RL environment module
│   ├── carla_environment_wrapper.py   # CarlaEnvironmentWrapper class
│   ├── environment_wrapper.py         # EnvironmentWrapper base class  
│   ├── carla_config.py                # Configuration constants
│   └── utils.py                       # Utility functions
├── human_play.py                    # Manual control script
├── requirements.txt                 # Python dependencies
└── README.md                       # Installation documentation
```

**Repository Structure to Import Statements**

```mermaid
flowchart LR
    subgraph "File System Paths"
        ENV_DIR["Environment/"]
        CEW_FILE["carla_environment_wrapper.py"]
        CONFIG_FILE["carla_config.py"]
        UTILS_FILE["utils.py"]
        HUMAN_FILE["human_play.py"]
    end
    
    subgraph "Python Import Statements"
        CEW_IMPORT["from Environment.carla_environment_wrapper import CarlaEnvironmentWrapper"]
        CONFIG_IMPORT["import Environment.carla_config as config"]
        UTILS_IMPORT["import Environment.utils as utils"]
        HUMAN_EXEC["python human_play.py"]
    end
    
    ENV_DIR --> CEW_FILE
    CEW_FILE --> CEW_IMPORT
    
    ENV_DIR --> CONFIG_FILE
    CONFIG_FILE --> CONFIG_IMPORT
    
    ENV_DIR --> UTILS_FILE
    UTILS_FILE --> UTILS_IMPORT
    
    HUMAN_FILE --> HUMAN_EXEC
```

Sources: [README.md:47-53]()

## Environment Variable Configuration

### Set CARLA_ROOT Path

The `CARLA_ROOT` environment variable is essential for the system to locate CARLA installation:

1. Edit bash configuration:
   ```bash
   nano ~/.bashrc
   ```

2. Add the export statement:
   ```bash
   export CARLA_ROOT=/home/username/CARLA
   ```

3. Reload configuration:
   ```bash
   source ~/.bashrc
   ```

### CARLA_ROOT Usage in Code

The environment variable is accessed throughout the codebase for server process management and path resolution.

**Environment Variable to Code Flow**

```mermaid
flowchart TD
    BASHRC["~/.bashrc<br/>export CARLA_ROOT=/path/to/carla"] --> SHELL_ENV["Shell Environment"]
    SHELL_ENV --> PYTHON_PROC["Python Process Runtime"]
    
    PYTHON_PROC --> OS_ENVIRON["os.environ['CARLA_ROOT']"]
    OS_ENVIRON --> SERVER_SPAWN["spawn_carla_server() function"]
    OS_ENVIRON --> CARLA_EXEC_PATH["CarlaUE4.sh executable path"]
    
    SERVER_SPAWN --> SUBPROCESS_CALL["subprocess.Popen()"]
    SUBPROCESS_CALL --> CARLA_SERVER_PROC["CARLA Server Process"]
    
    subgraph "CarlaEnvironmentWrapper Methods"
        CEW_INIT["__init__()"]
        RESET_METHOD["reset()"]
        STEP_METHOD["step()"]
    end
    
    SERVER_SPAWN --> CEW_INIT
    CEW_INIT --> RESET_METHOD
    RESET_METHOD --> STEP_METHOD
```

Sources: [README.md:39-43]()

## Installation Verification

### Basic Environment Creation Test

Verify the core environment functionality:

```python
from Environment.carla_environment_wrapper import CarlaEnvironmentWrapper as CarlaEnv

# Test basic instantiation
env = CarlaEnv()
initial_observation = env.reset()
print("CarlaEnvironmentWrapper created successfully")
```

### Manual Control Test

Run the human interface to verify complete system integration:

```bash
python human_play.py
```

This tests:
- CARLA server spawning via `spawn_carla_server()`
- Client connection through `carla.Client()`
- Sensor data processing in observation pipeline
- Input handling via `pynput` keyboard listener
- Rendering through `pygame` display system

### Common Installation Issues

| Issue | Code Impact | Solution |
|-------|-------------|----------|
| `CARLA_ROOT` not set | `os.environ['CARLA_ROOT']` raises `KeyError` | Configure environment variable |
| Missing dependencies | Import statements fail in modules | Run `pip install -r requirements.txt` |
| CARLA version mismatch | API calls fail in `carla.Client()` methods | Install CARLA v0.8.0 |
| Executable permissions | `subprocess.Popen()` fails on `CarlaUE4.sh` | `chmod +x CarlaUE4.sh` |

**Verification Test Flow**

```mermaid
flowchart TD
    START["Start Verification"] --> ENV_CHECK["Check os.environ['CARLA_ROOT']"]
    ENV_CHECK --> DEPS_TEST["Test import statements"]
    DEPS_TEST --> CEW_IMPORT["from Environment.carla_environment_wrapper import"]
    CEW_IMPORT --> CEW_INIT["CarlaEnv() instantiation"]
    CEW_INIT --> SERVER_SPAWN["spawn_carla_server() call"]
    SERVER_SPAWN --> CLIENT_CONNECT["carla.Client() connection"]
    CLIENT_CONNECT --> HUMAN_TEST["python human_play.py"]
    HUMAN_TEST --> SUCCESS["Installation Complete"]
    
    ENV_CHECK -->|KeyError| ENV_FIX["Configure ~/.bashrc"]
    DEPS_TEST -->|ImportError| DEPS_FIX["pip install requirements"]
    CEW_IMPORT -->|ModuleNotFoundError| PATH_FIX["Verify repository structure"]
    SERVER_SPAWN -->|FileNotFoundError| CARLA_FIX["Check CARLA installation"]
    
    ENV_FIX --> ENV_CHECK
    DEPS_FIX --> DEPS_TEST
    PATH_FIX --> CEW_IMPORT
    CARLA_FIX --> SERVER_SPAWN
```

Sources: [README.md:59-69](), [README.md:138-147]()

## Next Steps

After successful installation and verification:

1. **Environment Usage**: See [Basic Usage Examples](#2.2) for `CarlaEnvironmentWrapper` interaction patterns
2. **Configuration**: Modify settings in [Configuration System](#5.1) via `carla_config.py`
3. **Manual Testing**: Use [Manual Control System](#4.1) through `human_play.py`
4. **Development**: Reference [Dependencies and Requirements](#8.1) for development environment setup

The installation establishes the foundation for the `CarlaEnvironmentWrapper` class to interface with CARLA simulator processes, enabling both automated RL training and manual testing workflows.

Sources: [README.md:1-164](), [requirements.txt:1-8]()

---

# Page: Basic Usage Examples

# Basic Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [human_play.py](human_play.py)

</details>



This page demonstrates practical usage patterns for the CARLA Reinforcement Learning environment wrapper. It covers the standard OpenAI Gym-style interface, environment configuration options, and the human testing utility. For detailed documentation of the environment classes and their internal architecture, see [Core Environment System](#3). For configuration details, see [Configuration System](#5.1).

## Standard RL Environment Usage Pattern

The `CarlaEnvironmentWrapper` provides a standard OpenAI Gym-style interface for reinforcement learning algorithms. The basic usage follows the typical reset-step loop pattern:

```mermaid
flowchart TD
    START["`**Start RL Training**`"]
    CREATE["`**Create CarlaEnv Instance**
    CarlaEnvironmentWrapper()`"]
    RESET["`**Reset Environment**
    env.reset()`"]
    STEP["`**Take Action**
    env.step(action_idx)`"]
    PROCESS["`**Process Results**
    observation, reward, done, info`"]
    CHECK{"`**Episode Done?**`"}
    RESET_EP["`**Reset for New Episode**
    env.reset()`"]
    
    START --> CREATE
    CREATE --> RESET
    RESET --> STEP
    STEP --> PROCESS
    PROCESS --> CHECK
    CHECK -->|No| STEP
    CHECK -->|Yes| RESET_EP
    RESET_EP --> STEP

    style CREATE fill:#e3f2fd
    style STEP fill:#f3e5f5
    style PROCESS fill:#e8f5e8
```

The basic usage pattern as shown in [README.md:60-76]() follows this structure:

1. **Environment Creation**: Import and instantiate `CarlaEnvironmentWrapper`
2. **Environment Reset**: Call `env.reset()` to initialize the episode
3. **Action Loop**: Use `env.step(action_idx)` with discrete action indices 0-8
4. **Result Processing**: Handle the returned observation, reward, done flag, and info dict

*Sources: [README.md:55-118](), [Environment/carla_environment_wrapper.py]()*

## Environment Configuration Options

The `CarlaEnvironmentWrapper` constructor accepts multiple configuration parameters to customize the simulation environment:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `is_render_enabled` | bool | False | Enable pygame rendering window |
| `cameras` | list | ['SceneFinal'] | Specify camera types for observations |
| `save_screens` | bool | False | Save screenshot images to disk |
| `num_speedup_steps` | int | 20 | Number of initial speedup steps |
| `run_offscreen` | bool | True | Run CARLA server without display |

### Camera Configuration Examples

The environment supports multiple camera sensor types for multi-modal observations:

```mermaid
graph LR
    subgraph "Camera Configuration Options"
        RGB["`**RGB Camera**
        'SceneFinal'`"]
        DEPTH["`**Depth Camera**
        'Depth'`"]
        SEG["`**Semantic Segmentation**
        'SemanticSegmentation'`"]
    end
    
    subgraph "Observation Dictionary Keys"
        RGB_OBS["`**rgb_image**
        numpy array`"]
        DEPTH_OBS["`**depth_map**
        numpy array`"]
        SEG_OBS["`**segmented_image**
        numpy array`"]
    end
    
    RGB --> RGB_OBS
    DEPTH --> DEPTH_OBS
    SEG --> SEG_OBS

    style RGB fill:#e3f2fd
    style DEPTH fill:#fff3e0
    style SEG fill:#e8f5e8
```

As documented in [README.md:151-155](), different camera configurations produce corresponding observation dictionary keys:

- **RGB Only**: `cameras=['SceneFinal']` → `observation['rgb_image']`
- **Depth Only**: `cameras=['Depth']` → `observation['depth_map']` 
- **Segmentation Only**: `cameras=['SemanticSegmentation']` → `observation['segmented_image']`
- **Multi-Modal**: Combine multiple camera types for richer observations

*Sources: [README.md:151-155](), [human_play.py:67]()*

## Discrete Action Space

The environment uses a discrete action space with 9 predefined actions combining throttle/brake and steering controls:

```mermaid
graph TB
    subgraph "Action Space Mapping"
        A0["`**Action 0: NO-OP**
        [0.0, 0.0]`"]
        A1["`**Action 1: TURN_LEFT**
        [0.0, -steering_strength]`"]
        A2["`**Action 2: TURN_RIGHT**
        [0.0, steering_strength]`"]
        A3["`**Action 3: GAS**
        [gas_strength, 0.0]`"]
        A4["`**Action 4: BRAKE**
        [-brake_strength, 0.0]`"]
        A5["`**Action 5: GAS_AND_TURN_LEFT**
        [gas_strength, -steering_strength]`"]
        A6["`**Action 6: GAS_AND_TURN_RIGHT**
        [gas_strength, steering_strength]`"]
        A7["`**Action 7: BRAKE_AND_TURN_LEFT**
        [-brake_strength, -steering_strength]`"]
        A8["`**Action 8: BRAKE_AND_TURN_RIGHT**
        [-brake_strength, steering_strength]`"]
    end
    
    subgraph "Vehicle Control Values"
        THROTTLE["`**Throttle/Brake Control**
        First array element`"]
        STEERING["`**Steering Control**
        Second array element`"]
    end
    
    A0 --> THROTTLE
    A0 --> STEERING
    A3 --> THROTTLE
    A1 --> STEERING

    style A0 fill:#f5f5f5
    style A3 fill:#e8f5e8
    style A4 fill:#ffebee
    style A1 fill:#e3f2fd
    style A2 fill:#e3f2fd
```

The action mapping is defined in [README.md:83-96]() and implemented in the `actions` dictionary within `CarlaEnvironmentWrapper`. Each action index (0-8) maps to a `[throttle/brake, steering]` control pair.

*Sources: [README.md:78-98](), [human_play.py:20-30]()*

## Human Testing Interface

The `human_play.py` script provides a manual control interface for testing and understanding the environment behavior:

```mermaid
flowchart TD
    subgraph "Human Control System"
        SCRIPT["`**human_play.py**
        Main execution script`"]
        KEYBOARD["`**pynput.keyboard**
        Key event listener`"]
        THREAD["`**Threading System**
        Async key handling`"]
    end
    
    subgraph "Control Mapping"
        UP["`**Up Arrow**
        Gas (acceleration)`"]
        DOWN["`**Down Arrow**
        Brake (deceleration)`"]
        LEFT["`**Left Arrow**
        Turn left`"]
        RIGHT["`**Right Arrow**
        Turn right`"]
        SPACE["`**Spacebar**
        Reset episode`"]
    end
    
    subgraph "Environment Interface"
        ENV["`**CarlaEnvironmentWrapper**
        Environment instance`"]
        ACTION_MAP["`**action_map**
        Convert controls to action_idx`"]
        STEP["`**env.step(action_idx)**
        Execute action`"]
    end
    
    SCRIPT --> KEYBOARD
    KEYBOARD --> THREAD
    UP --> ACTION_MAP
    DOWN --> ACTION_MAP
    LEFT --> ACTION_MAP
    RIGHT --> ACTION_MAP
    THREAD --> ENV
    ACTION_MAP --> STEP

    style SCRIPT fill:#e3f2fd
    style ENV fill:#e8f5e8
    style ACTION_MAP fill:#fff3e0
```

### Key Control Components

The human control system uses several key components from [human_play.py]():

1. **Keyboard Listener**: Uses `pynput.keyboard` for real-time key event handling [human_play.py:60-63]()
2. **Action Conversion**: The `action_map` dictionary converts continuous control values to discrete action indices [human_play.py:30]()
3. **Threading Architecture**: Separates keyboard input handling from environment execution [human_play.py:72-73]()
4. **Frame Skipping**: Configurable `frame_skip` parameter for action repetition [human_play.py:32]()

### Running Human Control

Execute the human control interface using:
```bash
python human_play.py
```

The script creates a `CarlaEnv` instance with multiple camera types enabled [human_play.py:67]() and enters a continuous loop processing keyboard inputs and environment steps [human_play.py:77-104]().

*Sources: [human_play.py:1-104](), [README.md:138-147]()*

## Observation and Reward Structure

The `env.step()` method returns a standard tuple following OpenAI Gym conventions:

```mermaid
graph LR
    subgraph "env.step(action_idx) Returns"
        OBS["`**observation**
        Dictionary with sensor data`"]
        REWARD["`**reward**
        Float reward value`"]
        DONE["`**done**
        Boolean episode termination`"]
        INFO["`**info**
        Dictionary with metadata`"]
    end
    
    subgraph "Observation Contents"
        RGB["`**rgb_image**
        Camera RGB data`"]
        DEPTH["`**depth_map**
        Depth sensor data`"]
        SEG["`**segmented_image**
        Semantic segmentation`"]
    end
    
    subgraph "Info Contents"
        ACTION["`**action**
        Last action index taken`"]
        META["`**Additional metadata**
        Future extensions`"]
    end
    
    OBS --> RGB
    OBS --> DEPTH
    OBS --> SEG
    INFO --> ACTION
    INFO --> META

    style OBS fill:#e8f5e8
    style REWARD fill:#fff3e0
    style DONE fill:#ffebee
    style INFO fill:#e3f2fd
```

The observation structure varies based on the configured camera types, as shown in [README.md:105-118](). The reward calculation and episode termination logic are implemented within the `CarlaEnvironmentWrapper` class to handle collision detection and time limits.

*Sources: [README.md:100-118](), [Environment/carla_environment_wrapper.py]()*

---

# Page: Core Environment System

# Core Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/carla_environment_wrapper.py](Environment/carla_environment_wrapper.py)
- [Environment/environment_wrapper.py](Environment/environment_wrapper.py)

</details>



This document covers the core environment classes that provide the reinforcement learning interface to CARLA. These classes implement the standard RL environment pattern (similar to OpenAI Gym) and handle the integration between RL algorithms and the CARLA simulator. 

For detailed documentation of the main implementation class, see [CarlaEnvironmentWrapper](#3.1). For information about action spaces and reward systems, see [Actions and Observations](#3.3). For CARLA server management and sensor setup, see [CARLA Integration](#6).

## Class Architecture

The core environment system is built around two primary classes that implement a standard inheritance pattern for RL environments:

### Class Hierarchy

```mermaid
classDiagram
    class EnvironmentWrapper {
        <<abstract>>
        +reset(force_reset) observation
        +step(action_idx) tuple
        +render() void
        +get_random_action() action
        +_take_action(action_idx)* void
        +_update_state()* void
        +_restart_environment_episode()* void
        -actions dict
        -reward float
        -done bool
        -observation dict
    }
    
    class CarlaEnvironmentWrapper {
        +__init__(num_speedup_steps, cameras)
        +setup_client_and_server() void
        +close_client_and_server() void
        +_take_action(action_idx) void
        +_update_state() void
        +_restart_environment_episode() observation
        -game CarlaClient
        -server subprocess.Popen
        -settings CarlaSettings
        -control VehicleControl
    }
    
    EnvironmentWrapper <|-- CarlaEnvironmentWrapper
    
    note for EnvironmentWrapper "Abstract base class defining\nstandard RL interface"
    note for CarlaEnvironmentWrapper "Concrete implementation for\nCARLA simulator integration"
```

The `EnvironmentWrapper` class serves as an abstract base that defines the standard reinforcement learning interface, while `CarlaEnvironmentWrapper` provides the concrete implementation for CARLA integration.

**Sources:** [Environment/environment_wrapper.py:8-248](), [Environment/carla_environment_wrapper.py:39-439]()

### Core Interface Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `reset(force_reset)` | Initialize new episode | `observation` |
| `step(action_idx)` | Execute action and advance simulation | `(observation, reward, done, info)` |
| `render()` | Display current state | `void` |
| `get_random_action()` | Sample random action for exploration | `action` |

**Sources:** [Environment/environment_wrapper.py:114-178]()

## RL Environment Lifecycle

The environment system follows a standard lifecycle pattern that manages episodes, state updates, and CARLA server processes:

### Environment State Flow

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> ServerStartup: "__init__()"
    ServerStartup --> ClientConnection: "setup_client_and_server()"
    ClientConnection --> EpisodeStart: "reset()"
    EpisodeStart --> GameReady: "start_episode()"
    GameReady --> ActionExecution: "step(action)"
    ActionExecution --> StateUpdate: "_take_action()"
    StateUpdate --> RewardCalculation: "_update_state()"
    RewardCalculation --> GameReady: "not done"
    RewardCalculation --> EpisodeEnd: "done"
    EpisodeEnd --> EpisodeStart: "reset()"
    EpisodeEnd --> ServerShutdown: "close()"
    ServerShutdown --> [*]
    
    note right of GameReady : "is_game_ready_for_input = True"
    note right of ActionExecution : "VehicleControl sent to CARLA"
    note right of RewardCalculation : "reward, done flags updated"
```

**Sources:** [Environment/carla_environment_wrapper.py:381-414](), [Environment/carla_environment_wrapper.py:179-204]()

### Episode Management Process

The environment manages episode lifecycle through several key phases:

1. **Setup Phase**: Server spawning and client connection [Environment/carla_environment_wrapper.py:179-195]()
2. **Episode Start**: Vehicle spawning and initial acceleration [Environment/carla_environment_wrapper.py:396-414]()
3. **Gameplay Loop**: Action execution and state updates [Environment/environment_wrapper.py:114-130]()
4. **Episode Termination**: Collision detection and time limits [Environment/carla_environment_wrapper.py:335-338]()

**Sources:** [Environment/carla_environment_wrapper.py:381-414]()

## CARLA Integration Architecture

The `CarlaEnvironmentWrapper` manages the integration between RL algorithms and CARLA through several key subsystems:

### Integration Component Map

```mermaid
graph TD
    subgraph "CarlaEnvironmentWrapper"
        CW["CarlaEnvironmentWrapper"] 
        SM["setup_client_and_server()"]
        TA["_take_action()"]
        US["_update_state()"]
        RE["_restart_environment_episode()"]
    end
    
    subgraph "CARLA Components"
        CC["CarlaClient"]
        CS["CarlaSettings"] 
        VC["VehicleControl"]
        SP["subprocess.Popen"]
    end
    
    subgraph "Data Structures"
        OBS["observation dict"]
        ACT["actions dict"]
        RWD["reward calculation"]
    end
    
    CW --> SM
    CW --> TA
    CW --> US
    CW --> RE
    
    SM --> CC
    SM --> CS
    SM --> SP
    
    TA --> VC
    US --> OBS
    US --> RWD
    
    CC -->|"sensor_data"| US
    VC -->|"vehicle control"| CC
    
    ACT -->|"action mapping"| TA
    OBS -->|"rgb_image, depth_map"| CW
```

### Server Process Management

The environment manages CARLA server processes with automatic spawning and cleanup:

- **Port Allocation**: Dynamic port assignment using `get_open_port()` [Environment/carla_environment_wrapper.py:52]()
- **Process Spawning**: Server launch with configurable parameters [Environment/carla_environment_wrapper.py:206-223]()
- **Connection Handling**: Automatic reconnection on connection loss [Environment/carla_environment_wrapper.py:262-266]()
- **Graceful Shutdown**: Process termination with multiple fallback strategies [Environment/carla_environment_wrapper.py:225-241]()

**Sources:** [Environment/carla_environment_wrapper.py:206-241](), [Environment/carla_environment_wrapper.py:52-55]()

## Action and Observation System

### Action Space Structure

The environment implements a discrete action space with 9 predefined actions:

| Action Index | Description | Control Values |
|--------------|-------------|----------------|
| 0 | `NO-OP` | `[0.0, 0.0]` |
| 1 | `TURN_LEFT` | `[0.0, -0.35]` |
| 2 | `TURN_RIGHT` | `[0.0, 0.35]` |
| 3 | `GAS` | `[0.85, 0.0]` |
| 4 | `BRAKE` | `[-0.6, 0.0]` |
| 5-8 | Combined actions | Gas/Brake + Turn |

**Sources:** [Environment/carla_environment_wrapper.py:124-135]()

### Observation Structure

The observation dictionary contains multi-modal sensor data and vehicle measurements:

```python
{
    'rgb_image': sensor_data,          # RGB camera feed
    'segmented_image': sensor_data,    # Semantic segmentation
    'depth_map': sensor_data,          # Depth information
    'forward_speed': measurement,      # Vehicle speed
    'acceleration': measurement,       # Vehicle acceleration
    'intersection_otherlane': measurement,  # Lane violation
    'intersection_offroad': measurement     # Off-road detection
}
```

**Sources:** [Environment/carla_environment_wrapper.py:309-330]()

### Reward Function Components

The reward system combines multiple factors:

- **Speed Reward**: `(car_speed - 1) * 1.2` with cap at 30 [Environment/carla_environment_wrapper.py:291-294]()
- **Lane Penalties**: Intersection violations with speed scaling [Environment/carla_environment_wrapper.py:295-296]()  
- **Collision Penalty**: Fixed penalty of -250 for collisions [Environment/carla_environment_wrapper.py:297]()
- **Steering Penalty**: Control smoothness incentive [Environment/carla_environment_wrapper.py:298]()

**Sources:** [Environment/carla_environment_wrapper.py:291-300]()

---

# Page: CarlaEnvironmentWrapper

# CarlaEnvironmentWrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/carla_environment_wrapper.py](Environment/carla_environment_wrapper.py)
- [README.md](README.md)

</details>



This document provides comprehensive technical documentation for the `CarlaEnvironmentWrapper` class, which serves as the primary reinforcement learning interface to the CARLA autonomous driving simulator. This class implements an OpenAI Gym-style environment that manages CARLA server processes, vehicle control, sensor data collection, and episode lifecycle.

For information about the abstract base interface, see [Base Environment Interface](#3.2). For details about action mappings and observation structure, see [Actions and Observations](#3.3). For server process management specifics, see [Server Management](#6.1).

## Class Architecture and Inheritance

The `CarlaEnvironmentWrapper` extends the abstract `EnvironmentWrapper` base class and implements the standard reinforcement learning environment interface. It acts as the central orchestrator between RL algorithms and the CARLA simulator.

### Class Hierarchy

```mermaid
classDiagram
    class EnvironmentWrapper {
        <<abstract>>
        +is_render_enabled: bool
        +save_screens: bool
        +automatic_render: bool
        +key_to_action: dict
        +init_renderer()
        +render()
    }
    
    class CarlaEnvironmentWrapper {
        +episode_max_time: int
        +port: int
        +host: str
        +level: str
        +game: CarlaClient
        +server: subprocess.Popen
        +settings: CarlaSettings
        +actions: dict
        +observation: dict
        +reward: float
        +done: bool
        +reset() dict
        +step(action_idx) tuple
        +setup_client_and_server()
        +close_client_and_server()
        +_take_action(action_idx)
        +_update_state()
        +_restart_environment_episode()
    }
    
    class CarlaClient {
        +connect()
        +load_settings()
        +start_episode()
        +read_data()
        +send_control()
        +disconnect()
    }
    
    class CarlaSettings {
        +SynchronousMode: bool
        +NumberOfVehicles: int
        +NumberOfPedestrians: int
        +WeatherId: int
        +add_sensor()
        +set()
    }
    
    EnvironmentWrapper <|-- CarlaEnvironmentWrapper
    CarlaEnvironmentWrapper --> CarlaClient
    CarlaEnvironmentWrapper --> CarlaSettings
```

Sources: [Environment/carla_environment_wrapper.py:39-439](), [Environment/environment_wrapper.py:18]()

## Initialization and Configuration

The `CarlaEnvironmentWrapper.__init__()` method accepts multiple configuration parameters that control environment behavior, rendering, sensors, and episode management.

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_speedup_steps` | int | 30 | Initial acceleration steps at episode start |
| `require_explicit_reset` | bool | True | Whether environment requires manual reset call |
| `is_render_enabled` | bool | False | Enable visual rendering via pygame |
| `early_termination_enabled` | bool | False | Enable early episode termination for stuck vehicles |
| `run_offscreen` | bool | False | Run CARLA server in headless mode |
| `cameras` | list | ['SceneFinal'] | Camera types to enable |
| `save_screens` | bool | False | Save sensor images to disk |

### Configuration Flow

```mermaid
flowchart TD
    INIT["CarlaEnvironmentWrapper.__init__()"] --> PORT_ALLOC["get_open_port()"]
    PORT_ALLOC --> SETTINGS_CREATE["CarlaSettings()"]
    SETTINGS_CREATE --> CAMERA_CONFIG["Camera Configuration"]
    
    subgraph "Camera Setup"
        CAMERA_CONFIG --> RGB_CHECK{"'SceneFinal' in cameras"}
        RGB_CHECK -->|Yes| RGB_SETUP["settings.add_sensor(rgb_camera)"]
        RGB_CHECK -->|No| DEPTH_CHECK{"'Depth' in cameras"}
        DEPTH_CHECK -->|Yes| DEPTH_SETUP["settings.add_sensor(depth_camera)"]
        DEPTH_CHECK -->|No| SEG_CHECK{"'SemanticSegmentation' in cameras"}
        SEG_CHECK -->|Yes| SEG_SETUP["settings.add_sensor(segment_camera)"]
    end
    
    RGB_SETUP --> ACTION_SETUP["Action Space Configuration"]
    DEPTH_SETUP --> ACTION_SETUP
    SEG_SETUP --> ACTION_SETUP
    
    ACTION_SETUP --> MEASUREMENT_INIT["Measurements Initialization"]
    MEASUREMENT_INIT --> CONDITIONAL_RESET{"require_explicit_reset"}
    CONDITIONAL_RESET -->|False| AUTO_RESET["reset(True)"]
    CONDITIONAL_RESET -->|True| READY["Environment Ready"]
    AUTO_RESET --> READY
```

Sources: [Environment/carla_environment_wrapper.py:40-167](), [Environment/carla_config.py:61-79]()

## Action Space and Vehicle Control

The environment implements a discrete action space with 9 predefined actions that combine throttle, brake, and steering controls.

### Action Mapping

```mermaid
graph TB
    subgraph "Discrete Actions"
        A0["0: NO-OP<br/>[0.0, 0.0]"]
        A1["1: TURN_LEFT<br/>[0.0, -0.35]"] 
        A2["2: TURN_RIGHT<br/>[0.0, 0.35]"]
        A3["3: GAS<br/>[0.85, 0.0]"]
        A4["4: BRAKE<br/>[-0.6, 0.0]"]
        A5["5: GAS_AND_TURN_LEFT<br/>[0.7, -0.35]"]
        A6["6: GAS_AND_TURN_RIGHT<br/>[0.7, 0.35]"]
        A7["7: BRAKE_AND_TURN_LEFT<br/>[-0.6, -0.35]"]
        A8["8: BRAKE_AND_TURN_RIGHT<br/>[-0.6, 0.35]"]
    end
    
    subgraph "Vehicle Control Translation"
        ACTION_IDX["action_idx"] --> ACTION_LOOKUP["self.actions[action_idx]"]
        ACTION_LOOKUP --> CONTROL_CREATE["VehicleControl()"]
        CONTROL_CREATE --> THROTTLE_CALC["throttle = clip(action[0], 0, 1)"]
        CONTROL_CREATE --> STEER_CALC["steer = clip(action[1], -1, 1)"]
        CONTROL_CREATE --> BRAKE_CALC["brake = abs(clip(action[0], -1, 0))"]
        
        THROTTLE_CALC --> SPEED_LIMIT["Speed Limiting Logic"]
        SPEED_LIMIT --> SEND_CONTROL["game.send_control(self.control)"]
    end
```

### Control Processing Logic

The `_take_action()` method implements speed limiting to prevent excessive acceleration:

- If `car_speed > 35.0` and `action[0] > 0`: reduce throttle by `0.20 * (car_speed/35.0)`
- Throttle values are clipped to `[0, 1]`
- Steering values are clipped to `[-1, 1]`
- Brake is derived from negative throttle values

Sources: [Environment/carla_environment_wrapper.py:124-139](), [Environment/carla_environment_wrapper.py:340-371]()

## Observation Space and Sensor Configuration

The environment provides multi-modal sensor observations through configurable camera types. Each sensor generates specific data formats for RL algorithm consumption.

### Sensor Data Pipeline

```mermaid
flowchart LR
    subgraph "CARLA Sensors"
        RGB_SENSOR["RGB Camera<br/>'CameraRGB'<br/>SceneFinal"]
        DEPTH_SENSOR["Depth Camera<br/>'CameraDepth'<br/>Depth"]
        SEG_SENSOR["Segmentation Camera<br/>'CameraSegment'<br/>SemanticSegmentation"]
    end
    
    subgraph "Sensor Processing"
        RGB_DATA["sensor_data['CameraRGB'].data"]
        DEPTH_DATA["sensor_data['CameraDepth'].data"]
        SEG_DATA["sensor_data['CameraSegment'].data"]
    end
    
    subgraph "Observation Dictionary"
        OBS_RGB["observation['rgb_image']"]
        OBS_DEPTH["observation['depth_map']"] 
        OBS_SEG["observation['segmented_image']"]
        OBS_COLORED_SEG["observation['colored_segmented_image']"]
        OBS_MEASUREMENTS["observation['forward_speed']<br/>observation['acceleration']<br/>observation['intersection_otherlane']<br/>observation['intersection_offroad']"]
    end
    
    RGB_SENSOR --> RGB_DATA --> OBS_RGB
    DEPTH_SENSOR --> DEPTH_DATA --> OBS_DEPTH
    SEG_SENSOR --> SEG_DATA --> OBS_SEG
    SEG_DATA --> COLOR_CONVERT["convert_segmented_to_rgb()"] --> OBS_COLORED_SEG
    
    MEASUREMENTS["measurements.player_measurements"] --> OBS_MEASUREMENTS
```

### Camera Configuration Parameters

Each camera sensor is configured with identical parameters defined in `camera_settings`:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `ImageSizeX` | `carla_config.server_width` | Image width in pixels |
| `ImageSizeY` | `carla_config.server_height` | Image height in pixels |
| `FOV` | 90.0 | Field of view in degrees |
| `PositionX` | 2.0 | Forward offset from vehicle center |
| `PositionY` | 0.0 | Lateral offset from vehicle center |
| `PositionZ` | 1.40 | Vertical offset from vehicle center |
| `RotationPitch/Roll/Yaw` | 0.0 | Camera orientation |

Sources: [Environment/carla_environment_wrapper.py:61-82](), [Environment/carla_environment_wrapper.py:317-329](), [Environment/carla_environment_wrapper.py:169-176]()

## Episode Management Lifecycle

The environment manages complete episode lifecycles from initialization through termination, handling client-server connections and vehicle spawning.

### Episode State Machine

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    
    Uninitialized --> ServerSetup : reset() called
    ServerSetup --> ClientConnection : setup_client_and_server()
    ClientConnection --> PositionSelection : game.load_settings()
    PositionSelection --> EpisodeStart : game.start_episode()
    EpisodeStart --> SpeedupPhase : Initial acceleration
    SpeedupPhase --> ReadyForInput : num_speedup_steps completed
    
    ReadyForInput --> ActionProcessing : step(action) called
    ActionProcessing --> StateUpdate : _take_action()
    StateUpdate --> RewardCalculation : _update_state()
    RewardCalculation --> TerminationCheck : Check collision/timeout
    
    TerminationCheck --> ReadyForInput : Continue episode
    TerminationCheck --> EpisodeComplete : done = True
    EpisodeComplete --> PositionSelection : reset() called
    
    state ServerSetup {
        [*] --> ProcessSpawn
        ProcessSpawn --> PortAllocation
        PortAllocation --> CommandExecution
        CommandExecution --> [*]
    }
    
    state TerminationCheck {
        [*] --> CollisionDetection
        CollisionDetection --> TimeoutCheck
        TimeoutCheck --> EarlyTermination
        EarlyTermination --> [*]
    }
```

### Reset Process Details

The `_restart_environment_episode()` method handles different reset scenarios:

1. **Initial Setup**: Creates server process and client connection
2. **Episode Continuation**: Advances to next start position  
3. **Forced Reset**: Restarts regardless of episode state
4. **Speedup Phase**: Executes `num_speedup_steps` forward actions

Sources: [Environment/carla_environment_wrapper.py:381-414](), [Environment/carla_environment_wrapper.py:179-204]()

## Server and Client Management

The environment manages CARLA server processes and client connections with robust error handling and reconnection logic.

### Server Process Management

```mermaid
flowchart TD
    START_SERVER["_open_server()"] --> ENV_CHECK{"run_offscreen?"}
    ENV_CHECK -->|Yes| OFFSCREEN_ENV["SDL_VIDEODRIVER=offscreen<br/>SDL_HINT_CUDA_DEVICE=0"]
    ENV_CHECK -->|No| NORMAL_ENV["Standard environment"]
    
    OFFSCREEN_ENV --> CMD_BUILD
    NORMAL_ENV --> CMD_BUILD["Build server command"]
    
    CMD_BUILD --> CMD_PARTS["[CarlaUE4.sh, map_path,<br/>-benchmark, -carla-server,<br/>-fps=10, -world-port=port,<br/>-windowed, -ResX=width, -ResY=height,<br/>-carla-no-hud]"]
    
    CMD_PARTS --> POPEN["subprocess.Popen()"]
    POPEN --> SERVER_PID["Store server.pid"]
    
    subgraph "Connection Management"
        CLIENT_CREATE["CarlaClient(host, port)"] --> CONNECTION_ATTEMPTS["connect(attempts=100)"]
        CONNECTION_ATTEMPTS --> SETTINGS_LOAD["game.load_settings()"]
        SETTINGS_LOAD --> POSITIONS_GET["scene.player_start_spots"]
    end
    
    SERVER_PID --> CLIENT_CREATE
    
    subgraph "Error Handling"
        TCP_ERROR["TCPConnectionError"] --> RECONNECT_LOGIC
        CONNECTION_LOST["Connection Lost"] --> RECONNECT_LOGIC["Reconnection Logic"]
        RECONNECT_LOGIC --> CLOSE_BOTH["close_client_and_server()"]
        CLOSE_BOTH --> SETUP_RETRY["setup_client_and_server()"]
    end
```

### Server Termination Strategy

The `_close_server()` method implements escalating termination attempts:

1. **Graceful**: `server.terminate()` (attempts 0-4)
2. **Forceful**: `server.kill()` (attempts 5-9)  
3. **Signal**: `os.kill(pid, SIGTERM)` (attempts 10-14)
4. **Nuclear**: `os.kill(pid, SIGKILL)` (attempts 15+)

Sources: [Environment/carla_environment_wrapper.py:206-242](), [Environment/carla_environment_wrapper.py:179-204]()

## Reward System and Termination Conditions

The environment implements a multi-component reward function that encourages speed while penalizing unsafe driving behaviors.

### Reward Calculation Formula

```mermaid
flowchart TB
    MEASUREMENTS["measurements.player_measurements"] --> SPEED_REWARD["speed_reward = forward_speed - 1<br/>(capped at 30.0)"]
    
    MEASUREMENTS --> LANE_PENALTY["lane_penalty = intersection_otherlane<br/>* (car_speed + 1.5) * 1.2"]
    
    MEASUREMENTS --> OFFROAD_PENALTY["offroad_penalty = intersection_offroad<br/>* (car_speed + 2.5) * 1.5"]
    
    COLLISION_CHECK["Collision Detection"] --> COLLISION_PENALTY["collision_penalty = 250"]
    
    CONTROL_INPUT["self.control.steer"] --> STEERING_PENALTY["steering_penalty = abs(steer) * 2"]
    
    SPEED_REWARD --> REWARD_CALC["reward = speed_reward * 1.2<br/>- lane_penalty<br/>- offroad_penalty<br/>- collision_penalty<br/>- steering_penalty"]
    LANE_PENALTY --> REWARD_CALC
    OFFROAD_PENALTY --> REWARD_CALC  
    COLLISION_PENALTY --> REWARD_CALC
    STEERING_PENALTY --> REWARD_CALC
    
    REWARD_CALC --> SCALE_DOWN["reward /= 10"]
    
    EARLY_TERM_CHECK{"early_termination_enabled?"} --> EARLY_PUNISHMENT["reward -= early_termination_punishment"]
    SCALE_DOWN --> EARLY_TERM_CHECK
```

### Termination Conditions

The episode terminates when any of these conditions are met:

1. **Collision Detection**: Vehicle/pedestrian/object contact or low-speed collision simulation
2. **Time Limit**: `measurements.game_timestamp >= episode_max_time`
3. **Vehicle Stuck**: Throttle applied but `forward_speed < 0.75` for `kill_if_unmoved_for_n_steps`
4. **Early Termination**: Consecutive negative reward steps exceed `max_neg_steps` threshold

Sources: [Environment/carla_environment_wrapper.py:291-306](), [Environment/carla_environment_wrapper.py:273-289](), [Environment/carla_environment_wrapper.py:243-253]()

## Key Methods Reference

### Core RL Interface Methods

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `reset()` | `force_environment_reset=True` | `dict` | Initializes new episode and returns initial observation |
| `step()` | `action_idx: int/list` | `tuple` | Executes action and returns (observation, reward, done, info) |
| `render()` | None | None | Updates visual display with current sensor data |
| `close()` | None | None | Terminates server process and cleans up resources |

### Internal Management Methods

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `setup_client_and_server()` | Initialize CARLA infrastructure | Spawn server process, create client connection, load settings |
| `_take_action()` | Convert action to vehicle controls | Map discrete action to VehicleControl, apply speed limiting |
| `_update_state()` | Process sensor data and measurements | Read CARLA data, calculate reward, update observation dict |
| `_restart_environment_episode()` | Handle episode transitions | Position selection, speedup phase, state initialization |

### Configuration and Utility Methods

| Method | Purpose | Configuration Source |
|--------|---------|---------------------|
| `create_camera()` | Initialize sensor objects | `camera_settings` dict, `carla_config` parameters |
| `init_renderer()` | Setup pygame display | `carla_config.render_width/height` |
| `get_rendered_image()` | Prepare display data | Multi-camera vertical stacking |
| `save_screenshots()` | Persist sensor images | Timestamped file outputs |

Sources: [Environment/carla_environment_wrapper.py:39-439]()

---

# Page: Base Environment Interface

# Base Environment Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/environment_wrapper.py](Environment/environment_wrapper.py)

</details>



This page documents the `EnvironmentWrapper` abstract base class that defines the standard interface for simulation environments in the CARLA RL system. This class provides the foundation for all environment implementations and establishes the OpenAI Gym-compatible interface used by RL algorithms. For the concrete CARLA implementation, see [CarlaEnvironmentWrapper](#3.1). For information about actions and observations, see [Actions and Observations](#3.3).

## Interface Overview

The `EnvironmentWrapper` class serves as the abstract base class that defines the standard interface contract for all simulation environments. It provides both concrete implementations of common functionality and abstract method stubs that must be implemented by subclasses.

```mermaid
graph TB
    subgraph "Abstract Base Interface"
        EW["EnvironmentWrapper"]
        ABSTRACT_METHODS["Abstract Methods<br/>_take_action()<br/>_update_state()<br/>_restart_environment_episode()<br/>get_rendered_image()"]
    end
    
    subgraph "Concrete Implementations"
        CEW["CarlaEnvironmentWrapper"]
        OTHER["Other Environments<br/>(Future Extensions)"]
    end
    
    subgraph "RL Algorithm Interface"
        RESET["reset()"]
        STEP["step()"]
        RENDER["render()"]
    end
    
    subgraph "Human Interface"
        USER_ACTION["get_action_from_user()"]
        KEY_MAPPING["key_to_action"]
        AVAILABLE_KEYS["get_available_keys()"]
    end
    
    subgraph "Action System"
        ACTION_MAP["actions dictionary"]
        IDX_TO_ACTION["_idx_to_action()"]
        ACTION_TO_IDX["_action_to_idx()"]
    end
    
    EW --> ABSTRACT_METHODS
    EW --> CEW
    EW --> OTHER
    
    EW --> RESET
    EW --> STEP  
    EW --> RENDER
    
    EW --> USER_ACTION
    EW --> KEY_MAPPING
    EW --> AVAILABLE_KEYS
    
    EW --> ACTION_MAP
    EW --> IDX_TO_ACTION
    EW --> ACTION_TO_IDX
    
    CEW -.->|"implements"| ABSTRACT_METHODS
```

**Abstract Base Class Interface Structure**

Sources: [Environment/environment_wrapper.py:8-248]()

## Core Interface Methods

The `EnvironmentWrapper` provides the standard RL environment interface that algorithms expect. These methods form the primary API contract.

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `reset(force_environment_reset=True)` | `observation` | Reset environment and return initial observation |
| `step(action_idx)` | `(observation, reward, done, info)` | Execute action and return environment response |
| `render()` | `None` | Display current environment state to screen |
| `get_random_action()` | `int` or `np.array` | Return random valid action for exploration |

```mermaid
sequenceDiagram
    participant "RL_Algorithm" as RL
    participant "EnvironmentWrapper" as EW
    participant "Concrete_Implementation" as CI
    
    RL->>EW: reset()
    EW->>EW: _restart_environment_episode()
    EW->>EW: _update_state()
    EW->>CI: get_rendered_image()
    EW-->>RL: observation
    
    loop "Training Loop"
        RL->>EW: step(action_idx)
        EW->>EW: _take_action(action_idx)
        EW->>EW: _update_state()
        EW-->>RL: (observation, reward, done, info)
    end
    
    RL->>EW: render()
    EW->>CI: get_rendered_image()
    EW->>EW: renderer.render_image()
```

**RL Algorithm Interaction Flow**

The `step()` method [Environment/environment_wrapper.py:114-130]() implements the core RL loop by calling abstract methods that subclasses must implement. The `reset()` method [Environment/environment_wrapper.py:147-168]() handles episode initialization and state preprocessing.

Sources: [Environment/environment_wrapper.py:114-168]()

## Abstract Methods Contract

Subclasses must implement these abstract methods to provide environment-specific functionality:

```mermaid
graph LR
    subgraph "Required Implementations"
        TAKE_ACTION["_take_action(action_idx)<br/>Send action to simulator"]
        UPDATE_STATE["_update_state()<br/>Update state, reward, done"]
        RESTART_ENV["_restart_environment_episode()<br/>Reset simulation state"]
        GET_IMAGE["get_rendered_image()<br/>Return display image"]
    end
    
    subgraph "Optional Implementations"
        PREPROCESS["_preprocess_state(state)<br/>State preprocessing"]
        SAVE_SCREENS["save_screenshots()<br/>Save screen captures"]
        MEASUREMENTS_PROP["measurements property<br/>Environment measurements"]
    end
    
    TAKE_ACTION -.->|"called by"| STEP_METHOD["step()"]
    UPDATE_STATE -.->|"called by"| STEP_METHOD
    UPDATE_STATE -.->|"called by"| RESET_METHOD["reset()"]
    RESTART_ENV -.->|"called by"| RESET_METHOD
    GET_IMAGE -.->|"called by"| RENDER_METHOD["render()"]
```

**Abstract Method Dependencies**

| Method | Signature | Required | Purpose |
|--------|-----------|----------|---------|
| `_take_action` | `(action_idx) -> None` | ✓ | Send action to environment |
| `_update_state` | `() -> None` | ✓ | Update `self.observation`, `self.reward`, `self.done`, `self.info` |
| `_restart_environment_episode` | `(force_reset=False) -> None` | ✓ | Reset environment episode |
| `get_rendered_image` | `() -> np.array` | ✓ | Return image for rendering |
| `_preprocess_state` | `(state) -> state` | ✗ | Optional state preprocessing |

Sources: [Environment/environment_wrapper.py:209-247]()

## Action System Architecture

The base class provides a flexible action mapping system that converts between action indices and environment-specific actions:

```mermaid
graph TB
    subgraph "Action Index Space"
        ACTION_IDX["action_idx<br/>0, 1, 2, ..., n-1"]
    end
    
    subgraph "Action Mapping System"
        ACTIONS_DICT["self.actions = {}<br/>Dictionary mapping"]
        IDX_TO_ACTION["_idx_to_action(idx)<br/>actions[idx]"]
        ACTION_TO_IDX["_action_to_idx(action)<br/>reverse lookup"]
    end
    
    subgraph "Environment Action Space"
        ENV_ACTIONS["Environment Actions<br/>Simulator-specific commands"]
    end
    
    subgraph "Human Input Mapping"
        KEY_TO_ACTION["self.key_to_action = {}<br/>Keyboard mapping"]
        GET_USER_ACTION["get_action_from_user()<br/>Keyboard to action_idx"]
    end
    
    ACTION_IDX --> IDX_TO_ACTION
    IDX_TO_ACTION --> ACTIONS_DICT
    ACTIONS_DICT --> ENV_ACTIONS
    
    ENV_ACTIONS --> ACTION_TO_IDX
    ACTION_TO_IDX --> ACTIONS_DICT
    
    KEY_TO_ACTION --> GET_USER_ACTION
    GET_USER_ACTION --> ACTION_IDX
```

**Action Mapping System Architecture**

The action system supports both discrete and continuous control modes through the `discrete_controls` flag [Environment/environment_wrapper.py:28](). Action indices are mapped through the `actions` dictionary [Environment/environment_wrapper.py:16](), allowing flexible action space definitions.

Key attributes for action management:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `actions` | `dict` | Maps action indices to environment actions |
| `action_space_size` | `int` | Number of available discrete actions |
| `discrete_controls` | `bool` | Whether to use discrete or continuous actions |
| `key_to_action` | `dict` | Maps keyboard inputs to action indices |
| `actions_description` | `dict` | Human-readable action descriptions |

Sources: [Environment/environment_wrapper.py:16-30](), [Environment/environment_wrapper.py:67-112]()

## Rendering and Visualization Integration

The base class integrates with the rendering system to provide visual output capabilities:

```mermaid
graph TB
    subgraph "Rendering Control"
        RENDER_ENABLED["is_render_enabled<br/>Enable/disable rendering"]
        AUTO_RENDER["automatic_render<br/>Render after each step"]
        SAVE_SCREENS["save_screens<br/>Screenshot saving flag"]
    end
    
    subgraph "Renderer Integration"
        RENDERER["self.renderer<br/>Renderer instance"]
        RENDER_METHOD["render()<br/>Main rendering method"]
        GET_IMAGE["get_rendered_image()<br/>Abstract method"]
    end
    
    subgraph "Image Pipeline"
        RAW_IMAGE["Raw Environment Image"]
        PROCESSED_IMAGE["Processed Display Image"]
        SCREEN_OUTPUT["Screen Display"]
    end
    
    RENDER_ENABLED --> RENDERER
    AUTO_RENDER --> RENDER_METHOD
    SAVE_SCREENS --> RENDERER
    
    RENDER_METHOD --> GET_IMAGE
    GET_IMAGE --> RAW_IMAGE
    RAW_IMAGE --> PROCESSED_IMAGE
    PROCESSED_IMAGE --> SCREEN_OUTPUT
    
    RENDERER --> SCREEN_OUTPUT
```

**Rendering System Integration**

The rendering system is conditionally initialized based on the `is_render_enabled` parameter [Environment/environment_wrapper.py:45-48](). When enabled, it creates a `Renderer` instance for displaying images obtained through the abstract `get_rendered_image()` method.

Rendering configuration attributes:

| Attribute | Type | Default | Purpose |
|-----------|------|---------|---------|
| `is_render_enabled` | `bool` | `False` | Enable visual rendering |
| `automatic_render` | `bool` | `False` | Render after each step |
| `save_screens` | `bool` | `False` | Save screenshots |
| `renderer` | `Renderer` | `None` | Renderer instance |

Sources: [Environment/environment_wrapper.py:42-48](), [Environment/environment_wrapper.py:132-142]()

## Human Interaction Support

The base class provides comprehensive support for human control and interaction through keyboard input:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_action_from_user()` | Convert keyboard input to action index | `int` |
| `get_available_keys()` | List available keyboard mappings | `list[(str, str)]` |
| `change_phase(phase)` | Switch between training/testing modes | `None` |

The human interaction system supports two input modes:

1. **Numeric Keys**: Direct mapping where keyboard numbers 1-9 correspond to action indices 0-8
2. **Custom Key Mapping**: Environment-specific key combinations defined in `key_to_action` dictionary

```mermaid
graph LR
    subgraph "Input Methods"
        NUMERIC["Numeric Keys<br/>1,2,3...→0,1,2..."]
        CUSTOM["Custom Mapping<br/>Arrow keys, etc."]
    end
    
    subgraph "Processing"
        PRESSED_KEYS["renderer.pressed_keys"]
        GET_USER_ACTION["get_action_from_user()"]
    end
    
    subgraph "Action Output"
        ACTION_IDX["action_idx"]
        DEFAULT_ACTION["default_action = 0"]
    end
    
    NUMERIC --> PRESSED_KEYS
    CUSTOM --> PRESSED_KEYS
    PRESSED_KEYS --> GET_USER_ACTION
    GET_USER_ACTION --> ACTION_IDX
    GET_USER_ACTION --> DEFAULT_ACTION
```

**Human Input Processing Flow**

The `wait_for_explicit_human_action` flag [Environment/environment_wrapper.py:43]() can be used to pause execution until human input is provided, useful for manual control scenarios.

Sources: [Environment/environment_wrapper.py:88-112](), [Environment/environment_wrapper.py:189-203]()

---

# Page: Actions and Observations

# Actions and Observations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/carla_environment_wrapper.py](Environment/carla_environment_wrapper.py)
- [README.md](README.md)

</details>



This page documents the discrete action space, observation structure, and reward calculation system used in the CARLA Reinforcement Learning environment. These components form the core interface between RL algorithms and the CARLA simulator, defining how agents interact with and perceive the driving environment.

For information about the overall environment architecture, see [CarlaEnvironmentWrapper](#3.1). For configuration of camera sensors and their data processing, see [Sensor Configuration](#6.2).

## Action Space

The environment uses a discrete action space with 9 predefined actions, each mapped to specific throttle/brake and steering combinations. This discretization simplifies the control space while covering the essential driving maneuvers.

### Action Mapping

```mermaid
graph TD
    subgraph "Action Space"
        A0[0: "NO-OP"]
        A1[1: "TURN_LEFT"]
        A2[2: "TURN_RIGHT"] 
        A3[3: "GAS"]
        A4[4: "BRAKE"]
        A5[5: "GAS_AND_TURN_LEFT"]
        A6[6: "GAS_AND_TURN_RIGHT"]
        A7[7: "BRAKE_AND_TURN_LEFT"]
        A8[8: "BRAKE_AND_TURN_RIGHT"]
    end
    
    subgraph "Control Values [throttle/brake, steering]"
        C0["[0.0, 0.0]"]
        C1["[0.0, -steering_strength]"]
        C2["[0.0, steering_strength]"]
        C3["[gas_strength-0.15, 0.0]"]
        C4["[-brake_strength, 0.0]"]
        C5["[gas_strength-0.3, -steering_strength]"]
        C6["[gas_strength-0.3, steering_strength]"]
        C7["[-brake_strength, -steering_strength]"]
        C8["[-brake_strength, steering_strength]"]
    end
    
    subgraph "VehicleControl"
        VC["VehicleControl()"]
        THROTTLE["control.throttle"]
        BRAKE["control.brake"] 
        STEER["control.steer"]
    end
    
    A0 --> C0
    A1 --> C1
    A2 --> C2
    A3 --> C3
    A4 --> C4
    A5 --> C5
    A6 --> C6
    A7 --> C7
    A8 --> C8
    
    C0 --> VC
    C1 --> VC
    C2 --> VC
    C3 --> VC
    C4 --> VC
    C5 --> VC
    C6 --> VC
    C7 --> VC
    C8 --> VC
    
    VC --> THROTTLE
    VC --> BRAKE
    VC --> STEER
```

**Action Space Configuration**

| Action Index | Description | Throttle/Brake | Steering | Usage |
|--------------|-------------|----------------|----------|-------|
| 0 | NO-OP | 0.0 | 0.0 | Maintain current speed |
| 1 | TURN_LEFT | 0.0 | -0.35 | Turn left without acceleration |
| 2 | TURN_RIGHT | 0.0 | 0.35 | Turn right without acceleration |
| 3 | GAS | 0.85 | 0.0 | Accelerate forward |
| 4 | BRAKE | -0.6 | 0.0 | Apply brakes |
| 5 | GAS_AND_TURN_LEFT | 0.7 | -0.35 | Accelerate while turning left |
| 6 | GAS_AND_TURN_RIGHT | 0.7 | 0.35 | Accelerate while turning right |
| 7 | BRAKE_AND_TURN_LEFT | -0.6 | -0.35 | Brake while turning left |
| 8 | BRAKE_AND_TURN_RIGHT | -0.6 | 0.35 | Brake while turning right |

The action strength parameters are configurable:
- `steering_strength`: 0.35 (default)
- `gas_strength`: 1.0 (default) 
- `brake_strength`: 0.6 (default)

*Sources: [Environment/carla_environment_wrapper.py:124-135](), [Environment/carla_environment_wrapper.py:121-123]()*

### Action Processing

The `_take_action` method converts discrete action indices to CARLA vehicle controls with additional safety constraints:

```mermaid
flowchart TD
    INPUT["action_idx (int 0-8)"]
    LOOKUP["actions[action_idx]"]
    CONTROL["VehicleControl()"]
    
    subgraph "Safety Processing"
        SPEED_CHECK["car_speed > 35.0?"]
        THROTTLE_REDUCE["Reduce throttle by 20%"]
        CLIP_THROTTLE["clip(action[0], 0, 1)"]
        CLIP_STEER["clip(action[1], -1, 1)"] 
        CLIP_BRAKE["abs(clip(action[0], -1, 0))"]
    end
    
    subgraph "Vehicle Control"
        SET_THROTTLE["control.throttle"]
        SET_STEER["control.steer"]
        SET_BRAKE["control.brake"]
        SET_FLAGS["hand_brake=False, reverse=False"]
    end
    
    SEND["game.send_control(control)"]
    
    INPUT --> LOOKUP
    LOOKUP --> CONTROL
    CONTROL --> SPEED_CHECK
    
    SPEED_CHECK -->|Yes| THROTTLE_REDUCE
    SPEED_CHECK -->|No| CLIP_THROTTLE
    THROTTLE_REDUCE --> CLIP_THROTTLE
    
    CLIP_THROTTLE --> SET_THROTTLE
    CLIP_STEER --> SET_STEER
    CLIP_BRAKE --> SET_BRAKE
    SET_FLAGS --> SEND
```

*Sources: [Environment/carla_environment_wrapper.py:340-371]()*

## Observation Structure

The observation is a dictionary containing multi-modal sensor data and vehicle measurements. The structure varies based on the camera configuration specified during environment initialization.

### Observation Data Flow

```mermaid
graph TB
    subgraph "CARLA Measurements"
        MEASUREMENTS["measurements.player_measurements"]
        ACCELERATION["acceleration"]
        FORWARD_SPEED["forward_speed"]
        INTERSECTION_LANE["intersection_otherlane"]
        INTERSECTION_ROAD["intersection_offroad"]
    end
    
    subgraph "Sensor Data"
        SENSOR_DATA["sensor_data"]
        RGB_DATA["CameraRGB.data"]
        SEGMENT_DATA["CameraSegment.data"] 
        DEPTH_DATA["CameraDepth.data"]
    end
    
    subgraph "Observation Dictionary"
        OBS_DICT["observation = {}"]
        
        subgraph "Base Measurements"
            OBS_ACCEL["'acceleration'"]
            OBS_SPEED["'forward_speed'"]
            OBS_LANE["'intersection_otherlane'"]
            OBS_ROAD["'intersection_offroad'"]
        end
        
        subgraph "Optional Camera Data"
            OBS_RGB["'rgb_image'"]
            OBS_SEG["'segmented_image'"]
            OBS_DEPTH["'depth_map'"]
            OBS_COLORED["'colored_segmented_image'"]
            OBS_COALESCED["'coalesced_data'"]
        end
    end
    
    ACCELERATION --> OBS_ACCEL
    FORWARD_SPEED --> OBS_SPEED
    INTERSECTION_LANE --> OBS_LANE
    INTERSECTION_ROAD --> OBS_ROAD
    
    RGB_DATA -->|if rgb_camera| OBS_RGB
    SEGMENT_DATA -->|if segment_camera| OBS_SEG
    DEPTH_DATA -->|if depth_camera| OBS_DEPTH
    
    OBS_SEG -->|if autocolor_segments| OBS_COLORED
    OBS_SEG -->|if enable_coalesced_output| OBS_COALESCED
    OBS_DEPTH -->|if enable_coalesced_output| OBS_COALESCED
```

### Observation Components

**Core Measurements** (always present):
- `acceleration`: Vehicle acceleration vector
- `forward_speed`: Current forward velocity in m/s
- `intersection_otherlane`: Proportion of vehicle in wrong lane (0-1)
- `intersection_offroad`: Proportion of vehicle off-road (0-1)

**Camera Data** (conditional based on camera configuration):
- `rgb_image`: RGB camera feed when `'SceneFinal'` in cameras
- `segmented_image`: Semantic segmentation when `'SemanticSegmentation'` in cameras  
- `depth_map`: Depth information when `'Depth'` in cameras
- `colored_segmented_image`: Colorized segmentation for visualization
- `coalesced_data`: Combined depth and segmentation data

*Sources: [Environment/carla_environment_wrapper.py:309-330](), [Environment/carla_environment_wrapper.py:76-78]()*

## Reward System

The reward function combines multiple driving performance metrics to encourage safe, efficient navigation. The reward is calculated in the `_update_state` method and scaled to appropriate ranges.

### Reward Calculation

```mermaid
graph TD
    subgraph "Speed Component"
        CAR_SPEED["car_speed"]
        SPEED_REWARD["speed_reward = car_speed - 1"]
        SPEED_CAP["cap at 30.0"]
        SPEED_SCALED["* 1.2"]
    end
    
    subgraph "Lane Violation Penalty"
        OTHERLANE["intersection_otherlane"]
        LANE_PENALTY["* (car_speed + 1.5) * 1.2"]
    end
    
    subgraph "Off-Road Penalty"  
        OFFROAD["intersection_offroad"]
        ROAD_PENALTY["* (car_speed + 2.5) * 1.5"]
    end
    
    subgraph "Collision Penalty"
        COLLISION["is_collision"]
        COLLISION_PENALTY["* 250"]
    end
    
    subgraph "Steering Penalty"
        STEER_ABS["abs(control.steer)"]
        STEER_PENALTY["* 2"]
    end
    
    subgraph "Final Reward"
        REWARD_SUM["reward = speed_component - lane_penalty - road_penalty - collision_penalty - steer_penalty"]
        REWARD_SCALED["reward /= 10"]
    end
    
    CAR_SPEED --> SPEED_REWARD
    SPEED_REWARD --> SPEED_CAP
    SPEED_CAP --> SPEED_SCALED
    
    OTHERLANE --> LANE_PENALTY
    OFFROAD --> ROAD_PENALTY
    COLLISION --> COLLISION_PENALTY
    STEER_ABS --> STEER_PENALTY
    
    SPEED_SCALED --> REWARD_SUM
    LANE_PENALTY --> REWARD_SUM
    ROAD_PENALTY --> REWARD_SUM
    COLLISION_PENALTY --> REWARD_SUM
    STEER_PENALTY --> REWARD_SUM
    
    REWARD_SUM --> REWARD_SCALED
```

### Reward Components

| Component | Formula | Purpose | Scale |
|-----------|---------|---------|-------|
| Speed Reward | `(car_speed - 1) * 1.2` | Encourage forward progress | Max: 36.0 |
| Lane Penalty | `-intersection_otherlane * (car_speed + 1.5) * 1.2` | Penalize wrong lane driving | Variable |
| Off-Road Penalty | `-intersection_offroad * (car_speed + 2.5) * 1.5` | Penalize leaving roadway | Variable |
| Collision Penalty | `-is_collision * 250` | Strongly penalize crashes | -250 or 0 |
| Steering Penalty | `-abs(control.steer) * 2` | Encourage smooth steering | Max: -2.0 |

The final reward is divided by 10 to scale it to a reasonable range for RL algorithms.

*Sources: [Environment/carla_environment_wrapper.py:291-300](), [Environment/carla_environment_wrapper.py:273-289]()*

### Early Termination System

The environment supports optional early termination to prevent agents from getting stuck in poor states:

```mermaid
flowchart TD
    subgraph "Early Termination Conditions"
        OFFROAD_CHECK["intersection_offroad > 0.95"]
        REWARD_CHECK["reward < -1"]
        STUCK_CHECK["throttle=0 AND speed<0.1 AND brake≠0"]
    end
    
    INCREMENT["cur_neg_steps += 1"]
    DECAY["cur_neg_steps /= 2"]
    TERMINATE["cur_neg_steps > max_neg_steps (70)"]
    
    PUNISHMENT["early_termination_punishment = 20.0"]
    DONE["episode done = True"]
    
    OFFROAD_CHECK -->|True| INCREMENT
    REWARD_CHECK -->|True| INCREMENT  
    STUCK_CHECK -->|True| INCREMENT
    
    OFFROAD_CHECK -->|False| DECAY
    REWARD_CHECK -->|False| DECAY
    STUCK_CHECK -->|False| DECAY
    
    INCREMENT --> TERMINATE
    TERMINATE -->|True| PUNISHMENT
    TERMINATE -->|True| DONE
```

*Sources: [Environment/carla_environment_wrapper.py:243-253](), [Environment/carla_environment_wrapper.py:147-151](), [Environment/carla_environment_wrapper.py:302-306]()*

## Action-Observation Loop

The complete action-observation cycle integrates all the above components through the standard RL interface methods `reset()` and `step()`.

### Step Method Flow

```mermaid
sequenceDiagram
    participant Agent
    participant Environment as "CarlaEnvironmentWrapper"
    participant CARLA as "CARLA Server"
    
    Agent->>Environment: step(action_idx)
    
    Environment->>Environment: _take_action(action_idx)
    Note over Environment: Convert action_idx to VehicleControl
    
    Environment->>CARLA: send_control(control)
    CARLA-->>Environment: vehicle state updated
    
    Environment->>CARLA: read_data()
    CARLA-->>Environment: measurements, sensor_data
    
    Environment->>Environment: _update_state()
    Note over Environment: Process measurements<br/>Calculate reward<br/>Build observation dict
    
    Environment->>Environment: check termination conditions
    Note over Environment: Collision detection<br/>Time limit<br/>Early termination
    
    Environment-->>Agent: observation, reward, done, info
```

The `step()` method returns:
- **observation**: Dictionary with sensor data and measurements
- **reward**: Float value calculated from driving performance  
- **done**: Boolean indicating episode termination
- **info**: Dictionary with additional metadata (action taken)

*Sources: [Environment/carla_environment_wrapper.py:255-339](), [README.md:75-118]()*

---

# Page: Human Testing and Interaction

# Human Testing and Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/renderer.py](Environment/renderer.py)
- [human_play.py](human_play.py)

</details>



This document covers the human interface components that enable manual testing and debugging of the CARLA reinforcement learning environment. The system provides keyboard-based vehicle control and visual feedback through camera rendering, allowing developers to manually drive the vehicle and observe the simulation state.

For information about the core environment interface, see [Core Environment System](#3). For configuration of camera sensors and visual settings, see [Configuration System](#5.1).

## Overview

The human testing interface consists of two main components:

- **Manual Control System** (`human_play.py`) - Provides keyboard-based vehicle control with real-time input handling
- **Rendering System** (`Environment/renderer.py`) - Displays camera feeds and sensor data using pygame

These components work together to enable human operators to interact directly with the CARLA simulation environment for testing, debugging, and data collection purposes.

## Manual Control System

The manual control system is implemented in `human_play.py`, which provides a complete interface for human operators to control the vehicle using keyboard input. The system uses a multi-threaded architecture to handle real-time input processing while maintaining the simulation loop.

### Control Architecture

```mermaid
graph TB
    subgraph "Human Control Thread"
        KL["keyboard.Listener"] --> OP["on_press()"]
        KL --> OR["on_release()"]
        OP --> GA["global action"]
        OR --> GA
    end
    
    subgraph "Main Simulation Thread" 
        ML["Main Loop"] --> AM["action_map lookup"]
        AM --> ES["env.step()"]
        ES --> RW["reward calculation"]
        RW --> ER["episode reset"]
    end
    
    subgraph "Global State"
        GA --> GAR["action [0.0, 0.0]"]
        RST["reset flag"] --> ER
        TR["total_reward"] --> RW
    end
    
    subgraph "Action Mapping System"
        AM --> AC0["0: (0.0, 0.0) - No Action"]
        AM --> AC1["1: (0.0, -0.5) - Left"]
        AM --> AC2["2: (0.0, 0.5) - Right"] 
        AM --> AC3["3: (1.0, 0.0) - Accelerate"]
        AM --> AC4["4: (-0.5, 0.0) - Brake"]
        AM --> AC5["5: (1.0, -0.5) - Accel + Left"]
        AM --> AC6["6: (1.0, 0.5) - Accel + Right"]
        AM --> AC7["7: (-0.5, -0.5) - Brake + Left"]
        AM --> AC8["8: (-0.5, 0.5) - Brake + Right"]
    end
    
    GAR -.-> AM
    
    style KL fill:#f9f9f9
    style ES fill:#e8f4f8
    style AM fill:#fff2e8
```

Sources: [human_play.py:41-63](), [human_play.py:20-30]()

### Keyboard Input Handling

The system uses the `pynput` library to capture keyboard events in a separate thread. Input handling is implemented through event callbacks that modify global state variables:

| Key | Action | Effect |
|-----|--------|---------|
| Up Arrow | Accelerate | Sets `action[0] = gas_strength` (1.0) |
| Down Arrow | Brake | Sets `action[0] = brake_strength` (-0.5) |
| Left Arrow | Steer Left | Sets `action[1] = -steering_strength` (-0.5) |
| Right Arrow | Steer Right | Sets `action[1] = steering_strength` (0.5) |
| Spacebar | Reset Episode | Sets `reset = True` |

The key press and release handlers maintain smooth control by setting action values on press and resetting them to 0.0 on release.

Sources: [human_play.py:45-51](), [human_play.py:53-57]()

### Action Mapping System

The control system maps continuous action values to discrete action indices using a bidirectional mapping system:

```mermaid
graph LR
    subgraph "Continuous Actions"
        CA["action = [throttle, steering]<br/>Range: [-0.5 to 1.0, -0.5 to 0.5]"]
    end
    
    subgraph "Discrete Action Space"
        D0["0: (0.0, 0.0)"]
        D1["1: (0.0, -0.5)"] 
        D2["2: (0.0, 0.5)"]
        D3["3: (1.0, 0.0)"]
        D4["4: (-0.5, 0.0)"]
        D5["5: (1.0, -0.5)"]
        D6["6: (1.0, 0.5)"]
        D7["7: (-0.5, -0.5)"]
        D8["8: (-0.5, 0.5)"]
    end
    
    subgraph "Environment Interface"
        ES["env.step(action_index)"]
        CEW["CarlaEnvironmentWrapper"]
    end
    
    CA --> AM["action_map[tuple(action)]"]
    AM --> D0
    AM --> D1 
    AM --> D2
    AM --> D3
    AM --> D4
    AM --> D5
    AM --> D6
    AM --> D7
    AM --> D8
    
    D0 --> ES
    D1 --> ES
    D2 --> ES
    D3 --> ES
    D4 --> ES
    D5 --> ES
    D6 --> ES
    D7 --> ES
    D8 --> ES
    
    ES --> CEW
```

Sources: [human_play.py:20-30](), [human_play.py:89]()

### Frame Processing and Performance

The system implements frame skipping to balance responsiveness with computational efficiency:

- **Frame Skip**: Configurable number of simulation steps per human input (default: 5)
- **Debug Logging**: Optional FPS monitoring and action logging for performance analysis
- **Reward Tracking**: Accumulates episode rewards and displays totals on episode completion

Sources: [human_play.py:32](), [human_play.py:87-95](), [human_play.py:36-39]()

## Rendering and Visualization System

The `Renderer` class provides pygame-based visualization capabilities for displaying camera feeds and sensor data from the CARLA simulation. It supports real-time display of RGB, depth, and segmentation images with automatic scaling and normalization.

### Renderer Architecture

```mermaid
graph TB
    subgraph "Renderer Class Components"
        RC["Renderer()"] --> CS["create_screen()"]
        RC --> RI["render_image()"]
        RC --> NI["normalize_image()"]
        RC --> GE["get_events()"]
    end
    
    subgraph "Pygame Integration"
        CS --> PD["pygame.display.set_mode()"]
        RI --> PS["pygame.surfarray.make_surface()"]
        PS --> PT["pygame.transform.scale()"]
        GE --> PE["pygame.event.get()"]
    end
    
    subgraph "Image Processing Pipeline"
        IMG["Input Image<br/>[H, W, C] or [H, W]"] --> NI
        NI --> NORM["Normalized [0-255]"]
        NORM --> RI
        RI --> SURF["pygame Surface"]
        SURF --> DISP["Display Window"]
    end
    
    subgraph "Event System" 
        PE --> KD["KEYDOWN events"]
        PE --> KU["KEYUP events"] 
        PE --> QU["QUIT events"]
        KD --> ESC["ESC -> close()"]
        QU --> CL["Window close"]
    end
    
    style IMG fill:#f9f9f9
    style DISP fill:#e8f4f8
    style RC fill:#fff2e8
```

Sources: [Environment/renderer.py:6-14](), [Environment/renderer.py:37-54](), [Environment/renderer.py:56-71]()

### Image Processing Pipeline

The renderer handles multiple image formats and applies automatic normalization and scaling:

**Supported Input Formats:**
- Grayscale images `[H, W]`
- Color images with channels-first `[3, H, W]` or `[1, H, W]`
- Color images with channels-last `[H, W, 3]`

**Processing Steps:**
1. **Normalization**: Values scaled to 0-255 range using min-max scaling
2. **Channel Management**: Grayscale converted to 3-channel RGB, channels reordered as needed
3. **Surface Creation**: NumPy array converted to pygame surface with axis swapping
4. **Scaling**: Image scaled to match window dimensions

Sources: [Environment/renderer.py:28-35](), [Environment/renderer.py:44-52]()

### Window Management

The renderer provides complete window lifecycle management:

| Method | Purpose | Implementation |
|--------|---------|---------------|
| `create_screen()` | Initialize pygame window | Sets display mode, caption, and opens window |
| `render_image()` | Display processed image | Handles image pipeline and screen updates |
| `get_events()` | Process window events | Handles keyboard input and window closing |
| `close()` | Clean shutdown | Sets closed flag and calls `pygame.quit()` |

The event system captures ESC key presses and window close events for graceful shutdown.

Sources: [Environment/renderer.py:16-26](), [Environment/renderer.py:81-87]()

## Integration with CarlaEnvironmentWrapper

The human testing components integrate with the main environment through shared interfaces and optional rendering capabilities:

```mermaid
graph TB
    subgraph "Human Interface Layer"
        HP["human_play.py"] --> KI["Keyboard Input Thread"]
        HP --> ML["Main Control Loop"]
    end
    
    subgraph "Environment Layer"
        CEW["CarlaEnvironmentWrapper"] --> SR["step() / reset()"]
        CEW --> RS["Renderer Support"]
        RS --> R["Renderer()"]
    end
    
    subgraph "CARLA Integration"
        SR --> CS["CARLA Client"]
        CS --> SENS["Camera Sensors"]
        SENS --> RGB["RGB Camera"]
        SENS --> DEP["Depth Camera"] 
        SENS --> SEG["Segmentation Camera"]
    end
    
    subgraph "Data Flow"
        KI --> GA["Global Action State"]
        ML --> AM["Action Mapping"]
        AM --> SR
        
        RGB --> R
        DEP --> R
        SEG --> R
        
        R --> DISP["pygame Display"]
    end
    
    style HP fill:#f3e5f5
    style CEW fill:#e1f5fe  
    style R fill:#fff3e0
```

Sources: [human_play.py:67](), [human_play.py:89](), [Environment/renderer.py:37-54]()

### Environment Configuration for Human Testing

The human testing script configures the environment with specific settings optimized for interactive use:

- **Rendering**: Disabled by default (`is_render_enabled=False`) for performance
- **Cameras**: Multi-modal sensor setup `['SceneFinal', 'Depth', 'SemanticSegmentation']`
- **Offscreen Mode**: Disabled (`run_offscreen=False`) to allow window display
- **Speedup Steps**: Configured for responsiveness (`num_speedup_steps = 10`)
- **Screen Saving**: Optional screenshot capture disabled by default

Sources: [human_play.py:67]()

Human Testing and Interaction

Human Testing and Interaction provides the interface layer between human operators and the CARLA simulation environment, enabling manual control for testing, debugging, and demonstration purposes through keyboard input and real-time visual feedback.

---

# Page: Manual Control System

# Manual Control System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [human_play.py](human_play.py)

</details>



## Purpose and Scope

The Manual Control System provides a human interface for testing and debugging the CARLA RL environment through keyboard-controlled vehicle operation. This system allows researchers and developers to manually drive vehicles in the CARLA simulator, providing direct feedback on environment behavior and reward structures. The manual control functionality is implemented in `human_play.py` and serves as both a testing utility and demonstration of the environment's capabilities.

For information about the underlying environment wrapper, see [Core Environment System](#3). For details about the rendering and visualization components, see [Rendering and Visualization](#4.2).

## System Architecture

The manual control system operates through a multi-threaded architecture that separates keyboard input handling from the main simulation loop:

### Overall Architecture

```mermaid
graph TB
    subgraph "Main Thread"
        MAIN_LOOP["main_loop"]
        ENV_STEP["env.step()"]
        REWARD_CALC["reward_calculation"]
        RESET_CHECK["reset_logic"]
    end
    
    subgraph "Input Thread"
        KEYBOARD_LISTENER["keyboard.Listener"]
        ON_PRESS["on_press()"]
        ON_RELEASE["on_release()"]
        ACTION_UPDATE["action_state_update"]
    end
    
    subgraph "Action System"
        ACTION_MAP["action_map"]
        DISCRETE_ACTIONS["discrete_actions[0-8]"]
        CONTINUOUS_MAPPING["(throttle,steering)_tuples"]
    end
    
    subgraph "CARLA Environment"
        CARLA_ENV["CarlaEnvironmentWrapper"]
        VEHICLE_CONTROL["vehicle_control"]
        SENSOR_DATA["sensor_feedback"]
    end
    
    KEYBOARD_LISTENER --> ON_PRESS
    KEYBOARD_LISTENER --> ON_RELEASE
    ON_PRESS --> ACTION_UPDATE
    ON_RELEASE --> ACTION_UPDATE
    ACTION_UPDATE --> ACTION_MAP
    
    MAIN_LOOP --> ACTION_MAP
    ACTION_MAP --> DISCRETE_ACTIONS
    DISCRETE_ACTIONS --> CONTINUOUS_MAPPING
    CONTINUOUS_MAPPING --> ENV_STEP
    ENV_STEP --> CARLA_ENV
    CARLA_ENV --> VEHICLE_CONTROL
    CARLA_ENV --> SENSOR_DATA
    SENSOR_DATA --> REWARD_CALC
    REWARD_CALC --> RESET_CHECK
    RESET_CHECK --> MAIN_LOOP
```

Sources: [human_play.py:41-104]()

## Action Mapping System

The manual control system uses a discrete action space that maps keyboard inputs to predefined vehicle control actions:

### Action Configuration

| Action ID | Throttle | Steering | Description |
|-----------|----------|----------|-------------|
| 0 | 0.0 | 0.0 | No action |
| 1 | 0.0 | -0.5 | Steer left |
| 2 | 0.0 | 0.5 | Steer right |
| 3 | 1.0 | 0.0 | Accelerate |
| 4 | -0.5 | 0.0 | Brake |
| 5 | 1.0 | -0.5 | Accelerate + steer left |
| 6 | 1.0 | 0.5 | Accelerate + steer right |
| 7 | -0.5 | -0.5 | Brake + steer left |
| 8 | -0.5 | 0.5 | Brake + steer right |

The action mapping is implemented through two complementary dictionaries:

```mermaid
graph LR
    subgraph "Action Definitions"
        ACTIONS_DICT["actions{0:(0,0), 1:(0,-0.5), ...}"]
        ACTION_MAP_DICT["action_map{(0,0):0, (0,-0.5):1, ...}"]
    end
    
    subgraph "Control Parameters"
        STEERING_STRENGTH["steering_strength = 0.5"]
        GAS_STRENGTH["gas_strength = 1.0"] 
        BRAKE_STRENGTH["brake_strength = -0.5"]
    end
    
    subgraph "Runtime State"
        CURRENT_ACTION["action = [throttle, steering]"]
        LOOKUP_ACTION["action_map[tuple(action)]"]
    end
    
    STEERING_STRENGTH --> ACTIONS_DICT
    GAS_STRENGTH --> ACTIONS_DICT
    BRAKE_STRENGTH --> ACTIONS_DICT
    ACTIONS_DICT --> ACTION_MAP_DICT
    CURRENT_ACTION --> LOOKUP_ACTION
    ACTION_MAP_DICT --> LOOKUP_ACTION
```

Sources: [human_play.py:13-30]()

## Keyboard Input Handling

The keyboard input system uses the `pynput` library to capture arrow key presses and releases:

### Input Mapping

| Key | Press Action | Release Action | Global Variable |
|-----|--------------|----------------|-----------------|
| Up Arrow | `action[0] = gas_strength` | `action[0] = 0.0` | Throttle control |
| Down Arrow | `action[0] = brake_strength` | `action[0] = 0.0` | Brake control |
| Left Arrow | `action[1] = -steering_strength` | `action[1] = 0.0` | Left steering |
| Right Arrow | `action[1] = steering_strength` | `action[1] = 0.0` | Right steering |
| Space Bar | `reset = True` | No action | Episode reset |

### Input Processing Flow

```mermaid
graph TB
    subgraph "Keyboard Events"
        KEY_PRESS["key_press_event"]
        KEY_RELEASE["key_release_event"]
    end
    
    subgraph "Event Handlers"
        ON_PRESS_FUNC["on_press(key)"]
        ON_RELEASE_FUNC["on_release(key)"]
    end
    
    subgraph "Action State"
        ACTION_ARRAY["action[throttle, steering]"]
        RESET_FLAG["reset_flag"]
    end
    
    subgraph "State Updates"
        THROTTLE_UPDATE["action[0] = throttle_value"]
        STEERING_UPDATE["action[1] = steering_value"]
        RESET_UPDATE["reset = True"]
    end
    
    KEY_PRESS --> ON_PRESS_FUNC
    KEY_RELEASE --> ON_RELEASE_FUNC
    
    ON_PRESS_FUNC --> THROTTLE_UPDATE
    ON_PRESS_FUNC --> STEERING_UPDATE
    ON_PRESS_FUNC --> RESET_UPDATE
    
    ON_RELEASE_FUNC --> THROTTLE_UPDATE
    ON_RELEASE_FUNC --> STEERING_UPDATE
    
    THROTTLE_UPDATE --> ACTION_ARRAY
    STEERING_UPDATE --> ACTION_ARRAY
    RESET_UPDATE --> RESET_FLAG
```

Sources: [human_play.py:45-57]()

## Threading Architecture

The system employs a dual-thread architecture to separate input handling from simulation execution:

### Thread Structure

```mermaid
graph TB
    subgraph "Primary Thread"
        MAIN_THREAD["main_execution_thread"]
        ENV_CREATION["env = CarlaEnv()"]
        ENV_RESET["env.reset()"]
        GAME_LOOP["while True: game_loop"]
        FRAME_SKIP_LOOP["for _ in range(frame_skip)"]
        ENV_STEP_CALL["env.step()"]
    end
    
    subgraph "Input Thread"
        LISTENER_THREAD["t = Thread(target=start_listen)"]
        START_LISTEN_FUNC["start_listen()"]
        KEYBOARD_LISTENER_OBJ["keyboard.Listener()"]
        LISTENER_JOIN["listener.join()"]
    end
    
    subgraph "Shared State"
        GLOBAL_ACTION["global action"]
        GLOBAL_RESET["global reset"]
        TOTAL_REWARD["global total_reward"]
    end
    
    MAIN_THREAD --> ENV_CREATION
    ENV_CREATION --> ENV_RESET
    ENV_RESET --> LISTENER_THREAD
    LISTENER_THREAD --> START_LISTEN_FUNC
    START_LISTEN_FUNC --> KEYBOARD_LISTENER_OBJ
    KEYBOARD_LISTENER_OBJ --> LISTENER_JOIN
    
    LISTENER_THREAD --> GAME_LOOP
    GAME_LOOP --> FRAME_SKIP_LOOP
    FRAME_SKIP_LOOP --> ENV_STEP_CALL
    
    KEYBOARD_LISTENER_OBJ -.-> GLOBAL_ACTION
    KEYBOARD_LISTENER_OBJ -.-> GLOBAL_RESET
    ENV_STEP_CALL -.-> GLOBAL_ACTION
    ENV_STEP_CALL -.-> TOTAL_REWARD
```

The threading implementation ensures non-blocking keyboard input while maintaining consistent simulation timing.

Sources: [human_play.py:72-73](), [human_play.py:77-104]()

## Configuration and Parameters

### Environment Configuration

The manual control system initializes the `CarlaEnvironmentWrapper` with specific parameters:

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `is_render_enabled` | `False` | Disables automatic rendering |
| `num_speedup_steps` | `10` | Simulation speedup factor |
| `run_offscreen` | `False` | Enables display output |
| `cameras` | `['SceneFinal', 'Depth', 'SemanticSegmentation']` | Multi-modal sensor setup |
| `save_screens` | `False` | Disables screenshot saving |

### Control Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `steering_strength` | `0.5` | Maximum steering input magnitude |
| `gas_strength` | `1.0` | Maximum throttle input |
| `brake_strength` | `-0.5` | Brake input magnitude |
| `frame_skip` | `5` | Frames to repeat each action |

### Debug Configuration

The system includes optional debug logging controlled by the `debug_logs` flag:

```mermaid
graph LR
    subgraph "Debug System"
        DEBUG_FLAG["debug_logs = False"]
        FRAME_COUNTER["frame_id"]
        FPS_CALCULATION["fps_calculation"]
        ACTION_LOGGING["action_logging"]
    end
    
    subgraph "Debug Output"
        ACTION_PRINT["Action: [throttle, steering] - ID: action_id"]
        FPS_PRINT["FPS: frames_per_second"]
    end
    
    DEBUG_FLAG --> FRAME_COUNTER
    DEBUG_FLAG --> ACTION_LOGGING
    FRAME_COUNTER --> FPS_CALCULATION
    FPS_CALCULATION --> FPS_PRINT
    ACTION_LOGGING --> ACTION_PRINT
```

Sources: [human_play.py:32-39](), [human_play.py:67](), [human_play.py:79-85]()

## Usage and Operation

### Execution Flow

The manual control system follows this operational sequence:

1. **Initialization**: Create `CarlaEnvironmentWrapper` instance
2. **Environment Reset**: Initialize CARLA simulation state  
3. **Thread Startup**: Launch keyboard input listener thread
4. **Main Loop**: Execute action-step-reward cycle with frame skipping
5. **Episode Management**: Handle resets and reward accumulation

### Frame Processing

The system implements frame skipping to accommodate CARLA's low FPS performance:

```mermaid
graph TB
    subgraph "Frame Skip Loop"
        FRAME_SKIP_START["for _ in range(frame_skip)"]
        ACTION_LOOKUP["action_id = action_map[tuple(action)]"]
        ENV_STEP["observation, reward, done, _ = env.step(action_id)"]
        REWARD_ACCUMULATION["r += reward"]
        DONE_CHECK["if done: break"]
    end
    
    subgraph "Episode Management"
        TOTAL_REWARD_UPDATE["total_reward += r"]
        RESET_CHECK["if reset or done"]
        ENV_RESET["env.reset()"]
        REWARD_PRINT["print(total_reward)"]
    end
    
    FRAME_SKIP_START --> ACTION_LOOKUP
    ACTION_LOOKUP --> ENV_STEP
    ENV_STEP --> REWARD_ACCUMULATION
    REWARD_ACCUMULATION --> DONE_CHECK
    DONE_CHECK --> TOTAL_REWARD_UPDATE
    TOTAL_REWARD_UPDATE --> RESET_CHECK
    RESET_CHECK --> ENV_RESET
    RESET_CHECK --> REWARD_PRINT
```

Sources: [human_play.py:87-103]()

---

# Page: Rendering and Visualization

# Rendering and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/renderer.py](Environment/renderer.py)
- [Environment/utils.py](Environment/utils.py)

</details>



This document covers the rendering and visualization system that provides real-time visual feedback for human testing and debugging of the CARLA RL environment. The system handles display of multi-modal sensor data including RGB cameras, depth maps, and semantic segmentation through a pygame-based renderer with specialized image processing pipelines.

For information about the manual control interface that uses this rendering system, see [Manual Control System](#4.1). For details about sensor configuration and data acquisition, see [Sensor Configuration](#6.2).

## The Renderer Class

The core visualization component is the `Renderer` class, which provides a pygame-based display system for real-time rendering of camera feeds and processed sensor data.

### Display Window Management

The `Renderer` class manages a pygame window with configurable dimensions and handles the display lifecycle:

```mermaid
graph TD
    subgraph "Renderer Lifecycle"
        INIT[Renderer.__init__]
        CREATE[create_screen]
        RENDER[render_image]
        EVENTS[get_events]
        CLOSE[close]
    end
    
    subgraph "Display Properties"
        SIZE["size: (width, height)"]
        SCREEN["screen: pygame.Surface"]
        FPS["fps: 30"]
        OPEN["is_open: bool"]
    end
    
    INIT --> CREATE
    CREATE --> SIZE
    CREATE --> SCREEN
    CREATE --> OPEN
    RENDER --> EVENTS
    EVENTS --> CLOSE
    
    SIZE --> RENDER
    SCREEN --> RENDER
    FPS --> RENDER
```

**Display Window Creation and Management**

Sources: [Environment/renderer.py:6-27]()

The renderer initializes with minimal state and creates the display window on demand through `create_screen()`. The pygame window supports hardware surfaces and double buffering for smooth rendering performance.

### Image Rendering Pipeline

The rendering system processes various image formats and normalizes them for display:

```mermaid
flowchart TD
    INPUT["Input Image<br/>(arbitrary format)"]
    
    subgraph "Format Detection"
        CHECK2D["2D Array?<br/>(grayscale)"]
        CHECK3D["3D Array?<br/>(color/channels)"]
        CHANNELS["Channel Order<br/>Detection"]
    end
    
    subgraph "Image Processing"
        NORMALIZE["normalize_image()<br/>Scale to 0-255"]
        STACK["Stack to RGB<br/>(if grayscale)"]
        TRANSPOSE["Transpose Axes<br/>(channels to last)"]
    end
    
    subgraph "Pygame Display"
        SURFACE["pygame.surfarray<br/>make_surface()"]
        SCALE["pygame.transform<br/>scale()"]
        BLIT["screen.blit()"]
        FLIP["display.flip()"]
    end
    
    INPUT --> CHECK2D
    INPUT --> CHECK3D
    CHECK2D --> STACK
    CHECK3D --> CHANNELS
    CHANNELS --> TRANSPOSE
    STACK --> NORMALIZE
    TRANSPOSE --> NORMALIZE
    NORMALIZE --> SURFACE
    SURFACE --> SCALE
    SCALE --> BLIT
    BLIT --> FLIP
```

**Image Format Handling**

Sources: [Environment/renderer.py:28-55]()

The `render_image()` method automatically handles different input formats:
- 2D arrays are converted to 3-channel RGB by stacking
- 3D arrays with channels-first format are transposed to channels-last
- Images are normalized to the 0-255 range via `normalize_image()`
- The processed image is scaled to fit the display window

### Event Handling System

The renderer captures and processes pygame events for keyboard interaction:

| Event Type | Action | Implementation |
|------------|--------|----------------|
| `KEYDOWN` | Add to `pressed_keys` list | Track active keys for human control |
| `KEYUP` | Remove from `pressed_keys` list | Release key tracking |
| `K_ESCAPE` | Call `close()` | Terminate display window |
| `QUIT` | Call `close()` | Handle window close button |

Sources: [Environment/renderer.py:56-87]()

## Image Processing Pipeline

The visualization system includes specialized processing functions for different sensor modalities, transforming raw sensor data into human-readable visual formats.

### Segmentation Visualization

The segmentation processing pipeline converts semantic class labels into color-coded RGB images:

```mermaid
flowchart LR
    subgraph "Input"
        SEG["Segmented Image<br/>(class labels)"]
        COLORS["Label Colors<br/>(RGB mappings)"]
    end
    
    subgraph "Processing"
        SPLIT["Split RGB Channels<br/>r, g, b = copy()"]
        MAP["Map Class to Color<br/>for each class l:"]
        ASSIGN["r[img==l] = color[l][0]<br/>g[img==l] = color[l][1]<br/>b[img==l] = color[l][2]"]
    end
    
    subgraph "Output"
        RGB["RGB Visualization<br/>shape + (3,)"]
    end
    
    SEG --> SPLIT
    COLORS --> MAP
    SPLIT --> MAP
    MAP --> ASSIGN
    ASSIGN --> RGB
```

**Color Mapping Implementation**

Sources: [Environment/utils.py:90-115]()

The `convert_segmented_to_rgb()` function creates separate R, G, B channel arrays and assigns colors based on segmentation class labels. Each pixel's class determines its final RGB color according to the provided `label_colours` mapping.

### Depth Map Visualization

The depth processing pipeline offers multiple visualization modes for depth sensor data:

```mermaid
graph TD
    subgraph "Input Processing"
        DEPTH["Depth Map<br/>(distance values)"]
        SCALE["Scale Factor<br/>(normalization)"]
        NORMALIZE["normalized_depth =<br/>depth_map * scale_factor"]
    end
    
    subgraph "Logarithmic Processing"
        LOG["logdepth = ones() +<br/>(log(normalized_depth) / 5.70378)"]
        CLIP["clip(logdepth, 0.0, 1.0)"]
    end
    
    subgraph "Visualization Modes"
        GREY["depthmap_to_grey()<br/>Grayscale Output"]
        RGB["depthmap_to_rgb()<br/>Color-coded Output"]
    end
    
    subgraph "Color Mapping"
        HUE["Hue Mapping<br/>Blue (near) → Red (far)"]
        HSV["h_to_rgb()<br/>HSV to RGB conversion"]
    end
    
    DEPTH --> NORMALIZE
    SCALE --> NORMALIZE
    NORMALIZE --> LOG
    LOG --> CLIP
    CLIP --> GREY
    CLIP --> RGB
    RGB --> HUE
    HUE --> HSV
```

**Depth Visualization Implementations**

Sources: [Environment/utils.py:141-196]()

The system provides two depth visualization modes:
- `depthmap_to_grey()`: Creates grayscale visualization with repeated values across RGB channels
- `depthmap_to_rgb()`: Maps depth to color spectrum from blue (near) to red (far) using HSV color space conversion

### Multi-Modal Sensor Integration

The rendering system supports coalescing multiple sensor modalities for advanced visualization:

```mermaid
flowchart TD
    subgraph "Input Sensors"
        SEG["Segmented Image<br/>(class labels)"]
        DEPTH["Depth Map<br/>(distance values)"]
        CLASSES["Classes Combo<br/>(channel mapping)"]
    end
    
    subgraph "Channel Processing"
        CHANNELS["num_channels =<br/>len(classes_combo)"]
        OUTPUT["output = full((channels,) +<br/>depth_map.shape, False)"]
    end
    
    subgraph "Class Mapping"
        ITERATE["for i in range(num_channels):"]
        MASK["output[i] = any([segmented_img==j<br/>for j in classes_combo[i]])"]
        MULTIPLY["output[i] = multiply(output[i],<br/>depth_map) / depth_scaler"]
    end
    
    SEG --> ITERATE
    DEPTH --> ITERATE
    CLASSES --> CHANNELS
    CHANNELS --> OUTPUT
    OUTPUT --> ITERATE
    ITERATE --> MASK
    MASK --> MULTIPLY
```

**Coalesced Depth and Segmentation**

Sources: [Environment/utils.py:117-139]()

The `coalesce_depth_and_segmentation()` function creates multi-channel outputs where each channel contains depth information for specific semantic classes. This enables visualization of class-specific depth distributions.

## Integration with Human Control System

The rendering system integrates with the human control interface to provide real-time visual feedback during manual testing sessions.

### Display Integration Architecture

```mermaid
graph LR
    subgraph "Human Control Flow"
        HUMAN["human_play.py"]
        KEYBOARD["Keyboard Input<br/>Threading"]
        ACTIONS["Action Mapping<br/>0-8 discrete"]
    end
    
    subgraph "Environment Interface"
        WRAPPER["CarlaEnvironmentWrapper"]
        SENSORS["Camera Sensors<br/>RGB, Depth, Segmentation"]
        OBSERVATIONS["Observation Dict"]
    end
    
    subgraph "Rendering Pipeline"
        RENDERER["Renderer Instance"]
        PROCESS["Image Processing<br/>utils.py functions"]
        DISPLAY["Pygame Display<br/>Real-time visualization"]
    end
    
    HUMAN --> KEYBOARD
    KEYBOARD --> ACTIONS
    ACTIONS --> WRAPPER
    WRAPPER --> SENSORS
    SENSORS --> OBSERVATIONS
    OBSERVATIONS --> PROCESS
    PROCESS --> RENDERER
    RENDERER --> DISPLAY
    DISPLAY --> HUMAN
```

**Rendering Integration Points**

Sources: [Environment/renderer.py:1-88](), [Environment/utils.py:85-209]()

The renderer receives processed sensor data from the environment wrapper and provides immediate visual feedback to human operators. The display window shows the current camera view while simultaneously capturing keyboard events for manual control.

### Event Loop Coordination

The rendering system coordinates with the human control event loop through shared state management:

| Component | Responsibility | State Access |
|-----------|----------------|--------------|
| `Renderer.get_events()` | Process pygame events | Updates `pressed_keys` list |
| `human_play.py` | Read keyboard state | Accesses renderer key state |
| `CarlaEnvironmentWrapper` | Generate observations | Provides image data for rendering |

Sources: [Environment/renderer.py:56-79]()

## Technical Implementation Details

### Image Format Conversions

The visualization system handles multiple image format conversions to ensure compatibility between CARLA sensor outputs and pygame display requirements:

```mermaid
flowchart TD
    subgraph "CARLA Sensor Outputs"
        RGB_SENSOR["RGB Camera<br/>uint8 array"]
        DEPTH_SENSOR["Depth Camera<br/>float32 array"]
        SEG_SENSOR["Segmentation Camera<br/>uint8 class labels"]
    end
    
    subgraph "Processing Functions"
        DIRECT["Direct Rendering<br/>(RGB sensors)"]
        DEPTH_GREY["depthmap_to_grey()<br/>(depth → grayscale)"]
        DEPTH_COLOR["depthmap_to_rgb()<br/>(depth → color)"]
        SEG_COLOR["convert_segmented_to_rgb()<br/>(labels → color)"]
    end
    
    subgraph "Pygame Compatible Format"
        NORMALIZED["Normalized uint8<br/>Range [0, 255]"]
        CHANNELS_LAST["Channels Last<br/>(height, width, 3)"]
        SURFACE["pygame.Surface<br/>Ready for display"]
    end
    
    RGB_SENSOR --> DIRECT
    DEPTH_SENSOR --> DEPTH_GREY
    DEPTH_SENSOR --> DEPTH_COLOR
    SEG_SENSOR --> SEG_COLOR
    
    DIRECT --> NORMALIZED
    DEPTH_GREY --> NORMALIZED
    DEPTH_COLOR --> NORMALIZED
    SEG_COLOR --> NORMALIZED
    
    NORMALIZED --> CHANNELS_LAST
    CHANNELS_LAST --> SURFACE
```

**Format Conversion Pipeline**

Sources: [Environment/utils.py:85-196](), [Environment/renderer.py:28-55]()

### Performance Considerations

The rendering system implements several optimizations for real-time performance:

| Optimization | Implementation | Impact |
|--------------|----------------|--------|
| Hardware surfaces | `HWSURFACE` flag in pygame | GPU acceleration for blitting |
| Double buffering | `DOUBLEBUF` flag in pygame | Smooth frame transitions |
| Lazy evaluation | Direct array processing | Minimal memory copying |
| In-place operations | Array modifications without copying | Reduced memory allocation |

Sources: [Environment/renderer.py:16-27]()

### Color Space Conversions

The depth visualization system implements efficient HSV to RGB conversion optimized for single-channel hue mapping:

```mermaid
graph LR
    subgraph "Depth to Hue Mapping"
        DEPTH["Normalized Depth<br/>[0.0, 1.0]"]
        HUE_CALC["hue = ((depth * 160) + 200) / 360<br/>Blue→Red spectrum"]
        HUE["Hue Value<br/>[200°, 360°] normalized"]
    end
    
    subgraph "Optimized HSV→RGB"
        H_TO_RGB["h_to_rgb(h)<br/>Optimized converter"]
        SECTOR["i = int(h * 6)<br/>Hue sector calculation"]
        FRACTION["f = (h * 6) - i<br/>Fractional component"]
        RGB_VALUES["RGB = sector_lookup(i, f)<br/>Direct RGB calculation"]
    end
    
    DEPTH --> HUE_CALC
    HUE_CALC --> HUE
    HUE --> H_TO_RGB
    H_TO_RGB --> SECTOR
    SECTOR --> FRACTION
    FRACTION --> RGB_VALUES
```

**Optimized Color Conversion**

Sources: [Environment/utils.py:184-196]()

The `h_to_rgb()` function implements an optimized version of HSV to RGB conversion with fixed saturation and value (S=1.0, V=1.0), eliminating unnecessary calculations for the depth visualization use case.

---

# Page: Configuration and Utilities

# Configuration and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/carla_config.py](Environment/carla_config.py)
- [Environment/utils.py](Environment/utils.py)

</details>



This document covers the configuration system and utility functions that provide foundational support for the CARLA Reinforcement Learning environment. The configuration system defines rendering parameters, semantic segmentation classes, and color mappings used throughout the environment. The utility library provides essential functions for image processing, data conversion, process management, and statistical operations.

For information about how these components integrate with the core environment wrapper, see [Core Environment System](#3). For details about CARLA server integration that uses these utilities, see [CARLA Integration](#6).

## Configuration System Overview

The configuration system is centralized in `carla_config.py`, which defines static parameters used by the environment wrapper and rendering system. These configurations control visual output dimensions, semantic segmentation mappings, and display parameters.

```mermaid
graph TB
    subgraph "Configuration Constants"
        RESOLUTION["Resolution Settings<br/>server_height: 360<br/>server_width: 360<br/>render_height: 360<br/>render_width: 360"]
        SCALE["Scale Factor<br/>scale_factor: 0.375"]
        CLASSES["Segmentation Classes<br/>no_of_classes: 13<br/>class_grouping"]
        COLORS["Color Mappings<br/>colors_segment[13]"]
    end
    
    subgraph "Environment Components"
        ENV["CarlaEnvironmentWrapper"]
        RENDERER["Renderer"]
        SENSORS["Camera Sensors"]
    end
    
    subgraph "Utility Functions"
        SEG_UTILS["convert_segmented_to_rgb()"]
        DEPTH_UTILS["depthmap_to_rgb()"]
        IMAGE_UTILS["Image Processing"]
    end
    
    RESOLUTION --> ENV
    RESOLUTION --> RENDERER
    SCALE --> SENSORS
    CLASSES --> SEG_UTILS
    COLORS --> SEG_UTILS
    
    SEG_UTILS --> RENDERER
    DEPTH_UTILS --> RENDERER
    IMAGE_UTILS --> ENV
    
    ENV --> SENSORS
    SENSORS --> RENDERER
```

**Configuration Structure and Usage**

| Configuration Category | Parameters | Purpose |
|------------------------|------------|---------|
| **Rendering Dimensions** | `server_height`, `server_width`, `render_height`, `render_width` | Define camera sensor output and display dimensions |
| **Scaling** | `scale_factor: 0.375` | Controls depth map normalization and sensor scaling |
| **Semantic Classes** | `no_of_classes: 13`, `class_grouping` | Maps CARLA semantic segmentation classes to channels |
| **Color Mapping** | `colors_segment[13]` | RGB color values for each segmentation class visualization |

Sources: [Environment/carla_config.py:1-50]()

## Utility Function Categories

The utility library in `utils.py` provides comprehensive support functions organized into several functional categories. These utilities handle everything from image processing to process management and statistical analysis.

```mermaid
graph LR
    subgraph "Image Processing Utilities"
        SAVE_IMG["save_image()"]
        SEG_TO_RGB["convert_segmented_to_rgb()"]
        DEPTH_PROCESSING["depthmap_to_rgb()<br/>depthmap_to_grey()"]
        COALESCE["coalesce_depth_and_segmentation()"]
        PNG_SAVE["save_depthmap_as_16bit_png()"]
    end
    
    subgraph "Data Conversion Utilities"
        ENUM_CLASS["Enum Class<br/>RunPhase"]
        DICT_CLASS["DictToClass<br/>ClassToDict"]
        PARSE_UTILS["parse_bool()<br/>parse_int()"]
        CONVERT_ASCII["convert_to_ascii()"]
    end
    
    subgraph "Process Management"
        PORT_MGR["get_open_port()"]
        PROCESS_CHECK["is_process_alive()"]
        CMD_RUN["cmd_line_run()<br/>threaded_cmd_line_run()"]
        GPU_CONTROL["set_gpu()<br/>set_cpu()"]
    end
    
    subgraph "Statistical Analysis"
        SIGNAL["Signal Class"]
        RUNNING_STAT["RunningStat Class"]
        OBSERVATION_STACK["stack_observation()"]
        AXIS_SWITCH["switch_axes_order()"]
    end
    
    subgraph "File System Operations"
        JSON_OPS["read_json()<br/>write_json()"]
        PATH_OPS["break_file_path()<br/>create_dir()"]
        VALIDATION["path_is_valid_dir()"]
    end
```

Sources: [Environment/utils.py:1-520]()

## Image Processing Pipeline

The image processing utilities handle the conversion and visualization of CARLA sensor data, particularly for depth maps and semantic segmentation images.

**Segmentation Processing Flow**

```mermaid
flowchart TD
    RAW_SEG["Raw Segmentation Image<br/>Class IDs per pixel"]
    COLOR_MAP["colors_segment Array<br/>RGB values for 13 classes"]
    CLASS_GROUP["class_grouping Configuration<br/>Channel combinations"]
    
    CONVERT_FUNC["convert_segmented_to_rgb()"]
    COALESCE_FUNC["coalesce_depth_and_segmentation()"]
    
    RGB_OUTPUT["RGB Visualization<br/>Colored segmentation"]
    CHANNEL_OUTPUT["Multi-channel Output<br/>Depth per class"]
    
    RAW_SEG --> CONVERT_FUNC
    COLOR_MAP --> CONVERT_FUNC
    CONVERT_FUNC --> RGB_OUTPUT
    
    RAW_SEG --> COALESCE_FUNC
    CLASS_GROUP --> COALESCE_FUNC
    DEPTH_MAP["Depth Map"] --> COALESCE_FUNC
    COALESCE_FUNC --> CHANNEL_OUTPUT
```

**Depth Map Processing**

The depth processing utilities convert raw CARLA depth data into various visualization formats:

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `depthmap_to_rgb()` | Raw depth array | RGB color-coded image | Visual depth representation (blue=near, red=far) |
| `depthmap_to_grey()` | Raw depth array | Grayscale image | Grayscale depth visualization |
| `save_depthmap_as_16bit_png()` | Raw depth array | 16-bit PNG file | KITTI-format ground truth export |

Sources: [Environment/utils.py:85-208]()

## Process Management System

The utility library includes robust process management functions that support CARLA server lifecycle management and distributed training scenarios.

```mermaid
graph TB
    subgraph "Process Control"
        GET_PORT["get_open_port()<br/>Socket-based port allocation"]
        PROCESS_CHECK["is_process_alive(pid)<br/>OS-level process validation"]
        KILLED_LIST["killed_processes[]<br/>Global termination list"]
    end
    
    subgraph "Command Execution"
        CMD_RUN["cmd_line_run()<br/>Synchronous execution"]
        THREADED_CMD["threaded_cmd_line_run()<br/>Asynchronous execution"]
        TIMEOUT_MGR["timeout Context Manager<br/>Signal-based timeout"]
    end
    
    subgraph "GPU Management"
        SET_GPU["set_gpu(gpu_id)<br/>CUDA_VISIBLE_DEVICES"]
        SET_CPU["set_cpu()<br/>CPU-only mode"]
    end
    
    GET_PORT --> CMD_RUN
    CMD_RUN --> THREADED_CMD
    PROCESS_CHECK --> KILLED_LIST
    KILLED_LIST --> THREADED_CMD
    
    SET_GPU --> CMD_RUN
    SET_CPU --> CMD_RUN
    TIMEOUT_MGR --> CMD_RUN
```

**Port Management**

The `get_open_port()` function provides dynamic port allocation for CARLA server instances in distributed training:

- Creates temporary socket binding to find available ports
- Ensures no port conflicts between multiple CARLA instances
- Returns integer port number for server process spawning

**Process Lifecycle Control**

The process management utilities handle CARLA server processes:
- `is_process_alive(pid)` validates server process status using OS signals
- `threaded_cmd_line_run()` enables non-blocking server startup
- Global `killed_processes` list coordinates clean termination

Sources: [Environment/utils.py:210-318](), [Environment/utils.py:427-451]()

## Statistical Analysis Components

The utility library provides statistical analysis classes for monitoring training performance and managing observation data.

```mermaid
graph LR
    subgraph "Signal Class"
        SIGNAL_ADD["add_sample(sample)<br/>Accumulate values"]
        SIGNAL_STATS["get_mean(), get_max()<br/>get_min(), get_stdev()"]
        SIGNAL_RESET["reset()<br/>Clear accumulator"]
    end
    
    subgraph "RunningStat Class"
        RUNNING_PUSH["push(sample)<br/>Online statistics"]
        RUNNING_PROPS["mean, var, std<br/>Properties"]
        RUNNING_SHAPE["shape<br/>Multi-dimensional support"]
    end
    
    subgraph "Observation Processing"
        STACK_OBS["stack_observation()<br/>Frame stacking"]
        SWITCH_AXES["switch_axes_order()<br/>Channel format conversion"]
        LAZY_STACK["LazyStack Class<br/>Memory-efficient stacking"]
    end
    
    SIGNAL_ADD --> SIGNAL_STATS
    SIGNAL_STATS --> SIGNAL_RESET
    
    RUNNING_PUSH --> RUNNING_PROPS
    RUNNING_PROPS --> RUNNING_SHAPE
    
    STACK_OBS --> SWITCH_AXES
    SWITCH_AXES --> LAZY_STACK
```

**Signal Class Usage**

The `Signal` class accumulates scalar or array values for statistical analysis:
- Maintains running list of samples for episode metrics
- Provides statistical summaries (mean, max, min, standard deviation)
- Supports both scalar values and numpy arrays

**RunningStat Class**

The `RunningStat` class implements Welford's online algorithm for computing running statistics:
- Memory-efficient computation without storing all samples
- Supports multi-dimensional arrays with shape preservation
- Provides real-time mean and variance calculation

Sources: [Environment/utils.py:321-425](), [Environment/utils.py:453-520]()

## Configuration and Utility Integration

The configuration and utility systems work together to support the core environment functionality through well-defined interfaces and shared constants.

```mermaid
graph TB
    subgraph "carla_config.py"
        CONFIG_CONSTANTS["Configuration Constants<br/>Dimensions, Classes, Colors"]
    end
    
    subgraph "utils.py Function Categories"
        IMAGE_FUNCS["Image Processing<br/>convert_segmented_to_rgb<br/>depthmap_to_rgb"]
        PROCESS_FUNCS["Process Management<br/>get_open_port<br/>threaded_cmd_line_run"]
        STAT_FUNCS["Statistics<br/>Signal, RunningStat<br/>stack_observation"]
        DATA_FUNCS["Data Conversion<br/>Enum, DictToClass<br/>switch_axes_order"]
    end
    
    subgraph "Core Environment Usage"
        ENV_WRAPPER["CarlaEnvironmentWrapper<br/>Server management<br/>Observation processing"]
        RENDERER["Renderer<br/>Visual display<br/>Image formatting"]
        HUMAN_PLAY["human_play.py<br/>Manual control<br/>Real-time display"]
    end
    
    CONFIG_CONSTANTS --> IMAGE_FUNCS
    CONFIG_CONSTANTS --> RENDERER
    
    IMAGE_FUNCS --> ENV_WRAPPER
    IMAGE_FUNCS --> RENDERER
    
    PROCESS_FUNCS --> ENV_WRAPPER
    STAT_FUNCS --> ENV_WRAPPER
    DATA_FUNCS --> ENV_WRAPPER
    
    ENV_WRAPPER --> HUMAN_PLAY
    RENDERER --> HUMAN_PLAY
```

**Integration Patterns**

| Component | Uses Configuration | Uses Utilities | Purpose |
|-----------|-------------------|----------------|---------|
| **CarlaEnvironmentWrapper** | Resolution settings, scale factor | Process management, image processing, statistics | Core RL interface |
| **Renderer** | Color mappings, dimensions | Image conversion functions | Visual display system |
| **Camera Sensors** | Class groupings, scale factor | Depth processing, segmentation conversion | Sensor data pipeline |
| **human_play.py** | Display dimensions | Image utilities, observation stacking | Manual control interface |

Sources: [Environment/carla_config.py:1-50](), [Environment/utils.py:1-520]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/carla_config.py](Environment/carla_config.py)

</details>



This page documents the centralized configuration system for the CARLA RL environment, primarily implemented in `carla_config.py`. This system defines rendering resolutions, segmentation class mappings, and color schemes used throughout the environment wrapper and sensor processing pipeline.

For information about utility functions that process configuration data, see [Utility Functions](#5.2). For details on how sensors use these configurations, see [Sensor Configuration](#6.2).

## Resolution Settings

The configuration system defines standardized resolutions for both server-side rendering and client-side display:

| Setting | Value | Purpose |
|---------|--------|---------|
| `server_height` | 360 | CARLA server rendering height |
| `server_width` | 360 | CARLA server rendering width |  
| `render_height` | 360 | Client display rendering height |
| `render_width` | 360 | Client display rendering width |
| `scale_factor` | 0.375 | Image scaling ratio (96 * 8/3 = 256) |

These settings ensure consistent image dimensions across the sensor pipeline and rendering system.

**Sources:** [Environment/carla_config.py:3-11]()

## Segmentation Configuration

### Class Definitions

The system defines 13 segmentation classes based on CARLA's semantic segmentation specification:

```mermaid
graph TD
    subgraph "CARLA Segmentation Classes"
        NONE[0_None] 
        BUILDINGS[1_Buildings]
        FENCES[2_Fences]
        OTHER[3_Other]
        PEDESTRIANS[4_Pedestrians]
        POLES[5_Poles]
        ROADLINES[6_RoadLines]
        ROADS[7_Roads]
        SIDEWALKS[8_Sidewalks]
        VEGETATION[9_Vegetation]
        VEHICLES[10_Vehicles]
        WALLS[11_Walls]
        TRAFFICSIGNS[12_TrafficSigns]
    end
    
    subgraph "Configuration Variables"
        NO_CLASSES["no_of_classes = 13"]
        CLASS_GROUP["class_grouping"]
        COLOR_MAP["colors_segment"]
    end
    
    NO_CLASSES -.->|"defines count"| NONE
    CLASS_GROUP -.->|"groups classes"| PEDESTRIANS
    COLOR_MAP -.->|"assigns colors"| BUILDINGS
```

**Sources:** [Environment/carla_config.py:14-31]()

### Class Grouping System

The configuration implements a class grouping mechanism through `class_grouping`:

```python
class_grouping = [4, 5, 12, 6, 7, 8, 10, (0, 1, 2, 3, 9, 11)]
```

This groups semantically similar classes for simplified processing:
- Individual classes: Pedestrians (4), Poles (5), TrafficSigns (12), RoadLines (6), Roads (7), Sidewalks (8), Vehicles (10)
- Grouped category: Background objects (0, 1, 2, 3, 9, 11) - None, Buildings, Fences, Other, Vegetation, Walls

**Sources:** [Environment/carla_config.py:32]()

### Color Mapping

Each segmentation class has an assigned RGB color for visualization:

| Class ID | Class Name | RGB Color | Visual Representation |
|----------|------------|-----------|---------------------|
| 0 | None | [0, 0, 0] | Black |
| 1 | Buildings | [100, 100, 255] | Light Blue |
| 2 | Fences | [246, 0, 255] | Dark Pink |
| 3 | Other | [0, 255, 251] | Cyan |
| 4 | Pedestrians | [255, 0, 0] | Red |
| 5 | Poles | [255, 255, 255] | White |
| 6 | RoadLines | [255, 142, 255] | Pink |
| 7 | Roads | [119, 120, 118] | Gray |
| 8 | Sidewalks | [255, 153, 0] | Orange |
| 9 | Vegetation | [30, 0, 255] | Dark Blue |
| 10 | Vehicles | [0, 255, 34] | Light Green |
| 11 | Walls | [0, 149, 255] | Light Blue |
| 12 | TrafficSigns | [255, 251, 0] | Yellow |

The system includes an assertion to ensure color count matches class count: `assert(len(colors_segment)==no_of_classes)`.

**Sources:** [Environment/carla_config.py:34-49]()

## Configuration Integration

The following diagram shows how configuration values flow through the system:

```mermaid
graph LR
    subgraph "carla_config.py"
        SERVER_RES["server_height<br/>server_width"]
        RENDER_RES["render_height<br/>render_width"]
        SCALE["scale_factor"]
        SEG_CLASSES["no_of_classes<br/>class_grouping<br/>colors_segment"]
    end
    
    subgraph "CarlaEnvironmentWrapper"
        ENV_INIT["__init__()"]
        SENSOR_SETUP["_setup_sensors()"]
    end
    
    subgraph "CARLA Sensors"
        RGB_CAM["RGB Camera"]
        SEG_CAM["Segmentation Camera"]
        DEPTH_CAM["Depth Camera"]
    end
    
    subgraph "Renderer System"
        PYGAME_DISPLAY["pygame.display"]
        IMAGE_PROC["Image Processing"]
    end
    
    subgraph "Utils Processing"
        IMG_UTILS["Image Utilities"]
        DATA_CONVERT["Data Conversion"]
    end
    
    SERVER_RES -->|"camera resolution"| SENSOR_SETUP
    RENDER_RES -->|"display size"| PYGAME_DISPLAY
    SCALE -->|"scaling operations"| IMG_UTILS
    SEG_CLASSES -->|"class mapping"| SEG_CAM
    SEG_CLASSES -->|"color mapping"| IMAGE_PROC
    
    SENSOR_SETUP --> RGB_CAM
    SENSOR_SETUP --> SEG_CAM
    SENSOR_SETUP --> DEPTH_CAM
    
    RGB_CAM --> IMG_UTILS
    SEG_CAM --> DATA_CONVERT
    DEPTH_CAM --> IMG_UTILS
```

**Sources:** [Environment/carla_config.py:1-50]()

The configuration system serves as the single source of truth for:
- Camera sensor dimensions and scaling
- Segmentation class definitions and color schemes  
- Rendering pipeline parameters
- Image processing constants

This centralized approach ensures consistency across the environment wrapper, sensor systems, rendering components, and utility functions.

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/utils.py](Environment/utils.py)

</details>



This document covers the comprehensive utility library in [Environment/utils.py]() that provides essential support functions for image processing, process management, statistical analysis, and data conversion across the CARLA RL environment system. These utilities handle low-level operations required by the core environment classes and human interface components.

For configuration constants and color mappings, see [Configuration System](#5.1). For the main environment classes that use these utilities, see [Core Environment System](#3).

## Overview and Organization

The utility functions are organized into several functional categories that support different aspects of the CARLA RL environment:

```mermaid
graph TB
    subgraph "Image Processing Utilities"
        DEPTH_CONV["depthmap_to_rgb()<br/>depthmap_to_grey()"]
        SEG_CONV["convert_segmented_to_rgb()<br/>coalesce_depth_and_segmentation()"]
        IMG_SAVE["save_image()<br/>save_depthmap_as_16bit_png()"]
    end
    
    subgraph "Process Management"
        PROC_CHECK["is_process_alive()"]
        CMD_RUN["cmd_line_run()<br/>threaded_cmd_line_run()"]
        PORT_MGR["get_open_port()"]
    end
    
    subgraph "Statistical Analysis"
        SIGNAL_CLASS["Signal Class<br/>Accumulates & analyzes values"]
        RUNNING_STAT["RunningStat Class<br/>Running mean/std calculation"]
    end
    
    subgraph "Data Conversion"
        DICT_CONV["DictToClass<br/>ClassToDict()"]
        OBS_STACK["stack_observation()<br/>switch_axes_order()"]
        TYPE_CONV["parse_bool()<br/>parse_int()"]
    end
    
    subgraph "System Utilities"
        GPU_MGR["set_gpu()<br/>set_cpu()"]
        FILE_OPS["create_dir()<br/>read_json()<br/>write_json()"]
        PATH_OPS["break_file_path()<br/>path_is_valid_dir()"]
    end
    
    subgraph "Core Environment Classes"
        CEW["CarlaEnvironmentWrapper"]
        RENDERER["Renderer"]
    end
    
    %% Usage relationships
    CEW --> DEPTH_CONV
    CEW --> SEG_CONV
    CEW --> PROC_CHECK
    CEW --> CMD_RUN
    CEW --> PORT_MGR
    CEW --> GPU_MGR
    CEW --> OBS_STACK
    
    RENDERER --> IMG_SAVE
    RENDERER --> DICT_CONV
    
    CEW --> SIGNAL_CLASS
    CEW --> RUNNING_STAT
    
    CEW --> FILE_OPS
    CEW --> PATH_OPS
```

**Sources:** [Environment/utils.py:1-520]()

## Image Processing Functions

### Depth Map Conversion

The system provides multiple methods for converting CARLA depth sensor data into different visual representations:

| Function | Purpose | Output Format |
|----------|---------|---------------|
| `depthmap_to_grey()` | Converts depth to grayscale | 3-channel RGB with identical values |
| `depthmap_to_rgb()` | Converts depth to color-coded RGB | Blue (near) to red (far) gradient |
| `save_depthmap_as_16bit_png()` | Saves depth in KITTI format | 16-bit PNG with meter precision |

```mermaid
flowchart LR
    subgraph "Depth Processing Pipeline"
        RAW_DEPTH["Raw Depth Map<br/>Float32 Array"]
        NORMALIZED["Normalized Depth<br/>depth * scale_factor"]
        LOG_DEPTH["Log Depth<br/>1 + log(depth) / 5.70378"]
        
        subgraph "Output Formats"
            GREY_OUT["Grayscale RGB<br/>3-channel identical"]
            COLOR_OUT["Color RGB<br/>HSV to RGB conversion"]
            PNG_OUT["16-bit PNG<br/>KITTI format"]
        end
        
        RAW_DEPTH --> NORMALIZED
        NORMALIZED --> LOG_DEPTH
        LOG_DEPTH --> GREY_OUT
        LOG_DEPTH --> COLOR_OUT
        NORMALIZED --> PNG_OUT
    end
    
    subgraph "Helper Functions"
        HSV_CONV["h_to_rgb()<br/>hsv_to_rgb()"]
        HSV_CONV --> COLOR_OUT
    end
```

**Sources:** [Environment/utils.py:141-209]()

### Segmentation Processing

The segmentation utilities handle semantic image data from CARLA's segmentation cameras:

```mermaid
graph TB
    subgraph "Segmentation Pipeline"
        SEG_INPUT["Segmented Image<br/>Class indices per pixel"]
        DEPTH_INPUT["Depth Map<br/>Distance per pixel"]
        COLOR_MAP["Label Colors Array<br/>RGB values per class"]
        
        RGB_CONV["convert_segmented_to_rgb()"]
        DEPTH_SEG_COMBO["coalesce_depth_and_segmentation()"]
        
        SEG_INPUT --> RGB_CONV
        COLOR_MAP --> RGB_CONV
        RGB_CONV --> RGB_OUTPUT["RGB Segmentation<br/>Colored class visualization"]
        
        SEG_INPUT --> DEPTH_SEG_COMBO
        DEPTH_INPUT --> DEPTH_SEG_COMBO
        DEPTH_SEG_COMBO --> COMBINED_OUTPUT["Multi-channel Output<br/>Depth per class channel"]
    end
    
    subgraph "Class Combination Logic"
        CLASS_COMBO["classes_combo parameter<br/>Defines channel groupings"]
        CLASS_COMBO --> DEPTH_SEG_COMBO
    end
```

The `coalesce_depth_and_segmentation()` function creates multi-channel outputs where each channel contains normalized depth values for specific object classes, enabling class-specific depth analysis.

**Sources:** [Environment/utils.py:90-139]()

## Process Management

### Process Lifecycle Management

```mermaid
stateDiagram-v2
    [*] --> ProcessSpawn : threaded_cmd_line_run()
    ProcessSpawn --> ProcessRunning : cmd_line_run()
    ProcessRunning --> ProcessCheck : is_process_alive()
    ProcessCheck --> ProcessRunning : Still alive
    ProcessCheck --> ProcessTerminated : Process died
    ProcessRunning --> ProcessKilled : Kill signal
    ProcessKilled --> ProcessTerminated
    ProcessTerminated --> [*]
    
    note right of ProcessSpawn
        Creates thread for command execution
        Uses Popen for subprocess management
    end note
    
    note right of ProcessCheck
        Uses os.kill(pid, 0) to test existence
        No actual signal sent
    end note
```

The process management system supports the CARLA server lifecycle through threaded command execution and process monitoring.

**Sources:** [Environment/utils.py:210-318]()

### Network Port Allocation

The `get_open_port()` function provides dynamic port allocation for CARLA server instances:

```mermaid
sequenceDiagram
    participant ENV as "Environment"
    participant PORT_UTIL as "get_open_port()"
    participant SOCKET as "Socket"
    participant CARLA as "CARLA Server"
    
    ENV->>PORT_UTIL: Request available port
    PORT_UTIL->>SOCKET: Create socket
    PORT_UTIL->>SOCKET: Bind to ("", 0)
    SOCKET-->>PORT_UTIL: Returns assigned port
    PORT_UTIL->>SOCKET: Close socket
    PORT_UTIL-->>ENV: Available port number
    ENV->>CARLA: Launch with port
```

**Sources:** [Environment/utils.py:427-434]()

## Statistical Analysis Classes

### Signal Class for Metrics Accumulation

The `Signal` class provides statistical analysis for training metrics:

```mermaid
classDiagram
    class Signal {
        +string name
        +int sample_count
        +list values
        +reset()
        +add_sample(sample)
        +get_mean() float
        +get_max() float  
        +get_min() float
        +get_stdev() float
        -_get_values() array
    }
    
    class SignalUsage {
        <<interface>>
        +track_rewards()
        +track_episode_length()
        +track_collision_rate()
    }
    
    Signal --> SignalUsage : "Used for tracking"
    
    note for Signal "Handles both single values\nand numpy arrays"
    note for SignalUsage "Common use cases in\nRL training monitoring"
```

**Sources:** [Environment/utils.py:321-366]()

### RunningStat Class for Online Statistics

The `RunningStat` class implements Welford's online algorithm for computing running statistics:

```mermaid
graph LR
    subgraph "RunningStat Implementation"
        SAMPLE_INPUT["New Sample"]
        OLD_MEAN["Previous Mean"]
        OLD_STD["Previous Std"]
        
        MEAN_UPDATE["mean = old_mean + (sample - old_mean) / n"]
        STD_UPDATE["std = std + (sample - old_mean) * (sample - new_mean)"]
        
        NEW_MEAN["Updated Mean"]
        NEW_STD["Updated Std"]
        
        SAMPLE_INPUT --> MEAN_UPDATE
        OLD_MEAN --> MEAN_UPDATE
        MEAN_UPDATE --> NEW_MEAN
        
        OLD_STD --> STD_UPDATE
        SAMPLE_INPUT --> STD_UPDATE
        NEW_MEAN --> STD_UPDATE
        STD_UPDATE --> NEW_STD
    end
    
    subgraph "Properties"
        PROPS["n: sample count<br/>mean: current mean<br/>var: variance<br/>std: standard deviation"]
        NEW_MEAN --> PROPS
        NEW_STD --> PROPS
    end
```

**Sources:** [Environment/utils.py:382-425]()

## Data Conversion Utilities

### Observation Processing

The observation processing utilities handle data format conversions required by different RL frameworks:

```mermaid
graph TB
    subgraph "Observation Stack Management"
        CURR_STACK["Current Stack"]
        NEW_OBS["New Observation"]
        STACK_SIZE["Stack Size Parameter"]
        
        STACK_FUNC["stack_observation()"]
        AXES_FUNC["switch_axes_order()"]
        
        CURR_STACK --> STACK_FUNC
        NEW_OBS --> STACK_FUNC
        STACK_SIZE --> STACK_FUNC
        
        STACK_FUNC --> UPDATED_STACK["Updated Stack"]
        UPDATED_STACK --> AXES_FUNC
        AXES_FUNC --> FINAL_OBS["Final Observation<br/>Correct axis order"]
    end
    
    subgraph "Axis Order Conversion"
        CHANNELS_FIRST["channels_first<br/>(C, H, W)"]
        CHANNELS_LAST["channels_last<br/>(H, W, C)"]
        
        CHANNELS_FIRST <--> CHANNELS_LAST
    end
    
    AXES_FUNC --> CHANNELS_FIRST
    AXES_FUNC --> CHANNELS_LAST
```

**Sources:** [Environment/utils.py:453-520]()

### Dictionary-Object Conversion

```mermaid
classDiagram
    class DictToClass {
        +__init__(data)
        +_wrap(value)
    }
    
    class ClassToDict {
        <<function>>
        +ClassToDict(x) dict
    }
    
    class ConfigData {
        <<example>>
        +resolution_x int
        +resolution_y int  
        +camera_types list
    }
    
    dict --> DictToClass : "Converts to"
    DictToClass --> ConfigData : "Creates instance"
    ConfigData --> ClassToDict : "Converts back"
    ClassToDict --> dict : "Returns dict"
    
    note for DictToClass "Recursively wraps nested\ndictionaries and lists"
    note for ClassToDict "Filters out private attributes\nstarting with __"
```

**Sources:** [Environment/utils.py:281-298]()

## System Configuration Utilities

### GPU and Device Management

The GPU management functions control CUDA device visibility for distributed training:

| Function | Purpose | Environment Variables |
|----------|---------|----------------------|
| `set_gpu(gpu_id)` | Sets specific GPU visible | `CUDA_VISIBLE_DEVICES`, `NVIDIA_VISIBLE_DEVICES` |
| `set_cpu()` | Forces CPU-only mode | Sets GPU variables to empty string |

```mermaid
flowchart TD
    subgraph "GPU Management Flow"
        GPU_REQUEST["set_gpu(gpu_id)"]
        CPU_REQUEST["set_cpu()"]
        
        ENV_VARS["Environment Variables<br/>CUDA_VISIBLE_DEVICES<br/>NVIDIA_VISIBLE_DEVICES"]
        
        GPU_REQUEST --> ENV_VARS
        CPU_REQUEST --> ENV_VARS
        
        ENV_VARS --> CUDA_RUNTIME["CUDA Runtime"]
        CUDA_RUNTIME --> DEVICE_SELECTION["Device Selection"]
        
        DEVICE_SELECTION --> GPU_DEVICE["GPU Device"]
        DEVICE_SELECTION --> CPU_DEVICE["CPU Device"]
    end
```

**Sources:** [Environment/utils.py:271-278]()

### File System Operations

The file system utilities provide safe file and directory operations:

```mermaid
graph LR
    subgraph "File Operations"
        JSON_READ["read_json()"]
        JSON_WRITE["write_json()"]
        DIR_CREATE["create_dir()"]
        PATH_CHECK["path_is_valid_dir()"]
        PATH_PARSE["break_file_path()"]
    end
    
    subgraph "Path Components"
        FULL_PATH["Full File Path"]
        DIR_PART["Directory"]
        BASE_NAME["Base Name"]
        EXTENSION["Extension"]
        
        PATH_PARSE --> DIR_PART
        PATH_PARSE --> BASE_NAME
        PATH_PARSE --> EXTENSION
        FULL_PATH --> PATH_PARSE
    end
    
    subgraph "Safety Checks"
        EXISTS_CHECK["os.path.exists()"]
        ISDIR_CHECK["os.path.isdir()"]
        
        DIR_CREATE --> EXISTS_CHECK
        PATH_CHECK --> ISDIR_CHECK
    end
```

**Sources:** [Environment/utils.py:218-246]()

## Enumeration System

### Base Enum Class

The custom `Enum` base class provides introspection capabilities for enumerated values:

```mermaid
classDiagram
    class Enum {
        +keys() list~string~
        +vals() dict
        +get(string) value
        +verify(string) tuple
        +to_string(enum) string
    }
    
    class RunPhase {
        +HEATUP string
        +TRAIN string  
        +TEST string
    }
    
    Enum <|-- RunPhase
    
    class EnumUsage {
        <<interface>>
        +phase_management()
        +training_control()
        +configuration_validation()
    }
    
    RunPhase --> EnumUsage : "Used for"
    
    note for Enum "Provides reflection methods\nfor enumerated constants"
    note for RunPhase "Defines training phases\nfor RL pipeline"
```

**Sources:** [Environment/utils.py:32-64]()

## Threading and Timeout Utilities

### Command Execution Threading

The threading utilities enable non-blocking command execution for CARLA server management:

```mermaid
sequenceDiagram
    participant MAIN as "Main Thread"
    participant THREAD_UTIL as "threaded_cmd_line_run()"
    participant WORKER as "Worker Thread"
    participant PROCESS as "Subprocess"
    
    MAIN->>THREAD_UTIL: threaded_cmd_line_run(cmd)
    THREAD_UTIL->>WORKER: Create daemon thread
    WORKER->>PROCESS: Popen(cmd)
    WORKER-->>THREAD_UTIL: result reference
    THREAD_UTIL-->>MAIN: result reference
    
    loop Process Monitoring
        WORKER->>PROCESS: p.poll()
        PROCESS-->>WORKER: status
        alt Process killed
            WORKER->>PROCESS: p.kill()
        end
    end
    
    WORKER-->>MAIN: Final result
```

### Timeout Context Manager

The `timeout` class provides a context manager for time-limited operations:

```mermaid
stateDiagram-v2
    [*] --> TimeoutSet : __enter__()
    TimeoutSet --> OperationRunning : Execute code block
    OperationRunning --> TimeoutCleared : __exit__() - Success
    OperationRunning --> TimeoutRaised : SIGALRM signal
    TimeoutRaised --> TimeoutError : Raise TimeoutError
    TimeoutCleared --> [*]
    TimeoutError --> [*]
    
    note right of TimeoutSet
        signal.alarm(seconds) set
        SIGALRM handler registered
    end note
    
    note right of TimeoutCleared
        signal.alarm(0) clears timeout
    end note
```

**Sources:** [Environment/utils.py:300-451]()

---

# Page: CARLA Integration

# CARLA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/carla_environment_wrapper.py](Environment/carla_environment_wrapper.py)
- [logs/CarlaLogs.txt](logs/CarlaLogs.txt)

</details>



This page documents how the system interfaces with the CARLA autonomous driving simulator, covering server process management, client-server communication, sensor configuration, and episode lifecycle. The integration is primarily handled by the `CarlaEnvironmentWrapper` class which manages CARLA server processes and provides a bridge between the simulator and reinforcement learning algorithms.

For information about the core environment interface and action/observation spaces, see [Core Environment System](#3). For configuration settings and utilities supporting CARLA integration, see [Configuration and Utilities](#5).

## Server Process Management

The system manages CARLA server processes through a sophisticated lifecycle that handles spawning, connecting, and terminating server instances. Each environment instance requires its own CARLA server running on a unique port.

### Server Spawning Process

```mermaid
flowchart TD
    Start["`CarlaEnvironmentWrapper.__init__()`"] --> GetPort["`get_open_port()`"]
    GetPort --> SetupCall["`setup_client_and_server()`"]
    SetupCall --> OpenServer["`_open_server()`"]
    OpenServer --> BuildCmd["Build CarlaUE4.sh command"]
    BuildCmd --> SetEnv["Set environment variables"]
    SetEnv --> Subprocess["subprocess.Popen()"]
    Subprocess --> ServerRunning["CARLA Server Process"]
    ServerRunning --> CreateClient["`CarlaClient(host, port)`"]
    CreateClient --> Connect["`game.connect()`"]
    Connect --> LoadSettings["`game.load_settings()`"]
    LoadSettings --> Ready["Server Ready"]
    
    Ready --> CheckConnection{"Connection Lost?"}
    CheckConnection -->|Yes| Reconnect["`close_client_and_server()`"]
    Reconnect --> SetupCall
    CheckConnection -->|No| Continue["Continue Operation"]
```

The server management system uses several key components:

- **Port Management**: The `get_open_port()` function allocates unique ports for each server instance to prevent conflicts
- **Process Spawning**: Server processes are spawned using `subprocess.Popen()` with specific command-line arguments
- **Environment Variables**: Supports offscreen rendering through `SDL_VIDEODRIVER=offscreen` for headless operation

**Sources**: [Environment/carla_environment_wrapper.py:206-223](), [Environment/carla_environment_wrapper.py:179-195](), [Environment/carla_environment_wrapper.py:52]()

### Server Termination and Cleanup

The system implements a multi-stage termination process to ensure clean shutdown of CARLA server processes:

| Termination Stage | Method | Signal | Retry Count |
|------------------|--------|--------|-------------|
| Graceful | `server.terminate()` | SIGTERM | 5 attempts |
| Forced | `server.kill()` | SIGKILL | 5 attempts |
| OS Level | `os.kill(pid, SIGTERM)` | SIGTERM | 5 attempts |
| Final | `os.kill(pid, SIGKILL)` | SIGKILL | Final attempt |

```mermaid
flowchart TD
    CloseRequest["Close Server Request"] --> KillCheck{"kill_when_connection_lost?"}
    KillCheck -->|True| ForceKill["`os.killpg(os.getpgid(pid), SIGKILL)`"]
    KillCheck -->|False| GracefulTerm["`server.terminate()`"]
    
    GracefulTerm --> Wait1["Wait 10 seconds"]
    Wait1 --> Check1{"Process alive?"}
    Check1 -->|No| Success["Cleanup Complete"]
    Check1 -->|Yes| Attempt2["`server.kill()`"]
    
    Attempt2 --> Wait2["Wait 10 seconds"] 
    Wait2 --> Check2{"Process alive?"}
    Check2 -->|No| Success
    Check2 -->|Yes| Attempt3["`os.kill(pid, SIGTERM)`"]
    
    Attempt3 --> Wait3["Wait 10 seconds"]
    Wait3 --> Check3{"Process alive?"}
    Check3 -->|No| Success
    Check3 -->|Yes| FinalKill["`os.kill(pid, SIGKILL)`"]
    
    FinalKill --> Success
    ForceKill --> Success
```

**Sources**: [Environment/carla_environment_wrapper.py:225-242](), [Environment/carla_environment_wrapper.py:197-204]()

## Client-Server Communication

The system establishes and maintains TCP connections between the Python client and CARLA server processes. Communication handling includes connection retry logic and error recovery mechanisms.

### Connection Establishment

The `CarlaClient` class manages the TCP connection to the server. Connection parameters are configured during initialization:

- **Host**: Defaults to `'localhost'` for local server instances
- **Port**: Dynamically allocated unique port for each server
- **Timeout**: Set to 99999999 seconds to handle long server startup times
- **Connection Attempts**: Up to 100 retry attempts during initial connection

```mermaid
sequenceDiagram
    participant ENV as CarlaEnvironmentWrapper
    participant CLIENT as CarlaClient
    participant SERVER as CARLA Server Process
    participant TCP as TCP Socket
    
    ENV->>SERVER: subprocess.Popen(CarlaUE4.sh)
    Note over SERVER: Server startup (~30 seconds)
    ENV->>CLIENT: CarlaClient(host, port, timeout=99999999)
    CLIENT->>TCP: Create TCP socket
    
    loop Connection Attempts (up to 100)
        CLIENT->>TCP: connect(host, port)
        TCP-->>SERVER: TCP SYN
        alt Server Ready
            SERVER-->>TCP: TCP SYN-ACK
            TCP-->>CLIENT: Connection established
        else Server Not Ready
            TCP-->>CLIENT: Connection refused
            Note over CLIENT: Retry after delay
        end
    end
    
    ENV->>CLIENT: game.load_settings(settings)
    CLIENT->>SERVER: Send CarlaSettings
    SERVER-->>CLIENT: Scene information
    ENV->>CLIENT: game.start_episode(position_index)
    CLIENT->>SERVER: Episode start request
    SERVER-->>CLIENT: Episode ready confirmation
```

**Sources**: [Environment/carla_environment_wrapper.py:186-188](), [Environment/carla_environment_wrapper.py:53](), [Environment/carla_environment_wrapper.py:58]()

### Error Recovery and Reconnection

The system implements automatic reconnection logic when TCP connections are lost during operation:

```python
# Connection loss detection in _update_state()
try:
    measurements, sensor_data = self.game.read_data()
except:
    if self.kill_when_connection_lost: 
        raise
    print("Connection to server lost while reading state. Reconnecting...")
    self.close_client_and_server()
    self.setup_client_and_server(reconnect_client_only=False)
    self.done = True
```

**Sources**: [Environment/carla_environment_wrapper.py:258-267](), [Environment/carla_environment_wrapper.py:361-370](), [Environment/carla_environment_wrapper.py:49]()

## Sensor Configuration and Data Pipeline

The system configures multiple camera sensors to capture different types of visual data from the CARLA simulation. Sensor configuration is managed through the `CarlaSettings` object and individual `Camera` instances.

### Camera Sensor Types

The system supports three primary sensor types, each with specific post-processing configurations:

| Sensor Type | Camera Name | Post-Processing | Purpose |
|-------------|-------------|----------------|---------|
| RGB Camera | `CameraRGB` | `SceneFinal` | Standard visual input |
| Depth Camera | `CameraDepth` | `Depth` | Distance information |
| Segmentation Camera | `CameraSegment` | `SemanticSegmentation` | Semantic labels |

### Sensor Setup Process

```mermaid
flowchart TD
    InitSensors["Initialize Sensor Configuration"] --> CheckRGB{"rgb_camera enabled?"}
    CheckRGB -->|Yes| CreateRGB["`create_camera('CameraRGB', 'SceneFinal')`"]
    CheckRGB -->|No| CheckDepth{"depth_camera enabled?"}
    CreateRGB --> AddRGB["`settings.add_sensor(camera)`"]
    AddRGB --> CheckDepth
    
    CheckDepth -->|Yes| CreateDepth["`create_camera('CameraDepth', 'Depth')`"]
    CheckDepth -->|No| CheckSeg{"segment_camera enabled?"}
    CreateDepth --> AddDepth["`settings.add_sensor(camera)`"]
    AddDepth --> CheckSeg
    
    CheckSeg -->|Yes| CreateSeg["`create_camera('CameraSegment', 'SemanticSegmentation')`"]
    CheckSeg -->|No| Complete["Sensor Configuration Complete"]
    CreateSeg --> AddSeg["`settings.add_sensor(camera)`"]
    AddSeg --> Complete
```

Camera settings are standardized across all sensor types:

```python
self.camera_settings = dict(
    ImageSizeX=carla_config.server_width,    # 1152px default
    ImageSizeY=carla_config.server_height,   # 360px default  
    FOV=90.0,                                # Field of view
    PositionX=2.0,                           # Forward offset
    PositionY=0.0,                           # Lateral offset
    PositionZ=1.40,                          # Vertical offset
    RotationPitch=0.0,                       # Camera pitch
    RotationRoll=0.0,                        # Camera roll
    RotationYaw=0.0                          # Camera yaw
)
```

**Sources**: [Environment/carla_environment_wrapper.py:106-109](), [Environment/carla_environment_wrapper.py:169-176](), [Environment/carla_environment_wrapper.py:61-71]()

### Data Processing Pipeline

Sensor data flows through a processing pipeline that formats and organizes the information for consumption by RL algorithms:

```mermaid
flowchart LR
    subgraph "CARLA Server"
        RGBSensor["RGB Camera Sensor"] --> RGBData["RGB Image Data"]
        DepthSensor["Depth Camera Sensor"] --> DepthData["Depth Map Data"]
        SegSensor["Segmentation Camera Sensor"] --> SegData["Segmentation Data"]
    end
    
    subgraph "Client Processing"
        RGBData --> RGBObs["`observation['rgb_image']`"]
        DepthData --> DepthObs["`observation['depth_map']`"]
        SegData --> SegObs["`observation['segmented_image']`"]
        SegData --> ColorSeg["`convert_segmented_to_rgb()`"]
        ColorSeg --> ColorObs["`observation['colored_segmented_image']`"]
    end
    
    subgraph "Optional Processing"
        SegObs --> Coalesce["`coalesce_depth_and_segmentation()`"]
        DepthObs --> Coalesce
        Coalesce --> CoalObs["`observation['coalesced_data']`"]
    end
    
    RGBObs --> ObsDict["Final Observation Dictionary"]
    DepthObs --> ObsDict
    SegObs --> ObsDict
    ColorObs --> ObsDict
    CoalObs --> ObsDict
```

**Sources**: [Environment/carla_environment_wrapper.py:317-329](), [Environment/carla_environment_wrapper.py:324-326](), [Environment/carla_environment_wrapper.py:328-329]()

## Episode Management

The system manages CARLA simulation episodes through a structured lifecycle that handles initialization, execution, and cleanup of individual training episodes.

### Episode Lifecycle

```mermaid
stateDiagram-v2
    [*] --> NotSetup: Environment Created
    NotSetup --> Connecting: setup_client_and_server()
    Connecting --> ServerReady: Server Connected
    ServerReady --> LoadingScene: game.load_settings()
    LoadingScene --> SceneLoaded: Settings Applied
    SceneLoaded --> StartingEpisode: game.start_episode()
    StartingEpisode --> Speedup: Episode Started
    Speedup --> Ready: Initial speedup steps
    Ready --> Running: is_game_ready_for_input = True
    Running --> Running: step() calls
    Running --> EpisodeEnd: Collision or timeout
    EpisodeEnd --> Restarting: _restart_environment_episode()
    Restarting --> StartingEpisode: New episode
    Running --> Terminated: Environment closed
    Terminated --> [*]: close_client_and_server()
```

### Episode Initialization Process

Episode initialization involves several coordinated steps between the client and server:

1. **Scene Loading**: The server loads the specified map (default: Town02)
2. **Settings Application**: Camera sensors and simulation parameters are configured  
3. **Start Position Selection**: Available vehicle spawn positions are cycled through
4. **Vehicle Spawning**: Player vehicle and NPC entities are placed in the world
5. **Speedup Phase**: Initial acceleration to establish proper vehicle dynamics

```python
def _restart_environment_episode(self, force_environment_reset=True):
    # Position cycling for variety
    self.iterator_start_positions += 1
    if self.iterator_start_positions >= self.num_pos:
        self.iterator_start_positions = 0
    
    # Start episode at selected position
    self.game.start_episode(self.iterator_start_positions)
    
    # Initial speedup for proper dynamics
    for i in range(self.num_speedup_steps):  # Default: 30 steps
        observation, reward, done, _ = self.step([1.0, 0])  # Full throttle, no steer
```

**Sources**: [Environment/carla_environment_wrapper.py:381-414](), [Environment/carla_environment_wrapper.py:392-394](), [Environment/carla_environment_wrapper.py:409-410]()

### State Update and Episode Termination

The system continuously monitors simulation state and determines episode termination conditions:

```mermaid
flowchart TD
    ReadData["`game.read_data()`"] --> ProcessMeasurements["Process Player Measurements"]
    ProcessMeasurements --> CheckCollision{"Collision Detected?"}
    CheckCollision -->|Yes| SetDone["self.done = True"]
    CheckCollision -->|No| CheckTimeout{"Episode Timeout?"}
    CheckTimeout -->|Yes| SetDone
    CheckTimeout -->|No| CheckEarly{"Early Termination?"}
    CheckEarly -->|Yes| SetDone  
    CheckEarly -->|No| UpdateReward["Calculate Reward"]
    
    UpdateReward --> UpdateObs["Update Observations"]
    UpdateObs --> Continue["Continue Episode"]
    SetDone --> EpisodeComplete["Episode Complete"]
    
    subgraph "Collision Detection"
        VehicleCollision["`collision_vehicles != 0`"]
        PedestrianCollision["`collision_pedestrians != 0`"] 
        OtherCollision["`collision_other != 0`"]
        StuckDetection["Vehicle stuck detection"]
    end
```

Episode termination is triggered by:
- Vehicle collisions with other vehicles, pedestrians, or static objects
- Episode timeout (default: 1,000,000 time units)
- Early termination conditions (if enabled)
- Vehicle stuck detection (no movement for 15+ steps)

**Sources**: [Environment/carla_environment_wrapper.py:255-339](), [Environment/carla_environment_wrapper.py:273-275](), [Environment/carla_environment_wrapper.py:282-287](), [Environment/carla_environment_wrapper.py:335-338]()

---

# Page: Server Management

# Server Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/carla_environment_wrapper.py](Environment/carla_environment_wrapper.py)
- [logs/CarlaLogs.txt](logs/CarlaLogs.txt)

</details>



The Server Management system handles the lifecycle of CARLA server processes, including spawning, configuration, connection management, and termination. This system ensures reliable communication between the RL environment wrapper and CARLA simulation instances through process control and TCP connection management.

For information about the client-side connection and sensor data handling, see [Sensor Configuration](#6.2). For details about episode lifecycle management, see [Episode Management](#6.3).

## Server Process Lifecycle

The CARLA server process lifecycle is managed through several key phases: process spawning, connection establishment, runtime monitoring, and graceful termination.

```mermaid
graph TD
    Start["Environment Initialization"] --> PortAlloc["get_open_port()"]
    PortAlloc --> ServerSpawn["_open_server()"]
    ServerSpawn --> ServerProc["CARLA Server Process"]
    ServerProc --> ClientConn["CarlaClient.connect()"]
    ClientConn --> Ready["Server Ready"]
    
    Ready --> Runtime["Runtime Operations"]
    Runtime --> Episodes["Episode Management"]
    
    Episodes --> Restart["Episode Restart"]
    Restart --> Ready
    
    Runtime --> Shutdown["Environment Shutdown"]
    Shutdown --> CloseServer["_close_server()"]
    CloseServer --> ProcessTerm["Process Termination"]
    ProcessTerm --> End["Cleanup Complete"]
    
    subgraph "Process Management"
        ServerProc
        ProcessTerm
    end
    
    subgraph "Connection Management"
        ClientConn
        Ready
    end
```

The server lifecycle begins with port allocation using the `get_open_port()` utility function, followed by process spawning through `_open_server()`. The system then establishes a client connection and maintains it throughout the episode runtime.

**Sources:** [Environment/carla_environment_wrapper.py:179-195](), [Environment/carla_environment_wrapper.py:206-223](), [Environment/carla_environment_wrapper.py:225-241]()

## Process Spawning and Configuration

The `_open_server()` method creates CARLA server processes with specific command-line arguments and environmental configurations:

```mermaid
graph LR
    OpenServer["_open_server()"] --> EnvCheck["Environment Setup"]
    EnvCheck --> CmdBuild["Command Construction"]
    CmdBuild --> ProcSpawn["subprocess.Popen()"]
    
    subgraph "Command Arguments"
        CarlaUE4["CarlaUE4.sh"]
        MapArg["Map Path"]
        Benchmark["-benchmark"]
        Server["-carla-server"]
        FPS["-fps=10"]
        Port["-world-port={port}"]
        Window["-windowed -ResX={w} -ResY={h}"]
        NoHUD["-carla-no-hud"]
    end
    
    subgraph "Environment Variables"
        Offscreen["SDL_VIDEODRIVER=offscreen"]
        CudaDev["SDL_HINT_CUDA_DEVICE=0"]
    end
```

The server process is configured with the following components:

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `CarlaUE4.sh` | Executable path | Main CARLA server binary |
| `-benchmark` | Flag | Performance optimization mode |
| `-carla-server` | Flag | Enable server networking |
| `-fps=10` | Frame rate | Simulation tick rate |
| `-world-port={port}` | Dynamic port | TCP communication port |
| `-windowed -ResX={w} -ResY={h}` | Resolution | Window dimensions |
| `-carla-no-hud` | Flag | Disable UI elements |

**Sources:** [Environment/carla_environment_wrapper.py:206-223](), [Environment/carla_config.py:server_width](), [Environment/carla_config.py:server_height]()

## Port Allocation and Network Configuration

The system uses dynamic port allocation to avoid conflicts when running multiple CARLA instances:

```mermaid
graph TD
    Init["CarlaEnvironmentWrapper.__init__()"] --> GetPort["get_open_port()"]
    GetPort --> StorePort["self.port = port"]
    StorePort --> SetHost["self.host = 'localhost'"]
    
    subgraph "Connection Configuration"
        StorePort
        SetHost
        SetLevel["self.level = 'town2'"]
        SetMap["self.map = CarlaLevel().get()"]
    end
    
    subgraph "Client Connection"
        CreateClient["CarlaClient(host, port)"]
        ConnectAttempts["connect(connection_attempts=100)"]
    end
    
    StorePort --> CreateClient
    CreateClient --> ConnectAttempts
```

The port allocation strategy ensures that each environment instance receives a unique port for TCP communication. The system defaults to `localhost` as the host and uses Town02 as the default map level.

**Sources:** [Environment/carla_environment_wrapper.py:52-55](), [Environment/carla_environment_wrapper.py:186-187]()

## Connection Management and Retry Logic

The client-server connection establishment includes robust retry mechanisms to handle server startup delays:

```mermaid
stateDiagram-v2
    [*] --> ServerStartup
    ServerStartup --> ClientCreate : _open_server()
    ClientCreate --> ConnectionAttempt : CarlaClient.connect()
    
    ConnectionAttempt --> Connected : Success
    ConnectionAttempt --> RetryWait : TCP Failure
    RetryWait --> ConnectionAttempt : Retry (up to 100x)
    RetryWait --> ConnectionFailed : Max retries exceeded
    
    Connected --> SettingsLoad : game.load_settings()
    SettingsLoad --> Ready : [*]
    
    Ready --> Reconnect : Connection Lost
    Reconnect --> ClientCreate : reconnect_client_only=False
    
    ConnectionFailed --> [*]
```

The connection management system handles various failure scenarios including server startup delays and network connectivity issues. The `connect()` method uses up to 100 connection attempts with a long timeout to accommodate the server initialization process.

**Sources:** [Environment/carla_environment_wrapper.py:186-188](), [Environment/carla_environment_wrapper.py:262-270](), [Environment/carla_environment_wrapper.py:366-370]()

## Process Termination Strategies

The server termination process uses a progressive escalation strategy to ensure reliable cleanup:

```mermaid
graph TD
    CloseServer["_close_server()"] --> KillCheck{"kill_when_connection_lost?"}
    KillCheck -->|true| ForceKill["os.killpg(SIGKILL)"]
    KillCheck -->|false| GracefulShut["Graceful Shutdown"]
    
    GracefulShut --> AttemptLoop["Termination Loop"]
    AttemptLoop --> ProcessCheck{"is_process_alive()?"}
    ProcessCheck -->|alive| AttemptType{"Attempt Count"}
    ProcessCheck -->|dead| Success["Cleanup Complete"]
    
    AttemptType -->|0-4| Terminate["server.terminate()"]
    AttemptType -->|5-9| Kill["server.kill()"]
    AttemptType -->|10-14| SigTerm["os.kill(SIGTERM)"]
    AttemptType -->|15+| SigKill["os.kill(SIGKILL)"]
    
    Terminate --> Wait["time.sleep(10)"]
    Kill --> Wait
    SigTerm --> Wait
    SigKill --> Wait
    Wait --> AttemptLoop
    
    ForceKill --> Success
```

The termination strategy provides multiple approaches based on the severity of the shutdown requirement:

1. **Immediate termination** - Uses process group kill when `kill_when_connection_lost` is enabled
2. **Graceful shutdown** - Progressive escalation through different signal types
3. **Retry logic** - 10-second intervals between termination attempts

**Sources:** [Environment/carla_environment_wrapper.py:225-241](), [Environment/carla_environment_wrapper.py:49](), [Environment/carla_environment_wrapper.py:183]()

## Offscreen Rendering and Environment Variables

The system supports headless operation through SDL environment variable configuration:

```mermaid
graph LR
    RunOffscreen{"run_offscreen?"}
    RunOffscreen -->|true| SetEnv["Set SDL Environment"]
    RunOffscreen -->|false| DefaultEnv["Default Environment"]
    
    SetEnv --> SDLVideo["SDL_VIDEODRIVER=offscreen"]
    SetEnv --> CUDAHint["SDL_HINT_CUDA_DEVICE=0"]
    
    subgraph "Process Environment"
        SDLVideo
        CUDAHint
        OSEnv["Original os.environ"]
    end
    
    SDLVideo --> ProcSpawn["subprocess.Popen(env=my_env)"]
    CUDAHint --> ProcSpawn
    DefaultEnv --> ProcSpawn
```

When `run_offscreen` is enabled, the system configures SDL to use offscreen rendering, which is essential for headless training environments and GPU-accelerated rendering without display requirements.

**Sources:** [Environment/carla_environment_wrapper.py:48](), [Environment/carla_environment_wrapper.py:212-214]()

## Error Handling and Recovery

The server management system implements comprehensive error handling for connection failures and process management issues:

```mermaid
graph TD
    Operation["Server Operation"] --> Error{"Error Occurred?"}
    Error -->|No| Continue["Continue Operation"]
    Error -->|Yes| ErrorType{"Error Type"}
    
    ErrorType --> TCPError["TCP Connection Error"]
    ErrorType --> ProcessError["Process Management Error"]
    
    TCPError --> KillCheck{"kill_when_connection_lost?"}
    KillCheck -->|true| Raise["Raise Exception"]
    KillCheck -->|false| Reconnect["Automatic Reconnection"]
    
    Reconnect --> CloseAll["close_client_and_server()"]
    CloseAll --> SetupNew["setup_client_and_server()"]
    SetupNew --> SetDone["self.done = True"]
    
    ProcessError --> ProcessRecovery["Process Recovery Logic"]
    ProcessRecovery --> Continue
```

The error handling system provides different recovery strategies based on the error type and system configuration. TCP connection errors can trigger automatic reconnection, while process errors may require more extensive recovery procedures.

**Sources:** [Environment/carla_environment_wrapper.py:262-267](), [Environment/carla_environment_wrapper.py:366-370](), [Environment/carla_environment_wrapper.py:49]()

## Log File Management

Server operations are logged to dedicated files for debugging and monitoring purposes:

| Log Component | File Path | Content |
|---------------|-----------|---------|
| Server output | `logs/CarlaLogs.txt` | CARLA server stdout/stderr |
| System logging | Configurable | Environment wrapper logs |

The log files capture server initialization, runtime events, and error conditions. The CARLA server log provides detailed information about rendering, physics, and networking operations.

**Sources:** [Environment/carla_environment_wrapper.py:45](), [Environment/carla_environment_wrapper.py:215-222](), [logs/CarlaLogs.txt:1-100]()

---

# Page: Sensor Configuration

# Sensor Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/carla_config.py](Environment/carla_config.py)
- [logs/CarlaLogs.txt](logs/CarlaLogs.txt)

</details>



This document explains the camera sensor setup in the CARLA reinforcement learning environment, including sensor types, resolution settings, and semantic segmentation configuration. The sensor system provides multi-modal visual observations for RL agents through RGB, depth, and segmentation cameras.

For information about how sensor data flows into the observation space, see [Actions and Observations](#3.3). For details on the rendering and visualization system that displays sensor outputs, see [Rendering and Visualization](#4.2).

## Camera Sensor Types

The CARLA environment configures three camera sensors that capture different types of visual information:

```mermaid
graph TB
    subgraph "CARLA Sensor System"
        RGB[CameraRGB<br/>"SceneFinal"]
        DEPTH[CameraDepth<br/>"Depth"] 
        SEGMENT[CameraSegment<br/>"SemanticSegmentation"]
    end
    
    subgraph "Post-Processing Pipeline"
        RGB_PP["RGB Image Processing"]
        DEPTH_PP["Depth Map Processing"]
        SEGMENT_PP["Segmentation Processing<br/>Class Mapping & Coloring"]
    end
    
    subgraph "Observation Output"
        RGB_OBS["rgb_image"]
        DEPTH_OBS["depth_map"] 
        SEGMENT_OBS["segmented_image"]
    end
    
    RGB --> RGB_PP --> RGB_OBS
    DEPTH --> DEPTH_PP --> DEPTH_OBS
    SEGMENT --> SEGMENT_PP --> SEGMENT_OBS
```

### RGB Camera
The RGB camera captures standard color images using the `SceneFinal` post-processing mode. This provides realistic visual input similar to what a human driver would see.

### Depth Camera  
The depth camera generates depth maps using the `Depth` post-processing mode, providing distance information for each pixel in the scene.

### Segmentation Camera
The segmentation camera produces semantic segmentation masks using the `SemanticSegmentation` post-processing mode, classifying each pixel according to predefined object categories.

Sources: [logs/CarlaLogs.txt:586-609](), [logs/CarlaLogs.txt:615-617]()

## Resolution and Scaling Configuration

The sensor resolution settings are centrally configured in the `carla_config.py` file:

| Setting | Value | Purpose |
|---------|-------|---------|
| `server_height` | 360 | CARLA server rendering height |
| `server_width` | 360 | CARLA server rendering width |
| `render_height` | 360 | Display rendering height |  
| `render_width` | 360 | Display rendering width |
| `scale_factor` | 0.375 | Scaling factor for image processing |

```mermaid
flowchart LR
    CONFIG["carla_config.py<br/>Resolution Settings"]
    CARLA_SERVER["CARLA Server<br/>1152x360 Images"]
    SCALING["Scale Factor<br/>0.375"]
    OUTPUT["Final Output<br/>360x360"]
    
    CONFIG --> CARLA_SERVER
    CARLA_SERVER --> SCALING
    SCALING --> OUTPUT
```

The actual camera images are captured at 1152x360 resolution, as shown in the CARLA logs, but are processed using the configured scale factor for final output.

Sources: [Environment/carla_config.py:1-12](), [logs/CarlaLogs.txt:591]()

## Segmentation Configuration

The semantic segmentation system uses 13 predefined classes based on the CARLA segmentation specification:

```mermaid
graph TD
    subgraph "Segmentation Classes"
        C0["0: None<br/>[0,0,0]"]
        C1["1: Buildings<br/>[100,100,255]"]
        C2["2: Fences<br/>[246,0,255]"]
        C3["3: Other<br/>[0,255,251]"]
        C4["4: Pedestrians<br/>[255,0,0]"]
        C5["5: Poles<br/>[255,255,255]"]
        C6["6: RoadLines<br/>[255,142,255]"]
        C7["7: Roads<br/>[119,120,118]"]
        C8["8: Sidewalks<br/>[255,153,0]"]
        C9["9: Vegetation<br/>[30,0,255]"]
        C10["10: Vehicles<br/>[0,255,34]"]
        C11["11: Walls<br/>[0,149,255]"]
        C12["12: TrafficSigns<br/>[255,251,0]"]
    end
    
    subgraph "Class Grouping"
        GROUP["class_grouping = [4, 5, 12, 6, 7, 8, 10, (0,1,2,3,9,11)]"]
    end
    
    C0 --> GROUP
    C1 --> GROUP
    C2 --> GROUP
    C3 --> GROUP
    C4 --> GROUP
    C5 --> GROUP
    C6 --> GROUP
    C7 --> GROUP
    C8 --> GROUP
    C9 --> GROUP
    C10 --> GROUP
    C11 --> GROUP
    C12 --> GROUP
```

### Color Mapping
Each segmentation class has an assigned RGB color defined in the `colors_segment` array. These colors are used for visualization and debugging purposes.

### Class Grouping
The `class_grouping` configuration allows certain classes to be treated as groups for processing. Important classes like Pedestrians (4), Poles (5), TrafficSigns (12), RoadLines (6), Roads (7), Sidewalks (8), and Vehicles (10) are individually listed, while others are grouped together.

Sources: [Environment/carla_config.py:14-49]()

## Sensor Parameters and Positioning

All camera sensors share identical positioning and configuration parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Position | (X=200.0, Y=0.0, Z=140.0) | Camera mounting position |
| Rotation | (P=0.0, Y=0.0, R=0.0) | Camera orientation |
| Image Size | 1152x360 | Capture resolution |
| FOV | 90.0 degrees | Field of view |

```mermaid
graph LR
    subgraph "Camera Configuration"
        POS["Position<br/>(200, 0, 140)"]
        ROT["Rotation<br/>(0, 0, 0)"]  
        SIZE["Image Size<br/>1152x360"]
        FOV_VAL["FOV<br/>90°"]
    end
    
    subgraph "All Camera Types"
        RGB_CAM["RGB Camera<br/>SceneFinal"]
        DEPTH_CAM["Depth Camera<br/>Depth"]
        SEG_CAM["Segmentation Camera<br/>SemanticSegmentation"]
    end
    
    POS --> RGB_CAM
    POS --> DEPTH_CAM
    POS --> SEG_CAM
    
    ROT --> RGB_CAM
    ROT --> DEPTH_CAM
    ROT --> SEG_CAM
    
    SIZE --> RGB_CAM
    SIZE --> DEPTH_CAM
    SIZE --> SEG_CAM
    
    FOV_VAL --> RGB_CAM
    FOV_VAL --> DEPTH_CAM
    FOV_VAL --> SEG_CAM
```

The cameras are positioned at a fixed location relative to the vehicle, providing a consistent viewpoint for the RL agent.

Sources: [logs/CarlaLogs.txt:587-609](), [logs/CarlaLogs.txt:710-732]()

## Sensor Creation and Management

The CARLA system creates and manages camera sensors dynamically during episode initialization:

```mermaid
sequenceDiagram
    participant Client as "RL Environment"
    participant Server as "CARLA Server"
    participant Cameras as "Camera Sensors"
    
    Client->>Server: "New Episode Request"
    Server->>Server: "Load Episode Settings"
    Server->>Cameras: "Create RGB Camera with ID"
    Server->>Cameras: "Create Segmentation Camera with ID"
    Server->>Cameras: "Create Depth Camera with ID"
    Cameras->>Server: "Cameras Ready"
    Server->>Client: "Send Sensor Descriptions"
    Server->>Client: "Ready to Play"
```

Each camera is assigned a unique ID during creation, which is used for data retrieval and management throughout the episode lifecycle.

Sources: [logs/CarlaLogs.txt:584-617](), [logs/CarlaLogs.txt:612-613]()

---

# Page: Episode Management

# Episode Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/carla_environment_wrapper.py](Environment/carla_environment_wrapper.py)
- [logs/CarlaLogs.txt](logs/CarlaLogs.txt)

</details>



This document describes the episode lifecycle management system in the CARLA RL environment wrapper, covering how episodes are initialized, restarted, and terminated. This includes client connection handling, vehicle spawning, starting position management, and episode state transitions.

For information about server process management, see [Server Management](#6.1). For details about sensor setup during episodes, see [Sensor Configuration](#6.2).

## Episode Lifecycle Overview

The episode management system coordinates the complete lifecycle of training episodes in CARLA, from initial client connection through episode termination. Each episode represents a single training run where the RL agent controls a vehicle in the CARLA simulation environment.

```mermaid
stateDiagram-v2
    [*] --> "ClientSetup"
    "ClientSetup" --> "ServerSpawn": setup_client_and_server()
    "ServerSpawn" --> "SceneLoading"
    "SceneLoading" --> "EpisodeStart": game.start_episode()
    "EpisodeStart" --> "SpeedupPhase": num_speedup_steps
    "SpeedupPhase" --> "ActiveEpisode"
    "ActiveEpisode" --> "EpisodeEnd": collision || timeout
    "EpisodeEnd" --> "EpisodeRestart": _restart_environment_episode()
    "EpisodeRestart" --> "EpisodeStart"
    "EpisodeEnd" --> "ClientDisconnect": close_client_and_server()
    "ClientDisconnect" --> [*]
```

**Episode Lifecycle Diagram**

Sources: [Environment/carla_environment_wrapper.py:179-414]()

## Client Connection and Setup

The episode management system begins with establishing a connection between the Python client and the CARLA server process. The `setup_client_and_server()` method handles both initial connection and reconnection scenarios.

| Component | Responsibility | Key Parameters |
|-----------|---------------|----------------|
| `CarlaClient` | TCP connection to server | `host`, `port`, timeout=99999999 |
| Connection attempts | Retry mechanism | 100 connection attempts |
| Scene loading | Load CARLA settings | `CarlaSettings` object |
| Start positions | Available spawn points | `scene.player_start_spots` |

```mermaid
flowchart TD
    A["setup_client_and_server()"] --> B{"reconnect_client_only?"}
    B -->|false| C["_open_server()"]
    B -->|true| D["CarlaClient(host, port)"]
    C --> D
    D --> E["game.connect(attempts=100)"]
    E --> F["game.load_settings(settings)"]
    F --> G["get player_start_spots"]
    G --> H["is_game_setup = True"]
    
    E -->|timeout| I["Connection Failed"]
    I --> E
```

**Client Connection Flow**

The system implements robust connection handling with extended timeouts and retry mechanisms to accommodate the time required for CARLA server initialization.

Sources: [Environment/carla_environment_wrapper.py:179-195]()

## Episode Initialization and Restart

The `_restart_environment_episode()` method manages both new episode starts and episode restarts. This method coordinates vehicle spawning, starting position selection, and the initial speedup phase.

### Episode Restart Process

```mermaid
sequenceDiagram
    participant RL as "RL Agent"
    participant CEW as "CarlaEnvironmentWrapper"
    participant CG as "CARLA Game"
    participant CS as "CARLA Server"
    
    RL->>CEW: reset() / step() when done
    CEW->>CEW: _restart_environment_episode()
    
    alt Game not setup
        CEW->>CG: setup_client_and_server()
        CG->>CS: Connect and load settings
    end
    
    CEW->>CEW: Select next starting position
    CEW->>CG: game.start_episode(position_index)
    CG-->>CS: Episode start command
    CS-->>CG: Episode initialized
    
    loop num_speedup_steps times
        CEW->>CEW: step([1.0, 0])
    end
    
    CEW->>CEW: is_game_ready_for_input = True
    CEW->>RL: return observation
```

**Episode Restart Sequence**

The restart process includes several key phases:

1. **Setup Check**: Verify client and server connection
2. **Position Selection**: Cycle through available starting positions
3. **Episode Start**: Initialize new episode in CARLA
4. **Speedup Phase**: Execute initial forward movement
5. **Ready State**: Enable normal agent control

Sources: [Environment/carla_environment_wrapper.py:381-414]()

## Starting Position Management

The system manages vehicle starting positions to ensure variety across training episodes. Starting positions are cycled sequentially to provide diverse initial conditions.

```mermaid
flowchart LR
    A["scene.player_start_spots"] --> B["num_pos = len(positions)"]
    B --> C["iterator_start_positions"]
    C --> D{"position >= num_pos?"}
    D -->|yes| E["reset to 0"]
    D -->|no| F["use current position"]
    E --> G["game.start_episode(position)"]
    F --> G
    G --> H["increment iterator"]
    H --> C
```

**Starting Position Cycling**

The position management ensures:
- Sequential cycling through all available spawn points
- Automatic wraparound when reaching the last position
- Consistent starting position selection across episodes

Sources: [Environment/carla_environment_wrapper.py:190-194, 392-400]()

## Episode Termination Conditions

Episodes terminate based on several conditions monitored during the `_update_state()` method. The termination logic evaluates both collision detection and time limits.

### Termination Conditions

| Condition | Detection Method | Action |
|-----------|------------------|---------|
| Vehicle Collision | `collision_vehicles != 0` | Set `done = True` |
| Pedestrian Collision | `collision_pedestrians != 0` | Set `done = True` |
| Environment Collision | `collision_other != 0` | Set `done = True` |
| Time Limit | `game_timestamp >= episode_max_time` | Set `done = True` |
| Vehicle Stuck | Speed < 0.75 with throttle > 0 | Collision flag after threshold |
| Early Termination | Off-road/wrong-lane conditions | Optional early stop |

### Enhanced Collision Detection

The system implements enhanced collision detection beyond CARLA's built-in mechanisms:

```mermaid
flowchart TD
    A["Vehicle State Update"] --> B{"CARLA collision detected?"}
    B -->|yes| C["Set collision = True"]
    B -->|no| D{"Throttle > 0 && Speed < 0.75?"}
    D -->|yes| E["Increment unmoved_steps"]
    D -->|no| F["Decay unmoved_steps"]
    E --> G{"unmoved_steps > threshold?"}
    G -->|yes| H["Set collision = True"]
    G -->|no| I["Continue episode"]
    F --> I
    C --> J["done = True"]
    H --> J
```

**Enhanced Collision Detection Logic**

This addresses CARLA's limitation where low-speed collisions (< 5 km/h) may not be detected by the simulator's built-in collision system.

Sources: [Environment/carla_environment_wrapper.py:273-287, 335-338]()

## State Management During Episodes

The episode management system continuously monitors and updates the simulation state through the `_update_state()` method, which handles sensor data collection, reward calculation, and termination condition evaluation.

### State Update Components

```mermaid
flowchart TD
    A["_update_state()"] --> B["Read sensor data"]
    B --> C["Extract measurements"]
    C --> D["Update vehicle position"]
    D --> E["Check collision conditions"]
    E --> F["Calculate reward"]
    F --> G{"Early termination enabled?"}
    G -->|yes| H["Check early stop conditions"]
    G -->|no| I["Build observation dict"]
    H --> I
    I --> J{"Episode done?"}
    J -->|yes| K["Set done flag"]
    J -->|no| L["Continue episode"]
```

**State Update Flow**

The state update process integrates:
- **Sensor Data**: RGB, depth, and segmentation camera feeds
- **Vehicle Measurements**: Position, speed, acceleration
- **Collision Detection**: Enhanced collision checking
- **Reward Calculation**: Multi-factor reward function
- **Termination Logic**: Time and condition-based episode ending

### Connection Recovery

The system includes automatic connection recovery during state updates and control sending:

```python
# Connection recovery pattern used in multiple methods
try:
    measurements, sensor_data = self.game.read_data()
except:
    if self.kill_when_connection_lost: 
        raise
    print("Connection lost. Reconnecting...")
    self.close_client_and_server()
    self.setup_client_and_server(reconnect_client_only=False)
    self.done = True
```

This pattern ensures robust operation even when network connectivity issues occur between the client and server.

Sources: [Environment/carla_environment_wrapper.py:255-338, 360-371]()

## Episode Reset and Speedup Phase

Each episode begins with a speedup phase designed to give the vehicle initial momentum. This phase executes a configurable number of forward actions before normal agent control begins.

### Speedup Configuration

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `num_speedup_steps` | 30 | Initial forward movement steps |
| Speedup action | `[1.0, 0]` | Full throttle, no steering |
| `is_game_ready_for_input` | False → True | Control transition flag |

The speedup phase prevents episodes from starting with a stationary vehicle, ensuring consistent initial conditions and avoiding immediate termination due to the stuck vehicle detection system.

Sources: [Environment/carla_environment_wrapper.py:46, 406-412]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Notes_on_RL_for_CARLA.txt](Notes_on_RL_for_CARLA.txt)
- [README.md](README.md)

</details>



This page covers advanced usage patterns for the CARLA Reinforcement Learning environment, including distributed training configurations and research applications. For basic environment usage, see [Basic Usage Examples](#2.2). For core environment functionality, see [Core Environment System](#3).

## Distributed Training Architecture

The CARLA RL environment supports large-scale distributed training as demonstrated in the original CARLA research paper. The system is designed to handle multiple CARLA server instances across multiple GPUs for parallel experience collection.

### A3C Multi-Instance Configuration

The distributed training setup follows the A3C (Asynchronous Advantage Actor-Critic) algorithm with specific hardware and hyperparameter configurations optimized for CARLA environments.

**Training Infrastructure Configuration**

```mermaid
graph TB
    subgraph "Distributed A3C Training"
        A3C_MASTER["A3C Master Process<br/>Parameter Server"]
        
        subgraph "GPU_0" 
            ACTOR_0["Actor 0<br/>CarlaEnvironmentWrapper"]
            ACTOR_1["Actor 1<br/>CarlaEnvironmentWrapper"]
            ACTOR_2["Actor 2<br/>CarlaEnvironmentWrapper"]
        end
        
        subgraph "GPU_1"
            ACTOR_3["Actor 3<br/>CarlaEnvironmentWrapper"]
            ACTOR_4["Actor 4<br/>CarlaEnvironmentWrapper"]
            ACTOR_5["Actor 5<br/>CarlaEnvironmentWrapper"]
        end
        
        subgraph "GPU_2"
            ACTOR_6["Actor 6<br/>CarlaEnvironmentWrapper"]
            ACTOR_7["Actor 7<br/>CarlaEnvironmentWrapper"]
            ACTOR_8["Actor 8<br/>CarlaEnvironmentWrapper"]
        end
        
        subgraph "GPU_3"
            ACTOR_9["Actor 9<br/>CarlaEnvironmentWrapper"]
            ACTOR_10["Actor 10<br/>CarlaEnvironmentWrapper"]
            ACTOR_11["Actor 11<br/>CarlaEnvironmentWrapper"]
        end
    end
    
    subgraph "CARLA Server Processes"
        SERVER_0["CARLA Server 0<br/>Port 2000"]
        SERVER_1["CARLA Server 1<br/>Port 2001"]
        SERVER_2["CARLA Server 2<br/>Port 2002"]
        SERVER_N["CARLA Server N<br/>Port 200N"]
    end
    
    A3C_MASTER --> ACTOR_0
    A3C_MASTER --> ACTOR_3
    A3C_MASTER --> ACTOR_6
    A3C_MASTER --> ACTOR_9
    
    ACTOR_0 --> SERVER_0
    ACTOR_1 --> SERVER_1
    ACTOR_2 --> SERVER_2
    ACTOR_11 --> SERVER_N
```

**Performance Specifications**

| Parameter | Value | Description |
|-----------|-------|-------------|
| Total Actors | 12 | Parallel environment instances |
| GPU Distribution | 4 GPUs, 3 instances each | Hardware allocation |
| Training Steps | 10 million | Total environment interactions |
| Training Duration | 12 days | Wall-clock time |
| Frame Rate | 10 FPS | Per environment instance |
| Initial Learning Rate | 7e-4 | Decayed to zero over training |
| Rollout Length | 20 | Batch size for experience collection |
| Entropy Regularization | 0.01 | Exploration regularization term |

Sources: [Notes_on_RL_for_CARLA.txt:7-21]()

### Port Management and Resource Allocation

The distributed setup requires careful management of CARLA server ports and GPU memory allocation. Each `CarlaEnvironmentWrapper` instance spawns its own CARLA server process with a unique port.

```mermaid
flowchart TD
    subgraph "Resource Management"
        PORT_MGR["get_open_port()<br/>utils.py"]
        GPU_ALLOC["GPU Memory<br/>Allocation"]
        PROC_MGR["Process Manager<br/>CarlaEnvironmentWrapper"]
    end
    
    subgraph "Environment Instances"
        ENV_0["CarlaEnvironmentWrapper<br/>Port 2000, GPU 0"]
        ENV_1["CarlaEnvironmentWrapper<br/>Port 2001, GPU 0"]
        ENV_2["CarlaEnvironmentWrapper<br/>Port 2002, GPU 0"]
        ENV_N["CarlaEnvironmentWrapper<br/>Port 200N, GPU N"]
    end
    
    subgraph "CARLA Server Processes"
        CARLA_0["CarlaUE4.sh<br/>-carla-rpc-port=2000"]
        CARLA_1["CarlaUE4.sh<br/>-carla-rpc-port=2001"]
        CARLA_2["CarlaUE4.sh<br/>-carla-rpc-port=2002"]
        CARLA_N["CarlaUE4.sh<br/>-carla-rpc-port=200N"]
    end
    
    PORT_MGR --> ENV_0
    PORT_MGR --> ENV_1
    PORT_MGR --> ENV_2
    PORT_MGR --> ENV_N
    
    ENV_0 --> CARLA_0
    ENV_1 --> CARLA_1
    ENV_2 --> CARLA_2
    ENV_N --> CARLA_N
    
    GPU_ALLOC --> ENV_0
    GPU_ALLOC --> ENV_1
    PROC_MGR --> CARLA_0
    PROC_MGR --> CARLA_1
```

Sources: [Environment/carla_environment_wrapper.py](), [Environment/utils.py]()

## Research Applications

### Multi-Modal Input Processing

The CARLA RL environment supports multiple sensor modalities for advanced research applications. The system processes different camera types and measurement vectors simultaneously.

**Input Processing Architecture**

```mermaid
graph LR
    subgraph "Raw Sensor Data"
        RGB_CAM["RGB Camera<br/>SceneFinal"]
        DEPTH_CAM["Depth Camera<br/>Depth"] 
        SEG_CAM["Segmentation Camera<br/>SemanticSegmentation"]
        MEASUREMENTS["Vehicle Measurements<br/>speed, position, damage"]
    end
    
    subgraph "Processing Modules"
        CNN_MODULE["Convolutional Module<br/>84x84 input"]
        FC_MODULE["Fully-Connected Module<br/>measurement vectors"]
        IMG_PROC["Image Processing<br/>utils.py functions"]
    end
    
    subgraph "Feature Integration"
        CONCAT["Feature Concatenation"]
        JOINT_PROC["Joint Processing<br/>Combined features"]
    end
    
    RGB_CAM --> IMG_PROC
    DEPTH_CAM --> IMG_PROC
    SEG_CAM --> IMG_PROC
    
    IMG_PROC --> CNN_MODULE
    MEASUREMENTS --> FC_MODULE
    
    CNN_MODULE --> CONCAT
    FC_MODULE --> CONCAT
    
    CONCAT --> JOINT_PROC
```

**Camera Configuration Options**

The environment supports flexible camera configurations through the constructor parameters:

| Camera Type | Configuration Key | Output Key | Purpose |
|-------------|------------------|------------|---------|
| RGB | `'SceneFinal'` | `'rgb_image'` | Standard visual input |
| Depth | `'Depth'` | `'depth_map'` | Distance information |
| Segmentation | `'SemanticSegmentation'` | `'segmented_image'` | Object classification |

Sources: [README.md:151-155](), [Environment/carla_config.py]()

### Advanced Reward Function Design

The research-grade reward function combines multiple behavioral objectives with specific weightings for autonomous driving tasks.

```mermaid
flowchart TD
    subgraph "Reward Components"
        DISTANCE["Distance Traveled<br/>towards goal (d) km"]
        SPEED["Current Speed<br/>(v) km/h"]
        COLLISION["Collision Damage<br/>(c) accumulated"]
        SIDEWALK["Sidewalk Intersection<br/>(s) 0.0-1.0"]
        OPPOSITE["Opposite Lane<br/>(o) 0.0-1.0"]
    end
    
    subgraph "Reward Calculation"
        WEIGHTED_SUM["Weighted Sum<br/>R = w1*d + w2*v - w3*c - w4*s - w5*o"]
        NORMALIZATION["Reward Normalization<br/>Scaling & Clipping"]
    end
    
    subgraph "Behavioral Objectives"
        PROGRESS["Progress Reward<br/>Goal-directed movement"]
        EFFICIENCY["Efficiency Reward<br/>Maintain appropriate speed"]
        SAFETY["Safety Penalty<br/>Avoid collisions & violations"]
    end
    
    DISTANCE --> WEIGHTED_SUM
    SPEED --> WEIGHTED_SUM
    COLLISION --> WEIGHTED_SUM
    SIDEWALK --> WEIGHTED_SUM
    OPPOSITE --> WEIGHTED_SUM
    
    WEIGHTED_SUM --> NORMALIZATION
    
    DISTANCE --> PROGRESS
    SPEED --> EFFICIENCY
    COLLISION --> SAFETY
    SIDEWALK --> SAFETY
    OPPOSITE --> SAFETY
```

**Measurement Vector Components**

The measurement vector includes contextual information that supplements visual input:

- Current vehicle speed
- Distance to goal destination
- Accumulated collision damage
- High-level command from topological planner (one-hot encoded)

Sources: [Notes_on_RL_for_CARLA.txt:15-24]()

### Episode Management for Research

Advanced research applications require sophisticated episode management with configurable termination conditions and data collection capabilities.

```mermaid
stateDiagram-v2
    [*] --> ServerSpawn
    ServerSpawn --> ClientConnect
    ClientConnect --> LevelLoad
    LevelLoad --> VehicleSpawn
    VehicleSpawn --> EpisodeActive
    
    EpisodeActive --> CollisionCheck
    CollisionCheck --> EpisodeActive : No collision
    CollisionCheck --> EpisodeTermination : Collision detected
    
    EpisodeActive --> TimeLimit
    TimeLimit --> EpisodeActive : Within limit
    TimeLimit --> EpisodeTermination : Time exceeded
    
    EpisodeActive --> GoalCheck
    GoalCheck --> EpisodeActive : Goal not reached
    GoalCheck --> EpisodeTermination : Goal reached
    
    EpisodeTermination --> DataCollection
    DataCollection --> LevelRestart
    LevelRestart --> VehicleSpawn
    
    EpisodeTermination --> ServerTerminate
    ServerTerminate --> [*]
```

**Research-Specific Features**

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Screenshot Saving | `save_screens=True` parameter | Data collection for analysis |
| Configurable Rendering | `is_render_enabled` parameter | Performance vs. visualization trade-off |
| Multi-camera Support | `cameras` list parameter | Multi-modal research |
| Action Space Customization | `self.actions` dictionary | Behavioral experiment design |

Sources: [README.md:130-136](), [Environment/carla_environment_wrapper.py]()

---

# Page: Distributed Training Setup

# Distributed Training Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Notes_on_RL_for_CARLA.txt](Notes_on_RL_for_CARLA.txt)

</details>



This document covers the distributed training configuration used for reinforcement learning with the CARLA environment wrapper. It details the A3C (Asynchronous Advantage Actor-Critic) distributed setup that enables training across multiple CARLA server instances and GPU resources for improved sample efficiency and training speed.

For basic environment usage, see [Basic Usage Examples](#2.2). For core environment architecture, see [CarlaEnvironmentWrapper](#3.1).

## A3C Distributed Architecture

The distributed training system uses the A3C algorithm with 12 parallel actors running across multiple CARLA server instances. Each actor runs in its own `CarlaEnvironmentWrapper` instance, enabling parallel experience collection from independent simulation environments.

**A3C Training Architecture**
```mermaid
graph TB
    subgraph "A3C_Controller" ["A3C Controller Process"]
        GLOBAL_NET["GlobalNetwork<br/>Parameter Server"]
        ACTOR_POOL["12 Actor Processes<br/>Async Training"]
    end
    
    subgraph "GPU_Cluster" ["Multi-GPU Cluster"]
        GPU1["GPU1<br/>3 CARLA Instances<br/>Ports 2000-2002"]
        GPU2["GPU2<br/>3 CARLA Instances<br/>Ports 2003-2005"] 
        GPU3["GPU3<br/>3 CARLA Instances<br/>Ports 2006-2008"]
        GPU4["GPU4<br/>3 CARLA Instances<br/>Ports 2009-2011"]
    end
    
    subgraph "Environment_Layer" ["Environment Instances"]
        ENV1["CarlaEnvironmentWrapper<br/>Instance 1"]
        ENV2["CarlaEnvironmentWrapper<br/>Instance 2"]  
        ENV3["CarlaEnvironmentWrapper<br/>Instance N"]
        CARLA_PROC1["CarlaUE4 Process<br/>Port 2000"]
        CARLA_PROC2["CarlaUE4 Process<br/>Port 2001"]
        CARLA_PROCN["CarlaUE4 Process<br/>Port N"]
    end
    
    ACTOR_POOL -->|"gradient updates"| GLOBAL_NET
    GLOBAL_NET -->|"parameter sync"| ACTOR_POOL
    
    GPU1 --> ENV1
    GPU2 --> ENV2
    GPU3 --> ENV3
    
    ENV1 --> CARLA_PROC1
    ENV2 --> CARLA_PROC2
    ENV3 --> CARLA_PROCN
```

Sources: [Notes_on_RL_for_CARLA.txt:7-9]()

## Hardware Configuration

The distributed setup allocates CARLA server instances across 4 GPUs with 3 instances per GPU, totaling 12 parallel environments. Each GPU manages its assigned CARLA processes through the environment wrapper's process management system.

| Component | Configuration | Details |
|-----------|---------------|---------|
| Total Actors | 12 | Parallel A3C actors |
| GPU Count | 4 | NVIDIA GPUs |
| Instances per GPU | 3 | CARLA server processes |
| Port Range | 2000-2011 | Allocated via `get_open_port()` |
| Total Training Steps | 10 million | Target training duration |
| Training Duration | 12 days | Wall-clock time |

**GPU Resource Allocation**
```mermaid
graph LR
    subgraph "Resource_Management" ["Resource Management"]
        PORT_MANAGER["get_open_port()<br/>utils.py"]
        PROC_MANAGER["Process Management<br/>CarlaEnvironmentWrapper"]
        CONFIG_SYS["carla_config.py<br/>Resolution Settings"]
    end
    
    subgraph "GPU_0" ["GPU 0"]
        CARLA_0["CARLA:2000<br/>84x84 RGB+Depth+Seg"]
        CARLA_1["CARLA:2001<br/>84x84 RGB+Depth+Seg"]
        CARLA_2["CARLA:2002<br/>84x84 RGB+Depth+Seg"]
    end
    
    subgraph "GPU_1" ["GPU 1"]
        CARLA_3["CARLA:2003<br/>84x84 RGB+Depth+Seg"]
        CARLA_4["CARLA:2004<br/>84x84 RGB+Depth+Seg"]
        CARLA_5["CARLA:2005<br/>84x84 RGB+Depth+Seg"]
    end
    
    subgraph "GPU_N" ["GPU 2-3"]
        CARLA_N["CARLA:2006-2011<br/>Similar Configuration"]
    end
    
    PORT_MANAGER --> CARLA_0
    PORT_MANAGER --> CARLA_3
    PORT_MANAGER --> CARLA_N
    
    PROC_MANAGER --> GPU_0
    PROC_MANAGER --> GPU_1
    PROC_MANAGER --> GPU_N
    
    CONFIG_SYS --> CARLA_0
    CONFIG_SYS --> CARLA_3
    CONFIG_SYS --> CARLA_N
```

Sources: [Notes_on_RL_for_CARLA.txt:8-9]()

## Training Parameters

The A3C distributed training uses specific hyperparameters optimized for the CARLA environment. The `CarlaEnvironmentWrapper` provides the standardized interface for collecting experiences across all parallel instances.

### Core Training Parameters

| Parameter | Value | Purpose |
|-----------|--------|---------|
| Algorithm | A3C | Asynchronous advantage actor-critic |
| Learning Rate | 7e-4 → 0 | Decayed linearly over training |
| Batch Size (Rollouts) | 20 | Experience collection per actor |
| Entropy Regularization | 0.01 | Exploration encouragement |
| Target FPS | 10 | Simulation speed per instance |
| Input Resolution | 84×84 | Processed by 3-layer CNN |

### Input Processing Architecture

The distributed setup processes multi-modal inputs through the `CarlaEnvironmentWrapper` observation space:

```mermaid
graph TB
    subgraph "Input_Sources" ["Multi-Modal Input Sources"]
        RGB_CAM["rgb_image<br/>84x84x3<br/>SceneFinal"]
        DEPTH_CAM["depth_map<br/>84x84x1<br/>Depth Camera"]
        SEG_CAM["segmented_image<br/>84x84x3<br/>Segmentation"]
        MEASUREMENTS["measurements<br/>speed, distance, damage<br/>high-level command"]
    end
    
    subgraph "Processing_Modules" ["Neural Network Modules"]
        CNN_MODULE["Convolutional Module<br/>3-layer CNN (Mnih)"]
        FC_MODULE["Fully-Connected Module<br/>Measurement Processing"]
        CONCAT_LAYER["Concatenation Layer<br/>Joint Processing"]
    end
    
    subgraph "A3C_Network" ["A3C Network Components"]
        ACTOR_HEAD["Actor Head<br/>9 Discrete Actions"]
        CRITIC_HEAD["Critic Head<br/>Value Estimation"]
        SHARED_REPR["Shared Representation<br/>Feature Extraction"]
    end
    
    RGB_CAM --> CNN_MODULE
    DEPTH_CAM --> CNN_MODULE
    SEG_CAM --> CNN_MODULE
    MEASUREMENTS --> FC_MODULE
    
    CNN_MODULE --> CONCAT_LAYER
    FC_MODULE --> CONCAT_LAYER
    
    CONCAT_LAYER --> SHARED_REPR
    SHARED_REPR --> ACTOR_HEAD
    SHARED_REPR --> CRITIC_HEAD
```

Sources: [Notes_on_RL_for_CARLA.txt:14-19]()

## Resource Management

The distributed training system requires careful resource management across multiple CARLA server processes. The `CarlaEnvironmentWrapper` handles process lifecycle management for each instance.

### Process Management Flow

```mermaid
sequenceDiagram
    participant A3C as A3C_Controller
    participant ENV as CarlaEnvironmentWrapper
    participant PORT as get_open_port()
    participant CARLA as CarlaUE4_Process
    participant CLIENT as carla.Client
    
    A3C->>ENV: initialize_actor(gpu_id)
    ENV->>PORT: request_available_port()
    PORT-->>ENV: port_number (2000-2011)
    ENV->>CARLA: spawn_server(port, gpu_id)
    CARLA-->>ENV: server_ready
    ENV->>CLIENT: connect(localhost, port)
    CLIENT-->>ENV: connection_established
    ENV->>A3C: environment_ready
    
    loop Training Episodes
        A3C->>ENV: reset()
        ENV->>CLIENT: restart_level()
        ENV->>A3C: initial_observation
        
        loop Episode Steps
            A3C->>ENV: step(action)
            ENV->>CLIENT: apply_control(action)
            CLIENT->>ENV: sensor_data + measurements
            ENV->>A3C: observation, reward, done
        end
    end
    
    A3C->>ENV: cleanup()
    ENV->>CARLA: terminate_server()
    ENV->>CLIENT: disconnect()
```

Sources: [Notes_on_RL_for_CARLA.txt:8-9]()

## Performance Characteristics

The distributed training setup achieves specific performance targets through parallelization across multiple CARLA instances. Each `CarlaEnvironmentWrapper` instance contributes to the overall training throughput.

### Training Performance Metrics

| Metric | Value | Notes |
|--------|-------|--------|
| Total Training Time | 12 days | Wall-clock duration |
| Steps per Second | ~96.5 | 10M steps / 12 days |
| FPS per Instance | 10 | Target simulation speed |
| Parallel Efficiency | ~80% | 12 instances vs sequential |
| GPU Utilization | Variable | Depends on rendering load |

### Reward Function Configuration

The distributed training uses a multi-component reward function calculated within each `CarlaEnvironmentWrapper` instance:

- **Distance Progress** (`d`): Distance traveled toward goal (km)
- **Speed Reward** (`v`): Current vehicle speed (km/h)  
- **Collision Penalty** (`c`): Collision damage accumulated
- **Sidewalk Penalty** (`s`): Intersection with sidewalk (0-1)
- **Lane Penalty** (`o`): Intersection with opposite lane (0-1)

The final reward is computed as a weighted sum of these components, with weights tuned for the distributed training scenario.

Sources: [Notes_on_RL_for_CARLA.txt:10-24]()

---

# Page: Research Applications

# Research Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Notes_on_RL_for_CARLA.txt](Notes_on_RL_for_CARLA.txt)
- [README.md](README.md)

</details>



This document explains how the CARLA RL environment wrapper supports advanced reinforcement learning research through multi-modal sensor processing, flexible reward function design, and distributed training capabilities. The system enables researchers to investigate autonomous driving algorithms with sophisticated observation spaces and scalable training infrastructure.

For basic usage and environment setup, see [Getting Started](#2). For distributed training configuration details, see [Distributed Training Setup](#7.1).

## Multi-Modal Sensor Processing

The environment supports sophisticated multi-modal input processing that mirrors real-world autonomous driving sensor configurations. Researchers can configure multiple sensor types simultaneously to study sensor fusion approaches and multi-modal learning strategies.

### Sensor Configuration Options

The system provides three primary sensor modalities that can be used individually or in combination:

| Sensor Type | Camera Parameter | Observation Key | Research Applications |
|-------------|------------------|-----------------|----------------------|
| RGB Camera | `'SceneFinal'` | `rgb_image` | End-to-end driving, visual perception |
| Depth Camera | `'Depth'` | `depth_map` | 3D scene understanding, obstacle avoidance |
| Semantic Segmentation | `'SemanticSegmentation'` | `segmented_image` | Object-aware navigation, structured perception |

The multi-modal configuration enables research into sensor fusion architectures where different modalities are processed through separate neural network branches before joint decision making, following the approach described in the original CARLA RL paper.

**Multi-Modal Input Processing Architecture**
```mermaid
flowchart TD
    subgraph "Sensor Data Acquisition"
        RGB["RGB Camera<br/>SceneFinal"]
        DEPTH["Depth Camera<br/>Depth Estimation"]
        SEG["Segmentation Camera<br/>SemanticSegmentation"]
    end
    
    subgraph "CarlaEnvironmentWrapper Processing"
        SENSOR_MGR["Sensor Manager<br/>_setup_cameras()"]
        IMG_PROC["Image Processing<br/>utils.py functions"]
        OBS_BUILD["Observation Builder<br/>_get_observation()"]
    end
    
    subgraph "Research Applications"
        CNN_RGB["RGB CNN Branch<br/>84x84 Processing"]
        CNN_DEPTH["Depth CNN Branch<br/>Distance Features"]
        CNN_SEG["Segmentation Branch<br/>Object Features"]
        FUSION["Feature Fusion<br/>Concatenation Layer"]
    end
    
    subgraph "RL Algorithm Input"
        POLICY["Policy Network<br/>Multi-Modal Input"]
        VALUE["Value Network<br/>State Estimation"]
    end
    
    RGB --> SENSOR_MGR
    DEPTH --> SENSOR_MGR
    SEG --> SENSOR_MGR
    
    SENSOR_MGR --> IMG_PROC
    IMG_PROC --> OBS_BUILD
    
    OBS_BUILD --> CNN_RGB
    OBS_BUILD --> CNN_DEPTH
    OBS_BUILD --> CNN_SEG
    
    CNN_RGB --> FUSION
    CNN_DEPTH --> FUSION
    CNN_SEG --> FUSION
    
    FUSION --> POLICY
    FUSION --> VALUE
```

Sources: [README.md:151-155](), [Notes_on_RL_for_CARLA.txt:14-19]()

### Observation Space Design

The `CarlaEnvironmentWrapper` constructs observations as dictionaries containing multiple sensor modalities plus vehicle measurements. This design enables researchers to experiment with different input combinations and preprocessing strategies.

**Observation Dictionary Structure**
```mermaid
graph LR
    subgraph "observation dict"
        RGB_KEY["'rgb_image'<br/>np.array shape=(H,W,3)"]
        DEPTH_KEY["'depth_map'<br/>np.array shape=(H,W)"]  
        SEG_KEY["'segmented_image'<br/>np.array shape=(H,W,3)"]
        MEASURE_KEY["'measurements'<br/>vehicle state vector"]
    end
    
    subgraph "CarlaEnvironmentWrapper Methods"
        GET_OBS["_get_observation()<br/>Observation Assembly"]
        PROCESS_IMG["_process_images()<br/>Sensor Data Processing"]
        GET_MEASURE["_get_measurements()<br/>Vehicle State Collection"]
    end
    
    GET_OBS --> RGB_KEY
    GET_OBS --> DEPTH_KEY
    GET_OBS --> SEG_KEY
    GET_OBS --> MEASURE_KEY
    
    PROCESS_IMG --> GET_OBS
    GET_MEASURE --> GET_OBS
```

Sources: [README.md:103-107](), [README.md:151-155]()

## Advanced Reward Function Design

The environment supports sophisticated reward function research through configurable reward components that can be weighted and combined for different research objectives. The original CARLA RL paper used a multi-component reward function that researchers can extend and modify.

### Multi-Component Reward Structure

The reward system enables research into reward shaping and multi-objective optimization for autonomous driving tasks:

| Reward Component | Research Purpose | Implementation Location |
|------------------|------------------|------------------------|
| Distance Progress | Goal-directed behavior | `CarlaEnvironmentWrapper._calculate_reward()` |
| Speed Maintenance | Efficiency optimization | Velocity measurements |
| Collision Penalty | Safety constraint learning | Physics collision detection |
| Lane Violation | Traffic rule compliance | Segmentation-based detection |
| Sidewalk Intersection | Pedestrian safety | Semantic understanding |

**Reward Function Research Framework**
```mermaid
flowchart TB
    subgraph "Measurement Collection"
        POS["Vehicle Position<br/>GPS Coordinates"]
        VEL["Vehicle Velocity<br/>Speed Vector"]
        COLLISION["Collision Events<br/>Physics Engine"]
        LANE["Lane Detection<br/>Segmentation Analysis"]
    end
    
    subgraph "CarlaEnvironmentWrapper Reward Calculation"
        DIST_CALC["Distance Calculation<br/>Progress Towards Goal"]
        SPEED_CALC["Speed Evaluation<br/>Efficiency Metric"]
        SAFETY_CALC["Safety Evaluation<br/>Collision & Violations"]
        REWARD_COMBINE["Reward Combination<br/>Weighted Sum"]
    end
    
    subgraph "Research Applications"
        MULTI_OBJ["Multi-Objective<br/>Optimization"]
        REWARD_SHAPE["Reward Shaping<br/>Experiments"]
        CONSTRAINT["Constraint Learning<br/>Safety Research"]
    end
    
    POS --> DIST_CALC
    VEL --> SPEED_CALC
    COLLISION --> SAFETY_CALC
    LANE --> SAFETY_CALC
    
    DIST_CALC --> REWARD_COMBINE
    SPEED_CALC --> REWARD_COMBINE
    SAFETY_CALC --> REWARD_COMBINE
    
    REWARD_COMBINE --> MULTI_OBJ
    REWARD_COMBINE --> REWARD_SHAPE
    REWARD_COMBINE --> CONSTRAINT
```

Sources: [Notes_on_RL_for_CARLA.txt:22-24]()

## Distributed Training Research Infrastructure

The system supports large-scale RL research through distributed training capabilities, enabling researchers to conduct experiments at the scale described in the original CARLA RL paper: 12 actors across 4 GPUs with multiple CARLA server instances.

### A3C Research Configuration

The distributed training setup enables research into:
- Parallel actor-critic methods
- Asynchronous gradient updates
- Multi-environment exploration strategies
- Scalability analysis of RL algorithms

**Research-Scale Training Architecture**
```mermaid
graph TB
    subgraph "A3C Research Setup"
        A3C["A3C Algorithm<br/>12 Actors"]
        GLOBAL["Global Network<br/>Parameter Server"]
    end
    
    subgraph "Distributed Infrastructure"
        GPU1["GPU 1<br/>3 CarlaEnvironmentWrapper"]
        GPU2["GPU 2<br/>3 CarlaEnvironmentWrapper"]
        GPU3["GPU 3<br/>3 CarlaEnvironmentWrapper"]
        GPU4["GPU 4<br/>3 CarlaEnvironmentWrapper"]
    end
    
    subgraph "Environment Management"
        PORT_MGR["get_open_port()<br/>Port Allocation"]
        SERVER_MGR["CARLA Server<br/>Process Management"]
        EPISODE_MGR["Episode Management<br/>reset() & step()"]
    end
    
    subgraph "Research Metrics"
        FPS_TRACK["FPS Tracking<br/>~10 FPS Target"]
        STEP_COUNT["Step Counting<br/>10M Steps"]
        REWARD_LOG["Reward Logging<br/>Performance Analysis"]
    end
    
    A3C --> GPU1
    A3C --> GPU2  
    A3C --> GPU3
    A3C --> GPU4
    
    GPU1 --> PORT_MGR
    PORT_MGR --> SERVER_MGR
    SERVER_MGR --> EPISODE_MGR
    
    EPISODE_MGR --> FPS_TRACK
    EPISODE_MGR --> STEP_COUNT
    EPISODE_MGR --> REWARD_LOG
    
    GLOBAL <--> A3C
```

Sources: [Notes_on_RL_for_CARLA.txt:7-13]()

### Performance Research Capabilities

The system enables researchers to study training dynamics and performance characteristics:

| Metric | Research Value | Implementation |
|--------|----------------|----------------|
| Training Steps | Sample efficiency studies | Episode counting in `CarlaEnvironmentWrapper` |
| FPS Monitoring | Real-time performance analysis | Frame timing in rendering system |
| Memory Usage | Resource optimization research | Process management in server spawning |
| Convergence Rate | Algorithm comparison | Reward tracking and logging |

## Action Space Research Applications

The discrete action space design enables research into action representation learning and hierarchical control strategies. The 9-action discretization provides a foundation for studying action abstraction and skill discovery.

### Discrete Action Research Framework

The action space supports research into:
- Action abstraction levels
- Hierarchical reinforcement learning
- Skill composition and transfer learning
- Action space design optimization

**Action Space Research Design**
```mermaid
graph TD
    subgraph "Action Research Space"
        DISCRETE["9 Discrete Actions<br/>actions dict"]
        CONTINUOUS["Continuous Mapping<br/>throttle, brake, steer"]
        HIERARCHICAL["Hierarchical Actions<br/>High/Low Level"]
    end
    
    subgraph "CarlaEnvironmentWrapper Action Processing"
        ACTION_MAP["Action Mapping<br/>_take_action() method"]
        VEHICLE_CTRL["Vehicle Control<br/>VehicleControl object"]
        PHYSICS["Physics Application<br/>CARLA Simulation"]
    end
    
    subgraph "Research Applications"
        ABSTRACTION["Action Abstraction<br/>Research"]
        SKILL_LEARN["Skill Learning<br/>Composition"]
        TRANSFER["Transfer Learning<br/>Action Spaces"]
    end
    
    DISCRETE --> ACTION_MAP
    CONTINUOUS --> ACTION_MAP
    HIERARCHICAL --> ACTION_MAP
    
    ACTION_MAP --> VEHICLE_CTRL
    VEHICLE_CTRL --> PHYSICS
    
    PHYSICS --> ABSTRACTION
    PHYSICS --> SKILL_LEARN  
    PHYSICS --> TRANSFER
```

Sources: [README.md:80-96]()

## Performance Benchmarking and Analysis

The environment provides comprehensive benchmarking capabilities for RL algorithm research, enabling systematic comparison of different approaches and hyperparameter configurations.

### Research Metrics Collection

The system collects performance metrics essential for RL research:

- Episode completion rates
- Collision frequency analysis
- Goal achievement statistics  
- Training convergence metrics
- Multi-modal input utilization analysis

The `human_play.py` script provides a baseline for human performance comparison, enabling researchers to establish performance benchmarks and analyze the gap between human and RL agent capabilities.

Sources: [README.md:138-146](), [Notes_on_RL_for_CARLA.txt:1-24]()

---

# Page: Development Reference

# Development Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [requirements.txt](requirements.txt)

</details>



This page provides technical reference information for developers working on the CARLA Reinforcement Learning codebase. It covers dependencies, development environment setup, file organization patterns, and development workflow practices.

For installation and setup instructions, see [Installation and Setup](#2.1). For configuration details, see [Configuration System](#5.1). For detailed component documentation, see [Core Environment System](#3).

## Dependencies and Package Architecture

The system relies on several key Python packages that serve specific roles in the CARLA RL environment implementation.

### Core Dependencies

| Package | Role | Usage Context |
|---------|------|---------------|
| `numpy` | Numerical operations | Array processing, sensor data manipulation |
| `scipy` | Scientific computing | Statistical functions, signal processing |
| `protobuf` | Data serialization | CARLA message protocol communication |
| `Pillow` | Image processing | Image format conversion, sensor data handling |
| `pypng` | PNG handling | Depth map and segmentation image processing |
| `pygame` | Graphics and input | Human interface rendering, keyboard input |
| `pynput` | Input handling | Keyboard event capture for manual control |

**Dependency Architecture**
```mermaid
graph TB
    subgraph "Core RL Environment"
        CEW["CarlaEnvironmentWrapper"]
        EW["EnvironmentWrapper"]
    end
    
    subgraph "CARLA Integration Layer"
        CLIENT["CARLA Python Client"]
        SENSORS["Camera Sensors"]
        MEASUREMENTS["Vehicle Measurements"]
    end
    
    subgraph "Human Interface Layer"
        HUMAN_PLAY["human_play.py"]
        RENDERER["Renderer"]
        INPUT["InputHandler"]
    end
    
    subgraph "Utility Layer"
        UTILS["utils.py"]
        CONFIG["carla_config.py"]
    end
    
    subgraph "External Dependencies"
        NUMPY["numpy<br/>Array Operations"]
        PROTOBUF["protobuf<br/>CARLA Protocol"]
        SCIPY["scipy<br/>Statistics"]
        PILLOW["Pillow<br/>Image Processing"]
        PYPNG["pypng<br/>PNG Handling"]
        PYGAME["pygame<br/>Graphics/Input"]
        PYNPUT["pynput<br/>Keyboard Events"]
    end
    
    CEW --> NUMPY
    CEW --> PROTOBUF
    SENSORS --> PILLOW
    SENSORS --> PYPNG
    UTILS --> NUMPY
    UTILS --> SCIPY
    RENDERER --> PYGAME
    HUMAN_PLAY --> PYNPUT
    INPUT --> PYNPUT
    
    CEW --> CLIENT
    CLIENT --> SENSORS
    CLIENT --> MEASUREMENTS
    HUMAN_PLAY --> RENDERER
    CEW --> UTILS
    CEW --> CONFIG
```

Sources: [requirements.txt:1-7]()

### Package Integration Patterns

**Image Processing Pipeline**
```mermaid
flowchart LR
    subgraph "CARLA_Sensors"
        RGB_CAM["RGB Camera"]
        DEPTH_CAM["Depth Camera"] 
        SEG_CAM["Segmentation Camera"]
    end
    
    subgraph "Processing_Chain"
        CARLA_DATA["CARLA Raw Data<br/>carla.Image"]
        NUMPY_CONV["numpy conversion<br/>array reshape"]
        PIL_PROC["Pillow processing<br/>format conversion"]
        PNG_PROC["pypng handling<br/>depth encoding"]
    end
    
    subgraph "Output_Format"
        RGB_ARRAY["RGB numpy array"]
        DEPTH_ARRAY["Depth numpy array"]
        SEG_ARRAY["Segmentation array"]
    end
    
    RGB_CAM --> CARLA_DATA
    DEPTH_CAM --> CARLA_DATA
    SEG_CAM --> CARLA_DATA
    
    CARLA_DATA --> NUMPY_CONV
    NUMPY_CONV --> PIL_PROC
    PIL_PROC --> PNG_PROC
    
    PNG_PROC --> RGB_ARRAY
    PNG_PROC --> DEPTH_ARRAY
    PNG_PROC --> SEG_ARRAY
```

Sources: [requirements.txt:1](), [requirements.txt:7](), [requirements.txt:6]()

## Development Environment Setup

### Repository Structure

The codebase follows a modular organization pattern with clear separation of concerns:

```mermaid
graph TB
    subgraph "Repository_Root"
        subgraph "Core_Environment"
            ENV_WRAPPER["CarlaEnvironmentWrapper.py<br/>Main RL Interface"]
            BASE_ENV["EnvironmentWrapper.py<br/>Abstract Base"]
        end
        
        subgraph "Human_Interface"
            HUMAN_PLAY["human_play.py<br/>Manual Control"]
            RENDERER["Renderer.py<br/>Display System"]
        end
        
        subgraph "Configuration"
            CONFIG["carla_config.py<br/>Settings & Constants"]
            UTILS["utils.py<br/>Utility Functions"]
        end
        
        subgraph "Dependencies"
            REQUIREMENTS["requirements.txt<br/>Package Dependencies"]
            GITIGNORE[".gitignore<br/>VCS Exclusions"]
        end
        
        subgraph "Cache_Generated"
            PYCACHE["__pycache__/<br/>Python Bytecode"]
        end
    end
    
    ENV_WRAPPER --> BASE_ENV
    HUMAN_PLAY --> ENV_WRAPPER
    HUMAN_PLAY --> RENDERER
    ENV_WRAPPER --> CONFIG
    ENV_WRAPPER --> UTILS
    
    PYCACHE -.->|excluded by| GITIGNORE
```

Sources: [.gitignore:1]()

### Version Control Configuration

The repository uses Git with specific exclusion patterns to maintain a clean working environment:

#### Excluded Files and Directories

- **Python Cache**: `Environment/__pycache__` directory containing compiled Python bytecode
- **Generated Files**: Automatically generated files that shouldn't be version controlled

The `.gitignore` configuration ensures that:
1. Python bytecode cache files are not tracked
2. Development artifacts don't pollute the repository
3. Environment-specific files remain local

Sources: [.gitignore:1-2]()

## Module Dependency Graph

Understanding the internal module dependencies is crucial for development work:

**Code Entity Relationships**
```mermaid
graph TB
    subgraph "Core_Classes"
        CEW["CarlaEnvironmentWrapper<br/>class"]
        EW["EnvironmentWrapper<br/>abstract class"]
        RENDERER["Renderer<br/>class"]
    end
    
    subgraph "Configuration_Modules"
        CONFIG_PY["carla_config.py"]
        UTILS_PY["utils.py"]
    end
    
    subgraph "Entry_Points"
        HUMAN_PY["human_play.py<br/>main()"]
    end
    
    subgraph "Key_Functions"
        GET_PORT["get_open_port()"]
        IMG_PROC["image processing funcs"]
        STAT_FUNCS["statistical functions"]
    end
    
    subgraph "External_APIs"
        CARLA_API["carla.Client"]
        CARLA_WORLD["carla.World"]
        PYGAME_API["pygame"]
    end
    
    CEW -.->|inherits| EW
    HUMAN_PY --> CEW
    CEW --> CONFIG_PY
    CEW --> UTILS_PY
    RENDERER --> PYGAME_API
    
    UTILS_PY --> GET_PORT
    UTILS_PY --> IMG_PROC
    UTILS_PY --> STAT_FUNCS
    
    CEW --> CARLA_API
    CARLA_API --> CARLA_WORLD
    
    HUMAN_PY --> RENDERER
```

Sources: [requirements.txt:5]()

## Development Workflow Patterns

### Environment Lifecycle Management

The development workflow involves managing CARLA server processes and client connections:

1. **Server Process Management**: CARLA servers are spawned as separate processes
2. **Port Allocation**: Dynamic port assignment prevents conflicts in multi-instance setups  
3. **Resource Cleanup**: Proper termination of server processes and client connections
4. **Error Handling**: Robust error handling for network timeouts and process failures

### Testing and Debugging Workflow

The system provides multiple entry points for testing and development:

- **Automated Testing**: RL algorithm integration through standard gym interface
- **Manual Testing**: Human control interface via `human_play.py`
- **Visual Debugging**: Real-time sensor data visualization through `Renderer`
- **Configuration Testing**: Modular configuration system for rapid iteration

### Performance Considerations

Development should consider:
- **Memory Management**: Large sensor data arrays require careful memory handling
- **Process Management**: Multiple CARLA server instances need proper lifecycle control
- **Threading**: Input handling and rendering operate on separate threads
- **GPU Utilization**: Multi-GPU setups for distributed training scenarios

Sources: [requirements.txt:1-7](), [.gitignore:1-2]()

---

# Page: Dependencies and Requirements

# Dependencies and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)

</details>



This document covers all Python package dependencies and external system requirements needed to run the CARLA Reinforcement Learning environment wrapper. It explains the role of each dependency in the system architecture and provides guidance on version compatibility and installation requirements.

For information about setting up the development environment and workflow, see [Development Workflow](#8.2). For installation instructions, see [Installation and Setup](#2.1).

## Core Python Dependencies

The system relies on seven core Python packages as defined in the requirements file. Each dependency serves specific functions within the RL environment architecture.

### Required Python Packages

| Package | Purpose | Primary Usage |
|---------|---------|---------------|
| `numpy` | Numerical computing | Sensor data processing, array operations |
| `protobuf` | Serialization protocol | CARLA client-server communication |
| `scipy` | Scientific computing | Statistical functions, signal processing |
| `pynput` | Input handling | Keyboard control for human interface |
| `pygame` | Graphics and input | Display rendering, event handling |
| `pypng` | PNG image format | Camera sensor data export |
| `Pillow` | Image processing | Image manipulation, format conversion |

**Dependency Mapping to System Components**

```mermaid
graph TB
    subgraph "requirements.txt Dependencies"
        NUMPY["numpy<br/>Numerical Arrays"]
        PROTOBUF["protobuf<br/>Message Serialization"]
        SCIPY["scipy<br/>Scientific Computing"]
        PYNPUT["pynput<br/>Input Handling"]
        PYGAME["pygame<br/>Graphics & Events"]
        PYPNG["pypng<br/>PNG Image Support"]
        PILLOW["Pillow<br/>Image Processing"]
    end
    
    subgraph "Core System Files"
        ENV_WRAP["CarlaEnvironmentWrapper<br/>carla_environment_wrapper.py"]
        HUMAN_PLAY["HumanController<br/>human_play.py"]
        RENDERER["Renderer<br/>renderer.py"]
        UTILS["UtilityFunctions<br/>utils.py"]
        CONFIG["Configuration<br/>carla_config.py"]
    end
    
    subgraph "CARLA Integration Layer"
        SENSORS["Camera Sensors<br/>RGB, Depth, Segmentation"]
        CLIENT_API["CARLA Python Client<br/>TCP Communication"]
        MEASUREMENTS["Vehicle Measurements<br/>Speed, Position, Control"]
    end
    
    %% Core dependencies
    NUMPY --> ENV_WRAP
    NUMPY --> UTILS
    NUMPY --> SENSORS
    
    PROTOBUF --> CLIENT_API
    PROTOBUF --> ENV_WRAP
    
    %% Image processing chain
    PILLOW --> UTILS
    PYPNG --> UTILS
    PILLOW --> SENSORS
    
    %% Human interface
    PYNPUT --> HUMAN_PLAY
    PYGAME --> RENDERER
    PYGAME --> HUMAN_PLAY
    
    %% Scientific computing
    SCIPY --> UTILS
    SCIPY --> ENV_WRAP
    
    %% System integration
    ENV_WRAP --> SENSORS
    ENV_WRAP --> CLIENT_API
    ENV_WRAP --> MEASUREMENTS
    HUMAN_PLAY --> RENDERER
    UTILS --> CONFIG
```

Sources: [requirements.txt:1-7]()

## Dependency Usage Patterns

### Numerical Computing Stack

The system heavily relies on `numpy` for sensor data processing and mathematical operations throughout the RL pipeline.

**Data Flow Through Numerical Dependencies**

```mermaid
flowchart TD
    subgraph "Raw Sensor Data"
        RGB_RAW["RGB Camera<br/>Raw Buffer"]
        DEPTH_RAW["Depth Camera<br/>Raw Buffer"] 
        SEG_RAW["Segmentation Camera<br/>Raw Buffer"]
    end
    
    subgraph "numpy Processing"
        ARRAY_CONV["numpy.frombuffer()<br/>Buffer to Array"]
        RESHAPE["numpy.reshape()<br/>Dimension Transform"]
        DTYPE_CONV["numpy.astype()<br/>Type Conversion"]
    end
    
    subgraph "scipy Processing" 
        STATS["scipy.stats<br/>Statistical Analysis"]
        SIGNAL["scipy.signal<br/>Signal Processing"]
    end
    
    subgraph "Image Processing"
        PIL_OPS["Pillow<br/>Image.fromarray()"]
        PNG_SAVE["pypng<br/>PNG Export"]
        FORMAT_CONV["Format Conversion<br/>RGB/RGBA"]
    end
    
    subgraph "Output Data"
        OBS_DICT["Observation Dictionary<br/>rgb_image, depth_map"]
        REWARD_CALC["Reward Calculation<br/>Speed, Collision Metrics"]
        VISUAL_OUT["Visual Output<br/>pygame Display"]
    end
    
    %% Processing flow
    RGB_RAW --> ARRAY_CONV
    DEPTH_RAW --> ARRAY_CONV
    SEG_RAW --> ARRAY_CONV
    
    ARRAY_CONV --> RESHAPE
    RESHAPE --> DTYPE_CONV
    
    DTYPE_CONV --> STATS
    DTYPE_CONV --> PIL_OPS
    
    STATS --> REWARD_CALC
    SIGNAL --> REWARD_CALC
    
    PIL_OPS --> PNG_SAVE
    PIL_OPS --> FORMAT_CONV
    
    DTYPE_CONV --> OBS_DICT
    FORMAT_CONV --> VISUAL_OUT
    PNG_SAVE --> OBS_DICT
```

Sources: [requirements.txt:1-7]()

### Communication and Interface Dependencies

`protobuf` handles all communication with CARLA servers, while `pynput` and `pygame` manage human interaction interfaces.

| Component | Dependencies | Function |
|-----------|--------------|----------|
| CARLA Client Communication | `protobuf` | Message serialization for TCP connection |
| Human Control Interface | `pynput`, `pygame` | Keyboard input capture and event handling |
| Visual Rendering System | `pygame`, `Pillow` | Display management and image format conversion |
| Sensor Data Export | `pypng`, `Pillow` | Image file format support and conversion |

Sources: [requirements.txt:1-7]()

## External System Requirements

### CARLA Simulator

The system requires CARLA simulator to be installed and accessible. CARLA is not included in the Python requirements as it's a separate simulation platform.

**CARLA Integration Requirements**

| Requirement | Description | Configuration |
|-------------|-------------|---------------|
| CARLA Server Binary | `CarlaUE4.sh` executable | Must be accessible via `CARLA_ROOT` environment variable |
| Python API | CARLA Python client library | Typically installed with CARLA distribution |
| Port Availability | TCP ports for client-server communication | Dynamic allocation via `get_open_port()` function |
| Graphics Support | OpenGL-compatible graphics system | Required for sensor rendering |

### Python Version Compatibility

The dependency versions in `requirements.txt` specify minimum compatible versions for Python package ecosystem integration.

**Version Compatibility Matrix**

```mermaid
graph LR
    subgraph "Python Runtime"
        PYTHON["Python 3.x<br/>Interpreter"]
    end
    
    subgraph "Core Scientific Stack"
        NUMPY_VER["numpy<br/>Latest Stable"]
        SCIPY_VER["scipy<br/>Latest Stable"]
    end
    
    subgraph "Image Processing Stack"
        PILLOW_VER["Pillow<br/>Latest Stable"]
        PYPNG_VER["pypng<br/>Latest Stable"]
    end
    
    subgraph "Interface Stack"
        PYGAME_VER["pygame<br/>Latest Stable"]
        PYNPUT_VER["pynput<br/>Latest Stable"]
    end
    
    subgraph "Communication Stack"
        PROTOBUF_VER["protobuf<br/>Latest Stable"]
    end
    
    subgraph "External Systems"
        CARLA_SYS["CARLA 0.9.x<br/>Simulator Platform"]
        OS_SYS["Linux/Windows<br/>Operating System"]
    end
    
    PYTHON --> NUMPY_VER
    PYTHON --> SCIPY_VER
    PYTHON --> PILLOW_VER
    PYTHON --> PYPNG_VER
    PYTHON --> PYGAME_VER
    PYTHON --> PYNPUT_VER
    PYTHON --> PROTOBUF_VER
    
    PROTOBUF_VER --> CARLA_SYS
    PYGAME_VER --> OS_SYS
    PYNPUT_VER --> OS_SYS
```

Sources: [requirements.txt:1-7]()

## Installation and Compatibility Notes

### Package Installation Order

The dependencies should be installed in the following order to avoid compatibility issues:

1. **Core numerical stack**: `numpy`, `scipy`
2. **Image processing**: `Pillow`, `pypng`  
3. **Communication**: `protobuf`
4. **Interface libraries**: `pygame`, `pynput`

### System-Specific Considerations

| Operating System | Special Requirements |
|------------------|---------------------|
| Linux | X11 development libraries for `pygame` |
| Windows | Visual C++ redistributables for compiled packages |
| macOS | Xcode command line tools for native compilation |

### Dependency Roles in Distributed Training

For distributed A3C training setups, all dependencies must be available on each GPU node, with particular attention to:

- `numpy` version consistency across nodes
- `protobuf` compatibility with CARLA version
- `pygame` availability for optional rendering on worker nodes

Sources: [requirements.txt:1-7]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Environment/utils.py](Environment/utils.py)

</details>



This document outlines the development environment setup, file organization patterns, and version control practices for the CARLA Reinforcement Learning environment wrapper codebase. It covers the tools, utilities, and workflows that support development and maintenance of the system.

For information about system dependencies and package requirements, see [Dependencies and Requirements](#8.1). For details about the core environment implementation, see [Core Environment System](#3).

## Repository Structure

The codebase follows a modular organization pattern centered around the `Environment/` directory, which contains all core components of the RL interface system.

```mermaid
graph TB
    subgraph "Repository Root"
        ENV_DIR["Environment/"]
        GIT_FILES[".gitignore<br/>README.md"]
    end
    
    subgraph "Environment Directory"
        MAIN_ENV["carla_environment_wrapper.py<br/>CarlaEnvironmentWrapper class"]
        BASE_ENV["environment_wrapper.py<br/>EnvironmentWrapper base class"]
        HUMAN_CTRL["human_play.py<br/>Manual control utility"]
        CONFIG_FILE["carla_config.py<br/>System configuration"]
        UTILS_FILE["utils.py<br/>Development utilities"]
        RENDER_FILE["renderer.py<br/>Visualization system"]
    end
    
    subgraph "Generated/Runtime Files"
        PYCACHE["__pycache__/<br/>Python bytecode"]
        LOG_FILES["*.log<br/>Runtime logs"]
        TEMP_FILES["Temporary sensor data"]
    end
    
    ENV_DIR --> MAIN_ENV
    ENV_DIR --> BASE_ENV  
    ENV_DIR --> HUMAN_CTRL
    ENV_DIR --> CONFIG_FILE
    ENV_DIR --> UTILS_FILE
    ENV_DIR --> RENDER_FILE
    
    ENV_DIR -.->|generates| PYCACHE
    ENV_DIR -.->|creates| LOG_FILES
    ENV_DIR -.->|produces| TEMP_FILES
    
    GIT_FILES -.->|excludes| PYCACHE
```

**Sources**: [.gitignore:1-2]()

## Development Environment Setup

### Local Development Configuration

The development workflow supports both single-instance testing and distributed training setups. The core utilities provide standardized methods for environment configuration and process management.

```mermaid
graph LR
    subgraph "Development Setup"
        DEV_ENV["Development Environment"]
        CARLA_ROOT["CARLA_ROOT environment variable"]
        GPU_CONFIG["GPU Configuration"]
    end
    
    subgraph "Utility Functions"
        SET_GPU["set_gpu()<br/>Environment/utils.py:271"]
        SET_CPU["set_cpu()<br/>Environment/utils.py:276"]
        GET_PORT["get_open_port()<br/>Environment/utils.py:427"]
    end
    
    subgraph "Process Management"
        CMD_RUN["cmd_line_run()<br/>Environment/utils.py:300"]
        THREADED_RUN["threaded_cmd_line_run()<br/>Environment/utils.py:308"]
        PROC_CHECK["is_process_alive()<br/>Environment/utils.py:210"]
    end
    
    DEV_ENV --> CARLA_ROOT
    DEV_ENV --> GPU_CONFIG
    
    GPU_CONFIG --> SET_GPU
    GPU_CONFIG --> SET_CPU
    
    DEV_ENV --> GET_PORT
    DEV_ENV --> CMD_RUN
    DEV_ENV --> THREADED_RUN
    DEV_ENV --> PROC_CHECK
```

The `set_gpu()` and `set_cpu()` functions configure CUDA visibility for distributed training scenarios, while `get_open_port()` dynamically allocates ports for CARLA server instances to avoid conflicts during parallel execution.

**Sources**: [Environment/utils.py:271-278](), [Environment/utils.py:427-434]()

## File Organization Patterns

### Core Module Structure

The development follows a clear separation of concerns with dedicated modules for different system aspects:

| Module | Purpose | Key Classes/Functions |
|--------|---------|----------------------|
| `carla_environment_wrapper.py` | Main RL interface | `CarlaEnvironmentWrapper` |
| `environment_wrapper.py` | Base abstraction | `EnvironmentWrapper` |
| `human_play.py` | Manual testing | Human control loop |
| `carla_config.py` | System configuration | Resolution and class definitions |
| `utils.py` | Development utilities | 50+ utility functions |
| `renderer.py` | Visualization | `Renderer` class |

### Utility Function Categories

The `utils.py` module organizes development utilities into logical categories:

```mermaid
graph TB
    subgraph "Utils Module Organization"
        UTILS_FILE["utils.py<br/>Development Utilities"]
        
        subgraph "Image Processing"
            SAVE_IMG["save_image()<br/>Line 85"]
            CONVERT_SEG["convert_segmented_to_rgb()<br/>Line 90"]
            DEPTH_PROC["depthmap_to_rgb()<br/>Line 153"]
            PNG_SAVE["save_depthmap_as_16bit_png()<br/>Line 198"]
        end
        
        subgraph "Process Management"
            CMD_LINE["cmd_line_run()<br/>Line 300"]
            THREAD_CMD["threaded_cmd_line_run()<br/>Line 308"]
            PROC_ALIVE["is_process_alive()<br/>Line 210"]
        end
        
        subgraph "Data Structures"
            ENUM_CLASS["Enum class<br/>Line 32"]
            DICT_CLASS["DictToClass<br/>Line 281"]
            SIGNAL_CLASS["Signal<br/>Line 321"]
            RUNNING_STAT["RunningStat<br/>Line 383"]
        end
        
        subgraph "File Operations"
            READ_JSON["read_json()<br/>Line 232"]
            WRITE_JSON["write_json()<br/>Line 239"]
            CREATE_DIR["create_dir()<br/>Line 228"]
            FILE_UTILS["File path utilities<br/>Line 218-255"]
        end
    end
    
    UTILS_FILE --> SAVE_IMG
    UTILS_FILE --> CONVERT_SEG
    UTILS_FILE --> DEPTH_PROC
    UTILS_FILE --> PNG_SAVE
    
    UTILS_FILE --> CMD_LINE
    UTILS_FILE --> THREAD_CMD
    UTILS_FILE --> PROC_ALIVE
    
    UTILS_FILE --> ENUM_CLASS
    UTILS_FILE --> DICT_CLASS
    UTILS_FILE --> SIGNAL_CLASS
    UTILS_FILE --> RUNNING_STAT
    
    UTILS_FILE --> READ_JSON
    UTILS_FILE --> WRITE_JSON
    UTILS_FILE --> CREATE_DIR
    UTILS_FILE --> FILE_UTILS
```

**Sources**: [Environment/utils.py:85-520]()

## Development Utilities

### Statistical Monitoring

The codebase provides specialized classes for tracking performance metrics during development and training:

- **`Signal` class** [Environment/utils.py:321-366](): Accumulates values and provides statistical analysis (`get_mean()`, `get_max()`, `get_min()`, `get_stdev()`)
- **`RunningStat` class** [Environment/utils.py:383-425](): Implements online mean and variance calculation for continuous monitoring

### Data Conversion Utilities

Development workflow includes comprehensive data conversion utilities for handling different sensor formats and coordinate systems:

- **`convert_segmented_to_rgb()`** [Environment/utils.py:90-115](): Converts semantic segmentation to RGB visualization
- **`depthmap_to_rgb()`** [Environment/utils.py:153-169](): Transforms depth maps to color-coded representations
- **`switch_axes_order()`** [Environment/utils.py:453-471](): Handles channel-first/channel-last tensor conversions

### Process Management

The development environment includes robust process management utilities for handling CARLA server instances:

```mermaid
sequenceDiagram
    participant "Developer" as DEV
    participant "threaded_cmd_line_run()" as TCMD
    participant "cmd_line_run()" as CMD
    participant "CARLA Process" as CARLA
    
    DEV->>TCMD: Launch CARLA server
    TCMD->>CMD: Create background thread
    CMD->>CARLA: Execute CarlaUE4.sh
    
    loop Process Monitoring
        CMD->>CARLA: Check process status
        CARLA-->>CMD: Return poll result
        
        alt Process in killed_processes
            CMD->>CARLA: Kill process
        end
    end
    
    CMD-->>TCMD: Return result
    TCMD-->>DEV: Thread completion
```

**Sources**: [Environment/utils.py:300-318]()

## Testing and Debugging Workflow

### Manual Testing Interface

The development workflow supports manual testing through the `human_play.py` utility, which provides keyboard-based vehicle control for debugging and validation:

```mermaid
graph LR
    subgraph "Manual Testing Workflow"
        KEYBOARD["Keyboard Input<br/>Arrow keys"]
        HUMAN_PLAY["human_play.py<br/>Manual control script"]
        ENV_WRAPPER["CarlaEnvironmentWrapper<br/>Testing instance"]
        RENDERER["Renderer<br/>Visual feedback"]
    end
    
    subgraph "Development Process"
        CODE_CHANGE["Code Modifications"]
        MANUAL_TEST["Manual Validation"]
        DEBUG_CYCLE["Debug Iteration"]
    end
    
    KEYBOARD --> HUMAN_PLAY
    HUMAN_PLAY --> ENV_WRAPPER
    ENV_WRAPPER --> RENDERER
    
    CODE_CHANGE --> MANUAL_TEST
    MANUAL_TEST --> HUMAN_PLAY
    RENDERER --> DEBUG_CYCLE
    DEBUG_CYCLE --> CODE_CHANGE
```

### Development-Time Configuration

The system provides runtime configuration utilities for development scenarios:

- **`timeout` context manager** [Environment/utils.py:437-451](): Prevents hanging operations during testing
- **`get_open_port()`** [Environment/utils.py:427-434](): Dynamic port allocation for concurrent testing
- **Environment variable management** [Environment/utils.py:271-277](): GPU/CPU switching for development

**Sources**: [Environment/utils.py:427-451]()

## Version Control Practices

### Exclusion Patterns

The repository uses selective version control exclusion to maintain clean commits and avoid unnecessary file tracking:

```mermaid
graph TB
    subgraph "Version Control Strategy"
        TRACKED["Tracked Files"]
        IGNORED["Ignored Files"]
    end
    
    subgraph "Tracked Components"
        SOURCE_CODE["Python source files<br/>*.py modules"]
        CONFIG_FILES["Configuration files<br/>README, setup files"]
    end
    
    subgraph "Ignored Components" 
        PYCACHE["__pycache__/<br/>Python bytecode cache"]
        TEMP_FILES["Temporary runtime files"]
        IDE_FILES["IDE-specific files"]
    end
    
    TRACKED --> SOURCE_CODE
    TRACKED --> CONFIG_FILES
    
    IGNORED --> PYCACHE
    IGNORED --> TEMP_FILES
    IGNORED --> IDE_FILES
```

The `.gitignore` configuration specifically excludes the `Environment/__pycache__` directory to prevent Python bytecode files from being committed to the repository.

**Sources**: [.gitignore:1-2]()

### Development Branch Strategy

The codebase structure supports modular development where individual components can be modified independently:

- Core environment classes provide stable interfaces
- Utility functions support backward compatibility
- Configuration modules enable feature flags and environment-specific settings
- Manual testing utilities allow validation without full training setup

This organization enables developers to work on specific components while maintaining system stability and supporting both research and production use cases.

**Sources**: [Environment/utils.py:1-520]()