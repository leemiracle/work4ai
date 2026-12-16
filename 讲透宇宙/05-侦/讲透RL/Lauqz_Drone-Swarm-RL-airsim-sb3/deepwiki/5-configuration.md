<!-- source: DeepWiki mcp.deepwiki.com · repo Lauqz/Drone-Swarm-RL-airsim-sb3 · page 5 Configuration · fetched 2026-12-07 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [multi_agent/airsim/config.yml](multi_agent/airsim/config.yml)

</details>



This document covers all configuration aspects of the Drone Swarm RL system, including core training parameters, environment setup, and AirSim integration settings. Configuration spans multiple files and layers, from high-level training modes to low-level simulation parameters.

For system architecture details, see [System Architecture](#3). For training and evaluation parameters, see [Training and Evaluation](#4).

## Configuration System Overview

The system uses a multi-layered configuration approach with distinct configuration files for different aspects of the system:

```mermaid
graph TB
    subgraph "Configuration Sources"
        CONFIG_YML["config.yml<br/>Training Parameters"]
        ENV_YML_SA["single_agent/environment.yml<br/>Python Dependencies"]
        ENV_YML_MA["multi_agent/environment.yml<br/>Python Dependencies"]
        SETTINGS_JSON["settings.json<br/>AirSim Simulation"]
        HARDCODED["Hardcoded Parameters<br/>Map-specific coordinates"]
    end
    
    subgraph "Configuration Targets"
        TRAIN_SCRIPT["train.py<br/>Training Process"]
        EVAL_SCRIPT["evaluate.py<br/>Evaluation Process"]
        ENV_CLASS["AirSimDroneEnv<br/>Environment Logic"]
        AIRSIM_SIM["AirSim Simulator<br/>Vehicle Spawning"]
        CONDA_ENV["Conda Environment<br/>Dependencies"]
    end
    
    CONFIG_YML --> TRAIN_SCRIPT
    CONFIG_YML --> EVAL_SCRIPT
    CONFIG_YML --> ENV_CLASS
    
    ENV_YML_SA --> CONDA_ENV
    ENV_YML_MA --> CONDA_ENV
    
    SETTINGS_JSON --> AIRSIM_SIM
    HARDCODED --> ENV_CLASS
    
    CONDA_ENV --> TRAIN_SCRIPT
    CONDA_ENV --> EVAL_SCRIPT
    AIRSIM_SIM --> ENV_CLASS
```

**Configuration Flow Diagram**

Sources: [multi_agent/airsim/config.yml:1-6](), [README.md:21-33]()

## Core Configuration File

The primary configuration is managed through `config.yml`, which controls training behavior and multi-agent parameters.

### Training Mode Configuration

| Parameter | Values | Description |
|-----------|--------|-------------|
| `train_mode` | `"depth"`, `"single_rgb"`, `"multi_rgb"` | Observation type for training |
| `test_mode` | `"depth"`, `"single_rgb"`, `"multi_rgb"` | Observation type for evaluation |
| `num_drones` | Integer (e.g., `5`) | Number of drones in the swarm |

```mermaid
graph LR
    subgraph "Observation Modes"
        DEPTH["depth<br/>Depth Camera Images"]
        SINGLE_RGB["single_rgb<br/>Single RGB Camera"]
        MULTI_RGB["multi_rgb<br/>Multiple RGB Cameras"]
    end
    
    subgraph "Configuration Impact"
        OBS_SPACE["Observation Space<br/>Dimensions"]
        NETWORK_ARCH["Neural Network<br/>Architecture"]
        FEATURE_EXT["Feature Extractor<br/>Selection"]
    end
    
    DEPTH --> OBS_SPACE
    SINGLE_RGB --> OBS_SPACE
    MULTI_RGB --> OBS_SPACE
    
    OBS_SPACE --> NETWORK_ARCH
    NETWORK_ARCH --> FEATURE_EXT
```

**Observation Mode Impact on System Components**

The `train_mode` and `test_mode` parameters directly influence:
- Observation space dimensions in the environment
- Neural network input layer configuration
- Feature extractor selection (BasicCNN, NatureCNN, CustomCombinedExtractor)

Sources: [multi_agent/airsim/config.yml:1-6]()

## Environment Configuration Files

### Single-Agent Environment

The single-agent setup uses Python 3.9.16 with specific package versions optimized for single-drone training.

Key dependencies managed in `single_agent/environment.yml`:
- Stable-Baselines3 for PPO implementation
- Gymnasium for environment interface
- Standard scientific computing packages

### Multi-Agent Environment  

The multi-agent setup uses Python 3.11.3 with modified libraries to support multi-agent operations.

Key dependencies managed in `multi_agent/environment.yml`:
- Modified PettingZoo for multi-agent environments
- Modified SuperSuit for observation stacking
- Custom package installations required

```mermaid
graph TB
    subgraph "Single-Agent Stack"
        SA_PYTHON["Python 3.9.16"]
        SA_SB3["Stable-Baselines3<br/>Standard"]
        SA_GYM["Gymnasium<br/>Standard"]
    end
    
    subgraph "Multi-Agent Stack"
        MA_PYTHON["Python 3.11.3"]
        MA_PETTING["PettingZoo<br/>Modified"]
        MA_SUPER["SuperSuit<br/>Modified"]
        MA_SB3["Stable-Baselines3<br/>Compatible"]
    end
    
    subgraph "Installation Process"
        CONDA_CREATE["conda env create -f environment.yml"]
        PIP_INSTALL["pip install -e modified_libs/"]
    end
    
    SA_PYTHON --> CONDA_CREATE
    MA_PYTHON --> CONDA_CREATE
    MA_PETTING --> PIP_INSTALL
    MA_SUPER --> PIP_INSTALL
```

**Environment Setup Architecture**

Sources: [README.md:50-82]()

## AirSim Configuration

### Settings File Location

AirSim configuration is managed through `settings.json` files located in:
- **Windows**: `Documents/AirSim/settings.json`  
- **Linux**: `~/Documents/AirSim/settings.json`

### Multi-Drone Configuration

The `settings.json` file must be configured with appropriate drone spawn positions and quantities matching the `num_drones` parameter in `config.yml`.

| Configuration Aspect | Responsibility |
|----------------------|----------------|
| Drone count | Must match `config.yml` `num_drones` |
| Spawn positions | Map-specific coordinates |
| Vehicle types | Multirotor configuration |
| Camera settings | Resolution, FOV, sensor types |

```mermaid
graph LR
    subgraph "Configuration Synchronization"
        CONFIG_YML_DRONES["config.yml<br/>num_drones: 5"]
        SETTINGS_JSON_SPAWN["settings.json<br/>5 Vehicle Definitions"]
        UE4_MAP["UE4 Map<br/>Valid Spawn Points"]
    end
    
    subgraph "Validation Requirements"
        COUNT_MATCH["Drone Count<br/>Consistency"]
        POS_VALID["Position<br/>Validity"]
        MAP_COMPAT["Map<br/>Compatibility"]
    end
    
    CONFIG_YML_DRONES --> COUNT_MATCH
    SETTINGS_JSON_SPAWN --> COUNT_MATCH
    SETTINGS_JSON_SPAWN --> POS_VALID
    UE4_MAP --> POS_VALID
    UE4_MAP --> MAP_COMPAT
```

**AirSim Configuration Validation Chain**

Sources: [README.md:83-84](), [README.md:130-131]()

## Map-Specific Configuration

### Hardcoded Parameters

The system contains map-specific parameters that require manual adjustment for different UE4 environments:

| Parameter Type | Location | Adjustment Required |
|----------------|----------|-------------------|
| Spawn positions | Environment class | Match UE4 map layout |
| Coordinate systems | Training scripts | Align with map coordinates |
| Boundary limits | Reward functions | Prevent out-of-bounds |
| Obstacle positions | Collision detection | Match map geometry |

### Configuration Adaptation Process

When using custom UE4 maps, the following parameters must be updated:

1. **Coordinate References**: All position-based parameters in the training code
2. **Spawn Locations**: Both `settings.json` and environment initialization
3. **Boundary Conditions**: Training termination and reward boundaries
4. **Navigation Constraints**: Map-specific flight zones

```mermaid
flowchart TD
    subgraph "Map Adaptation Workflow"
        NEW_MAP["New UE4 Map<br/>Custom Environment"]
        EXTRACT_COORDS["Extract Coordinates<br/>Valid spawn/flight zones"]
        UPDATE_SETTINGS["Update settings.json<br/>Vehicle spawn positions"]
        UPDATE_CODE["Update Python Code<br/>Hardcoded coordinates"]
        TEST_CONFIG["Test Configuration<br/>Verify spawn/movement"]
    end
    
    NEW_MAP --> EXTRACT_COORDS
    EXTRACT_COORDS --> UPDATE_SETTINGS
    EXTRACT_COORDS --> UPDATE_CODE
    UPDATE_SETTINGS --> TEST_CONFIG
    UPDATE_CODE --> TEST_CONFIG
```

**Map Adaptation Configuration Process**

Sources: [README.md:93-94](), [README.md:130-131]()

## Runtime Configuration Management

### Configuration Loading

The system loads configuration at runtime through:
- YAML parsing for `config.yml` parameters
- Environment variable detection for conda environments  
- AirSim client connection for simulation settings
- Direct parameter access in training scripts

### Configuration Validation

Critical validation points include:
- Drone count consistency between `config.yml` and `settings.json`
- Observation mode compatibility with neural network architectures
- Environment dependency satisfaction
- AirSim connection establishment

### Troubleshooting Configuration Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Drone count mismatch | Spawn failures | Sync `num_drones` with `settings.json` |
| Invalid observation mode | Training crashes | Use valid mode: `depth`, `single_rgb`, `multi_rgb` |
| Missing dependencies | Import errors | Reinstall environment with correct `environment.yml` |
| Map coordinate errors | Drones spawn incorrectly | Update hardcoded coordinates for custom maps |

Sources: [multi_agent/airsim/config.yml:1-6](), [README.md:93-94](), [README.md:130-131]()

---

