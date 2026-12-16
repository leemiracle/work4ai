<!-- source: DeepWiki mcp.deepwiki.com · repo GokulNC/Setting-Up-CARLA-Reinforcement-Learning · page 2 Getting Started · fetched 2026-12-07 -->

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

